# Satisfaction des utilisateurs du Support IT (DSI)

Application de bureau qui prédit si un utilisateur du support IT sera satisfait et explique cette prédiction variable par variable.

Auteurs : ARIFET Oussema et BEN ALI Anis

## Utilisation de l'application

### Lancer l'exécutable (Windows)

1. Dézipper `dist/SatisfactionSupportIT.zip` (ou utiliser le dossier `dist/SatisfactionSupportIT/`).
2. Double-cliquer sur `SatisfactionSupportIT.exe`. Aucune installation de Python n'est nécessaire ; le dossier doit rester entier (ne pas déplacer l'exe seul).
3. Dans la fenêtre : choisir le profil, la fréquence de recours et le canal habituel, puis régler les sept notes de 1 à 5.
4. Cliquer sur **Prédire**.

### Lire le résultat

- Le texte affiche la probabilité d'être satisfait et la prédiction (satisfait / non satisfait, seuil 0,5).
- Une phrase cite les trois variables qui ont le plus contribué à ce résultat.
- Le graphique montre la contribution de chacune des 10 variables, en log-odds : les barres vertes tirent vers « satisfait », les barres rouges vers « non satisfait ». Plus la barre est longue, plus la variable pèse sur ce cas précis par rapport à un profil moyen d'entraînement.

### Lancer depuis les sources

Prérequis : Python 3.12 et un environnement virtuel.

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python src/explication.py   # régénère la référence d'explication (models/)
.venv\Scripts\python src/app.py           # ouvre la fenêtre
.venv\Scripts\python src/app.py --selftest # contrôle sans fenêtre, code de sortie 0 si OK
```

### Reconstruire l'exécutable

```powershell
.\build_exe.ps1
```

Le script vérifie la présence des fichiers du modèle, construit `dist/SatisfactionSupportIT/` avec PyInstaller, lance `SatisfactionSupportIT.exe --selftest` (l'exécutable n'ayant pas de console, seul le code de sortie fait foi), puis crée `dist/SatisfactionSupportIT.zip`. Les dossiers `build/` et `dist/` ne sont pas versionnés.

### Tests

```powershell
.venv\Scripts\python -m pytest
```

Les tests de l'exécutable (`tests/test_exe.py`) sont ignorés tant que `dist/` n'a pas été construit.

## Limites

- Résultat **indicatif** : modèle de régression logistique entraîné sur 568 réponses, avec un test final sur 143 réponses.
- Les contributions décrivent comment le modèle arrive à sa prédiction ; elles ne prouvent **aucun lien de cause à effet**.
- Le modèle ignore volontairement la note globale de qualité du support afin de ne pas recopier la réponse à prédire.
- L'exécutable cible Windows et n'est pas signé : un avertissement du système peut apparaître au premier lancement.
