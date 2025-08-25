from django import forms
from .models import Randevu

class RandevuForm(forms.ModelForm):
    class Meta:
        model = Randevu
        fields = ['egitim', 'tarih', 'saat', 'email', 'baslangic_saat', 'bitis_saat']
        widgets = {
            'tarih': forms.HiddenInput(),
            'saat': forms.HiddenInput(),
            'baslangic_saat': forms.HiddenInput(),
            'bitis_saat': forms.HiddenInput(),
        }