# Projet 4 : Adaptation entre deux guides circulaires de rayons différents

Mini-projet réalisé en filière GSR par un groupe de 4 étudiants.
Application Web interactive pour étudier la transmission entre deux guides
d'ondes circulaires en mode TE11.

Université : ENSA Tanger. Encadrant : EL MAMOUNI Anass.

> **État du projet :** simulation et application intégrées, optimisation à
> valider, étude paramétrique à faire.

## 1. Contexte et objectifs
Un changement de rayon entre deux guides crée une discontinuité qui réfléchit
une partie de la puissance. Une transition progressive peut réduire cette
réflexion.

- Modéliser le mode TE11 dans les deux guides.
- Comparer les transitions brusque, linéaire, exponentielle et cosinus.
- Étudier l'influence des rayons et de la longueur.
- Optimiser la géométrie de la transition.
- Visualiser les résultats dans une application Web.

## 2. Cahier des charges

| Paramètre | Valeur |
|---|---|
| Rayon du guide 1 (R1) | 10 mm |
| Rayon du guide 2 (R2) | 11 mm |
| Bande de fréquence | 9,5 à 10 GHz |
| Fréquence centrale | 9,75 GHz |
| Mode | TE11, polarisation fixée |
| Géométrie | Guides concentriques remplis d'air |
| Parois | Conducteur parfait |
| Objectif (provisoire) | S11 ≤ -20 dB sur toute la bande, à confirmer |

## 3. Fréquences de coupure théoriques

| Mode | R = 10 mm | R = 11 mm |
|---|---|---|
| TE11 | 8,79 GHz | 7,99 GHz |
| TM01 | 11,47 GHz | 10,43 GHz |
| TE21 | 14,57 GHz | 13,25 GHz |

Sur la bande 9,5 à 10 GHz, seul le mode TE11 se propage dans les deux guides.

## 4. Répartition du travail

| Membre | Rôle | Livrables |
|---|---|---|
| Personne 1 : ISBAI MOHAMED | Étude théorique | Équations, hypothèses, références |
| Personne 2 : EL ABBASS SALMA | Modélisation et simulation | `physics.py`, `transitions.py`, `simulation.py`, `test_physics.py` |
| Personne 3 : HAMADI MERYEM | Optimisation et analyse | `parametric_study.py`, `optimization.py` |
| Personne 4 : AGOURI SOUHAIL | Application Web, 3D, intégration | `app.py`, `vues/`, `composants/`, `visualization.py` |

## 5. Structure du projet
## 5. Structure du projet
```
├── .streamlit/config.toml    Thème de l'application
├── app.py                    Point d'entrée et navigation
├── vues/                     Pages de l'application
├── composants/               Barre latérale et cartes
├── visualization.py          Visualisation 3D
├── champs.py                 Champ électrique TE11
├── physics.py                Calculs physiques
├── transitions.py            Profils de transition
├── simulation.py             Paramètres S (matrices ABCD)
├── plots.py                  Graphiques et export CSV
├── optimization.py           Optimisation (à valider)
├── parametric_study.py       Étude paramétrique (à faire)
├── test_*.py                 Tests
├── requirements.txt          Bibliothèques
└── README.md
```

## 6. Installation (Windows, invite de commandes)
Prérequis : Python 3.12 ou 3.13.
```
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 7. Lancement
```
streamlit run app.py
```
L'application s'ouvre à l'adresse http://localhost:8501.

## 8. Pages de l'application

| Page | Contenu prévu |
|---|---|
| Accueil | Contexte, objectifs, équipe, géométrie |
| Simulateur | Paramètres et résultats |
| Graphiques | S11, S21, puissances, comparaisons |
| Vue 3D | Géométrie et champs TE11 |
| Optimisation | Meilleur profil et meilleure longueur |
| Documentation | Formules, hypothèses, limites |

## 9. Interfaces communes

### Simulation
```python
from simulation import simulate

simulate(f_GHz, r1_mm, r2_mm, length_mm, profile, n_sections=100)
```
`profile` : `"brusque"`, `"lineaire"`, `"exponentiel"` ou `"cosinus"`.

Retour : `f_GHz`, `S11`, `S21`, `S12`, `S22` (complexes), `S11_dB`,
`S21_dB`, `P_ref`, `P_trans` (fractions de 0 à 1), `valid` (validité monomode).

### Optimisation
```python
from optimization import optimize_transition

optimize_transition(r1_mm, r2_mm, fmin_GHz, fmax_GHz, Lmin_mm, Lmax_mm)
```
Retour : `best_profile`, `best_length_mm`, `worst_S11_dB`,
`min_S21_dB`, `target_met`.

## 10. Méthode et limites
- Approximation monomode par ligne de transmission équivalente.
- Transitions progressives découpées en sections uniformes (matrices ABCD).
- Les modes évanescents excités aux discontinuités sont négligés.
- Ce modèle n'est pas une solution exacte des équations de Maxwell.
- Les pertes dans les parois sont nulles (conducteur parfait).
- La vue 3D géométrique est une illustration, pas une simulation
  électromagnétique complète.

## 11. Validation prévue
- Conservation de l'énergie et réciprocité (S12 = S21).
- Cas R1 = R2.
- Convergence selon le nombre de sections.
- Vérification sur une grille de fréquences plus dense.

## 12. Résultats
Pire S11 sur la bande 9,5 à 10 GHz, longueur de 30 mm, 100 sections :

| Transition | Pire S11 |
|---|---|
| Brusque | -15,16 dB |
| Linéaire | -27,45 dB |
| Exponentielle | -27,87 dB |
| Cosinus | -21,67 dB |

Transition la plus courte respectant -20 dB : exponentielle, 20 mm
(pire S11 = -20,45 dB, S21 minimal = -0,04 dB).

Ces valeurs viennent du modèle monomode : les modes évanescents sont
négligés.