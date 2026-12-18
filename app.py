import json
import os
import random
import urllib.error
import urllib.request

import streamlit as st

GEMINI_MODEL = "gemini-3.8-flash"


def generate_questions(api_key, theme, count):
    """Generate and validate a quiz using Google's Gemini Developer API."""
    theme_instruction = (
        "Tous les thèmes de la sécurité des usages des TIC"
        if theme == "Tous les thèmes"
        else theme
    )
    prompt = f"""Crée exactement {count} questions de QCM en français sur : {theme_instruction}.
Le public révise un cours de sécurité des usages des TIC. Chaque question doit avoir
4 propositions distinctes, une seule bonne réponse, et une explication pédagogique.
N'invente pas de faits incertains. Réponds uniquement avec un objet JSON de la forme :
{{"questions":[{{"question":"...","options":["...","...","...","..."],"answer":0,"explanation":"..."}}]}}
`answer` est l'indice (0 à 3) de la bonne proposition. Ne mets pas de Markdown."""
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    request = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        try:
            details = json.loads(error.read().decode("utf-8"))
            message = details.get("error", {}).get("message", "")
        except (ValueError, UnicodeDecodeError):
            message = ""
        if error.code == 429:
            raise ValueError("Quota Gemini dépassé. Réessayez plus tard ou vérifiez vos limites dans Google AI Studio.") from None
        if error.code in (401, 403):
            raise ValueError("Clé API invalide ou accès gratuit Gemini indisponible pour ce projet.") from None
        raise ValueError(f"Erreur Gemini ({error.code}) : {message or 'requête refusée'}") from None
    except (urllib.error.URLError, TimeoutError):
        raise ValueError("Gemini ne répond pas pour le moment. Vérifiez votre connexion et réessayez.") from None

    try:
        text = result["candidates"][0]["content"]["parts"][0]["text"]
        payload = json.loads(text)
        questions = payload["questions"]
        if len(questions) != count:
            raise ValueError
        validated = []
        for item in questions:
            question = item["question"].strip()
            options = item["options"]
            answer = item["answer"]
            explanation = item["explanation"].strip()
            if (not question or not explanation or not isinstance(options, list) or len(options) != 4
                    or any(not isinstance(option, str) or not option.strip() for option in options)
                    or len(set(options)) != 4 or type(answer) is not int or answer not in range(4)):
                raise ValueError
            validated.append((theme_instruction, question, options, answer, explanation))
        return validated
    except (KeyError, IndexError, TypeError, ValueError):
        raise ValueError("Gemini a renvoyé un format de QCM invalide. Veuillez réessayer.") from None


def choose_builtin_questions(pool, count, theme):
    """Avoid repeating built-in questions until the selected bank is exhausted."""
    used_by_theme = st.session_state.setdefault("used_builtin_questions", {})
    used = used_by_theme.setdefault(theme, set())
    available = [question for question in pool if question[1] not in used]
    restarted_round = not available
    if restarted_round:
        used.clear()
        available = list(pool)
    selected = random.sample(available, min(count, len(available)))
    used.update(question[1] for question in selected)
    return selected, restarted_round

