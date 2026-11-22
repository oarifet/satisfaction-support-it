# Questionnaire de satisfaction – Support IT (DSI)

## 1. Contexte et objectif

- **Service numérique étudié** : le support IT de la DSI (Direction des Systèmes d'Information), dont les demandes sont traitées sous forme de tickets GLPI.
- **Objectif** : recueillir l'avis des utilisateurs du support afin d'identifier les facteurs qui influencent leur satisfaction, d'analyser leurs perceptions, puis de prédire et d'expliquer la satisfaction (étapes 2 à 4 du mini-projet).
- **Outil** : formulaire en ligne (Form) intitulé « Questionnaire de satisfaction – Support IT (DSI) », dont les réponses sont exportées vers Excel (voir `questionnaire/collecte.md` pour les modalités de collecte).
- **Caractère obligatoire des questions** : Q1 à Q13 obligatoires, Q14 (commentaire libre) facultative.

## 2. Les 14 questions

Échelle commune aux questions 4 à 11 (critères) et à la question 12 (satisfaction globale) : `1 - Très insatisfait`, `2 - Insatisfait`, `3 - Neutre`, `4 - Satisfait`, `5 - Très satisfait`.

| N° | Question (texte exact) | Type | Options de réponse | Obligatoire |
|---|---|---|---|---|
| 1 | Quel est votre profil ? | Choix unique | Chef de projet ; Développeur ; Manager fonctionnel | Oui |
| 2 | À quelle fréquence faites-vous appel au support IT (DSI) ? | Choix unique | Rarement ; Environ une fois par mois ; Environ une fois par semaine ; Plusieurs fois par semaine | Oui |
| 3 | Quel canal utilisez-vous le plus souvent pour contacter le support ? | Choix unique | E-mail ; Portail GLPI ; Sur place (bureau du support) ; Téléphone / Teams | Oui |
| 4 | Comment évaluez-vous : Temps de prise en charge de vos tickets ? | Échelle 1-5 | Échelle commune (1 à 5) | Oui |
| 5 | Comment évaluez-vous : Temps de résolution de vos tickets ? | Échelle 1-5 | Échelle commune (1 à 5) | Oui |
| 6 | Comment évaluez-vous : Communication du support (clarté, réactivité, courtoisie) ? | Échelle 1-5 | Échelle commune (1 à 5) | Oui |
| 7 | Comment évaluez-vous : Suivi de vos tickets (mises à jour, relances, clôture) ? | Échelle 1-5 | Échelle commune (1 à 5) | Oui |
| 8 | Comment évaluez-vous : Salles de réunion (équipement, disponibilité, fonctionnement) ? | Échelle 1-5 | Échelle commune (1 à 5) | Oui |
| 9 | Comment évaluez-vous : Qualité du réseau (Wi-Fi, LAN, VPN, stabilité) ? | Échelle 1-5 | Échelle commune (1 à 5) | Oui |
| 10 | Comment évaluez-vous : Qualité du matériel (PC, écrans, périphériques) ? | Échelle 1-5 | Échelle commune (1 à 5) | Oui |
| 11 | Comment évaluez-vous : Qualité globale du support ? | Échelle 1-5 | Échelle commune (1 à 5) | Oui |
| 12 | Quel est votre niveau de satisfaction globale vis-à-vis du support IT de la DSI ? | Échelle 1-5 | Échelle commune (1 à 5) | Oui |
| 13 | Referiez-vous appel au support IT pour un prochain besoin ? | Choix unique | Non, certainement pas ; Probablement pas ; Probablement ; Oui, certainement | Oui |
| 14 | Commentaire libre : points positifs, difficultés rencontrées ou suggestions d'amélioration. | Texte libre | Réponse libre | Non (facultative) |

## 3. Identité des répondants

Le formulaire demandait aussi l'identité du répondant (nom et prénom, ainsi qu'un identifiant d'export). Ces deux colonnes ne sont pas des questions d'analyse : elles sont **supprimées à la préparation des données** (`src/prepare.py`), et le fichier brut n'est ni versionné ni partagé. Le dataset livré est anonymisé.

## 4. Variables retenues

| Question | Variable | Rôle |
|---|---|---|
| 1 | `profil` | feature |
| 2 | `frequence` | feature |
| 3 | `canal` | feature |
| 4 | `prise_en_charge` | feature |
| 5 | `resolution` | feature |
| 6 | `communication` | feature |
| 7 | `suivi` | feature |
| 8 | `salles_reunion` | feature |
| 9 | `reseau` | feature |
| 10 | `materiel` | feature |
| 11 | `qualite_support` | feature (provisoire : décision finale en M3, test avec/sans, forte corrélation avec la satisfaction) |
| 12 | `satisfaction` | exclue des features : sert à construire la cible (`cible = 1` si satisfaction >= 4) ; conservée pour l'analyse |
| 13 | `reutilisation` | exclue (conséquence de la satisfaction, risque de fuite) |
| 14 | `commentaire` | exclue (texte libre, analysé séparément, hors modèle) |
| (dérivée) | `cible` | cible (satisfait = 1 / non satisfait = 0) |

Ces rôles sont cohérents avec `FEATURES` et `COLONNES_EXCLUES` de `src/prepare.py` et avec `data/dictionnaire_donnees.md`.

## 5. Correspondance avec la liste du sujet

| Élément du sujet | Question(s) couvrante(s) | Justification |
|---|---|---|
| Type de service utilisé | Q3 (canal de contact) | Approximation : le service étant unique (support IT), le type d'usage est capté par le canal utilisé (E-mail, Portail GLPI, sur place, Téléphone / Teams) |
| Fréquence d'utilisation | Q2 | Couvert directement |
| Facilité d'utilisation | Non couvert | Le support est un service humain, pas une application : choix métier assumé |
| Facilité de navigation | Non couvert | Idem : pas d'interface applicative à parcourir |
| Temps de réponse perçu | Q4 (prise en charge), Q5 (résolution) | Couvert par les temps de prise en charge et de résolution des tickets |
| Disponibilité du service | Q8 (salles), Q9 (réseau), Q10 (matériel) en partie | Couverture partielle via la disponibilité des salles et la stabilité du réseau |
| Design et interface | Non couvert | Service humain : choix métier assumé |
| Sécurité perçue | Non couvert | Hors périmètre du support étudié : choix métier assumé |
| Accessibilité | Non couvert | Service humain, pas d'application : choix métier assumé |
| Qualité du service | Q11 (qualité globale du support) | Couvert directement |
| Satisfaction globale | Q12 | Couvert directement (base de la cible) |
| Intention de réutilisation | Q13 | Couvert directement |
| Commentaire libre | Q14 | Couvert directement |
| Etc. : critères propres au support | Q6 (communication), Q7 (suivi), Q8 (salles de réunion), Q9 (réseau), Q10 (matériel) | Critères ajoutés, spécifiques à l'activité de la DSI |

La couverture de la liste du sujet est donc partielle : l'accent est mis sur la qualité de service du support (délais, communication, suivi) et sur les moyens techniques fournis (réseau, matériel, salles), plutôt que sur l'ergonomie d'une application.
