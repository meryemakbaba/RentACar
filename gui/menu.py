import tkinter as tk


class MenuPage(tk.Frame):
    def __init__(self, master, app, colors=None):
        self.style = {
            "bg_sidebar": "#000205",
            "bg_main": "#F1F5F9",
            "card_bg": "#FFFFFF",
            "accent": "#fc0703",
            "text_head": "#1E293B",
            "text_sub": "#64748B",
            "hover_bg": "#fcf0fa",
            "border": "#E2E8F0"
        }

        super().__init__(master, bg=self.style["bg_main"])
        self.app = app

        self._build_ui()

    def _build_ui(self):
        # 1. SOL MENÜ (SIDEBAR)
        sidebar = tk.Frame(self, bg=self.style["bg_sidebar"], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # 1.1 Logo Alanı (Modern Tipografi)
        logo_area = tk.Frame(sidebar, bg=self.style["bg_sidebar"], pady=50)
        logo_area.pack(fill="x")

        tk.Label(
            logo_area, text="RENT",
            fg="white", bg=self.style["bg_sidebar"],
            font=("Segoe UI", 24)
        ).pack(anchor="center")

        # "A CAR"
        tk.Label(
            logo_area, text="A CAR",
            fg=self.style["accent"], bg=self.style["bg_sidebar"],
            font=("Segoe UI", 24, "bold")
        ).pack(anchor="center")

        # Alt çizgi
        tk.Frame(sidebar, bg="#1E293B", height=2).pack(fill="x", padx=30, pady=20)

        # 1.2 Sidebar Bilgi
        info_frame = tk.Frame(sidebar, bg=self.style["bg_sidebar"], pady=20)
        info_frame.pack(side="bottom", fill="x")
        tk.Label(info_frame, text="Admin Paneli", fg="#475569", bg=self.style["bg_sidebar"]).pack()

        # 2. SAĞ ANA EKRAN (CONTENT)
        content = tk.Frame(self, bg=self.style["bg_main"])
        content.pack(side="right", fill="both", expand=True)

        # 2.1 Üst Başlık (Header)
        header = tk.Frame(content, bg=self.style["bg_main"], height=100)
        header.pack(fill="x", padx=50, pady=(40, 20))

        tk.Label(
            header, text="Genel Bakış",
            fg=self.style["text_head"], bg=self.style["bg_main"],
            font=("Segoe UI", 28, "bold")
        ).pack(side="left")

        tk.Label(
            header, text="Hoş Geldiniz, Yönetici",
            fg=self.style["text_sub"], bg=self.style["bg_main"],
            font=("Segoe UI", 12)
        ).pack(side="right", anchor="se", pady=10)


        grid_container = tk.Frame(content, bg=self.style["bg_main"])
        grid_container.pack(fill="both", expand=True, padx=40, pady=10)


        grid_container.columnconfigure(0, weight=1)
        grid_container.columnconfigure(1, weight=1)
        grid_container.columnconfigure(2, weight=1)




        self._modern_card(grid_container, 0, 0, "Araç Ekle", "➕", "Filoya yeni araç ekle", self.app.show_add_vehicle)
        self._modern_card(grid_container, 0, 1, "Araç Galerisi", "🚘", "Tüm araçları incele",
                          self.app.show_vehicle_gallery)
        self._modern_card(grid_container, 0, 2, "Kiralama Başlat", "🔑", "Yeni sözleşme oluştur",
                          self.app.show_rent_vehicle)

        # Satır 2
        self._modern_card(grid_container, 1, 0, "Günlük İşlemler", "📋", "Bugünkü teslimatlar",
                          self.app.show_reservation_dashboard)
        self._modern_card(grid_container, 1, 1, "Geçmiş", "🕒", "Tamamlanan kiralamalar", self.app.show_history)
        self._modern_card(grid_container, 1, 2, "Gelecek Planı", "📅", "İleri tarihli rezervasyonlar",
                          self.app.show_future_reservations)

    def _modern_card(self, parent, r, c, title, icon, subtitle, cmd):

        # Kart Çerçevesi
        card = tk.Frame(
            parent,
            bg=self.style["card_bg"],
            highlightbackground=self.style["border"],
            highlightthickness=1,
            bd=0,
            cursor="hand2"
        )
        # Grid yerleşimi
        card.grid(row=r, column=c, padx=15, pady=15, sticky="nsew", ipady=20)


        strip = tk.Frame(card, bg=self.style["card_bg"], width=6)
        strip.pack(side="left", fill="y")


        content_frame = tk.Frame(card, bg=self.style["card_bg"])
        content_frame.pack(side="left", fill="both", expand=True, padx=20)


        lbl_icon = tk.Label(
            content_frame, text=icon,
            font=("Segoe UI Emoji", 28),
            bg=self.style["card_bg"], fg=self.style["text_head"]
        )
        lbl_icon.pack(anchor="w", pady=(20, 5))

        # Başlık
        lbl_title = tk.Label(
            content_frame, text=title,
            font=("Segoe UI", 16, "bold"),
            bg=self.style["card_bg"], fg=self.style["text_head"]
        )
        lbl_title.pack(anchor="w")

        # Alt Başlık
        lbl_sub = tk.Label(
            content_frame, text=subtitle,
            font=("Segoe UI", 10),
            bg=self.style["card_bg"], fg=self.style["text_sub"]
        )
        lbl_sub.pack(anchor="w", pady=(0, 20))


        # Fare üzerine gelince
        def on_enter(e):
            card.config(highlightbackground=self.style["accent"], bg=self.style["hover_bg"])
            strip.config(bg=self.style["accent"])  # Sol şerit renklenir
            # İçindeki widget'ların rengini güncelle
            content_frame.config(bg=self.style["hover_bg"])
            lbl_icon.config(bg=self.style["hover_bg"], fg=self.style["accent"])
            lbl_title.config(bg=self.style["hover_bg"])
            lbl_sub.config(bg=self.style["hover_bg"])

        # Fare gidince eski haline dön
        def on_leave(e):
            card.config(highlightbackground=self.style["border"], bg=self.style["card_bg"])
            strip.config(bg=self.style["card_bg"])  # Sol şerit gizlenir
            content_frame.config(bg=self.style["card_bg"])
            lbl_icon.config(bg=self.style["card_bg"], fg=self.style["text_head"])
            lbl_title.config(bg=self.style["card_bg"])
            lbl_sub.config(bg=self.style["card_bg"])

        # Tıklama olayı
        bind_list = [card, strip, content_frame, lbl_icon, lbl_title, lbl_sub]
        for widget in bind_list:
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            widget.bind("<Button-1>", lambda e: cmd())