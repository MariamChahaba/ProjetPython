# Fichier: data/manage_db.py
import json
import os
from datetime import datetime


from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
REPORTLAB_AVAILABLE = True



class BaseTable:
    
    table_name = ""  
    
    def __init__(self, db_folder="database"):
        self.db_folder = os.path.join(os.path.dirname(__file__), db_folder)
        self.file_path = os.path.join(self.db_folder, self.table_name + ".json")
    
    # File Operations
    
    def _load(self):
        if not os.path.exists(self.file_path):
            return []
        
        file = open(self.file_path, 'r', encoding='utf-8')
        content = file.read()
        file.close()
        
        if content == "":
            return []
        
        data = json.loads(content)
        return data
    
    def _save(self, data):
        file = open(self.file_path, 'w', encoding='utf-8')
        file.write(json.dumps(data, indent=4, ensure_ascii=False))
        file.close()
    
    def _generate_id(self):
        data = self._load()
        if len(data) == 0:
            return 1
        
        max_id = 0
        for record in data:
            current_id = record.get('id', 0)
            if current_id > max_id:
                max_id = current_id
        
        return max_id + 1
    
    # CRUD Operations
    
    def create(self, record):
        data = self._load()
        
        # Auto-generate ID if not provided
        if 'id' not in record:
            record['id'] = self._generate_id()
        
        # Check for duplicate ID
        for r in data:
            if r['id'] == record['id']:
                print("Erreur: Un enregistrement avec l'ID " + str(record['id']) + " existe deja")
                return None
        
        data.append(record)
        self._save(data)
        print("Enregistrement cree avec ID: " + str(record['id']))
        return record
    
    def read(self, record_id):
        data = self._load()
        for record in data:
            if record.get('id') == record_id:
                return record
        return None
    
    def read_all(self):
        return self._load()
    
    def update(self, record_id, updates):
        data = self._load()
        
        for i in range(len(data)):
            if data[i].get('id') == record_id:
                # No changing the ID
                if 'id' in updates:
                    del updates['id']
                
                # Update the record
                for key in updates:
                    data[i][key] = updates[key]
                
                self._save(data)
                return data[i]
        
        print("Erreur: Enregistrement avec ID " + str(record_id) + " non trouve")
        return None
    
    def delete(self, record_id):
        data = self._load()
        
        new_data = []
        found = False
        
        for r in data:
            if r.get('id') == record_id:
                found = True
            else:
                new_data.append(r)
        
        if found:
            self._save(new_data)
            return True
        
        print("Erreur: Enregistrement avec ID " + str(record_id) + " non trouve")
        return False
    
    # Search Operations
    
    def find(self, **criteria):
        data = self._load()
        results = []
        
        for record in data:
            match = True
            for key, value in criteria.items():
                if record.get(key) != value:
                    match = False
                    break
            if match:
                results.append(record)
        
        return results
    
    def find_one(self, **criteria):
        results = self.find(**criteria)
        if len(results) > 0:
            return results[0]
        return None
    
    # Export Operations
    
    def export_json(self, file_path):
        data = self._load()
        file = open(file_path, 'w', encoding='utf-8')
        file.write(json.dumps(data, indent=4, ensure_ascii=False))
        file.close()
        print("Export JSON termine: " + file_path)
        return file_path

    def export_pdf(self, file_path, title=None):
        """Export table data as a PDF file"""
        if not REPORTLAB_AVAILABLE:
            print("Erreur: La bibliotheque 'reportlab' n'est pas installee.")
            print("Installez-la avec: pip install reportlab")
            return None
        
        data = self._load()
        
        if len(data) == 0:
            print("Erreur: Aucune donnee a exporter")
            return None
        
        # Create PDF document
        doc = SimpleDocTemplate(
            file_path,
            pagesize=landscape(A4),
            rightMargin=1*cm,
            leftMargin=1*cm,
            topMargin=1*cm,
            bottomMargin=1*cm
        )
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Title
        if title is None:
            title = "Export: " + self.table_name.capitalize()
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=20,
            alignment=1  # Center
        )
        elements.append(Paragraph(title, title_style))
        
        # Date
        date_str = "Genere le: " + datetime.now().strftime("%d/%m/%Y %H:%M")
        elements.append(Paragraph(date_str, styles['Normal']))
        elements.append(Spacer(1, 20))
        
        # Get all unique keys from data
        all_keys = set()
        for record in data:
            all_keys.update(record.keys())
        
        # Sort keys with 'id' first
        headers = sorted(list(all_keys))
        if 'id' in headers:
            headers.remove('id')
            headers = ['id'] + headers
        
        # Create table data
        table_data = [headers]  # Header row
        
        for record in data:
            row = []
            for key in headers:
                value = record.get(key, '')
                # Convert lists/dicts to string representation
                if isinstance(value, (list, dict)):
                    value = str(value)
                # Truncate long values
                if isinstance(value, str) and len(value) > 50:
                    value = value[:47] + "..."
                row.append(str(value))
            table_data.append(row)
        
        # Create table
        table = Table(table_data, repeatRows=1)
        
        # Style the table
        table_style = TableStyle([
            # Header style
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            
            # Data rows style
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            
            # Alternating row colors
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#E9EDF4')]),
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ])
        table.setStyle(table_style)
        
        elements.append(table)
        
        # Add record count at the bottom
        elements.append(Spacer(1, 20))
        count_text = "Total: " + str(len(data)) + " enregistrement(s)"
        elements.append(Paragraph(count_text, styles['Normal']))
        
        # Build PDF
        doc.build(elements)
        print("Export PDF termine: " + file_path)
        return file_path

    
    def count(self):
        data = self._load()
        return len(data)
    
    def clear(self):
        data = self._load()
        count = len(data)
        self._save([])
        print("Table " + self.table_name + " videe: " + str(count) + " enregistrements supprimes")
        return count

