"""
Génère des variantes orthographiques courantes d'un nom de modèle/marque,
pour retrouver les annonces où le vendeur a mal orthographié le nom
(très fréquent sur les noms de designers/marques étrangers).

Deux sources de variantes :
1. Variantes explicites fournies dans config.yaml (misspellings: [...])
2. Variantes générées automatiquement via des règles génériques
   (accents, lettres doublées, substitutions phonétiques courantes en
   français : ph/f, c/k, s/z, y/i, qu/k...)

Le but n'est pas l'exhaustivité mais d'augmenter le rappel sans générer
un nombre ingérable de requêtes.
"""

import unicodedata

# Substitutions phonétiques fréquentes (bidirectionnelles) observées dans les
# fautes de frappe/orthographe sur des noms de designers ou marques.
PHONETIC_SUBSTITUTIONS = [
    ("ph", "f"),
    ("c", "k"),
    ("k", "c"),
    ("s", "z"),
    ("z", "s"),
    ("y", "i"),
    ("i", "y"),
    ("qu", "k"),
    ("ck", "k"),
    ("x", "cs"),
]

DOUBLED_LETTERS = ["l", "s", "t", "m", "n", "p", "r", "f"]


def _strip_accents(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(c for c in normalized if not unicodedata.combining(c))


def _toggle_doubled_letters(word: str) -> set[str]:
    variants = set()
    for letter in DOUBLED_LETTERS:
        double = letter * 2
        if double in word:
            variants.add(word.replace(double, letter))  # ll -> l
        elif letter in word:
            variants.add(word.replace(letter, double, 1))  # l -> ll (1re occurrence)
    return variants


def _apply_phonetic_substitutions(word: str) -> set[str]:
    variants = set()
    for original, replacement in PHONETIC_SUBSTITUTIONS:
        if original in word:
            variants.add(word.replace(original, replacement))
    return variants


def generate_auto_variants(name: str, max_variants: int = 6) -> list[str]:
    """Génère automatiquement des variantes orthographiques plausibles d'un nom."""
    base = _strip_accents(name.lower())
    variants = {base}

    variants |= _toggle_doubled_letters(base)
    variants |= _apply_phonetic_substitutions(base)

    # Combine les deux règles pour quelques variantes supplémentaires
    for v in list(variants):
        variants |= _apply_phonetic_substitutions(v)

    variants.discard(base)  # on ne veut que les variantes, pas l'original
    return list(variants)[:max_variants]


def build_search_keywords_for_model(model: dict, max_auto_variants: int = 6) -> list[str]:
    """
    Construit la liste complète des mots-clés de recherche pour un modèle :
    nom original + variantes explicites (config) + variantes auto-générées.
    """
    keywords = {model["name"].lower()}

    # Variantes explicites définies manuellement dans config.yaml
    for variant in model.get("misspellings", []):
        keywords.add(variant.lower())

    # Variantes générées automatiquement à partir du nom ET des variantes explicites
    for word in list(keywords):
        for auto_variant in generate_auto_variants(word, max_auto_variants):
            keywords.add(auto_variant)

    return sorted(keywords)
