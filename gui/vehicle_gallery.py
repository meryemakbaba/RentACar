"""
import os
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

from core.vehicle_service import list_vehicles
from core.availability import get_vehicle_today_status
from gui.popups.vehicle_detail_popup import VehicleDetailPopup


class VehicleGalleryPage(tk.Frame):

    def __init__(self, master, app, vehicles, colors, on_select=None):
        super().__init__(master, bg="white")
        self.app = app
        self.colors = colors
        self.vehicles = vehicles
        self.on_select = on_select

        self.search_var = tk.StringVar()
        self.filter_var = tk.StringVar(value="Tümü")

        self._build_ui()
        self.refresh_gallery()

        # responsive
        self.canvas.bind("<Configure>", lambda e: self.refresh_gallery())


    def _build_ui(self):
        self.top_bar = tk.Frame(self, bg="#782359", height=70)
        self.top_bar.pack(fill="x", side="top")
        self.top_bar.pack_propagate(False)

        self.logo_img = self._load_icon("car_pink.png", size=(50, 50))
        if self.logo_img:
            tk.Label(self.top_bar, image=self.logo_img, bg="#782359").pack(side="left", padx=20)

        tk.Label(
            self.top_bar,
            text="RentACar - Araçlar",
            bg="#782359",
            fg="white",
            font=("Segoe UI", 22, "bold"),
        ).pack(side="left", padx=10)

        tk.Button(
            self.top_bar,
            text="⟵ Geri",
            command=self.app.show_menu,
            bg="#782359",
            fg="white",
            relief="flat",
            font=("Segoe UI", 12, "bold"),
            cursor="hand2",
            padx=12,
            pady=5,
        ).pack(side="right", padx=20)

        if self.on_select is not None:
            self.top_bar.pack_forget()

        control = tk.Frame(self, bg="white")
        control.pack(fill="x", pady=(10, 5), padx=10)

        tk.Label(
            control,
            text="Ara (Plaka / Marka / Model):",
            bg="white",
            fg="#782359",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")

        tk.Entry(
            control,
            textvariable=self.search_var,
            width=30,
            font=("Segoe UI", 10),
            relief="solid",
        ).pack(side="left", padx=5)

        tk.Label(
            control,
            text="Bugünkü Durum:",
            bg="white",
            fg="#782359",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", padx=(30, 5))

        ttk.Combobox(
            control,
            textvariable=self.filter_var,
            values=["Tümü", "müsait", "rezerve", "müşteride", "bakımda", "pasif"],
            state="readonly",
            width=12,
        ).pack(side="left")

        gallery_container = tk.Frame(self, bg="white")
        gallery_container.pack(fill="both", expand=True, padx=10, pady=(10, 15))

        self.canvas = tk.Canvas(gallery_container, bg="white", highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(gallery_container, orient="vertical", command=self.canvas.yview)
        scrollbar.pack(side="right", fill="y")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.card_frame = tk.Frame(self.canvas, bg="white")
        self.canvas.create_window((0, 0), window=self.card_frame, anchor="nw")
        self.card_frame.bind("<Configure>", self._update_scroll_region)


    def refresh_gallery(self):
        if self.on_select is None:
            self.vehicles = list_vehicles()

        for w in self.card_frame.winfo_children():
            w.destroy()

        q = self.search_var.get().lower().strip()
        status_filter = self.filter_var.get()

        vehicles = self.vehicles

        if q:
            vehicles = [
                v for v in vehicles
                if q in v.plaka.lower() or q in v.marka.lower() or q in v.model.lower()
            ]

        if status_filter != "Tümü":
            vehicles = [
                v for v in vehicles
                if get_vehicle_today_status(v.plaka) == status_filter
            ]

        if not vehicles:
            tk.Label(
                self.card_frame,
                text="Araç bulunamadı.",
                fg="#782359",
                bg="white",
                font=("Segoe UI", 12, "bold"),
            ).pack(pady=50)
            return

        cols = max(1, (self.canvas.winfo_width() or 320) // 260)

        r = c = 0
        for v in vehicles:
            self._create_card(v).grid(row=r, column=c, padx=15, pady=15, sticky="n")
            c += 1
            if c >= cols:
                c = 0
                r += 1

    def _create_card(self, vehicle):
        frame = tk.Frame(
            self.card_frame,
            bg="white",
            relief="ridge",
            borderwidth=2,
            padx=6,
            pady=6,
        )

        def on_enter(e):
            frame.config(bg="#f7e5f2", highlightbackground="#782359")

        def on_leave(e):
            frame.config(bg="white", highlightbackground="#E0A1C7")

        frame.bind("<Enter>", on_enter)
        frame.bind("<Leave>", on_leave)

        img = self._load_vehicle_image(vehicle.foto)
        tk.Label(frame, image=img, bg="white").pack()
        frame.image = img

        tk.Label(frame, text=vehicle.plaka,
                 font=("Segoe UI", 12, "bold"),
                 bg="white", fg="#782359").pack()

        tk.Label(frame, text=f"{vehicle.marka} / {vehicle.model}",
                 bg="white", fg="#444").pack()

        tk.Label(frame, text=f"{vehicle.ucret:.0f} ₺ / gün",
                 bg="white", fg="#ad4487",
                 font=("Segoe UI", 10, "bold")).pack()

        today_status = get_vehicle_today_status(vehicle.plaka)

        color = {
            "müsait": "#4CAF50",
            "rezerve": "#FF9800",
            "müşteride": "#8B0000",
            "bakımda": "#FB8C00",
            "pasif": "#616161",
        }.get(today_status, "#4CAF50")

        tk.Label(frame, text=today_status.upper(),
                 bg=color, fg="white",
                 font=("Segoe UI", 9, "bold"),
                 padx=6, pady=2).pack(pady=5)

        def click(_=None):
            if self.on_select:
                self.on_select(vehicle)
            else:
                VehicleDetailPopup(self, vehicle, refresh_cb=self.refresh_gallery)

        frame.bind("<Button-1>", click)
        for ch in frame.winfo_children():
            ch.bind("<Button-1>", click)

        return frame


    def _load_icon(self, filename, size):
        try:
            path = os.path.join("Icons", filename)
            img = Image.open(path).resize(size, Image.LANCZOS)
            return ImageTk.PhotoImage(img)
        except Exception:
            return None

    def _load_vehicle_image(self, path, size=(220, 150)):
        try:
            img = Image.open(path) if path and os.path.exists(path) else Image.new("RGB", size, "#DDD")
            return ImageTk.PhotoImage(img.resize(size, Image.LANCZOS))
        except Exception:
            return ImageTk.PhotoImage(Image.new("RGB", size, "#DDD"))

    def _update_scroll_region(self, _):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

"""

