"""
app.py
------
Application Flask "Super Student AI".

Cette application permet à un étudiant de décrire son projet et obtient,
grâce à l'API Claude (Anthropic) :
  - une analyse automatique du projet
  - une génération des tâches
  - un planning simplifié
  - une analyse des risques
  - un feedback intelligent

Pages :
  /            -> Accueil (présentation de l'application)
  /formulaire  -> Formulaire de description du projet
  /resultats/<id> -> Résultats de l'analyse IA pour un projet
  /historique  -> Historique de tous les projets analysés
"""

import os
import json
from flask import Flask, render_template, request, redirect, url_for, flash

from database import init_db, save_projet, get_projet, get_all_projets, delete_projet
from claude_service import analyser_projet
from dotenv import load_dotenv
load_dotenv()

# Charge les variables d'environnement depuis un fichier .env (si présent)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "super-secret-key-change-me")

# Initialise la base de données SQLite au démarrage
init_db()


@app.route("/")
def index():
    """Page d'accueil : présentation de Super Student AI."""
    return render_template("index.html")


@app.route("/formulaire", methods=["GET", "POST"])
def formulaire():
    """
    Formulaire permettant à l'étudiant de décrire son projet.
    En POST : envoie la description à Claude puis redirige vers /resultats.
    """
    if request.method == "POST":
        nom_projet = request.form.get("nom_projet", "").strip()
        description = request.form.get("description", "").strip()
        duree = request.form.get("duree", "").strip()
        contraintes = request.form.get("contraintes", "").strip()

        if not nom_projet or not description:
            flash("Le nom du projet et la description sont obligatoires.", "danger")
            return render_template(
                "formulaire.html",
                nom_projet=nom_projet,
                description=description,
                duree=duree,
                contraintes=contraintes,
            )

        if not os.environ.get("ANTHROPIC_API_KEY"):
            flash(
                "Aucune clé API Claude (ANTHROPIC_API_KEY) n'est configurée. "
                "Ajoute-la dans ton fichier .env ou tes variables d'environnement.",
                "danger",
            )
            return render_template(
                "formulaire.html",
                nom_projet=nom_projet,
                description=description,
                duree=duree,
                contraintes=contraintes,
            )

        try:
            resultat = analyser_projet(nom_projet, description, duree, contraintes)
        except Exception as exc:
            flash(f"Erreur lors de l'analyse avec Claude : {exc}", "danger")
            return render_template(
                "formulaire.html",
                nom_projet=nom_projet,
                description=description,
                duree=duree,
                contraintes=contraintes,
            )

        projet_id = save_projet(nom_projet, description, duree, contraintes, resultat)
        flash("Analyse générée avec succès !", "success")
        return redirect(url_for("resultats", projet_id=projet_id))

    return render_template("formulaire.html")


@app.route("/resultats/<int:projet_id>")
def resultats(projet_id):
    """Affiche le résultat de l'analyse IA pour un projet donné."""
    projet = get_projet(projet_id)
    if not projet:
        flash("Projet introuvable.", "warning")
        return redirect(url_for("historique"))

    resultat = json.loads(projet["resultat_json"])
    return render_template("resultats.html", projet=projet, resultat=resultat)


@app.route("/historique")
def historique():
    """Affiche la liste de tous les projets déjà analysés."""
    projets = get_all_projets()
    return render_template("historique.html", projets=projets)


@app.route("/historique/<int:projet_id>/supprimer", methods=["POST"])
def supprimer_projet(projet_id):
    """Supprime un projet de l'historique."""
    delete_projet(projet_id)
    flash("Projet supprimé de l'historique.", "info")
    return redirect(url_for("historique"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
