"""Run python -m unittest to check the assignment rules without starting PyQt6."""

import unittest

from game_logic import Game21

class GameTests(unittest.TestCase):
    """Check scoring and dealing with controlled hands independent of shuffle order."""
    def setUp(self):
        """Start each test with a separate session so counters cannot leak between tests."""
        self.game = Game21()

    def test_deck_and_opening_deal(self):
        """Verify the deck has no duplicates and the opening hands consume four cards."""
        g = self.game
        self.assertEqual(len(g.deck), 52)
        self.assertEqual(len(set(g.deck)), 52)
        self.assertEqual(g.player_hand + g.dealer_hand, g.deck[:4])
        self.assertEqual(g.deck_position, 4)

    def test_multiple_aces(self):
        """Check hands that need one or both Aces reduced to one."""
        self.assertEqual(self.game.hand_total(["A♠", "A♥", "9♦"]), 21)
        self.assertEqual(self.game.hand_total(["A♠", "A♥", "K♦"]), 12)

    def test_dealer_reveals_draws_and_stands(self):
        """Check the visible card and the draw sequence when a high Ace becomes low."""
        g = self.game
        g.dealer_hand = ["A♠", "5♥"]
        self.assertEqual(g.dealer_total(), 5)
        g.deck[4:6] = ["K♦", "2♣"]
        self.assertEqual(g.play_dealer_turn(), ["K♦", "2♣"])
        self.assertEqual(g.dealer_total(), 18)

    def test_soft_17(self):
        """Confirm the dealer stands on 17 even when an Ace counts as 11."""
        self.game.dealer_hand = ["A♠", "6♥"]
        self.assertEqual(self.game.play_dealer_turn(), [])

    def test_outcomes_count_once(self):
        """Compare equal totals, longer hands and busts, then check repeated scoring."""
        for player, dealer, outcome in [
            ("A♠ K♥", "6♦ 8♣ 7♥", "pushes"),
            ("7♠ 7♥ 7♦", "A♦ Q♣", "pushes"),
            ("2♠ 3♥ 4♦ 4♣ 5♠", "K♣ Q♦", "losses"),
            ("9♠ 9♥", "10♣ 6♦ 8♥", "wins"),
            ("9♠ Q♥", "10♣ 8♦", "wins"),
        ]:
            with self.subTest(player=player):
                g = Game21()
                g.player_hand = player.split()
                g.dealer_hand = dealer.split()
                result = g.decide_winner()
                self.assertEqual(result, g.decide_winner())
                self.assertEqual(g.get_statistics()[outcome], 1)
                self.assertEqual(g.get_statistics()["total_rounds"], 1)

    def test_bust_locks_round(self):
        """Ensure further actions cannot change the score after a player bust."""
        g = self.game
        g.player_hand = ["K♠", "9♦"]
        g.deck[4] = "3♥"
        g.player_hit()
        self.assertTrue(g.round_over)
        self.assertIsNone(g.player_hit())
        self.assertIsNone(g.player_surrender())
        self.assertEqual(g.get_scores(), (0, 1))
