
import customtkinter as ctk
from tkinter import messagebox
import sys
import os
from PIL import Image
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from controllers.admin_controller import AdminController
from data.manage_db import DatabaseManager

# Lazy load heavy libraries
_matplotlib_loaded = False
_plt = None
_FigureCanvasTkAgg = None
_sns = None

def _load_matplotlib():
    global _matplotlib_loaded, _plt, _FigureCanvasTkAgg, _sns
    if not _matplotlib_loaded:
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        import seaborn as sns
        _plt = plt
        _FigureCanvasTkAgg = FigureCanvasTkAgg
        _sns = sns
        _matplotlib_loaded = True
    return _plt, _FigureCanvasTkAgg, _sns

# Icon cache to avoid repeated SVG conversions
_icon_cache = {}

# Import the professional green theme
from views.theme import *

class AdminDashboardPage(ctk.CTkFrame):
    def __init__(self, master, user, logout_callback=None):
        super().__init__(master)
        self.pack(expand=True, fill="both")
        self.admin_id = user.get("id")
        self.user = user
        self.logout_callback = logout_callback
        self.controller = AdminController()
        self.db = DatabaseManager()
        # Main content area with light green background
        self.content = ctk.CTkFrame(self, fg_color=BG_PRIMARY)
        self.content.pack(fill="both", expand=True)
        # Search variables
        self.user_search_var = ctk.StringVar()
        self.user_search_var.trace('w', lambda *args: self.filter_users())
        self.show_dashboard()
    
    def validate_email(self, email):
        """Validate email format"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def validate_password(self, password):
        """Validate password strength (min 6 chars, has letter and number)"""
        if len(password) < 6:
            return False, "Le mot de passe doit contenir au moins 6 caractères"
        if not any(c.isalpha() for c in password):
            return False, "Le mot de passe doit contenir au moins une lettre"
        if not any(c.isdigit() for c in password):
            return False, "Le mot de passe doit contenir au moins un chiffre"
        return True, "Valide"

    def clear_content(self):
        # Always keep topbar and footer
        for widget in self.content.winfo_children():
            if hasattr(widget, 'is_topbar') or hasattr(widget, 'is_footer'):
                continue
            widget.destroy()

    def show_topbar(self, title="Gestion Emplois du Temps"):
        """Enhanced premium topbar with 2-tier design"""
        # Remove existing topbar if present
        for widget in self.content.winfo_children():
            if hasattr(widget, 'is_topbar'):
                widget.destroy()
        
        # TIER 1: Top brand bar (Green)
        brand_bar = ctk.CTkFrame(
            self.content, 
            fg_color=SECONDARY_COLOR, 
            height=60, 
            corner_radius=0
        )
        brand_bar.is_topbar = True
        brand_bar.pack(fill="x", side="top")
        brand_bar.pack_propagate(False)
        
        # Left: Logo/Title
        title_frame = ctk.CTkFrame(brand_bar, fg_color="transparent")
        title_frame.pack(side="left", padx=24, pady=12)
        
        ctk.CTkLabel(
            title_frame,
            text="🎓 FSTT",
            font=(FONT_FAMILY, 24, FONT_WEIGHT_BOLD),
            text_color=ACCENT_COLOR
        ).pack(side="left", padx=(0, 12))
        
        ctk.CTkLabel(
            title_frame,
            text=title,
            font=(FONT_FAMILY, 18),
            text_color=BUTTON_SECONDARY
        ).pack(side="left")
        
        # Right: User info & actions
        user_frame = ctk.CTkFrame(brand_bar, fg_color="transparent")
        user_frame.pack(side="right", padx=24, pady=12)
        
        # Logout button
        if self.logout_callback:
            logout_btn = ctk.CTkButton(
                user_frame,
                text="🚪 Déconnexion",
                fg_color=BUTTON_DANGER,
                hover_color=BUTTON_DANGER_HOVER,
                text_color=BUTTON_DANGER_TEXT,
                font=(FONT_FAMILY, 13, FONT_WEIGHT_BOLD),
                width=140,
                height=36,
                corner_radius=18,
                command=self.logout_callback
            )
            logout_btn.pack(side="right", padx=8)
        
        # Admin badge
        admin_badge = ctk.CTkFrame(
            user_frame, 
            fg_color=BUTTON_SUCCESS,
            corner_radius=20
        )
        admin_badge.pack(side="right", padx=8)
        
        ctk.CTkLabel(
            admin_badge,
            text="👤 Administrateur",
            font=(FONT_FAMILY, 13, FONT_WEIGHT_BOLD),
            text_color=ACCENT_COLOR,
            padx=16,
            pady=6
        ).pack()
        
        # TIER 2: Navigation bar (White)
        nav_bar = ctk.CTkFrame(
            self.content,
            fg_color=TOPBAR_COLOR,
            height=70,
            corner_radius=0,
            border_width=1,
            border_color=BUTTON_SECONDARY
        )
        nav_bar.is_topbar = True
        nav_bar.pack(fill="x", side="top")
        nav_bar.pack_propagate(False)
        
        # Navigation buttons with icons
        nav_buttons = [
            ("🏠 Dashboard", self.show_dashboard),
            ("👥 Utilisateurs", self.manage_users),
            ("👨‍👩‍👦 Groupes", self.manage_groups),
            ("🎓 Filières", self.manage_filieres),
            ("🏫 Salles", self.manage_rooms),
            ("📚 Cours", self.manage_courses),
            ("📅 Emploi", self.manage_schedule),
            ("📋 Réservations", self.manage_reservations),
            ("⚡ Actions", self.show_quick_actions),
        ]
        
        # Create button container with scrolling if needed
        button_container = ctk.CTkScrollableFrame(
            nav_bar,
            fg_color="transparent",
            orientation="horizontal",
            height=60
        )
        button_container.pack(fill="x", expand=True, padx=12, pady=8)
        
        for name, cmd in nav_buttons:
            btn = ctk.CTkButton(
                button_container,
                text=name,
                width=140,
                height=50,
                font=(FONT_FAMILY, 14, FONT_WEIGHT_BOLD),
                fg_color=ACCENT_COLOR,
                text_color=SECONDARY_COLOR,
                hover_color=TOPBAR_HOVER,
                corner_radius=RADIUS_MEDIUM,
                border_width=2,
                border_color=BUTTON_SECONDARY,
                command=cmd
            )
            btn.pack(side="left", padx=6)
        
        return brand_bar

    def show_dashboard(self):
        self.clear_content()
        self.show_topbar()
        # --- Scrollable Dashboard Content ---
        scroll_frame = ctk.CTkScrollableFrame(self.content, fg_color=PRIMARY_COLOR)
        scroll_frame.pack(fill="both", expand=True, padx=0, pady=0)

        # --- Header Card (only at top) ---
        import datetime
        header_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=10, height=70)
        # ...existing code...

        # --- Footer ---
        footer = ctk.CTkFrame(self.content, fg_color=TOPBAR_COLOR, height=40, corner_radius=0)
        footer.pack(fill="x", side="bottom")
        ctk.CTkLabel(
            footer,
            text="© 2026 Gestion Emplois du Temps — FSTT | All rights reserved",
            font=("Arial", 13),
            text_color="#888888",
            fg_color=TOPBAR_COLOR,
            anchor="center"
        ).pack(expand=True)
        header_frame.pack(fill="x", pady=(24, 12), padx=24)
        header_frame.pack_propagate(False)
        ctk.CTkLabel(
            header_frame,
            text="Aperçu du Système - Administrateur",
            font=("Arial", 22, "bold"),
            text_color=SECONDARY_COLOR
        ).pack(side="left", padx=24, pady=15)
        ctk.CTkLabel(
            header_frame,
            text=datetime.datetime.now().strftime("%B %d, %Y"),
            font=("Arial", 16),
            text_color="#888888"
        ).pack(side="right", padx=24, pady=15)

        # --- Metric Cards (two rows, like example) ---
        stats = self.controller.voir_stats_base(self.admin_id)
        # Map keys to icon file names (PNG/SVG with transparent background, monochrome)
        # Map keys to actual SVG icon filenames
        icon_map = {
            "users": "user.svg",
            "groupes": "group.svg",
            "filieres": "filiere.svg",
            "cours": "cours.svg",
            "salles": "salle.svg",  # updated to new salle.svg
            "equipements": "equiement.svg",
            "emplois": "emploi.svg",
            "reservations": "reserrvation.svg",
            "indisponibilites": "indesponibilite.svg"
        }
        label_map = {
            "users": "Utilisateurs", "groupes": "Groupes", "filieres": "Filières", "cours": "Cours", "salles": "Salles", "equipements": "Équipements", "emplois": "Emplois du Temps", "reservations": "Réservations", "indisponibilites": "Indisponibilités"
        }
        # Show all metric cards except 'indisponibilites', split into rows
        if stats:
            keys = [k for k in stats.keys() if k != "indisponibilites"]
            num_cards = len(keys)
            max_per_row = 4
            rows = []
            for i in range(0, num_cards, max_per_row):
                rows.append(keys[i:i+max_per_row])
            for row_keys in rows:
                metrics_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
                metrics_frame.pack(fill="x", pady=10, padx=24)
                for idx, k in enumerate(row_keys):
                    card = ctk.CTkFrame(metrics_frame, fg_color=ACCENT_COLOR, corner_radius=16, width=260, height=160)
                    card.pack_propagate(False)
                    card.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True, padx=16, pady=16)
                    icon_path = os.path.join(os.path.dirname(__file__), "icons", icon_map.get(k, "default.svg"))
                    
                    # Use cached icons
                    if icon_path in _icon_cache:
                        icon_img = _icon_cache[icon_path]
                        ctk.CTkLabel(card, image=icon_img, text="").pack(pady=(18, 8))
                    elif os.path.exists(icon_path):
                        try:
                            if icon_path.endswith('.svg'):
                                import cairosvg
                                from io import BytesIO
                                png_data = cairosvg.svg2png(url=icon_path, output_width=48, output_height=48)
                                img = Image.open(BytesIO(png_data)).convert("RGBA")
                                img = img.resize((48, 48))
                            else:
                                img = Image.open(icon_path).convert("RGBA").resize((48, 48))
                            icon_img = ctk.CTkImage(light_image=img, dark_image=img, size=(48, 48))
                            _icon_cache[icon_path] = icon_img
                            ctk.CTkLabel(card, image=icon_img, text="").pack(pady=(18, 8))
                        except Exception:
                            ctk.CTkLabel(card, text="❓", font=("Arial", 38), text_color=SECONDARY_COLOR).pack(pady=(22, 8))
                    else:
                        ctk.CTkLabel(card, text="❓", font=("Arial", 38), text_color=SECONDARY_COLOR).pack(pady=(22, 8))
                    ctk.CTkLabel(card, text=label_map.get(k, k.capitalize()), font=("Arial", 18), text_color="#666666").pack()
                    ctk.CTkLabel(card, text=str(stats[k]), font=("Arial", 32, "bold"), text_color=SECONDARY_COLOR).pack(pady=(8, 20))

        # --- Add three system graphs below the cards ---
        plt, FigureCanvasTkAgg, sns = _load_matplotlib()
        graph_frame = ctk.CTkFrame(scroll_frame, fg_color=PRIMARY_COLOR)
        graph_frame.pack(fill="both", pady=(12, 32), padx=0)

        # Graph 1: User Distribution by Role
        users = self.controller.lister_tous_utilisateurs(self.admin_id)
        if users:
            roles = [u.get('role', 'autre') for u in users]
            fig1, ax1 = plt.subplots(figsize=(6,3))
            sns.countplot(x=roles, palette=[SECONDARY_COLOR, PRIMARY_COLOR, '#888888'], ax=ax1)
            ax1.set_title('Utilisateurs par rôle')
            ax1.set_xlabel('Rôle')
            ax1.set_ylabel('Nombre')
            fig1.tight_layout()
            canvas1 = FigureCanvasTkAgg(fig1, master=graph_frame)
            canvas1.draw()
            canvas1.get_tk_widget().pack(side="left", fill="both", expand=True, padx=24, pady=12)
            plt.close(fig1)

        # Graph 2: Cours par Filière
        filieres = self.db.filieres.read_all()
        cours = self.db.cours.read_all()
        if filieres and cours:
            filiere_names = [f.get('nom', f.get('id')) for f in filieres]
            filiere_ids = [f.get('id') for f in filieres]
            course_counts = [len([c for c in cours if fil_id in c.get('filieres', [])]) for fil_id in filiere_ids]
            fig2, ax2 = plt.subplots(figsize=(6,3))
            sns.barplot(x=filiere_names, y=course_counts, palette=[SECONDARY_COLOR]*len(filiere_names), ax=ax2)
            ax2.set_title('Cours par filière')
            ax2.set_xlabel('Filière')
            ax2.set_ylabel('Nombre de cours')
            fig2.tight_layout()
            canvas2 = FigureCanvasTkAgg(fig2, master=graph_frame)
            canvas2.draw()
            canvas2.get_tk_widget().pack(side="left", fill="both", expand=True, padx=24, pady=12)
            plt.close(fig2)

        # Graph 3: Occupation des Salles
        salles = self.db.salles.read_all()
        emplois = self.db.emplois.read_all()
        if salles and emplois:
            salle_names = [s.get('nom', s.get('id')) for s in salles]
            salle_ids = [s.get('id') for s in salles]
            occ_counts = [len([e for e in emplois if e.get('salle_id') == sid]) for sid in salle_ids]
            fig3, ax3 = plt.subplots(figsize=(6,3))
            sns.barplot(x=salle_names, y=occ_counts, palette=[PRIMARY_COLOR]*len(salle_names), ax=ax3)
            ax3.set_title('Occupation des salles')
            ax3.set_xlabel('Salle')
            ax3.set_ylabel('Nombre de séances')
            fig3.tight_layout()
            canvas3 = FigureCanvasTkAgg(fig3, master=graph_frame)
            canvas3.draw()
            canvas3.get_tk_widget().pack(side="left", fill="both", expand=True, padx=24, pady=12)
            plt.close(fig3)

    def refresh_stats(self):
        stats = self.controller.voir_stats_base(self.admin_id)
        if not stats:
            self.stats_label.configure(text="Aucune statistique disponible.")
        else:
            txt = "\n".join([f"{k.capitalize()} : {v}" for k, v in stats.items()])
            self.stats_label.configure(text=f"Statistiques système :\n{txt}")

    def manage_users(self):
        self.clear_content()
        self.show_topbar(title="Utilisateurs")
        
        # Search and Action Bar
        action_bar = ctk.CTkFrame(self.content, fg_color=ACCENT_COLOR, height=80, corner_radius=12)
        action_bar.pack(fill="x", padx=24, pady=16)
        action_bar.pack_propagate(False)
        
        # Search box
        search_frame = ctk.CTkFrame(action_bar, fg_color="transparent")
        search_frame.pack(side="left", padx=16, pady=16)
        ctk.CTkLabel(search_frame, text="🔍 Rechercher:", font=("Arial", 16), text_color=SECONDARY_COLOR).pack(side="left", padx=8)
        self.user_search_entry = ctk.CTkEntry(search_frame, width=300, placeholder_text="Nom, email, role...", textvariable=self.user_search_var)
        self.user_search_entry.pack(side="left", padx=8)
        
        # Create User Button
        def open_create_user_form():
            form_win = ctk.CTkToplevel(self)
            form_win.title("Créer un utilisateur")
            form_win.geometry("480x680")
            form_win.grab_set()
            
            # Title
            ctk.CTkLabel(form_win, text="Nouvel Utilisateur", font=("Arial", 24, "bold"), text_color=SECONDARY_COLOR).pack(pady=16)
            
            # Username
            ctk.CTkLabel(form_win, text="Nom d'utilisateur *:", font=("Arial", 15)).pack(pady=(12, 2), anchor="w", padx=40)
            username_entry = ctk.CTkEntry(form_win, width=350, placeholder_text="Ex: jdupont")
            username_entry.pack(pady=2)
            
            # Email
            ctk.CTkLabel(form_win, text="Email *:", font=("Arial", 15)).pack(pady=(12, 2), anchor="w", padx=40)
            email_entry = ctk.CTkEntry(form_win, width=350, placeholder_text="Ex: jean.dupont@example.com")
            email_entry.pack(pady=2)
            email_feedback = ctk.CTkLabel(form_win, text="", font=("Arial", 12), text_color="red")
            email_feedback.pack()
            
            # Password
            ctk.CTkLabel(form_win, text="Mot de passe *:", font=("Arial", 15)).pack(pady=(12, 2), anchor="w", padx=40)
            password_entry = ctk.CTkEntry(form_win, width=350, show="●", placeholder_text="Min 6 caractères, lettres et chiffres")
            password_entry.pack(pady=2)
            password_feedback = ctk.CTkLabel(form_win, text="", font=("Arial", 12), text_color="red")
            password_feedback.pack()
            
            # Role
            ctk.CTkLabel(form_win, text="Rôle *:", font=("Arial", 15)).pack(pady=(12, 2), anchor="w", padx=40)
            role_var = ctk.StringVar(value="student")
            role_menu = ctk.CTkOptionMenu(form_win, values=["admin", "professor", "student"], variable=role_var, width=350)
            role_menu.pack(pady=2)
            
            # Nom
            ctk.CTkLabel(form_win, text="Nom:", font=("Arial", 15)).pack(pady=(12, 2), anchor="w", padx=40)
            nom_entry = ctk.CTkEntry(form_win, width=350, placeholder_text="Nom de famille")
            nom_entry.pack(pady=2)
            
            # Prenom
            ctk.CTkLabel(form_win, text="Prénom:", font=("Arial", 15)).pack(pady=(12, 2), anchor="w", padx=40)
            prenom_entry = ctk.CTkEntry(form_win, width=350, placeholder_text="Prénom")
            prenom_entry.pack(pady=2)
            
            # Groupe ID (optional)
            ctk.CTkLabel(form_win, text="Groupe ID (optionnel):", font=("Arial", 15)).pack(pady=(12, 2), anchor="w", padx=40)
            groupe_entry = ctk.CTkEntry(form_win, width=350, placeholder_text="Laisser vide si non applicable")
            groupe_entry.pack(pady=2)
            
            def validate_and_submit():
                # Validate email
                email = email_entry.get().strip()
                if not self.validate_email(email):
                    email_feedback.configure(text="❌ Format email invalide", text_color="red")
                    return
                else:
                    email_feedback.configure(text="✓ Email valide", text_color="green")
                
                # Validate password
                password = password_entry.get()
                is_valid, msg = self.validate_password(password)
                if not is_valid:
                    password_feedback.configure(text=f"❌ {msg}", text_color="red")
                    return
                else:
                    password_feedback.configure(text="✓ Mot de passe valide", text_color="green")
                
                # Validate username
                username = username_entry.get().strip()
                if not username:
                    messagebox.showerror("Erreur", "Le nom d'utilisateur est requis")
                    return
                
                user_data = {
                    "username": username,
                    "email": email,
                    "password": password,
                    "role": role_var.get(),
                    "nom": nom_entry.get().strip(),
                    "prenom": prenom_entry.get().strip()
                }
                
                # Add groupe_id only if provided and is a number
                groupe_id = groupe_entry.get().strip()
                if groupe_id and groupe_id.isdigit():
                    user_data["groupe_id"] = int(groupe_id)
                
                result = self.controller.ajouter_utilisateur(self.admin_id, user_data)
                if result:
                    messagebox.showinfo("Succès", f"Utilisateur '{username}' créé avec succès!")
                    form_win.destroy()
                    self.manage_users()
                else:
                    messagebox.showerror("Erreur", "Impossible de créer l'utilisateur. Le nom d'utilisateur existe peut-être déjà.")
            
            ctk.CTkButton(form_win, text="✓ Créer l'utilisateur", fg_color="#43a047", hover_color="#388E3C", text_color="#fff", font=("Arial", 16, "bold"), width=350, height=48, command=validate_and_submit).pack(pady=24)
        
        ctk.CTkButton(action_bar, text="➕ Nouvel Utilisateur", font=("Arial", 16, "bold"), fg_color="#4CAF50", hover_color="#388E3C", text_color="white", corner_radius=10, width=200, height=48, command=open_create_user_form).pack(side="right", padx=16, pady=16)

        # Store users for filtering
        self.all_users = self.controller.lister_tous_utilisateurs(self.admin_id)
        if not self.all_users:
            ctk.CTkLabel(self.content, text="Aucun utilisateur trouvé.", font=("Arial", 16)).pack(pady=32)
            return
        
        # Create scrollable frame for table
        self.user_table_scroll = ctk.CTkScrollableFrame(self.content, fg_color=ACCENT_COLOR, corner_radius=12)
        self.user_table_scroll.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Display all users initially
        self.display_users(self.all_users)
    
    def filter_users(self):
        """Filter users based on search query"""
        if not hasattr(self, 'all_users'):
            return
        
        query = self.user_search_var.get().lower().strip()
        if not query:
            filtered = self.all_users
        else:
            filtered = []
            for user in self.all_users:
                # Search in username, email, and role
                if (query in str(user.get('username', '')).lower() or
                    query in str(user.get('email', '')).lower() or
                    query in str(user.get('role', '')).lower() or
                    query in str(user.get('nom', '')).lower() or
                    query in str(user.get('prenom', '')).lower()):
                    filtered.append(user)
        
        self.display_users(filtered)
    
    def display_users(self, users):
        """Display users in table format"""
        # Clear existing content in scroll frame
        for widget in self.user_table_scroll.winfo_children():
            widget.destroy()
        
        if not users:
            ctk.CTkLabel(self.user_table_scroll, text="Aucun résultat trouvé.", font=("Arial", 18), text_color="#888888").pack(pady=32)
            return
        
        # Exclude password field
        table_fields = [k for k in users[0].keys() if k != "password"]
        # Dynamically set cell width to fill window
        cell_width = int(self.winfo_screenwidth() / max(1, len(table_fields)))
        
        # Header row
        header_row = ctk.CTkFrame(self.user_table_scroll, fg_color=ACCENT_COLOR)
        header_row.pack(fill="x")
        for field in table_fields:
            cell = ctk.CTkFrame(header_row, fg_color="#e3eafc", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            ctk.CTkLabel(cell, text=field.capitalize(), font=("Arial", 16, "bold"), text_color=SECONDARY_COLOR, anchor="center", wraplength=cell_width-10).pack(fill="both", expand=True, padx=8, pady=12)
        
        # Data rows with alternating colors
        for idx, user in enumerate(users):
            row_color = "#f5f5f5" if idx % 2 == 0 else "#fafafa"
            row = ctk.CTkFrame(self.user_table_scroll, fg_color=ACCENT_COLOR)
            row.pack(fill="x")
            for field in table_fields:
                val = str(user.get(field, ""))
                cell = ctk.CTkFrame(row, fg_color=row_color, corner_radius=8, width=cell_width)
                cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
                
                # Dynamic font size logic (wrapping + smaller font)
                lbl = ctk.CTkLabel(cell, text=val, font=("Arial", 14), text_color="#222", anchor="center", wraplength=cell_width-24)
                lbl.pack(fill="both", expand=True, padx=12, pady=12)
                

    def manage_groups(self):
        self.clear_content()
        self.show_topbar(title="Groupes")
        groupes = self.db.groupes.read_all()
        emplois = self.db.emplois.read_all()
        filieres = self.db.filieres.read_all()
        filiere_map = {f.get('id'): f.get('nom', f.get('id')) for f in filieres}
        if not groupes:
            ctk.CTkLabel(self.content, text="Aucun groupe trouvé.", font=("Arial", 18)).pack(pady=32)
            return
        # Replace filiere_id with Filière in display
        table_fields = [k if k != 'filiere_id' else 'Filière' for k in groupes[0].keys()]
        table_scroll = ctk.CTkScrollableFrame(self.content, fg_color=ACCENT_COLOR, corner_radius=12)
        table_scroll.pack(fill="both", expand=True, padx=0, pady=0)
        cell_width = int(self.winfo_screenwidth() / max(1, len(table_fields)))
        # Header row
        header_row = ctk.CTkFrame(table_scroll, fg_color=ACCENT_COLOR)
        header_row.pack(fill="x")
        for field in table_fields:
            cell = ctk.CTkFrame(header_row, fg_color="#e3eafc", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            ctk.CTkLabel(cell, text=field.capitalize(), font=("Arial", 16, "bold"), text_color=SECONDARY_COLOR, anchor="center", wraplength=cell_width-10).pack(fill="both", expand=True, padx=8, pady=12)
        # Data rows
        for groupe in groupes:
            row = ctk.CTkFrame(table_scroll, fg_color=ACCENT_COLOR)
            row.pack(fill="x")
            for field in table_fields:
                if field == 'Filière':
                    val = filiere_map.get(groupe.get('filiere_id'), groupe.get('filiere_id', ''))
                else:
                    val = str(groupe.get(field, ""))
                cell = ctk.CTkFrame(row, fg_color="#f5f5f5", corner_radius=8, width=cell_width)
                cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
                # Add button to open timetable popup for this group
                if field == "nom":
                    def show_timetable_popup(gid=groupe.get("id"), gname=val):
                        # Preload data
                        all_cours = {c.get("id"): c for c in self.db.cours.read_all()}
                        all_salles = {s.get("id"): s for s in self.db.salles.read_all()}
                        
                        popup = ctk.CTkToplevel(self)
                        popup.title(f"Emploi du Temps - {gname}")
                        popup.geometry("1400x900")
                        try:
                            popup.state("zoomed")
                        except:
                            pass
                        popup.configure(fg_color="white")
                        
                        # --- Main Scrollable Container ---
                        container = ctk.CTkFrame(popup, fg_color="white")
                        container.pack(fill="both", expand=True, padx=10, pady=10)
                        
                        # --- Header Section (University Branding) ---
                        header_frame = ctk.CTkFrame(container, fg_color="white")
                        header_frame.pack(fill="x", pady=(0, 20))
                        
                        # Left: University Name
                        left_header = ctk.CTkFrame(header_frame, fg_color="white")
                        left_header.pack(side="left", anchor="nw")
                        ctk.CTkLabel(left_header, text="Université Abdelmalek Essaâdi", font=("Times New Roman", 16, "bold"), text_color="black", anchor="w").pack(anchor="w")
                        ctk.CTkLabel(left_header, text="Faculté des Sciences et Techniques - Tanger", font=("Times New Roman", 16, "bold", "underline"), text_color="black", anchor="w").pack(anchor="w")
                        
                        # Right: Academic Year
                        ctk.CTkLabel(header_frame, text="Année Universitaire 2025/2026", font=("Times New Roman", 16, "bold"), text_color="black").pack(side="right", anchor="ne")
                        
                        # Center: Title
                        title_frame = ctk.CTkFrame(container, fg_color="white")
                        title_frame.pack(fill="x", pady=10)
                        ctk.CTkLabel(title_frame, text="Emploi du Temps du Semestre 6 (Semaine 1 à Semaine 20)", font=("Times New Roman", 20, "bold", "underline"), text_color="black").pack()
                        ctk.CTkLabel(title_frame, text="Licence en Sciences et Techniques", font=("Times New Roman", 18, "bold", "underline"), text_color="black").pack()
                        ctk.CTkLabel(title_frame, text=f"«Filière : {gname}»", font=("Times New Roman", 18, "bold", "underline"), text_color="black").pack()

                        # --- Modules Legend --
                        modules_frame = ctk.CTkFrame(container, fg_color="#b3e5fc", corner_radius=0, border_width=1, border_color="black")
                        modules_frame.pack(fill="x", pady=(10, 0))
                        
                        # List courses present in this schedule
                        emplois_groupe = [e for e in emplois if e.get("groupe_id") == gid]
                        course_ids = set(e.get("cours_id") for e in emplois_groupe)
                        modules_text = []
                        for cid in course_ids:
                             c = all_cours.get(cid)
                             if c:
                                 modules_text.append(f"M{c.get('id')}: {c.get('nom')}")
                        
                        ctk.CTkLabel(modules_frame, text="\n".join(modules_text) if modules_text else "Aucun module planifié", 
                                     font=("Arial", 12, "bold"), text_color="black", justify="left", anchor="w").pack(fill="x", padx=10, pady=5)
                        
                        # --- Timetable Grid ---
                        slots_config = [
                            {"label": "09h00 - 10h30", "start": "09:00"},
                            {"label": "10h45 - 12h15", "start": "10:45"},
                            {"label": "12h30 - 14h00", "start": "12:30"},
                            {"label": "14h15 - 15h45", "start": "14:15"},
                            {"label": "16h00 - 17h30", "start": "16:00"}
                        ]
                        days = ["LUNDI", "MARDI", "MERCREDI", "JEUDI", "VENDREDI", "SAMEDI"]
                        
                        grid_frame = ctk.CTkFrame(container, fg_color="white")
                        grid_frame.pack(fill="both", expand=True, pady=0)
                        
                        grid_frame.columnconfigure(0, weight=1)
                        for i in range(len(slots_config)):
                            grid_frame.columnconfigure(i+1, weight=1)
                            
                        # Configure Rows
                        grid_frame.rowconfigure(0, weight=0)
                        for r in range(len(days)):
                            grid_frame.rowconfigure(r+1, weight=1)
                        
                        # Header Row
                        ctk.CTkFrame(grid_frame, fg_color="#90caf9", border_width=1, border_color="black", height=50).grid(row=0, column=0, sticky="nsew")
                        for i, slot in enumerate(slots_config):
                            cell = ctk.CTkFrame(grid_frame, fg_color="#90caf9", border_width=1, border_color="black", height=50)
                            cell.grid(row=0, column=i+1, sticky="nsew")
                            ctk.CTkLabel(cell, text=slot["label"], font=("Arial", 12, "bold"), text_color="black").pack(expand=True)
                            
                        # Day Rows
                        for r, day in enumerate(days):
                            day_cell = ctk.CTkFrame(grid_frame, fg_color="#90caf9", border_width=1, border_color="black", height=1)
                            day_cell.grid(row=r+1, column=0, sticky="nsew")
                            ctk.CTkLabel(day_cell, text=day, font=("Arial", 14, "bold"), text_color="black").pack(expand=True, padx=5)
                            
                            for c, slot in enumerate(slots_config):
                                cell = ctk.CTkFrame(grid_frame, fg_color="white", border_width=1, border_color="black", height=1)
                                cell.grid(row=r+1, column=c+1, sticky="nsew")
                                
                                emploi = next((e for e in emplois_groupe if e.get("jour") == day.lower() and e.get("debut") == slot["start"]), None)
                                
                                if emploi:
                                    cours = all_cours.get(emploi.get("cours_id"), {})
                                    salle = all_salles.get(emploi.get("salle_id"), {})
                                    ctk.CTkLabel(cell, text=f"M{cours.get('id', '?')}", font=("Arial", 13, "bold"), text_color="black").place(relx=0.05, rely=0.08, anchor="nw")
                                    salle_nom = salle.get('nom', 'S?')
                                    ctk.CTkLabel(cell, text=f"Salle {salle_nom}", font=("Arial", 12, "bold"), text_color="black").place(relx=0.95, rely=0.90, anchor="se")
                                else:
                                    if slot["start"] == "12:30" and day.upper() == "VENDREDI":
                                        cell.configure(fg_color="#cccccc")
                    ctk.CTkButton(cell, text=val, font=("Arial", 22, "bold"), text_color="#222", fg_color="#b3e5fc", hover_color="#81d4fa", corner_radius=8, command=show_timetable_popup).pack(fill="both", expand=True, padx=12, pady=12)
                else:
                    # Dynamic font size logic (wrapping + smaller font)
                    lbl = ctk.CTkLabel(cell, text=val, font=("Arial", 14), text_color="#222", anchor="center", wraplength=cell_width-24)
                    lbl.pack(fill="both", expand=True, padx=12, pady=12)
    def manage_filieres(self):
        self.clear_content()
        self.show_topbar(title="Filières")
        filieres = self.db.filieres.read_all()
        if not filieres:
            ctk.CTkLabel(self.content, text="Aucune filière trouvée.", font=("Arial", 18)).pack(pady=32)
            return
        # Exclude 'profs' and 'groupes' fields
        exclude_fields = {"profs", "groupes"}
        table_fields = [k for k in filieres[0].keys() if k not in exclude_fields]
        table_scroll = ctk.CTkScrollableFrame(self.content, fg_color=ACCENT_COLOR, corner_radius=12)
        table_scroll.pack(fill="both", expand=True, padx=0, pady=0)
        cell_width = int(self.winfo_screenwidth() / max(1, len(table_fields)))
        # Header row
        header_row = ctk.CTkFrame(table_scroll, fg_color=ACCENT_COLOR)
        header_row.pack(fill="x")
        for field in table_fields:
            cell = ctk.CTkFrame(header_row, fg_color="#e3eafc", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            ctk.CTkLabel(cell, text=field.capitalize(), font=("Arial", 16, "bold"), text_color=SECONDARY_COLOR, anchor="center", wraplength=cell_width-10).pack(fill="both", expand=True, padx=8, pady=12)
        # Data rows
        for filiere in filieres:
            row = ctk.CTkFrame(table_scroll, fg_color=ACCENT_COLOR)
            row.pack(fill="x")
            for field in table_fields:
                val = str(filiere.get(field, ""))
                cell = ctk.CTkFrame(row, fg_color="#f5f5f5", corner_radius=8, width=cell_width)
                cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
                
                # Dynamic font size logic (wrapping + smaller font)
                lbl = ctk.CTkLabel(cell, text=val, font=("Arial", 14), text_color="#222", anchor="center", wraplength=cell_width-24)
                lbl.pack(fill="both", expand=True, padx=12, pady=12)
    def manage_rooms(self):
        self.clear_content()
        self.show_topbar(title="Salles")
        salles = self.db.salles.read_all()
        if not salles:
            ctk.CTkLabel(self.content, text="Aucune salle trouvée.", font=("Arial", 18)).pack(pady=32)
            return
        exclude_fields = {"profs", "equipements"}
        table_fields = [k for k in salles[0].keys() if k not in exclude_fields]
        table_scroll = ctk.CTkScrollableFrame(self.content, fg_color=ACCENT_COLOR, corner_radius=12)
        table_scroll.pack(fill="both", expand=True, padx=0, pady=0)
        cell_width = int(self.winfo_screenwidth() / max(1, len(table_fields)))
        # Header row
        header_row = ctk.CTkFrame(table_scroll, fg_color=ACCENT_COLOR)
        header_row.pack(fill="x")
        for field in table_fields:
            cell = ctk.CTkFrame(header_row, fg_color="#e3eafc", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            ctk.CTkLabel(cell, text=field.capitalize(), font=("Arial", 16, "bold"), text_color=SECONDARY_COLOR, anchor="center", wraplength=cell_width-10).pack(fill="both", expand=True, padx=8, pady=12)
        # Data rows
        for salle in salles:
            row = ctk.CTkFrame(table_scroll, fg_color=ACCENT_COLOR)
            row.pack(fill="x")
            for field in table_fields:
                val = str(salle.get(field, ""))
                cell = ctk.CTkFrame(row, fg_color="#f5f5f5", corner_radius=8, width=cell_width)
                cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
                
                # Dynamic font size logic (wrapping + smaller font)
                lbl = ctk.CTkLabel(cell, text=val, font=("Arial", 14), text_color="#222", anchor="center", wraplength=cell_width-24)
                lbl.pack(fill="both", expand=True, padx=12, pady=12)
    def manage_courses(self):
        self.clear_content()
        self.show_topbar(title="Cours")
        cours = self.db.cours.read_all()
        if not cours:
            ctk.CTkLabel(self.content, text="Aucun cours trouvé.", font=("Arial", 18)).pack(pady=32)
            return
        exclude_fields = {"profs", "equipements"}
        table_fields = [k for k in cours[0].keys() if k not in exclude_fields]
        table_scroll = ctk.CTkScrollableFrame(self.content, fg_color=ACCENT_COLOR, corner_radius=12)
        table_scroll.pack(fill="both", expand=True, padx=0, pady=0)
        cell_width = int(self.winfo_screenwidth() / max(1, len(table_fields)))
        # Header row
        header_row = ctk.CTkFrame(table_scroll, fg_color=ACCENT_COLOR)
        header_row.pack(fill="x")
        for field in table_fields:
            cell = ctk.CTkFrame(header_row, fg_color="#e3eafc", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            ctk.CTkLabel(cell, text=field.capitalize(), font=("Arial", 16, "bold"), text_color=SECONDARY_COLOR, anchor="center", wraplength=cell_width-10).pack(fill="both", expand=True, padx=8, pady=12)
        # Data rows
        for cour in cours:
            row = ctk.CTkFrame(table_scroll, fg_color=ACCENT_COLOR)
            row.pack(fill="x")
            for field in table_fields:
                val = str(cour.get(field, ""))
                cell = ctk.CTkFrame(row, fg_color="#f5f5f5", corner_radius=8, width=cell_width)
                cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
                
                # Dynamic font size logic (wrapping + smaller font)
                lbl = ctk.CTkLabel(cell, text=val, font=("Arial", 14), text_color="#222", anchor="center", wraplength=cell_width-24)
                lbl.pack(fill="both", expand=True, padx=12, pady=12)
    def manage_schedule(self):
        self.clear_content()
        self.show_topbar(title="Emploi du Temps")
        groupes = self.db.groupes.read_all()
        emplois = self.db.emplois.read_all()
        
        # Cache all data upfront for popup usage
        all_cours = {c.get("id"): c for c in self.db.cours.read_all()}
        all_salles = {s.get("id"): s for s in self.db.salles.read_all()}
        all_users = {u.get("id"): u for u in self.db.users.read_all()}
        
        if not groupes:
            ctk.CTkLabel(self.content, text="Aucun groupe trouvé.", font=("Arial", 18)).pack(pady=32)
            return
        table_fields = [k for k in groupes[0].keys()]
        table_scroll = ctk.CTkScrollableFrame(self.content, fg_color=ACCENT_COLOR, corner_radius=12)
        table_scroll.pack(fill="both", expand=True, padx=0, pady=0)
        cell_width = int(self.winfo_screenwidth() / max(1, len(table_fields)))
        # Header row
        header_row = ctk.CTkFrame(table_scroll, fg_color=ACCENT_COLOR)
        header_row.pack(fill="x")
        for field in table_fields:
            cell = ctk.CTkFrame(header_row, fg_color="#e3eafc", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            ctk.CTkLabel(cell, text=field.capitalize(), font=("Arial", 16, "bold"), text_color=SECONDARY_COLOR, anchor="center", wraplength=cell_width-10).pack(fill="both", expand=True, padx=8, pady=12)
        # Data rows
        for groupe in groupes:
            row = ctk.CTkFrame(table_scroll, fg_color=ACCENT_COLOR)
            row.pack(fill="x")
            for field in table_fields:
                val = str(groupe.get(field, ""))
                cell = ctk.CTkFrame(row, fg_color="#f5f5f5", corner_radius=8, width=cell_width)
                cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
                # Add button to open timetable popup for this group
                if field == "nom":
                    def show_timetable_popup(gid=groupe.get("id"), gname=val, emplois=emplois, all_cours=all_cours, all_salles=all_salles, all_users=all_users):
                        popup = ctk.CTkToplevel(self)
                        popup.title(f"Emploi du Temps - {gname}")
                        popup.geometry("1400x900")
                        try:
                            popup.state("zoomed")
                        except:
                            pass
                        
                        # Apply white background for realism
                        popup.configure(fg_color="white")
                        
                        # --- Main Scrollable Container ---
                        container = ctk.CTkFrame(popup, fg_color="white")
                        container.pack(fill="both", expand=True, padx=10, pady=10)
                        
                        # --- Header Section (University Branding) ---
                        header_frame = ctk.CTkFrame(container, fg_color="white")
                        header_frame.pack(fill="x", pady=(0, 20))
                        
                        # Left: University Name
                        left_header = ctk.CTkFrame(header_frame, fg_color="white")
                        left_header.pack(side="left", anchor="nw")
                        ctk.CTkLabel(left_header, text="Université Abdelmalek Essaâdi", font=("Times New Roman", 16, "bold"), text_color="black", anchor="w").pack(anchor="w")
                        ctk.CTkLabel(left_header, text="Faculté des Sciences et Techniques - Tanger", font=("Times New Roman", 16, "bold", "underline"), text_color="black", anchor="w").pack(anchor="w")
                        
                        # Right: Academic Year
                        ctk.CTkLabel(header_frame, text="Année Universitaire 2025/2026", font=("Times New Roman", 16, "bold"), text_color="black").pack(side="right", anchor="ne")
                        
                        # Center: Title
                        title_frame = ctk.CTkFrame(container, fg_color="white")
                        title_frame.pack(fill="x", pady=10)
                        ctk.CTkLabel(title_frame, text="Emploi du Temps du Semestre 6 (Semaine 1 à Semaine 20)", font=("Times New Roman", 20, "bold", "underline"), text_color="black").pack()
                        ctk.CTkLabel(title_frame, text="Licence en Sciences et Techniques", font=("Times New Roman", 18, "bold", "underline"), text_color="black").pack()
                        ctk.CTkLabel(title_frame, text=f"«Filière : {gname}»", font=("Times New Roman", 18, "bold", "underline"), text_color="black").pack()

                        # --- Modules Legend --
                        modules_frame = ctk.CTkFrame(container, fg_color="#b3e5fc", corner_radius=0, border_width=1, border_color="black")
                        modules_frame.pack(fill="x", pady=(10, 0))
                        
                        # List courses present in this schedule
                        emplois_groupe = [e for e in emplois if e.get("groupe_id") == gid]
                        course_ids = set(e.get("cours_id") for e in emplois_groupe)
                        modules_text = []
                        for cid in course_ids:
                             c = all_cours.get(cid)
                             if c:
                                 modules_text.append(f"M{c.get('id')}: {c.get('nom')}")
                        
                        ctk.CTkLabel(modules_frame, text="\n".join(modules_text) if modules_text else "Aucun module planifié", 
                                     font=("Arial", 12, "bold"), text_color="black", justify="left", anchor="w").pack(fill="x", padx=10, pady=5)
                        
                        # --- Timetable Grid ---
                        # Slots matching Realistic Generator
                        slots_config = [
                            {"label": "09h00 - 10h30", "start": "09:00"},
                            {"label": "10h45 - 12h15", "start": "10:45"},
                            {"label": "12h30 - 14h00", "start": "12:30"},
                            {"label": "14h15 - 15h45", "start": "14:15"},
                            {"label": "16h00 - 17h30", "start": "16:00"}
                        ]
                        days = ["LUNDI", "MARDI", "MERCREDI", "JEUDI", "VENDREDI", "SAMEDI"]
                        
                        grid_frame = ctk.CTkFrame(container, fg_color="white")
                        grid_frame.pack(fill="both", expand=True, pady=0)
                        
                        # Configure Columns
                        grid_frame.columnconfigure(0, weight=1)
                        for i in range(len(slots_config)):
                            grid_frame.columnconfigure(i+1, weight=1)
                            
                        # Configure Rows
                        grid_frame.rowconfigure(0, weight=0)
                        for r in range(len(days)):
                            grid_frame.rowconfigure(r+1, weight=1)
                        
                        # Header Row
                        ctk.CTkFrame(grid_frame, fg_color="#90caf9", border_width=1, border_color="black", height=50).grid(row=0, column=0, sticky="nsew")
                        
                        for i, slot in enumerate(slots_config):
                            cell = ctk.CTkFrame(grid_frame, fg_color="#90caf9", border_width=1, border_color="black", height=50)
                            cell.grid(row=0, column=i+1, sticky="nsew")
                            ctk.CTkLabel(cell, text=slot["label"], font=("Arial", 12, "bold"), text_color="black").pack(expand=True)
                            
                        # Day Rows
                        for r, day in enumerate(days):
                            day_cell = ctk.CTkFrame(grid_frame, fg_color="#90caf9", border_width=1, border_color="black", height=1)
                            day_cell.grid(row=r+1, column=0, sticky="nsew")
                            ctk.CTkLabel(day_cell, text=day, font=("Arial", 14, "bold"), text_color="black").pack(expand=True, padx=5)
                            
                            for c, slot in enumerate(slots_config):
                                cell = ctk.CTkFrame(grid_frame, fg_color="white", border_width=1, border_color="black", height=1)
                                cell.grid(row=r+1, column=c+1, sticky="nsew")
                                
                                # Find emploi
                                emploi = next((e for e in emplois_groupe if e.get("jour") == day.lower() and e.get("debut") == slot["start"]), None)
                                
                                if emploi:
                                    cours = all_cours.get(emploi.get("cours_id"), {})
                                    salle = all_salles.get(emploi.get("salle_id"), {})
                                    
                                    # Course Code (ex: M362)
                                    ctk.CTkLabel(cell, text=f"M{cours.get('id', '?')}", font=("Arial", 13, "bold"), text_color="black").place(relx=0.05, rely=0.08, anchor="nw")
                                    
                                    # Course Name (Truncated if too long)
                                    nom_cours = cours.get('nom', '')
                                    if len(nom_cours) > 20: nom_cours = nom_cours[:18] + "..."
                                    # ctk.CTkLabel(cell, text=nom_cours, font=("Arial", 10), text_color="#333").place(relx=0.05, rely=0.35, anchor="nw")
                                    
                                    # Room
                                    salle_nom = salle.get('nom', 'S?')
                                    ctk.CTkLabel(cell, text=f"Salle {salle_nom}", font=("Arial", 12, "bold"), text_color="black").place(relx=0.95, rely=0.90, anchor="se")
                                else:
                                    if slot["start"] == "12:30" and day.upper() == "VENDREDI":
                                        cell.configure(fg_color="#cccccc")
                    ctk.CTkButton(cell, text=val, font=("Arial", 22, "bold"), text_color="#222", fg_color="#b3e5fc", hover_color="#81d4fa", corner_radius=8, command=show_timetable_popup).pack(fill="both", expand=True, padx=12, pady=12)
                else:
                    ctk.CTkLabel(cell, text=val, font=("Arial", 22), text_color="#222", anchor="center", wraplength=cell_width-24).pack(fill="both", expand=True, padx=12, pady=12)
    def manage_reservations(self):
        self.clear_content()
        self.show_topbar(title="Réservations")
        reservations = self.db.reservations.read_all()
        # Only show reservations with empty or "en_attente" status
        pending_reservations = [r for r in reservations if r.get("status", "") in ("", "en_attente")]
        if not pending_reservations:
            ctk.CTkLabel(self.content, text="Aucune réservation en attente.", font=("Arial", 18)).pack(pady=32)
            return
        # Build lookup maps
        salles = {s.get("id"): s.get("nom", str(s.get("id"))) for s in self.db.salles.read_all()}
        users = {u.get("id"): u.get("username", str(u.get("id"))) for u in self.db.users.read_all()}
        # Table fields to display
        display_fields = ["id", "salle", "utilisateur", "type", "date", "horaire", "actions"]
        table_scroll = ctk.CTkScrollableFrame(self.content, fg_color=ACCENT_COLOR, corner_radius=12)
        table_scroll.pack(fill="both", expand=True, padx=0, pady=0)
        cell_width = int(self.winfo_screenwidth() / max(1, len(display_fields)))
        # Header row
        header_row = ctk.CTkFrame(table_scroll, fg_color=ACCENT_COLOR)
        header_row.pack(fill="x")
        for field in display_fields:
            cell = ctk.CTkFrame(header_row, fg_color="#e3eafc", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            ctk.CTkLabel(cell, text=field.capitalize(), font=("Arial", 16, "bold"), text_color=SECONDARY_COLOR, anchor="center", wraplength=cell_width-10).pack(fill="both", expand=True, padx=8, pady=12)
        # Data rows
        for reservation in pending_reservations:
            row = ctk.CTkFrame(table_scroll, fg_color=ACCENT_COLOR)
            row.pack(fill="x")
            # ID
            cell = ctk.CTkFrame(row, fg_color="#f5f5f5", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            ctk.CTkLabel(cell, text=str(reservation.get("id", "")), font=("Arial", 14), text_color="#222", anchor="center").pack(fill="both", expand=True, padx=8, pady=12)
            # Salle
            cell = ctk.CTkFrame(row, fg_color="#f5f5f5", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            salle_name = salles.get(reservation.get("salle_id"), str(reservation.get("salle_id", "")))
            ctk.CTkLabel(cell, text=salle_name, font=("Arial", 14), text_color="#222", anchor="center", wraplength=cell_width-20).pack(fill="both", expand=True, padx=8, pady=12)
            # Utilisateur
            cell = ctk.CTkFrame(row, fg_color="#f5f5f5", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            user_name = users.get(reservation.get("user_id"), str(reservation.get("user_id", "")))
            ctk.CTkLabel(cell, text=user_name, font=("Arial", 14), text_color="#222", anchor="center", wraplength=cell_width-20).pack(fill="both", expand=True, padx=8, pady=12)
            # Type reservation
            cell = ctk.CTkFrame(row, fg_color="#f5f5f5", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            ctk.CTkLabel(cell, text=reservation.get("type_reservation", ""), font=("Arial", 14), text_color="#222", anchor="center", wraplength=cell_width-20).pack(fill="both", expand=True, padx=8, pady=12)
            # Date
            cell = ctk.CTkFrame(row, fg_color="#f5f5f5", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            ctk.CTkLabel(cell, text=reservation.get("date", ""), font=("Arial", 14), text_color="#222", anchor="center", wraplength=cell_width-20).pack(fill="both", expand=True, padx=8, pady=12)
            # Horaire (heure_debut - heure_fin)
            cell = ctk.CTkFrame(row, fg_color="#f5f5f5", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            horaire = f"{reservation.get('heure_debut', '')} - {reservation.get('heure_fin', '')}"
            ctk.CTkLabel(cell, text=horaire, font=("Arial", 14), text_color="#222", anchor="center", wraplength=cell_width-20).pack(fill="both", expand=True, padx=8, pady=12)
            # Actions (Accepter / Rejeter)
            cell = ctk.CTkFrame(row, fg_color="#f5f5f5", corner_radius=8, width=cell_width)
            cell.pack(side="left", padx=4, pady=8, fill="both", expand=True)
            btn_frame = ctk.CTkFrame(cell, fg_color="transparent")
            btn_frame.pack(fill="both", expand=True, padx=4, pady=8)
            def accept_reservation(rid=reservation.get("id")):
                self.db.reservations.update(rid, {"status": "approuve"})
                self.manage_reservations()
            def reject_reservation(rid=reservation.get("id")):
                self.db.reservations.update(rid, {"status": "refuse"})
                self.manage_reservations()
            ctk.CTkButton(btn_frame, text="✓", font=("Arial", 24, "bold"), fg_color="#4CAF50", hover_color="#388E3C", text_color="white", corner_radius=8, width=50, height=40, command=accept_reservation).pack(side="left", padx=8, expand=True)
            ctk.CTkButton(btn_frame, text="✕", font=("Arial", 24, "bold"), fg_color="#f44336", hover_color="#c62828", text_color="white", corner_radius=8, width=50, height=40, command=reject_reservation).pack(side="left", padx=8, expand=True)
    def show_quick_actions(self):
        self.clear_content()
        self.show_topbar(title="Quick Actions")
        scroll_frame = ctk.CTkScrollableFrame(self.content, fg_color=PRIMARY_COLOR)
        scroll_frame.pack(fill="both", expand=True, padx=0, pady=0)
        # Section: Create
        create_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        create_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(create_frame, text="Créer", font=("Arial", 24, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        btn_row = ctk.CTkFrame(create_frame, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(0, 16))
        create_buttons = [
            ("+ Utilisateur", self.create_user_dialog),
            ("+ Groupe", self.create_groupe_dialog),
            ("+ Filière", self.create_filiere_dialog),
            ("+ Salle", self.create_salle_dialog),
            ("+ Cours", self.create_cours_dialog),
            ("🔄 Générer Emplois", self.create_emploi_dialog),
            ("+ Equipement", self.create_equipement_dialog),
        ]
        for text, cmd in create_buttons:
            ctk.CTkButton(btn_row, text=text, font=("Arial", 16, "bold"), fg_color="#4CAF50", hover_color="#388E3C", text_color="white", corner_radius=10, width=140, height=48, command=cmd).pack(side="left", padx=8, pady=8)
        # Section: Modifier
        modify_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        modify_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(modify_frame, text="Modifier", font=("Arial", 24, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        btn_row2 = ctk.CTkFrame(modify_frame, fg_color="transparent")
        btn_row2.pack(fill="x", padx=16, pady=(0, 16))
        modify_buttons = [
            ("Modifier Utilisateur", self.modify_user_dialog),
            ("Modifier Salle", self.modify_salle_dialog),
            ("Modifier Cours", self.modify_cours_dialog),
            ("Modifier Emploi", self.modify_emploi_dialog),
        ]
        for text, cmd in modify_buttons:
            ctk.CTkButton(btn_row2, text=text, font=("Arial", 16, "bold"), fg_color="#2196F3", hover_color="#1976D2", text_color="white", corner_radius=10, width=160, height=48, command=cmd).pack(side="left", padx=8, pady=8)
        # Section: Supprimer
        delete_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        delete_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(delete_frame, text="Supprimer", font=("Arial", 24, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        btn_row3 = ctk.CTkFrame(delete_frame, fg_color="transparent")
        btn_row3.pack(fill="x", padx=16, pady=(0, 16))
        delete_buttons = [
            ("Supprimer Utilisateur", self.delete_user_dialog),
            ("Supprimer Salle", self.delete_salle_dialog),
            ("Supprimer Emploi", self.delete_emploi_dialog),
        ]
        for text, cmd in delete_buttons:
            ctk.CTkButton(btn_row3, text=text, font=("Arial", 16, "bold"), fg_color="#f44336", hover_color="#c62828", text_color="white", corner_radius=10, width=160, height=48, command=cmd).pack(side="left", padx=8, pady=8)
        # Section: Export
        export_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        export_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(export_frame, text="Exporter", font=("Arial", 24, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        btn_row4 = ctk.CTkFrame(export_frame, fg_color="transparent")
        btn_row4.pack(fill="x", padx=16, pady=(0, 16))
        export_buttons = [
            ("📄 Emplois PDF", lambda: self.export_data("emplois", "pdf")),
            ("📄 Utilisateurs PDF", lambda: self.export_data("users", "pdf")),
            ("📊 Emplois CSV", lambda: self.export_data("emplois", "csv")),
            ("📊 Utilisateurs CSV", lambda: self.export_data("users", "csv")),
            ("📁 Emplois JSON", lambda: self.export_data("emplois", "json")),
            ("📁 Utilisateurs JSON", lambda: self.export_data("users", "json")),
        ]
        for text, cmd in export_buttons:
            ctk.CTkButton(btn_row4, text=text, font=("Arial", 16, "bold"), fg_color="#9C27B0", hover_color="#7B1FA2", text_color="white", corner_radius=10, width=180, height=48, command=cmd).pack(side="left", padx=8, pady=8)

    # --- CRUD Dialogs ---
    def create_user_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Créer Utilisateur")
        dialog.geometry("400x400")
        ctk.CTkLabel(dialog, text="Username:", font=("Arial", 16)).pack(pady=(16, 4))
        username_entry = ctk.CTkEntry(dialog, width=300)
        username_entry.pack(pady=4)
        ctk.CTkLabel(dialog, text="Email:", font=("Arial", 16)).pack(pady=(8, 4))
        email_entry = ctk.CTkEntry(dialog, width=300)
        email_entry.pack(pady=4)
        ctk.CTkLabel(dialog, text="Password:", font=("Arial", 16)).pack(pady=(8, 4))
        password_entry = ctk.CTkEntry(dialog, width=300, show="*")
        password_entry.pack(pady=4)
        ctk.CTkLabel(dialog, text="Role:", font=("Arial", 16)).pack(pady=(8, 4))
        role_var = ctk.StringVar(value="student")
        role_menu = ctk.CTkOptionMenu(dialog, values=["admin", "professor", "student"], variable=role_var, width=300)
        role_menu.pack(pady=4)
        def submit():
            data = {"username": username_entry.get(), "email": email_entry.get(), "password": password_entry.get(), "role": role_var.get(), "groupe_id": None}
            result = self.controller.ajouter_utilisateur(self.admin_id, data)
            if result:
                messagebox.showinfo("Succès", "Utilisateur créé avec succès!")
                dialog.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de la création de l'utilisateur.")
        ctk.CTkButton(dialog, text="Créer", font=("Arial", 16, "bold"), fg_color="#4CAF50", command=submit).pack(pady=24)

    def create_groupe_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Créer Groupe")
        dialog.geometry("480x380")
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text="Nouveau Groupe", font=("Arial", 24, "bold"), text_color=SECONDARY_COLOR).pack(pady=16)
        
        ctk.CTkLabel(dialog, text="Nom du groupe *:", font=("Arial", 16)).pack(pady=(16, 4), anchor="w", padx=40)
        nom_entry = ctk.CTkEntry(dialog, width=350, placeholder_text="Ex: GI-2A")
        nom_entry.pack(pady=4)
        
        # Get list of filieres for dropdown
        filieres = self.db.filieres.read_all()
        if filieres:
            filiere_names = {f.get('nom', str(f.get('id'))): f.get('id') for f in filieres}
            filiere_list = list(filiere_names.keys())
            
            ctk.CTkLabel(dialog, text="Filière *:", font=("Arial", 16)).pack(pady=(12, 4), anchor="w", padx=40)
            filiere_var = ctk.StringVar(value=filiere_list[0] if filiere_list else "")
            filiere_menu = ctk.CTkOptionMenu(dialog, values=filiere_list, variable=filiere_var, width=350)
            filiere_menu.pack(pady=4)
        else:
            ctk.CTkLabel(dialog, text="Filière ID *:", font=("Arial", 16)).pack(pady=(12, 4), anchor="w", padx=40)
            filiere_entry = ctk.CTkEntry(dialog, width=350, placeholder_text="ID de la filière")
            filiere_entry.pack(pady=4)
        
        def submit():
            nom = nom_entry.get().strip()
            if not nom:
                messagebox.showerror("Erreur", "Le nom du groupe est requis")
                return
            
            if filieres:
                selected_name = filiere_var.get()
                filiere_id = filiere_names.get(selected_name)
            else:
                filiere_id = filiere_entry.get().strip()
                if filiere_id and not filiere_id.isdigit():
                    messagebox.showerror("Erreur", "L'ID de la filière doit être un nombre")
                    return
                filiere_id = int(filiere_id) if filiere_id else None
            
            data = {"nom": nom, "filiere_id": filiere_id}
            result = self.controller.ajouter_groupe(self.admin_id, data)
            if result:
                messagebox.showinfo("Succès", f"Groupe '{nom}' créé avec succès!")
                dialog.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de la création du groupe.")
        
        ctk.CTkButton(dialog, text="✓ Créer le groupe", font=("Arial", 16, "bold"), fg_color="#4CAF50", hover_color="#388E3C", width=350, height=48, command=submit).pack(pady=24)

    def create_filiere_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Créer Filière")
        dialog.geometry("480x300")
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text="Nouvelle Filière", font=("Arial", 24, "bold"), text_color=SECONDARY_COLOR).pack(pady=16)
        
        ctk.CTkLabel(dialog, text="Nom de la filière *:", font=("Arial", 16)).pack(pady=(16, 4), anchor="w", padx=40)
        nom_entry = ctk.CTkEntry(dialog, width=350, placeholder_text="Ex: Génie Informatique")
        nom_entry.pack(pady=4)
        
        def submit():
            nom = nom_entry.get().strip()
            if not nom:
                messagebox.showerror("Erreur", "Le nom de la filière est requis")
                return
            
            data = {"nom": nom}
            result = self.controller.ajouter_filiere(self.admin_id, data)
            if result:
                messagebox.showinfo("Succès", f"Filière '{nom}' créée avec succès!")
                dialog.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de la création de la filière.")
        
        ctk.CTkButton(dialog, text="✓ Créer la filière", font=("Arial", 16, "bold"), fg_color="#4CAF50", hover_color="#388E3C", width=350, height=48, command=submit).pack(pady=24)

    def create_salle_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Créer Salle")
        dialog.geometry("480x450")
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text="Nouvelle Salle", font=("Arial", 24, "bold"), text_color=SECONDARY_COLOR).pack(pady=16)
        
        ctk.CTkLabel(dialog, text="Nom de la salle *:", font=("Arial", 16)).pack(pady=(12, 4), anchor="w", padx=40)
        nom_entry = ctk.CTkEntry(dialog, width=350, placeholder_text="Ex: Salle A101")
        nom_entry.pack(pady=4)
        
        ctk.CTkLabel(dialog, text="Capacité *:", font=("Arial", 16)).pack(pady=(12, 4), anchor="w", padx=40)
        capacite_entry = ctk.CTkEntry(dialog, width=350, placeholder_text="Ex: 30")
        capacite_entry.pack(pady=4)
        capacite_feedback = ctk.CTkLabel(dialog, text="", font=("Arial", 12))
        capacite_feedback.pack()
        
        ctk.CTkLabel(dialog, text="Type *:", font=("Arial", 16)).pack(pady=(12, 4), anchor="w", padx=40)
        type_var = ctk.StringVar(value="salle_cours")
        type_menu = ctk.CTkOptionMenu(dialog, values=["salle_cours", "amphi", "salle_tp", "labo"], variable=type_var, width=350)
        type_menu.pack(pady=4)
        
        def submit():
            nom = nom_entry.get().strip()
            if not nom:
                messagebox.showerror("Erreur", "Le nom de la salle est requis")
                return
            
            capacite_str = capacite_entry.get().strip()
            if not capacite_str or not capacite_str.isdigit():
                capacite_feedback.configure(text="❌ La capacité doit être un nombre", text_color="red")
                return
            
            capacite = int(capacite_str)
            if capacite <= 0 or capacite > 500:
                capacite_feedback.configure(text="❌ La capacité doit être entre 1 et 500", text_color="red")
                return
            
            data = {"nom": nom, "capacite": capacite, "type": type_var.get()}
            result = self.controller.ajouter_salle(self.admin_id, data)
            if result:
                messagebox.showinfo("Succès", f"Salle '{nom}' créée avec succès!")
                dialog.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de la création de la salle.")
        
        ctk.CTkButton(dialog, text="✓ Créer la salle", font=("Arial", 16, "bold"), fg_color="#4CAF50", hover_color="#388E3C", width=350, height=48, command=submit).pack(pady=24)

    def create_cours_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Créer Cours")
        dialog.geometry("480x520")
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text="Nouveau Cours", font=("Arial", 24, "bold"), text_color=SECONDARY_COLOR).pack(pady=16)
        
        ctk.CTkLabel(dialog, text="Nom du cours *:", font=("Arial", 16)).pack(pady=(12, 4), anchor="w", padx=40)
        nom_entry = ctk.CTkEntry(dialog, width=350, placeholder_text="Ex: Programmation Python")
        nom_entry.pack(pady=4)
        
        ctk.CTkLabel(dialog, text="Heures CM:", font=("Arial", 16)).pack(pady=(12, 4), anchor="w", padx=40)
        cm_entry = ctk.CTkEntry(dialog, width=350, placeholder_text="Cours Magistral (heures)")
        cm_entry.pack(pady=4)
        cm_entry.insert(0, "0")
        
        ctk.CTkLabel(dialog, text="Heures TD:", font=("Arial", 16)).pack(pady=(12, 4), anchor="w", padx=40)
        td_entry = ctk.CTkEntry(dialog, width=350, placeholder_text="Travaux Dirigés (heures)")
        td_entry.pack(pady=4)
        td_entry.insert(0, "0")
        
        ctk.CTkLabel(dialog, text="Heures TP:", font=("Arial", 16)).pack(pady=(12, 4), anchor="w", padx=40)
        tp_entry = ctk.CTkEntry(dialog, width=350, placeholder_text="Travaux Pratiques (heures)")
        tp_entry.pack(pady=4)
        tp_entry.insert(0, "0")
        
        def submit():
            nom = nom_entry.get().strip()
            if not nom:
                messagebox.showerror("Erreur", "Le nom du cours est requis")
                return
            
            # Validate hours
            try:
                cm = int(cm_entry.get()) if cm_entry.get().isdigit() else 0
                td = int(td_entry.get()) if td_entry.get().isdigit() else 0
                tp = int(tp_entry.get()) if tp_entry.get().isdigit() else 0
                
                if cm < 0 or td < 0 or tp < 0:
                    messagebox.showerror("Erreur", "Les heures ne peuvent pas être négatives")
                    return
                
                if cm + td + tp == 0:
                    messagebox.showerror("Erreur", "Le cours doit avoir au moins 1 heure (CM, TD ou TP)")
                    return
                    
            except ValueError:
                messagebox.showerror("Erreur", "Les heures doivent être des nombres entiers")
                return
            
            data = {"nom": nom, "heures_cm": cm, "heures_td": td, "heures_tp": tp}
            result = self.controller.ajouter_cours(self.admin_id, data)
            if result:
                messagebox.showinfo("Succès", f"Cours '{nom}' créé avec succès!\nCM: {cm}h, TD: {td}h, TP: {tp}h")
                dialog.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de la création du cours.")
        
        ctk.CTkButton(dialog, text="✓ Créer le cours", font=("Arial", 16, "bold"), fg_color="#4CAF50", hover_color="#388E3C", width=350, height=48, command=submit).pack(pady=24)

    def create_emploi_dialog(self):
        """Régénérer les emplois du temps pour tous les groupes"""
        self.generate_smart_schedules()

    def create_equipement_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Créer Equipement")
        dialog.geometry("400x250")
        ctk.CTkLabel(dialog, text="Nom de l'équipement:", font=("Arial", 16)).pack(pady=(16, 4))
        nom_entry = ctk.CTkEntry(dialog, width=300)
        nom_entry.pack(pady=4)
        def submit():
            data = {"nom": nom_entry.get()}
            result = self.db.equipements.create(data)
            if result:
                messagebox.showinfo("Succès", "Équipement créé avec succès!")
                dialog.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de la création de l'équipement.")
        ctk.CTkButton(dialog, text="Créer", font=("Arial", 16, "bold"), fg_color="#4CAF50", command=submit).pack(pady=24)

    def modify_user_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Modifier Utilisateur")
        dialog.geometry("400x450")
        ctk.CTkLabel(dialog, text="User ID à modifier:", font=("Arial", 16)).pack(pady=(16, 4))
        id_entry = ctk.CTkEntry(dialog, width=300)
        id_entry.pack(pady=4)
        ctk.CTkLabel(dialog, text="Nouveau Username (laisser vide pour ignorer):", font=("Arial", 14)).pack(pady=(8, 4))
        username_entry = ctk.CTkEntry(dialog, width=300)
        username_entry.pack(pady=4)
        ctk.CTkLabel(dialog, text="Nouvel Email:", font=("Arial", 14)).pack(pady=(8, 4))
        email_entry = ctk.CTkEntry(dialog, width=300)
        email_entry.pack(pady=4)
        ctk.CTkLabel(dialog, text="Nouveau Role:", font=("Arial", 14)).pack(pady=(8, 4))
        role_var = ctk.StringVar(value="")
        role_menu = ctk.CTkOptionMenu(dialog, values=["", "admin", "professor", "student"], variable=role_var, width=300)
        role_menu.pack(pady=4)
        def submit():
            uid = int(id_entry.get()) if id_entry.get().isdigit() else 0
            updates = {}
            if username_entry.get(): updates["username"] = username_entry.get()
            if email_entry.get(): updates["email"] = email_entry.get()
            if role_var.get(): updates["role"] = role_var.get()
            if updates:
                result = self.controller.modifier_utilisateur(self.admin_id, uid, updates)
                if result:
                    messagebox.showinfo("Succès", "Utilisateur modifié avec succès!")
                    dialog.destroy()
                else:
                    messagebox.showerror("Erreur", "Échec de la modification.")
            else:
                messagebox.showwarning("Attention", "Aucune modification à appliquer.")
        ctk.CTkButton(dialog, text="Modifier", font=("Arial", 16, "bold"), fg_color="#2196F3", command=submit).pack(pady=24)

    def modify_salle_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Modifier Salle")
        dialog.geometry("400x400")
        ctk.CTkLabel(dialog, text="Salle ID à modifier:", font=("Arial", 16)).pack(pady=(16, 4))
        id_entry = ctk.CTkEntry(dialog, width=300)
        id_entry.pack(pady=4)
        ctk.CTkLabel(dialog, text="Nouveau Nom:", font=("Arial", 14)).pack(pady=(8, 4))
        nom_entry = ctk.CTkEntry(dialog, width=300)
        nom_entry.pack(pady=4)
        ctk.CTkLabel(dialog, text="Nouvelle Capacité:", font=("Arial", 14)).pack(pady=(8, 4))
        capacite_entry = ctk.CTkEntry(dialog, width=300)
        capacite_entry.pack(pady=4)
        def submit():
            sid = int(id_entry.get()) if id_entry.get().isdigit() else 0
            updates = {}
            if nom_entry.get(): updates["nom"] = nom_entry.get()
            if capacite_entry.get().isdigit(): updates["capacite"] = int(capacite_entry.get())
            if updates:
                result = self.controller.modifier_salle(self.admin_id, sid, updates)
                if result:
                    messagebox.showinfo("Succès", "Salle modifiée avec succès!")
                    dialog.destroy()
                else:
                    messagebox.showerror("Erreur", "Échec de la modification.")
            else:
                messagebox.showwarning("Attention", "Aucune modification à appliquer.")
        ctk.CTkButton(dialog, text="Modifier", font=("Arial", 16, "bold"), fg_color="#2196F3", command=submit).pack(pady=24)

    def modify_cours_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Modifier Cours")
        dialog.geometry("400x400")
        ctk.CTkLabel(dialog, text="Cours ID à modifier:", font=("Arial", 16)).pack(pady=(16, 4))
        id_entry = ctk.CTkEntry(dialog, width=300)
        id_entry.pack(pady=4)
        ctk.CTkLabel(dialog, text="Nouveau Nom:", font=("Arial", 14)).pack(pady=(8, 4))
        nom_entry = ctk.CTkEntry(dialog, width=300)
        nom_entry.pack(pady=4)
        def submit():
            cid = int(id_entry.get()) if id_entry.get().isdigit() else 0
            updates = {}
            if nom_entry.get(): updates["nom"] = nom_entry.get()
            if updates:
                result = self.controller.modifier_cours(self.admin_id, cid, updates)
                if result:
                    messagebox.showinfo("Succès", "Cours modifié avec succès!")
                    dialog.destroy()
                else:
                    messagebox.showerror("Erreur", "Échec de la modification.")
            else:
                messagebox.showwarning("Attention", "Aucune modification à appliquer.")
        ctk.CTkButton(dialog, text="Modifier", font=("Arial", 16, "bold"), fg_color="#2196F3", command=submit).pack(pady=24)

    def modify_emploi_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Modifier Emploi")
        dialog.geometry("450x500")
        ctk.CTkLabel(dialog, text="Emploi ID à modifier:", font=("Arial", 16)).pack(pady=(16, 4))
        id_entry = ctk.CTkEntry(dialog, width=300)
        id_entry.pack(pady=4)
        ctk.CTkLabel(dialog, text="Nouveau Jour:", font=("Arial", 14)).pack(pady=(8, 4))
        jour_var = ctk.StringVar(value="")
        jour_menu = ctk.CTkOptionMenu(dialog, values=["", "lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"], variable=jour_var, width=300)
        jour_menu.pack(pady=4)
        ctk.CTkLabel(dialog, text="Nouvelle Heure début:", font=("Arial", 14)).pack(pady=(8, 4))
        debut_entry = ctk.CTkEntry(dialog, width=300)
        debut_entry.pack(pady=4)
        ctk.CTkLabel(dialog, text="Nouvelle Heure fin:", font=("Arial", 14)).pack(pady=(8, 4))
        fin_entry = ctk.CTkEntry(dialog, width=300)
        fin_entry.pack(pady=4)
        ctk.CTkLabel(dialog, text="Nouvelle Salle ID:", font=("Arial", 14)).pack(pady=(8, 4))
        salle_entry = ctk.CTkEntry(dialog, width=300)
        salle_entry.pack(pady=4)
        def submit():
            eid = int(id_entry.get()) if id_entry.get().isdigit() else 0
            updates = {}
            if jour_var.get(): updates["jour"] = jour_var.get()
            if debut_entry.get(): updates["debut"] = debut_entry.get()
            if fin_entry.get(): updates["fin"] = fin_entry.get()
            if salle_entry.get().isdigit(): updates["salle_id"] = int(salle_entry.get())
            if updates:
                result = self.controller.modifier_seance(self.admin_id, eid, updates)
                if result:
                    messagebox.showinfo("Succès", "Séance modifiée avec succès!")
                    dialog.destroy()
                else:
                    messagebox.showerror("Erreur", "Échec de la modification.")
            else:
                messagebox.showwarning("Attention", "Aucune modification à appliquer.")
        ctk.CTkButton(dialog, text="Modifier", font=("Arial", 16, "bold"), fg_color="#2196F3", command=submit).pack(pady=24)

    def delete_user_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Supprimer Utilisateur")
        dialog.geometry("400x200")
        ctk.CTkLabel(dialog, text="User ID à supprimer:", font=("Arial", 16)).pack(pady=(16, 4))
        id_entry = ctk.CTkEntry(dialog, width=300)
        id_entry.pack(pady=4)
        def submit():
            uid = int(id_entry.get()) if id_entry.get().isdigit() else 0
            if messagebox.askyesno("Confirmer", f"Supprimer l'utilisateur ID {uid}?"):
                result = self.controller.supprimer_utilisateur(self.admin_id, uid)
                if result:
                    messagebox.showinfo("Succès", "Utilisateur supprimé!")
                    dialog.destroy()
                else:
                    messagebox.showerror("Erreur", "Échec de la suppression.")
        ctk.CTkButton(dialog, text="Supprimer", font=("Arial", 16, "bold"), fg_color="#f44336", command=submit).pack(pady=24)

    def delete_salle_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Supprimer Salle")
        dialog.geometry("400x200")
        ctk.CTkLabel(dialog, text="Salle ID à supprimer:", font=("Arial", 16)).pack(pady=(16, 4))
        id_entry = ctk.CTkEntry(dialog, width=300)
        id_entry.pack(pady=4)
        def submit():
            sid = int(id_entry.get()) if id_entry.get().isdigit() else 0
            if messagebox.askyesno("Confirmer", f"Supprimer la salle ID {sid}?"):
                result = self.controller.supprimer_salle(self.admin_id, sid)
                if result:
                    messagebox.showinfo("Succès", "Salle supprimée!")
                    dialog.destroy()
                else:
                    messagebox.showerror("Erreur", "Échec de la suppression.")
        ctk.CTkButton(dialog, text="Supprimer", font=("Arial", 16, "bold"), fg_color="#f44336", command=submit).pack(pady=24)

    def delete_emploi_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Supprimer Emploi")
        dialog.geometry("400x200")
        ctk.CTkLabel(dialog, text="Emploi ID à supprimer:", font=("Arial", 16)).pack(pady=(16, 4))
        id_entry = ctk.CTkEntry(dialog, width=300)
        id_entry.pack(pady=4)
        def submit():
            eid = int(id_entry.get()) if id_entry.get().isdigit() else 0
            if messagebox.askyesno("Confirmer", f"Supprimer l'emploi ID {eid}?"):
                result = self.controller.supprimer_seance(self.admin_id, eid)
                if result:
                    messagebox.showinfo("Succès", "Séance supprimée!")
                    dialog.destroy()
                else:
                    messagebox.showerror("Erreur", "Échec de la suppression.")
        ctk.CTkButton(dialog, text="Supprimer", font=("Arial", 16, "bold"), fg_color="#f44336", command=submit).pack(pady=24)

    def export_data(self, table_name, format_type):
        """Export data in PDF, CSV, or JSON format with enhanced error handling"""
        import os
        from tkinter import filedialog
        import csv
        
        try:
            # Get the table data
            table_map = {
                "users": self.db.users,
                "salles": self.db.salles,
                "cours": self.db.cours,
                "emplois": self.db.emplois,
                "groupes": self.db.groupes,
                "filieres": self.db.filieres,
                "reservations": self.db.reservations,
            }
            
            if table_name not in table_map:
                messagebox.showerror("Erreur", f"Table '{table_name}' non trouvée.")
                return
            
            # Get data
            data = table_map[table_name].read_all()
            if not data:
                messagebox.showwarning("Attention", f"Aucune donnée à exporter pour '{table_name}'.")
                return
            
            # Ask for file save location
            default_filename = f"{table_name}_export"
            
            if format_type == "pdf":
                file_path = filedialog.asksaveasfilename(
                    defaultextension=".pdf",
                    filetypes=[("Fichiers PDF", "*.pdf"), ("Tous les fichiers", "*.*")],
                    initialfile=default_filename,
                    title=f"Exporter {table_name} en PDF"
                )
                if file_path:
                    try:
                        # Show progress message
                        progress_msg = messagebox.showinfo("Export en cours", f"Génération du PDF pour {len(data)} enregistrements...\nVeuillez patienter.")
                        
                        table_map[table_name].export_pdf(file_path, title=f"Export {table_name.capitalize()}")
                        messagebox.showinfo("✓ Succès", f"Fichier PDF exporté avec succès!\n\nEmplacement: {file_path}\nNombre d'enregistrements: {len(data)}")
                    except ImportError:
                        messagebox.showerror("Erreur", "La bibliothèque 'reportlab' n'est pas installée.\n\nInstallez-la avec: pip install reportlab")
                    except Exception as e:
                        messagebox.showerror("Erreur", f"Erreur lors de l'export PDF:\n{str(e)}")
                        
            elif format_type == "csv":
                file_path = filedialog.asksaveasfilename(
                    defaultextension=".csv",
                    filetypes=[("Fichiers CSV", "*.csv"), ("Tous les fichiers", "*.*")],
                    initialfile=default_filename,
                    title=f"Exporter {table_name} en CSV"
                )
                if file_path:
                    try:
                        with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
                            if data:
                                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                                writer.writeheader()
                                writer.writerows(data)
                        messagebox.showinfo("✓ Succès", f"Fichier CSV exporté avec succès!\n\nEmplacement: {file_path}\nNombre d'enregistrements: {len(data)}")
                    except PermissionError:
                        messagebox.showerror("Erreur", f"Impossible d'écrire dans le fichier.\nLe fichier est peut-être déjà ouvert dans une autre application.")
                    except Exception as e:
                        messagebox.showerror("Erreur", f"Erreur lors de l'export CSV:\n{str(e)}")
                        
            elif format_type == "json":
                file_path = filedialog.asksaveasfilename(
                    defaultextension=".json",
                    filetypes=[("Fichiers JSON", "*.json"), ("Tous les fichiers", "*.*")],
                    initialfile=default_filename,
                    title=f"Exporter {table_name} en JSON"
                )
                if file_path:
                    try:
                        table_map[table_name].export_json(file_path)
                        messagebox.showinfo("✓ Succès", f"Fichier JSON exporté avec succès!\n\nEmplacement: {file_path}\nNombre d'enregistrements: {len(data)}")
                    except PermissionError:
                        messagebox.showerror("Erreur", f"Impossible d'écrire dans le fichier.\nLe fichier est peut-être déjà ouvert dans une autre application.")
                    except Exception as e:
                        messagebox.showerror("Erreur", f"Erreur lors de l'export JSON:\n{str(e)}")
                        
        except Exception as e:
            messagebox.showerror("Erreur inattendue", f"Une erreur inattendue s'est produite:\n{str(e)}")
    
    def generate_smart_schedules(self):
        """Generate schedules using the core smart generator"""
        # Confirmation dialog
        response = messagebox.askyesno(
            "🔄 Génération Intelligente d'Emplois",
            "⚠️ ATTENTION:\n\n"
            "Cette opération va:\n"
            "1. 🗑️  SUPPRIMER tous les emplois existants\n"
            "2. 🚀 Générer de nouveaux emplois pour tous les groupes\n"
            "3. ⚡ Éviter les conflits (profs, salles, étudiants)\n"
            "4. 📅 Utiliser les créneaux universitaires standards\n\n"
            "Voulez-vous continuer?",
            icon='warning'
        )
        
        if not response:
            return
        
        try:
            # Show progress dialog
            progress_win = ctk.CTkToplevel(self)
            progress_win.title("Génération en cours...")
            progress_win.geometry("600x400")
            progress_win.grab_set()
            
            # Center the window
            progress_win.update_idletasks()
            width = progress_win.winfo_width()
            height = progress_win.winfo_height()
            x = (progress_win.winfo_screenwidth() // 2) - (width // 2)
            y = (progress_win.winfo_screenheight() // 2) - (height // 2)
            progress_win.geometry(f"+{x}+{y}")
            
            # Progress label
            progress_label = ctk.CTkLabel(
                progress_win,
                text="🚀 Initialisation...",
                font=("Arial", 18, "bold"),
                text_color="#2E7D32"
            )
            progress_label.pack(pady=20)
            
            # Progress text
            progress_text = ctk.CTkTextbox(
                progress_win,
                width=500,
                height=250,
                font=("Consolas", 12)
            )
            progress_text.pack(pady=10, padx=20)
            
            progress_win.update()
            
            # Import generator
            progress_text.insert("end", "📦 Chargement du générateur intelligent...\n")
            progress_win.update()
            
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
            from core.schedule_generator import ScheduleGenerator
            
            progress_text.insert("end", "✅ Générateur chargé\n\n")
            progress_win.update()
            
            # Create generator instance
            generator = ScheduleGenerator(self.db)
            
            progress_label.configure(text="🗑️  Nettoyage de la base...")
            progress_text.insert("end", "🗑️  Suppression des anciens emplois...\n")
            progress_win.update()
            
            # Clear existing schedules
            self.db.emplois.clear()
            
            # Generate
            progress_label.configure(text="📅 Génération des emplois...")
            progress_text.insert("end", "\n🚀 Démarrage de la génération...\n")
            progress_text.insert("end", "="*50 + "\n")
            progress_win.update()
            
            filieres = self.db.filieres.read_all()
            total_stats = {"seances_placees": 0, "seances_echouees": 0, "erreurs": []}
            
            for filiere in filieres:
                fname = filiere.get("nom", filiere["id"])
                progress_text.insert("end", f"▶ Traitement Filière: {fname}...\n")
                progress_win.update()
                
                result = generator.generer_filiere(filiere["id"])
                
                if result["success"]:
                    stats = result["stats"]
                    total_stats["seances_placees"] += stats["seances_placees"]
                    total_stats["seances_echouees"] += stats["seances_echouees"]
                    progress_text.insert("end", f"   ✓ Placées: {stats['seances_placees']}\n")
                    if stats["seances_echouees"] > 0:
                        progress_text.insert("end", f"   ⚠️ Échecs: {stats['seances_echouees']}\n")
                        if stats.get("erreurs"):
                            for err in stats["erreurs"]:
                                progress_text.insert("end", f"      - {err.get('erreur')}\n")
                else:
                    progress_text.insert("end", f"   ❌ Erreur: {result.get('message')}\n")
                
                progress_text.insert("end", "-"*30 + "\n")
                progress_text.see("end")
                progress_win.update()
            
            progress_text.insert("end", "="*50 + "\n")
            progress_win.update()
            
            # Final stats
            progress_label.configure(text="✅ Génération terminée!")
            progress_text.insert("end", "\n📊 STATISTIQUES GLOBALES:\n")
            progress_text.insert("end", f"   Total Placées: {total_stats['seances_placees']}\n")
            progress_text.insert("end", f"   Total Échecs: {total_stats['seances_echouees']}\n")
            progress_text.insert("end", "\n✅ SUCCÈS!\n")
            progress_text.see("end")
            
            # Add close button
            ctk.CTkButton(
                progress_win,
                text="Fermer & Rafraîchir",
                fg_color="#4CAF50",
                hover_color="#66BB6A",
                command=lambda: [progress_win.destroy(), self.show_dashboard()]
            ).pack(pady=10)
            
            progress_win.grab_release()
                
        except ImportError as e:
            messagebox.showerror(
                "Erreur",
                f"Impossible de charger le module core.\nErreur: {str(e)}"
            )
        except Exception as e:
            messagebox.showerror(
                "Erreur",
                f"Une erreur s'est produite:\n{str(e)}"
            )
