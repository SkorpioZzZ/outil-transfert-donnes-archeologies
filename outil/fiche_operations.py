"""Remplissage des colonnes A à S dans une COPIE du modèle Opérations.

Le modèle n'est jamais modifié : on l'ouvre, on écrit les valeurs,
et on enregistre sous un nouveau nom. Les autres colonnes (T et
au-delà) ne sont pas touchées.
"""
from datetime import datetime

from openpyxl import load_workbook

# Colonnes Q et R : dates de terrain, au même format que dans le modèle.
COLONNES_DATES = (17, 18)
FORMAT_DATE = "DD/MM/YYYY"


def en_date(texte):
    """« 01/01/2027 » (config.json) -> vraie date, pour qu'Excel puisse
    la trier et la calculer comme les dates du modèle."""
    return datetime.strptime(texte, "%d/%m/%Y").date()


def verifier_modele(chemin_modele):
    """Refuse un fichier qui n'est pas le modèle Opérations (par exemple le
    QGIS choisi par erreur), au lieu de produire une fiche fausse sans rien
    dire. On regarde seulement la cellule A1, première colonne du modèle."""
    classeur = load_workbook(chemin_modele, read_only=True)
    a1 = classeur.worksheets[0]["A1"].value
    classeur.close()
    if str(a1 or "").strip() != "code_OA_NAT":
        raise ValueError("Ce fichier n'est pas le modèle Opérations "
                         "(A1 devrait être code_OA_NAT).")


def en_texte(valeur):
    """Excel stocke souvent les nombres en décimal : 52 est lu 52.0.
    Un nombre entier s'écrit donc sans « .0 » ; un texte est gardé tel quel."""
    if isinstance(valeur, float) and valeur.is_integer():
        return str(int(valeur))
    return str(valeur)


def ligne_operations(point, op):
    """Construit les 19 valeurs des colonnes A à S, dans l'ordre."""
    parcelle = " ".join(en_texte(v) for v in (point["section"], point["parcelle"]) if v)
    return [
        op["code_operation"],         # A code_OA_NAT
        op["region"],                 # B region
        op["departement"],            # C departement
        point["insee"],               # D numero_INSEE_commune
        point["commune"],             # E commune
        op["adresse_OA"],             # F adresse_OA
        parcelle,                     # G parcelle(s)
        point["x"],                   # H X (Lambert 93)
        point["y"],                   # I Y (Lambert 93)
        op["nom_operation"],          # J nom de l'operation
        op["type_operation"],         # K type d'operation
        op["nom_responsable"],        # L nom_responsable
        op["prenom_responsable"],     # M prenom_responsable
        op["organisme"],              # N organisme/operateur
        op["numero_arrete"],          # O arrêté
        op["annee"],                  # P annee d'operation
        en_date(op["date_debut_terrain"]),  # Q date_debut_terrain
        en_date(op["date_fin_terrain"]),    # R date_fin_terrain
        point["proprietaires"],       # S proprietaires
    ]


def remplir_fiche(chemin_modele, chemin_sortie, points, config):
    classeur = load_workbook(chemin_modele)
    feuille = classeur.worksheets[0]
    debut = config["fiche_operations"]["premiere_ligne_donnees"]

    # On efface les colonnes A à S des anciennes lignes de données
    # (la ligne d'exemple du modèle), sans toucher aux autres colonnes.
    for ligne in range(debut, feuille.max_row + 1):
        for col in range(1, 20):
            feuille.cell(row=ligne, column=col).value = None

    for i, point in enumerate(points):
        for col, valeur in enumerate(ligne_operations(point, config["operation"]), start=1):
            cellule = feuille.cell(row=debut + i, column=col, value=valeur)
            if col in COLONNES_DATES:
                # Sans ce format, openpyxl afficherait « 2027-01-01 ».
                cellule.number_format = FORMAT_DATE

    classeur.save(chemin_sortie)
