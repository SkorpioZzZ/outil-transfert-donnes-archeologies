"""Génération des étiquettes en PDF : 16 par page A4 (2 colonnes x 8 lignes).

Chaque étiquette mesure 105 x 37,1 mm. Des traits pointillés indiquent
où découper. Le PDF garantit que l'impression est identique sur
n'importe quel ordinateur, ce qui n'est pas le cas d'un fichier Excel.
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

COLONNES, LIGNES = 2, 8
LARGEUR, HAUTEUR = A4[0] / COLONNES, A4[1] / LIGNES
MARGE = 3 * mm


def couper(texte, largeur_max, police, taille, c):
    """Raccourcit un texte trop long pour tenir dans l'étiquette."""
    texte = str(texte or "")
    while texte and c.stringWidth(texte, police, taille) > largeur_max:
        texte = texte[:-2] + "…"
    return texte


def dessiner_etiquette(c, x0, y0, e):
    largeur_utile = LARGEUR - 2 * MARGE
    lignes = [
        ("Helvetica-Bold", 8, f"{e['insee']}  {str(e['commune']).upper()}"),
        ("Helvetica", 7.5, f"Lieu-dit : {e['lieu_dit']}"),
        ("Helvetica", 7.5, f"OA n° {e['code_operation']}   Arrêté n° {e['arrete']}   {e['annee']}   {e['responsable']}"),
        ("Helvetica", 7.5, f"Thésaurus : {e['classes']}"),
        ("Helvetica-Bold", 10, f"N° OBJET : {e['numero_objet']}"),
        ("Helvetica", 7.5, f"Lambert 93 :  X {e['x']}   Y {e['y']}"),
    ]
    y = y0 + HAUTEUR - MARGE - 8
    for police, taille, texte in lignes:
        c.setFont(police, taille)
        c.drawString(x0 + MARGE, y, couper(texte, largeur_utile, police, taille, c))
        y -= taille + 3


def generer_etiquettes(chemin_sortie, etiquettes):
    c = canvas.Canvas(chemin_sortie, pagesize=A4)
    par_page = COLONNES * LIGNES
    for i, e in enumerate(etiquettes):
        place = i % par_page
        if place == 0 and i > 0:
            c.showPage()
        if place == 0:
            # Traits de découpe en pointillés sur chaque nouvelle page.
            c.setDash(2, 2)
            c.setLineWidth(0.3)
            for col in range(1, COLONNES):
                c.line(col * LARGEUR, 0, col * LARGEUR, A4[1])
            for lig in range(1, LIGNES):
                c.line(0, lig * HAUTEUR, A4[0], lig * HAUTEUR)
            c.setDash()
        col, lig = place % COLONNES, place // COLONNES
        dessiner_etiquette(c, col * LARGEUR, A4[1] - (lig + 1) * HAUTEUR, e)
    c.save()