# TABLE CLASSES

class UsersTable(BaseTable):
    
    table_name = "users"
    
    def find_by_role(self, role):
        return self.find(role=role)
    
    def find_by_username(self, username):
        return self.find_one(username=username)
    
    def find_by_email(self, email):
        return self.find_one(email=email)
    
    def get_professors(self):
        return self.find_by_role("professor")
    
    def get_students(self):
        return self.find_by_role("student")
    
    def get_admins(self):
        return self.find_by_role("admin")
    
    def get_students_by_groupe(self, groupe_id):
        return self.find(role="student", groupe_id=groupe_id)


class GroupesTable(BaseTable):
    
    table_name = "groupes"
    
    def find_by_filiere(self, filiere_id):
        return self.find(filiere_id=filiere_id)
    
    def find_by_name(self, nom):
        return self.find_one(nom=nom)


class FilieresTable(BaseTable):
    
    table_name = "filieres"
    
    def find_by_name(self, nom):
        return self.find_one(nom=nom)
    
    def get_profs(self, filiere_id):
        filiere = self.read(filiere_id)
        if filiere:
            return filiere.get('profs', [])
        return []


class CoursTable(BaseTable):
    
    table_name = "cours"
    
    def find_by_domaine(self, domaine):
        return self.find(domaine=domaine)
    
    def find_by_name(self, nom):
        return self.find_one(nom=nom)
    
    def get_courses_for_prof(self, prof_id):
        data = self._load()
        results = []
        for cours in data:
            profs_list = cours.get('profs', [])
            if prof_id in profs_list:
                results.append(cours)
        return results
    
    def get_courses_for_groupe(self, groupe_id):
        data = self._load()
        results = []
        for cours in data:
            groupes_list = cours.get('groupes', [])
            if groupe_id in groupes_list:
                results.append(cours)
        return results


