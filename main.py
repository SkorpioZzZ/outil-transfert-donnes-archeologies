"""Point d'entrée de l'outil.

Utilisation :
    python main.py <fichier_QGIS.xlsx> <modele_operations.xlsx>

Résultat : un nouveau dossier daté dans « sorties/ », contenant la fiche
Opérations remplie, les étiquettes en PDF et le rapport d'alertes.
Les fichiers d'origine ne sont jamais modifiés.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

from outil.lecture_qgis import lire_qgis
from outil.conversion import vers_lambert93
from outil.fiche_operations import remplir_fiche, numero_objet
from outil.etiquettes import generer_etiquettes
from outil.rapport import ecrire_rapport

DOSSIER = Path(__file__).parent


def main(chemin_qgis, chemin_modele):
    config = json.loads((DOSSIER / "config.json").read_text(encoding="utf-8"))
    op = config["operation"]

    points, alertes = lire_qgis(chemin_qgis, config)

    for cle in ["code_operation", "numero_arrete"]:
        if op[cle] == "A_CONFIRMER":
            alertes.insert(0, ("Général", f"« {cle} » n'est pas renseigné dans config.json."))

    decimales = config["coordonnees"]["decimales"]
    chiffres = config["numerotation"]["chiffres_numero_ligne"]
    etiquettes = []
    for p in points:
        if p["lat"] is not None and p["lon"] is not None:
            p["x"], p["y"] = vers_lambert93(p["lat"], p["lon"], decimales)
        else:
            p["x"] = p["y"] = None
        etiquettes.append({
            "ref": f"Ligne {p['numero_ligne']}",
            "insee": p["insee"] or "?",
            "commune": p["commune"],
            "lieu_dit": p["lieu_dit"],
            "code_operation": op["code_operation"],
            "arrete": op["numero_arrete"],
            "annee": op["annee"],
            "responsable": op["nom_responsable"],
            "classes": p["classes"],  # vide si aucune classe connue (alerte dans le rapport)
            "numero_objet": numero_objet(op["code_operation"], p["numero_ligne"], chiffres),
            "x": p["x"] if p["x"] is not None else "?",
            "y": p["y"] if p["y"] is not None else "?",
        })

    # Dossier de sortie daté : jamais d'écrasement d'un résultat précédent.
    sortie = DOSSIER / "sorties" / datetime.now().strftime("%Y-%m-%d_%Hh%Mm%Ss")
    sortie.mkdir(parents=True)

    remplir_fiche(chemin_modele, sortie / "fiche_operations.xlsx", points, config)
    # Les alertes « texte tronqué » sont ajoutées avant d'écrire le rapport.
    alertes += generer_etiquettes(str(sortie / "etiquettes.pdf"), etiquettes)
    ecrire_rapport(sortie / "rapport_alertes.txt", alertes, len(points))

    print(f"{len(points)} lignes traitées, {len(alertes)} alertes.")
    print(f"Résultats dans : {sortie}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
