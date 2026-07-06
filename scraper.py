"""
Scraper LeBonCoin.

Approche : plutôt que de dépendre de classes CSS fragiles (qui changent souvent
sur les sites en React/Next.js), on cherche directement le JSON de données
embarqué dans la page (script __NEXT_DATA__ ou équivalent), et on parcourt
récursivement ce JSON pour trouver les objets qui ressemblent à des annonces
(présence de clés comme id/list_id, price, subject/title).

C'est plus robuste qu'un scraping par sélecteurs CSS, mais PAS infaillible :
si LeBonCoin change fortement sa structure de données, il faudra adapter
la fonction `_looks_like_ad`.

IMPORTANT : inspecte la page réelle (clic droit > Afficher le code source,
ou l'onglet Network > Fetch/XHR dans les devtools) avant un usage en
production, pour vérifier que la structure correspond à ce qui est attendu ici.
"""

import json
import random
import time
from typing import Any, Iterator

from playwright.sync_api import sync_playwright

BASE_SEARCH_URL = "https://www.leboncoin.fr/recherche"

AD_ID_KEYS = {"id", "list_id", "ad_id"}
AD_PRICE_KEYS = {"price", "price_cents"}
AD_TITLE_KEYS = {"subject", "title", "name"}
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")


def _looks_like_ad(obj: dict) -> bool:
    keys = set(obj.keys())
    return bool(keys & AD_ID_KEYS) and bool(keys & AD_PRICE_KEYS) and bool(keys & AD_TITLE_KEYS)


def _walk(obj: Any) -> Iterator[dict]:
    """Parcourt récursivement une structure JSON et yield les dicts qui ressemblent à des annonces."""
    if isinstance(obj, dict):
        if _looks_like_ad(obj):
            yield obj
        for v in obj.values():
            yield from _walk(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from _walk(item)


def _extract_price(ad: dict) -> float | None:
    for key in AD_PRICE_KEYS:
        if key in ad and ad[key] is not None:
            val = ad[key]
            if isinstance(val, list):  # LBC renvoie parfois price: [123]
                val = val[0] if val else None
            if val is None:
                continue
            return float(val) / 100 if key == "price_cents" else float(val)
    return None


def _extract_title(ad: dict) -> str:
    for key in AD_TITLE_KEYS:
        if key in ad and isinstance(ad[key], str):
            return ad[key]
    return "Sans titre"


def _extract_id(ad: dict) -> str:
    for key in AD_ID_KEYS:
        if key in ad:
            return str(ad[key])
    return ""


def _extract_url(ad: dict) -> str:
    url = ad.get("url") or ad.get("permalink") or ad.get("link")
    if url and url.startswith("http"):
        return url
    ad_id = _extract_id(ad)
    return f"https://www.leboncoin.fr/ad/{ad_id}" if ad_id else ""


def _find_images(obj: Any) -> list[str]:
    """Cherche toute liste de strings ressemblant à des URLs d'images dans l'objet."""
    found = []

    def _rec(o):
        if isinstance(o, dict):
            for v in o.values():
                _rec(v)
        elif isinstance(o, list):
            for item in o:
                if isinstance(item, str) and item.lower().endswith(IMAGE_EXTENSIONS):
                    found.append(item)
                else:
                    _rec(item)

    _rec(obj)
    return list(dict.fromkeys(found))  # dédoublonne en gardant l'ordre


def build_search_url(keyword: str, category_id: int, region_code: str | None) -> str:
    params = [f"category={category_id}", f"text={keyword.replace(' ', '%20')}"]
    if region_code:
        params.append(f"locations={region_code}")
    return f"{BASE_SEARCH_URL}?{'&'.join(params)}"


def scrape_search_results(
    keyword: str,
    category_id: int,
    max_results: int,
    region_code: str | None = None,
    headless: bool = True,
) -> list[dict]:
    """Retourne une liste de dicts: {id, title, price, url, images}"""
    url = build_search_url(keyword, category_id, region_code)
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            )
        )
        page.goto(url, wait_until="networkidle", timeout=30000)

        # Tente de trouver le JSON de données embarqué (Next.js ou équivalent)
        json_blobs = []
        for script_id in ["__NEXT_DATA__"]:
            el = page.query_selector(f"script#{script_id}")
            if el:
                try:
                    json_blobs.append(json.loads(el.inner_text()))
                except json.JSONDecodeError:
                    pass

        # Fallback: tous les <script type="application/json">
        if not json_blobs:
            for el in page.query_selector_all('script[type="application/json"]'):
                try:
                    json_blobs.append(json.loads(el.inner_text()))
                except json.JSONDecodeError:
                    continue

        browser.close()

    seen_ids = set()
    for blob in json_blobs:
        for ad in _walk(blob):
            ad_id = _extract_id(ad)
            if not ad_id or ad_id in seen_ids:
                continue
            price = _extract_price(ad)
            if price is None:
                continue
            seen_ids.add(ad_id)
            results.append(
                {
                    "id": ad_id,
                    "title": _extract_title(ad),
                    "price": price,
                    "url": _extract_url(ad),
                    "images": _find_images(ad)[:6],
                }
            )
            if len(results) >= max_results:
                return results

    return results


def polite_delay(delay_range: list[int]) -> None:
    time.sleep(random.uniform(delay_range[0], delay_range[1]))