class SallesTable(BaseTable):
    
    table_name = "salles"
    
    def find_by_type(self, room_type):
        return self.find(type=room_type)
    
    def find_by_name(self, nom):
        return self.find_one(nom=nom)
    
    def find_by_min_capacity(self, min_capacity):
        data = self._load()
        results = []
        for room in data:
            capacity = room.get('capacite', 0)
            if capacity >= min_capacity:
                results.append(room)
        return results


class EquipementsTable(BaseTable):
    
    table_name = "equipements"
    
    def find_by_etat(self, etat):
        return self.find(etat=etat)
    
    def find_by_name(self, nom):
        return self.find_one(nom=nom)
    
    def get_available(self):
        return self.find_by_etat("disponible")
    
    def set_etat(self, equipement_id, etat):
        return self.update(equipement_id, {'etat': etat})


class IndisponibilitesTable(BaseTable):
    
    table_name = "indisponibilites"
    
    def find_by_prof(self, prof_id):
        return self.find(prof_id=prof_id)
    
    def find_by_jour(self, jour):
        return self.find(jour=jour)
    
    def is_prof_available(self, prof_id, jour, debut, fin):
        indispos = self.find(prof_id=prof_id, jour=jour)
        
        for indispo in indispos:
            i_debut = indispo.get('debut', '')
            i_fin = indispo.get('fin', '')
            
            # Check overlap
            if not (fin <= i_debut or debut >= i_fin):
                return False
        
        return True
    
    def get_indispos_semaine(self, prof_id):
        indispos = self.find_by_prof(prof_id)
        jours = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"]
        
        result = {}
        for j in jours:
            result[j] = []
        
        for i in indispos:
            jour = i.get('jour', '').lower()
            if jour in result:
                result[jour].append(i)
        
        return result


