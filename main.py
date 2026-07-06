#!/usr/bin/env python3
"""
Bot de détection de bonnes affaires LeBonCoin (mobilier design).

Usage:
    python main.py --config config.yaml

Prévu pour être lancé périodiquement via cron (ex: toutes les 30 minutes),
PAS en boucle infinie, pour rester raisonnable vis-à-vis du site.

Variables d'environnement requises (voir .env.example) :
    ANTHROPIC_API_KEY
    EMAIL_APP_PASSWORD
"""

import argparse
import os
import sys

import yaml
from dotenv import load_dotenv

from misspellings import build_search_keywords_for_model
from notifier import send_deal_alert
from scraper import polite_delay, scrape_search_results
from state import load_seen_ids, save_seen_ids
from vision import find_best_match_for_ad


def build_full_keyword_list(config: dict) -> list[str]:
    """
    Combine les mots-clés génériques de config.search.keywords avec les
    noms de modèles et leurs variantes orthographiques (explicites +
    auto-générées), pour maximiser les chances de retrouver des annonces
    mal orthographiées par le vendeur.
    """
    keywords = set(k.lower() for k in config["search"]["keywords"])

    for model in config["models"]:
        model_keywords = build_search_keywords_for_model(model)
        keywords.update(model_keywords)

    return sorted(keywords)


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="N'envoie pas d'email, affiche juste les résultats dans le terminal.",
    )
    args = parser.parse_args()

    load_dotenv()
    config = load_config(args.config)

    api_key = os.environ.get(config["anthropic"]["api_key_env_var"])
    if not api_key:
        sys.exit(f"Erreur: variable d'environnement {config['anthropic']['api_key_env_var']} non définie.")

    seen_ids = load_seen_ids(config["state_file"])
    models = config["models"]
    deals_found = []

    all_keywords = build_full_keyword_list(config)
    print(f"[*] {len(all_keywords)} mots-clés au total (dont variantes orthographiques)")

    for keyword in all_keywords:
        print(f"[*] Recherche : {keyword}")
        try:
            listings = scrape_search_results(
                keyword=keyword,
                category_id=config["search"]["category_id"],
                max_results=config["search"]["max_results_per_keyword"],
                region_code=config["search"].get("region_code"),
            )
        except Exception as e:
            print(f"    Erreur de scraping pour '{keyword}': {e}")
            continue

        new_listings = [l for l in listings if l["id"] not in seen_ids]
        print(f"    {len(listings)} annonces trouvées, {len(new_listings)} nouvelles")

        for listing in new_listings:
            seen_ids.add(listing["id"])

            if not listing["images"]:
                continue

            match = find_best_match_for_ad(
                image_urls=listing["images"],
                models=models,
                api_key=api_key,
                model_name=config["anthropic"]["model"],
                max_photos=config["anthropic"]["max_photos_per_ad"],
            )

            if not match:
                continue
            if match["confidence"] < config["anthropic"]["confidence_threshold"]:
                continue

            model_info = next((m for m in models if m["name"] == match["match"]), None)
            if not model_info:
                continue

            ref_price = model_info["reference_price_eur"]
            if listing["price"] <= config["deal_threshold_ratio"] * ref_price:
                deal = {
                    **listing,
                    **match,
                    "reference_price_eur": ref_price,
                }
                deals_found.append(deal)
                print(f"    💰 BONNE AFFAIRE : {listing['title']} - {listing['price']}€ "
                      f"(réf. {match['match']}: {ref_price}€) -> {listing['url']}")

            polite_delay(config["politeness"]["delay_between_requests_seconds"])

        polite_delay(config["politeness"]["delay_between_keywords_seconds"])

    save_seen_ids(config["state_file"], seen_ids)

    if deals_found:
        if args.dry_run:
            print(f"\n[dry-run] {len(deals_found)} bonne(s) affaire(s), email non envoyé.")
        else:
            send_deal_alert(deals_found, config["email"])
            print(f"\nEmail envoyé avec {len(deals_found)} bonne(s) affaire(s).")
    else:
        print("\nAucune bonne affaire cette fois-ci.")


if __name__ == "__main__":
    main()
