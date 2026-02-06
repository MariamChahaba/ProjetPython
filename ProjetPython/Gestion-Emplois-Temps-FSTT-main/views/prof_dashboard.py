import customtkinter as ctk
from tkinter import messagebox
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from data.manage_db import DatabaseManager
from controllers.prof_controller import ProfController

# Import the professional green theme
from views.theme import *

class ProfDashboardPage(ctk.CTkFrame):
    def __init__(self, master, user, logout_callback=None):
        super().__init__(master)
        self.user = user
        self.prof_id = user.get("id")
        self.logout_callback = logout_callback
        self.db = DatabaseManager(db_folder="database")
        self.controller = ProfController()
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

    def show_topbar(self, title="Mon Espace Professeur"):
        """Enhanced premium topbar with 2-tier design for Professor"""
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
        
        # Professor badge
        prof_badge = ctk.CTkFrame(
            user_frame,
            fg_color=INFO_COLOR,
            corner_radius=20
        )
        prof_badge.pack(side="right", padx=8)
        
        ctk.CTkLabel(
            prof_badge,
            text="👨‍🏫 Professeur",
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
            ("⏰ Indisponibilités", self.show_my_indisponibilites),
            ("🏫 Réserver Salle", self.show_reservation_form),
            ("🔍 Salles Libres", self.show_search_rooms),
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
            text=f"Bienvenue, {self.user.get('username', 'Professeur')}",
            font=("Arial", 22, "bold"),
            text_color=SECONDARY_COLOR
        ).pack(side="left", padx=24, pady=15)
        ctk.CTkLabel(
            header_frame,
            text=datetime.datetime.now().strftime("%B %d, %Y"),
            font=("Arial", 16),
            text_color="#888888"
        ).pack(side="right", padx=24, pady=15)
        
        # Get professor stats
        emplois = self.db.emplois.read_all()
        my_emplois = [e for e in emplois if e.get("prof_id") == self.prof_id]
        
        # Count unique cours
        cours_ids = set(e.get("cours_id") for e in my_emplois)
        cours_list = self.db.cours.read_all()
        my_cours = [c for c in cours_list if c.get("id") in cours_ids]
        
        # Count unique groupes
        groupe_ids = set(e.get("groupe_id") for e in my_emplois)
        groupes = self.db.groupes.read_all()
        my_groupes = [g for g in groupes if g.get("id") in groupe_ids]
        
        # Count unique filieres
        filiere_ids = set(g.get("filiere_id") for g in my_groupes)
        filieres = self.db.filieres.read_all()
        my_filieres = [f for f in filieres if f.get("id") in filiere_ids]
        
        # Count total seances
        total_seances = len(my_emplois)
        
        # Metric Cards
        cards_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        cards_frame.pack(fill="x", padx=24, pady=16)
        
        stats = [
            ("Mes Cours", len(my_cours), "#4CAF50"),
            ("Mes Groupes", len(my_groupes), "#2196F3"),
            ("Mes Filières", len(my_filieres), "#9C27B0"),
            ("Total Séances", total_seances, "#FF9800"),
        ]
        
        for label, value, color in stats:
            card = ctk.CTkFrame(cards_frame, fg_color=ACCENT_COLOR, corner_radius=12, width=200, height=120)
            card.pack_propagate(False)
            card.pack(side="left", padx=16, pady=8, expand=True, fill="x")
            ctk.CTkLabel(card, text=str(value), font=("Arial", 42, "bold"), text_color=color).pack(pady=(20, 5))
            ctk.CTkLabel(card, text=label, font=("Arial", 16), text_color="#666666").pack()
        
        # My Courses List
        courses_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        courses_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(courses_frame, text="Mes Cours", font=("Arial", 20, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        
        if my_cours:
            for cours in my_cours:
                cours_row = ctk.CTkFrame(courses_frame, fg_color="#f5f5f5", corner_radius=8)
                cours_row.pack(fill="x", padx=16, pady=4)
                ctk.CTkLabel(cours_row, text=f"📚 {cours.get('nom', 'N/A')}", font=("Arial", 16), text_color="#333").pack(side="left", padx=16, pady=12)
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
        
        # Cache all data upfront
        emplois = self.db.emplois.read_all()
        all_cours = {c.get("id"): c for c in self.db.cours.read_all()}
        all_groupes = {g.get("id"): g for g in self.db.groupes.read_all()}
        all_salles = {s.get("id"): s for s in self.db.salles.read_all()}
        
        my_emplois = [e for e in emplois if e.get("prof_id") == self.prof_id]
        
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
        ctk.CTkLabel(title_frame, text="Emploi du Temps - Professeur", font=("Times New Roman", 16, "bold", "underline"), text_color="black").pack()
        ctk.CTkLabel(title_frame, text=f"«{self.user.get('username', 'Professeur')}»", font=("Times New Roman", 16, "bold", "underline"), text_color="black").pack()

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
                
                # Check match (using flexible matching for time if needed, currently exact match based on generator)
                emploi = next((e for e in my_emplois if e.get("jour") == day.lower() and e.get("debut") == slot["start"]), None)
                
                if emploi:
                    cours = all_cours.get(emploi.get("cours_id"), {})
                    groupe = all_groupes.get(emploi.get("groupe_id"), {})
                    salle = all_salles.get(emploi.get("salle_id"), {})
                    
                    # Layout for cell content
                    ctk.CTkLabel(cell, text=f"M{cours.get('id', '?')}", font=("Arial", 12, "bold"), text_color="black").place(relx=0.02, rely=0.05, anchor="nw")
                    ctk.CTkLabel(cell, text=f"G: {groupe.get('nom', '?')}", font=("Arial", 10, "bold"), text_color="#333").place(relx=0.5, rely=0.5, anchor="center")
                    ctk.CTkLabel(cell, text=f"S: {salle.get('nom', '?')}", font=("Arial", 11, "bold"), text_color="black").place(relx=0.98, rely=0.95, anchor="se")
                else:
                    if slot["start"] == "12:30" and day == "VENDREDI":
                        cell.configure(fg_color="#cccccc")

    def show_my_indisponibilites(self):
        self.clear_content()
        self.show_topbar(title="Mes Indisponibilités")
        
        scroll_frame = ctk.CTkScrollableFrame(self.content, fg_color=PRIMARY_COLOR)
        scroll_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Add new indisponibilite form
        form_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        form_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(form_frame, text="Déclarer une indisponibilité", font=("Arial", 20, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        
        form_row = ctk.CTkFrame(form_frame, fg_color="transparent")
        form_row.pack(fill="x", padx=16, pady=(0, 16))
        
        ctk.CTkLabel(form_row, text="Jour:", font=("Arial", 14)).pack(side="left", padx=8)
        jour_var = ctk.StringVar(value="lundi")
        jour_menu = ctk.CTkOptionMenu(form_row, values=["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"], variable=jour_var, width=120)
        jour_menu.pack(side="left", padx=8)
        
        ctk.CTkLabel(form_row, text="Début:", font=("Arial", 14)).pack(side="left", padx=8)
        debut_entry = ctk.CTkEntry(form_row, width=80, placeholder_text="08:00")
        debut_entry.pack(side="left", padx=8)
        
        ctk.CTkLabel(form_row, text="Fin:", font=("Arial", 14)).pack(side="left", padx=8)
        fin_entry = ctk.CTkEntry(form_row, width=80, placeholder_text="10:00")
        fin_entry.pack(side="left", padx=8)
        
        ctk.CTkLabel(form_row, text="Motif:", font=("Arial", 14)).pack(side="left", padx=8)
        motif_entry = ctk.CTkEntry(form_row, width=200, placeholder_text="Raison...")
        motif_entry.pack(side="left", padx=8)
        
        def submit_indispo():
            """Enhanced indisponibilité submission with validation"""
            debut = debut_entry.get().strip()
            fin = fin_entry.get().strip()
            motif = motif_entry.get().strip()
            
            # Validate inputs
            if not debut or not fin:
                messagebox.showerror("❌ Erreur", "Les heures de début et fin sont requises.")
                return
            
            # Validate time format (HH:MM)
            import re
            time_pattern = r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$'
            if not re.match(time_pattern, debut):
                messagebox.showerror("❌ Erreur", f"Format d'heure invalide pour début: '{debut}'\\n\\nFormat attendu: HH:MM (ex: 08:00)")
                return
            
            if not re.match(time_pattern, fin):
                messagebox.showerror("❌ Erreur", f"Format d'heure invalide pour fin: '{fin}'\\n\\nFormat attendu: HH:MM (ex: 10:00)")
                return
            
            # Validate logical times
            try:
                h_debut, m_debut = map(int, debut.split(':'))
                h_fin, m_fin = map(int, fin.split(':'))
                
                debut_mins = h_debut * 60 + m_debut
                fin_mins = h_fin * 60 + m_fin
                
                if fin_mins <= debut_mins:
                    messagebox.showerror("❌ Erreur", "L'heure de fin doit être après l'heure de début.")
                    return
            except:
                messagebox.showerror("❌ Erreur", "Format d'heure invalide.")
                return
            
            if not motif:
                messagebox.showwarning("⚠️ Attention", "Le motif est recommandé mais facultatif.\\n\\nVoulez-vous continuer?")
            
            result = self.controller.declarer_indisponibilite(
                self.prof_id,
                jour_var.get(),
                debut,
                fin,
                motif if motif else "Non spécifié"
            )
            if result:
                messagebox.showinfo("✓ Succès", f"Indisponibilité déclarée!\\n\\n{jour_var.get().capitalize()} {debut}-{fin}")
                self.show_my_indisponibilites()
            else:
                messagebox.showerror("❌ Erreur", "Échec de la déclaration.\\n\\nVérifiez qu'il n'y a pas de conflit avec vos séances.")
        
        ctk.CTkButton(form_row, text="Ajouter", font=("Arial", 14, "bold"), fg_color="#4CAF50", command=submit_indispo).pack(side="left", padx=16)
        
        # List existing indisponibilites
        list_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        list_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(list_frame, text="Mes indisponibilités", font=("Arial", 20, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        
        indispos = self.controller.voir_mes_indisponibilites(self.prof_id)
        if indispos:
            for indispo in indispos:
                row = ctk.CTkFrame(list_frame, fg_color="#f5f5f5", corner_radius=8)
                row.pack(fill="x", padx=16, pady=4)
                txt = f"{indispo.get('jour', '').capitalize()} {indispo.get('debut', '')} - {indispo.get('fin', '')} | {indispo.get('motif', '')}"
                ctk.CTkLabel(row, text=txt, font=("Arial", 14), text_color="#333").pack(side="left", padx=16, pady=12)
                
                def delete_indispo(iid=indispo.get("id")):
                    if messagebox.askyesno("Confirmer", "Supprimer cette indisponibilité?"):
                        self.controller.supprimer_indisponibilite(self.prof_id, iid)
                        self.show_my_indisponibilites()
                
                ctk.CTkButton(row, text="✕", width=40, fg_color="#f44336", hover_color="#c62828", command=delete_indispo).pack(side="right", padx=8, pady=8)
        else:
            ctk.CTkLabel(list_frame, text="Aucune indisponibilité déclarée", font=("Arial", 14), text_color="#888").pack(pady=16)

    def show_reservation_form(self):
        self.clear_content()
        self.show_topbar(title="Réserver une Salle")
        
        scroll_frame = ctk.CTkScrollableFrame(self.content, fg_color=PRIMARY_COLOR)
        scroll_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Reservation form
        form_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        form_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(form_frame, text="Demander une réservation", font=("Arial", 20, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        
        # Salle selection
        salles = self.db.salles.read_all()
        salle_names = {s.get("nom"): s.get("id") for s in salles}
        
        form_content = ctk.CTkFrame(form_frame, fg_color="transparent")
        form_content.pack(fill="x", padx=24, pady=16)
        
        ctk.CTkLabel(form_content, text="Salle:", font=("Arial", 16)).pack(anchor="w", pady=(0, 4))
        salle_var = ctk.StringVar(value=list(salle_names.keys())[0] if salle_names else "")
        salle_menu = ctk.CTkOptionMenu(form_content, values=list(salle_names.keys()), variable=salle_var, width=300)
        salle_menu.pack(anchor="w", pady=(0, 12))
        
        ctk.CTkLabel(form_content, text="Date:", font=("Arial", 16)).pack(anchor="w", pady=(0, 4))
        date_entry = ctk.CTkEntry(form_content, width=300, placeholder_text="2026-01-15")
        date_entry.pack(anchor="w", pady=(0, 12))
        
        ctk.CTkLabel(form_content, text="Heure début:", font=("Arial", 16)).pack(anchor="w", pady=(0, 4))
        debut_entry = ctk.CTkEntry(form_content, width=300, placeholder_text="10:00")
        debut_entry.pack(anchor="w", pady=(0, 12))
        
        ctk.CTkLabel(form_content, text="Heure fin:", font=("Arial", 16)).pack(anchor="w", pady=(0, 4))
        fin_entry = ctk.CTkEntry(form_content, width=300, placeholder_text="12:00")
        fin_entry.pack(anchor="w", pady=(0, 12))
        
        ctk.CTkLabel(form_content, text="Type de réservation:", font=("Arial", 16)).pack(anchor="w", pady=(0, 4))
        type_var = ctk.StringVar(value="reunion")
        type_menu = ctk.CTkOptionMenu(form_content, values=["reunion", "examen", "soutenance", "conference", "tp_supplementaire"], variable=type_var, width=300)
        type_menu.pack(anchor="w", pady=(0, 12))
        
        def submit_reservation():
            """Enhanced reservation submission with validation"""
            salle_id = salle_names.get(salle_var.get())
            date = date_entry.get().strip()
            debut = debut_entry.get().strip()
            fin = fin_entry.get().strip()
            
            # Validate inputs
            if not date:
                messagebox.showerror("❌ Erreur", "La date est requise.")
                return
            
            if not debut or not fin:
                messagebox.showerror("❌ Erreur", "Les heures de début et fin sont requises.")
                return
            
            # Validate date format (YYYY-MM-DD)
            import re
            import datetime
            
            date_pattern = r'^\d{4}-\d{2}-\d{2}$'
            if not re.match(date_pattern, date):
                messagebox.showerror("❌ Erreur", f"Format de date invalide: '{date}'\\n\\nFormat attendu: YYYY-MM-DD (ex: 2026-01-31)")
                return
            
            # Check if date is valid
            try:
                year, month, day = map(int, date.split('-'))
                date_obj = datetime.date(year, month, day)
                
                # Check if date is not in the past
                if date_obj < datetime.date.today():
                    messagebox.showwarning("⚠️ Attention", "La date sélectionnée est dans le passé.\\n\\nVoulez-vous continuer quand même?")
            except ValueError:
                messagebox.showerror("❌ Erreur", f"Date invalide: '{date}'\\n\\nVérifiez que la date existe.")
                return
            
            # Validate time format (HH:MM)
            time_pattern = r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$'
            if not re.match(time_pattern, debut):
                messagebox.showerror("❌ Erreur", f"Format d'heure invalide pour début: '{debut}'\\n\\nFormat attendu: HH:MM (ex: 10:00)")
                return
            
            if not re.match(time_pattern, fin):
                messagebox.showerror("❌ Erreur", f"Format d'heure invalide pour fin: '{fin}'\\n\\nFormat attendu: HH:MM (ex: 12:00)")
                return
            
            # Validate logical times
            try:
                h_debut, m_debut = map(int, debut.split(':'))
                h_fin, m_fin = map(int, fin.split(':'))
                
                debut_mins = h_debut * 60 + m_debut
                fin_mins = h_fin * 60 + m_fin
                
                if fin_mins <= debut_mins:
                    messagebox.showerror("❌ Erreur", "L'heure de fin doit être après l'heure de début.")
                    return
                
                # Check reasonable duration (max 8 hours)
                duration_hours = (fin_mins - debut_mins) / 60
                if duration_hours > 8:
                    messagebox.showwarning("⚠️ Attention", f"La durée de réservation est de {duration_hours:.1f} heures.\\n\\nC'est inhabituel. Voulez-vous continuer?")
            except:
                messagebox.showerror("❌ Erreur", "Format d'heure invalide.")
                return
            
            data = {
                "user_id": self.prof_id,
                "salle_id": salle_id,
                "date": date,
                "heure_debut": debut,
                "heure_fin": fin,
                "type_reservation": type_var.get(),
                "status": "en_attente"
            }
            
            try:
                result = self.db.reservations.create(data)
                if result:
                    messagebox.showinfo(
                        "✓ Succès", 
                        f"Demande de réservation envoyée!\\n\\n"\
                        f"Salle: {salle_var.get()}\\n"\
                        f"Date: {date}\\n"\
                        f"Horaire: {debut}-{fin}\\n"\
                        f"Type: {type_var.get()}\\n\\n"\
                        f"Status: En attente d'approbation"
                    )
                    self.show_reservation_form()
                else:
                    messagebox.showerror("❌ Erreur", "Échec de la demande.\\n\\nLa salle est peut-être déjà réservée pour ce créneau.")
            except Exception as e:
                messagebox.showerror("❌ Erreur système", f"Une erreur est survenue:\\n{str(e)}")
        
        ctk.CTkButton(form_content, text="Envoyer la demande", font=("Arial", 16, "bold"), fg_color="#4CAF50", width=300, command=submit_reservation).pack(anchor="w", pady=16)
        
        # My reservations
        reserv_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        reserv_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(reserv_frame, text="Mes Réservations", font=("Arial", 20, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        
        reservations = self.db.reservations.read_all()
        my_reservations = [r for r in reservations if r.get("user_id") == self.prof_id]
        
        if my_reservations:
            for res in my_reservations:
                salle = next((s for s in salles if s.get("id") == res.get("salle_id")), {})
                status = res.get("status", "en_attente")
                status_color = {"en_attente": "#FF9800", "approuve": "#4CAF50", "refuse": "#f44336"}.get(status, "#888")
                
                row = ctk.CTkFrame(reserv_frame, fg_color="#f5f5f5", corner_radius=8)
                row.pack(fill="x", padx=16, pady=4)
                txt = f"{salle.get('nom', 'N/A')} | {res.get('date', '')} {res.get('heure_debut', '')}-{res.get('heure_fin', '')} | {res.get('type_reservation', '')}"
                ctk.CTkLabel(row, text=txt, font=("Arial", 14), text_color="#333").pack(side="left", padx=16, pady=12)
                ctk.CTkLabel(row, text=status.upper(), font=("Arial", 12, "bold"), text_color=status_color).pack(side="right", padx=16, pady=12)
        else:
            ctk.CTkLabel(reserv_frame, text="Aucune réservation", font=("Arial", 14), text_color="#888").pack(pady=16)


    def show_search_rooms(self):
        self.clear_content()
        self.show_topbar(title="Rechercher Salles (Avancé)")
        
        scroll_frame = ctk.CTkScrollableFrame(self.content, fg_color=PRIMARY_COLOR)
        scroll_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Search Form
        form_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        form_frame.pack(fill="x", padx=24, pady=16)
        ctk.CTkLabel(form_frame, text="Critères de Recherche", font=("Arial", 20, "bold"), text_color=SECONDARY_COLOR).pack(anchor="w", padx=24, pady=(16, 8))
        
        # Grid layout
        fields_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        fields_frame.pack(fill="x", padx=24, pady=8)
        
        # Row 1: Jour / Créneau
        ctk.CTkLabel(fields_frame, text="Jour:", font=("Arial", 14, "bold"), text_color="#333").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        jour_var = ctk.StringVar(value="lundi")
        ctk.CTkOptionMenu(fields_frame, variable=jour_var, values=["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"], width=160).grid(row=0, column=1, padx=8, pady=8)
        
        ctk.CTkLabel(fields_frame, text="Créneau:", font=("Arial", 14, "bold"), text_color="#333").grid(row=0, column=2, padx=8, pady=8, sticky="w")
        creneau_var = ctk.StringVar(value="08:00-10:00")
        ctk.CTkOptionMenu(fields_frame, variable=creneau_var, values=["08:00-10:00", "10:00-12:00", "12:00-14:00", "14:00-16:00", "16:00-18:00"], width=160).grid(row=0, column=3, padx=8, pady=8)
        
        # Row 2: Capacité / Type
        ctk.CTkLabel(fields_frame, text="Capacité Min:", font=("Arial", 14, "bold"), text_color="#333").grid(row=1, column=0, padx=8, pady=8, sticky="w")
        cap_var = ctk.StringVar(value="0")
        ctk.CTkEntry(fields_frame, textvariable=cap_var, width=160).grid(row=1, column=1, padx=8, pady=8)
        
        ctk.CTkLabel(fields_frame, text="Type Salle:", font=("Arial", 14, "bold"), text_color="#333").grid(row=1, column=2, padx=8, pady=8, sticky="w")
        type_var = ctk.StringVar(value="Tous")
        # Match types present in database (Case Sensitive in current DB logic, usually "Amphi")
        ctk.CTkOptionMenu(fields_frame, variable=type_var, values=["Tous", "Amphi", "Labo", "Salle"], width=160).grid(row=1, column=3, padx=8, pady=8)
        
        # Results Section
        results_frame = ctk.CTkFrame(scroll_frame, fg_color=ACCENT_COLOR, corner_radius=12)
        results_label = ctk.CTkLabel(results_frame, text="Résultats Disponibles", font=("Arial", 20, "bold"), text_color=SECONDARY_COLOR)
        
        results_container = ctk.CTkFrame(results_frame, fg_color="transparent")

        def search_salles():
            # Show results area only after search
            results_frame.pack(fill="x", padx=24, pady=16)
            results_label.pack(anchor="w", padx=24, pady=(16, 8))
            results_container.pack(fill="x", padx=16, pady=8)
            
            # Clear previous
            for widget in results_container.winfo_children():
                widget.destroy()
            
            # Parse inputs
            jour = jour_var.get()
            creneau = creneau_var.get()
            try:
                debut, fin = creneau.split("-")
                debut = debut.strip()
                fin = fin.strip()
            except:
                debut, fin = "08:00", "10:00"
            
            try:
                capacite = int(cap_var.get())
            except ValueError:
                capacite = 0
            
            selected_type = type_var.get()
            type_salle = selected_type if selected_type != "Tous" else None
            
            # Call Controller
            salles_libres = self.controller.chercher_salle_disponible(self.prof_id, jour, debut, fin, capacite, type_salle)
            
            # Load Equipments Name Map
            equip_map = {e['id']: e['nom'] for e in self.db.equipements.read_all()}

            if salles_libres:
                ctk.CTkLabel(results_container, text=f"{len(salles_libres)} salles trouvées", text_color="green", font=("Arial", 12, "bold")).pack(anchor="w", padx=16)
                
                # Headers
                header = ctk.CTkFrame(results_container, fg_color="#e0e0e0", corner_radius=5)
                header.pack(fill="x", pady=2)
                ctk.CTkLabel(header, text="Nom", font=("Arial", 12, "bold"), width=150, anchor="w").pack(side="left", padx=10)
                ctk.CTkLabel(header, text="Type", font=("Arial", 12, "bold"), width=100, anchor="w").pack(side="left", padx=10)
                ctk.CTkLabel(header, text="Capacité", font=("Arial", 12, "bold"), width=100, anchor="w").pack(side="left", padx=10)
                ctk.CTkLabel(header, text="Équipements", font=("Arial", 12, "bold"), width=150, anchor="w").pack(side="left", padx=10)
                
                for salle in salles_libres:
                    row = ctk.CTkFrame(results_container, fg_color="#f5f5f5", corner_radius=5)
                    row.pack(fill="x", pady=2)
                    ctk.CTkLabel(row, text=salle.get('nom', 'N/A'), font=("Arial", 12), width=150, anchor="w").pack(side="left", padx=10)
                    ctk.CTkLabel(row, text=salle.get('type', 'N/A'), font=("Arial", 12), width=100, anchor="w").pack(side="left", padx=10)
                    ctk.CTkLabel(row, text=str(salle.get('capacite', 'N/A')), font=("Arial", 12), width=100, anchor="w").pack(side="left", padx=10)
                    
                    # Formatting Equipments
                    equip_ids = salle.get('equipements', [])
                    equip_names = [equip_map.get(eid, str(eid)) for eid in equip_ids]
                    equips_str = ", ".join(equip_names)
                    if len(equips_str) > 30: equips_str = equips_str[:27] + "..."
                    
                    ctk.CTkLabel(row, text=equips_str, font=("Arial", 10), width=150, anchor="w", text_color="#666").pack(side="left", padx=10)
                    
            else:
                ctk.CTkLabel(results_container, text="❌ Aucune salle ne correspond à vos critères.", font=("Arial", 14), text_color="#d32f2f").pack(pady=16)

        # Search Button
        ctk.CTkButton(
            form_frame,
            text="🔍 Rechercher Disponibilité",
            font=("Arial", 16, "bold"),
            fg_color=SECONDARY_COLOR,
            hover_color="#0055a4",
            height=45,
            command=search_salles
        ).pack(pady=(10, 16))
        
        # Initial call if needed? No, let user search.



if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    root = ctk.CTk()
    root.title("Dashboard Professeur")
    root.geometry("1400x900")
    # Test with a mock professor user
    test_user = {"id": 2, "username": "prof_aziz", "role": "professor"}
    ProfDashboardPage(root, test_user)
    root.mainloop()
