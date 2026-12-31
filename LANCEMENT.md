# Comment lancer le projet (Windows)

## Prérequis
- Python 3.12 ou 3.13 (cocher « Add Python to PATH »)
- Git
- VS Code (recommandé)

## Première installation
Dans un terminal (PowerShell ou invite de commandes) :
```
git clone https://github.com/VOTRE_NOM/projet4-guides.git
cd projet4-guides
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
Si PowerShell bloque l'activation, lancer ceci puis réessayer :
```
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

## Lancer l'application
```
.venv\Scripts\activate
streamlit run app.py
```
L'application s'ouvre sur http://localhost:8501. Arrêt : `Ctrl+C`.

## État actuel
La simulation et l'optimisation sont intégrées. L'optimisation reste à
valider et l'étude paramétrique à faire.

## Ajouter vos fichiers
1. `git pull` avant de commencer.
2. Placer vos fichiers à côté de `app.py`.
3. Ajouter toute nouvelle bibliothèque dans `requirements.txt`.
4. Tester : `python test_integration.py` (nécessite la simulation et
   l'optimisation).
5. Envoyer :
```
git add .
git commit -m "Description courte"
git push
```