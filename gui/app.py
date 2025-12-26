import tkinter as tk
from tkinter import messagebox

from gui.menu import MenuPage
from gui.add_vehicle import AddVehiclePage
from gui.vehicle_gallery import VehicleGalleryPage
from gui.history_page import HistoryPage
from gui.rent_vehicle_page import RentVehiclePage
from gui.reservation_dashboard import ReservationDashboardPage

from core.vehicle_service import list_vehicles
from gui.future_reservations_page import FutureReservationsPage


#ana controller sınıfı
class App:

    def __init__(self, root):
        self.root = root

        # Genel renk paleti
        self.colors = {
            "bg": "#FFFFFF",
            "card": "#FFFFFF",
            "text": "#333333",
            "accent": "#4A90E2",
            "success": "#1DB954",
            "danger": "#FF4D4F",
            "warning": "#FFC53D"
        }

        self.root.configure(bg=self.colors["bg"])

        self.container = tk.Frame(self.root, bg=self.colors["bg"])
        self.container.pack(fill="both", expand=True)

        self.rent_mode = False
        self.show_menu()

    def clear_screen(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    # sayfa geçişleri

    def show_menu(self):
        self.rent_mode = False
        self.clear_screen()
        MenuPage(self.container, self, self.colors).pack(fill="both", expand=True)

    def show_add_vehicle(self):
        self.rent_mode = False
        self.clear_screen()
        AddVehiclePage(self.container, self, self.colors).pack(fill="both", expand=True)

    def show_vehicle_gallery(self):
        self.rent_mode = False
        self.clear_screen()
        vehicles = list_vehicles()
        VehicleGalleryPage(
            self.container, self, vehicles, self.colors
        ).pack(fill="both", expand=True)

    def show_history(self):
        self.rent_mode = False
        self.clear_screen()
        HistoryPage(self.container, self, self.colors).pack(fill="both", expand=True)

    def show_reservation_dashboard(self):
        self.rent_mode = False
        self.clear_screen()
        ReservationDashboardPage(
            self.container, self, self.colors
        ).pack(fill="both", expand=True)

    def show_rent_vehicle(self):
        self.rent_mode = False
        self.clear_screen()
        RentVehiclePage(
            self.container, self, self.colors
        ).pack(fill="both", expand=True)

    def show_future_reservations(self):
        self.clear_screen()
        FutureReservationsPage(self.container, self, self.colors).pack(fill="both", expand=True)

    def show_rental_start(self):
        self.show_rent_vehicle()

    def refresh_gallery(self):
        self.show_vehicle_gallery()