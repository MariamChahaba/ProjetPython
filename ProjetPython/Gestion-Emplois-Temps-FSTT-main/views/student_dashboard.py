import customtkinter as ctk
from tkinter import messagebox
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from data.manage_db import DatabaseManager
from controllers.student_controller import StudentController

# Import the professional green theme
from views.theme import *

class StudentDashboardPage(ctk.CTkFrame):
    def __init__(self, master, user, logout_callback=None):
        super().__init__(master)
        self.user = user
        self.student_id = user.get("id")
        self.logout_callback = logout_callback
        self.db = DatabaseManager(db_folder="database")
        self.controller = StudentController()
        self.pack(expand=True, fill="both")
        self.configure(fg_color=BG_PRIMARY)
        
        # Main content area
        self.content = ctk.CTkFrame(self, fg_color=BG_PRIMARY)
        self.content.pack(fill="both", expand=True)
        
        self.show_dashboard()

    def clear_content(self):
        for widget in self.content.winfo_children():
            if hasattr(widget, 'is_topbar'):
                continue
            widget.destroy()

    def show_topbar(self, title="Mon Espace Étudiant"):
        """Enhanced premium topbar with 2-tier design for Student"""
        # Remove existing topbar if present
        for widget in self.content.winfo_children():
            if hasattr(widget, 'is_topbar'):
                widget.destroy()
        
        # TIER 1: Brand bar (Green)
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
        
        # Right: User info & logout
        user_frame = ctk.CTkFrame(brand_bar, fg_color="transparent")
        user_frame.pack(side="right", padx=24, pady=12)
        
        # Logout button
        if self.logout_callback:
            ctk.CTkButton(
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
            ).pack(side="right", padx=8)
        
        # Student badge
        student_badge = ctk.CTkFrame(
            user_frame,
            fg_color=CHART_ACCENT_3,  # Purple for students
            corner_radius=20
        )
        student_badge.pack(side="right", padx=8)
        
        ctk.CTkLabel(
            student_badge,
            text="🎓 Étudiant",
            font=(FONT_FAMILY, 13, FONT_WEIGHT_BOLD),
            text_color=ACCENT_COLOR,
            padx=16,
            pady=6
        ).pack()
        
        # TIER 2: Navigation bar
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
            ("📅 Mon Emploi", self.show_my_schedule),
            ("👥 Mon Groupe", self.show_my_groupe),
            ("🔍 Salles Libres", self.show_salles_libres),
        ]
        
        button_container = ctk.CTkScrollableFrame(
            nav_bar,
            fg_color="transparent",
            orientation="horizontal",
            height=60
        )
        button_container.pack(fill="x", expand=True, padx=12, pady=8)
        
        for name, cmd in nav_buttons:
            ctk.CTkButton(
                button_container,
                text=name,
                width=180,
                height=50,
                font=(FONT_FAMILY, 14, FONT_WEIGHT_BOLD),
                fg_color=ACCENT_COLOR,
                text_color=SECONDARY_COLOR,
                hover_color=TOPBAR_HOVER,
                corner_radius=RADIUS_MEDIUM,
                border_width=2,
                border_color=BUTTON_SECONDARY,
                command=cmd
            ).pack(side="left", padx=6)
        
        return brand_bar

    def show_dashboard(self):
        self.clear_content()
        self.show_topbar()
        
        scroll_frame = ctk.CTkScrollableFrame(self.content, fg_color=PRIMARY_COLOR)
        scroll_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Header
        import datetime
        header_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=10, height=70)
        header_frame.pack(fill="x", pady=(24, 12), padx=24)
        header_frame.pack_propagate(False)
        ctk.CTkLabel(
            header_frame,
            text=f"Bienvenue, {self.user.get('username', 'Étudiant')}",
            font=("Arial", 22, "bold"),
            text_color=SECONDARY_COLOR
        ).pack(side="left", padx=24, pady=15)
        ctk.CTkLabel(
            header_frame,
            text=datetime.datetime.now().strftime("%B %d, %Y"),
            font=("Arial", 16),
            text_color="#888888"
        ).pack(side="right", padx=24, pady=15)
        
        # Get student info
        student = self.db.users.read(self.student_id)
        groupe_id = student.get("groupe_id") if student else None
        groupe = self.db.groupes.read(groupe_id) if groupe_id else None
        filiere_id = groupe.get("filiere_id") if groupe else None
        filiere = self.db.filieres.read(filiere_id) if filiere_id else None
        
        # Get student's schedule
        emplois = self.db.emplois.read_all()
        my_emplois = [e for e in emplois if e.get("groupe_id") == groupe_id] if groupe_id else []
        
        # Count unique cours
        cours_ids = set(e.get("cours_id") for e in my_emplois)
        cours_list = self.db.cours.read_all()
        my_cours = [c for c in cours_list if c.get("id") in cours_ids]
        
        # Count camarades
        camarades = self.controller.voir_mes_camarades(self.student_id) if groupe_id else []
        
        # Metric Cards
        cards_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        cards_frame.pack(fill="x", padx=24, pady=16)
        
        stats = [
            ("Mes Cours", len(my_cours), "#4CAF50"),
            ("Mon Groupe", groupe.get("nom", "N/A") if groupe else "N/A", "#2196F3"),
            ("Ma Filière", filiere.get("nom", "N/A") if filiere else "N/A", "#9C27B0"),
            ("Camarades", len(camarades), "#FF9800"),
        ]
        
        for label, value, color in stats:
            card = ctk.CTkFrame(cards_frame, fg_color=ACCENT_COLOR, corner_radius=12, width=200, height=120)
            card.pack_propagate(False)
            card.pack(side="left", padx=16, pady=8, expand=True, fill="x")
            ctk.CTkLabel(card, text=str(value), font=("Arial", 20, "bold") if isinstance(value, str) and len(value) > 10 else ("Arial", 42, "bold") if isinstance(value, int) else ("Arial", 28, "bold"), text_color=color, wraplength=180).pack(pady=(20, 5))
            ctk.CTkLabel(card, text=label, font=("Arial", 14), text_color="#666666").pack()
        
        # My Courses List
        courses_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        courses_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(courses_frame, text="Mes Cours", font=("Arial", 20, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        
        if my_cours:
            for cours in my_cours:
                cours_row = ctk.CTkFrame(courses_frame, fg_color="#f5f5f5", corner_radius=8)
                cours_row.pack(fill="x", padx=16, pady=4)
                ctk.CTkLabel(cours_row, text="📚", font=("Arial", 16), text_color="#333").pack(side="left", padx=(16, 4), pady=12)
                
                # Wrapped text with adjusted font
                nom = cours.get('nom', 'N/A')
                lbl = ctk.CTkLabel(cours_row, text=nom, font=("Arial", 14), text_color="#333", anchor="w", wraplength=700)
                lbl.pack(side="left", padx=(0, 16), pady=12, fill="x", expand=True)
        else:
            ctk.CTkLabel(courses_frame, text="Aucun cours assigné", font=("Arial", 14), text_color="#888").pack(pady=16)
        
        # Mini Timetable Preview
        timetable_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        timetable_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(timetable_frame, text="Aperçu de la Semaine", font=("Arial", 20, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        
        days = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"]
        day_counts = {day: len([e for e in my_emplois if e.get("jour") == day]) for day in days}
        
        days_row = ctk.CTkFrame(timetable_frame, fg_color="transparent")
        days_row.pack(fill="x", padx=16, pady=(0, 16))
        
        for day in days:
            count = day_counts[day]
            day_card = ctk.CTkFrame(days_row, fg_color="#e3eafc" if count > 0 else "#f5f5f5", corner_radius=8, width=100, height=80)
            day_card.pack_propagate(False)
            day_card.pack(side="left", padx=8, pady=8, expand=True, fill="x")
            ctk.CTkLabel(day_card, text=day.capitalize()[:3], font=("Arial", 14, "bold"), text_color=SECONDARY_COLOR).pack(pady=(12, 4))
            ctk.CTkLabel(day_card, text=f"{count} séance(s)", font=("Arial", 12), text_color="#666").pack()
        
        # Footer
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

    def show_my_schedule(self):
        self.clear_content()
        self.show_topbar(title="Mon Emploi du Temps")
        
        # Get student's groupe
        student = self.db.users.read(self.student_id)
        groupe_id = student.get("groupe_id") if student else None
        
        # Cache all data upfront
        emplois = self.db.emplois.read_all()
        all_cours = {c.get("id"): c for c in self.db.cours.read_all()}
        all_users = {u.get("id"): u for u in self.db.users.read_all()}
        all_salles = {s.get("id"): s for s in self.db.salles.read_all()}
        
        my_emplois = [e for e in emplois if e.get("groupe_id") == groupe_id] if groupe_id else []
        
        # Main Container
        container = ctk.CTkFrame(self.content, fg_color="white")
        container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # --- Header Section (University Branding) ---
        header_frame = ctk.CTkFrame(container, fg_color="white", height=60)
        header_frame.pack(fill="x", pady=(0, 5))
        
        # Left: University Name
        left_header = ctk.CTkFrame(header_frame, fg_color="white")
        left_header.pack(side="left", anchor="nw")
        ctk.CTkLabel(left_header, text="Université Abdelmalek Essaâdi", font=("Times New Roman", 14, "bold"), text_color="black", anchor="w").pack(anchor="w")
        ctk.CTkLabel(left_header, text="Faculté des Sciences et Techniques - Tanger", font=("Times New Roman", 14, "bold", "underline"), text_color="black", anchor="w").pack(anchor="w")
        
        # Right: Academic Year
        ctk.CTkLabel(header_frame, text="Année Universitaire 2025/2026", font=("Times New Roman", 14, "bold"), text_color="black").pack(side="right", anchor="ne")
        
        # Center: Title
        title_frame = ctk.CTkFrame(container, fg_color="white")
        title_frame.pack(fill="x", pady=0)
        ctk.CTkLabel(title_frame, text="Emploi du Temps - Étudiant", font=("Times New Roman", 16, "bold", "underline"), text_color="black").pack()
        ctk.CTkLabel(title_frame, text=f"«{self.user.get('username', 'Étudiant')}»", font=("Times New Roman", 16, "bold", "underline"), text_color="black").pack()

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
        grid_frame.pack(fill="both", expand=True, pady=(10, 0))
        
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
                
                # Check match
                emploi = next((e for e in my_emplois if e.get("jour") == day.lower() and e.get("debut") == slot["start"]), None)
                
                if emploi:
                    cours = all_cours.get(emploi.get("cours_id"), {})
                    prof = all_users.get(emploi.get("prof_id"), {})
                    salle = all_salles.get(emploi.get("salle_id"), {})
                    
                    # Layout for cell content
                    ctk.CTkLabel(cell, text=f"M{cours.get('id', '?')}", font=("Arial", 12, "bold"), text_color="black").place(relx=0.02, rely=0.05, anchor="nw")
                    ctk.CTkLabel(cell, text=f"P: {prof.get('username', '?')}", font=("Arial", 9, "bold"), text_color="#333", wraplength=100).place(relx=0.5, rely=0.5, anchor="center")
                    ctk.CTkLabel(cell, text=f"S: {salle.get('nom', '?')}", font=("Arial", 10, "bold"), text_color="black").place(relx=0.98, rely=0.95, anchor="se")
                else:
                    if slot["start"] == "12:30" and day == "VENDREDI":
                        cell.configure(fg_color="#cccccc")

    def show_my_groupe(self):
        self.clear_content()
        self.show_topbar(title="Mon Groupe")
        
        scroll_frame = ctk.CTkScrollableFrame(self.content, fg_color=PRIMARY_COLOR)
        scroll_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Get student info
        student = self.db.users.read(self.student_id)
        groupe_id = student.get("groupe_id") if student else None
        groupe = self.db.groupes.read(groupe_id) if groupe_id else None
        filiere_id = groupe.get("filiere_id") if groupe else None
        filiere = self.db.filieres.read(filiere_id) if filiere_id else None
        
        # Group Info Card
        info_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        info_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(info_frame, text="Informations du Groupe", font=("Arial", 20, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        
        if groupe:
            info_row = ctk.CTkFrame(info_frame, fg_color="#f5f5f5", corner_radius=8)
            info_row.pack(fill="x", padx=16, pady=8)
            ctk.CTkLabel(info_row, text=f"👥 Groupe: {groupe.get('nom', 'N/A')}", font=("Arial", 14), text_color="#333", wraplength=300).pack(side="left", padx=16, pady=12)
            if filiere:
                ctk.CTkLabel(info_row, text=f"🎓 Filière: {filiere.get('nom', 'N/A')}", font=("Arial", 14), text_color="#333", wraplength=400).pack(side="left", padx=32, pady=12)
        else:
            ctk.CTkLabel(info_frame, text="Aucun groupe assigné", font=("Arial", 14), text_color="#888").pack(pady=16)
        
        # Camarades List
        camarades_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        camarades_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(camarades_frame, text="Mes Camarades", font=("Arial", 20, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        
        camarades = self.controller.voir_mes_camarades(self.student_id)
        
        if camarades:
            for camarade in camarades:
                cam_row = ctk.CTkFrame(camarades_frame, fg_color="#f5f5f5", corner_radius=8)
                cam_row.pack(fill="x", padx=16, pady=4)
                ctk.CTkLabel(cam_row, text=f"👤 {camarade.get('username', 'N/A')}", font=("Arial", 14), text_color="#333", wraplength=250).pack(side="left", padx=16, pady=12)
                ctk.CTkLabel(cam_row, text=f"📧 {camarade.get('email', 'N/A')}", font=("Arial", 14), text_color="#666", wraplength=300).pack(side="left", padx=16, pady=12)
        else:
            ctk.CTkLabel(camarades_frame, text="Aucun camarade trouvé", font=("Arial", 14), text_color="#888").pack(pady=16)

    def show_salles_libres(self):
        self.clear_content()
        self.show_topbar(title="Rechercher Salles Libres")
        
        scroll_frame = ctk.CTkScrollableFrame(self.content, fg_color=PRIMARY_COLOR)
        scroll_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Search Form
        form_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        form_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(form_frame, text="Rechercher une Salle Libre", font=("Arial", 20, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        
        # Form fields
        fields_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        fields_frame.pack(fill="x", padx=24, pady=16)
        
        # Jour
        ctk.CTkLabel(fields_frame, text="Jour:", font=("Arial", 14), text_color="#333").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        jour_var = ctk.StringVar(value="lundi")
        jour_menu = ctk.CTkOptionMenu(fields_frame, variable=jour_var, values=["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"], width=160)
        jour_menu.grid(row=0, column=1, padx=8, pady=8)
        
        # Créneau
        ctk.CTkLabel(fields_frame, text="Créneau:", font=("Arial", 14), text_color="#333").grid(row=0, column=2, padx=8, pady=8, sticky="w")
        creneau_var = ctk.StringVar(value="08:00-10:00")
        creneau_menu = ctk.CTkOptionMenu(fields_frame, variable=creneau_var, values=["08:00-10:00", "10:00-12:00", "12:00-14:00", "14:00-16:00", "16:00-18:00"], width=160)
        creneau_menu.grid(row=0, column=3, padx=8, pady=8)
        
        # Results frame
        results_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        results_frame.pack(fill="x", padx=24, pady=16)
        results_label = ctk.CTkLabel(results_frame, text="Salles Disponibles", font=("Arial", 20, "bold"), text_color=SECONDARY_COLOR)
        results_label.pack(anchor="w", padx=24, pady=(16, 8))
        
        results_container = ctk.CTkFrame(results_frame, fg_color="transparent")
        results_container.pack(fill="x", padx=16, pady=8)
        
        def search_salles():
            # Clear previous results
            for widget in results_container.winfo_children():
                widget.destroy()
            
            jour = jour_var.get()
            creneau = creneau_var.get()
            debut, fin = creneau.split("-")
            
            salles_libres = self.controller.chercher_salles_libres(self.student_id, jour, debut, fin)
            
            if salles_libres:
                for salle in salles_libres:
                    salle_row = ctk.CTkFrame(results_container, fg_color="#f5f5f5", corner_radius=8)
                    salle_row.pack(fill="x", pady=4)
                    ctk.CTkLabel(salle_row, text=f"🏫 {salle.get('nom', 'N/A')}", font=("Arial", 16), text_color="#333").pack(side="left", padx=16, pady=12)
                    ctk.CTkLabel(salle_row, text=f"Capacité: {salle.get('capacite', 'N/A')}", font=("Arial", 14), text_color="#666").pack(side="left", padx=16, pady=12)
                    ctk.CTkLabel(salle_row, text=f"Type: {salle.get('type', 'N/A')}", font=("Arial", 14), text_color="#666").pack(side="left", padx=16, pady=12)
            else:
                ctk.CTkLabel(results_container, text="Aucune salle disponible pour ce créneau", font=("Arial", 14), text_color="#888").pack(pady=16)
        
        # Search button
        ctk.CTkButton(
            form_frame,
            text="🔍 Rechercher",
            font=("Arial", 16, "bold"),
            fg_color=SECONDARY_COLOR,
            hover_color="#0055a4",
            corner_radius=8,
            width=200,
            height=40,
            command=search_salles
        ).pack(pady=(0, 16))
        
        # Initial search
        search_salles()
