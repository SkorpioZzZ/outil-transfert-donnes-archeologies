"""Crée des fichiers de test.

- qgis_test.xlsx : 10 lignes INVENTÉES (lieux-dits, parcelles et
  coordonnées fictifs, aucune donnée réelle). Seules les communes sont
  réelles, pour que la table INSEE les reconnaisse. Certaines lignes
  servent à vérifier les alertes (lieu-dit qui ressemble à une adresse,
  roche indéterminée, métal/verre rempli, coordonnées manquantes,
  identifiant_objet en double ou vide).
- modele_operations_test.xlsx : imitation du modèle Opérations
  (en-têtes A à S en rouge + quelques colonnes suivantes).
"""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font

ICI = Path(__file__).parent

ENTETES_QGIS = ["identifiant_objet", "commune", "lieu-dit cadastral", "section", "parcelle",
    "silex", "scorie", "quartzite", "microquartzite/calcédoine", "grès Armoricain",
    "grès lustré", "ultramylonite", "Cataclasite de Mikaël", "meulière", "dolérite",
    "fibrolite", "quartz", "jaspe", "phtanite", "roche indéterminée", "céramique",
    "métal/verre", "Lat DD,ddddd°", "Long DD,ddddd°", "n° lot",
    " pièces/ lot sans céram ni scorie", "nombre céram/scories/métal",
    "description des pièces", "armarure", "nucléus", "outil", "lamino-lamellaire",
    "nombre objets", "exogène", "nb exo", "vu par", "paléo", "méso", "néo", "proto ",
    "antique", "médiéval/moderne", "nombre par époque "]

# (commune, lieu-dit, section, parcelle, {matériau: quantité}, lat, lon)
LIGNES = [
    ("Bodilis", "Lieu-dit Alpha", "AA-1", 10, {"quartz": 1}, 48.51234, -4.21567),
    ("Bodilis", "Lieu-dit Alpha", "AA-1", 10, {"silex": 1}, 48.51240, -4.21575),
    ("Bodilis", "Lieu-dit Beta", "AB-1", 20, {"céramique": 1}, 48.53012, -4.15408),
    ("Bodilis", "Lieu-dit Beta", "AB-1", 20, {"silex": 1, "céramique": 2}, 48.53050, -4.15330),
    ("Bodilis", "Lieu-dit Gamma", "AB-1", 30, {"microquartzite/calcédoine": 3, "roche indéterminée": 1}, 48.44871, -4.06922),
    ("Bodilis", "12 chemin du Test", "AB-1", 40, {"silex": 1}, 48.44890, -4.06810),
    ("Bodilis", "Lieu-dit Alpha", "AC-1", 50, {"silex": 1}, 48.57702, -4.27045),
    ("La Roche Maurice", "Lieu-dit Delta", "B-1", 60, {"silex": 1, "céramique": 2}, 48.42318, -4.10276),
    ("La Roche Maurice", "Lieu-dit Delta", "B-1", 70, {"silex": 1}, 48.42345, -4.10190),
    # Ligne pour tester les alertes : métal/verre rempli, pas de coordonnées.
    ("Bodilis", "Test", "AA-1", 1, {"métal/verre": 1}, None, None),
]

# identifiant_objet de chaque ligne (inventés). La ligne 9 reprend celui
# de la ligne 8 (alerte doublon), la ligne 10 n'en a pas (alerte vide).
IDENTIFIANTS = [f"123456-{n:05d}" for n in range(1, 9)] + ["123456-00008", None]

ENTETES_OPERATIONS = ["code_OA_NAT", "region", "departement", "numero_INSEE_commune",
    "commune", "adresse_OA", "parcelle(s)", "X", "Y", "nom de l'operation",
    "type d'operation", "nom_responsable", "prenom_responsable", "organisme/operateur",
    "arrêté", "annee d'operation", "date_debut_terrain", "date_fin_terrain",
    "proprietaires", "adresse_proprietaire", "telephone", "mail", "periodes",
    "nombre de caisses"]


def creer():
    wb = Workbook()
    ws = wb.active
    ws.append(ENTETES_QGIS)
    for identifiant, (commune, lieu, section, parcelle, materiaux, lat, lon) in zip(IDENTIFIANTS, LIGNES):
        ligne = [None] * len(ENTETES_QGIS)
        ligne[0] = identifiant
        ligne[1:5] = [commune, lieu, section, parcelle]
        for nom, qte in materiaux.items():
            ligne[ENTETES_QGIS.index(nom)] = qte
        ligne[22], ligne[23] = lat, lon
        ws.append(ligne)
    wb.save(ICI / "qgis_test.xlsx")

    wb = Workbook()
    ws = wb.active
    ws.append(ENTETES_OPERATIONS)
    for col in range(1, 20):
        ws.cell(row=1, column=col).font = Font(color="FF0000", bold=True)
    ws.append(["(ligne d'exemple du modèle)"] + [None] * 18 + ["à conserver"] * 5)
    wb.save(ICI / "modele_operations_test.xlsx")


if __name__ == "__main__":
    creer()
    print("Fichiers de test créés.")
