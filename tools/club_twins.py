"""Clubes do jogo original substituídos por um clube novo do Super Update com o mesmo elenco."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "config" / "super-update-world-2026.json"
MIN_PLAYERS = 8
MIN_SHARED = 0.8
MANUAL = {"brasilpelotas_bra": "gremioesportivobrasil_bra"}


def _file(path: str) -> str:
    name = path.rsplit("/", 1)[-1]
    return name[:-4] if name.endswith(".ban") else name


def find_superseded(clubs: dict) -> dict[str, str]:
    current = {path: club for path, club in clubs.items() if club.get("new") and club.get("division")}
    found = {}
    for path, club in clubs.items():
        if club.get("new") or club.get("division"):
            continue
        players = {p["name"] for p in club.get("players", [])}
        if len(players) < MIN_PLAYERS:
            continue
        hits = [other for other, data in current.items() if data.get("countryId") == club.get("countryId")
                and len(players & {p["name"] for p in data.get("players", [])}) >= MIN_SHARED * len(players)]
        if len(hits) == 1:
            found[_file(path)] = _file(hits[0])
    return found


@lru_cache(maxsize=1)
def superseded() -> dict[str, str]:
    found = find_superseded(json.loads(WORLD.read_text(encoding="utf-8"))["clubs"]) if WORLD.exists() else {}
    return {**found, **MANUAL}


def canonical(file: str | None) -> str | None:
    return superseded().get(file, file) if file else file
