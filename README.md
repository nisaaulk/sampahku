# SampahKu – Aplikasi Pengelolaan Sampah Plastik

Aplikasi digital berbasis komunitas untuk menghubungkan masyarakat dengan Bank Sampah RekanNusantara.

## Cara Menjalankan

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Migrasi database
python manage.py migrate

# 3. Buat data awal (opsional)
python manage.py shell < seed.py

# 4. Jalankan server
python manage.py runserver
```

## Akun Demo
- **Admin:** username `admin` / password `admin123`
- **Nasabah:** username `nasabah` / password `nasabah123`

## Fitur
### Nasabah
- Registrasi & Login
- Lihat Harga Sampah Hari Ini
- Minta Penjemputan Sampah
- Riwayat Penjemputan
- Saldo & Riwayat Transaksi
- Tarik Saldo

### Admin (Bank Sampah)
- Dashboard dengan statistik & grafik
- Kelola Nasabah
- Proses Penjemputan (update status + input berat aktual)
- Riwayat Transaksi
- Atur Harga Sampah
