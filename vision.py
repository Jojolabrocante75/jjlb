"""
Analyse des photos d'annonces via l'API Claude (vision).

Pour chaque photo, on demande à Claude de dire si elle correspond à l'un
des modèles de la liste fermée définie dans config.yaml, avec un niveau
de confiance.
"""

import base64
import json
import re

import anthropic
import requests

PROMPT_TEMPLATE = """Tu es un expert en mobilier design et vintage.

Voici une liste FERMÉE de modèles de meubles que je cherche à repérer :
{models_list}

Regarde attentivement la photo fournie. Est-ce que cette photo montre l'un
des modèles listés ci-dessus ? Il peut y avoir des variantes de couleur/matière,
concentre-toi sur la FORME et les caractéristiques structurelles du meuble.

Réponds UNIQUEMENT avec un objet JSON, sans texte avant ni après, sans balises
markdown, au format exact suivant :
{{"match": "<nom exact du modèle ou null si aucun ne correspond>", "confidence": <nombre entre 0 et 1>, "reasoning": "<courte justification en une phrase>"}}
"""


def _format_models_list(models: list[dict]) -> str:
    lines = []
    for m in models:
        lines.append(f"- {m['name']}: {m.get('description', '')}")
    return "\n".join(lines)


def _download_image_b64(url: str) -> tuple[str, str] | None:
    try:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
    except requests.RequestException:
        return None

    content_type = resp.headers.get("content-type", "image/jpeg")
    if "image" not in content_type:
        content_type = "image/jpeg"

    return base64.standard_b64encode(resp.content).decode("utf-8"), content_type


def _parse_json_response(text: str) -> dict | None:
    cleaned = re.sub(r"```json|```", "", text).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return None


def classify_image(
    image_url: str,
    models: list[dict],
    api_key: str,
    model_name: str = "claude-sonnet-4-6",
) -> dict | None:
    """
    Retourne {"match": str|None, "confidence": float, "reasoning": str}
    ou None en cas d'échec (image non téléchargeable, réponse non parsable...).
    """
    image_data = _download_image_b64(image_url)
    if image_data is None:
        return None
    b64_data, media_type = image_data

    client = anthropic.Anthropic(api_key=api_key)
    prompt = PROMPT_TEMPLATE.format(models_list=_format_models_list(models))

    response = client.messages.create(
        model=model_name,
        max_tokens=300,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": b64_data,
                        },
                    },
                    {"type": "text", "text": prompt},
                ],
            }
        ],
    )

    text_parts = [block.text for block in response.content if block.type == "text"]
    full_text = "\n".join(text_parts)
    return _parse_json_response(full_text)


def find_best_match_for_ad(
    image_urls: list[str],
    models: list[dict],
    api_key: str,
    model_name: str,
    max_photos: int,
) -> dict | None:
    """Analyse jusqu'à max_photos photos d'une annonce, retourne le meilleur match trouvé."""
    best = None
    for url in image_urls[:max_photos]:
        result = classify_image(url, models, api_key, model_name)
        if result and result.get("match"):
            if best is None or result.get("confidence", 0) > best.get("confidence", 0):
                best = result
                best["photo_url"] = url
    return best
