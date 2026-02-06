import customtkinter as ctk
from tkinter import messagebox
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from data.manage_db import DatabaseManager

# Import the professional green theme
from views.theme import *

# Initialiser la base de données
DB = DatabaseManager(db_folder="database")


class LoginPage(ctk.CTkFrame):
    def __init__(self, master, on_login_success):
        super().__init__(master)
        self.on_login_success = on_login_success
        self.configure(fg_color=ACCENT_COLOR)
        self.pack(expand=True, fill="both")

        # Layout
        ctk.CTkLabel(
            self,
            text="Bienvenue à la plateforme de gestion des emplois du temps",
            font=("Arial", 28, "bold"),
            text_color=PRIMARY_COLOR,
            fg_color=ACCENT_COLOR
        ).pack(pady=(60, 10))
        
        ctk.CTkLabel(
            self,
            text="Université Abdelmalek Essaâdi - FST Tanger",
            font=("Arial", 22),
            text_color=SECONDARY_COLOR,
            fg_color=ACCENT_COLOR
        ).pack(pady=(0, 32))

        # Login form with green theme
        form = ctk.CTkFrame(self, fg_color=ACCENT_COLOR, corner_radius=18, border_width=2, border_color=BUTTON_SECONDARY)
        form.pack(pady=40, padx=80)
        
        ctk.CTkLabel(
            form,
            text="Connexion",
            font=(FONT_FAMILY, 30, FONT_WEIGHT_BOLD),
            text_color=SECONDARY_COLOR,
            fg_color=ACCENT_COLOR
        ).pack(pady=(32, 18))
        
        self.username_entry = ctk.CTkEntry(
            form,
            placeholder_text="Nom d'utilisateur",
            width=340,
            height=45,
            font=(FONT_FAMILY, 18),
            border_color=BUTTON_SECONDARY,
            fg_color=INPUT_BG
        )
        self.username_entry.pack(pady=(24, 18), padx=24)
        
        self.password_entry = ctk.CTkEntry(
            form,
            placeholder_text="Mot de passe",
            show="●",
            width=340,
            height=45,
            font=(FONT_FAMILY, 18),
            border_color=BUTTON_SECONDARY,
            fg_color=INPUT_BG
        )
        self.password_entry.pack(pady=(0, 28), padx=24)
        
        # Bind Enter key to login for both fields
        self.username_entry.bind("<Return>", lambda e: self.login())
        self.password_entry.bind("<Return>", lambda e: self.login())

        ctk.CTkButton(
            form,
            text="Se connecter",
            fg_color=BUTTON_PRIMARY,
            hover_color=BUTTON_PRIMARY_HOVER,
            text_color=BUTTON_PRIMARY_TEXT,
            command=self.login,
            width=260,
            height=50,
            font=(FONT_FAMILY, 20, FONT_WEIGHT_BOLD),
            corner_radius=RADIUS_MEDIUM
        ).pack(pady=(24, 8))

        # Oublié coordonnées ?
        ctk.CTkButton(
            form,
            text="Oublié coordonnées ?",
            fg_color="transparent",
            hover_color=TOPBAR_HOVER,
            text_color=SECONDARY_COLOR,
            font=(FONT_FAMILY, 16, "underline"),
            command=self.forgot_credentials
        ).pack(pady=(0, 24))

        # Footer
        ctk.CTkLabel(
            self,
            text="© 2026 Université Abdelmalek Essaâdi - FST Tanger. All rights reserved.",
            font=("Arial", 14),
            text_color=SECONDARY_COLOR,
            fg_color=ACCENT_COLOR
        ).pack(side="bottom", pady=18)

    def login(self):
        """Enhanced login with validation and better error handling"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        # Validate inputs
        if not username:
            messagebox.showerror("❌ Erreur de connexion", "Le nom d'utilisateur est requis.")
            self.username_entry.focus()
            return
        
        if not password:
            messagebox.showerror("❌ Erreur de connexion", "Le mot de passe est requis.")
            self.password_entry.focus()
            return
        
        # Attempt login
        try:
            user = DB.users.find_by_username(username)
            if user and user.get("password") == password:
                messagebox.showinfo("✓ Connexion réussie", f"Bienvenue, {user.get('username', 'Utilisateur')}!")
                self.on_login_success(user)
            else:
                # More specific error messages
                if not user:
                    messagebox.showerror(
                        "❌ Échec de connexion", 
                        f"Le nom d'utilisateur '{username}' n'existe pas.\\n\\nVeuillez vérifier votre saisie ou contacter la scolarité."
                    )
                else:
                    messagebox.showerror(
                        "❌ Échec de connexion", 
                        "Mot de passe incorrect.\\n\\nVeuillez réessayer ou cliquer sur 'Oublié coordonnées ?'"
                    )
                # Clear password field for security
                self.password_entry.delete(0, 'end')
                self.password_entry.focus()
        except Exception as e:
            messagebox.showerror(
                "❌ Erreur système", 
                f"Une erreur est survenue lors de la connexion:\\n{str(e)}\\n\\nVeuillez contacter l'administrateur."
            )

    def forgot_credentials(self):
        """Enhanced forgot credentials dialog"""
        messagebox.showinfo(
            "📧 Oublié coordonnées ?", 
            "Pour récupérer vos accès:\\n\\n"\
            "1. Contactez la scolarité de la FSTT\\n"\
            "2. Fournissez votre numéro d'étudiant ou CNE\\n"\
            "3. Munissez-vous d'une pièce d'identité\\n\\n"\
            "📞 Horaires: Lundi-Vendredi 9h-17h"
        )
