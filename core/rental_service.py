from datetime import datetime
from typing import List, Optional, Dict

import data_handler as repo
from core.availability import is_vehicle_available


#REZERVASYON OLUŞTURMA

def create_reservation(plaka: str, kiralayan: str, telefon: str, baslangic: str, bitis: str) -> bool:
    v = repo.get_vehicle(plaka)
    if not v or not kiralayan.strip(): return False
    if not (repo.validate_date(baslangic) and repo.validate_date(bitis)): return False


    ucret = v.ucret

    d1 = datetime.strptime(baslangic, "%Y-%m-%d")
    d2 = datetime.strptime(bitis, "%Y-%m-%d")

    if d2 < d1: return False

    if not is_vehicle_available(plaka, baslangic, bitis): return False

    gun_sayisi = (d2 - d1).days + 1
    toplam_ucret = float(gun_sayisi * ucret)

    record = {
        "id": repo.new_reservation_id(),
        "plaka": v.plaka,
        "marka": v.marka,
        "model": v.model,
        "kiralayan": kiralayan.strip(),
        "telefon": telefon.strip(),
        "baslangic": baslangic,
        "bitis": bitis,
        "gun_sayisi": gun_sayisi,
        "gunluk_ucret": ucret,
        "toplam_ucret": toplam_ucret,
        "teslim_alindi": False,
        "teslim_edildi": False,
        "iptal": False,
        "kayit_zamani": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    return repo.append_reservation(record)


#  İPTAL / TESLİM ALMA / İADE

def cancel_reservation(reservation_id: str) -> bool:
    return repo.update_reservation(reservation_id, iptal=True)


def mark_picked_up(reservation_id: str) -> bool:
    return repo.update_reservation(
        reservation_id,
        teslim_alindi=True,
        teslim_alma_zamani=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )


def calculate_return_price(reservation_id: str) -> dict:
    records = repo.load_reservations()
    today = datetime.now().strftime("%Y-%m-%d")

    for r in records:
        if r.get("id") == reservation_id:
            baslangic = r.get("baslangic")
            # Günlük ücret kayıtlı değilse toplam/gün'den bulmaya çalış
            gunluk = r.get("gunluk_ucret")
            if not gunluk:
                gunluk = float(r.get("toplam_ucret", 0)) / max(int(r.get("gun_sayisi", 1)), 1)

            # Tarih farkı (Bugüne göre)
            d_start = datetime.strptime(baslangic, "%Y-%m-%d")
            d_today = datetime.strptime(today, "%Y-%m-%d")

            new_days = (d_today - d_start).days + 1
            if new_days < 1: new_days = 1  # Minimum 1 gün

            new_total = float(new_days * float(gunluk))

            return {
                "old_total": r.get("toplam_ucret"),
                "new_total": new_total,
                "days": new_days,
                "late": d_today > datetime.strptime(r.get("bitis"), "%Y-%m-%d")
            }
    return {}


def mark_returned(reservation_id: str) -> bool:
    records = repo.load_reservations()
    today = datetime.now().strftime("%Y-%m-%d")
    now_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for r in records:
        if r.get("id") == reservation_id:
            calc = calculate_return_price(reservation_id)

            if calc:
                r["bitis"] = today  # Bitiş tarihini bugüne çek
                r["gun_sayisi"] = calc["days"]
                r["toplam_ucret"] = calc["new_total"]  # Fiyatı güncelle

            r["teslim_edildi"] = True
            r["teslim_etme_zamani"] = now_ts

            # Aracı boşa çıkar
            repo.update_vehicle(r["plaka"], durum="müsait")

            return repo.save_reservations(records)
    return False


#DASHBOARD MANTIĞI

def list_today_dashboard(today: Optional[str] = None) -> Dict[str, List[Dict]]:
    if today is None:
        today = datetime.now().strftime("%Y-%m-%d")

    records = repo.load_reservations()
    today_dt = datetime.strptime(today, "%Y-%m-%d")

    active = []  # Şu an müşteride (Sorunsuz)
    pickups = []  # Bugün teslim alınacak
    overdue = []  # GECİKENLER (Kırmızı Alarm)

    for r in records:
        if r.get("iptal") or r.get("teslim_edildi"):
            continue

        bs = r.get("baslangic")
        bt = r.get("bitis")

        if not (repo.validate_date(bs) and repo.validate_date(bt)): continue

        bs_dt = datetime.strptime(bs, "%Y-%m-%d")
        bt_dt = datetime.strptime(bt, "%Y-%m-%d")

        # DURUM 1: Araç henüz teslim alınmamış
        if not r.get("teslim_alindi"):
            if bs_dt <= today_dt:
                # Bitiş tarihi geçtiyse ve hala alınmadıysa -> GECİKMİŞ!
                if bt_dt < today_dt:
                    r["status_note"] = "GELMEDİ (Süre Doldu)"
                    overdue.append(r)
                else:
                    pickups.append(r)

        # DURUM 2: Araç müşteride
        else:
            if bt_dt <= today_dt:
                if bt_dt < today_dt:
                    r["status_note"] = "İADE GECİKTİ"
                    overdue.append(r)  # Gecikmiş iade
                else:
                    active.append(r)  # Bugün iade edilecek
            else:
                active.append(r)  # İade tarihine daha var

    return {
        "overdue": overdue,
        "pickups": pickups,
        "returns": active
    }


def load_rental_history(plaka: Optional[str] = None) -> List[Dict]:
    return repo.load_rental_history(plaka)


def get_future_reservations(plaka: str) -> List[Dict]:
    return repo.get_future_reservations(plaka)


def list_completed_history(
        from_date: Optional[str] = None,
        to_date: Optional[str] = None
) -> List[Dict]:
    """
    Geçmiş rezervasyonlar (geri alınmış araçlar)
    """
    return repo.query_reservations(
        mode="completed",
        from_date=from_date,
        to_date=to_date,
    )


def list_future_reservations(
        from_date: Optional[str] = None,
        to_date: Optional[str] = None
) -> List[Dict]:
    """
    İleri tarihli rezervasyonlar
    """
    return repo.query_reservations(
        mode="future",
        from_date=from_date,
        to_date=to_date,
    )