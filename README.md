# QCM Sécurité des usages des TIC

Application web en Python et Streamlit pour réviser le résumé de sécurité des TIC. Elle propose des QCM par thème ou un mélange de thèmes, corrige les réponses et explique les notions associées.

## Lancer en local

Python 3.10 ou plus récent est recommandé.

```bash
python -m venv .venv
pip install -r requirements.txt
streamlit run app.py
```

## Publier le code sur GitHub

Créez un dépôt GitHub vide, puis lancez ces commandes depuis ce dossier :

```bash
git init
git add app.py questions_500.py requirements.txt README.md .gitignore
git commit -m "Créer le QCM de sécurité des TIC"
git branch -M main
git remote add origin https://github.com/VOTRE-NOM/VOTRE-DEPOT.git
git push -u origin main
```

Remplacez l’adresse d’exemple par celle de votre dépôt.

## Héberger l’application

GitHub stocke le code, mais GitHub Pages ne lance pas directement une application Python. Pour obtenir un site web, connectez le dépôt à [Streamlit Community Cloud](https://share.streamlit.io/) :

1. Connectez-vous avec GitHub et autorisez l’accès au dépôt.
2. Choisissez le dépôt, la branche `main` et le fichier `app.py`.
3. Lancez le déploiement. Streamlit fournit une adresse web partageable.

Le QCM fonctionne sans clé API. `questions_500.py` contient 500 formulations réparties sur 50 thèmes ; les variantes qui testent le même concept sont regroupées, ce qui donne 50 notions distinctes dans l’application. Une notion déjà posée ne revient pas pendant le cycle, même si vous changez de thème. Le nombre initial est fixé à 5. Le bouton **Recommencer le cycle des questions** réinitialise les notions vues.

## Générer des QCM avec Gemini

Dans la barre latérale, saisissez une clé API Gemini puis cliquez sur **Générer avec Gemini**. Vous pouvez créer une clé dans [Google AI Studio](https://aistudio.google.com/app/apikey). L’application utilise `gemini-3.8-flash` via l’API Gemini. L’accès gratuit et ses quotas dépendent du compte et du projet Google ; une clé ne garantit pas que le quota gratuit soit disponible.

Pour éviter de saisir la clé à chaque session, définissez `GEMINI_API_KEY` comme variable d’environnement, ou configurez-la dans les secrets Streamlit :

```toml
GEMINI_API_KEY = "votre-cle-api"
```

Ne publiez jamais cette clé dans le dépôt GitHub. Les questions générées sont vérifiées pour leur structure, mais relisez les réponses avant de les apprendre.
