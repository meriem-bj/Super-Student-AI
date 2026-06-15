# Super Student AI 🎓

Application web qui aide les étudiants à **gérer leurs projets** grâce à
l'intelligence artificielle **Claude (Anthropic)**.

À partir de la description d'un projet, l'application génère automatiquement :

- 🔍 **Analyse automatique** du projet
- ✅ **Génération des tâches** (avec priorité et durée estimée)
- 🗓️ **Planning simplifié** (semaine par semaine)
- ⚠️ **Analyse des risques** (impact, probabilité, mitigation)
- 💬 **Feedback intelligent** et conseils personnalisés

---

## 🧱 Stack technique

| Couche      | Technologie                        |
|-------------|-------------------------------------|
| Frontend    | HTML / CSS / JavaScript (Jinja2)    |
| Backend     | Flask (Python)                      |
| Base de données | SQLite                          |
| IA          | **API Claude (Anthropic)**          |

> Dans la version initiale du projet (voir slides), l'IA utilisée était
> **Gemini API**. Elle a été **remplacée par l'API Claude** dans
> `claude_service.py`.

---

## 📂 Structure du projet

```
super_student_ai/
├── app.py                # Application Flask principale (routes)
├── database.py           # Gestion de la base SQLite
├── claude_service.py      # Intégration de l'API Claude (remplace Gemini)
├── requirements.txt       # Dépendances Python
├── .env.example            # Exemple de configuration (clé API, modèle...)
├── templates/
│   ├── base.html           # Layout commun (navbar, footer)
│   ├── index.html          # Page d'accueil
│   ├── formulaire.html     # Formulaire de description du projet
│   ├── resultats.html      # Résultats de l'analyse IA
│   └── historique.html     # Historique des projets analysés
└── static/
    ├── css/style.css       # Styles (thème rose/rouge inspiré des slides)
    └── js/script.js        # Interactions frontend (spinner, flash messages)
```

---

## ⚙️ Installation

### 1. Créer un environnement virtuel (recommandé)

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate
```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 3. Configurer la clé API Claude

Copie `.env.example` en `.env` :

```bash
cp .env.example .env
```

Puis ouvre `.env` et remplace par ta vraie clé API Anthropic :

```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxxxxxx
CLAUDE_MODEL=claude-sonnet-4-5-20250929
SECRET_KEY=une-cle-secrete-aleatoire
```

> 💡 Tu peux obtenir une clé API sur https://console.anthropic.com
> (section "API Keys"). C'est une clé **différente** de celle utilisée
> par l'extension Claude Code dans Visual Studio Code — l'extension VS Code
> sert à t'aider à *écrire* le code, alors que cette clé `ANTHROPIC_API_KEY`
> est utilisée par **ton application** pour appeler Claude au moment de
> l'exécution.

### 4. Lancer l'application

```bash
python app.py
```

L'application est accessible sur : http://127.0.0.1:5000

---

## 🚀 Utilisation

1. Va sur **"Nouveau projet"**
2. Remplis le formulaire : nom du projet, description, durée disponible,
   contraintes éventuelles
3. Clique sur **"Lancer l'analyse avec Claude"**
4. Consulte les résultats : analyse, tâches, planning, risques, feedback
5. Retrouve toutes tes analyses dans **"Historique"**

---

## 🔄 Remplacement de Gemini par Claude — détails techniques

Tout se passe dans `claude_service.py` :

- Le client `anthropic.Anthropic()` remplace le client Gemini.
- Un **prompt système** demande à Claude de répondre **uniquement en JSON**
  avec un schéma précis (`analyse`, `taches`, `planning`, `risques`, `feedback`).
- La fonction `analyser_projet()` :
  1. construit le prompt à partir des informations du formulaire,
  2. appelle `client.messages.create(...)` avec le modèle choisi,
  3. extrait et parse le JSON de la réponse,
  4. renvoie un dictionnaire Python utilisé directement par les templates.

Si tu veux changer de modèle Claude (par exemple un modèle plus récent
disponible sur ton compte), modifie simplement la variable
`CLAUDE_MODEL` dans le fichier `.env`.

---

## 🛠️ Pistes d'amélioration (pour ton rapport)

- Ajouter l'authentification (un compte par étudiant)
- Permettre de **modifier** une analyse existante
- Exporter le planning en PDF ou en fichier `.ics` (calendrier)
- Ajouter un suivi de l'avancement réel des tâches (checkboxes)
- Brancher un graphique (Chart.js) pour visualiser la répartition des
  tâches par priorité ou par semaine
