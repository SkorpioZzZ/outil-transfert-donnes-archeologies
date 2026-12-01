# Outil de transfert de données archéologiques

Outil Python qui transforme un relevé de terrain exporté de **QGIS** en documents prêts à l'emploi pour une association d'archéologie : **fiche d'inventaire Excel**, **étiquettes PDF à imprimer** et **rapport d'anomalies**.

Il remplace une saisie manuelle longue et source d'erreurs : environ 3 500 lignes par an à recopier, avec conversion de coordonnées, codes INSEE et classification des matériaux.

> Projet réel, développé pour une association et testé par ses utilisateurs au fil des versions.

---

## Le problème

Lors d'une prospection archéologique, chaque point de ramassage est relevé dans QGIS : position GPS, commune, parcelle, matériaux trouvés (silex, céramique, quartz…). Ensuite, il faut :

1. remplir une **fiche Opérations** au format imposé, avec des coordonnées en **Lambert 93** (le système officiel en France) alors que le GPS donne du **WGS84** ;
2. imprimer une **étiquette** par sac de mobilier, avec la commune, le lieu-dit, le numéro d'objet, la classe du thésaurus et les coordonnées ;
3. repérer les erreurs de saisie (coordonnées manquantes, doublons, commune inconnue…).

Fait à la main, c'est long, et une erreur de recopie se retrouve sur l'étiquette et dans l'inventaire.

## Ce que fait l'outil

```
fichier QGIS (.xlsx)  ─┐
                       ├─►  fiche_operations.xlsx   colonnes A à S remplies
modèle Opérations      │    etiquettes.pdf          21 étiquettes 60 × 40 mm par A4
(.xlsx)               ─┘    rapport_alertes.txt     tout ce qui demande une vérification
```

- **Conversion WGS84 → Lambert 93** (EPSG:4326 → EPSG:2154) avec `pyproj`.
- **Remplissage de la fiche Opérations** dans une *copie* du modèle : colonnes A à S, dates au vrai format date d'Excel, colonnes suivantes intactes.
- **Code INSEE** déduit du nom de la commune, **classe du thésaurus** déduite des matériaux présents.
- **Étiquettes PDF** de 60 × 40 mm, 21 par page A4, avec traits de découpe.
- **Rapport d'alertes** : coordonnées manquantes ou hors zone, identifiant vide ou en double, deux points au même endroit, commune inconnue, matériau sans classe, texte trop long pour l'étiquette, etc.
- **Interface graphique** simple (tkinter) pour un utilisateur non développeur, ou **ligne de commande**.

Principes retenus :

- **Les fichiers d'origine ne sont jamais modifiés.**
- **Aucun résultat n'est écrasé** : chaque lancement crée un nouveau dossier daté.
- **Aucune erreur silencieuse** : une donnée douteuse ne bloque pas le traitement, mais elle est signalée dans le rapport.

## Stack technique

| Besoin | Outil | Pourquoi |
|---|---|---|
| Lire et écrire les fichiers Excel | `openpyxl` | Lit et modifie les `.xlsx` sans Excel, en conservant la mise en forme du modèle |
| Conversion de coordonnées | `pyproj` | S'appuie sur PROJ, la bibliothèque de référence utilisée aussi par QGIS, plutôt qu'une formule recodée à la main |
| Étiquettes | `reportlab` | Un PDF s'imprime à l'identique sur n'importe quel ordinateur, au millimètre près |
| Interface | `tkinter` | Fourni avec Python : rien de plus à installer pour l'utilisateur |

Langage : Python (testé avec Python 3.10).

## Installation

```bash
git clone https://github.com/SkorpioZzZ/outil-transfert-donnes-archeologies.git
cd outil-transfert-donnes-archeologies

python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows
.venv\Scripts\activate

pip install -r requirements.txt
```

## Essai rapide avec les données de test

Le dossier `donnees_test/` contient un script qui génère un faux relevé QGIS et un faux modèle Opérations (**données inventées**, aucune donnée réelle). Ce jeu contient volontairement des erreurs (doublon, coordonnées manquantes, matériau sans classe…) pour montrer le rapport d'alertes.

```bash
python donnees_test/creer_donnees_test.py
python main.py donnees_test/qgis_test.xlsx donnees_test/modele_operations_test.xlsx
```

Résultat attendu :

```
10 lignes traitées, 20 alertes.
Résultats dans : .../sorties/AAAA-MM-JJ_HHhMMmSSs
```

## Utilisation

### Avec l'interface graphique

```bash
python interface.pyw
```

1. Choisir le fichier QGIS, puis le modèle Opérations.
2. Cliquer sur **Lancer**.
3. Cliquer sur **Ouvrir le dossier des résultats**.

