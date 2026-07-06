"""Gestion de la persistance des annonces déjà traitées."""

import json
import os


def load_seen_ids(state_file: str) -> set:
    if not os.path.exists(state_file):
        return set()
    with open(state_file, "r", encoding="utf-8") as f:
        try:
            return set(json.load(f))
        except json.JSONDecodeError:
            return set()


def save_seen_ids(state_file: str, seen_ids: set) -> None:
    with open(state_file, "w", encoding="utf-8") as f:
        json.dump(list(seen_ids), f)
