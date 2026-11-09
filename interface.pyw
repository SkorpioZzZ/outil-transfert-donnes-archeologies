"""Interface de l'outil : choisir les deux fichiers, lancer, voir le résultat.

Se lance par double-clic sous Windows (.pyw = sans fenêtre de console),
ou avec « python interface.pyw ». Aucun traitement ici : tout le travail
est fait par traiter() de main.py, comme en ligne de commande.
"""
import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog

from main import traiter

dossier_resultats = None  # rempli après un traitement réussi


def choisir(variable, titre):
    """Ouvre la fenêtre de choix d'un fichier .xlsx et garde le chemin choisi."""
    # On démarre dans le dossier du fichier déjà choisi, s'il y en a un.
    depart = os.path.dirname(chemin_qgis.get() or chemin_modele.get())
    chemin = filedialog.askopenfilename(
        title=titre, initialdir=depart, filetypes=[("Fichiers Excel", "*.xlsx")])
    if chemin:  # chaîne vide si l'utilisateur a cliqué sur Annuler
        variable.set(chemin)
    # « Lancer » n'est actif que si les deux fichiers sont choisis.
    pret = chemin_qgis.get() and chemin_modele.get()
    bouton_lancer.config(state=tk.NORMAL if pret else tk.DISABLED)


def lancer():
    global dossier_resultats
    bouton_lancer.config(state=tk.DISABLED)  # évite un double clic
    bouton_ouvrir.config(state=tk.DISABLED)
    message.set("Traitement en cours…")
    racine.update_idletasks()  # affiche le message avant le calcul

    resultat, alertes = traiter(chemin_qgis.get(), chemin_modele.get())

    dossier_resultats = resultat["dossier"]
    message.set(f"{resultat['lignes']} lignes traitées, {len(alertes)} alertes.\n"
                f"Détail des alertes dans rapport_alertes.txt.")
    bouton_ouvrir.config(state=tk.NORMAL)
    bouton_lancer.config(state=tk.NORMAL)


def ouvrir_dossier():
    """Ouvre le dossier des résultats dans l'explorateur de fichiers."""
    if sys.platform == "win32":
        os.startfile(dossier_resultats)
    else:
        subprocess.run(["xdg-open", str(dossier_resultats)])


# --- Construction de la fenêtre ---
racine = tk.Tk()
racine.title("Fiches Opérations")
racine.resizable(False, False)

chemin_qgis = tk.StringVar()
chemin_modele = tk.StringVar()
message = tk.StringVar(value="Choisissez les deux fichiers, puis cliquez sur « Lancer ».")

for ligne, (texte, variable, titre) in enumerate([
        ("Fichier QGIS :", chemin_qgis, "Choisir le fichier QGIS"),
        ("Modèle Opérations :", chemin_modele, "Choisir le modèle Opérations")]):
    tk.Label(racine, text=texte).grid(row=ligne, column=0, sticky="w", padx=8, pady=4)
    tk.Entry(racine, textvariable=variable, width=60, state="readonly").grid(row=ligne, column=1, pady=4)
    # v=variable, t=titre : fige les valeurs de ce tour de boucle dans le bouton.
    tk.Button(racine, text="Choisir…",
              command=lambda v=variable, t=titre: choisir(v, t)).grid(row=ligne, column=2, padx=8)

bouton_lancer = tk.Button(racine, text="Lancer", width=20, state=tk.DISABLED, command=lancer)
bouton_lancer.grid(row=2, column=0, columnspan=3, pady=8)

tk.Label(racine, textvariable=message, justify="left", wraplength=560).grid(
    row=3, column=0, columnspan=3, sticky="w", padx=8)

bouton_ouvrir = tk.Button(racine, text="Ouvrir le dossier des résultats",
                          state=tk.DISABLED, command=ouvrir_dossier)
bouton_ouvrir.grid(row=4, column=0, columnspan=3, pady=8)

racine.mainloop()  # la fenêtre attend les clics jusqu'à sa fermeture
