from datetime import datetime, timedelta, time
from .models import Egitim, Randevu
import holidays

# 🔒 Hafta sonu ve resmi tatil kontrolü
def tarih_pasif_mi(tarih):
    tr_tatiller = holidays.Turkey(year=tarih.year)
    hafta_sonu = tarih.weekday() in [5, 6]  # Cumartesi = 5, Pazar = 6
    resmi_tatil = tarih in tr_tatiller
    return hafta_sonu or resmi_tatil

# 🕒 Uygun saat aralıklarını hesapla
def saat_hesapla(tarih, egitim_id):
    if tarih_pasif_mi(tarih):
        return []  # Hafta sonu veya resmi tatilse hiç saat sunma

    try:
        egitim = Egitim.objects.get(id=egitim_id)
    except Egitim.DoesNotExist:
        return []

    dolu_randevular = Randevu.objects.filter(tarih=tarih)
    uygunlar = []

    saat = datetime.combine(tarih, time(8, 0))
    bitis = datetime.combine(tarih, time(17, 0))
    egitim_suresi = timedelta(hours=egitim.sure)

    while saat + egitim_suresi <= bitis:
        baslangic = saat
        bitis_saat = saat + egitim_suresi

        çakışıyor = False
        for r in dolu_randevular:
            r_baslangic = datetime.combine(tarih, datetime.strptime(r.baslangic_saat, "%H:%M").time())
            r_bitis = datetime.combine(tarih, datetime.strptime(r.bitis_saat, "%H:%M").time())

            if baslangic < r_bitis and bitis_saat > r_baslangic:
                çakışıyor = True
                break

        if not çakışıyor:
            uygunlar.append(f"{baslangic.strftime('%H:%M')} - {bitis_saat.strftime('%H:%M')}")

        saat += timedelta(minutes=30)

    return uygunlar
