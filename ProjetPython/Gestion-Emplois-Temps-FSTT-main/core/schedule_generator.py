"""
Module de génération automatique d'emplois du temps.

Ce module fournit la classe ScheduleGenerator qui permet de générer
automatiquement des emplois du temps pour des filières et des groupes
en tenant compte des contraintes de disponibilité, de capacité et d'équipements.
"""

from typing import List, Dict, Optional, Set
import logging
import random
from collections import defaultdict

# Configure logging
logger = logging.getLogger(__name__)


class ScheduleGenerator:
    """
    Générateur intelligent d'emplois du temps.
    
    Utilise DatabaseManager pour accéder aux données et génère des emplois
    du temps en respectant toutes les contraintes (conflits, disponibilités,
    capacités des salles, équipements requis).
    
    Attributes:
        JOURS: Liste des jours de la semaine
        CRENEAUX: Liste des créneaux horaires disponibles
        db: Instance de DatabaseManager
    """

    JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi"]
    CRENEAUX = [
        ("09:00", "10:30"),
        ("10:45", "12:15"),
        ("12:30", "14:00"),
        ("14:15", "15:45"),
        ("16:00", "17:30")
    ]

    def __init__(self, db):
        """
        Initialise le générateur d'emploi du temps.
        
        Args:
            db: Instance de DatabaseManager
            
        Raises:
            ValueError: Si db est None ou invalide
        """
        if db is None:
            raise ValueError("Le paramètre 'db' ne peut pas être None")
        
        self.db = db
        # Cache pour optimiser les performances
        self._cache_workload = {}
        self._cache_availability = {}
        
        logger.info("ScheduleGenerator initialisé")

    def clear_cache(self):
        """Vide les caches pour forcer un recalcul."""
        self._cache_workload.clear()
        self._cache_availability.clear()
        logger.debug("Caches vidés")

    def generer_filiere(self, filiere_id: int) -> Dict[str, any]:
        """
        Génère l'emploi du temps pour une filière complète.
        
        Args:
            filiere_id: ID de la filière
            
        Returns:
            Dictionnaire avec statistiques de génération
        """
        logger.info(f"Début de génération pour la filière {filiere_id}")
        
        try:
            groupes = self.db.groupes.find_by_filiere(filiere_id)
            
            if not groupes:
                logger.warning(f"Aucun groupe trouvé pour la filière {filiere_id}")
                return {
                    "success": False,
                    "message": "Aucun groupe trouvé",
                    "stats": {}
                }
            
            stats = {
                "groupes_traites": 0,
                "seances_placees": 0,
                "seances_echouees": 0,
                "erreurs": []
            }
            
            for groupe in groupes:
                try:
                    result = self.generer_groupe(groupe["id"])
                    stats["groupes_traites"] += 1
                    stats["seances_placees"] += result.get("seances_placees", 0)
                    stats["seances_echouees"] += result.get("seances_echouees", 0)
                except Exception as e:
                    logger.error(f"Erreur pour le groupe {groupe['id']}: {e}")
                    stats["erreurs"].append({
                        "groupe_id": groupe["id"],
                        "erreur": str(e)
                    })
            
            logger.info(
                f"Génération terminée: {stats['seances_placees']} séances placées, "
                f"{stats['seances_echouees']} échecs"
            )
            
            return {
                "success": True,
                "stats": stats
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération de la filière {filiere_id}: {e}")
            return {
                "success": False,
                "message": str(e),
                "stats": {}
            }

    def generer_groupe(self, groupe_id: int) -> Dict[str, any]:
        """
        Génère l'emploi du temps pour un groupe.
        
        Args:
            groupe_id: ID du groupe
            
        Returns:
            Dictionnaire avec statistiques de génération
        """
        logger.info(f"Génération pour le groupe {groupe_id}")
        
        try:
            groupe = self.db.groupes.read(groupe_id)
            if not groupe:
                logger.error(f"Groupe {groupe_id} introuvable")
                return {
                    "success": False,
                    "seances_placees": 0,
                    "seances_echouees": 0,
                    "message": "Groupe introuvable"
                }
            
            # Vider le cache pour ce groupe
            self.clear_cache()
            
            # Récupérer les cours assignés au groupe OR à la filière
            cours_list = self.db.cours.get_courses_for_groupe(groupe_id)
            
            filiere_id = groupe.get("filiere_id")
            if filiere_id:
                cours_filiere = self.db.cours.find(filiere_id=filiere_id)
                # Avoid duplicates
                existing_ids = set(c['id'] for c in cours_list)
                for c in cours_filiere:
                    if c['id'] not in existing_ids:
                        cours_list.append(c)
            
            if not cours_list:
                logger.warning(f"Aucun cours trouvé pour le groupe {groupe_id}")
                return {
                    "success": True,
                    "seances_placees": 0,
                    "seances_echouees": 0,
                    "message": "Aucun cours à placer"
                }
            
            stats = {
                "seances_placees": 0,
                "seances_echouees": 0,
                "cours_echoues": []
            }
            
            # Nombre de séances par cours (2 par défaut pour atteindre ~12/semaine)
            SESSIONS_PER_COURSE = 2
            
            for cours in cours_list:
                sessions_count = 0
                for _ in range(SESSIONS_PER_COURSE):
                    try:
                        success = self.placer_seance(cours, groupe)
                        if success:
                            stats["seances_placees"] += 1
                            sessions_count += 1
                        else:
                            # Plus de créneau disponible pour ce cours
                            break
                    except Exception as e:
                        logger.error(f"Erreur lors du placement du cours {cours.get('id')}: {e}")
                
                if sessions_count == 0:
                    stats["seances_echouees"] += 1
                    stats["cours_echoues"].append(f"{cours.get('nom', cours.get('id'))}")
            
            return {
                "success": True,
                **stats
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération du groupe {groupe_id}: {e}")
            return {
                "success": False,
                "seances_placees": 0,
                "seances_echouees": 0,
                "message": str(e)
            }

    def placer_seance(self, cours: Dict, groupe: Dict) -> bool:
        """
        Tente de placer une séance dans l'emploi du temps.
        
        Args:
            cours: Dictionnaire du cours
            groupe: Dictionnaire du groupe
            
        Returns:
            True si la séance a été placée, False sinon
        """
        if not cours or not groupe:
            logger.error("Cours ou groupe invalide")
            return False
        
        # Randomiser l'ordre de recherche pour séparer les séances
        jours_shuffled = list(self.JOURS)
        random.shuffle(jours_shuffled)
        
        creneaux_shuffled = list(self.CRENEAUX)
        random.shuffle(creneaux_shuffled)

        for jour in jours_shuffled:
            for debut, fin in creneaux_shuffled:
                # Respecter la pause du Vendredi 12:30
                if jour.lower() == "vendredi" and debut == "12:30":
                    continue
                # Vérifier que le créneau est valide
                try:
                    if not self.db.emplois.check_working_hours(debut, fin):
                        continue
                except Exception as e:
                    logger.error(f"Erreur vérification heures: {e}")
                    continue

                # Professeurs compatibles
                try:
                    profs_ok = self.profs_compatibles(cours, jour, debut, fin)
                    if not profs_ok:
                        continue
                except Exception as e:
                    logger.error(f"Erreur recherche professeurs: {e}")
                    continue

                # Salle compatible
                try:
                    salle = self.salle_optimale(groupe, cours, jour, debut, fin)
                    if not salle:
                        continue
                except Exception as e:
                    logger.error(f"Erreur recherche salle: {e}")
                    continue

                # Sélectionner le prof le moins chargé
                try:
                    prof = self._select_least_busy_prof(profs_ok)
                except Exception as e:
                    logger.error(f"Erreur sélection professeur: {e}")
                    continue

                # Construire la séance
                seance = {
                    "cours_id": cours.get("id"),
                    "groupe_id": groupe.get("id"),
                    "prof_id": prof.get("id"),
                    "salle_id": salle.get("id"),
                    "jour": jour,
                    "debut": debut,
                    "fin": fin,
                    "type_seance": cours.get("type", "cours")
                }

                # Vérification finale des conflits
                if self.has_conflict(seance):
                    continue

                # Insertion si pas de conflit
                try:
                    self.db.emplois.create(seance)
                    logger.info(
                        f"✓ Séance placée: {cours.get('nom', cours['id'])} "
                        f"le {jour} de {debut} à {fin} "
                        f"(Prof: {prof.get('nom', prof['id'])}, "
                        f"Salle: {salle.get('nom', salle['id'])})"
                    )
                    # Invalider le cache après insertion
                    self.clear_cache()
                    return True
                except Exception as e:
                    logger.error(f"Erreur insertion séance: {e}")
                    continue

        # Aucun créneau trouvé
        logger.warning(f"⚠ Impossible de placer le cours: {cours.get('nom', cours.get('id'))}")
        return False

    def profs_compatibles(
        self, 
        cours: Dict, 
        jour: str, 
        debut: str, 
        fin: str
    ) -> List[Dict]:
        """
        Retourne la liste des professeurs compatibles pour un cours.
        
        Args:
            cours: Dictionnaire du cours
            jour: Jour de la semaine
            debut: Heure de début
            fin: Heure de fin
            
        Returns:
            Liste des professeurs disponibles
        """
        profs = []
        profs = []
        prof_ids = cours.get("profs", [])
        # Support for singular prof_id (new data format)
        if "prof_id" in cours and cours["prof_id"]:
            prof_ids = list(prof_ids)
            prof_ids.append(cours["prof_id"])
        
        # Deduplicate
        prof_ids = list(set(prof_ids))
        
        if not prof_ids:
            logger.debug(f"Aucun professeur assigné au cours {cours.get('id')}")
            return []
        
        for prof_id in prof_ids:
            try:
                prof = self.db.users.read(prof_id)
                if not prof:
                    logger.debug(f"Professeur {prof_id} introuvable")
                    continue
                
                # Vérifier les indisponibilités
                if not self.db.indisponibilites.is_prof_available(prof_id, jour, debut, fin):
                    logger.debug(f"Professeur {prof.get('nom', prof_id)} indisponible")
                    continue
                
                # Vérifier la charge de travail (MAX 6 séances)
                charge_actuelle = len(self.db.emplois.find_by_prof(prof_id))
                if charge_actuelle >= 6:
                    logger.debug(f"Professeur {prof.get('nom', prof_id)} a atteint la limite de 6 séances")
                    continue

                # Vérifier les conflits dans l'emploi du temps
                if self.db.emplois.check_conflict_prof(prof_id, jour, debut, fin):
                    logger.debug(f"Professeur {prof.get('nom', prof_id)} a un conflit")
                    continue
                
                profs.append(prof)
                
            except Exception as e:
                logger.error(f"Erreur pour professeur {prof_id}: {e}")
                continue
        
        return profs

    def salle_optimale(
        self, 
        groupe: Dict, 
        cours: Dict, 
        jour: str, 
        debut: str, 
        fin: str
    ) -> Optional[Dict]:
        """
        Trouve la salle optimale pour un cours.
        
        Args:
            groupe: Dictionnaire du groupe
            cours: Dictionnaire du cours
            jour: Jour de la semaine
            debut: Heure de début
            fin: Heure de fin
            
        Returns:
            Dictionnaire de la salle, ou None si aucune salle trouvée
        """
        try:
            effectif = groupe.get("effectif", 0)
            salles = self.db.salles.find_by_min_capacity(effectif)
            
            if not salles:
                logger.debug(f"Aucune salle avec capacité >= {effectif}")
                return None
            
            equipements_requis = cours.get("equipements", [])
            
            for salle in salles:
                # Vérifier les équipements
                equip_salle = salle.get("equipements", [])
                if not set(equipements_requis).issubset(set(equip_salle)):
                    continue
                
                # Vérifier la disponibilité
                if self.db.emplois.check_conflict_salle(salle["id"], jour, debut, fin):
                    continue
                
                return salle
            
            return None
            
        except Exception as e:
            logger.error(f"Erreur recherche salle: {e}")
            return None

    def has_conflict(self, seance: Dict) -> bool:
        """
        Vérifie si une séance a des conflits.
        
        Args:
            seance: Dictionnaire de la séance
            
        Returns:
            True si conflit détecté, False sinon
        """
        try:
            # Conflit professeur
            if self.db.emplois.check_conflict_prof(
                seance["prof_id"], 
                seance["jour"], 
                seance["debut"], 
                seance["fin"]
            ):
                return True
            
            # Conflit salle
            if self.db.emplois.check_conflict_salle(
                seance["salle_id"], 
                seance["jour"], 
                seance["debut"], 
                seance["fin"]
            ):
                return True
            
            # Conflit groupe
            if self.db.emplois.check_conflict_groupe(
                seance["groupe_id"], 
                seance["jour"], 
                seance["debut"], 
                seance["fin"]
            ):
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Erreur vérification conflit: {e}")
            # En cas d'erreur, on considère qu'il y a conflit par sécurité
            return True

    def _select_least_busy_prof(self, profs: List[Dict]) -> Dict:
        """
        Sélectionne le professeur le moins chargé.
        
        Args:
            profs: Liste des professeurs disponibles
            
        Returns:
            Le professeur le moins chargé
        """
        if not profs:
            raise ValueError("Liste de professeurs vide")
        
        # Utiliser le cache pour éviter les requêtes répétées
        workloads = {}
        for prof in profs:
            prof_id = prof["id"]
            if prof_id not in self._cache_workload:
                try:
                    self._cache_workload[prof_id] = len(
                        self.db.emplois.find_by_prof(prof_id)
                    )
                except Exception as e:
                    logger.error(f"Erreur calcul charge prof {prof_id}: {e}")
                    self._cache_workload[prof_id] = float('inf')
            
            workloads[prof_id] = self._cache_workload[prof_id]
        
        # Sélectionner le prof avec la charge minimale
        selected = min(profs, key=lambda p: workloads[p["id"]])
        
        logger.debug(
            f"Prof sélectionné: {selected.get('nom', selected['id'])} "
            f"(charge: {workloads[selected['id']]} séances)"
        )
        
        return selected

    def get_statistics(self) -> Dict:
        """
        Retourne des statistiques sur la génération.
        
        Returns:
            Dictionnaire contenant les statistiques
        """
        try:
            return {
                "total_seances": len(self.db.emplois.read_all()),
                "total_groupes": len(self.db.groupes.read_all()),
                "total_profs": len(self.db.users.get_professors()),
                "total_salles": len(self.db.salles.read_all()),
                "cache_size_workload": len(self._cache_workload),
                "cache_size_availability": len(self._cache_availability)
            }
        except Exception as e:
            logger.error(f"Erreur calcul statistiques: {e}")
            return {}
