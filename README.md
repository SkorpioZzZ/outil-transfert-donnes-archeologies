# Outil fiches Opérations et étiquettes (prototype)

Transforme le fichier QGIS en fiche Opérations (colonnes A à S) et en étiquettes PDF.
**Prototype de test** : plusieurs règles sont encore à confirmer par le client (voir plus bas).

## Installation (une seule fois)

```
pip install -r requirements.txt
```

## Utilisation

```
python main.py <fichier_QGIS.xlsx> <modele_operations.xlsx>
```

Test avec les fichiers fournis :

```
python donnees_test/creer_donnees_test.py
python main.py donnees_test/qgis_test.xlsx donnees_test/modele_operations_test.xlsx
```

Chaque lancement crée un dossier daté dans `sorties/` avec :
- `fiche_operations.xlsx` : copie du modèle, colonnes A à S remplies ;
- `etiquettes.pdf` : 16 étiquettes par A4, traits de découpe en pointillés ;
- `rapport_alertes.txt` : tout ce qui demande une vérification humaine.

Les fichiers d'origine ne sont jamais modifiés.

## Organisation

| Fichier | Rôle |
|---|---|
| `config.json` | Paramètres de l'opération, codes INSEE, classes du thésaurus |
| `main.py` | Enchaîne les étapes |
| `outil/lecture_qgis.py` | Lit le QGIS, détermine INSEE et classes, produit les alertes |
| `outil/conversion.py` | WGS84 → Lambert 93 (pyproj) |
| `outil/fiche_operations.py` | Remplit A à S, calcule le numéro d'objet |
| `outil/etiquettes.py` | Dessine les étiquettes en PDF |
| `outil/rapport.py` | Écrit le rapport d'alertes |

## Hypothèses à confirmer

- Code d'opération et arrêté : à saisir dans `config.json`.
- Numéro de ligne = rang de la ligne dans le QGIS (1re ligne de données = 1).
- Adresse et propriétaires : lus dans des colonnes « adresse » et « proprietaires » du QGIS si elles existent.
- Parcelle(s) : « section parcelle » (ex. « ZD-1 52 »).
- Coordonnées arrondies au mètre.
- Codes INSEE de Bodilis et La Roche-Maurice : à vérifier.
- Roche indéterminée, scorie, métal/verre : classe inconnue → alerte.
- La conversion Lambert 93 doit être comparée au convertisseur de l'IGN sur quelques points.
