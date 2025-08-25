from django.db import models

class Randevu(models.Model):
    # 🔹 Eğitim türü seçenekleri
    EGITIM_SECENEKLERI = [
        ("Python", "Python"),
        ("Web Tasarımı", "Web Tasarımı"),
        ("Veri Analizi", "Veri Analizi"),
    ]

    # 🔸 Eğitim bilgileri
    egitim_turu = models.CharField(
        max_length=100,
        choices=EGITIM_SECENEKLERI,
        null=True,
        blank=True,
        verbose_name="Eğitim Türü"
    )
    egitim_suresi = models.IntegerField(
        null=True,
        blank=True,
        verbose_name="Eğitim Süresi (saat)"
    )

    # 🔸 Zaman bilgileri
    tarih = models.DateField(verbose_name="Tarih")
    baslangic_saat = models.TimeField(verbose_name="Başlangıç Saati")
    bitis_saat = models.TimeField(verbose_name="Bitiş Saati")

    # 🔸 Kullanıcı bilgisi
    email = models.EmailField(verbose_name="E-posta")

    # 🔸 Durum bilgileri
    onaylandi = models.BooleanField(default=False, verbose_name="Onaylandı mı?")
    iptal_edildi = models.BooleanField(default=False, verbose_name="İptal Edildi mi?")

    def __str__(self):
        return f"{self.tarih} - {self.egitim_turu} ({self.baslangic_saat}-{self.bitis_saat})"

    class Meta:
        verbose_name = "Randevu"
        verbose_name_plural = "Randevular"
        ordering = ["-tarih", "baslangic_saat"]