En cas de problème (fichiers inversés, fichier encore ouvert dans Excel, fichier qui n'est pas un `.xlsx`…), un message clair en français s'affiche au lieu d'une erreur Python.

**Sous Windows, lancement par double-clic** sur `interface.pyw` (sans fenêtre de console). Il faut alors :
- installer Python depuis [python.org](https://www.python.org/) en gardant cochées les options « tcl/tk and IDLE » et « py launcher » ;
- installer les bibliothèques avec le Python du système, car le double-clic n'utilise pas l'environnement virtuel : `py -m pip install -r requirements.txt`.

### En ligne de commande

```bash
python main.py <fichier_QGIS.xlsx> <modele_operations.xlsx>
```

### Fichiers produits

Chaque lancement crée un dossier `sorties/AAAA-MM-JJ_HHhMMmSSs/` contenant :

| Fichier | Contenu |
|---|---|
| `fiche_operations.xlsx` | Copie du modèle, une ligne par point, colonnes A à S remplies |
| `etiquettes.pdf` | Une étiquette par point, 60 × 40 mm, 21 par page A4 |
| `rapport_alertes.txt` | Nombre de lignes traitées et liste des points à vérifier |

## Configuration

Tout ce qui dépend de l'opération est dans `config.json`, pas dans le code :

- informations communes à l'opération (code d'opération, arrêté, région, responsable, dates de terrain…) ;
- table **commune → code INSEE** ;
- table **matériau → classe du thésaurus** (`null` = pas de classe connue : la case reste vide et une alerte est émise) ;
- précision des coordonnées Lambert 93 (`0` = arrondi au mètre) ;
- ligne d'en-tête du modèle Opérations.

Pour une nouvelle opération ou une nouvelle commune, on modifie ce fichier, sans toucher au code.

### Colonnes attendues dans le fichier QGIS

Les colonnes sont retrouvées **par leur nom** et non par leur position : l'ordre peut changer, et la casse, les tirets et les espaces en trop sont ignorés.

| Colonne | Obligatoire |
|---|---|
| `commune` | oui |
| `lieu-dit cadastral` | oui |
| `section`, `parcelle` | oui |
| `lat dd,ddddd°`, `long dd,ddddd°` (WGS84, virgule ou point accepté) | oui |
| `identifiant_objet` (ex. `123456-00001`) | non : vide = alerte |
| `proprietaires` | non : absente = alerte |
| une colonne par matériau (`silex`, `céramique`…) contenant une quantité | non |

## Structure du projet

```
├── main.py                   enchaîne les étapes : traiter() + lancement en ligne de commande
├── interface.pyw             fenêtre tkinter, appelle traiter() et traduit les erreurs
├── config.json               paramètres de l'opération, tables INSEE et thésaurus
├── requirements.txt
├── outil/
│   ├── lecture_qgis.py       lecture du QGIS, contrôles, INSEE et classes, alertes
│   ├── conversion.py         WGS84 → Lambert 93
│   ├── fiche_operations.py   vérification du modèle et remplissage des colonnes A à S
│   ├── etiquettes.py         mise en page des étiquettes PDF, détection des textes tronqués
│   └── rapport.py            écriture du rapport d'alertes
└── donnees_test/
    └── creer_donnees_test.py génère un jeu de données fictif
```

Le traitement (`main.traiter()`) est séparé de l'interface : la ligne de commande et la fenêtre graphique appellent exactement la même fonction.

## Points techniques notables

- **Ordre des coordonnées** : EPSG:4326 attend normalement (latitude, longitude). Le transformateur est créé avec `always_xy=True` pour travailler toujours en (longitude, latitude) et éviter une inversion silencieuse.
- **Contrôle du modèle avant traitement** : si l'utilisateur choisit le mauvais fichier comme modèle, l'outil s'arrête avant de créer quoi que ce soit, au lieu de produire une fiche fausse.
- **Nombres lus depuis Excel** : un `52` stocké en `52.0` est réécrit `52` dans les numéros de parcelle.
- **Textes trop longs** : un texte qui dépasse la largeur de l'étiquette est raccourci et signalé dans le rapport.
- **Robustesse côté utilisateur** : avec un double-clic sous Windows, il n'y a pas de console. Si une bibliothèque manque, une fenêtre d'erreur s'affiche quand même.

## État du projet

Version en cours de test par l'association (livraison prévue en janvier 2027). Quelques paramètres restent à confirmer par l'association et sont marqués `A_CONFIRMER` dans `config.json` (code d'opération, numéro d'arrêté) : l'outil fonctionne sans eux et les signale dans le rapport.

Les données réelles de l'association ne sont pas publiées dans ce dépôt.

## Auteur

Alex — [@SkorpioZzZ](https://github.com/SkorpioZzZ)
