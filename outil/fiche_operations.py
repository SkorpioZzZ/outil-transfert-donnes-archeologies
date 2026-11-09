"""Remplissage des colonnes A à S dans une COPIE du modèle Opérations.

Le modèle n'est jamais modifié : on l'ouvre, on écrit les valeurs,
et on enregistre sous un nouveau nom. Les autres colonnes (T et
au-delà) ne sont pas touchées.
"""
from openpyxl import load_workbook


def numero_objet(code_operation, numero_ligne, chiffres):
    """Ex. : ('12345', 123, 5) -> '12345-00123'."""
    return f"{code_operation}-{numero_ligne:0{chiffres}d}"


def ligne_operations(point, op):
    """Construit les 19 valeurs des colonnes A à S, dans l'ordre."""
    parcelle = " ".join(str(v) for v in (point["section"], point["parcelle"]) if v)
    return [
        op["code_operation"],         # A code_OA_NAT
        op["region"],                 # B region
        op["departement"],            # C departement
        point["insee"],               # D numero_INSEE_commune
        point["commune"],             # E commune
        point["adresse"],             # F adresse_OA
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
        op["date_debut_terrain"],     # Q date_debut_terrain
        op["date_fin_terrain"],       # R date_fin_terrain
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
            feuille.cell(row=debut + i, column=col, value=valeur)

    classeur.save(chemin_sortie)
