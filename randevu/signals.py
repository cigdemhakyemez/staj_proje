from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Randevu
from django.core.mail import send_mail

@receiver(post_save, sender=Randevu)
def randevu_onay_mail(sender, instance, created, **kwargs):
    # Yeni oluşturulmadıysa ve onaylandıysa
    if not created and instance.onaylandi:
        send_mail(
            subject="✅ Randevunuz Onaylandı",
            message=f"""
Merhaba,

Web Tasarımı eğitim randevunuz onaylandı!

📅 Tarih: {instance.tarih}
🕒 Saat: {instance.baslangic_saat} - {instance.bitis_saat}

Görüşmek üzere!
""",
            from_email="sistem@ornek.com",
            recipient_list=[instance.email],
            fail_silently=False,
        )
