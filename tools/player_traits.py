"""Características estimadas de jogadores sem dado individual.

O par é sorteado de forma estável pelo nome e pela posição, com a frequência dos pares
do jogo original. É uma estimativa de representação, não uma avaliação do atleta.
"""
from __future__ import annotations

import hashlib

from tools.collect_live_rosters import key
from tools.roster_position_map import display_player_name

LEGACY_DEFAULTS = {0: (2, 0), 1: (6, 12), 2: (7, 10), 3: (11, 12), 4: (9, 13)}

TRAIT_WEIGHTS = {
    0: (((2, 0), 392), ((0, 3), 354), ((0, 1), 349), ((1, 2), 344), ((3, 1), 344)),
    1: (((10, 11), 391), ((10, 9), 380), ((6, 13), 379), ((6, 10), 356), ((9, 13), 355), ((9, 11), 337),
        ((10, 13), 333)),
    2: (((7, 12), 540), ((7, 10), 518), ((10, 13), 512), ((5, 12), 508), ((7, 5), 505)),
    3: (((7, 10), 749), ((9, 11), 747), ((11, 9), 547), ((10, 9), 463), ((7, 9), 247), ((4, 9), 247),
        ((7, 13), 247), ((4, 13), 241), ((4, 8), 238), ((10, 11), 233), ((4, 11), 232), ((10, 13), 228),
        ((7, 5), 226), ((7, 11), 210)),
    4: (((9, 5), 1044), ((9, 13), 409), ((13, 9), 356), ((8, 9), 341), ((9, 8), 330), ((5, 13), 310)),
}

ROLE_TRAITS = {
    0: frozenset({0, 1, 2, 3}),
    1: frozenset({6, 7, 9, 10, 11, 12, 13}),
    2: frozenset({5, 7, 10, 11, 12, 13}),
    3: frozenset({4, 5, 7, 8, 9, 10, 11, 12, 13}),
    4: frozenset({4, 5, 6, 7, 8, 9, 11, 12, 13}),
}


def derive_traits(position: int, name: str) -> tuple[int, int]:
    options = TRAIT_WEIGHTS[position]
    token = f"traits-v1:{position}:{key(display_player_name(name))}"
    draw = int.from_bytes(hashlib.sha256(token.encode()).digest()[:8], "big") % sum(w for _, w in options)
    for traits, weight in options:
        if draw < weight:
            return traits
        draw -= weight
    raise AssertionError("sorteio fora da tabela")


def compatible(position: int, traits) -> bool:
    return all(code in ROLE_TRAITS[position] for code in traits)


def is_estimate(position: int, name: str, traits) -> bool:
    return position in TRAIT_WEIGHTS and tuple(traits) in (LEGACY_DEFAULTS[position], derive_traits(position, name))
