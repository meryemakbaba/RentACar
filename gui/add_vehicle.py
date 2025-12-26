import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

from data_handler import IMAGES_DIR
from core.vehicle_service import add_vehicle


class AddVehiclePage(tk.Frame):
    def __init__(self, master, app, colors=None):
        self.style = {
            "bg_sidebar": "#000205",  # Sidebar
            "bg_main": "#F1F5F9",  # İçerik - Açık Gri
            "card_bg": "#FFFFFF",  # Kart - Beyaz
            "accent": "#fc0703",  # Vurgu  turuncumsu
            "text_head": "#1E293B",  # Başlıklar
            "text_sub": "#64748B",  # Alt Yazılar
            "input_bg": "#F8FAFC",  # Input İçi
            "border": "#E2E8F0"  # Çizgiler
        }

        super().__init__(master, bg=self.style["bg_main"])
        self.app = app
        self.selected_image_path = None
        self.preview_image = None

        self._build_ui()

    def _build_ui(self):
        sidebar = tk.Frame(self, bg=self.style["bg_sidebar"], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Logo
        logo_area = tk.Frame(sidebar, bg=self.style["bg_sidebar"], pady=40)
        logo_area.pack(fill="x")
        tk.Label(logo_area, text="RENT", fg="white", bg=self.style["bg_sidebar"], font=("Segoe UI", 24)).pack()
        tk.Label(logo_area, text="A CAR", fg=self.style["accent"], bg=self.style["bg_sidebar"],
                 font=("Segoe UI", 24, "bold")).pack()

        tk.Frame(sidebar, bg="#1E293B", height=1).pack(fill="x", padx=30, pady=20)  # Çizgi

        # Geri Dön Butonu
        btn_back = tk.Button(
            sidebar,
            text="MENÜYE DÖN",
            bg=self.style["bg_sidebar"], fg="white", font=("Segoe UI", 11, "bold"),
            bd=0, activebackground="#111", activeforeground=self.style["accent"],
            cursor="hand2", command=self.app.show_menu
        )
        btn_back.pack(pady=20, fill="x")

        #sağ içeril
        content = tk.Frame(self, bg=self.style["bg_main"])
        content.pack(side="right", fill="both", expand=True)


        header = tk.Frame(content, bg=self.style["bg_main"], height=60)
        header.pack(fill="x", padx=50, pady=(20, 10))
        tk.Label(header, text="Araç Envanter Yönetimi / Yeni Araç Ekle", fg=self.style["text_sub"],
                 bg=self.style["bg_main"], font=("Segoe UI", 10, "bold")).pack(anchor="w")

        #ana kart
        card = tk.Frame(content, bg=self.style["card_bg"], highlightbackground=self.style["border"],
                        highlightthickness=1)
        card.pack(fill="both", expand=True, padx=50, pady=(0, 30))

        # A. FOTOĞRAF ALANI
        img_section = tk.Frame(card, bg=self.style["card_bg"], pady=10)
        img_section.pack(fill="x", side="top")

        self.preview_frame = tk.Frame(img_section, bg="#FAFAFA", width=200, height=120,
                                      highlightbackground=self.style["border"], highlightthickness=2)
        self.preview_frame.pack(pady=5)
        self.preview_frame.pack_propagate(False)

        self.lbl_preview = tk.Label(self.preview_frame, text="Fotoğraf Yok", bg="#FAFAFA", fg="#AAA",
                                    font=("Segoe UI", 9))
        self.lbl_preview.pack(fill="both", expand=True)

        tk.Button(
            img_section, text="Fotoğraf Seç 📂", command=self.select_image,
            bg=self.style["text_head"], fg="white", font=("Segoe UI", 8, "bold"),
            relief="flat", padx=10, pady=4, cursor="hand2"
        ).pack(pady=2)

        self.lbl_filename = tk.Label(img_section, text="", bg=self.style["card_bg"], fg="#666", font=("Segoe UI", 8))
        self.lbl_filename.pack()

        tk.Frame(card, bg=self.style["bg_main"], height=1).pack(fill="x", padx=40, pady=5)  # Çizgi

        # B. FORM ALANLARI
        form_section = tk.Frame(card, bg=self.style["card_bg"], padx=60, pady=5)
        form_section.pack(side="top", fill="both", expand=True)

        # Inputları oluşturuyoruz
        self.entry_plaka = self._modern_input(form_section, "PLAKA", "Örn: 34 VR 1024")
        self.entry_marka = self._modern_input(form_section, "MARKA", "Örn: BMW")
        self.entry_model = self._modern_input(form_section, "MODEL", "Örn: 520i")

        # Günlük Ücret (Orijinal fonksiyonalite: validasyon komutu ile)
        vcmd = (self.register(self._validate_number), "%P")
        self.entry_ucret = self._modern_input(form_section, "GÜNLÜK ÜCRET (₺)", "0.00", vcmd)

        # C. KAYDET BUTONU
        btn_save = tk.Button(
            form_section,
            text="KAYDET VE OLUŞTUR",
            bg=self.style["bg_sidebar"], fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat", pady=10,
            cursor="hand2",
            command=self.save_vehicle
        )
        btn_save.pack(fill="x", pady=20)

    #yardımcı ui
    def _modern_input(self, parent, label, placeholder="", validate_cmd=None):
        container = tk.Frame(parent, bg=self.style["card_bg"])
        container.pack(fill="x", pady=5)  # pady azaltıldı

        tk.Label(container, text=label, font=("Segoe UI", 9, "bold"), bg=self.style["card_bg"],
                 fg=self.style["text_sub"]).pack(anchor="w")

        wrap = tk.Frame(container, bg=self.style["input_bg"], highlightbackground=self.style["border"],
                        highlightthickness=1)
        wrap.pack(fill="x")

        opts = {"bg": self.style["input_bg"], "bd": 0, "font": ("Segoe UI", 11), "fg": self.style["text_head"]}
        if validate_cmd:
            opts["validate"] = "key"
            opts["validatecommand"] = validate_cmd

        entry = tk.Entry(wrap, **opts)
        entry.pack(fill="x", padx=10, pady=6)
        return entry

    #mantık
    def _validate_number(self, value: str) -> bool:
        if value == "": return True
        try:
            float(value)
            return True
        except ValueError:
            return False

    def select_image(self):
        file = filedialog.askopenfilename(
            title="Araç Fotoğrafı Seç",
            filetypes=[("Resim Dosyaları", "*.png *.jpg *.jpeg *.gif")]
        )
        if file:
            self.selected_image_path = file
            filename = os.path.basename(file)
            self.lbl_filename.config(text=filename)

            try:
                img = Image.open(file)
                img.thumbnail((200, 120))
                photo = ImageTk.PhotoImage(img)
                self.lbl_preview.config(image=photo, text="")
                self.preview_image = photo
            except Exception:
                self.lbl_preview.config(image="", text="Hata")

    def validate_form(self):
        return all([
            self.entry_plaka.get().strip(),
            self.entry_marka.get().strip(),
            self.entry_model.get().strip(),
            self.entry_ucret.get().strip(),
            self.selected_image_path
        ])

    def save_vehicle(self):
        if not self.validate_form():
            messagebox.showwarning("Eksik Bilgi", "Lütfen tüm bilgileri doldurun ve bir fotoğraf seçin.")
            return

        plaka = self.entry_plaka.get().strip().upper()
        marka = self.entry_marka.get().strip()
        model = self.entry_model.get().strip()

        try:
            ucret = float(self.entry_ucret.get().strip())
        except ValueError:
            messagebox.showerror("Hata", "Ücret sayısal olmalıdır.")
            return

        try:
            safe_name = plaka.replace(" ", "_")
            ext = os.path.splitext(self.selected_image_path)[1]
            dest_path = os.path.join(IMAGES_DIR, safe_name + ext)
            shutil.copy2(self.selected_image_path, dest_path)

            success = add_vehicle(plaka, marka, model, ucret, dest_path)

            if success:
                messagebox.showinfo("Başarılı", f"{plaka} sisteme eklendi.")
                # Formu temizle
                self.entry_plaka.delete(0, tk.END)
                self.entry_marka.delete(0, tk.END)
                self.entry_model.delete(0, tk.END)
                self.entry_ucret.delete(0, tk.END)
                self.lbl_preview.config(image="", text="Fotoğraf Yok")
                self.selected_image_path = None
                self.lbl_filename.config(text="")
            else:
                messagebox.showerror("Hata", "Bu plaka zaten kayıtlı.")

        except Exception as e:
            messagebox.showerror("Sistem Hatası", str(e))