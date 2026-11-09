"""Interface de l'outil : choisir les deux fichiers, lancer, voir le résultat.

Se lance par double-clic sous Windows (.pyw = sans fenêtre de console),
ou avec « python interface.pyw ». Aucun traitement ici : tout le travail
est fait par traiter() de main.py, comme en ligne de commande.
"""
import os
import subprocess
import sys
import tkinter as tk
import zipfile
from tkinter import filedialog, messagebox

# Avec pythonw (double-clic), il n'y a pas de console : si une bibliothèque
# manque, rien ne s'afficherait. On prévient donc dans une petite fenêtre.
try:
    from openpyxl.utils.exceptions import InvalidFileException
    from main import traiter
except ImportError as erreur:
    tk.Tk().withdraw()  # cache la fenêtre principale vide, on ne veut que le message
    messagebox.showerror("Fiches Opérations",
                         f"L'outil n'est pas correctement installé "
                         f"(module manquant : {erreur.name}).\nEnvoyez ce message à Alex.")
    sys.exit(1)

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


def message_erreur(erreur):
    """Traduit une erreur Python en phrase compréhensible pour Michel."""
    if isinstance(erreur, PermissionError):
        nom = os.path.basename(erreur.filename or "")
        return (f"Le fichier {nom} est ouvert dans un autre programme (Excel ?).\n"
                f"Fermez-le puis relancez.")
    if isinstance(erreur, FileNotFoundError):
        return f"Fichier introuvable : {os.path.basename(erreur.filename or '')}."
    if isinstance(erreur, (zipfile.BadZipFile, InvalidFileException)):
        return "Un des deux fichiers choisis n'est pas un fichier Excel .xlsx valide."
    if isinstance(erreur, ValueError):
        texte = str(erreur)
        # Ces deux erreurs arrivent typiquement quand les fichiers sont inversés.
        if "Colonnes introuvables" in texte or "pas le modèle Opérations" in texte:
            texte += "\nAvez-vous inversé le fichier QGIS et le modèle ?"
        return texte
    return (f"Erreur inattendue. Envoyez ce message à Alex :\n"
            f"{type(erreur).__name__} : {erreur}")


def lancer():
    global dossier_resultats
    bouton_lancer.config(state=tk.DISABLED)  # évite un double clic
    bouton_ouvrir.config(state=tk.DISABLED)
    message.set("Traitement en cours…")
    racine.update_idletasks()  # affiche le message avant le calcul

    try:
        resultat, alertes = traiter(chemin_qgis.get(), chemin_modele.get())
    except Exception as erreur:  # aucune trace Python : une phrase en rouge
        message.set(message_erreur(erreur))
        label_message.config(fg="red")
    else:  # seulement si traiter() a réussi
        dossier_resultats = resultat["dossier"]
        message.set(f"{resultat['lignes']} lignes traitées, {len(alertes)} alertes.\n"
                    f"Détail des alertes dans rapport_alertes.txt.")
        label_message.config(fg="black")
        bouton_ouvrir.config(state=tk.NORMAL)
    finally:  # dans tous les cas : on peut corriger et relancer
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

label_message = tk.Label(racine, textvariable=message, justify="left", wraplength=560)
label_message.grid(row=3, column=0, columnspan=3, sticky="w", padx=8)

bouton_ouvrir = tk.Button(racine, text="Ouvrir le dossier des résultats",
                          state=tk.DISABLED, command=ouvrir_dossier)
bouton_ouvrir.grid(row=4, column=0, columnspan=3, pady=8)

racine.mainloop()  # la fenêtre attend les clics jusqu'à sa fermeture
