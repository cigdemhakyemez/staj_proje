from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

app_name = 'randevu'

urlpatterns = [
    # 🔹 Ana sayfa
    path('', views.home, name='home'),

    # 🔹 Giriş işlemi
    path('giris/', views.login_view, name='login'),

    # 🔹 Yeni randevu form ekranı
    path('randevu-yeni/', views.randevu_form_view, name='randevu_yeni'),

    # 🔹 Randevu oluşturma işlemi
    path('randevu-olustur/', views.randevu_olustur, name='randevu_olustur'),

    # 🔹 AJAX ile saatleri getirme
    path('saatleri-getir/', views.saatleri_getir, name='saatleri_getir'),

    # 🔹 Randevu başarı ekranı
    path('basarili/<int:randevu_id>/', views.basarili_randevu, name='basarili_randevu'),

    # 🔹 Kullanıcının randevuları
    path('randevularim/', views.randevularim, name='randevularim'),

    # 🔹 Randevu iptali
    path('iptal/<int:randevu_id>/', views.randevu_iptal, name='randevu_iptal'),

    # 🔹 Çıkış işlemi
    path('cikis/', views.cikis_yap, name='cikis'),

    # 🔹 E-posta giriş sayfası
    path('mail-giris/', views.mail_giris, name='mail_giris'),
]