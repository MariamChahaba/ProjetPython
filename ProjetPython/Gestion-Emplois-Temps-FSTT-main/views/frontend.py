import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

import customtkinter as ctk

from login import LoginPage
from admin_dashboard import AdminDashboardPage
from prof_dashboard import ProfDashboardPage
from student_dashboard import StudentDashboardPage

# Import the professional green theme
from theme import *


class DashboardPage(ctk.CTkFrame):
    """Fallback dashboard for unknown roles"""
    def __init__(self, master, user):
        super().__init__(master)
        self.pack(expand=True, fill="both")
        self.configure(fg_color=BG_PRIMARY)
        role = user.get("role", "user").capitalize()
        name = user.get("username", "")
        
        ctk.CTkLabel(
            self, 
            text=f"Bienvenue {role}", 
            font=(FONT_FAMILY, 28, FONT_WEIGHT_BOLD), 
            text_color=SECONDARY_COLOR
        ).pack(pady=40)
        
        ctk.CTkLabel(
            self, 
            text=f"Bonjour, {name}!", 
            font=(FONT_FAMILY, 20), 
            text_color=TEXT_SECONDARY
        ).pack(pady=10)


class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Gestion Emplois du Temps - Connexion")
        self.geometry("1100x800")
        self.resizable(True, True)
        
        # Set minimum window size for better UX
        self.minsize(900, 700)
        
        self.show_login()

    def show_login(self):
        """Show login page"""
        self.clear_widgets()
        LoginPage(self, self.on_login_success)
    
    def logout(self):
        """Logout and return to login page"""
        self.show_login()

    def on_login_success(self, user):
        """Handle successful login"""
        self.clear_widgets()
        role = user.get('role')
        
        if role == 'admin':
            AdminDashboardPage(self, user, self.logout)
            self.title("Dashboard - Administrateur")
        elif role == 'professor':
            ProfDashboardPage(self, user, self.logout)
            self.title("Dashboard - Professeur")
        elif role == 'student':
            StudentDashboardPage(self, user, self.logout)
            self.title("Dashboard - Étudiant")
        else:
            DashboardPage(self, user)
            self.title(f"Dashboard - {role.capitalize() if role else 'User'}")

    def clear_widgets(self):
        for widget in self.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    app = MainApp()
    app.mainloop()