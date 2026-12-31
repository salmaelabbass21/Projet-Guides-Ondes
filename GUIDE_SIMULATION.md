# Documentation du module de simulation

## 1. Objectif

Ce module permet de simuler l'adaptation entre deux guides
d'ondes circulaires de rayons différents en mode TE11.

## 2. Paramètres du projet

- Rayon R1 = 10 mm
- Rayon R2 = 11 mm
- Fréquence minimale = 9.5 GHz
- Fréquence maximale = 10 GHz
- Fréquence centrale = 9.75 GHz
- Longueur de référence = 50 mm

## 3. Organisation des fichiers

| Fichier | Fonction |
|---------|----------|
| physics.py | Calcul des grandeurs physiques |
| transitions.py | Modélisation des profils géométriques |
| simulation.py | Calcul des paramètres S |
| plots.py | Graphiques et exportation CSV |
| test_physics.py | Tests des calculs physiques |
| test_simulate.py | Vérification de la fonction commune |

## 4. Installation des bibliothèques

```bash
python -m pip install numpy scipy matplotlib pandas
```

## 5. Utilisation de la fonction simulate()

```python
from simulation import simulate
import numpy as np

frequences = np.linspace(9.5, 10, 101)

resultat = simulate(
    f_GHz=frequences,
    r1_mm=10,
    r2_mm=11,
    length_mm=50,
    profile="cosinus",
    n_sections=100
)

print(resultat["S11_dB"])
print(resultat["S21_dB"])
```

## 6. Profils disponibles

- brusque
- lineaire
- exponentiel
- cosinus

## 7. Résultats retournés

| Variable | Signification |
|----------|---------------|
| f_GHz | Fréquences en GHz |
| S11 | Coefficient de réflexion à l'entrée |
| S21 | Coefficient de transmission directe |
| S12 | Coefficient de transmission inverse |
| S22 | Coefficient de réflexion à la sortie |
| S11_dB | Réflexion en décibels |
| S21_dB | Transmission en décibels |
| P_ref | Fraction de puissance réfléchie |
| P_trans | Fraction de puissance transmise |
| valid | Validité du régime monomode |

Les résultats sont retournés sous forme de tableaux NumPy.
Pour obtenir les puissances en pourcentage, multiplier par 100.

## 8. Utilisation pour l'optimisation

La personne chargée de l'optimisation peut modifier
la longueur et le profil de transition.

L'objectif est de minimiser la réflexion sur toute
la bande de fréquences.

```python
if np.all(resultat["valid"]):
    objectif = np.max(np.abs(resultat["S11"]))
else:
    objectif = np.inf
```

## 9. Utilisation pour l'application Web

La personne chargée de l'interface peut importer
directement la fonction simulate().

Les paramètres peuvent être modifiés dynamiquement
depuis l'interface.

Les résultats permettent d'afficher les courbes S11,
S21 et les puissances réfléchies et transmises.

Les fréquences invalides doivent être signalées
à l'utilisateur.

## 10. Validation numérique

Les vérifications portent sur les fréquences de coupure,
le régime monomode et la conservation de l'énergie.

Pour un système sans pertes :

|S11|² + |S21|² = 1

## 11. Hypothèses et limites

- Guides remplis d'air
- Conducteurs parfaits
- Fonctionnement en mode TE11
- Modèle équivalent de lignes de transmission
- Discrétisation des transitions progressives
- Effets des modes évanescents négligés

Les résultats constituent une approximation numérique
du comportement électromagnétique du dispositif.