QUESTIONS = [
("Introduction et notions fondamentales", "Que regroupent les technologies de l’information et de la communication (TIC) ?", ["Les technologies qui traitent, modifient et échangent des informations numériques", "Uniquement les réseaux sociaux et les smartphones", "Les seuls outils de chiffrement des organisations", "Les méthodes de sauvegarde des bases de données"], 0, "Les TIC couvrent le traitement, la modification et l’échange d’informations numériques. Elles réunissent l’informatique, les télécommunications et l’audiovisuel."),
("Introduction et notions fondamentales", "Quelle proposition définit le mieux une vulnérabilité ?", ["Une conséquence d’un incident de sécurité", "Une faiblesse exploitable dans un système", "Une action visant à compromettre un système", "Un moyen destiné à réduire les conséquences d’une attaque"], 1, "Une vulnérabilité est une faiblesse exploitable. Une menace peut l’exploiter pour attaquer un actif et provoquer un incident."),
("Introduction et notions fondamentales", "Comment le résumé caractérise-t-il le risque ?", ["La somme des actifs et des menaces", "La combinaison de la probabilité d’un incident et de la gravité de son impact", "Le nombre de vulnérabilités présentes dans un réseau", "La durée nécessaire pour détecter une attaque"], 1, "Le risque combine la probabilité d’un incident et la gravité de son impact."),
("Objectifs et gouvernance de la sécurité", "Quel objectif CIA protège les données contre une modification non autorisée ?", ["Confidentialité", "Intégrité", "Disponibilité", "Traçabilité"], 1, "L’intégrité protège contre les modifications non autorisées. Le résumé cite notamment le hachage et la signature numérique."),
("Objectifs et gouvernance de la sécurité", "Quelle mesure soutient directement la disponibilité d’un service ?", ["La sauvegarde et la redondance", "Le masquage des journaux", "L’encodage Base64url", "La suppression des comptes utilisateurs"], 0, "La disponibilité vise l’accès aux services au moment nécessaire. Le résumé cite les sauvegardes et la redondance."),
("Objectifs et gouvernance de la sécurité", "Quelle différence le résumé fait-il entre la PSSI et la charte d’usage ?", ["La charte fixe le cadre général et la PSSI décrit les usages personnels", "La PSSI fixe le cadre général et la charte le traduit en règles pratiques pour les utilisateurs", "Les deux documents sont des normes de chiffrement", "La PSSI concerne uniquement les fournisseurs externes"], 1, "La PSSI définit les règles, objectifs et responsabilités de sécurité. La charte précise les droits et obligations des utilisateurs concernant les TIC."),
("Menaces et attaques", "Qu’est-ce qui distingue une attaque passive d’une attaque active ?", ["Une attaque passive observe les données ; une attaque active les modifie, les interrompt ou les falsifie", "Une attaque passive vise les serveurs et une attaque active les postes", "Une attaque passive est toujours autorisée", "Une attaque active ne touche jamais la disponibilité"], 0, "Le sniffing et l’écoute sont passifs. MITM et DDoS illustrent des attaques actives."),
("Menaces et attaques", "Dans STRIDE, à quelle menace correspond Spoofing ?", ["Atteinte à la disponibilité", "Usurpation d’identité", "Divulgation d’information", "Élévation de privilèges"], 1, "STRIDE regroupe notamment Spoofing (usurpation), Tampering (altération), Repudiation, Information Disclosure, Denial of Service et Elevation of Privilege."),
("Menaces et attaques", "Quel est le rôle principal de la Cyber Kill Chain ?", ["Décrire les étapes d’une attaque pour aider à la détecter et à l’interrompre", "Remplacer les sauvegardes et les plans de continuité", "Calculer la durée d’un JWT", "Définir les permissions d’un fichier WireGuard"], 0, "La Cyber Kill Chain modélise les étapes d’une intrusion afin de mieux comprendre où la détecter ou la bloquer."),
("Menaces et attaques", "Quel risque est associé au phishing ?", ["La manipulation d’une personne pour lui faire révéler des informations ou effectuer une action", "La création de copies redondantes d’un service", "La vérification de l’intégrité par signature", "Le routage du trafic à travers un VPN"], 0, "Le phishing relève de l’ingénierie sociale et cherche à tromper l’utilisateur, souvent pour voler des informations ou des identifiants."),
("YARA et détection", "À quoi sert principalement YARA selon le résumé ?", ["À détecter des fichiers à partir de règles et signatures", "À chiffrer le trafic entre deux machines", "À gérer les rôles d’une API", "À empêcher le clickjacking"], 0, "YARA recherche des caractéristiques de fichiers au moyen de règles. Elle peut faire des faux positifs ou manquer des malwares inconnus."),
("JWT et API", "Quelles sont les trois parties d’un JWT ?", ["Header, payload et signature", "Identifiant, mot de passe et certificat", "Clé publique, nonce et cookie", "Issuer, audience et chiffrement"], 0, "Un JWT est composé d’un header, d’un payload et d’une signature."),
("JWT et API", "Que signifie que le payload JWT soit encodé en Base64url ?", ["Il est chiffré et seul le serveur peut le lire", "Il est encodé, mais pas secret par défaut", "Il ne contient jamais de données personnelles", "Sa signature est automatiquement vérifiée"], 1, "Base64url est un encodage et non un chiffrement. Le payload d’un JWT signé peut être lisible."),
("JWT et API", "Quelle validation est nécessaire avant d’accepter un JWT ?", ["Vérifier la signature et l’algorithme, l’expiration et les autorisations", "Vérifier uniquement que le payload est en Base64url", "Accepter tout jeton dont le rôle indique admin", "Remplacer le contrôle d’accès par la présence du jeton"], 0, "Il faut imposer une liste d’algorithmes, vérifier la signature, exp, iss, aud et les permissions. JWT ne garantit pas à lui seul la sécurité d’une API."),
("HTTP et sécurité web", "Quel en-tête HTTP réduit notamment certains risques de XSS ?", ["Content-Security-Policy", "Referrer-Policy", "X-Frame-Options", "Strict-Transport-Security"], 0, "Content-Security-Policy aide à limiter les ressources exécutables et réduit notamment les risques de XSS."),
("HTTP et sécurité web", "Quel attribut de cookie le rend inaccessible au JavaScript du navigateur ?", ["Secure", "HttpOnly", "SameSite=Strict", "Path=/"], 1, "HttpOnly empêche l’accès depuis JavaScript. Secure impose HTTPS et SameSite limite les requêtes intersites."),
("VPN et analyse de scénario", "Pourquoi recommande-t-on les permissions 600 pour wg0.conf ?", ["Seul le propriétaire peut lire et modifier le fichier, qui peut contenir une clé privée", "Tous les utilisateurs peuvent lire la configuration", "Cela chiffre automatiquement tout le trafic IPv4", "Cela active Split Tunnel"], 0, "Des permissions 644 laisseraient les autres utilisateurs lire le fichier. chmod 600 protège la clé privée."),
("VPN et analyse de scénario", "Dans WireGuard, que signifie AllowedIPs = 0.0.0.0/0 ?", ["Full Tunnel : tout le trafic IPv4 passe par le VPN", "Split Tunnel : seul le DNS passe par le VPN", "Le VPN désactive IPv6", "Le pair n’accepte aucune route"], 0, "0.0.0.0/0 correspond au Full Tunnel IPv4. Une plage limitée comme 10.8.0.0/24 ne route que le réseau indiqué."),
("VPN et analyse de scénario", "Quelle séquence le résumé recommande-t-il pour analyser un scénario ?", ["Actif, menace, vulnérabilité, attaque, objectif CIA, impact et risque, contre-mesures", "Contre-mesures, attaque, actif, risque, menace", "Impact, outil, utilisateur, chiffrement, disponibilité", "Menace, solution, actif, puis vulnérabilité"], 0, "Commencez par l’actif, puis identifiez menace, vulnérabilité et attaque. Déterminez l’objectif CIA compromis, l’impact et le risque, puis les contre-mesures."),
]

