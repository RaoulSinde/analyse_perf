# analyse_perf

Solveur Python pour l'examen d'analyse de performance (Master 222, Dauphine).
Un seul fichier : `analyse_perf.py`. Python standard uniquement (`math`),
compatible NumWorks (MicroPython).

## Injection sur la NumWorks

1. Brancher la calculatrice en USB.
2. Aller sur [my.numworks.com/python](https://my.numworks.com/python).
3. Glisser `analyse_perf.py` dans « Mes scripts ».
4. Sur la calculatrice : application Python → ouvrir le script → Exécuter.

**Attention mode examen :** si le professeur impose le mode examen,
l'activation efface les scripts Python, y compris celui-ci. Dans ce cas
le programme sert à réviser et à s'entraîner ce soir, pas en salle.
Demander au professeur avant l'examen si le mode examen est exigé.

## Scripts par module (dossier `modules/`)

Le même code existe aussi découpé en 8 scripts indépendants, un par
menu — chacun contient ses propres fonctions utilitaires et ne dépend
d'aucun autre fichier. Sur la NumWorks, injecter seulement le(s)
script(s) utile(s) : plus rapide à ouvrir que le fichier complet.

| Fichier | Contenu |
| --- | --- |
| `modules/1_valeurs_change.py` | Valeurs, change & perfs |
| `modules/2_fonds_flux.py` | Fonds avec flux (TWR, Dietz, TRI) |
| `modules/3_portefeuille_brinson.py` | Portefeuille & attribution Brinson |
| `modules/4_chainage_grap.py` | Chaînage multi-périodes (GRAP) |
| `modules/5_hedge.py` | Performance hedgée |
| `modules/6_titres_frais.py` | Titres & frais |
| `modules/7_ratios_risque.py` | Ratios de risque |
| `modules/8_formules_cours.py` | Formules du cours |

Après chaque calcul, le script propose « Nouveau calcul ? 1=oui,
0=quitter ».

## Quel menu pour quel exercice

| Menu | À utiliser pour |
| --- | --- |
| 1. Valeurs, change & perfs | Taux EUR/USD (variation absolue, taux de variation, coefficient multiplicateur, indice-chaîne), conversion de perfs Euro ↔ Dollar, cumul, annualisation, écarts arithmétique / géométrique |
| 2. Fonds avec flux | TWR, parts / VL, Dietz simple et modifié, TRI (MWR), frais brut/net |
| 3. Portefeuille & attribution | Poids, poches, contributions, attribution Brinson-Fachler (2 effets, celle du cours) et Brinson-Hood-Beebower (3 effets) |
| 4. Chaînage multi-périodes | Chaînage GRAP des effets d'attribution sur N périodes, chaînage des contributions |
| 5. Perf. hedgée | Couverture de change : forward, taux d'intérêt, cross-currency basis |
| 6. Titres & frais | Action (PR / DY / TR), obligation (CPR / IR / TR), frais brut ↔ net |
| 7. Ratios de risque | Sharpe, Information Ratio, tracking error, alpha de Jensen, bêta |
| 8. Formules du cours | Circularité d'indice, inversion de change, règle TWR vs MWR, BHR et performance log, portefeuilles notionnels Q1-Q4, annualisation GIPS, rappel de toutes les formules, performance d'un sous-ensemble (rebasage des poids) |

## Conventions de saisie (MicroPython / NumWorks)

Le script tourne en MicroPython sur NumWorks : **on ne laisse jamais
une saisie vide** (EXE seul ne fonctionne pas comme validation vide).
À la place :
- **Séries** : le script demande d'abord le nombre d'éléments
  (« Nombre de valeurs », « Nombre de classes », « Nombre de dates »),
  puis les valeurs une par une.
- **Valeurs par défaut** : explicites — « 1=garder, 0=saisir » pour
  VL0 = 100 ou y = nombre de périodes, « 0 si aucun » pour les flux,
  dividendes et coupons (on tape 0).
- **Valeurs optionnelles** : « 1=oui, 0=non » (Rf, sigma, benchmark…).
- **Rb = Rp** : si Wb = 0, le script prend Rp sans demander Rb.
- **Pauses** : taper `1` puis EXE (jamais EXE seul).
- Les performances et les taux s'entrent **en %** (ex. `10` pour 10 %), sauf le
  bêta qui s'entre en nombre simple (ex. `1,2`).
- La virgule française est acceptée (`-3,47` comme `-3.47`), ainsi que les
  fractions (`31/92`).
- Menu 2 : saisir le flux à la date de valorisation, investi après celle-ci
  (cas du tableau : V 30/11 = 1 200 000 € avant l'apport de 1 000 000 €).
- Menu 1 : les perfs converties sont arrondies à 2 décimales avant chaînage,
  comme dans les tableaux du cours.

**Taille :** le fichier complet fait ~25 Ko, les 8 modules ~41 Ko au
total — la NumWorks accepte environ 42 Ko de scripts Python au total.
Injecter **soit** le fichier complet, **soit** quelques modules,
jamais les deux ensembles.

## Vérifié le 9 décembre 2026

Sur les exercices du cours (photos) :

- Change EUR/USD : indice final 0,9286, perfs Dollar 12,75 % / −11,27 % /
  −7,86 %, cumul Euro −0,73 %, écart géométrique cumulé −0,73 %.
  Écart géométrique année 1 = −1,79 % (le document manuscrit porte −1,73 %,
  qui est une erreur de recopie).
- Exercice 1 : TWR +6,25 %, Dietz simple −3,47 %, Dietz modifié −3,89 %,
  TRI −3,88 %.
- Brinson période 1 : allocation −0,13 %, sélection +1,20 %, total +1,07 %.
  Période 2 : allocation −0,23 %, sélection −0,23 %, total −0,46 %.
- Chaînage GRAP périodes 1+2 : allocation −0,39 %, sélection +0,79 %,
  total +0,41 %.
- Hedge ICE BofAML US Treasury : performance hedgée −1,15 % par les deux
  méthodes (forward et taux d'intérêt) — le +5,09 % de la synthèse
  NotebookLM est faux, ne pas l'apprendre.
- Menu 8 (formules du cours) : circularité, inversion de change
  (+7,10 % pour +5 % local et +2 % de change), règle TWR vs MWR, BHR
  (+8 % pour P0 = 100, P1 = 105, D1 = 3), Q1-Q4 Brinson (Q1 = 18,93 %,
  Q2 = 18,80 %, Q3 = 20,13 %, Q4 = 20,00 %, total +1,07 % sur la
  période 1), refus GIPS d'annualiser sous un an, performance d'un
  sous-ensemble par rebasage des poids (ex. Obligations + Actions
  période 1 : +20,43 %).
