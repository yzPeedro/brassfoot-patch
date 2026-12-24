import unittest
from collections import Counter

from tools.player_traits import LEGACY_DEFAULTS, TRAIT_WEIGHTS, compatible, derive_traits, is_estimate
from tools.refresh_traits import new_traits


def player(position, traits, name="Jogador Teste", hash_=0, tid=700_000_000):
    return {"name": name, "e": position, "g": traits[0], "h": traits[1], "hash": hash_, "tid": tid}


class PlayerTraitsTests(unittest.TestCase):
    def test_same_player_always_gets_the_same_pair(self):
        self.assertEqual(derive_traits(2, "José da Silva Souza"), derive_traits(2, "Jose da Silva"))

    def test_distribution_follows_the_original_game(self):
        for position, options in TRAIT_WEIGHTS.items():
            drawn = Counter(derive_traits(position, f"Nome{n} Sobrenome{n}") for n in range(5000))
            total = sum(weight for _, weight in options)
            for traits, weight in options:
                self.assertAlmostEqual(drawn[traits] / 5000, weight / total, delta=0.04)
                self.assertTrue(compatible(position, traits))

    def test_centre_back_never_gets_finishing(self):
        self.assertFalse(compatible(2, (9, 13)))
        self.assertTrue(all(9 not in traits for traits, _ in TRAIT_WEIGHTS[2]))

    def test_estimates_cover_old_and_new_defaults(self):
        self.assertTrue(is_estimate(2, "Fulano", LEGACY_DEFAULTS[2]))
        self.assertTrue(is_estimate(2, "Fulano", derive_traits(2, "Fulano")))

    def test_refresh_touches_only_generic_or_incompatible_players(self):
        self.assertEqual(new_traits(player(2, (7, 10)), False)[1], "generica")
        self.assertIsNone(new_traits(player(2, (7, 10), hash_=5), False))
        self.assertIsNone(new_traits(player(2, (7, 10), tid=1234), False))
        self.assertEqual(new_traits(player(2, (9, 13), hash_=5, tid=1234), False)[1], "incompativel")
        self.assertEqual(new_traits(player(4, (9, 13), hash_=6), True)[1], "generica")


if __name__ == "__main__":
    unittest.main()