class EmploisTable(BaseTable):
    
    table_name = "emplois"
    
    def is_valid_time(self, time_str):
        if not time_str:
            return False
        
        parts = time_str.split(":")
        if len(parts) < 1:
            return False
        
        hour = int(parts[0])
        return hour >= 8 and hour <= 20
    
    def check_working_hours(self, debut, fin):
        if not self.is_valid_time(debut):
            print("Erreur: Heure de debut (" + debut + ") en dehors des heures de travail (08:00-20:00)")
            return False
        
        if not self.is_valid_time(fin):
            print("Erreur: Heure de fin (" + fin + ") en dehors des heures de travail (08:00-20:00)")
            return False
        
        if debut >= fin:
            print("Erreur: L'heure de debut (" + debut + ") doit etre avant l'heure de fin (" + fin + ")")
            return False
        
        return True
    
    def check_conflict_salle(self, salle_id, jour, debut, fin, exclude_id=None):
        schedules = self.find(salle_id=salle_id, jour=jour)
        
        for s in schedules:
            # Skip the record we're updating
            if exclude_id and s.get('id') == exclude_id:
                continue
            
            s_debut = s.get('debut', '')
            s_fin = s.get('fin', '')
            
            # Check if times overlap
            # Two slots overlap if NOT (fin <= s_debut OR debut >= s_fin)
            if not (fin <= s_debut or debut >= s_fin):
                return True
        
        return False
    
    def check_conflict_prof(self, prof_id, jour, debut, fin, exclude_id=None):
        schedules = self.find(prof_id=prof_id, jour=jour)
        
        for s in schedules:
            if exclude_id and s.get('id') == exclude_id:
                continue
            
            s_debut = s.get('debut', '')
            s_fin = s.get('fin', '')
            
            if not (fin <= s_debut or debut >= s_fin):
                return True
        
        return False
    
    def check_conflict_groupe(self, groupe_id, jour, debut, fin, exclude_id=None):
        schedules = self.find(groupe_id=groupe_id, jour=jour)
        
        for s in schedules:
            if exclude_id and s.get('id') == exclude_id:
                continue
            
            s_debut = s.get('debut', '')
            s_fin = s.get('fin', '')
            
            if not (fin <= s_debut or debut >= s_fin):
                return True
        
        return False
    
    def create(self, record):
        # Get required fields
        salle_id = record.get('salle_id')
        prof_id = record.get('prof_id')
        groupe_id = record.get('groupe_id')
        jour = record.get('jour')
        debut = record.get('debut')
        fin = record.get('fin')
        
        # Validate required fields
        if not salle_id or not prof_id or not groupe_id or not jour or not debut or not fin:
            print("Erreur: Champs manquants (salle_id, prof_id, groupe_id, jour, debut, fin)")
            return None
        
        # Check working hours
        if not self.check_working_hours(debut, fin):
            return None
        
        # Check for room conflict
        if self.check_conflict_salle(salle_id, jour, debut, fin):
            print("Conflit: La salle est deja reservee pour ce creneau (" + jour + " " + debut + "-" + fin + ")")
            return None
        
        # Check for professor conflict
        if self.check_conflict_prof(prof_id, jour, debut, fin):
            print("Conflit: Le professeur a deja un cours pour ce creneau (" + jour + " " + debut + "-" + fin + ")")
            return None
        
        # Check for group conflict
        if self.check_conflict_groupe(groupe_id, jour, debut, fin):
            print("Conflit: Le groupe a deja un cours pour ce creneau (" + jour + " " + debut + "-" + fin + ")")
            return None
        
        # No conflicts, create the record using parent method
        data = self._load()
        
        if 'id' not in record:
            record['id'] = self._generate_id()
        
        data.append(record)
        self._save(data)
        return record
    
    def update(self, record_id, updates):
        # Get current record
        current = self.read(record_id)
        if not current:
            print("Erreur: Enregistrement non trouve (ID: " + str(record_id) + ")")
            return None
        
        # Merge current values with updates
        salle_id = updates.get('salle_id', current.get('salle_id'))
        prof_id = updates.get('prof_id', current.get('prof_id'))
        groupe_id = updates.get('groupe_id', current.get('groupe_id'))
        jour = updates.get('jour', current.get('jour'))
        debut = updates.get('debut', current.get('debut'))
        fin = updates.get('fin', current.get('fin'))
        
        # Check working hours
        if not self.check_working_hours(debut, fin):
            return None
        
        # Check for room conflict (exclude current record)
        if self.check_conflict_salle(salle_id, jour, debut, fin, exclude_id=record_id):
            print("Conflit: La salle est deja reservee pour ce creneau (" + jour + " " + debut + "-" + fin + ")")
            return None
        
        # Check for professor conflict
        if self.check_conflict_prof(prof_id, jour, debut, fin, exclude_id=record_id):
            print("Conflit: Le professeur a deja un cours pour ce creneau (" + jour + " " + debut + "-" + fin + ")")
            return None
        
        # Check for group conflict
        if self.check_conflict_groupe(groupe_id, jour, debut, fin, exclude_id=record_id):
            print("Conflit: Le groupe a deja un cours pour ce creneau (" + jour + " " + debut + "-" + fin + ")")
            return None
        
        # No conflicts, update the record
        data = self._load()
        
        for i in range(len(data)):
            if data[i].get('id') == record_id:
                if 'id' in updates:
                    del updates['id']
                
                for key in updates:
                    data[i][key] = updates[key]
                
                self._save(data)
                return data[i]
        
        return None
    
    def find_by_jour(self, jour):
        return self.find(jour=jour)
    
    def find_by_groupe(self, groupe_id):
        return self.find(groupe_id=groupe_id)
    
    def find_by_prof(self, prof_id):
        return self.find(prof_id=prof_id)
    
    def find_by_salle(self, salle_id):
        return self.find(salle_id=salle_id)
    
    def find_by_cours(self, cours_id):
        return self.find(cours_id=cours_id)
    
    def get_emploi_groupe(self, groupe_id):
        schedules = self.find_by_groupe(groupe_id)
        jours = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"]
        
        emploi = {}
        for j in jours:
            emploi[j] = []
        
        for s in schedules:
            jour = s.get('jour', '').lower()
            if jour in emploi:
                emploi[jour].append(s)
        
        # Sort by start time
        for j in emploi:
            emploi[j].sort(key=lambda x: x.get('debut', ''))
        
        return emploi
    
    def get_emploi_prof(self, prof_id):
        schedules = self.find_by_prof(prof_id)
        jours = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"]
        
        emploi = {}
        for j in jours:
            emploi[j] = []
        
        for s in schedules:
            jour = s.get('jour', '').lower()
            if jour in emploi:
                emploi[jour].append(s)
        
        # Sort by start time
        for j in emploi:
            emploi[j].sort(key=lambda x: x.get('debut', ''))
        
        return emploi
    
    def find_salle_vacante(self, jour, debut, fin, capacite_min=0, type_salle=None, equipement=None):
        # Import salles table to get room list
        salles_table = SallesTable()
        all_salles = salles_table.read_all()
        
        results = []
        
        for salle in all_salles:
            salle_id = salle.get('id')
            
            # Check capacity
            if salle.get('capacite', 0) < capacite_min:
                continue
            
            # Check room type
            if type_salle and salle.get('type') != type_salle:
                continue
            
            # Check if room is free at this time
            if self.check_conflict_salle(salle_id, jour, debut, fin):
                continue
            
            # Check equipment if specified
            if equipement:
                equip_list = salle.get('equipements', [])
                if equipement not in equip_list:
                    continue
            
            results.append(salle)
        
        return results
    
    def get_occupation_salle(self, salle_id):
        schedules = self.find_by_salle(salle_id)
        jours = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"]
        
        # Calculate total hours per day (08:00-18:00 = 10 hours)
        heures_totales = 10 * 6  # 60 hours per week
        
        heures_occupees = 0
        for s in schedules:
            debut = s.get('debut', '08:00')
            fin = s.get('fin', '08:00')
            
            # Parse hours
            h_debut = int(debut.split(':')[0])
            h_fin = int(fin.split(':')[0])
            
            heures_occupees = heures_occupees + (h_fin - h_debut)
        
        taux = 0
        if heures_totales > 0:
            taux = round((heures_occupees / heures_totales) * 100, 2)
        
        return {
            "salle_id": salle_id,
            "heures_occupees": heures_occupees,
            "heures_totales": heures_totales,
            "taux_occupation": taux
        }
    
    def get_stats_occupation(self):
        salles_table = SallesTable()
        all_salles = salles_table.read_all()
        
        stats = []
        for salle in all_salles:
            stat = self.get_occupation_salle(salle.get('id'))
            stat['nom'] = salle.get('nom', '')
            stats.append(stat)
        
        # Sort by occupation rate (descending)
        stats.sort(key=lambda x: x.get('taux_occupation', 0), reverse=True)
        
        return stats
    
    def get_creneaux_surcharges(self):
        data = self._load()
        creneaux = {}
        
        for s in data:
            jour = s.get('jour', '')
            debut = s.get('debut', '')
            fin = s.get('fin', '')
            
            key = jour + " " + debut + "-" + fin
            if key in creneaux:
                creneaux[key] = creneaux[key] + 1
            else:
                creneaux[key] = 1
        
        # Convert to list and sort
        result = []
        for key, count in creneaux.items():
            result.append({"creneau": key, "nb_seances": count})
        
        result.sort(key=lambda x: x.get('nb_seances', 0), reverse=True)
        
        return result


