class Vehicle:
    def __init__(
        self,
        plaka,
        marka,
        model,
        ucret,
        foto="",
        durum="müsait"
    ):
        self.plaka = plaka
        self.marka = marka
        self.model = model
        self.ucret = float(ucret)
        self.foto = foto
        self.durum = durum

    def to_dict(self):
        return {
            "plaka": self.plaka,
            "marka": self.marka,
            "model": self.model,
            "ucret": self.ucret,
            "foto": self.foto,
            "durum": self.durum
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            plaka=data.get("plaka", ""),
            marka=data.get("marka", ""),
            model=data.get("model", ""),
            ucret=data.get("ucret", 0),
            foto=data.get("foto", ""),
            durum=data.get("durum", "müsait")
        )
