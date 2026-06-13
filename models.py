from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class User(AbstractUser):
    ROLE_CHOICES = [('nasabah', 'Nasabah'), ('admin', 'Admin')]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='nasabah')
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    saldo = models.DecimalField(max_digits=12, decimal_places=0, default=0)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"


class HargaSampah(models.Model):
    JENIS_CHOICES = [
        ('PET', 'PET (Botol Plastik)'),
        ('HDPE', 'HDPE (Plastik Keras)'),
        ('PP', 'PP (Plastik PP)'),
        ('LDPE', 'LDPE (Plastik Kresek)'),
        ('PVC', 'PVC'),
        ('PS', 'PS (Styrofoam)'),
        ('Campuran', 'Campuran'),
    ]
    jenis = models.CharField(max_length=20, choices=JENIS_CHOICES, unique=True)
    harga_per_kg = models.DecimalField(max_digits=10, decimal_places=0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.jenis} - Rp {self.harga_per_kg}/kg"


class Penjemputan(models.Model):
    STATUS_CHOICES = [
        ('menunggu', 'Menunggu'),
        ('dijemput', 'Dijemput'),
        ('selesai', 'Selesai'),
        ('dibatalkan', 'Dibatalkan'),
    ]
    nasabah = models.ForeignKey(User, on_delete=models.CASCADE, related_name='penjemputan')
    nama_lengkap = models.CharField(max_length=100)
    alamat_lengkap = models.TextField()
    tanggal = models.DateField()
    waktu = models.CharField(max_length=20)
    estimasi_berat = models.DecimalField(max_digits=8, decimal_places=2)
    jenis_sampah = models.ForeignKey(HargaSampah, on_delete=models.SET_NULL, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='menunggu')
    catatan = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Penjemputan #{self.pk} - {self.nasabah.username} ({self.status})"


class Transaksi(models.Model):
    TIPE_CHOICES = [('masuk', 'Masuk'), ('keluar', 'Keluar')]
    nasabah = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transaksi')
    penjemputan = models.ForeignKey(Penjemputan, on_delete=models.SET_NULL, null=True, blank=True)
    jenis_sampah = models.ForeignKey(HargaSampah, on_delete=models.SET_NULL, null=True)
    berat_kg = models.DecimalField(max_digits=8, decimal_places=2)
    harga_per_kg = models.DecimalField(max_digits=10, decimal_places=0)
    total = models.DecimalField(max_digits=12, decimal_places=0)
    tipe = models.CharField(max_length=10, choices=TIPE_CHOICES, default='masuk')
    tanggal = models.DateTimeField(default=timezone.now)
    keterangan = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"Transaksi #{self.pk} - {self.nasabah.username} - Rp {self.total}"


class PenarikanSaldo(models.Model):
    STATUS_CHOICES = [('menunggu', 'Menunggu'), ('diproses', 'Diproses'), ('selesai', 'Selesai')]
    nasabah = models.ForeignKey(User, on_delete=models.CASCADE, related_name='penarikan')
    jumlah = models.DecimalField(max_digits=12, decimal_places=0)
    metode = models.CharField(max_length=50, default='Transfer Bank')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='menunggu')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Penarikan #{self.pk} - {self.nasabah.username} - Rp {self.jumlah}"
