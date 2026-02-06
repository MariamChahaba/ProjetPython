# Gestion Intelligente des Emplois du Temps - FSTT

Application de gestion et de génération automatique d'emplois du temps universitaire, réalisée en Python (POO).

## 📋 Présentation

Ce projet vise à informatiser la gestion des emplois du temps de la Faculté des Sciences et Techniques de Tanger. Il intègre une gestion complète des ressources (salles, profs, groupes) et un moteur "intelligent" de génération automatique respectant de multiples contraintes.

## 🚀 Fonctionnalités Principales

### 👤 Administrateur
*   **Génération Automatique** : Algorithme de placement avec détection de conflits et optimisation des salles.
*   **Tableau de Bord** : Statistiques d'occupation en temps réel.
*   **Gestion des Ressources** : CRUD complet pour Enseignants, Salles, Groupes, Modules.
*   **Validation** : Gestion des demandes de réservation.

### 👨‍🏫 Enseignant (Professeur)
*   **Consultation** : Emploi du temps personnel et liste des cours.
*   **Réservation** : Demande de réservation de salle avec vérification de disponibilité.
*   **Recherche** : Outil de recherche de salles vacantes pour créneaux libres.
*   **Indisponibilités** : Déclaration des plages horaires d'absence.

### 🎓 Étudiant
*   **Consultation** : Emploi du temps du groupe et informations de la filière.
*   **Camarades** : Liste des étudiants du même groupe.
*   **Salles Libres** : Recherche de salles vides pour révision.

## 🛠️ Architecture Technique

Le projet respecte l'architecture **MVC (Modèle-Vue-Contrôleur)** :

*   `models/` (`data/`) : Gestion des données (persistance JSON).
*   `views/` : Interface graphique moderne avec **CustomTkinter** (Responsive).
*   `controllers/` : Logique métier et orchestration.
*   `core/` : Algorithmes complexes (Générateur, Détecteur de Conflits).

## ⚙️ Installation et Lancement

1.  **Prérequis** : Python 3.8+
2.  **Installation des dépendances** :
    ```bash
    pip install -r requirements.txt
    ```
3.  **Lancement** :
    ```bash
    python main.py
    ```

## 🧠 Points Forts (Intelligence)
*   **Contraintes Strictes** : Pas de chevauchement de salles, professeurs ou groupes.
*   **Contraintes Métier** : Respect des horaires de travail (08h-20h) et pause du Vendredi midi.
*   **Optimisation** : Choix automatique de la salle selon la capacité du groupe (Effectif vs Capacité).
*   **Densité** : Répartition équilibrée des séances (~12h/semaine par groupe).

---
*Projet réalisé dans le cadre du module Python POO - Semestre 5*
