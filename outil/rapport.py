"""Écriture du rapport d'alertes, lisible dans le Bloc-notes."""


def ecrire_rapport(chemin, alertes, nb_points):
    with open(chemin, "w", encoding="utf-8") as f:
        f.write("RAPPORT D'ALERTES\n=================\n\n")
        f.write(f"Lignes traitées : {nb_points}\n")
        f.write(f"Alertes : {len(alertes)}\n\n")
        if not alertes:
            f.write("Aucune anomalie détectée.\n")
        for ou, message in alertes:
            f.write(f"- {ou} : {message}\n")
