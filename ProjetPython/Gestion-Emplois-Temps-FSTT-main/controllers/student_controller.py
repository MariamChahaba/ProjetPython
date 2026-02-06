from data.manage_db import DatabaseManager


class StudentController:
    
    def __init__(self):
        self.db = DatabaseManager()
    
    # Verifications
    
    def verifier_utilisateur(self, user_id):
        """Verifie si un utilisateur existe"""
        user = self.db.users.read(user_id)
        if user:
            return True
        return False
    
    def verifier_role(self, user_id, role_attendu):
        """Verifie si un utilisateur a le role attendu"""
        user = self.db.users.read(user_id)
        if user and user.get('role') == role_attendu:
            return True
        return False
    
    def est_etudiant(self, user_id):
        """Verifie si l'utilisateur est etudiant"""
        return self.verifier_role(user_id, 'student')
    
    def get_student_info(self, student_id):
        """Recupere les informations de l'etudiant"""
        if not self.est_etudiant(student_id):
            return None
        return self.db.users.read(student_id)
    
    # Consultation de l'emploi du temps
    
    def voir_mon_emploi_du_temps(self, student_id):
        """Voir son propre emploi du temps (base sur le groupe)"""
        if not self.est_etudiant(student_id):
            print("Erreur: Seul un etudiant peut voir son emploi du temps")
            return {}
        
        # Recuperer l'etudiant pour obtenir son groupe
        student = self.db.users.read(student_id)
        if not student:
            print("Erreur: Etudiant non trouve")
            return {}
        
        groupe_id = student.get('groupe_id')
        if not groupe_id:
            print("Erreur: L'etudiant n'est assigne a aucun groupe")
            return {}
        
        return self.db.emplois.get_emploi_groupe(groupe_id)
    
    def voir_emploi_du_temps_jour(self, student_id, jour):
        """Voir l'emploi du temps d'un jour specifique"""
        if not self.est_etudiant(student_id):
            print("Erreur: Seul un etudiant peut voir son emploi du temps")
            return []
        
        emploi = self.voir_mon_emploi_du_temps(student_id)
        jour_lower = jour.lower()
        
        if jour_lower in emploi:
            return emploi[jour_lower]
        
        print("Erreur: Jour invalide. Utilisez: lundi, mardi, mercredi, jeudi, vendredi, samedi")
        return []
    
    def voir_prochaine_seance(self, student_id, jour, heure_actuelle):
        """Voir la prochaine seance du jour"""
        if not self.est_etudiant(student_id):
            print("Erreur: Seul un etudiant peut voir ses seances")
            return None
        
        seances_jour = self.voir_emploi_du_temps_jour(student_id, jour)
        
        for seance in seances_jour:
            debut = seance.get('debut', '')
            if debut > heure_actuelle:
                return seance
        
        return None
    
    # Consultation des informations de groupe
    
    def voir_mon_groupe(self, student_id):
        """Voir les informations de son groupe"""
        if not self.est_etudiant(student_id):
            print("Erreur: Seul un etudiant peut voir son groupe")
            return None
        
        student = self.db.users.read(student_id)
        if not student:
            print("Erreur: Etudiant non trouve")
            return None
        
        groupe_id = student.get('groupe_id')
        if not groupe_id:
            print("Erreur: L'etudiant n'est assigne a aucun groupe")
            return None
        
        groupe = self.db.groupes.read(groupe_id)
        if not groupe:
            print("Erreur: Groupe non trouve")
            return None
        
        return groupe
    
    def voir_ma_filiere(self, student_id):
        """Voir les informations de sa filiere"""
        if not self.est_etudiant(student_id):
            print("Erreur: Seul un etudiant peut voir sa filiere")
            return None
        
        groupe = self.voir_mon_groupe(student_id)
        if not groupe:
            return None
        
        filiere_id = groupe.get('filiere_id')
        if not filiere_id:
            print("Erreur: Le groupe n'a pas de filiere associee")
            return None
        
        filiere = self.db.filieres.read(filiere_id)
        if not filiere:
            print("Erreur: Filiere non trouvee")
            return None
        
        return filiere
    
    def voir_mes_camarades(self, student_id):
        """Voir les autres etudiants du meme groupe"""
        if not self.est_etudiant(student_id):
            print("Erreur: Seul un etudiant peut voir ses camarades")
            return []
        
        student = self.db.users.read(student_id)
        if not student:
            print("Erreur: Etudiant non trouve")
            return []
        
        groupe_id = student.get('groupe_id')
        if not groupe_id:
            print("Erreur: L'etudiant n'est assigne a aucun groupe")
            return []
        
        # Recuperer tous les etudiants du groupe
        camarades = self.db.users.get_students_by_groupe(groupe_id)
        
        # Exclure l'etudiant lui-meme
        result = []
        for camarade in camarades:
            if camarade.get('id') != student_id:
                result.append(camarade)
        
        return result
    
    # Recherche de salles libres
    
    def chercher_salles_libres(self, student_id, jour, debut, fin, capacite_min=0, type_salle=None):
        """Chercher des salles libres pour un creneau donne"""
        if not self.est_etudiant(student_id):
            print("Erreur: Seul un etudiant peut rechercher des salles")
            return []
        
        # Valider les heures
        if not self.db.emplois.check_working_hours(debut, fin):
            return []
        
        # Valider le jour
        jours_valides = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"]
        if jour.lower() not in jours_valides:
            print("Erreur: Jour invalide. Utilisez: lundi, mardi, mercredi, jeudi, vendredi, samedi")
            return []
        
        return self.db.emplois.find_salle_vacante(
            jour=jour.lower(),
            debut=debut,
            fin=fin,
            capacite_min=capacite_min,
            type_salle=type_salle
        )
    
    def chercher_salles_libres_maintenant(self, student_id, jour, heure_debut, duree_heures=2):
        """Chercher des salles libres a partir d'une heure donnee pour une duree"""
        if not self.est_etudiant(student_id):
            print("Erreur: Seul un etudiant peut rechercher des salles")
            return []
        
        # Calculer l'heure de fin
        h_debut = int(heure_debut.split(':')[0])
        m_debut = heure_debut.split(':')[1] if ':' in heure_debut else '00'
        
        h_fin = h_debut + duree_heures
        if h_fin > 18:
            h_fin = 18
        
        heure_fin = str(h_fin).zfill(2) + ':' + m_debut
        
        return self.chercher_salles_libres(student_id, jour, heure_debut, heure_fin)
    
    # Consultation des cours
    
    def voir_mes_cours(self, student_id):
        """Voir les cours de son groupe"""
        if not self.est_etudiant(student_id):
            print("Erreur: Seul un etudiant peut voir ses cours")
            return []
        
        student = self.db.users.read(student_id)
        if not student:
            print("Erreur: Etudiant non trouve")
            return []
        
        groupe_id = student.get('groupe_id')
        if not groupe_id:
            print("Erreur: L'etudiant n'est assigne a aucun groupe")
            return []
        
        return self.db.cours.get_courses_for_groupe(groupe_id)
    
    def voir_details_seance(self, student_id, seance_id):
        """Voir les details complets d'une seance (cours, prof, salle)"""
        if not self.est_etudiant(student_id):
            print("Erreur: Seul un etudiant peut voir les details d'une seance")
            return None
        
        # Verifier que l'etudiant fait partie du groupe de cette seance
        student = self.db.users.read(student_id)
        if not student:
            return None
        
        seance = self.db.emplois.read(seance_id)
        if not seance:
            print("Erreur: Seance non trouvee")
            return None
        
        if seance.get('groupe_id') != student.get('groupe_id'):
            print("Erreur: Cette seance ne fait pas partie de votre emploi du temps")
            return None
        
        # Enrichir les informations
        details = dict(seance)
        
        # Ajouter les informations du cours
        cours = self.db.cours.read(seance.get('cours_id'))
        if cours:
            details['cours_nom'] = cours.get('nom', '')
            details['cours_domaine'] = cours.get('domaine', '')
        
        # Ajouter les informations du professeur
        prof = self.db.users.read(seance.get('prof_id'))
        if prof:
            details['prof_nom'] = prof.get('username', '')
            details['prof_email'] = prof.get('email', '')
        
        # Ajouter les informations de la salle
        salle = self.db.salles.read(seance.get('salle_id'))
        if salle:
            details['salle_nom'] = salle.get('nom', '')
            details['salle_type'] = salle.get('type', '')
            details['salle_capacite'] = salle.get('capacite', 0)
        
        return details
    
    def voir_mes_professeurs(self, student_id):
        """Voir la liste des professeurs qui enseignent a mon groupe"""
        if not self.est_etudiant(student_id):
            print("Erreur: Seul un etudiant peut voir ses professeurs")
            return []
        
        student = self.db.users.read(student_id)
        if not student:
            return []
        
        groupe_id = student.get('groupe_id')
        if not groupe_id:
            return []
        
        # Recuperer toutes les seances du groupe
        seances = self.db.emplois.find_by_groupe(groupe_id)
        
        # Extraire les IDs uniques des professeurs
        prof_ids = set()
        for seance in seances:
            prof_id = seance.get('prof_id')
            if prof_id:
                prof_ids.add(prof_id)
        
        # Recuperer les informations des professeurs
        professeurs = []
        for prof_id in prof_ids:
            prof = self.db.users.read(prof_id)
            if prof:
                professeurs.append(prof)
        
        return professeurs
    
    # Statistiques personnelles
    
    def compter_heures_semaine(self, student_id):
        """Compter le nombre d'heures de cours par semaine"""
        if not self.est_etudiant(student_id):
            print("Erreur: Seul un etudiant peut voir ses statistiques")
            return 0
        
        emploi = self.voir_mon_emploi_du_temps(student_id)
        total_heures = 0
        
        for jour, seances in emploi.items():
            for seance in seances:
                debut = seance.get('debut', '08:00')
                fin = seance.get('fin', '08:00')
                
                h_debut = int(debut.split(':')[0])
                h_fin = int(fin.split(':')[0])
                
                total_heures += (h_fin - h_debut)
        
        return total_heures
    
    def voir_resume_semaine(self, student_id):
        """Voir un resume de l'emploi du temps de la semaine"""
        if not self.est_etudiant(student_id):
            print("Erreur: Seul un etudiant peut voir son resume")
            return None
        
        emploi = self.voir_mon_emploi_du_temps(student_id)
        groupe = self.voir_mon_groupe(student_id)
        filiere = self.voir_ma_filiere(student_id)
        
        resume = {
            'groupe': groupe.get('nom', '') if groupe else '',
            'filiere': filiere.get('nom', '') if filiere else '',
            'total_heures': self.compter_heures_semaine(student_id),
            'jours': {}
        }
        
        for jour, seances in emploi.items():
            if seances:
                resume['jours'][jour] = {
                    'nb_seances': len(seances),
                    'premiere_heure': seances[0].get('debut', '') if seances else '',
                    'derniere_heure': seances[-1].get('fin', '') if seances else ''
                }
        
        return resume
