
from data.manage_db import DatabaseManager


class ProfController:
    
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
    
    def est_professeur(self, user_id):
        """Verifie si l'utilisateur est professeur"""
        return self.verifier_role(user_id, 'professor')
    
    # Consultation de l'emploi du temps
    
    def voir_mon_emploi_du_temps(self, prof_id):
        """Voir son propre emploi du temps"""
        if not self.est_professeur(prof_id):
            print("Erreur: Seul un professeur peut voir son emploi du temps")
            return {}
        
        return self.db.emplois.get_emploi_prof(prof_id)
    
    def voir_mes_cours(self, prof_id):
        """Voir les cours que j'enseigne"""
        if not self.est_professeur(prof_id):
            print("Erreur: Seul un professeur peut voir ses cours")
            return []
        
        return self.db.cours.get_courses_for_prof(prof_id)
    
    # Gestion des indisponibilites
    
    def declarer_indisponibilite(self, prof_id, jour, debut, fin, motif=""):
        """Declarer une indisponibilite"""
        if not self.est_professeur(prof_id):
            print("Erreur: Seul un professeur peut declarer une indisponibilite")
            return None
        
        donnees = {
            'prof_id': prof_id,
            'jour': jour,
            'debut': debut,
            'fin': fin,
            'motif': motif
        }
        
        return self.db.indisponibilites.create(donnees)
    
    def voir_mes_indisponibilites(self, prof_id):
        """Voir mes indisponibilites declarees"""
        if not self.est_professeur(prof_id):
            print("Erreur: Seul un professeur peut voir ses indisponibilites")
            return []
        
        return self.db.indisponibilites.find(prof_id=prof_id)
    
    def supprimer_indisponibilite(self, prof_id, indispo_id):
        """Supprimer une de mes indisponibilites"""
        if not self.est_professeur(prof_id):
            print("Erreur: Seul un professeur peut supprimer ses indisponibilites")
            return False
        
        # Verifier que l'indisponibilite m'appartient
        indispo = self.db.indisponibilites.read(indispo_id)
        if not indispo:
            print("Erreur: Indisponibilite non trouvee")
            return False
        
        if indispo.get('prof_id') != prof_id:
            print("Erreur: Vous ne pouvez supprimer que vos propres indisponibilites")
            return False
        
        return self.db.indisponibilites.delete(indispo_id)
    
    # Demande de reservation de salle
    
    def demander_reservation_salle(self, prof_id, salle_id, jour, debut, fin, motif=""):
        """Demander une reservation de salle"""
        if not self.est_professeur(prof_id):
            print("Erreur: Seul un professeur peut demander une reservation")
            return None
        
        # Verifier que la salle existe
        salle = self.db.salles.read(salle_id)
        if not salle:
            print("Erreur: Salle non trouvee")
            return None
        
        # Creer la demande de reservation
        donnees = {
            'user_id': prof_id,
            'salle_id': salle_id,
            'jour': jour,
            'debut': debut,
            'fin': fin,
            'motif': motif,
            'status': 'en_attente'
        }
        
        return self.db.reservations.create(donnees)
    
    def voir_mes_reservations(self, prof_id):
        """Voir mes demandes de reservation"""
        if not self.est_professeur(prof_id):
            print("Erreur: Seul un professeur peut voir ses reservations")
            return []
        
        return self.db.reservations.find_by_user(prof_id)
    
    def annuler_reservation(self, prof_id, reservation_id):
        """Annuler une de mes reservations en attente"""
        if not self.est_professeur(prof_id):
            print("Erreur: Seul un professeur peut annuler ses reservations")
            return False
        
        # Verifier que la reservation m'appartient
        reservation = self.db.reservations.read(reservation_id)
        if not reservation:
            print("Erreur: Reservation non trouvee")
            return False
        
        if reservation.get('user_id') != prof_id:
            print("Erreur: Vous ne pouvez annuler que vos propres reservations")
            return False
        
        if reservation.get('status') != 'en_attente':
            print("Erreur: Seules les reservations en attente peuvent etre annulees")
            return False
        
        return self.db.reservations.delete(reservation_id)
    
    # Recherche de salles
    
    def chercher_salle_disponible(self, prof_id, jour, debut, fin, capacite_min=0, type_salle=None):
        """Chercher une salle disponible"""
        if not self.est_professeur(prof_id):
            print("Erreur: Seul un professeur peut chercher des salles")
            return []
        
        return self.db.emplois.find_salle_vacante(jour, debut, fin, capacite_min, type_salle)
    
    def voir_salles_par_type(self, prof_id, type_salle):
        """Voir les salles d'un certain type"""
        if not self.est_professeur(prof_id):
            print("Erreur: Seul un professeur peut consulter les salles")
            return []
        
        return self.db.salles.find_by_type(type_salle)


if __name__ == "__main__":
    # Exemple d'utilisation du controleur prof
    prof_controller = ProfController()
    
    print("=== Test Prof Controller ===")
    print("")
    
    # Supposons que le prof a l'ID 2
    prof_id = 2
    
    # Test: voir emploi du temps
    print("Emploi du temps du prof (ID " + str(prof_id) + "):")
    emploi = prof_controller.voir_mon_emploi_du_temps(prof_id)
    for jour, seances in emploi.items():
        if len(seances) > 0:
            print("  " + jour.capitalize() + ":")
            for s in seances:
                print("    " + s.get('debut', '') + "-" + s.get('fin', ''))
