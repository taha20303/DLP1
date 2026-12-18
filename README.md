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
git add app.py requirements.txt README.md .gitignore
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

Le QCM fonctionne sans clé API : les questions et corrections sont intégrées à l’application.
