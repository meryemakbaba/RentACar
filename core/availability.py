from datetime import datetime


def _to_date(d: str) -> datetime:
    return datetime.strptime(d, "%Y-%m-%d")


def ranges_overlap(a1: str, a2: str, b1: str, b2: str) -> bool:
    A1 = _to_date(a1)
    A2 = _to_date(a2)
    B1 = _to_date(b1)
    B2 = _to_date(b2)
    return A1 <= B2 and B1 <= A2


def is_vehicle_available(plaka: str, baslangic: str, bitis: str) -> bool:

    #Verilen tarih aralığında araç uygun mu?


    if not (repo.validate_date(baslangic) and repo.validate_date(bitis)):
        return False

    bas_new = datetime.strptime(baslangic, "%Y-%m-%d")
    bit_new = datetime.strptime(bitis, "%Y-%m-%d")

    if bit_new < bas_new:
        return False

    reservations = repo.load_reservations(plaka)

    for r in reservations:
        if r.get("iptal") is True:
            continue

        if r.get("teslim_alindi") is True and r.get("teslim_edildi") is False:
            return False

        if r.get("teslim_edildi") is True:
            continue

        bs = r.get("baslangic")
        bt = r.get("bitis")

        if not (repo.validate_date(bs) and repo.validate_date(bt)):
            continue

        bas_old = datetime.strptime(bs, "%Y-%m-%d")
        bit_old = datetime.strptime(bt, "%Y-%m-%d")

        # tarih çakışması varsa araç dolu
        if bas_old <= bit_new and bas_new <= bit_old:
            return False

    return True


from typing import Optional


def get_vehicle_today_status(plaka: str, today: Optional[str] = None) -> str:
    v = repo.get_vehicle(plaka)
    if not v:
        return "bilinmiyor"

    if v.durum in ("bakımda", "pasif"):
        return v.durum

    if today is None:
        today = datetime.now().strftime("%Y-%m-%d")

    for r in repo.load_reservations(plaka=plaka):
        if r.get("iptal"):
            continue


        if r.get("teslim_alindi") and not r.get("teslim_edildi"):
            return "müşteride"

        if (
            r.get("teslim_alindi") is False
            and r.get("baslangic") <= today <= r.get("bitis")
        ):
            return "rezerve"

    return "müsait"



from typing import List
from models import Vehicle
import data_handler as repo


def get_available_vehicles(
    baslangic: str,
    bitis: str
) -> List[Vehicle]:
    """
    Verilen tarih aralığında KİRALANABİLİR araçları döndürür.

    - bakımdaki araçlar
    - müşteride olan araçlar
    - tarih çakışması olan rez varsa  gelmez
    """

    vehicles = repo.load_data()
    available: List[Vehicle] = []

    for v in vehicles:
        # statik durum engelleri
        if v.durum in ("bakımda", "pasif"):
            continue

        # tarih aralığında uygun mu?
        if is_vehicle_available(v.plaka, baslangic, bitis):
            available.append(v)

    return available
