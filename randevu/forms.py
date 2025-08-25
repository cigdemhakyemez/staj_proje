from django import forms
from .models import Randevu
from datetime import datetime

class RandevuForm(forms.ModelForm):
    saat_araligi = forms.CharField(widget=forms.HiddenInput())  
    egitim_suresi = forms.IntegerField(widget=forms.HiddenInput(), required=False)  

    class Meta:
        model = Randevu
        fields = ['egitim_turu', 'tarih', 'email']

    # 🔹 Yardımcı: Saat formatını esnek şekilde ayrıştır
    def parse_saat(self, saat_str):
        saat_str = saat_str.strip().replace(".", ":")
        for fmt in ("%H:%M:%S", "%H:%M"):
            try:
                return datetime.strptime(saat_str, fmt).time()
            except ValueError:
                continue
        raise ValueError(f"Saat formatı geçersiz: {saat_str}")

    def clean(self):
        cleaned_data = super().clean()
        egitim = cleaned_data.get('egitim_turu')
        tarih = cleaned_data.get('tarih')
        email = cleaned_data.get('email')
        saat_araligi = self.data.get('saat_araligi')
        egitim_suresi = self.data.get('egitim_suresi')

        # 🔸 Zorunlu alan kontrolü
        if not egitim or not tarih or not email or not saat_araligi:
            raise forms.ValidationError("Eğitim türü, tarih, saat aralığı ve e-posta zorunludur.")

        # 🔸 Saat aralığını ayrıştır
        try:
            baslangic_str, bitis_str = saat_araligi.split(" - ")
            baslangic_saat = self.parse_saat(baslangic_str)
            bitis_saat = self.parse_saat(bitis_str)
            baslangic_dt = datetime.combine(tarih, baslangic_saat)
            bitis_dt = datetime.combine(tarih, bitis_saat)
        except Exception:
            raise forms.ValidationError("Saat aralığı geçersiz veya eksik.")

        # 🔸 Çakışma kontrolü
        for r in Randevu.objects.filter(tarih=tarih, iptal_edildi=False):
            try:
                r_baslangic = datetime.combine(r.tarih, r.baslangic_saat)
                r_bitis = datetime.combine(r.tarih, r.bitis_saat)
            except TypeError:
                continue  # Veritabanında bozuk veri varsa atla

            if baslangic_dt < r_bitis and bitis_dt > r_baslangic:
                raise forms.ValidationError("Seçilen saat aralığı başka bir randevu ile çakışıyor.")

        # 🔸 Temizlenmiş verileri ekle
        cleaned_data.update({
            'baslangic_saat': baslangic_saat,
            'bitis_saat': bitis_saat,
            'egitim_suresi': egitim_suresi
        })

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)

        # 🔒 Saat verisi string gelirse dönüştür
        baslangic_raw = self.cleaned_data.get('baslangic_saat')
        bitis_raw = self.cleaned_data.get('bitis_saat')

        instance.baslangic_saat = (
            self.parse_saat(baslangic_raw) if isinstance(baslangic_raw, str) else baslangic_raw
        )
        instance.bitis_saat = (
            self.parse_saat(bitis_raw) if isinstance(bitis_raw, str) else bitis_raw
        )

        instance.egitim_suresi = self.cleaned_data.get('egitim_suresi')

        if commit:
            instance.save()
        return instance