st.set_page_config(page_title="QCM Sécurité des TIC", page_icon="🛡️", layout="centered")
st.title("🛡️ QCM — Sécurité des usages des TIC")
st.write("Révisez les notions du résumé avec des questions à choix multiples et une correction expliquée.")

if "history" not in st.session_state:
    st.session_state.history = []

st.header("📊 Tableau de bord")
history = st.session_state.history
if history:
    total_quizzes = len(history)
    average = sum(item["score"] / item["total"] * 100 for item in history) / total_quizzes
    best = max(item["score"] / item["total"] * 100 for item in history)
    col1, col2, col3 = st.columns(3)
    col1.metric("QCM terminés", total_quizzes)
    col2.metric("Score moyen", f"{average:.0f} %")
    col3.metric("Meilleur score", f"{best:.0f} %")
    st.caption("Évolution des scores (en pourcentage)")
    st.line_chart([round(item["score"] / item["total"] * 100) for item in history])
    with st.expander("Historique des QCM"):
        for number, item in enumerate(reversed(history), 1):
            st.write(f"QCM {total_quizzes - number + 1} · {item['theme']} · {item['score']} / {item['total']}")
else:
    st.info("Vos résultats apparaîtront ici après votre premier QCM. Ils sont conservés pendant cette session.")

