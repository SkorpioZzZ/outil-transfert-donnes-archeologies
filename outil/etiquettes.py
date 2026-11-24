"""Génération des étiquettes en PDF : 21 par page A4 (3 colonnes x 7 lignes).

Chaque étiquette mesure exactement 60 x 40 mm (taille maximale fixée par
le client). La grille est centrée sur la page ; des traits pointillés
indiquent où découper, bords extérieurs compris. Le PDF garantit que
l'impression est identique sur n'importe quel ordinateur, ce qui n'est
pas le cas d'un fichier Excel.
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

COLONNES, LIGNES = 3, 7
LARGEUR, HAUTEUR = 60 * mm, 40 * mm
# Marges pour centrer la grille : (210 - 3 x 60) / 2 = 15 mm,
# (297 - 7 x 40) / 2 = 8,5 mm.
MARGE_X = (A4[0] - COLONNES * LARGEUR) / 2
MARGE_Y = (A4[1] - LIGNES * HAUTEUR) / 2
MARGE = 3 * mm  # marge intérieure de chaque étiquette


def couper(texte, largeur_max, police, taille, c):
    """Raccourcit un texte trop long pour tenir dans l'étiquette.
    Renvoie (texte, tronque) : tronque vaut True si le texte a été coupé."""
    texte = str(texte or "")
    tronque = False
    while texte and c.stringWidth(texte, police, taille) > largeur_max:
        texte = texte[:-2] + "…"
        tronque = True
    return texte, tronque


def format_wgs84(valeur, positif, negatif):
    """48.12345 -> « N48,12345° » ; -4.12345 -> « W4,12345° » ; « ? » si absent."""
    if valeur is None:
        return "?"
    lettre = positif if valeur >= 0 else negatif
    return f"{lettre}{abs(valeur):.5f}".replace(".", ",") + "°"


def dessiner_etiquette(c, x0, y0, e):
    """Dessine une étiquette et renvoie la liste des champs tronqués."""
    largeur_utile = LARGEUR - 2 * MARGE
    # (champ, police, taille, texte) ; « champ » sert au message d'alerte.
    lignes = [
        ("commune", "Helvetica-Bold", 8, f"{e['insee']}  {str(e['commune']).upper()}"),
        ("lieu-dit", "Helvetica", 7.5, f"Lieu-dit : {e['lieu_dit']}"),
        ("OA / arrêté", "Helvetica", 7.5, f"OA n° {e['code_operation']}   Arrêté n° {e['arrete']}"),
        ("année / responsable", "Helvetica", 7.5, f"prospections   {e['annee']}   {e['responsable']}"),
        ("classe", "Helvetica", 7.5, f"Thésaurus : {e['classes']}"),
        ("numéro d'objet", "Helvetica-Bold", 10, f"N° OBJET : {e['numero_objet']}"),
        # 7 pt : à 7,5 pt cette ligne dépasse la largeur utile (55,9 mm pour 54 mm).
        ("coordonnées", "Helvetica", 7,
         f"Coordonnées WGS84 : {format_wgs84(e['lat'], 'N', 'S')} {format_wgs84(e['lon'], 'E', 'W')}"),
    ]
    tronques = []
    y = y0 + HAUTEUR - MARGE - 8
    for champ, police, taille, texte in lignes:
        texte, tronque = couper(texte, largeur_utile, police, taille, c)
        if tronque:
            tronques.append(champ)
        c.setFont(police, taille)
        c.drawString(x0 + MARGE, y, texte)
        y -= taille + 3
    return tronques


def generer_etiquettes(chemin_sortie, etiquettes):
    """Crée le PDF et renvoie les alertes « texte tronqué »."""
    c = canvas.Canvas(chemin_sortie, pagesize=A4)
    par_page = COLONNES * LIGNES
    alertes = []
    for i, e in enumerate(etiquettes):
        place = i % par_page
        if place == 0 and i > 0:
            c.showPage()
        if place == 0:
            # Traits de découpe en pointillés sur chaque nouvelle page,
            # y compris autour de la grille (il y a des marges à couper).
            c.setDash(2, 2)
            c.setLineWidth(0.3)
            for col in range(COLONNES + 1):
                x = MARGE_X + col * LARGEUR
                c.line(x, 0, x, A4[1])
            for lig in range(LIGNES + 1):
                y = MARGE_Y + lig * HAUTEUR
                c.line(0, y, A4[0], y)
            c.setDash()
        col, lig = place % COLONNES, place // COLONNES
        x0 = MARGE_X + col * LARGEUR
        y0 = A4[1] - MARGE_Y - (lig + 1) * HAUTEUR
        for champ in dessiner_etiquette(c, x0, y0, e):
            alertes.append((e["ref"], f"texte tronqué sur l'étiquette ({champ})."))
    c.save()
    return alertes
