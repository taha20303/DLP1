"""Build the medium and difficult question banks from the 500 source items."""

import random
import unicodedata

from QUESTIONS_500_NON_REPETABLES import QUESTIONS as SOURCE_QUESTIONS


def normalize(value):
    value = unicodedata.normalize("NFKD", value.casefold())
    return "".join(character for character in value if not unicodedata.combining(character))


FAMILIES = [
    {"actif", "menace", "vulnerabilite", "attaque", "incident", "impact", "risque"},
    {"confidentialite", "integrite", "disponibilite", "authenticite", "non-repudiation", "tracabilite", "hachage, signature et sauvegarde"},
    {"attaque passive", "attaque active", "stride", "cyber kill chain", "phishing", "ingenierie sociale", "malware", "ransomware", "ddos"},
    {"pssi", "charte informatique", "tic"},
]

HARD_FAMILIES = [
    {"confidentialite", "integrite", "disponibilite"},
    {"authenticite", "non-repudiation", "tracabilite", "hachage, signature et sauvegarde"},
    {"menace", "vulnerabilite", "attaque", "incident", "risque"},
    {"attaque passive", "attaque active", "stride", "cyber kill chain"},
    {"phishing", "ingenierie sociale", "malware", "ransomware", "ddos"},
]

MEDIUM_FRAMES = [
    "Analysez le critère central du cas et distinguez-le d'une simple conséquence.",
    "Appuyez votre choix sur la fonction ou la propriété précisément décrite dans la situation.",
    "Plusieurs notions peuvent intervenir : identifiez celle qui correspond directement à l'indice demandé.",
    "Comparez les définitions proposées avant de retenir celle qui explique le mieux le cas.",
]

HARD_FRAMES = [
    "Le cas fait intervenir plusieurs notions liées. Laquelle désigne exactement l'élément demandé, sans le confondre avec sa cause ou son effet ?",
    "Établissez la distinction entre le mécanisme, l'événement et ses conséquences, puis choisissez la définition exacte.",
    "Même si plusieurs réponses semblent liées au scénario, retenez celle qui correspond au niveau précis de l'analyse demandé.",
    "Résolvez le cas en écartant les notions voisines qui décrivent seulement un prérequis, une mesure ou une conséquence.",
]


DEFINITION_BY_THEME = {}
for _question in SOURCE_QUESTIONS:
    DEFINITION_BY_THEME.setdefault(_question[0], _question[2][_question[3]])


def family_for(theme, families):
    key = normalize(theme)
    return next((family for family in families if key in family), set())


def build_bank(difficulty):
    frames = MEDIUM_FRAMES if difficulty == "Moyen" else HARD_FRAMES
    families = FAMILIES if difficulty == "Moyen" else HARD_FAMILIES
    bank = []

    for index, (theme, prompt, _options, answer, explanation) in enumerate(SOURCE_QUESTIONS):
        theme_key = normalize(theme)
        family = family_for(theme, families)
        candidates = [
            candidate for candidate in DEFINITION_BY_THEME
            if normalize(candidate) != theme_key and normalize(candidate) in family
        ]
        if len(candidates) < 3:
            candidates = [candidate for candidate in DEFINITION_BY_THEME if normalize(candidate) != theme_key]

        distractors = list(dict.fromkeys(DEFINITION_BY_THEME[candidate] for candidate in candidates))
        correct = DEFINITION_BY_THEME[theme]
        distractors = [option for option in distractors if option != correct]
        rng = random.Random(f"{difficulty}:{index}:{theme}")
        options = [correct] + rng.sample(distractors, 3)
        rng.shuffle(options)

        frame = frames[index % len(frames)]
        advanced_prompt = f"{prompt.rstrip()} {frame}"
        bank.append((theme, advanced_prompt, options, options.index(correct), explanation))

    return bank


MEDIUM_QUESTIONS = build_bank("Moyen")
HARD_QUESTIONS = build_bank("Difficile")
