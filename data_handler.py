"""
RentACar Sistemi

- Araç verileri: data/araclar.json
- Rezervasyonlar: data/history.json
- Fotoğraflar: data/images/

Bu dosya repo katmanıdır: JSON okur-yazar + basit sorgular.
İş mantığı core içinde.
"""

import json
import os
from datetime import datetime
from typing import List, Optional, Dict, Any

from models import Vehicle
from logger_util import log_exception, log_error

#dizin ayarlama
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

IMAGES_DIR = os.path.join(DATA_DIR, "images")
os.makedirs(IMAGES_DIR, exist_ok=True)

ARACLAR_FILE = os.path.join(DATA_DIR, "araclar.json")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")


# json yardımcı
def _read_json(path: str):
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        log_exception(f"JSON okuma hatası: {path}")
        return []


def _write_json(path: str, data) -> bool:
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        log_exception(f"JSON yazma hatası: {path}")
        return False


#araçlar
def load_data() -> List[Vehicle]:
    raw_list = _read_json(ARACLAR_FILE)
    vehicles: List[Vehicle] = []
    for item in raw_list:
        try:
            vehicles.append(Vehicle.from_dict(item))
        except Exception:
            log_exception("Vehicle.from_dict sırasında hata")
    return vehicles


def save_data(vehicles: List[Vehicle]) -> bool:
    data = [v.to_dict() for v in vehicles]
    return _write_json(ARACLAR_FILE, data)


def add_vehicle(plaka: str, marka: str, model: str, ucret: float, foto: str) -> bool:
    try:
        vehicles = load_data()
        for v in vehicles:
            if v.plaka == plaka:
                log_error(f"Aynı plaka ile araç eklenmeye çalışıldı: {plaka}")
                return False

        new_vehicle = Vehicle(
            plaka=plaka,
            marka=marka,
            model=model,
            ucret=ucret,
            foto=foto,
            durum="müsait"
        )
        vehicles.append(new_vehicle)
        return save_data(vehicles)
    except Exception:
        log_exception("add_vehicle sırasında hata")
        return False


def update_vehicle(plaka: str, **kwargs) -> bool:
    try:
        vehicles = load_data()
        updated = False
        for v in vehicles:
            if v.plaka == plaka:
                for key, value in kwargs.items():
                    if hasattr(v, key):
                        setattr(v, key, value)
                updated = True
                break

        if not updated:
            log_error(f"Güncellenecek araç bulunamadı: {plaka}")
            return False

        return save_data(vehicles)
    except Exception:
        log_exception("update_vehicle sırasında hata")
        return False


def delete_vehicle(plaka: str, delete_image: bool = False) -> bool:
    try:
        vehicles = load_data()
        victim = None
        for v in vehicles:
            if v.plaka == plaka:
                victim = v
                break

        new_list = [v for v in vehicles if v.plaka != plaka]
        ok = save_data(new_list)

        if ok and delete_image and victim and victim.foto and os.path.exists(victim.foto):
            try:
                os.remove(victim.foto)
            except Exception:
                log_exception("Araç fotoğrafı silinemedi")

        return ok
    except Exception:
        log_exception("delete_vehicle sırasında hata")
        return False


def get_vehicle(plaka: str) -> Optional[Vehicle]:
    try:
        for v in load_data():
            if v.plaka == plaka:
                return v
        return None
    except Exception:
        log_exception("get_vehicle sırasında hata")
        return None


#tarih ve fiyat

