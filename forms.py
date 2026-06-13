from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Penjemputan, HargaSampah

WAKTU_CHOICES = [
    ('08:00 - 10:00', '08:00 - 10:00'),
    ('10:00 - 12:00', '10:00 - 12:00'),
    ('13:00 - 15:00', '13:00 - 15:00'),
    ('15:00 - 17:00', '15:00 - 17:00'),
]

class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, label='Nama Depan')
    last_name = forms.CharField(max_length=50, label='Nama Belakang')
    phone = forms.CharField(max_length=20, label='No. HP')
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), label='Alamat Lengkap')

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'phone', 'address', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.phone = self.cleaned_data['phone']
        user.address = self.cleaned_data['address']
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    username = forms.CharField(label='Username')
    password = forms.CharField(widget=forms.PasswordInput, label='Password')


class PenjemputanForm(forms.ModelForm):
    waktu = forms.ChoiceField(choices=WAKTU_CHOICES, label='Pilih Waktu')

    class Meta:
        model = Penjemputan
        fields = ['nama_lengkap', 'alamat_lengkap', 'tanggal', 'waktu', 'estimasi_berat', 'jenis_sampah']
        widgets = {
            'tanggal': forms.DateInput(attrs={'type': 'date'}),
            'alamat_lengkap': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'nama_lengkap': 'Nama Lengkap',
            'alamat_lengkap': 'Alamat Lengkap',
            'tanggal': 'Pilih Tanggal',
            'estimasi_berat': 'Estimasi Berat (Kg)',
            'jenis_sampah': 'Jenis Sampah',
        }
