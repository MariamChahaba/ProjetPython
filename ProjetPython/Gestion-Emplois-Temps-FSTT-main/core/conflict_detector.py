from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime

# Configure logging
logger = logging.getLogger(__name__)


class ConflictDetector:
    """
    Détecteur de conflits pour les séances d'emploi du temps.
    
    Cette classe fournit des méthodes statiques pour détecter différents types
    de conflits dans la planification des séances (professeur, salle, groupe).
    
    Attributes:
        REQUIRED_SEANCE_FIELDS: Champs obligatoires pour une séance valide
    """
    
    REQUIRED_SEANCE_FIELDS = {
        "jour", "debut", "fin", "prof_id", "salle_id", "groupe_id"
    }

    @staticmethod
    def validate_seance(seance: Dict) -> Tuple[bool, Optional[str]]:
        """
        Valide qu'une séance contient tous les champs requis.
        
        Args:
            seance: Dictionnaire représentant une séance
            
        Returns:
            Tuple (is_valid, error_message)
        """
        if not isinstance(seance, dict):
            return False, "La séance doit être un dictionnaire"
        
        missing_fields = ConflictDetector.REQUIRED_SEANCE_FIELDS - set(seance.keys())
        if missing_fields:
            return False, f"Champs manquants: {', '.join(missing_fields)}"
        
        return True, None

    @staticmethod
    def times_overlap(start1: str, end1: str, start2: str, end2: str) -> bool:
        """
        Vérifie si deux créneaux horaires se chevauchent.
        
        Args:
            start1: Heure de début du premier créneau (format "HH:MM")
            end1: Heure de fin du premier créneau (format "HH:MM")
            start2: Heure de début du deuxième créneau (format "HH:MM")
            end2: Heure de fin du deuxième créneau (format "HH:MM")
            
        Returns:
            True si les créneaux se chevauchent, False sinon
        """
        try:
            # Conversion en objets datetime pour comparaison correcte (gere 8:00 vs 09:00)
            fmt = "%H:%M"
            t_start1 = datetime.strptime(start1, fmt)
            t_end1 = datetime.strptime(end1, fmt)
            t_start2 = datetime.strptime(start2, fmt)
            t_end2 = datetime.strptime(end2, fmt)
            
            return t_start1 < t_end2 and t_start2 < t_end1
        except Exception as e:
            logger.error(f"Erreur lors de la comparaison des heures ({start1}-{end1} vs {start2}-{end2}): {e}")
            return False

    @staticmethod
    def has_conflict(seance: Dict, autres: List[Dict]) -> bool:
        """
        Détecte si une séance est en conflit avec d'autres séances.
        
        Un conflit existe si deux séances:
        - Sont le même jour
        - Ont des créneaux horaires qui se chevauchent
        - Partagent au moins une ressource (prof, salle, ou groupe)
        
        Args:
            seance: Séance à vérifier
            autres: Liste des autres séances à comparer
            
        Returns:
            True si un conflit est détecté, False sinon
            
        Raises:
            ValueError: Si la séance n'est pas valide
        """
        # Validation de la séance
        is_valid, error_msg = ConflictDetector.validate_seance(seance)
        if not is_valid:
            logger.error(f"Séance invalide: {error_msg}")
            raise ValueError(f"Séance invalide: {error_msg}")
        
        if not isinstance(autres, list):
            logger.error("Le paramètre 'autres' doit être une liste")
            raise ValueError("Le paramètre 'autres' doit être une liste")

        for s in autres:
            # Validation de chaque séance dans la liste
            is_valid, error_msg = ConflictDetector.validate_seance(s)
            if not is_valid:
                logger.warning(f"Séance ignorée (invalide): {error_msg}")
                continue

            # Vérifier si c'est le même jour
            if s.get("jour") != seance.get("jour"):
                continue

            # Vérifier le chevauchement horaire
            if not ConflictDetector.times_overlap(
                seance["debut"], seance["fin"],
                s["debut"], s["fin"]
            ):
                continue

            # Conflit si même professeur
            if s.get("prof_id") == seance.get("prof_id"):
                logger.info(
                    f"Conflit détecté: Professeur {seance['prof_id']} "
                    f"le {seance['jour']} de {seance['debut']} à {seance['fin']}"
                )
                return True
            
            # Conflit si même salle
            if s.get("salle_id") == seance.get("salle_id"):
                logger.info(
                    f"Conflit détecté: Salle {seance['salle_id']} "
                    f"le {seance['jour']} de {seance['debut']} à {seance['fin']}"
                )
                return True
            
            # Conflit si même groupe
            if s.get("groupe_id") == seance.get("groupe_id"):
                logger.info(
                    f"Conflit détecté: Groupe {seance['groupe_id']} "
                    f"le {seance['jour']} de {seance['debut']} à {seance['fin']}"
                )
                return True

        return False

    @staticmethod
    def get_conflicts(seance: Dict, autres: List[Dict]) -> List[Dict]:
        """
        Retourne la liste de toutes les séances en conflit.
        
        Args:
            seance: Séance à vérifier
            autres: Liste des autres séances
            
        Returns:
            Liste des séances en conflit avec leurs raisons
        """
        is_valid, error_msg = ConflictDetector.validate_seance(seance)
        if not is_valid:
            raise ValueError(f"Séance invalide: {error_msg}")
        
        conflicts = []
        
        for s in autres:
            is_valid, _ = ConflictDetector.validate_seance(s)
            if not is_valid:
                continue
            
            if s.get("jour") != seance.get("jour"):
                continue
            
            if not ConflictDetector.times_overlap(
                seance["debut"], seance["fin"],
                s["debut"], s["fin"]
            ):
                continue
            
            conflict_reasons = []
            if s.get("prof_id") == seance.get("prof_id"):
                conflict_reasons.append("professeur")
            if s.get("salle_id") == seance.get("salle_id"):
                conflict_reasons.append("salle")
            if s.get("groupe_id") == seance.get("groupe_id"):
                conflict_reasons.append("groupe")
            
            if conflict_reasons:
                conflicts.append({
                    "seance": s,
                    "reasons": conflict_reasons
                })
        
        return conflicts

    @staticmethod
    def check_specific_conflict(
        seance: Dict, 
        autres: List[Dict], 
        resource_type: str
    ) -> bool:
        """
        Vérifie un type spécifique de conflit.
        
        Args:
            seance: Séance à vérifier
            autres: Liste des autres séances
            resource_type: Type de ressource ("prof_id", "salle_id", ou "groupe_id")
            
        Returns:
            True si conflit détecté pour cette ressource, False sinon
        """
        if resource_type not in {"prof_id", "salle_id", "groupe_id"}:
            raise ValueError(
                f"Type de ressource invalide: {resource_type}. "
                "Utilisez 'prof_id', 'salle_id', ou 'groupe_id'"
            )
        
        is_valid, error_msg = ConflictDetector.validate_seance(seance)
        if not is_valid:
            raise ValueError(f"Séance invalide: {error_msg}")
        
        for s in autres:
            is_valid, _ = ConflictDetector.validate_seance(s)
            if not is_valid:
                continue
            
            if s.get("jour") != seance.get("jour"):
                continue
            
            if not ConflictDetector.times_overlap(
                seance["debut"], seance["fin"],
                s["debut"], s["fin"]
            ):
                continue
            
            if s.get(resource_type) == seance.get(resource_type):
                return True
        
        return False
