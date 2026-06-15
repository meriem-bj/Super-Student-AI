"""
claude_service.py
------------------
Ce module remplace l'ancienne intégration "Gemini API" par l'API Claude
d'Anthropic. C'est ici que se trouve toute la logique d'intelligence
artificielle de Super Student AI :

  - Analyse automatique du projet décrit par l'étudiant
  - Génération des tâches
  - Planning simplifié (semaine par semaine)
  - Analyse des risques
  - Feedback intelligent

Le module envoie une seule requête à Claude avec un prompt structuré et
demande une réponse strictement au format JSON, afin de pouvoir l'afficher
facilement dans le frontend (templates Jinja2).
"""

import os
import json
import re
from anthropic import Anthropic

# -----------------------------------------------------------------------
# Configuration du client Claude
# -----------------------------------------------------------------------
# La clé API est lue depuis la variable d'environnement ANTHROPIC_API_KEY.
# -> Sur Windows (cmd)   : set ANTHROPIC_API_KEY=sk-ant-xxxx
# -> Sur Windows (Visual Studio Code, extension Claude) : configure la clé
#    dans les paramètres de l'extension OU dans un fichier .env
# -> Sur Mac/Linux       : export ANTHROPIC_API_KEY=sk-ant-xxxx
client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

# Modèle utilisé. Tu peux changer cette valeur via la variable
# d'environnement CLAUDE_MODEL si besoin.
MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-5-20250929")


# -----------------------------------------------------------------------
# Prompt système : on donne à Claude le "rôle" de l'application
# -----------------------------------------------------------------------
SYSTEM_PROMPT = """Tu es le moteur d'intelligence artificielle de l'application
"Super Student AI", un assistant de gestion de projet destiné aux étudiants.

À partir de la description d'un projet fournie par un étudiant, tu dois produire
une analyse complète et structurée pour l'aider à organiser son travail.

Tu DOIS répondre UNIQUEMENT avec un objet JSON valide, sans texte avant ou
après, sans balises markdown (pas de ```), respectant EXACTEMENT le schéma
suivant :

{
  "analyse": "Texte d'analyse générale du projet (3 à 5 phrases) : objectifs,
              points clés, complexité estimée.",
  "taches": [
    {
      "nom": "Nom court de la tâche",
      "description": "Description détaillée de la tâche",
      "priorite": "Haute | Moyenne | Basse",
      "duree_estimee": "Estimation en jours ou semaines (ex: '3 jours')"
    }
  ],
  "planning": [
    {
      "semaine": 1,
      "titre": "Titre de la semaine (ex: Initialisation)",
      "taches": ["Nom de tâche 1", "Nom de tâche 2"]
    }
  ],
  "risques": [
    {
      "risque": "Description du risque",
      "impact": "Élevé | Moyen | Faible",
      "probabilite": "Élevée | Moyenne | Faible",
      "mitigation": "Action recommandée pour réduire ce risque"
    }
  ],
  "feedback": "Conseils personnalisés et encourageants pour l'étudiant
               (4 à 6 phrases), incluant des suggestions concrètes
               d'amélioration."
}

Règles importantes :
- Génère entre 5 et 10 tâches pertinentes par rapport au projet décrit.
- Construis un planning réaliste (4 à 8 semaines selon la durée indiquée).
- Identifie entre 3 et 6 risques réalistes.
- Reste toujours en français.
- Le JSON doit être directement "parsable" (json.loads) : pas de virgules
  en trop, pas de commentaires, pas de texte additionnel.
"""


def build_prompt(nom_projet, description, duree, contraintes):
    """Construit le message utilisateur envoyé à Claude."""
    parts = [
        f"Nom du projet : {nom_projet}",
        f"Description du projet : {description}",
    ]
    if duree:
        parts.append(f"Durée disponible pour réaliser le projet : {duree}")
    if contraintes:
        parts.append(f"Contraintes particulières : {contraintes}")

    parts.append(
        "\nAnalyse ce projet étudiant et renvoie le JSON décrit dans tes "
        "instructions système, avec : analyse, taches, planning, risques "
        "et feedback."
    )
    return "\n".join(parts)


def _extract_json(texte):
    """
    Nettoie la réponse de Claude pour en extraire un JSON valide,
    même si le modèle a malgré tout entouré sa réponse de balises
    markdown (```json ... ```).
    """
    texte = texte.strip()

    # Supprime les éventuelles balises de bloc de code markdown
    texte = re.sub(r"^```(json)?", "", texte.strip(), flags=re.IGNORECASE).strip()
    texte = re.sub(r"```$", "", texte.strip()).strip()

    # Si jamais il reste du texte avant/après, on essaie d'isoler
    # le premier objet JSON { ... } du texte.
    if not texte.startswith("{"):
        match = re.search(r"\{.*\}", texte, re.DOTALL)
        if match:
            texte = match.group(0)

    return json.loads(texte)


def analyser_projet(nom_projet, description, duree="", contraintes=""):
    """
    Envoie le projet décrit par l'étudiant à Claude et renvoie un
    dictionnaire structuré contenant : analyse, taches, planning,
    risques, feedback.

    Lève une exception en cas d'erreur réseau/API ou si la réponse
    n'est pas un JSON valide (la route Flask gère ces erreurs).
    """
    prompt = build_prompt(nom_projet, description, duree, contraintes)

    message = client.messages.create(
        model=MODEL,
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": prompt}
        ],
    )

    # La réponse texte de Claude se trouve dans le premier bloc de contenu
    texte_brut = "".join(
        block.text for block in message.content if block.type == "text"
    )

    try:
        resultat = _extract_json(texte_brut)
    except json.JSONDecodeError as exc:
        raise ValueError(
            "La réponse de Claude n'a pas pu être interprétée comme du JSON. "
            f"Réponse brute : {texte_brut[:500]}..."
        ) from exc

    # Sécurité : on s'assure que toutes les clés attendues existent
    for cle, defaut in [
        ("analyse", ""),
        ("taches", []),
        ("planning", []),
        ("risques", []),
        ("feedback", ""),
    ]:
        resultat.setdefault(cle, defaut)

    return resultat
