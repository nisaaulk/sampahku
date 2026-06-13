from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta, date
from .models import User, HargaSampah, Penjemputan, Transaksi, PenarikanSaldo
from .forms import RegisterForm, LoginForm, PenjemputanForm


def splash(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'splash.html')


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Akun berhasil dibuat! Selamat datang.')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(username=form.cleaned_data['username'], password=form.cleaned_data['password'])
            if user:
                login(request, user)
                return redirect('admin_dashboard' if user.role == 'admin' else 'dashboard')
            messages.error(request, 'Username atau password salah.')
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('splash')


@login_required
def dashboard(request):
    if request.user.role == 'admin':
        return redirect('admin_dashboard')
    harga_list = HargaSampah.objects.all()
    transaksi_list = Transaksi.objects.filter(nasabah=request.user).order_by('-tanggal')[:5]
    penjemputan_list = Penjemputan.objects.filter(nasabah=request.user).order_by('-created_at')[:5]
    return render(request, 'dashboard.html', {
        'harga_list': harga_list,
        'transaksi_list': transaksi_list,
        'penjemputan_list': penjemputan_list,
    })


@login_required
def harga_sampah(request):
    harga_list = HargaSampah.objects.all()
    return render(request, 'harga_sampah.html', {'harga_list': harga_list})


@login_required
def minta_penjemputan(request):
    if request.method == 'POST':
        form = PenjemputanForm(request.POST)
        if form.is_valid():
            penjemputan = form.save(commit=False)
            penjemputan.nasabah = request.user
            penjemputan.save()
            messages.success(request, 'Permintaan penjemputan berhasil dikirim!')
            return redirect('riwayat_penjemputan')
    else:
        form = PenjemputanForm()
        form.fields['nama_lengkap'].initial = request.user.get_full_name()
        form.fields['alamat_lengkap'].initial = request.user.address
    return render(request, 'minta_penjemputan.html', {'form': form})


@login_required
def saldo_riwayat(request):
    transaksi_list = Transaksi.objects.filter(nasabah=request.user).order_by('-tanggal')
    penarikan_list = PenarikanSaldo.objects.filter(nasabah=request.user).order_by('-created_at')
    return render(request, 'saldo_riwayat.html', {
        'transaksi_list': transaksi_list,
        'penarikan_list': penarikan_list,
    })


@login_required
def tarik_saldo(request):
    if request.method == 'POST':
        jumlah = int(request.POST.get('jumlah', 0))
        if jumlah <= 0:
            messages.error(request, 'Jumlah penarikan tidak valid.')
        elif jumlah > request.user.saldo:
            messages.error(request, 'Saldo tidak mencukupi.')
        else:
            PenarikanSaldo.objects.create(nasabah=request.user, jumlah=jumlah)
            request.user.saldo -= jumlah
            request.user.save()
            messages.success(request, f'Penarikan Rp {jumlah:,} berhasil diajukan.')
            return redirect('saldo_riwayat')
    return redirect('saldo_riwayat')


@login_required
def riwayat_penjemputan(request):
    penjemputan_list = Penjemputan.objects.filter(nasabah=request.user).order_by('-created_at')
    return render(request, 'riwayat_penjemputan.html', {'penjemputan_list': penjemputan_list})


# ---- ADMIN VIEWS ----
def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != 'admin':
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


@admin_required
def admin_dashboard(request):
    total_nasabah = User.objects.filter(role='nasabah').count()
    total_transaksi = Transaksi.objects.count()
    total_sampah = Transaksi.objects.aggregate(total=Sum('berat_kg'))['total'] or 0
    total_minyak = float(total_sampah) * 0.5
    total_energi = float(total_sampah) * 2.0
    penjemputan_pending = Penjemputan.objects.filter(status='menunggu').count()

    # Last 7 days chart data
    today = date.today()
    chart_labels = []
    chart_data = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        chart_labels.append(d.strftime('%d %b'))
        berat = Transaksi.objects.filter(tanggal__date=d).aggregate(total=Sum('berat_kg'))['total'] or 0
        chart_data.append(float(berat))

    recent_penjemputan = Penjemputan.objects.select_related('nasabah', 'jenis_sampah').order_by('-created_at')[:10]
    recent_transaksi = Transaksi.objects.select_related('nasabah', 'jenis_sampah').order_by('-tanggal')[:10]

    # Composition pie data
    komposisi = []
    for h in HargaSampah.objects.all():
        berat = Transaksi.objects.filter(jenis_sampah=h).aggregate(t=Sum('berat_kg'))['t'] or 0
        if berat > 0:
            komposisi.append({'jenis': h.jenis, 'berat': float(berat)})

    return render(request, 'admin/dashboard.html', {
        'total_nasabah': total_nasabah,
        'total_transaksi': total_transaksi,
        'total_sampah': total_sampah,
        'total_minyak': total_minyak,
        'total_energi': total_energi,
        'penjemputan_pending': penjemputan_pending,
        'chart_labels': chart_labels,
        'chart_data': chart_data,
        'recent_penjemputan': recent_penjemputan,
        'recent_transaksi': recent_transaksi,
        'komposisi': komposisi,
    })


@admin_required
def admin_nasabah(request):
    nasabah_list = User.objects.filter(role='nasabah').order_by('-date_joined')
    return render(request, 'admin/nasabah.html', {'nasabah_list': nasabah_list})


@admin_required
def admin_penjemputan(request):
    penjemputan_list = Penjemputan.objects.select_related('nasabah', 'jenis_sampah').order_by('-created_at')
    return render(request, 'admin/penjemputan.html', {'penjemputan_list': penjemputan_list})


@admin_required
def admin_update_penjemputan(request, pk):
    p = get_object_or_404(Penjemputan, pk=pk)
    if request.method == 'POST':
        status = request.POST.get('status')
        berat_aktual = request.POST.get('berat_aktual')
        p.status = status
        p.save()
        if status == 'selesai' and berat_aktual:
            berat = float(berat_aktual)
            harga = p.jenis_sampah.harga_per_kg if p.jenis_sampah else 0
            total = int(berat * float(harga))
            t = Transaksi.objects.create(
                nasabah=p.nasabah,
                penjemputan=p,
                jenis_sampah=p.jenis_sampah,
                berat_kg=berat,
                harga_per_kg=harga,
                total=total,
                keterangan=f'Penjemputan #{p.pk}'
            )
            p.nasabah.saldo += total
            p.nasabah.save()
        messages.success(request, 'Status penjemputan diperbarui.')
    return redirect('admin_penjemputan')


@admin_required
def admin_transaksi(request):
    transaksi_list = Transaksi.objects.select_related('nasabah', 'jenis_sampah').order_by('-tanggal')
    return render(request, 'admin/transaksi.html', {'transaksi_list': transaksi_list})


@admin_required
def admin_harga(request):
    if request.method == 'POST':
        jenis = request.POST.get('jenis')
        harga = request.POST.get('harga')
        HargaSampah.objects.update_or_create(jenis=jenis, defaults={'harga_per_kg': harga})
        messages.success(request, 'Harga berhasil diperbarui.')
    harga_list = HargaSampah.objects.all()
    return render(request, 'admin/harga.html', {'harga_list': harga_list})