def validate_date(date_string: str) -> bool:
    try:
        datetime.strptime(date_string, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def calculate_rental_cost(baslangic: str, bitis: str, gunluk_ucret: float) -> float:
    try:
        baslangic_tarih = datetime.strptime(baslangic, "%Y-%m-%d")
        bitis_tarih = datetime.strptime(bitis, "%Y-%m-%d")
        if bitis_tarih < baslangic_tarih:
            return 0.0
        gun_sayisi = (bitis_tarih - baslangic_tarih).days + 1
        return float(gun_sayisi * float(gunluk_ucret))
    except Exception:
        log_exception("calculate_rental_cost hatası")
        return 0.0


#history.json
def new_reservation_id() -> str:
    return datetime.now().strftime("%Y%m%d%H%M%S%f")


def load_reservations(plaka: Optional[str] = None) -> List[Dict[str, Any]]:
    data = _read_json(HISTORY_FILE)
    if plaka:
        data = [x for x in data if x.get("plaka") == plaka]
    return data


def save_reservations(records: List[Dict[str, Any]]) -> bool:
    return _write_json(HISTORY_FILE, records)


def append_reservation(record: Dict[str, Any]) -> bool:
    try:
        data = load_reservations()
        data.append(record)
        return save_reservations(data)
    except Exception:
        log_exception("append_reservation hatası")
        return False


def update_reservation(reservation_id: str, **kwargs) -> bool:
    try:
        data = load_reservations()
        updated = False
        for r in data:
            if r.get("id") == reservation_id:
                r.update(kwargs)
                updated = True
                break
        if not updated:
            log_error(f"Rezervasyon bulunamadı: {reservation_id}")
            return False
        return save_reservations(data)
    except Exception:
        log_exception("update_reservation hatası")
        return False


def delete_reservation(reservation_id: str) -> bool:
    try:
        data = load_reservations()
        new_list = [r for r in data if r.get("id") != reservation_id]
        return save_reservations(new_list)
    except Exception:
        log_exception("delete_reservation hatası")
        return False


def load_rental_history(plaka: Optional[str] = None) -> List[Dict[str, Any]]:
    return query_reservations(mode="completed", plaka=plaka)


def get_future_reservations(plaka: str) -> List[Dict[str, Any]]:
    return query_reservations(mode="future", plaka=plaka)


def query_reservations(
    mode: str,
    plaka: Optional[str] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None
) -> List[Dict[str, Any]]:

    try:
        records = load_reservations(plaka=plaka)

        today = datetime.now().strftime("%Y-%m-%d")

        def in_range(r: Dict[str, Any]) -> bool:
            # filtre yoksa True
            if not from_date and not to_date:
                return True
            # kayıt aralığı
            bs = r.get("baslangic", "")
            bt = r.get("bitis", "")
            if not (validate_date(bs) and validate_date(bt)):
                return False

            # Seçilen tarih aralığı ile çakışma
            f = from_date if from_date else bs
            t = to_date if to_date else bt
            if from_date and not validate_date(from_date):
                return True
            if to_date and not validate_date(to_date):
                return True

            # overlap kontrolü
            a1 = datetime.strptime(bs, "%Y-%m-%d")
            a2 = datetime.strptime(bt, "%Y-%m-%d")
            b1 = datetime.strptime(f, "%Y-%m-%d")
            b2 = datetime.strptime(t, "%Y-%m-%d")
            return a1 <= b2 and b1 <= a2

        out = []
        for r in records:
            if mode == "completed":
                if r.get("iptal") is True:
                    continue
                if r.get("teslim_edildi") is not True:
                    continue
                if not in_range(r):
                    continue
                out.append(r)

            elif mode == "future":
                if r.get("iptal") is True:
                    continue
                if not validate_date(r.get("baslangic", "")):
                    continue
                if r["baslangic"] <= today:
                    continue
                if not in_range(r):
                    continue
                out.append(r)

            elif mode == "all":
                if not in_range(r):
                    continue
                out.append(r)

        # sıralama
        def keyfun(x):
            return (x.get("baslangic", ""), x.get("kayit_zamani", ""))
        out.sort(key=keyfun, reverse=(mode in ("completed",)))
        return out

    except Exception:
        log_exception("query_reservations hatası")
        return []


def dashboard_lists(today: str):
    records = load_reservations()

    today_dt = datetime.strptime(today, "%Y-%m-%d")

    active = []     # şu anda müşteride
    pickups = []    # teslim alınması gerekenler
    overdue = []    # gecikenler

    for r in records:
        if r.get("iptal"):
            continue

        bs = r.get("baslangic")
        bt = r.get("bitis")

        if not (validate_date(bs) and validate_date(bt)):
            continue

        bs_dt = datetime.strptime(bs, "%Y-%m-%d")
        bt_dt = datetime.strptime(bt, "%Y-%m-%d")

        # şu an müşteride
        if r.get("teslim_alindi") and not r.get("teslim_edildi"):
            if bt_dt < today_dt:
                overdue.append(r)
            else:
                active.append(r)

        #teslim alıması gereken
        elif not r.get("teslim_alindi") and bs_dt <= today_dt:
            pickups.append(r)

    return {
        "active": active,
        "pickups": pickups,
        "overdue": overdue
    }
