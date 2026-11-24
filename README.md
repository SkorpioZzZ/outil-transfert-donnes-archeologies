# Outil fiches Opérations et étiquettes (prototype)

Transforme le fichier QGIS en fiche Opérations (colonnes A à S) et en étiquettes PDF.
**Prototype de test** : plusieurs règles sont encore à confirmer par le client (voir plus bas).

## Installation (une seule fois)

```
pip install -r requirements.txt
```

## Utilisation

### Avec l'interface (double-clic)

Double-cliquer sur `interface.pyw`, choisir le fichier QGIS puis le modèle Opérations, cliquer sur « Lancer ». La fenêtre affiche le nombre de lignes et d'alertes ; le bouton « Ouvrir le dossier des résultats » ouvre le dossier daté. En cas de problème (fichiers inversés, fichier ouvert dans Excel…), un message en français s'affiche dans la fenêtre.

À vérifier sur le PC Windows de Michel (non confirmé qu'il soit sous Windows) :
1. Python installé depuis python.org, avec « tcl/tk and IDLE » et « py launcher » cochés (cochés par défaut) : ils fournissent tkinter et l'ouverture des `.pyw` par double-clic.
2. Bibliothèques installées une fois avec le Python du système (pas un `.venv`, car le double-clic utilise ce Python-là) : `py -m pip install -r requirements.txt`.
3. Le double-clic sur `interface.pyw` ouvre bien la fenêtre, sans console noire.

### En ligne de commande

```
python main.py <fichier_QGIS.xlsx> <modele_operations.xlsx>
```

Test avec les données de test (inventées, aucune donnée réelle) :

```
python donnees_test/creer_donnees_test.py
python main.py donnees_test/qgis_test.xlsx donnees_test/modele_operations_test.xlsx
```

Chaque lancement crée un nouveau dossier daté dans `sorties/` (rien n'est jamais écrasé) avec :
- `fiche_operations.xlsx` : copie du modèle, colonnes A à S remplies ;
- `etiquettes.pdf` : étiquettes de 60 × 40 mm, 21 par A4 (3 × 7), traits de découpe en pointillés ;
- `rapport_alertes.txt` : tout ce qui demande une vérification humaine.

Les fichiers d'origine ne sont jamais modifiés.

## Organisation

| Fichier | Rôle |
|---|---|
| `config.json` | Paramètres de l'opération, codes INSEE, classes du thésaurus |
| `main.py` | Enchaîne les étapes (`traiter()`), lancement en ligne de commande |
| `interface.pyw` | Fenêtre de choix des fichiers ; appelle `traiter()`, traduit les erreurs en français |
| `outil/lecture_qgis.py` | Lit le QGIS (dont l'identifiant d'objet), détermine INSEE et classes, produit les alertes |
| `outil/conversion.py` | WGS84 → Lambert 93 (pyproj) |
| `outil/fiche_operations.py` | Remplit A à S (dates Q et R en vraies dates Excel) |
| `outil/etiquettes.py` | Dessine les étiquettes en PDF, signale les textes tronqués |
| `outil/rapport.py` | Écrit le rapport d'alertes |

## Règles décidées par le client

- Étiquettes : 60 × 40 mm au maximum, autant que possible par A4 (21). Un texte trop long est tronqué et signalé dans le rapport.
- Numéro d'objet : lu dans la colonne `identifiant_objet` du QGIS, remplie par Laure (ex. 123456-00001). Case vide ou identifiant en double → alerte.
- Matériau sans classe dans le thésaurus (`null` dans `config.json`) : classe laissée vide sur l'étiquette, alerte dans le rapport.
- Dates de terrain (Q et R) : vraies dates Excel.

## Hypothèses à confirmer

- Code d'opération et arrêté : à saisir dans `config.json`.
- Adresse (colonne F) : « Basse vallée de l'Elorn » pour toute l'opération, réglée dans `config.json`.
- Propriétaires : lus dans une colonne « proprietaires » du QGIS si elle existe.
- Parcelle(s) : « section parcelle » (ex. « ZD-1 52 »).
- Coordonnées arrondies au mètre.
- Codes INSEE de Bodilis et La Roche-Maurice : à vérifier.
- La conversion Lambert 93 doit être comparée au convertisseur de l'IGN sur quelques points.