import os
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

from core.vehicle_service import list_vehicles
from core.availability import get_vehicle_today_status
from gui.popups.vehicle_detail_popup import VehicleDetailPopup


class VehicleGalleryPage(tk.Frame):

    def __init__(self, master, app, vehicles=None, colors=None, on_select=None):
        self.style = {
            "bg_sidebar": "#000205",
            "bg_main": "#F1F5F9",
            "card_bg": "#FFFFFF",
            "accent": "#fc0703",
            "text_head": "#1E293B",
            "text_sub": "#64748B",
            "input_bg": "#FFFFFF",
            "border": "#E2E8F0"
        }

        super().__init__(master, bg=self.style["bg_main"])
        self.app = app
        self.on_select = on_select

        # Eğer dışarıdan liste gelmezse kendimiz çekeriz
        self.vehicles = vehicles if vehicles is not None else list_vehicles()

        # Filtre Değişkenleri
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self.refresh_gallery())

        self.sort_var = tk.StringVar(value="Varsayılan")  # Fiyat Artan/Azalan
        self.filter_status_var = tk.StringVar(value="Tümü")  # Durum

        self._build_ui()
        self.refresh_gallery()

        # Pencere boyutu değişince grid'i yeniden hesapla (Responsive)
        self.canvas.bind("<Configure>", lambda e: self.refresh_gallery())

    def _build_ui(self):
        sidebar = tk.Frame(self, bg=self.style["bg_sidebar"], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)


        logo_area = tk.Frame(sidebar, bg=self.style["bg_sidebar"], pady=40)
        logo_area.pack(fill="x")
        tk.Label(logo_area, text="RENT", fg="white", bg=self.style["bg_sidebar"], font=("Segoe UI", 24)).pack()
        tk.Label(logo_area, text="A CAR", fg=self.style["accent"], bg=self.style["bg_sidebar"],
                 font=("Segoe UI", 24, "bold")).pack()

        tk.Frame(sidebar, bg="#1E293B", height=1).pack(fill="x", padx=30, pady=20)

        # Geri Dön
        btn_back = tk.Button(
            sidebar,
            text="MENÜYE DÖN",
            bg=self.style["bg_sidebar"], fg="white", font=("Segoe UI", 11, "bold"),
            bd=0, activebackground="#111", activeforeground=self.style["accent"],
            cursor="hand2", command=self.app.show_menu
        )
        btn_back.pack(pady=20, fill="x")

        # Bilgi
        tk.Label(
            sidebar,
            text=f"Toplam {len(self.vehicles)} araç\nlisteleniyor.",
            fg="#666", bg=self.style["bg_sidebar"],
            font=("Segoe UI", 9),
            pady=30
        ).pack(side="bottom")


        content = tk.Frame(self, bg=self.style["bg_main"])
        content.pack(side="right", fill="both", expand=True)


        header = tk.Frame(content, bg=self.style["bg_main"], height=80)
        header.pack(fill="x", padx=40, pady=(30, 10))

        tk.Label(header, text="Araç Galerisi", fg=self.style["text_head"], bg=self.style["bg_main"],
                 font=("Segoe UI", 26, "bold")).pack(side="left")

        if self.on_select:
            tk.Label(header, text="Seçim Modu", fg=self.style["accent"], bg=self.style["bg_main"],
                     font=("Segoe UI", 12, "bold")).pack(side="right", anchor="se", pady=10)


        filter_bar = tk.Frame(content, bg=self.style["bg_main"])
        filter_bar.pack(fill="x", padx=40, pady=(0, 20))


        self._create_filter_box(filter_bar, "Ara:", self.search_var, width=25)


        self._create_combobox(filter_bar, "Fiyat Sıralama:", self.sort_var,
                              ["Varsayılan", "Fiyat: Düşükten Yükseğe", "Fiyat: Yüksekten Düşüğe"])


        self._create_combobox(filter_bar, "Durum:", self.filter_status_var,
                              ["Tümü", "müsait", "rezerve", "müşteride", "bakımda"])


        gallery_container = tk.Frame(content, bg=self.style["bg_main"])
        gallery_container.pack(fill="both", expand=True, padx=40, pady=(0, 20))

        self.canvas = tk.Canvas(gallery_container, bg=self.style["bg_main"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(gallery_container, orient="vertical", command=self.canvas.yview)

        self.scroll_frame = tk.Frame(self.canvas, bg=self.style["bg_main"])
        self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")


        self.bind_all("<MouseWheel>", self._on_mousewheel)

    def _create_filter_box(self, parent, label, var, width):
        """Modern görünümlü arama kutusu"""
        frame = tk.Frame(parent, bg=self.style["bg_main"])
        frame.pack(side="left", padx=(0, 20))

        tk.Label(frame, text=label, font=("Segoe UI", 9, "bold"), bg=self.style["bg_main"],
                 fg=self.style["text_sub"]).pack(anchor="w", pady=(0, 2))


        wrap = tk.Frame(frame, bg="white", highlightbackground=self.style["border"], highlightthickness=1)
        wrap.pack()

        tk.Entry(wrap, textvariable=var, width=width, font=("Segoe UI", 10), bd=0, bg="white").pack(padx=8, pady=6)

    def _create_combobox(self, parent, label, var, values):
        frame = tk.Frame(parent, bg=self.style["bg_main"])
        frame.pack(side="left", padx=(0, 20))

        tk.Label(frame, text=label, font=("Segoe UI", 9, "bold"), bg=self.style["bg_main"],
                 fg=self.style["text_sub"]).pack(anchor="w", pady=(0, 2))

        cb = ttk.Combobox(frame, textvariable=var, values=values, state="readonly", font=("Segoe UI", 10))
        cb.pack(pady=4)
        cb.bind("<<ComboboxSelected>>", lambda e: self.refresh_gallery())

    def refresh_gallery(self):
        for w in self.scroll_frame.winfo_children():
            w.destroy()

        q = self.search_var.get().lower().strip()
        status_filter = self.filter_status_var.get()
        sort_mode = self.sort_var.get()

        display_vehicles = self.vehicles[:]

        # 1. ARAMA FİLTRESİ
        if q:
            display_vehicles = [
                v for v in display_vehicles
                if q in v.plaka.lower() or q in v.marka.lower() or q in v.model.lower()
            ]

        # 2. DURUM FİLTRESİ
        if status_filter != "Tümü":
            display_vehicles = [
                v for v in display_vehicles
                if get_vehicle_today_status(v.plaka) == status_filter
            ]

        # 3. FİYAT SIRALAMA
        if sort_mode == "Fiyat: Düşükten Yükseğe":
            display_vehicles.sort(key=lambda x: x.ucret)
        elif sort_mode == "Fiyat: Yüksekten Düşüğe":
            display_vehicles.sort(key=lambda x: x.ucret, reverse=True)

        # Liste Boşsa Uyarı
        if not display_vehicles:
            tk.Label(
                self.scroll_frame,
                text="Kriterlere uygun araç bulunamadı.",
                fg="#999", bg=self.style["bg_main"],
                font=("Segoe UI", 14)
            ).pack(pady=50, padx=50)
            return

        #grid hesaplaam
        canvas_width = self.canvas.winfo_width()
        if canvas_width < 100: canvas_width = 800  # İlk açılışta
        cols = max(1, canvas_width // 280)

        r = c = 0
        for v in display_vehicles:
            self._create_card(v, r, c)
            c += 1
            if c >= cols:
                c = 0
                r += 1

    def _create_card(self, vehicle, row, col):

        # Kart Çerçevesi
        card = tk.Frame(
            self.scroll_frame,
            bg=self.style["card_bg"],
            highlightbackground=self.style["border"],
            highlightthickness=1,
            cursor="hand2"
        )
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

        # Fotoğraf
        img_frame = tk.Frame(card, bg="#FAFAFA", width=260, height=160)
        img_frame.pack()
        img_frame.pack_propagate(False)

        img = self._load_vehicle_image(vehicle.foto, size=(260, 160))
        img_lbl = tk.Label(img_frame, image=img, bg="#FAFAFA")
        img_lbl.pack()
        img_lbl.image = img  # Referans tut


        info = tk.Frame(card, bg="white", padx=15, pady=15)
        info.pack(fill="x")


        tk.Label(info, text=vehicle.plaka, font=("Segoe UI", 12, "bold"), fg=self.style["text_head"], bg="white").pack(
            anchor="w")
        tk.Label(info, text=f"{vehicle.marka} {vehicle.model}", font=("Segoe UI", 10), fg=self.style["text_sub"],
                 bg="white").pack(anchor="w")


        tk.Frame(info, bg=self.style["border"], height=1).pack(fill="x", pady=8)


        bottom = tk.Frame(info, bg="white")
        bottom.pack(fill="x")

        tk.Label(bottom, text=f"{vehicle.ucret:.0f} ₺/gün", font=("Segoe UI", 11, "bold"), fg=self.style["accent"],
                 bg="white").pack(side="left")


        status = get_vehicle_today_status(vehicle.plaka)
        status_colors = {
            "müsait": "#0a8501",  # Yeşil
            "rezerve": "#64748B",  # Turuncu
            "müşteride": "#64748B",  # Kırmızı
            "bakımda": "#64748B"  # Gri
        }
        bg_color = status_colors.get(status, "#64748B")

        lbl_status = tk.Label(bottom, text=status.upper(), font=("Segoe UI", 8, "bold"), fg="white", bg=bg_color,
                              padx=6, pady=2)
        lbl_status.pack(side="right")


        def on_click(e):
            if self.on_select:
                self.on_select(vehicle)
            else:
                VehicleDetailPopup(self, vehicle, refresh_cb=self.refresh_gallery)

        def on_enter(e):
            card.config(highlightbackground=self.style["accent"])

        def on_leave(e):
            card.config(highlightbackground=self.style["border"])


        bind_widgets = [card, img_lbl, info, bottom, lbl_status]
        for w in bind_widgets:
            w.bind("<Button-1>", on_click)

        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)

    def _load_vehicle_image(self, path, size=(260, 160)):
        try:
            if path and os.path.exists(path):
                img = Image.open(path)
                img.thumbnail(size)
                return ImageTk.PhotoImage(img)
            else:
                img = Image.new("RGB", size, "#EEEEEE")
                return ImageTk.PhotoImage(img)
        except Exception:
            return ImageTk.PhotoImage(Image.new("RGB", size, "#EEEEEE"))

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")