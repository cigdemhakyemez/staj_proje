from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import logout
from django.contrib import messages
from datetime import datetime, timedelta

from .forms import RandevuForm
from .models import Randevu

# 🔹 Saat listesi üretici (08:00 - 19:00 arası)
def saat_listesi_uret():
    return [f"{saat:02d}:00" for saat in range(8, 20)]

# 🔹 Yardımcı: Saat formatını otomatik algıla
def parse_saat(saat_str):
    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            return datetime.strptime(saat_str.strip(), fmt).time()
        except ValueError:
            continue
    raise ValueError("Saat formatı geçersiz")

# 🔹 Ana sayfa
def home(request):
    return render(request, 'randevu/home.html')

# 🔹 Giriş işlemi
def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        if email:
            request.session['email'] = email
            return redirect('randevu:randevu_yeni')
    return render(request, 'randevu/home.html')

# 🔹 Formu gösteren sayfa
def randevu_form_view(request):
    email = request.session.get("email")
    if not email:
        messages.warning(request, "Randevu oluşturmak için önce e-posta adresinizi girmeniz gerekir.")
        return redirect("randevu:home")

    form = RandevuForm(initial={'email': email})
    saatler = saat_listesi_uret()
    return render(request, 'randevu/randevu_form.html', {
        'form': form,
        'saatler': saatler
    })

# 🔹 Formu işleyen POST endpoint
@require_POST
def randevu_olustur(request):
    email = request.session.get("email")
    if not email:
        messages.warning(request, "Randevu oluşturmak için önce e-posta adresinizi girmeniz gerekir.")
        return redirect("randevu:home")

    form = RandevuForm(request.POST)
    if form.is_valid():
        randevu = form.save(commit=False)
        randevu.email = email
        randevu.save()
        return redirect("randevu:basarili_randevu", randevu_id=randevu.id)

    messages.error(request, "Form geçersiz. Lütfen tekrar deneyin.")
    return redirect("randevu:randevu_yeni")

# 🔹 AJAX: Uygun saatleri döner
def saatleri_getir(request):
    tarih_str = request.GET.get('tarih')
    egitim_suresi_str = request.GET.get('egitim_suresi')

    if not tarih_str or not egitim_suresi_str:
        return JsonResponse({'error': 'Eksik veri gönderildi'}, status=400)

    try:
        tarih = datetime.strptime(tarih_str, "%Y-%m-%d").date()
        egitim_suresi = int(egitim_suresi_str)

        saatler = []
        baslangic = datetime(tarih.year, tarih.month, tarih.day, 8, 0)
        bitis_sinir = datetime(tarih.year, tarih.month, tarih.day, 19, 0)

        while baslangic + timedelta(hours=egitim_suresi) <= bitis_sinir:
            bitis = baslangic + timedelta(hours=egitim_suresi)

            cakisan = Randevu.objects.filter(
                tarih=tarih,
                baslangic_saat__lt=bitis.strftime('%H:%M'),
                bitis_saat__gt=baslangic.strftime('%H:%M'),
                iptal_edildi=False
            )

            saatler.append({
                'saat': baslangic.strftime('%H:%M'),
                'bitis': bitis.strftime('%H:%M'),
                'uygun': not cakisan.exists()
            })

            baslangic += timedelta(minutes=30)

        return JsonResponse({'saatler': saatler})
    except Exception as e:
        print("Hata:", e)
        return JsonResponse({'error': 'Veri alınamadı'}, status=400)

# 🔹 Başarılı randevu ekranı
def basarili_randevu(request, randevu_id):
    randevu = get_object_or_404(Randevu, id=randevu_id)
    durum = "✅ Onaylandı" if randevu.onaylandi else "⏳ Onay bekliyor"

    mesaj_kullanici = f"""
Merhaba {randevu.email},

Randevunuz başarıyla oluşturuldu!

📚 Eğitim Türü: {randevu.egitim_turu}
📅 Tarih: {randevu.tarih.strftime('%d.%m.%Y')}
🕒 Saat: {randevu.baslangic_saat} - {randevu.bitis_saat}
📌 Durum: {durum}

Teşekkür ederiz!
"""

    mesaj_sirket = f"""
Yeni bir randevu talebi alındı:

📧 Kullanıcı: {randevu.email}
📚 Eğitim Türü: {randevu.egitim_turu}
📅 Tarih: {randevu.tarih.strftime('%d.%m.%Y')}
🕒 Saat: {randevu.baslangic_saat} - {randevu.bitis_saat}
📌 Durum: {'Onaylandı' if randevu.onaylandi else 'Onay bekliyor'}

Lütfen kontrol edin.
"""

    send_mail(
        subject="Randevunuz Oluşturuldu",
        message=mesaj_kullanici,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[randevu.email],
        fail_silently=False
    )

    send_mail(
        subject="Yeni Randevu Talebi Geldi",
        message=mesaj_sirket,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[settings.COMPANY_EMAIL],
        fail_silently=False
    )

    return render(request, 'randevu/basarili.html', {'randevu': randevu})

# 🔹 Kullanıcının randevuları (son alınan en üstte)
def randevularim(request):
    email = request.session.get("email")
    if not email:
        messages.warning(request, "Randevularınızı görmek için önce e-posta adresinizi girmeniz gerekir.")
        return redirect("randevu:home")

    randevular = Randevu.objects.filter(email=email, iptal_edildi=False).order_by("-tarih", "-baslangic_saat")
    return render(request, "randevu/randevularim.html", {
        "randevular": randevular,
        "email": email
    })

# 🔹 Randevu iptali
@require_POST
def randevu_iptal(request, randevu_id):
    randevu = get_object_or_404(Randevu, id=randevu_id)
    randevu.iptal_edildi = True
    randevu.save()
    messages.success(request, "Randevunuz başarıyla iptal edildi.")
    return redirect("randevu:randevularim")

# 🔹 Çıkış işlemi
def cikis_yap(request):
    logout(request)
    return render(request, "randevu/cikis.html")

# 🔹 Mail ile giriş yönlendirme
def mail_giris(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        hedef = request.POST.get('hedef')

        request.session['email'] = email

        if hedef == 'yeni':
            return redirect('randevu:randevu_yeni')
        elif hedef == 'liste':
            return redirect('randevu:randevularim')
        else:
            return redirect('randevu:home')

    return render(request, 'randevu/mail-giris.html')