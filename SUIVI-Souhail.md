# Suivi du projet (partie de la personne 4)

Mise à jour : 30/12/2026

## Fait et confirmé
- [x] Installation (Python, VS Code, environnement virtuel)
- [x] Bibliothèques installées (requirements.txt vérifié)
- [x] Structure des dossiers et fichiers

## Code fourni, à vérifier dans l'application
- [ ] Thème et navigation
- [ ] Page d'accueil (noms, université, professeur à remplir)
- [ ] Simulateur (en attente du moteur)
- [ ] Graphiques et export CSV (en attente du moteur)
- [ ] Vue 3D géométrique (formules des profils provisoires)
- [ ] Page d'optimisation (en attente des moteurs)
- [ ] Page Documentation (formules à valider)
- [ ] README.md (noms à remplir)
- [ ] test_integration.py

## Point bloquant
`test_integration.py` échoue : la fonction `simulate` est introuvable
dans `simulation.py`. Il faut la version de la personne 2.

## Ce qui reste à faire
- [ ] Intégrer simulation.py puis optimization.py
- [ ] Tableau des grandeurs modales
- [ ] Champs TE11 en 3D
- [ ] Tests complets et essai sur un autre ordinateur
- [ ] Déploiement (si le professeur le demande)
- [ ] Rapport, 3 à 4 diapositives, captures, démonstration, questions

## Ce qu'il nous faut

| Élément | Qui doit le fournir |
|---|---|
| `simulation.py` et ses fichiers (`physics.py`, `transitions.py`) | Personne 2 |
| Fonctions : coupures, β, longueur d'onde guidée, impédance, régime | Personne 2 |
| Fonctions des champs TE11 (noms, entrées, unités) | Personne 2 |
| `optimization.py` et son temps d'exécution | Personne 3 |
| Résultats de l'étude paramétrique | Personne 3 |
| Formules, hypothèses, limites, références | Personne 1 |
| Validation des profils R(z) | Personnes 1 et 2 |
| Confirmation du seuil S11 ≤ -20 dB | Professeur |
| Noms et rôles de l'équipe | Tout le groupe |