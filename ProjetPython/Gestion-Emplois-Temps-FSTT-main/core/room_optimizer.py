from typing import List, Optional, Dict, Callable
import logging

# Configure logging
logger = logging.getLogger(__name__)


class RoomOptimizer:
    """
    Optimiseur de sélection de salles pour l'emploi du temps.
    
    Cette classe fournit des méthodes pour sélectionner la meilleure salle
    en fonction de critères multiples (capacité, équipements, disponibilité).
    """
    
    # Stratégies d'optimisation
    STRATEGY_MINIMAL_WASTE = "minimal_waste"  # Capacité la plus proche
    STRATEGY_LARGEST_FIRST = "largest_first"  # Plus grande salle d'abord
    STRATEGY_SMALLEST_FIRST = "smallest_first"  # Plus petite salle d'abord
    
    @staticmethod
    def validate_inputs(
        salles: List[dict],
        effectif_groupe: int,
        equipements_requis: List[str],
    ) -> tuple[bool, Optional[str]]:
        """
        Valide les paramètres d'entrée.
        
        Args:
            salles: Liste des salles disponibles
            effectif_groupe: Nombre d'étudiants dans le groupe
            equipements_requis: Liste des équipements nécessaires
            
        Returns:
            Tuple (is_valid, error_message)
        """
        if not isinstance(salles, list):
            return False, "Le paramètre 'salles' doit être une liste"
        
        if not isinstance(effectif_groupe, int) or effectif_groupe < 0:
            return False, "L'effectif du groupe doit être un entier positif"
        
        if not isinstance(equipements_requis, list):
            return False, "Les équipements requis doivent être une liste"
        
        return True, None

    @staticmethod
    def meilleure_salle(
        salles: List[dict],
        effectif_groupe: int,
        equipements_requis: List[str],
        db_emplois,
        jour: str,
        debut: str,
        fin: str,
        strategy: str = STRATEGY_MINIMAL_WASTE
    ) -> Optional[dict]:
        """
        Retourne la salle optimale selon les critères:
        - capacité suffisante
        - équipements requis disponibles
        - salle libre au créneau demandé
        - optimisation selon la stratégie choisie
        
        Args:
            salles: Liste des salles disponibles
            effectif_groupe: Nombre d'étudiants
            equipements_requis: Équipements nécessaires
            db_emplois: Interface de la table emplois pour vérifier les conflits
            jour: Jour de la semaine
            debut: Heure de début (format "HH:MM")
            fin: Heure de fin (format "HH:MM")
            strategy: Stratégie d'optimisation (défaut: minimal_waste)
            
        Returns:
            Dictionnaire de la salle optimale, ou None si aucune salle trouvée
            
        Raises:
            ValueError: Si les paramètres d'entrée sont invalides
        """
        # Validation des entrées
        is_valid, error_msg = RoomOptimizer.validate_inputs(
            salles, effectif_groupe, equipements_requis
        )
        if not is_valid:
            logger.error(f"Paramètres invalides: {error_msg}")
            raise ValueError(f"Paramètres invalides: {error_msg}")
        
        if not salles:
            logger.info("Aucune salle disponible dans la liste")
            return None
        
        # Collecte des salles candidates
        candidates = []
        
        for salle in salles:
            if not isinstance(salle, dict):
                logger.warning(f"Salle ignorée: pas un dictionnaire - {salle}")
                continue
            
            # Vérifier que la salle a un ID
            if "id" not in salle:
                logger.warning("Salle ignorée: pas d'ID")
                continue
            
            # 1. Vérifier la capacité
            capacite = salle.get("capacite", 0)
            if not isinstance(capacite, (int, float)) or capacite < effectif_groupe:
                logger.debug(
                    f"Salle {salle.get('nom', salle['id'])} ignorée: "
                    f"capacité insuffisante ({capacite} < {effectif_groupe})"
                )
                continue
            
            # 2. Vérifier les équipements
            equip_salle = salle.get("equipements", [])
            if not isinstance(equip_salle, list):
                logger.warning(
                    f"Salle {salle.get('nom', salle['id'])}: "
                    "équipements invalides (pas une liste)"
                )
                equip_salle = []
            
            if not set(equipements_requis).issubset(set(equip_salle)):
                equipements_manquants = set(equipements_requis) - set(equip_salle)
                logger.debug(
                    f"Salle {salle.get('nom', salle['id'])} ignorée: "
                    f"équipements manquants: {equipements_manquants}"
                )
                continue
            
            # 3. Vérifier la disponibilité
            try:
                if db_emplois.check_conflict_salle(
                    salle["id"], jour, debut, fin
                ):
                    logger.debug(
                        f"Salle {salle.get('nom', salle['id'])} ignorée: "
                        f"occupée le {jour} de {debut} à {fin}"
                    )
                    continue
            except Exception as e:
                logger.error(
                    f"Erreur lors de la vérification de disponibilité "
                    f"pour la salle {salle['id']}: {e}"
                )
                continue
            
            # Salle valide, ajouter aux candidates
            candidates.append(salle)
        
        if not candidates:
            logger.info(
                f"Aucune salle trouvée pour {effectif_groupe} étudiants "
                f"avec équipements {equipements_requis} le {jour} "
                f"de {debut} à {fin}"
            )
            return None
        
        # 4. Appliquer la stratégie d'optimisation
        return RoomOptimizer._apply_strategy(
            candidates, effectif_groupe, strategy
        )

    @staticmethod
    def _apply_strategy(
        candidates: List[dict],
        effectif_groupe: int,
        strategy: str
    ) -> dict:
        """
        Applique la stratégie d'optimisation pour choisir la meilleure salle.
        
        Args:
            candidates: Liste des salles candidates
            effectif_groupe: Nombre d'étudiants
            strategy: Stratégie à appliquer
            
        Returns:
            La salle optimale selon la stratégie
        """
        if strategy == RoomOptimizer.STRATEGY_MINIMAL_WASTE:
            # Salle avec la capacité la plus proche (moins de gaspillage)
            candidates.sort(
                key=lambda s: s.get("capacite", 0) - effectif_groupe
            )
        elif strategy == RoomOptimizer.STRATEGY_LARGEST_FIRST:
            # Plus grande salle d'abord
            candidates.sort(
                key=lambda s: s.get("capacite", 0),
                reverse=True
            )
        elif strategy == RoomOptimizer.STRATEGY_SMALLEST_FIRST:
            # Plus petite salle d'abord
            candidates.sort(
                key=lambda s: s.get("capacite", 0)
            )
        else:
            logger.warning(
                f"Stratégie inconnue: {strategy}. "
                f"Utilisation de {RoomOptimizer.STRATEGY_MINIMAL_WASTE}"
            )
            candidates.sort(
                key=lambda s: s.get("capacite", 0) - effectif_groupe
            )
        
        selected = candidates[0]
        logger.info(
            f"Salle sélectionnée: {selected.get('nom', selected['id'])} "
            f"(capacité: {selected.get('capacite')})"
        )
        return selected

    @staticmethod
    def trouver_salles_disponibles(
        salles: List[dict],
        db_emplois,
        jour: str,
        debut: str,
        fin: str,
        capacite_min: int = 0,
        equipements_requis: Optional[List[str]] = None
    ) -> List[dict]:
        """
        Retourne toutes les salles disponibles selon les critères.
        
        Args:
            salles: Liste des salles à vérifier
            db_emplois: Interface de la table emplois
            jour: Jour de la semaine
            debut: Heure de début
            fin: Heure de fin
            capacite_min: Capacité minimale requise (défaut: 0)
            equipements_requis: Équipements nécessaires (défaut: None)
            
        Returns:
            Liste des salles disponibles
        """
        if equipements_requis is None:
            equipements_requis = []
        
        disponibles = []
        
        for salle in salles:
            if not isinstance(salle, dict) or "id" not in salle:
                continue
            
            # Vérifier capacité
            if salle.get("capacite", 0) < capacite_min:
                continue
            
            # Vérifier équipements
            if equipements_requis:
                equip_salle = salle.get("equipements", [])
                if not set(equipements_requis).issubset(set(equip_salle)):
                    continue
            
            # Vérifier disponibilité
            try:
                if not db_emplois.check_conflict_salle(
                    salle["id"], jour, debut, fin
                ):
                    disponibles.append(salle)
            except Exception as e:
                logger.error(f"Erreur lors de la vérification: {e}")
                continue
        
        return disponibles

    @staticmethod
    def calculer_taux_occupation(salle: dict, emplois_list: List[dict]) -> float:
        """
        Calcule le taux d'occupation d'une salle.
        
        Args:
            salle: Dictionnaire de la salle
            emplois_list: Liste de tous les emplois
            
        Returns:
            Pourcentage d'occupation (0.0 à 100.0)
        """
        if not salle or "id" not in salle:
            return 0.0
        
        # Compter les créneaux occupés pour cette salle
        creneaux_occupes = sum(
            1 for emploi in emplois_list
            if emploi.get("salle_id") == salle["id"]
        )
        
        # Supposons 4 créneaux par jour × 5 jours = 20 créneaux max par semaine
        total_creneaux = 20
        
        if total_creneaux == 0:
            return 0.0
        
        taux = (creneaux_occupes / total_creneaux) * 100
        return round(taux, 2)
