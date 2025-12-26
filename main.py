import tkinter as tk
from gui.app import App


def main():
    root = tk.Tk()
    root.title("RentACar Sistemi")
    root.geometry("1300x800")
    root.minsize(1100, 700)

    # Arka plan rengi
    root.configure(bg="#FFFFFF")

    #Ana uygulamayı başlat
    app = App(root)

    #Tk döngüsü başlat
    root.mainloop()


if __name__ == "__main__":
    main()
