# Validation 1 — Collecte et stockage des données

Projet : satisfaction des utilisateurs du Support IT (DSI) — mini-projet 7, sujet 2.
Auteurs : ARIFET Oussema et BEN ALI Anis.

---

## 1. Service étudié et objectif

- **Service** : support IT de la DSI (Direction des Systèmes d'Information), dont l'outil de ticketing est GLPI.
- **Objectif** : recueillir l'avis des utilisateurs du support pour identifier les facteurs qui influencent leur satisfaction, analyser leurs perceptions, puis prédire et expliquer la satisfaction (étapes 2 à 4).
- **Choix métier assumé** : le support est un service humain, pas une application. Facilité d'utilisation, navigation, design, sécurité perçue et accessibilité ne sont donc pas couverts ; des critères propres au support sont ajoutés (communication, suivi, salles de réunion, réseau, matériel).

---

## 2. Questionnaire

- **Outil** : formulaire Microsoft Forms « Questionnaire de satisfaction – Support IT (DSI) », réponses exportées vers Excel.
- **14 questions** : profil (Q1), fréquence de recours (Q2), canal le plus utilisé (Q3), 8 critères notés (Q4 à Q11), satisfaction globale (Q12), intention de réutilisation (Q13), commentaire libre (Q14).
- **Échelle commune (Q4 à Q12)** : `1 - Très insatisfait`, `2 - Insatisfait`, `3 - Neutre`, `4 - Satisfait`, `5 - Très satisfait`.
- **Questions à choix** : profil (3 options), fréquence (4 options), canal (4 options), réutilisation (4 options).
- **Caractère obligatoire des questions** : Q1 à Q13 obligatoires, Q14 facultative.
- Détail complet et correspondance avec la liste du sujet : `questionnaire/questionnaire.md`.

---

## 3. Variables retenues

- **Features (11)** : `profil`, `frequence`, `canal` et 8 critères (`prise_en_charge`, `resolution`, `communication`, `suivi`, `salles_reunion`, `reseau`, `materiel`, `qualite_support`).
- **Cible** : `cible = 1` si `satisfaction` ≥ 4 (satisfait), `0` si `satisfaction` ≤ 3 (les neutres sont classés « non satisfait »).
- **Exclues des features** : `satisfaction`, `reutilisation`, `commentaire` (et `cible`).
- **Anti-fuite** : `satisfaction` définit la cible et `reutilisation` en est une conséquence ; les utiliser comme features reviendrait à donner la réponse au modèle.
- `qualite_support` est conservée provisoirement (forte corrélation, environ 0,82, avec `satisfaction`) : décision finale en M3 par test avec/sans.

---

## 4. Collecte et stockage

```
Form (en ligne)
  -> export Excel brut (data/raw/, non versionné, 712 réponses)
  -> src/prepare.py : renommage, anonymisation, encodage, validation, dédoublonnage, cible
  -> data/processed/dataset_complet.csv (711 lignes x 15 colonnes, anonymisé)
```

- 712 lignes exportées, 1 doublon exact supprimé : **711 réponses**.
- **Anonymisation** : colonnes d'identité (ID, Nom et Prénom) supprimées ; fichier brut ignoré par `.gitignore` ; aucun secret GLPI dans le dépôt.
- Régénération : `.venv\Scripts\python src/prepare.py`.
- Population ciblée et effectif : développeurs, chefs de projet, managers fonctionnels, collaborateurs de l'entreprise ; effectif de référence de 1500 collaborateurs.
- Mode de diffusion : e-mail, Teams et contact direct.
- Période : du 09/11/2026 10h00 au 13/11/2026 18h00 (4 jours et 8 heures).
- Répondants / taux de réponse : 712 réponses pour un effectif de référence de 1500 collaborateurs ; le formulaire n'ayant pas été transmis à tous, le taux de réponse réel n'est pas calculable (population effectivement contactée non connue).
- Lien avec GLPI : le formulaire est le questionnaire de satisfaction du support IT, dont l'outil de ticketing est GLPI.
- Origine des réponses : collaborateurs de l'entreprise (collecte réelle auprès d'utilisateurs).
- Lien du formulaire : https://forms.cloud.microsoft/Pages/ResponsePage.aspx?id=CqLHkEvzv0C8SLklO29dICMp3KiCvCZOm0v89J1XlWhUQzNCUTFZWlREMlc3RUNCTUpCQUU4TFNCRC4u
- Détail : `questionnaire/collecte.md`.

---

## 5. Premier ensemble de réponses

Source : `reports/stats_descriptives.md` (généré par `src/stats_descriptives.py`).

- **711 réponses** (après suppression du doublon exact). Taux de réponse réel non calculable (formulaire non transmis à l'ensemble des 1500 collaborateurs).
- **Profil** : Développeur 533 (75,0 %), Chef de projet 121 (17,0 %), Manager fonctionnel 57 (8,0 %).
- **Fréquence** : environ une fois par mois 273 (38,4 %), environ une fois par semaine 201 (28,3 %), rarement 127 (17,9 %), plusieurs fois par semaine 110 (15,5 %).
- **Canal le plus utilisé** : Portail GLPI 344 (48,4 %), E-mail 169 (23,8 %), Téléphone / Teams 157 (22,1 %), Sur place 41 (5,8 %).
- **Satisfaction** : 1 = 8 (1,1 %), 2 = 72 (10,1 %), 3 = 253 (35,6 %), 4 = 277 (39,0 %), 5 = 101 (14,2 %).
- **Cible** : satisfait (≥ 4) 378 (53,2 %), non satisfait (≤ 3) 333 (46,8 %).
- **Critères (moyenne sur 5)** : communication 3,73, prise en charge 3,64, matériel 3,60, qualité du support 3,57, suivi 3,46, résolution 3,37, salles de réunion 3,33, réseau 3,26.
- **Commentaires libres** : 350 non vides sur 711, dont 35 distincts.

![Profil, fréquence et canal](figures/m1_profil_frequence_canal.png)

![Distribution de la satisfaction](figures/m1_satisfaction.png)

---

## 6. Limites et suite (M2)

- **Limites** :
  - commentaires peu variés (35 textes distincts pour 350 non vides) : analyse textuelle limitée, à ne pas surinterpréter ;
  - échantillon de convenance, représentativité non établie (formulaire non transmis à tous les 1500 collaborateurs, taux de réponse réel non calculable) ;
  - neutres (note 3) classés « non satisfait » : choix de modélisation à justifier dans le rapport.
- **Suite (M2, analyse et visualisation)** : indicateurs par critère, distribution de la satisfaction, corrélations (Spearman) et colinéarité, comparaisons par profil.
- Informations restant à compléter : liste complète dans `questionnaire/collecte.md`, section 6.