class ReservationsTable(BaseTable):
    
    table_name = "reservations"
    
    def find_by_status(self, status):
        return self.find(status=status)
    
    def find_by_user(self, user_id):
        return self.find(user_id=user_id)
    
    def find_by_salle(self, salle_id):
        return self.find(salle_id=salle_id)
    
    def get_pending(self):
        return self.find_by_status("en_attente")
    
    def get_approved(self):
        return self.find_by_status("approuve")
    
    def approve(self, reservation_id):
        return self.update(reservation_id, {'status': 'approuve'})
    
    def refuse(self, reservation_id):
        return self.update(reservation_id, {'status': 'refuse'})


# DATABASE MANAGER

class DatabaseManager:
    
    def __init__(self, db_folder="database"):
        self.users = UsersTable(db_folder)
        self.groupes = GroupesTable(db_folder)
        self.filieres = FilieresTable(db_folder)
        self.cours = CoursTable(db_folder)
        self.salles = SallesTable(db_folder)
        self.equipements = EquipementsTable(db_folder)
        self.emplois = EmploisTable(db_folder)
        self.reservations = ReservationsTable(db_folder)
        self.indisponibilites = IndisponibilitesTable(db_folder)
    
    def get_stats(self):
        stats = {
            "users": self.users.count(),
            "groupes": self.groupes.count(),
            "filieres": self.filieres.count(),
            "cours": self.cours.count(),
            "salles": self.salles.count(),
            "equipements": self.equipements.count(),
            "emplois": self.emplois.count(),
            "reservations": self.reservations.count(),
            "indisponibilites": self.indisponibilites.count(),
        }
        return stats


