from data.manage_db import DatabaseManager
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from core.schedule_generator import ScheduleGenerator


class AdminController:
    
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
    
    def est_admin(self, user_id):
        """Verifie si l'utilisateur est admin"""
        return self.verifier_role(user_id, 'admin')
    
    # Gestion des utilisateurs
    
    def ajouter_utilisateur(self, admin_id, donnees_user):
        """Ajouter un nouvel utilisateur (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut ajouter des utilisateurs")
            return None
        
        # Verifier que le username n'existe pas deja
        existing = self.db.users.find_by_username(donnees_user.get('username', ''))
        if existing:
            print("Erreur: Ce nom d'utilisateur existe deja")
            return None
        
        return self.db.users.create(donnees_user)
    
    def modifier_utilisateur(self, admin_id, user_id, modifications):
        """Modifier un utilisateur (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut modifier des utilisateurs")
            return None
        
        return self.db.users.update(user_id, modifications)
    
    def supprimer_utilisateur(self, admin_id, user_id):
        """Supprimer un utilisateur (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut supprimer des utilisateurs")
            return False
        
        return self.db.users.delete(user_id)
    
    def lister_tous_utilisateurs(self, admin_id):
        """Lister tous les utilisateurs (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut voir tous les utilisateurs")
            return []
        
        return self.db.users.read_all()
    
    # Gestion des groupes et filieres
    
    def ajouter_groupe(self, admin_id, donnees_groupe):
        """Ajouter un nouveau groupe (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut ajouter des groupes")
            return None
        
        return self.db.groupes.create(donnees_groupe)
    
    def ajouter_filiere(self, admin_id, donnees_filiere):
        """Ajouter une nouvelle filiere (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut ajouter des filieres")
            return None
        
        return self.db.filieres.create(donnees_filiere)
    
    # Gestion des salles
    
    def ajouter_salle(self, admin_id, donnees_salle):
        """Ajouter une nouvelle salle (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut ajouter des salles")
            return None
        
        return self.db.salles.create(donnees_salle)
    
    def modifier_salle(self, admin_id, salle_id, modifications):
        """Modifier une salle (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut modifier des salles")
            return None
        
        return self.db.salles.update(salle_id, modifications)
    
    def supprimer_salle(self, admin_id, salle_id):
        """Supprimer une salle (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut supprimer des salles")
            return False
        
        return self.db.salles.delete(salle_id)
    
    # Gestion des cours
    
    def ajouter_cours(self, admin_id, donnees_cours):
        """Ajouter un nouveau cours (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut ajouter des cours")
            return None
        
        return self.db.cours.create(donnees_cours)
    
    def modifier_cours(self, admin_id, cours_id, modifications):
        """Modifier un cours (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut modifier des cours")
            return None
        
        return self.db.cours.update(cours_id, modifications)
    
    # Gestion de l'emploi du temps
    
    def ajouter_seance(self, admin_id, donnees_seance):
        """Ajouter une seance a l'emploi du temps (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut ajouter des seances")
            return None
        
        # La verification des conflits est faite dans manage_db.py
        return self.db.emplois.create(donnees_seance)
    
    def modifier_seance(self, admin_id, seance_id, modifications):
        """Modifier une seance (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut modifier des seances")
            return None
        
        return self.db.emplois.update(seance_id, modifications)
    
    def supprimer_seance(self, admin_id, seance_id):
        """Supprimer une seance (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut supprimer des seances")
            return False
        
        return self.db.emplois.delete(seance_id)
    
    # Gestion des reservations
    
    def voir_reservations_en_attente(self, admin_id):
        """Voir toutes les reservations en attente (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut voir les reservations en attente")
            return []
        
        return self.db.reservations.get_pending()
    
    def approuver_reservation(self, admin_id, reservation_id):
        """Approuver une reservation (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut approuver des reservations")
            return None
        
        # Verifier que la reservation existe
        reservation = self.db.reservations.read(reservation_id)
        if not reservation:
            print("Erreur: Reservation non trouvee")
            return None
        
        # Verifier qu'elle est en attente
        if reservation.get('status') != 'en_attente':
            print("Erreur: Cette reservation n'est pas en attente")
            return None
        
        return self.db.reservations.approve(reservation_id)
    
    def refuser_reservation(self, admin_id, reservation_id, motif=""):
        """Refuser une reservation (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut refuser des reservations")
            return None
        
        # Verifier que la reservation existe
        reservation = self.db.reservations.read(reservation_id)
        if not reservation:
            print("Erreur: Reservation non trouvee")
            return None
        
        # Mettre a jour avec le motif si fourni
        result = self.db.reservations.refuse(reservation_id)
        if result and motif:
            self.db.reservations.update(reservation_id, {'motif_refus': motif})
        
        return result
    
    # Statistiques
    
    def voir_statistiques_occupation(self, admin_id):
        """Voir les statistiques d'occupation des salles (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut voir les statistiques")
            return []
        
        return self.db.emplois.get_stats_occupation()
    
    def voir_creneaux_surcharges(self, admin_id):
        """Voir les creneaux les plus utilises (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut voir les creneaux surcharges")
            return []
        
        return self.db.emplois.get_creneaux_surcharges()
    
    def voir_stats_base(self, admin_id):
        """Voir les statistiques generales de la base (admin seulement)"""
        if not self.est_admin(admin_id):
            print("Erreur: Seul un admin peut voir les statistiques")
            return {}
        
        return self.db.get_stats()


if __name__ == "__main__":
    # Exemple d'utilisation du controleur admin
    admin_controller = AdminController()
    
    print("=== Test Admin Controller ===")
    print("")
    
    # Supposons que l'admin a l'ID 1
    admin_id = 1
    
    # Test: voir stats de la base
    print("Stats de la base:")
    stats = admin_controller.voir_stats_base(admin_id)
    for table, count in stats.items():
        print("  " + table + ": " + str(count))
