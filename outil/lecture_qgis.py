"""Lecture du fichier QGIS (XLSX) et contrôle des données.

Chaque ligne du QGIS devient un dictionnaire « point ». Les problèmes
rencontrés ne bloquent pas le traitement : ils sont ajoutés à la liste
d'alertes, que l'utilisatrice lira dans le rapport.
"""
from openpyxl import load_workbook


def normaliser(texte):
    """Met un texte sous une forme comparable : minuscules, sans tirets
    ni espaces en trop. « La Roche-Maurice » et « la roche  maurice »
    deviennent tous les deux « la roche maurice »."""
    if texte is None:
        return ""
    texte = str(texte).lower().replace("-", " ")
    return " ".join(texte.split())


def nombre(valeur):
    """Convertit une cellule en nombre (accepte « 48,503 » ou 48.503).
    Renvoie None si la cellule est vide ou illisible."""
    if valeur is None or str(valeur).strip() == "":
        return None
    try:
        return float(str(valeur).replace(",", ".").strip())
    except ValueError:
        return None


def trouver_colonnes(entetes):
    """Associe chaque en-tête normalisé à son index de colonne.
    On cherche les colonnes par leur nom et non par leur position :
    si Laure ajoute ou déplace une colonne, l'outil continue de marcher."""
    return {normaliser(nom): i for i, nom in enumerate(entetes) if nom is not None}


def lire_qgis(chemin, config):
    classeur = load_workbook(chemin, read_only=True, data_only=True)
    feuille = classeur.worksheets[0]
    lignes = list(feuille.iter_rows(values_only=True))
    classeur.close()

    if not lignes:
        raise ValueError("Le fichier QGIS est vide.")

    colonnes = trouver_colonnes(lignes[0])
    alertes = []

    def cellule(ligne, nom):
        index = colonnes.get(normaliser(nom))
        return ligne[index] if index is not None and index < len(ligne) else None

    # Colonnes indispensables : sans elles, on arrête tout.
    obligatoires = ["commune", "lieu-dit cadastral", "section", "parcelle",
                    "lat dd,ddddd°", "long dd,ddddd°"]
    manquantes = [c for c in obligatoires if normaliser(c) not in colonnes]
    if manquantes:
        raise ValueError(f"Colonnes introuvables dans le QGIS : {', '.join(manquantes)}")

    # Adresse et propriétaires : on ne sait pas encore d'où ils viennent.
    for nom in ["adresse", "proprietaires"]:
        if normaliser(nom) not in colonnes:
            alertes.append(("Général", f"Pas de colonne « {nom} » dans le QGIS : "
                                       f"elle restera vide dans la fiche Opérations."))

    classes = config["classes_thesaurus"]
    points = []

    # enumerate(..., start=1) : la première ligne de données porte le numéro 1.
    for numero, ligne in enumerate(lignes[1:], start=1):
        if all(v is None or str(v).strip() == "" for v in ligne):
            continue  # ligne totalement vide : on l'ignore

        ref = f"Ligne {numero}"
        commune = cellule(ligne, "commune")
        lieu_dit = cellule(ligne, "lieu-dit cadastral")
        lat = nombre(cellule(ligne, "lat dd,ddddd°"))
        lon = nombre(cellule(ligne, "long dd,ddddd°"))

        # Numéro d'objet : saisi par Laure dans le QGIS (ex. 123456-00001),
        # il n'est plus calculé par l'outil.
        identifiant = cellule(ligne, "identifiant_objet")
        identifiant = str(identifiant).strip() if identifiant is not None else ""
        if not identifiant:
            alertes.append((ref, "« identifiant_objet » vide : numéro d'objet laissé vide."))

        # Coordonnées : présentes et plausibles pour la Bretagne.
        if lat is None or lon is None:
            alertes.append((ref, "Coordonnées manquantes ou illisibles."))
        elif not (47 <= lat <= 49 and -6 <= lon <= -1):
            alertes.append((ref, f"Coordonnées hors de la Bretagne ({lat}, {lon})."))

        # Code INSEE à partir du nom de la commune.
        insee = config["communes_insee"].get(normaliser(commune))
        if not insee:
            alertes.append((ref, f"Commune « {commune} » absente de la table INSEE."))

        # Un lieu-dit qui commence par un chiffre ressemble à une adresse.
        if lieu_dit and str(lieu_dit).strip()[:1].isdigit():
            alertes.append((ref, f"Le lieu-dit « {lieu_dit} » ressemble à une adresse."))

        # Classes du thésaurus à partir des colonnes de matériaux remplies.
        classes_ligne = []
        for materiau, classe in classes.items():
            if materiau.startswith("_"):
                continue
            quantite = nombre(cellule(ligne, materiau))
            if quantite:
                if classe is None:
                    alertes.append((ref, f"« {materiau} » présent : classe à choisir à la main."))
                elif classe not in classes_ligne:
                    classes_ligne.append(classe)
        if not classes_ligne:
            alertes.append((ref, "Aucune classe déterminée pour cette ligne."))

        points.append({
            "numero_ligne": numero,
            "identifiant": identifiant,
            "commune": commune,
            "insee": insee,
            "lieu_dit": lieu_dit,
            "section": cellule(ligne, "section"),
            "parcelle": cellule(ligne, "parcelle"),
            "lat": lat,
            "lon": lon,
            "classes": ";".join(classes_ligne),
            "adresse": cellule(ligne, "adresse"),
            "proprietaires": cellule(ligne, "proprietaires"),
        })

    # Deux lignes au même endroit donneraient deux étiquettes pour un seul sac.
    vus = {}
    for p in points:
        cle = (p["lat"], p["lon"])
        if p["lat"] is not None and cle in vus:
            alertes.append((f"Ligne {p['numero_ligne']}",
                            f"Mêmes coordonnées que la ligne {vus[cle]}."))
        vus.setdefault(cle, p["numero_ligne"])

    # Deux lignes avec le même identifiant donneraient deux étiquettes
    # portant le même numéro d'objet.
    vus = {}
    for p in points:
        if p["identifiant"] and p["identifiant"] in vus:
            alertes.append((f"Ligne {p['numero_ligne']}",
                            f"Même identifiant_objet ({p['identifiant']}) "
                            f"que la ligne {vus[p['identifiant']]}."))
        vus.setdefault(p["identifiant"], p["numero_ligne"])

    return points, alertes
