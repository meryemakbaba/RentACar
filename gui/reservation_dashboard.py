import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime

from core.rental_service import (
    list_today_dashboard,
    mark_picked_up,
    mark_returned,
    cancel_reservation,
    calculate_return_price
)


class ReservationDashboardPage(tk.Frame):
    def __init__(self, master, app, colors=None):

        self.style = {
            "bg_sidebar": "#000000",
            "bg_main": "#F8FAFC",
            "card_bg": "#FFFFFF",
            "accent": "#fc0703",
            "text_dark": "#0F172A",
            "text_grey": "#64748B",
            "border": "#E2E8F0",
            "success": "#22C55E",
            "danger": "#EF4444",
            "warning": "#F59E0B"
        }

        super().__init__(master, bg=self.style["bg_main"])
        self.app = app

        self._build_ui()
        self.load_today()

    def _build_ui(self):
        # 1. SIDEBAR
        sidebar = tk.Frame(self, bg=self.style["bg_sidebar"], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        logo_area = tk.Frame(sidebar, bg=self.style["bg_sidebar"], pady=50)
        logo_area.pack(fill="x")
        tk.Label(logo_area, text="RENT", fg="white", bg=self.style["bg_sidebar"], font=("Segoe UI", 24)).pack()
        tk.Label(logo_area, text="A CAR", fg=self.style["accent"], bg=self.style["bg_sidebar"],
                 font=("Segoe UI", 24, "bold")).pack()

        tk.Frame(sidebar, bg="#333", height=1).pack(fill="x", padx=40, pady=20)

        btn_back = tk.Button(
            sidebar, text="⟵ MENÜYE DÖN",
            bg=self.style["bg_sidebar"], fg="white", font=("Segoe UI", 10, "bold"),
            bd=0, activebackground="#111", activeforeground=self.style["accent"],
            cursor="hand2", command=self.app.show_menu
        )
        btn_back.pack(pady=20, fill="x")

        self.lbl_summary = tk.Label(sidebar, text="", fg="#999", bg=self.style["bg_sidebar"], font=("Segoe UI", 9),
                                    justify="center")
        self.lbl_summary.pack(side="bottom", pady=30)

        # 2. İÇERİK (SCROLLABLE)
        content_area = tk.Frame(self, bg=self.style["bg_main"])
        content_area.pack(side="right", fill="both", expand=True)

        header = tk.Frame(content_area, bg=self.style["bg_main"], height=80)
        header.pack(fill="x", padx=40, pady=(30, 10))
        tk.Label(header, text="GÜNLÜK OPERASYON", fg=self.style["accent"], bg=self.style["bg_main"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(header, text="Rezervasyon Günlüğü", fg=self.style["text_dark"], bg=self.style["bg_main"],
                 font=("Segoe UI", 26, "bold")).pack(anchor="w")

        self.canvas = tk.Canvas(content_area, bg=self.style["bg_main"], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(content_area, orient="vertical", command=self.canvas.yview)

        self.scroll_frame = tk.Frame(self.canvas, bg=self.style["bg_main"])
        self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw", width=950)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True, padx=20)
        self.scrollbar.pack(side="right", fill="y")

        self.bind_all("<MouseWheel>", self._on_mousewheel)

    def load_today(self):
        for w in self.scroll_frame.winfo_children(): w.destroy()

        data = list_today_dashboard()

        pickups = data.get("pickups", [])
        returns = data.get("returns", [])
        overdue = data.get("overdue", [])

        # Özet
        summary_text = f"BUGÜNÜN ÖZETİ\n\n🔴 {len(overdue)} Sorunlu/Geciken\n📥 {len(pickups)} Teslim Alma\n📤 {len(returns)} İade/Aktif"
        self.lbl_summary.config(text=summary_text)

        # BÖLÜM 1: GECİKENLER (En Üstte)
        if overdue:
            self._create_section("🔴 DİKKAT: GECİKEN İŞLEMLER", overdue, danger=True)

        # BÖLÜM 2: TESLİM ALMA (Pickups)
        self._create_section("📥 BUGÜN BAŞLAYANLAR (Müşteriye Ver)", pickups, mode="pickup")

        # BÖLÜM 3: İADE ALMA (Returns)
        self._create_section("📤 İADE BEKLENENLER (Müşteriden Al)", returns, mode="return")

    def _create_section(self, title, records, mode=None, danger=False):
        header_color = self.style["danger"] if danger else self.style["text_dark"]

        frame = tk.Frame(self.scroll_frame, bg=self.style["bg_main"], pady=10, padx=20)
        frame.pack(fill="x", pady=10)

        tk.Label(frame, text=title, font=("Segoe UI", 12, "bold"), fg=header_color, bg=self.style["bg_main"]).pack(
            anchor="w", pady=(0, 10))

        if not records:
            tk.Label(frame, text="Kayıt bulunmuyor.", font=("Segoe UI", 10, "italic"), fg="#999",
                     bg=self.style["bg_main"]).pack(anchor="w")
            return

        for r in records:
            self._create_card(frame, r, mode, danger)

    def _create_card(self, parent, r, mode, danger):
        card_bg = "#FEF2F2" if danger else self.style["card_bg"]
        border_color = self.style["danger"] if danger else self.style["border"]

        card = tk.Frame(parent, bg=card_bg, highlightthickness=1, highlightbackground=border_color, padx=15, pady=15)
        card.pack(fill="x", pady=6)

        card.columnconfigure(0, weight=2)
        card.columnconfigure(1, weight=2)
        card.columnconfigure(2, weight=1)

        # Bilgiler
        f1 = tk.Frame(card, bg=card_bg)
        f1.grid(row=0, column=0, sticky="w")
        tk.Label(f1, text=r['plaka'], font=("Segoe UI", 14, "bold"), fg=self.style["text_dark"], bg=card_bg).pack(
            anchor="w")
        tk.Label(f1, text=f"{r.get('marka', '')} {r.get('model', '')}", font=("Segoe UI", 10),
                 fg=self.style["text_grey"], bg=card_bg).pack(anchor="w")

        f2 = tk.Frame(card, bg=card_bg)
        f2.grid(row=0, column=1, sticky="w")
        tk.Label(f2, text=r.get('kiralayan', 'Bilinmiyor'), font=("Segoe UI", 11, "bold"), fg=self.style["text_dark"],
                 bg=card_bg).pack(anchor="w")
        dates = f"{r.get('baslangic')} ➝ {r.get('bitis')}"
        tk.Label(f2, text=dates, font=("Segoe UI", 10), fg=self.style["text_grey"], bg=card_bg).pack(anchor="w")


        if r.get("status_note"):
            tk.Label(f2, text=r["status_note"], font=("Segoe UI", 9, "bold"), fg=self.style["danger"], bg=card_bg).pack(
                anchor="w")

        # Butonlar
        f3 = tk.Frame(card, bg=card_bg)
        f3.grid(row=0, column=2, sticky="e")

        # MANTIK:
        # Eğer 'danger' ise ve 'teslim_alindi' FALSE ise -> Bu bir "No Show"dur (Gelmeyen Müşteri). İade alınamaz, iptal edilir veya teslim edilir.
        # Eğer 'danger' ise ve 'teslim_alindi' TRUE ise -> Bu bir "Late Return"dür. İade alınır.

        is_picked_up = r.get("teslim_alindi")

        if not is_picked_up:
            # MÜŞTERİYE VERME (PICKUP)
            tk.Button(
                f3, text="TESLİM ET & FATURA ➜",
                bg=self.style["accent"], fg="white", font=("Segoe UI", 9, "bold"),
                relief="flat", padx=15, pady=8, cursor="hand2",
                command=lambda: self._open_invoice_popup(r)
            ).pack(side="right")
        else:
            # MÜŞTERİDEN ALMA (RETURN)
            btn_bg = self.style["danger"] if danger else "#0F172A"
            btn_text = "İADE AL (GECİKMELİ)" if danger else "İADE AL (Teslim Edildi)"

            tk.Button(
                f3, text=btn_text,
                bg=btn_bg, fg="white", font=("Segoe UI", 9, "bold"),
                relief="flat", padx=15, pady=8, cursor="hand2",
                command=lambda: self._return_process(r['id'])
            ).pack(side="right")

    #teslim faturası
    def _open_invoice_popup(self, r):
        win = tk.Toplevel(self)
        win.title("Kiralama Sözleşmesi")
        self._center_popup(win, 450, 550)
        win.configure(bg="white")
        win.grab_set()

        # Başlık
        tk.Label(win, text="KİRALAMA BAŞLANGIÇ", fg="white", bg=self.style["text_dark"], font=("Segoe UI", 14, "bold"),
                 pady=15).pack(fill="x")

        content = tk.Frame(win, bg="white", padx=30, pady=20)
        content.pack(fill="both", expand=True)

        self._row(content, "Müşteri:", r.get('kiralayan'))
        self._row(content, "Araç:", f"{r.get('plaka')} ({r.get('marka')})")
        ttk.Separator(content).pack(fill="x", pady=10)
        self._row(content, "Planlanan Bitiş:", r.get('bitis'))
        self._row(content, "Gün Sayısı:", f"{r.get('gun_sayisi')} Gün")

        # Tutar
        total = r.get('toplam_ucret', 0)
        self._price_box(content, "ÖDENECEK TUTAR", total)

        # Butonlar
        btn_area = tk.Frame(win, bg="white", pady=20, padx=30)
        btn_area.pack(side="bottom", fill="x")

        tk.Button(btn_area, text="İPTAL (Gelmedi)", bg="#FFF1F2", fg=self.style["danger"], font=("Segoe UI", 9, "bold"),
                  relief="flat", pady=10, command=lambda: self._cancel_action(r['id'], win)).pack(side="left")
        tk.Button(btn_area, text="ÖDEME ALINDI & ANAHTARI VER", bg=self.style["success"], fg="white",
                  font=("Segoe UI", 9, "bold"), relief="flat", pady=10,
                  command=lambda: self._confirm_pickup_action(r['id'], win)).pack(side="right", fill="x", expand=True,
                                                                                  padx=(10, 0))

    # iade alma faturası dinamik
    def _return_process(self, rid):
        # Önce hesaplama yap
        calc = calculate_return_price(rid)
        if not calc:
            messagebox.showerror("Hata", "Hesaplama yapılamadı.")
            return

        win = tk.Toplevel(self)
        win.title("İade İşlemi")
        self._center_popup(win, 450, 600)
        win.configure(bg="white")
        win.grab_set()

        # Başlık Rengi (Gecikme varsa kırmızı)
        bg_head = self.style["danger"] if calc["late"] else self.style["text_dark"]
        title_txt = "GECİKMELİ İADE" if calc["late"] else "ARAÇ İADE İŞLEMİ"

        tk.Label(win, text=title_txt, fg="white", bg=bg_head, font=("Segoe UI", 14, "bold"), pady=15).pack(fill="x")

        content = tk.Frame(win, bg="white", padx=30, pady=20)
        content.pack(fill="both", expand=True)

        if calc["late"]:
            tk.Label(content, text="⚠️ DİKKAT: Araç geç teslim ediliyor!", fg=self.style["danger"], bg="white",
                     font=("Segoe UI", 11, "bold")).pack(pady=(0, 10))

        self._row(content, "Eski Tutar:", f"{calc['old_total']:.2f} ₺")
        self._row(content, "Gerçekleşen Süre:", f"{calc['days']} Gün")

        # Yeni Tutar
        self._price_box(content, "GÜNCEL TOPLAM TUTAR", calc['new_total'], warn=calc["late"])

        if calc["new_total"] > calc["old_total"]:
            diff = calc["new_total"] - calc["old_total"]
            tk.Label(content, text=f"(Fark: +{diff:.2f} ₺ Tahsil Edilmeli)", fg=self.style["danger"], bg="white").pack()

        # Butonlar
        btn_area = tk.Frame(win, bg="white", pady=20, padx=30)
        btn_area.pack(side="bottom", fill="x")

        tk.Button(btn_area, text="VAZGEÇ", bg="#f1f5f9", fg="#333", font=("Segoe UI", 9), relief="flat", pady=10,
                  command=win.destroy).pack(side="left")

        tk.Button(
            btn_area,
            text="KONTROLLER TAMAM & İADE AL",
            bg=self.style["success"], fg="white", font=("Segoe UI", 10, "bold"),
            relief="flat", pady=10,
            command=lambda: self._confirm_return_action(rid, win)
        ).pack(side="right", fill="x", expand=True, padx=(10, 0))


    def _row(self, parent, k, v):
        f = tk.Frame(parent, bg="white")
        f.pack(fill="x", pady=5)
        tk.Label(f, text=k, fg="#666", bg="white", font=("Segoe UI", 10)).pack(side="left")
        tk.Label(f, text=str(v), fg="#333", bg="white", font=("Segoe UI", 11, "bold")).pack(side="right")

    def _price_box(self, parent, title, amount, warn=False):
        color = self.style["danger"] if warn else self.style["success"]
        bg = "#FEF2F2" if warn else "#F0FDF4"

        f = tk.Frame(parent, bg=bg, padx=15, pady=15, highlightthickness=1, highlightbackground=color)
        f.pack(fill="x", pady=20)
        tk.Label(f, text=title, fg=color, bg=bg, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(f, text=f"{amount:,.2f} ₺", fg=color, bg=bg, font=("Segoe UI", 20, "bold")).pack(anchor="e")

    def _center_popup(self, win, w, h):
        ws = self.winfo_screenwidth()
        hs = self.winfo_screenheight()
        x = (ws / 2) - (w / 2)
        y = (hs / 2) - (h / 2)
        win.geometry(f"{w}x{h}+{int(x)}+{int(y)}")

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


    def _cancel_action(self, rid, popup):
        if messagebox.askyesno("İptal", "Rezervasyon iptal edilecek?", parent=popup):
            cancel_reservation(rid)
            popup.destroy()
            self.load_today()

    def _confirm_pickup_action(self, rid, popup):
        if mark_picked_up(rid):
            messagebox.showinfo("Başarılı", "Araç teslim edildi.", parent=popup)
            popup.destroy()
            self.load_today()

    def _confirm_return_action(self, rid, popup):
        if mark_returned(rid):
            messagebox.showinfo("Başarılı", "Araç iade alındı ve fiyat güncellendi.", parent=popup)
            popup.destroy()
            self.load_today()