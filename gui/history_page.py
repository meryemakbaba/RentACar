import tkinter as tk
from tkinter import ttk
from datetime import datetime
from tkcalendar import DateEntry

from core.rental_service import list_completed_history


class HistoryPage(tk.Frame):
    def __init__(self, master, app, colors=None):
        self.style = {
            "bg_sidebar": "#000000",
            "bg_main": "#F8FAFC",
            "card_bg": "#FFFFFF",
            "accent": "#fc0703",
            "text_dark": "#0F172A",
            "text_grey": "#64748B",
            "input_bg": "#F1F5F9",
            "border": "#E2E8F0",
            "success": "#22C55E"
        }

        super().__init__(master, bg=self.style["bg_main"])
        self.app = app


        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self.load_data())


        self.use_date_filter = tk.BooleanVar(value=False)

        self._build_ui()
        self.load_data()

    def _build_ui(self):
        sidebar = tk.Frame(self, bg=self.style["bg_sidebar"], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        logo_area = tk.Frame(sidebar, bg=self.style["bg_sidebar"], pady=50)
        logo_area.pack(fill="x")
        tk.Label(logo_area, text="RENT", fg="white", bg=self.style["bg_sidebar"], font=("Segoe UI", 24)).pack()
        tk.Label(logo_area, text="A CAR", fg=self.style["accent"], bg=self.style["bg_sidebar"],
                 font=("Segoe UI", 24, "bold")).pack()

        tk.Frame(sidebar, bg="#333", height=1).pack(fill="x", padx=40, pady=20)

        tk.Button(
            sidebar, text="⟵ MENÜYE DÖN",
            bg=self.style["bg_sidebar"], fg="white", font=("Segoe UI", 10, "bold"),
            bd=0, activebackground="#111", activeforeground=self.style["accent"],
            cursor="hand2", command=self.app.show_menu
        ).pack(pady=20, fill="x")

        tk.Label(
            sidebar, text="Geçmiş işlemleri\ntarih ve detaylara\ngöre inceleyin.",
            fg="#666", bg=self.style["bg_sidebar"], font=("Segoe UI", 9), justify="center"
        ).pack(side="bottom", pady=30)


        content = tk.Frame(self, bg=self.style["bg_main"])
        content.pack(side="right", fill="both", expand=True)


        header = tk.Frame(content, bg=self.style["bg_main"], height=80)
        header.pack(fill="x", padx=40, pady=(30, 10))
        tk.Label(header, text="KİRALAMA ARŞİVİ", fg=self.style["accent"], bg=self.style["bg_main"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(header, text="Geçmiş İşlemler", fg=self.style["text_dark"], bg=self.style["bg_main"],
                 font=("Segoe UI", 26, "bold")).pack(anchor="w")

        #filtreleme
        filter_card = tk.Frame(content, bg=self.style["card_bg"], highlightthickness=1,
                               highlightbackground=self.style["border"], padx=20, pady=20)
        filter_card.pack(fill="x", padx=40, pady=10)


        row1 = tk.Frame(filter_card, bg=self.style["card_bg"])
        row1.pack(fill="x", pady=(0, 15))

        tk.Label(row1, text="🔍 ARA:", font=("Segoe UI", 10, "bold"), fg=self.style["text_dark"],
                 bg=self.style["card_bg"]).pack(side="left")

        entry = tk.Entry(
            row1, textvariable=self.search_var,
            font=("Segoe UI", 11), bg=self.style["input_bg"], bd=0, fg=self.style["text_dark"], width=40
        )
        entry.pack(side="left", padx=15, ipady=3)

        tk.Label(row1, text="(Plaka, Araç veya Müşteri Adı)", font=("Segoe UI", 9), fg=self.style["text_grey"],
                 bg=self.style["card_bg"]).pack(side="left")


        row2 = tk.Frame(filter_card, bg=self.style["card_bg"])
        row2.pack(fill="x")

        tk.Label(row2, text="📅 TESLİM TARİHİ:", font=("Segoe UI", 10, "bold"), fg=self.style["text_dark"],
                 bg=self.style["card_bg"]).pack(side="left")

        # Başlangıç Tarihi
        self.date_start = self._create_calendar(row2)
        self.date_start.pack(side="left", padx=(15, 5))

        tk.Label(row2, text="➞", fg=self.style["text_grey"], bg=self.style["card_bg"]).pack(side="left", padx=5)

        # Bitiş Tarihi
        self.date_end = self._create_calendar(row2)
        self.date_end.pack(side="left", padx=5)

        # Filtrele Butonu
        tk.Button(
            row2, text="UYGULA",
            bg=self.style["text_dark"], fg="white", font=("Segoe UI", 9, "bold"),
            relief="flat", padx=15, cursor="hand2",
            command=self._apply_date_filter
        ).pack(side="left", padx=15)

        # Sıfırla Butonu
        tk.Button(
            row2, text="TEMİZLE ↺",
            bg="#f1f5f9", fg=self.style["accent"], font=("Segoe UI", 9, "bold"),
            relief="flat", padx=10, cursor="hand2",
            command=self._reset_filters
        ).pack(side="left", padx=5)

        #liste alan
        list_container = tk.Frame(content, bg=self.style["bg_main"])
        list_container.pack(fill="both", expand=True, padx=40, pady=20)

        self.canvas = tk.Canvas(list_container, bg=self.style["bg_main"], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=self.canvas.yview)

        self.scroll_frame = tk.Frame(self.canvas, bg=self.style["bg_main"])
        self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw", width=900)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.bind_all("<MouseWheel>", self._on_mousewheel)

    def _create_calendar(self, parent):
        return DateEntry(
            parent, width=12, background='white', foreground='black', borderwidth=1,
            date_pattern='yyyy-mm-dd', font=("Segoe UI", 10),
            selectbackground=self.style["accent"], selectforeground='white'
        )

    #mantık

    def _apply_date_filter(self):
        self.use_date_filter.set(True)
        self.load_data()

    def _reset_filters(self):
        self.search_var.set("")
        self.use_date_filter.set(False)
        now = datetime.now().date()
        self.date_start.set_date(now)
        self.date_end.set_date(now)
        self.load_data()

    def load_data(self):
        for w in self.scroll_frame.winfo_children(): w.destroy()

        # 1. Tüm veriyi çek
        data = list_completed_history()

        # 2. Metin Filtresi
        q = self.search_var.get().lower().strip()
        filtered_data = []

        for r in data:
            # Metin eşleşmesi
            text_match = True
            if q:
                blob = f"{r.get('plaka', '')} {r.get('marka', '')} {r.get('model', '')} {r.get('kiralayan', '')}".lower()
                if q not in blob:
                    text_match = False

            # Tarih eşleşmesi
            date_match = True
            if self.use_date_filter.get():
                # Teslim Tarihine göre (Bitis) filtreliyoruz
                r_end_str = r.get("bitis")
                try:
                    r_date = datetime.strptime(r_end_str, "%Y-%m-%d").date()
                    s_date = self.date_start.get_date()
                    e_date = self.date_end.get_date()

                    if not (s_date <= r_date <= e_date):
                        date_match = False
                except:
                    date_match = False

            if text_match and date_match:
                filtered_data.append(r)

        # 3. Listeleme
        if not filtered_data:
            self._show_empty()
            return

        tk.Label(self.scroll_frame, text=f"Sonuçlar ({len(filtered_data)})", font=("Segoe UI", 10, "bold"),
                 fg=self.style["text_grey"], bg=self.style["bg_main"]).pack(anchor="w", pady=(0, 10))

        for r in filtered_data:
            self._create_card(r)

    def _create_card(self, r):
        card = tk.Frame(self.scroll_frame, bg=self.style["card_bg"], highlightthickness=1,
                        highlightbackground=self.style["border"], padx=15, pady=15)
        card.pack(fill="x", pady=6)

        card.columnconfigure(1, weight=1)

        # Sol
        f_left = tk.Frame(card, bg=self.style["card_bg"])
        f_left.pack(side="left", padx=(0, 20))
        tk.Label(f_left, text=r.get('plaka', '???'), font=("Segoe UI", 14, "bold"), fg=self.style["accent"],
                 bg=self.style["card_bg"]).pack(anchor="w")
        tk.Label(f_left, text=f"{r.get('marka')} {r.get('model')}", font=("Segoe UI", 10), fg=self.style["text_dark"],
                 bg=self.style["card_bg"]).pack(anchor="w")

        # Orta
        f_mid = tk.Frame(card, bg=self.style["card_bg"])
        f_mid.pack(side="left", fill="x", expand=True)
        tk.Label(f_mid, text=r.get('kiralayan', 'Bilinmiyor'), font=("Segoe UI", 12, "bold"),
                 fg=self.style["text_dark"], bg=self.style["card_bg"]).pack(anchor="w")
        dates = f"Tarih: {r.get('baslangic')}  ➝  {r.get('bitis')} ({r.get('gun_sayisi')} Gün)"
        tk.Label(f_mid, text=dates, font=("Segoe UI", 10), fg=self.style["text_grey"], bg=self.style["card_bg"]).pack(
            anchor="w", pady=(2, 0))

        # Sağ
        f_right = tk.Frame(card, bg=self.style["card_bg"])
        f_right.pack(side="right")
        total = r.get('toplam_ucret', 0)
        tk.Label(f_right, text="ÖDENEN TUTAR", font=("Segoe UI", 8, "bold"), fg=self.style["text_grey"],
                 bg=self.style["card_bg"]).pack(anchor="e")
        tk.Label(f_right, text=f"{total:,.2f} ₺", font=("Segoe UI", 16, "bold"), fg=self.style["success"],
                 bg=self.style["card_bg"]).pack(anchor="e")

    def _show_empty(self):
        c = tk.Frame(self.scroll_frame, bg=self.style["bg_main"])
        c.pack(pady=50)
        tk.Label(c, text="📂", font=("Segoe UI Emoji", 32), bg=self.style["bg_main"]).pack()
        tk.Label(c, text="Kayıt Bulunamadı", font=("Segoe UI", 14, "bold"), fg=self.style["text_dark"],
                 bg=self.style["bg_main"]).pack()
        tk.Label(c, text="Filtreleri değiştirmeyi deneyin.", font=("Segoe UI", 10), fg=self.style["text_grey"],
                 bg=self.style["bg_main"]).pack()

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")