import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
import os
from PIL import Image, ImageTk
from tkcalendar import DateEntry

from core.availability import get_available_vehicles
from core.rental_service import create_reservation


class RentVehiclePage(tk.Frame):
    def __init__(self, master, app, colors=None):
        self.style = {
            "bg_sidebar": "#000000",
            "bg_main": "#F8FAFC",
            "card_bg": "#FFFFFF",
            "accent": "#fc0703",
            "text_dark": "#0F172A",
            "text_grey": "#64748B",
            "input_bg": "#F1F5F9",
            "border": "#E2E8F0"
        }

        super().__init__(master, bg=self.style["bg_main"])
        self.app = app

        # Değişkenler
        self.name_var = tk.StringVar()
        self.phone_var = tk.StringVar()

        self._build_ui()

    def _build_ui(self):
        sidebar = tk.Frame(self, bg=self.style["bg_sidebar"], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Logo
        logo_area = tk.Frame(sidebar, bg=self.style["bg_sidebar"], pady=50)
        logo_area.pack(fill="x")
        tk.Label(logo_area, text="RENT", fg="white", bg=self.style["bg_sidebar"], font=("Segoe UI", 24)).pack()
        tk.Label(logo_area, text="A CAR", fg=self.style["accent"], bg=self.style["bg_sidebar"],
                 font=("Segoe UI", 24, "bold")).pack()

        tk.Frame(sidebar, bg="#333", height=1).pack(fill="x", padx=40, pady=20)

        # Navigasyon
        btn_back = tk.Button(
            sidebar, text="⟵ MENÜYE DÖN",
            bg=self.style["bg_sidebar"], fg="white", font=("Segoe UI", 10, "bold"),
            bd=0, activebackground="#111", activeforeground=self.style["accent"],
            cursor="hand2", command=self.app.show_menu
        )
        btn_back.pack(pady=20, fill="x")

        self._build_step_indicator(sidebar)


        content = tk.Frame(self, bg=self.style["bg_main"])
        content.pack(side="right", fill="both", expand=True)


        header = tk.Frame(content, bg=self.style["bg_main"], height=80)
        header.pack(fill="x", padx=40, pady=(30, 10))

        tk.Label(header, text="REZERVASYON SİHİRBAZI", fg=self.style["accent"], bg=self.style["bg_main"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(header, text="Yeni Kiralama Başlat", fg=self.style["text_dark"], bg=self.style["bg_main"],
                 font=("Segoe UI", 26, "bold")).pack(anchor="w")

        filter_card = tk.Frame(content, bg=self.style["card_bg"], highlightthickness=1,
                               highlightbackground=self.style["border"])
        filter_card.pack(fill="x", padx=40, pady=10)

        filter_card.columnconfigure(0, weight=3)  # Müşteri
        filter_card.columnconfigure(1, weight=3)  # Tarih
        filter_card.columnconfigure(2, weight=2)  # Buton


        pnl_customer = tk.Frame(filter_card, bg=self.style["card_bg"], padx=20, pady=20)
        pnl_customer.grid(row=0, column=0, sticky="nsew")

        tk.Label(pnl_customer, text="MÜŞTERİ BİLGİLERİ", font=("Segoe UI", 9, "bold"), fg=self.style["text_grey"],
                 bg=self.style["card_bg"]).pack(anchor="w", pady=(0, 10))

        self._modern_entry(pnl_customer, "Ad Soyad", self.name_var, "👤")
        tk.Frame(pnl_customer, height=10, bg=self.style["card_bg"]).pack()

        # Telefon Alanı
        self._phone_input(pnl_customer)

        # B. Tarih Seçimi
        pnl_date = tk.Frame(filter_card, bg=self.style["card_bg"], padx=20, pady=20)
        pnl_date.grid(row=0, column=1, sticky="nsew")

        tk.Frame(filter_card, bg=self.style["input_bg"], width=2).grid(row=0, column=1, sticky="wns", pady=20)

        tk.Label(pnl_date, text="KİRALAMA TARİHLERİ", font=("Segoe UI", 9, "bold"), fg=self.style["text_grey"],
                 bg=self.style["card_bg"]).pack(anchor="w", pady=(0, 10))

        row_dates = tk.Frame(pnl_date, bg=self.style["card_bg"])
        row_dates.pack(fill="x")

        # Başlangıç
        f_start = tk.Frame(row_dates, bg=self.style["card_bg"])
        f_start.pack(side="left", fill="x", expand=True, padx=(0, 5))
        tk.Label(f_start, text="Alış Tarihi", font=("Segoe UI", 8), fg=self.style["text_grey"],
                 bg=self.style["card_bg"]).pack(anchor="w")
        self.start_date = self._create_clean_calendar(f_start)

        # Ok
        tk.Label(row_dates, text="➝", font=("Segoe UI", 12), fg=self.style["text_grey"], bg=self.style["card_bg"]).pack(
            side="left", padx=5, pady=(15, 0))

        # Bitiş
        f_end = tk.Frame(row_dates, bg=self.style["card_bg"])
        f_end.pack(side="left", fill="x", expand=True, padx=(5, 0))
        tk.Label(f_end, text="İade Tarihi", font=("Segoe UI", 8), fg=self.style["text_grey"],
                 bg=self.style["card_bg"]).pack(anchor="w")
        self.end_date = self._create_clean_calendar(f_end)

        # C. Aksiyon Butonu
        pnl_action = tk.Frame(filter_card, bg=self.style["card_bg"], padx=20, pady=20)
        pnl_action.grid(row=0, column=2, sticky="nsew")

        pnl_action.grid_rowconfigure(0, weight=1)
        pnl_action.grid_columnconfigure(0, weight=1)

        btn_search = tk.Button(
            pnl_action,
            text="ARAÇLARI BUL ➜",
            bg=self.style["accent"], fg="white",
            font=("Segoe UI", 11, "bold"), relief="flat",
            cursor="hand2",
            padx=20, pady=10,
            command=self.show_available
        )
        btn_search.grid(row=0, column=0)

        #sonuç
        self.result_container = tk.Frame(content, bg=self.style["bg_main"])
        self.result_container.pack(fill="both", expand=True, padx=40, pady=20)

        self._show_empty_state()

    #telefon format
    def _phone_input(self, parent):
        frame = tk.Frame(parent, bg=self.style["input_bg"], pady=2, padx=2)
        frame.pack(fill="x")
        frame.config(highlightbackground=self.style["border"], highlightthickness=1)

        # İkon ve Sabit +90
        tk.Label(frame, text="📞", bg=self.style["input_bg"], fg=self.style["text_grey"], font=("Segoe UI", 10)).pack(
            side="left", padx=8)
        tk.Label(frame, text="+90", bg=self.style["input_bg"], fg=self.style["text_dark"],
                 font=("Segoe UI", 11, "bold")).pack(side="left")

        # Entry
        self.entry_phone = tk.Entry(
            frame,
            textvariable=self.phone_var,
            font=("Segoe UI", 11),
            bg=self.style["input_bg"],
            bd=0,
            fg=self.style["text_dark"],
            width=16
        )
        self.entry_phone.pack(side="left", fill="x", expand=True, pady=8, padx=5)

        # Otomatik Formatlama için "KeyRelease" eventini bağlıyoruz
        self.entry_phone.bind("<KeyRelease>", self._format_phone_number)

    def _format_phone_number(self, event):
        # Ok tuşlarına izin ver
        if event.keysym in ("Left", "Right", "BackSpace", "Delete"):
            return

        # 1. Sadece rakamları al
        text = self.phone_var.get().replace(" ", "")
        if not text.isdigit():
            # Rakam dışı karakter varsa temizle
            text = "".join(filter(str.isdigit, text))

        # 2. Maksimum 10 karakter (555 123 45 67)
        if len(text) > 10:
            text = text[:10]

        # 3. 3-3-2-2 Formatına Dönüştür
        formatted = ""
        if len(text) > 0:
            formatted += text[:3]
        if len(text) > 3:
            formatted += " " + text[3:6]
        if len(text) > 6:
            formatted += " " + text[6:8]
        if len(text) > 8:
            formatted += " " + text[8:10]

        # 4. Değişiklik varsa güncelle ve imleci sona at
        if self.phone_var.get() != formatted:
            self.phone_var.set(formatted)
            self.entry_phone.icursor(tk.END)


    def _modern_entry(self, parent, placeholder, variable, icon):
        frame = tk.Frame(parent, bg=self.style["input_bg"], pady=2, padx=2)
        frame.pack(fill="x")
        tk.Label(frame, text=icon, bg=self.style["input_bg"], fg=self.style["text_grey"], font=("Segoe UI", 10)).pack(
            side="left", padx=8)
        entry = tk.Entry(frame, textvariable=variable, font=("Segoe UI", 11), bg=self.style["input_bg"], bd=0,
                         fg=self.style["text_dark"])
        entry.pack(side="left", fill="x", expand=True, pady=8)
        frame.config(highlightbackground=self.style["border"], highlightthickness=1)

    def _create_clean_calendar(self, parent):
        cal = DateEntry(
            parent, width=12, background='white', foreground='black', borderwidth=1,
            headersbackground='white', headersforeground='#64748B',
            normalbackground='white', normalforeground='#0F172A',
            weekendbackground='white', weekendforeground='#EF4444',
            selectbackground=self.style["accent"], selectforeground='white',
            bordercolor=self.style["border"], date_pattern='yyyy-mm-dd', font=("Segoe UI", 11)
        )
        cal.pack(fill="x", pady=5)
        return cal

    def _build_step_indicator(self, parent):
        container = tk.Frame(parent, bg=self.style["bg_sidebar"], pady=40, padx=20)
        container.pack(side="bottom", fill="x")
        steps = [("1", "Müşteri Bilgisi"), ("2", "Tarih Seçimi"), ("3", "Araç Seçimi"), ("4", "Onay")]
        for num, text in steps:
            row = tk.Frame(container, bg=self.style["bg_sidebar"])
            row.pack(fill="x", pady=8)
            lbl_num = tk.Label(row, text=num, fg="black", bg="white", font=("Segoe UI", 8, "bold"), width=3)
            lbl_num.pack(side="left")
            lbl_txt = tk.Label(row, text=text, fg="#999", bg=self.style["bg_sidebar"], font=("Segoe UI", 9))
            lbl_txt.pack(side="left", padx=10)

    def _show_empty_state(self):
        for w in self.result_container.winfo_children(): w.destroy()
        c = tk.Frame(self.result_container, bg=self.style["bg_main"])
        c.pack(expand=True)
        tk.Label(c, text="📅", font=("Segoe UI Emoji", 48), bg=self.style["bg_main"]).pack()
        tk.Label(c, text="Henüz bir arama yapmadınız.", font=("Segoe UI", 14, "bold"), fg=self.style["text_dark"],
                 bg=self.style["bg_main"]).pack(pady=10)

    #mantık ve araç list
    def show_available(self):
        for w in self.result_container.winfo_children(): w.destroy()

        name = self.name_var.get().strip()
        # Telefon numarasından boşlukları temizleyip alıyoruz (5551234567)
        raw_phone = self.phone_var.get().replace(" ", "").strip()

        if not name:
            messagebox.showwarning("Eksik Bilgi", "Lütfen müşteri adını giriniz.")
            return


        if len(raw_phone) != 10:
            messagebox.showwarning("Eksik Telefon",
                                   "Lütfen telefon numarasını eksiksiz giriniz.\nFormat: 5xx xxx xx xx")
            return

        full_phone = "+90" + raw_phone
        start_date = self.start_date.get_date()
        end_date = self.end_date.get_date()
        today = datetime.now().date()

        if start_date < today:
            messagebox.showerror("Hata", "Geçmiş tarihe kiralama yapılamaz.")
            return
        if end_date < start_date:
            messagebox.showerror("Hata", "İade tarihi alış tarihinden önce olamaz.")
            return

        start_str = start_date.strftime("%Y-%m-%d")
        end_str = end_date.strftime("%Y-%m-%d")

        vehicles = get_available_vehicles(start_str, end_str)

        if not vehicles:
            c = tk.Frame(self.result_container, bg=self.style["bg_main"])
            c.pack(expand=True)
            tk.Label(c, text="😔", font=("Segoe UI Emoji", 48), bg=self.style["bg_main"]).pack()
            tk.Label(c, text="Bu tarihlerde müsait araç yok.", font=("Segoe UI", 14, "bold"),
                     fg=self.style["text_dark"], bg=self.style["bg_main"]).pack(pady=10)
            return


        tk.Label(self.result_container, text=f"Müsait Araçlar ({len(vehicles)})", font=("Segoe UI", 12, "bold"),
                 bg=self.style["bg_main"], fg=self.style["text_dark"]).pack(anchor="w", pady=(0, 10))


        canvas = tk.Canvas(self.result_container, bg=self.style["bg_main"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.result_container, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.style["bg_main"])

        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")


        cols = 3
        for i, v in enumerate(vehicles):
            r, c = divmod(i, cols)
            self._create_vehicle_card(scroll_frame, v, r, c, name, full_phone, start_str, end_str)

    def _create_vehicle_card(self, parent, vehicle, r, c, name, phone, start, end):

        card = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground=self.style["border"],
                        cursor="hand2")
        card.grid(row=r, column=c, padx=10, pady=10, sticky="nsew")


        img_frame = tk.Frame(card, bg="#FAFAFA", width=220, height=140)
        img_frame.pack()
        img_frame.pack_propagate(False)

        try:
            if vehicle.foto and os.path.exists(vehicle.foto):
                img = Image.open(vehicle.foto)
                img.thumbnail((220, 140))
                photo = ImageTk.PhotoImage(img)
                lbl = tk.Label(img_frame, image=photo, bg="#FAFAFA")
                lbl.image = photo
                lbl.pack()
            else:
                tk.Label(img_frame, text="Resim Yok", bg="#FAFAFA", fg="#999").pack(expand=True)
        except:
            pass


        info = tk.Frame(card, bg="white", padx=10, pady=10)
        info.pack(fill="x")

        tk.Label(info, text=vehicle.plaka, font=("Segoe UI", 10, "bold"), fg=self.style["accent"], bg="white").pack(
            anchor="w")
        tk.Label(info, text=f"{vehicle.marka} {vehicle.model}", font=("Segoe UI", 9), fg=self.style["text_dark"],
                 bg="white").pack(anchor="w")
        tk.Label(info, text=f"{vehicle.ucret:.0f} ₺/gün", font=("Segoe UI", 11, "bold"), fg=self.style["text_dark"],
                 bg="white").pack(anchor="e", pady=(5, 0))


        def on_click(e):
            self._confirm_reservation(vehicle, name, phone, start, end)

        def bind_recursive(w):
            w.bind("<Button-1>", on_click)
            for child in w.winfo_children():
                bind_recursive(child)

        bind_recursive(card)

    def _confirm_reservation(self, vehicle, name, phone, start, end):
        msg = f"""
        Kiralama Onayı
        ----------------------------
        ARAÇ: {vehicle.marka} {vehicle.model}
        PLAKA: {vehicle.plaka}

        MÜŞTERİ: {name}
        TELEFON: {phone}

        TARİH: {start}  ->  {end}

        Onaylıyor musunuz?
        """
        if messagebox.askyesno("Onay", msg):
            success = create_reservation(vehicle.plaka, name, phone, start, end)
            if success:
                messagebox.showinfo("Başarılı", "Rezervasyon oluşturuldu!")
                self.app.show_reservation_dashboard()
            else:
                messagebox.showerror("Hata", "Rezervasyon oluşturulamadı.")