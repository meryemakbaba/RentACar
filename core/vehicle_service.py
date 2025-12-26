from typing import List, Optional
from models import Vehicle

# araç listeleme
def list_vehicles() -> List[Vehicle]:
    return repo.load_data()


def get_vehicle(plaka: str) -> Optional[Vehicle]:
    return repo.get_vehicle(plaka)


#ekleme
def add_vehicle(
    plaka: str,
    marka: str,
    model: str,
    ucret: float,
    foto: str
) -> bool:
    return repo.add_vehicle(
        plaka=plaka,
        marka=marka,
        model=model,
        ucret=ucret,
        foto=foto
    )


# güncelleme
def update_vehicle(plaka: str, **kwargs) -> bool:
    return repo.update_vehicle(plaka, **kwargs)


def change_vehicle_status(plaka: str, new_status: str) -> bool:

    if new_status not in ("müsait", "kirada", "bakımda"):
        return False

    return repo.update_vehicle(plaka, durum=new_status)


from datetime import datetime
import data_handler as repo


def get_vehicle_today_status(plaka: str) -> str:

    vehicle = repo.get_vehicle(plaka)
    if not vehicle:
        return "bilinmiyor"

    # Manuel bakım durumu
    if vehicle.durum == "bakımda":
        return "bakımda"

    today = datetime.now().strftime("%Y-%m-%d")
    reservations = repo.load_reservations(plaka)

    for r in reservations:
        if r.get("iptal") is True:
            continue

        if not r.get("teslim_alindi"):
            continue

        if r.get("teslim_edildi"):
            continue

        # aktif kiralama mı?
        if r["baslangic"] <= today <= r["bitis"]:
            return "kirada"

    return "müsait"


#silme
def delete_vehicle(plaka: str, delete_image: bool = False) -> bool:
    return repo.delete_vehicle(plaka, delete_image=delete_image)
