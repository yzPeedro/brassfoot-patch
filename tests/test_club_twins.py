import json
import re
import unittest
from pathlib import Path

from tools.club_twins import canonical, find_superseded, superseded

ROOT = Path(__file__).resolve().parents[1]
COMPETITION_FILES = [
    *sorted((ROOT / "config" / "estaduais").glob("[A-Z][A-Z].json")),
    *sorted((ROOT / "config" / "regionais").glob("*.json")),
    ROOT / "config" / "competitions" / "brasil-2026.json",
    ROOT / "config" / "continental-cups-2026.json",
]


def squad(*names):
    return [{"name": name} for name in names]


class ClubTwinsTests(unittest.TestCase):
    def test_original_club_with_same_squad_as_new_division_club_is_superseded(self):
        players = [f"Jogador {i}" for i in range(20)]
        clubs = {
            "teams/velho_bra.ban": {"countryId": 29, "new": False, "division": None, "players": squad(*players)},
            "teams/novo_bra.ban": {"countryId": 29, "new": True, "division": "A", "players": squad(*players[:18], "X", "Y")},
            "teams/outro_arg.ban": {"countryId": 11, "new": True, "division": "A", "players": squad(*players)},
            "teams/pequeno_bra.ban": {"countryId": 29, "new": False, "division": None, "players": squad("A", "B")},
        }
        self.assertEqual(find_superseded(clubs), {"velho_bra": "novo_bra"})

    def test_known_brazilian_twins(self):
        twins = superseded()
        self.assertEqual(twins.get("atleticomg_bra"), "atleticomineiro_bra")
        self.assertEqual(twins.get("atleticopr_bra"), "athleticoparanaense_bra")
        self.assertEqual(twins.get("atleticogo_bra"), "atleticogoianiense_bra")
        self.assertEqual(twins.get("brasilpelotas_bra"), "gremioesportivobrasil_bra")
        self.assertEqual(canonical("flamengo_bra"), "flamengo_bra")
        self.assertIsNone(canonical(None))

    def test_competitions_use_the_club_the_player_can_choose(self):
        twins = superseded()
        self.assertTrue(twins)
        for path in COMPETITION_FILES:
            text = path.read_text(encoding="utf-8")
            json.loads(text)
            for old, new in twins.items():
                with self.subTest(file=path.name, club=old):
                    self.assertIsNone(re.search(r'"(teams/)?' + re.escape(old) + r'(\.ban)?"', text),
                                      f"{path.name} usa {old}; o clube das divisões é {new}")


if __name__ == "__main__":
    unittest.main()
