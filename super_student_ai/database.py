"""
database.py
------------
Gestion de la base de données SQLite pour Super Student AI.

Table "projets" :
- id              : identifiant unique
- nom_projet      : nom du projet étudiant
- description     : description complète du projet
- duree           : durée estimée donnée par l'utilisateur
- contraintes     : contraintes particulières (équipe, deadline, etc.)
- resultat_json   : résultat complet renvoyé par Claude (analyse, tâches,
                     planning, risques, feedback) stocké en JSON
- date_creation   : date/heure de création de l'analyse
"""

import sqlite3
import json
from datetime import datetime

DB_PATH = "super_student_ai.db"


def get_db():
    """Ouvre une connexion à la base SQLite avec un accès par nom de colonne."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Crée la table 'projets' si elle n'existe pas encore."""
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS projets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom_projet TEXT NOT NULL,
            description TEXT NOT NULL,
            duree TEXT,
            contraintes TEXT,
            resultat_json TEXT NOT NULL,
            date_creation TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def save_projet(nom_projet, description, duree, contraintes, resultat):
    """Enregistre un nouveau projet analysé et renvoie son identifiant."""
    conn = get_db()
    cur = conn.execute(
        """
        INSERT INTO projets (nom_projet, description, duree, contraintes, resultat_json, date_creation)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            nom_projet,
            description,
            duree,
            contraintes,
            json.dumps(resultat, ensure_ascii=False),
            datetime.now().strftime("%d/%m/%Y %H:%M"),
        ),
    )
    conn.commit()
    projet_id = cur.lastrowid
    conn.close()
    return projet_id


def get_projet(projet_id):
    """Récupère un projet par son identifiant."""
    conn = get_db()
    projet = conn.execute("SELECT * FROM projets WHERE id = ?", (projet_id,)).fetchone()
    conn.close()
    return projet


def get_all_projets():
    """Récupère tous les projets, du plus récent au plus ancien."""
    conn = get_db()
    projets = conn.execute("SELECT * FROM projets ORDER BY id DESC").fetchall()
    conn.close()
    return projets


def delete_projet(projet_id):
    """Supprime un projet de l'historique."""
    conn = get_db()
    conn.execute("DELETE FROM projets WHERE id = ?", (projet_id,))
    conn.commit()
    conn.close()