# USAGE EXAMPLE

if __name__ == "__main__":
    # Initialize database manager
    db = DatabaseManager()
    
    # Print stats
    print("=== Database Stats ===")
    stats = db.get_stats()
    for table, count in stats.items():
        print("  " + table + ": " + str(count) + " records")
    
    # Example: Create a user
    print("\n=== Create User ===")
    new_user = db.users.create({
        "username": "prof_dupont",
        "email": "dupont@univ.fr",
        "role": "professor"
    })
    if new_user:
        print("User created with ID: " + str(new_user['id']))
    
    # Example: Get all professors
    print("\n=== Professors ===")
    professors = db.users.get_professors()
    for prof in professors:
        print("  - " + prof.get('username', 'Unknown'))
    
    # Example: Create a room
    print("\n=== Create Room ===")
    new_salle = db.salles.create({
        "nom": "Salle A101",
        "type": "salle",
        "capacite": 30
    })
    if new_salle:
        print("Room created: " + new_salle['nom'])
    
    # Example: Create a schedule entry
    print("\n=== Create Schedule ===")
    new_emploi = db.emplois.create({
        "salle_id": 1,
        "prof_id": 1,
        "groupe_id": 1,
        "cours_id": 1,
        "jour": "lundi",
        "debut": "08:00",
        "fin": "10:00"
    })
    if new_emploi:
        print("Schedule created for lundi 08:00-10:00")
    
    # Example: Get schedule for group 1
    print("\n=== Schedule for Group 1 ===")
    emploi = db.emplois.get_emploi_groupe(1)
    for jour, seances in emploi.items():
        if len(seances) > 0:
            print("  " + jour.capitalize() + ":")
            for s in seances:
                print("    " + s.get('debut', '') + "-" + s.get('fin', ''))
    
    # Example: Find available rooms
    print("\n=== Available Rooms (Monday 10:00-12:00) ===")
    salles_libres = db.emplois.find_salle_vacante("lundi", "10:00", "12:00")
    for salle in salles_libres:
        print("  - " + salle.get('nom', ''))
    
    # Example: Create a reservation request
    print("\n=== Create Reservation ===")
    reservation = db.reservations.create({
        "user_id": 1,
        "salle_id": 1,
        "jour": "mardi",
        "debut": "14:00",
        "fin": "16:00",
        "status": "en_attente"
    })
    if reservation:
        print("Reservation created (pending)")
    
    # Example: Approve reservation
    print("\n=== Approve Reservation ===")
    db.reservations.approve(reservation['id'])
    print("Reservation approved")



