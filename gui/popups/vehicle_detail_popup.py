import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

from core.vehicle_service import delete_vehicle, update_vehicle
from core.availability import get_vehicle_today_status


class VehicleDetailPopup(tk.Toplevel):
    def __init__(self, parent, vehicle, refresh_cb=None):
        super().__init__(parent)
        self.vehicle = vehicle
        self.refresh_cb = refresh_cb

        self.style = {
            "bg_main": "#FFFFFF",
            "header_bg": "#000205",
            "accent": "#fc0703",
            "text_head": "#0F172A",
            "text_meta": "#64748B",
            "border": "#E2E8F0"
        }

        self.title(f"{vehicle.plaka} - Araç Kartı")

        self._setup_window(700, 450)
        self.configure(bg=self.style["bg_main"])

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._build_ui()

    def _setup_window(self, width, height):
        #Pencereyi ekranın tam ortasında açar.
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.transient(self.master)
        self.grab_set()

    def _on_close(self):
        if self.refresh_cb:
            self.refresh_cb()
        self.destroy()

    def _build_ui(self):
        #1.HEADER
        header = tk.Frame(self, bg=self.style["header_bg"], height=80)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        tk.Label(
            header,
            text=f"{self.vehicle.marka} {self.vehicle.model}",
            fg="white", bg=self.style["header_bg"],
            font=("Segoe UI", 20, "bold")
        ).pack(side="left", padx=30)

        tk.Label(
            header,
            text=self.vehicle.plaka,
            fg=self.style["accent"], bg=self.style["header_bg"],
            font=("Segoe UI", 16, "bold")
        ).pack(side="right", padx=30)

        # 2.ANA İÇERİK
        container = tk.Frame(self, bg=self.style["bg_main"])
        container.pack(fill="both", expand=True, padx=30, pady=30)


        img_frame = tk.Frame(container, bg="#F8FAFC", width=320, height=220, highlightbackground=self.style["border"],
                             highlightthickness=1)
        img_frame.pack(side="left", fill="both")
        img_frame.pack_propagate(False)

        lbl_img = tk.Label(img_frame, bg="#F8FAFC", text="Görsel Yok", fg="#94A3B8")
        lbl_img.pack(fill="both", expand=True)

        if self.vehicle.foto and os.path.exists(self.vehicle.foto):
            try:
                img = Image.open(self.vehicle.foto)
                img.thumbnail((320, 220))
                photo = ImageTk.PhotoImage(img)
                lbl_img.config(image=photo, text="")
                lbl_img.image = photo
            except:
                pass


        info_frame = tk.Frame(container, bg=self.style["bg_main"], padx=30)
        info_frame.pack(side="left", fill="both", expand=True)


        tk.Label(info_frame, text="GÜNLÜK KİRA BEDELİ", font=("Segoe UI", 9, "bold"), fg="#94A3B8",
                 bg=self.style["bg_main"]).pack(anchor="w")
        tk.Label(info_frame, text=f"{self.vehicle.ucret:.0f} ₺", font=("Segoe UI", 28, "bold"),
                 fg=self.style["text_head"], bg=self.style["bg_main"]).pack(anchor="w", pady=(0, 20))


        tk.Label(info_frame, text="ANLIK DURUM", font=("Segoe UI", 9, "bold"), fg="#94A3B8",
                 bg=self.style["bg_main"]).pack(anchor="w")

        real_status = get_vehicle_today_status(self.vehicle.plaka).upper()


        status_bg = "#64748B"
        if real_status == "MÜSAIT":
            status_bg = "#22C55E"
        elif real_status == "MÜŞTERIDE":
            status_bg = "#EF4444"
        elif real_status == "REZERVE":
            status_bg = "#F59E0B"
        elif real_status == "BAKIMDA":
            status_bg = "#F97316"

        lbl_st = tk.Label(
            info_frame,
            text=real_status,
            font=("Segoe UI", 12, "bold"),
            fg="white",
            bg=status_bg,
            padx=15, pady=8
        )
        lbl_st.pack(anchor="w", pady=5)


        if real_status == "MÜŞTERIDE":
            tk.Label(
                info_frame,
                text="⚠️ Araç şu an kullanımda.",
                fg="#EF4444", bg="white", font=("Segoe UI", 9)
            ).pack(anchor="w", pady=(5, 0))

        # 3. BUTONLAR
        btn_bar = tk.Frame(self, bg="white", pady=20, padx=30)
        btn_bar.pack(side="bottom", fill="x")

        tk.Button(
            btn_bar, text="Aracı Sil",
            command=self.delete_vehicle,
            bg="#f1f5f9", fg="#ef4444",
            font=("Segoe UI", 10, "bold"), relief="flat", padx=20, pady=10, cursor="hand2"
        ).pack(side="left")

        tk.Button(
            btn_bar, text="DURUM / FİYAT GÜNCELLE",
            command=self.open_status_update,
            bg=self.style["accent"], fg="white",
            font=("Segoe UI", 10, "bold"), relief="flat", padx=20, pady=10, cursor="hand2"
        ).pack(side="right", fill="x", expand=True, padx=(15, 0))



    def open_status_update(self):
        win = tk.Toplevel(self)
        win.title("Güncelle")
        win.geometry("350x320")

        x = self.winfo_rootx() + 150
        y = self.winfo_rooty() + 50
        win.geometry(f"+{x}+{y}")

        win.configure(bg="white")
        win.transient(self)
        win.grab_set()

        tk.Label(win, text="Sistem Durumu", font=("Segoe UI", 10, "bold"), bg="white").pack(anchor="w", padx=20,
                                                                                            pady=(20, 5))

        from tkinter import ttk
        status_var = tk.StringVar(value=self.vehicle.durum)
        cb = ttk.Combobox(win, values=["müsait", "bakımda", "pasif"], textvariable=status_var, state="readonly",
                          width=30)
        cb.pack(padx=20)

        tk.Label(win, text="Günlük Ücret (₺)", font=("Segoe UI", 10, "bold"), bg="white").pack(anchor="w", padx=20,
                                                                                               pady=(20, 5))
        price_var = tk.StringVar(value=str(int(self.vehicle.ucret)))
        entry = tk.Entry(win, textvariable=price_var, font=("Segoe UI", 11), bg="#F8FAFC", relief="solid", bd=1)
        entry.pack(padx=20, fill="x")

        def save():
            new_st = status_var.get()
            try:
                new_pr = float(price_var.get())
                if new_pr <= 0: raise ValueError
            except:
                messagebox.showerror("Hata", "Geçersiz ücret.")
                return

            if update_vehicle(self.vehicle.plaka, durum=new_st, ucret=new_pr):
                self.vehicle.durum = new_st
                self.vehicle.ucret = new_pr

                win.destroy()
                self.destroy()  # Kartı kapat
                if self.refresh_cb: self.refresh_cb()
                # Kartı yeniden aç güncel
                VehicleDetailPopup(self.master, self.vehicle, self.refresh_cb)

        tk.Button(
            win, text="KAYDET", command=save,
            bg="#000205", fg="white", font=("Segoe UI", 11, "bold"),
            relief="flat", pady=10, cursor="hand2"
        ).pack(fill="x", side="bottom", padx=20, pady=20)

    def delete_vehicle(self):
        if messagebox.askyesno("Dikkat", f"{self.vehicle.plaka} plakalı araç kalıcı olarak silinecek!\nEmin misiniz?"):
            delete_vehicle(self.vehicle.plaka)
            if self.refresh_cb: self.refresh_cb()
            self.destroy()