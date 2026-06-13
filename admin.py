from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, HargaSampah, Penjemputan, Transaksi, PenarikanSaldo

admin.site.register(User, UserAdmin)
admin.site.register(HargaSampah)
admin.site.register(Penjemputan)
admin.site.register(Transaksi)
admin.site.register(PenarikanSaldo)
