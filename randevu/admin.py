from django.contrib import admin
from django.core.mail import send_mail
from django.conf import settings
from .models import Randevu

@admin.register(Randevu)
class RandevuAdmin(admin.ModelAdmin):
    list_display = ('egitim_turu', 'tarih', 'baslangic_saat', 'bitis_saat', 'email', 'onaylandi')
    list_filter = ('egitim_turu', 'tarih', 'onaylandi')
    search_fields = ('email',)
    actions = ['randevuyu_onayla']

    def randevuyu_onayla(self, request, queryset):
        onaylanan_sayisi = 0

        for randevu in queryset:
            if not randevu.onaylandi:
                randevu.onaylandi = True
                randevu.save()
                onaylanan_sayisi += 1

                try:
                    send_mail(
                        subject='✅ Randevunuz Onaylandı',
                        message=(
                            f"Merhaba {randevu.email},\n\n"
                            f"{randevu.egitim_turu} eğitimi için oluşturduğunuz randevu talebi onaylandı.\n\n"
                            f"📅 Tarih: {randevu.tarih.strftime('%d.%m.%Y')}\n"
                            f"🕒 Saat: {randevu.baslangic_saat} - {randevu.bitis_saat}\n\n"
                            "📍 Eğitim detayları ve bağlantı bilgileri randevu günü e-posta ile paylaşılacaktır.\n\n"
                            "Herhangi bir sorunuz varsa bu e-posta üzerinden bizimle iletişime geçebilirsiniz.\n\n"
                            "İyi çalışmalar dileriz,\n"
                            "Eğitim Ekibi"
                        ),
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[randevu.email],
                        fail_silently=False,
                    )
                except Exception as e:
                    self.message_user(request, f"❌ E-posta gönderilemedi: {e}", level='error')

        self.message_user(
            request,
            f"{onaylanan_sayisi} randevu başarıyla onaylandı ve e-posta gönderildi.",
            level='success'
        )

    randevuyu_onayla.short_description = "Seçilen randevuları onayla ve kullanıcıya e-posta gönder"

