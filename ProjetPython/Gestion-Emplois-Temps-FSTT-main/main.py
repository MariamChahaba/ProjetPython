# Fichier: main.py
import customtkinter as ctk
from views.frontend import MainApp


def main():
    ctk.set_appearance_mode("light")
    app = MainApp()
    app.mainloop()


if __name__ == "__main__":
    main()