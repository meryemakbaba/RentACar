import tkinter as tk
from tkinter import messagebox, ttk
from core.rental_service import list_future_reservations, cancel_reservation


class FutureReservationsPage(tk.Frame):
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
            sidebar, text="İleri tarihli\nrezervasyonları\nburadan yönetin.",
            fg="#666", bg=self.style["bg_sidebar"], font=("Segoe UI", 9), justify="center"
        ).pack(side="bottom", pady=30)

        content = tk.Frame(self, bg=self.style["bg_main"])
        content.pack(side="right", fill="both", expand=True)

        header = tk.Frame(content, bg=self.style["bg_main"], height=80)
        header.pack(fill="x", padx=40, pady=(30, 10))
        tk.Label(header, text="GELECEK PLANLAR", fg=self.style["accent"], bg=self.style["bg_main"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(header, text="Rezervasyon Listesi", fg=self.style["text_dark"], bg=self.style["bg_main"],
                 font=("Segoe UI", 26, "bold")).pack(anchor="w")

        search_card = tk.Frame(content, bg=self.style["card_bg"], highlightthickness=1,
                               highlightbackground=self.style["border"], padx=20, pady=20)
        search_card.pack(fill="x", padx=40, pady=10)

        search_card.columnconfigure(1, weight=1)

        tk.Label(search_card, text="🔍 ARA:", font=("Segoe UI", 11, "bold"), fg=self.style["text_dark"],
                 bg=self.style["card_bg"]).grid(row=0, column=0, padx=(0, 15))

        input_frame = tk.Frame(search_card, bg=self.style["input_bg"], highlightthickness=1,
                               highlightbackground=self.style["border"])
        input_frame.grid(row=0, column=1, sticky="ew")

        entry = tk.Entry(
            input_frame, textvariable=self.search_var,
            font=("Segoe UI", 11), bg=self.style["input_bg"], bd=0, fg=self.style["text_dark"]
        )
        entry.pack(fill="x", padx=10, pady=8)

        tk.Label(search_card, text="(Plaka veya Müşteri Adı)", font=("Segoe UI", 9), fg=self.style["text_grey"],
                 bg=self.style["card_bg"]).grid(row=1, column=1, sticky="w", pady=(5, 0))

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

    def load_data(self):
        for w in self.scroll_frame.winfo_children(): w.destroy()

        q = self.search_var.get().lower().strip()
        data = list_future_reservations()

        filtered_data = []
        if q:
            for r in data:
                blob = f"{r.get('plaka', '')} {r.get('kiralayan', '')}".lower()
                if q in blob:
                    filtered_data.append(r)
        else:
            filtered_data = data

        if not filtered_data:
            c = tk.Frame(self.scroll_frame, bg=self.style["bg_main"])
            c.pack(pady=50)
            tk.Label(c, text="📅", font=("Segoe UI Emoji", 32), bg=self.style["bg_main"]).pack()
            tk.Label(c, text="Gelecek Kayıt Bulunamadı", font=("Segoe UI", 14, "bold"), fg=self.style["text_dark"],
                     bg=self.style["bg_main"]).pack()
            return

        tk.Label(self.scroll_frame, text=f"Bekleyen Rezervasyon: {len(filtered_data)}", font=("Segoe UI", 10, "bold"),
                 fg=self.style["text_grey"], bg=self.style["bg_main"]).pack(anchor="w", pady=(0, 10))

        for r in filtered_data:
            self._create_card(r)

    def _create_card(self, r):
        card = tk.Frame(self.scroll_frame, bg=self.style["card_bg"], highlightthickness=1,
                        highlightbackground=self.style["border"], padx=15, pady=15)
        card.pack(fill="x", pady=6)

        card.columnconfigure(1, weight=1)

        f_left = tk.Frame(card, bg=self.style["card_bg"])
        f_left.pack(side="left", padx=(0, 20))

        tk.Label(f_left, text=r.get('plaka', '???'), font=("Segoe UI", 14, "bold"), fg=self.style["accent"],
                 bg=self.style["card_bg"]).pack(anchor="w")
        tk.Label(f_left, text=f"{r.get('marka')} {r.get('model')}", font=("Segoe UI", 10), fg=self.style["text_dark"],
                 bg=self.style["card_bg"]).pack(anchor="w")

        f_mid = tk.Frame(card, bg=self.style["card_bg"])
        f_mid.pack(side="left", fill="x", expand=True)

        tk.Label(f_mid, text=r.get('kiralayan', 'Bilinmiyor'), font=("Segoe UI", 12, "bold"),
                 fg=self.style["text_dark"], bg=self.style["card_bg"]).pack(anchor="w")
        dates = f"Tarih: {r.get('baslangic')}  ➝  {r.get('bitis')} ({r.get('gun_sayisi')} Gün)"
        tk.Label(f_mid, text=dates, font=("Segoe UI", 10), fg=self.style["text_grey"], bg=self.style["card_bg"]).pack(
            anchor="w", pady=(2, 0))

        f_right = tk.Frame(card, bg=self.style["card_bg"])
        f_right.pack(side="right")

        total = r.get('toplam_ucret', 0)
        tk.Label(f_right, text=f"{total:,.2f} ₺", font=("Segoe UI", 14, "bold"), fg=self.style["success"],
                 bg=self.style["card_bg"]).pack(anchor="e", pady=(0, 5))

        tk.Button(
            f_right, text="İPTAL ET",
            bg="#FFF1F2", fg=self.style["accent"],
            font=("Segoe UI", 9, "bold"), relief="flat",
            padx=15, pady=5, cursor="hand2",
            command=lambda i=r["id"]: self._cancel(i)
        ).pack(anchor="e")

    def _cancel(self, reservation_id):
        if messagebox.askyesno("Onay", "Bu rezervasyon iptal edilecek.\nEmin misiniz?"):
            cancel_reservation(reservation_id)
            self.load_data()

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")