themes = ["Tous les thèmes"] + list(dict.fromkeys(q[0] for q in QUESTIONS))
with st.sidebar:
    st.header("Paramètres")
    selected_theme = st.selectbox("Thème", themes)
    pool = QUESTIONS if selected_theme == "Tous les thèmes" else [q for q in QUESTIONS if q[0] == selected_theme]
    question_count = st.slider("Nombre de questions", min_value=1, max_value=len(pool), value=min(10, len(pool)))
    shuffle_answers = st.checkbox("Mélanger les propositions", value=True)
    st.divider()
    st.subheader("Génération par IA")
    try:
        configured_key = st.secrets.get("GEMINI_API_KEY", "")
    except (FileNotFoundError, KeyError):
        configured_key = ""
    api_key = st.text_input(
        "Clé API Gemini",
        value=os.getenv("GEMINI_API_KEY", configured_key),
        type="password",
        help="Créez gratuitement une clé dans Google AI Studio. Elle reste dans cette session.",
    )
    if st.button("Générer avec Gemini", disabled=not api_key.strip()):
        try:
            with st.spinner("Gemini prépare votre QCM…"):
                st.session_state.quiz = generate_questions(
                    api_key.strip(), selected_theme, question_count
                )
            st.session_state.quiz_source = "Gemini"
            st.rerun()
        except ValueError as error:
            st.error(str(error))
    if st.button("Nouveau QCM", type="primary"):
        st.session_state.pop("quiz", None)
        st.session_state.pop("quiz_source", None)
        st.session_state.pop("quiz_notice", None)
        st.rerun()

if "quiz" not in st.session_state:
    pool = QUESTIONS if selected_theme == "Tous les thèmes" else [q for q in QUESTIONS if q[0] == selected_theme]
    st.session_state.quiz, restarted_round = choose_builtin_questions(
        pool, question_count, selected_theme
    )
    if restarted_round:
        st.session_state.quiz_notice = "Toutes les questions de cette banque ont déjà été posées ; un nouveau cycle commence."
    else:
        if len(st.session_state.quiz) < question_count:
            st.session_state.quiz_notice = f"Il ne reste que {len(st.session_state.quiz)} question(s) inédite(s) dans cette banque ; le prochain QCM commencera un nouveau cycle."
quiz = st.session_state.quiz
if st.session_state.get("quiz_source") == "Gemini":
    st.caption("QCM généré par Gemini · vérifiez les réponses avant de les mémoriser.")
else:
    st.caption("Les questions déjà posées ne reviennent pas avant épuisement de la banque du thème.")
if st.session_state.get("quiz_notice"):
    st.info(st.session_state.pop("quiz_notice"))
st.caption(f"{len(quiz)} questions · {len(themes) - 1} thèmes")

with st.form("quiz_form"):
    responses = []
    for number, question in enumerate(quiz, 1):
        theme, prompt, options, answer, explanation = question
        st.subheader(f"Question {number}")
        st.caption(theme)
        st.write(prompt)
        choices = list(enumerate(options))
        if shuffle_answers:
            random.shuffle(choices)
        selected = st.radio("Choisissez une réponse :", [label for _, label in choices], index=None, key=f"answer_{number}", label_visibility="collapsed")
        responses.append((choices, selected))
    submitted = st.form_submit_button("Corriger mon QCM", type="primary")

if submitted:
    score = sum(1 for q, (choices, selected) in zip(quiz, responses) if next((i for i, label in choices if label == selected), None) == q[3])
    st.session_state.history.append({
        "score": score,
        "total": len(quiz),
        "theme": selected_theme,
    })
    st.divider()
    st.header(f"Résultat : {score} / {len(quiz)}")
    st.progress(score / len(quiz))
    for number, (q, (choices, selected)) in enumerate(zip(quiz, responses), 1):
        theme, prompt, options, answer, explanation = q
        correct = next((i for i, label in choices if label == selected), None) == answer
        with st.expander(f"{'✅' if correct else '❌'} Question {number} — {'Correct' if correct else 'À revoir'}", expanded=not correct):
            st.write(prompt)
            st.markdown(f"**Bonne réponse :** {options[answer]}")
            if selected is None:
                st.markdown("**Votre réponse :** aucune réponse")
            elif not correct:
                st.markdown(f"**Votre réponse :** {selected}")
            st.write(explanation)

    if st.button("Générer un autre QCM", type="primary"):
        st.session_state.pop("quiz", None)
        st.session_state.pop("quiz_source", None)
        st.session_state.pop("quiz_notice", None)
        st.rerun()
