# Documentation de la collecte des données

Projet : satisfaction des utilisateurs du Support IT (DSI) — mini-projet 7, sujet 2.
Auteurs : ARIFET Oussema et BEN ALI Anis.

Convention : chaque information non connue du dépôt est signalée par le marqueur `**À COMPLÉTER PAR LE BINÔME**`. Rien n'a été déduit ni inventé. Les informations de collecte ci-dessous ont été déclarées par le binôme.

## 1. Outil de collecte
- Service étudié : support IT de la DSI. Le formulaire est le questionnaire de satisfaction du support IT, dont l'outil de ticketing est GLPI.
- Outil : **formulaire en ligne (Form)** intitulé « Questionnaire de satisfaction – Support IT (DSI) ».
- Export : les réponses sont exportées en Excel brut (`Questionnaire de satisfaction – Support IT (DSI) DATA brute.xlsx`), stocké dans `data/raw/` et **non versionné** (`.gitignore`).
- Contenu du questionnaire : voir `questionnaire/questionnaire.md` (14 questions : profil, fréquence, canal, 8 critères, satisfaction globale, réutilisation, commentaire libre).
- Outil : Microsoft Forms.

## 2. Conditions de collecte
| Élément | Information |
|---|---|
| Population ciblée (qui, combien) | Développeurs, chefs de projet, managers fonctionnels, collaborateurs de l'entreprise ; effectif de référence : 1500 collaborateurs |
| Mode de diffusion (mail, intranet, QR code, etc.) | E-mail, Teams et contact direct |
| Date / période de diffusion | Du 09/11/2026 10h00 au 13/11/2026 18h00 |
| Durée d'ouverture du formulaire | 4 jours et 8 heures |
| Nombre de répondants | 712 réponses brutes ; 711 après suppression d'un doublon exact (voir §3) |
| Taux de réponse | 712 réponses pour un effectif de référence de 1500 collaborateurs ; le formulaire n'ayant pas été transmis à tous, le taux de réponse réel n'est pas calculable (population effectivement contactée non connue) |
| Caractère obligatoire des questions | Q1 à Q13 obligatoires ; Q14 facultative |
| Origine réelle des réponses | Collaborateurs de l'entreprise (collecte réelle auprès d'utilisateurs) |

### Lien avec GLPI
- Le formulaire est le questionnaire de satisfaction du support IT, dont l'outil de ticketing est GLPI (utilisé par l'équipe support). Aucun mécanisme de création automatique de tickets n'est affirmé (non confirmé).
- Lien du formulaire (page de réponse) : https://forms.cloud.microsoft/Pages/ResponsePage.aspx?id=CqLHkEvzv0C8SLklO29dICMp3KiCvCZOm0v89J1XlWhUQzNCUTFZWlREMlc3RUNCTUpCQUU4TFNCRC4u

## 3. Chaîne de stockage et de traitement
```
Form (en ligne)
  -> export Excel brut           data/raw/Questionnaire de satisfaction – Support IT (DSI) DATA brute.xlsx   (non versionné, 712 réponses)
  -> src/prepare.py              renommage, anonymisation, encodage, validation, dédoublonnage, création de la cible
  -> data/processed/dataset_complet.csv   (711 lignes x 15 colonnes, utf-8-sig, livrable anonymisé)
```
- 712 lignes exportées ; **1 doublon exact supprimé** par `prepare.py` (nombre affiché à l'exécution) ; résultat : **711 lignes x 15 colonnes**.
- Colonnes du CSV : `profil`, `frequence`, `canal`, 8 critères, `satisfaction`, `reutilisation`, `commentaire`, `cible` (voir `data/dictionnaire_donnees.md`).
- Cible : `cible = 1` si `satisfaction` >= 4, `0` si <= 3.
- Régénération du CSV (depuis la racine du dépôt, venv activé ou chemin explicite) :
  ```powershell
  .venv\Scripts\python src/prepare.py
  ```
- Le fichier brut n'est jamais modifié : toute transformation passe par le script.

## 4. Anonymisation et sécurité
- L'export brut contient des données d'identité. Les colonnes d'identité (ID, Nom et Prénom) sont **supprimées** à la préparation (`COLONNES_A_SUPPRIMER` dans `src/prepare.py`) ; `valider` refuse toute colonne d'identité restante.
- Le fichier Excel brut est dans `data/raw/`, ignoré par `.gitignore` : jamais commité ni partagé ; seul le CSV anonymisé est un livrable.
- Aucun secret GLPI (URL, jeton, mot de passe) dans le code ni dans le dépôt ; si nécessaire, variables d'environnement ou `.env` (ignoré par git).
- Commentaires libres : à vérifier avant publication qu'ils ne contiennent pas de noms propres.

## 5. Limites
- **Commentaires peu variés** : environ 35 textes distincts pour 350 commentaires non vides (phrases répétées dans le premier export) ; l'analyse textuelle sera limitée.
- **Échantillon de convenance** : diffusion par e-mail, Teams et contact direct, sans tirage aléatoire ; auto-sélection possible.
- **Représentativité non établie** : le formulaire n'a pas été transmis à l'ensemble des 1500 collaborateurs ; taux de réponse réel non calculable (voir §2).
- Cible binaire avec les neutres (note 3) classés en « non satisfait » : choix de modélisation à justifier dans le rapport.
- Corrélation élevée (environ 0,82) entre `qualite_support` et `satisfaction`.

## 6. Informations à compléter
1. ~~auteurs~~ : ARIFET Oussema et BEN ALI Anis (renseigné).
2. ~~plateforme~~ : Microsoft Forms (renseigné).
3. ~~population ciblée et effectif~~ : renseigné.
4. ~~mode de diffusion~~ : renseigné.
5. ~~dates de diffusion~~ : renseigné.
6. ~~durée d'ouverture~~ : renseigné.
7. ~~nombre de répondants~~ : renseigné.
8. ~~taux de réponse~~ : non calculable (formulaire non transmis à tous), documenté.
9. ~~obligatoire~~ : Q1-Q13 obligatoires, Q14 facultative (renseigné).
10. ~~origine des réponses~~ : renseigné.
11. ~~lien avec GLPI~~ : renseigné (outil de ticketing, pas de création automatique affirmée).
12. ~~URL~~ : renseigné (§2).
