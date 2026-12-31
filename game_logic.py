"""Manage Game of 21 rounds and session statistics independently of PyQt6."""

# Based on the lecturer’s Assignment 3 starter script, game_logic.py.

import random

# Hatice Hazal contributed round setup, deck creation, scoring, dealer play and statistics.
class Game21:
    """Keep the deck and both hands for one round, with counters shared across rounds."""
    def __init__(self):
        """Start a session with zero scores and a shuffled opening deal."""
        self.player_score = 0
        self.dealer_score = 0

        self.statistics = {
            "wins": 0,
            "losses": 0,
            "pushes": 0
        }
        self.result = None
        self.new_round()

    def new_round(self):
        """Replace the deck and both hands while retaining completed session results."""
        self.deck = self.create_deck()
        random.shuffle(self.deck)

        # The index advances through the shuffled list without removing cards.
        self.deck_position = 0

        self.dealer_hidden_revealed = False

        self.round_over = False
        self.result = None

        self.deal_initial_cards()

    def deal_initial_cards(self):
        """Deal two cards to each hand, reserving the first dealer card as face down."""
        self.player_hand = [self.draw_card(), self.draw_card()]
        self.dealer_hand = [self.draw_card(), self.draw_card()]

    def create_deck(self):
        """Return 52 distinct rank-and-suit strings, one for each rank and suit pair."""
        ranks = ["A"] + [str(n) for n in range(2, 11)] + ["J", "Q", "K"]
        suits = ["♠", "♥", "♦", "♣"]

        return [f"{rank}{suit}" for rank in ranks for suit in suits]

    def draw_card(self):
        """Return the next unused card or raise ValueError if the deck is exhausted."""
        if self.deck_position >= len(self.deck):
            raise ValueError("No more cards in the deck")

        card = self.deck[self.deck_position]

        self.deck_position += 1

        return card

    def card_value(self, card):
        """Return the value of a card string such as 10♥. Aces start at 11."""
        rank = card[:-1]

        if rank in ["J", "Q", "K"]:
            return 10

        if rank == "A":
            return 11

        return int(rank)

    def hand_total(self, hand):
        """Score hand, a list of card strings, using the best available Ace values."""
        total = sum(self.card_value(card) for card in hand)

        aces = sum(1 for card in hand if card[:-1] == "A")
        while total > 21 and aces:
            # Changing one Ace from 11 to 1 subtracts exactly ten points.
            total -= 10
            aces -= 1
        return total

    def player_total(self):
        """Return the current player total with all Ace adjustments applied."""
        return self.hand_total(self.player_hand)

    def player_hit(self):
        """Return the drawn card, scoring a bust immediately, or None after the round ends."""
        if self.round_over:
            return None
        card = self.draw_card()
        self.player_hand.append(card)
        if self.player_total() > 21:
            self.decide_winner()
        return card

    def player_surrender(self):
        """Count a surrender as one loss and return its message, or None if already over."""
        if self.round_over:
            return None
        self.result = "Player surrendered. Dealer wins."
        self.dealer_score += 1
        self.statistics["losses"] += 1
        self.round_over = True
        return self.result

    def reveal_dealer_card(self):
        """Allow dealer_total to include the previously hidden card."""
        self.dealer_hidden_revealed = True

    def dealer_total(self):
        """Return the visible card value before reveal and the complete total afterwards."""
        if self.dealer_hidden_revealed:
            return self.hand_total(self.dealer_hand)
        # The interface hides index 0 and shows the second card.
        return self.card_value(self.dealer_hand[1])

    def play_dealer_turn(self):
        """Reveal the hand, draw below 17 and return only the new cards in deal order."""
        self.reveal_dealer_card()

        new_cards = []

        # Stand on 17, including a soft 17 with an Ace valued at 11.
        while self.dealer_total() < 17:
            card = self.draw_card()
            self.dealer_hand.append(card)
            new_cards.append(card)

        return new_cards

    def decide_winner(self):
        """Return the result message. Repeated calls reuse the result without scoring twice."""
        if self.round_over:
            return self.result

        self.reveal_dealer_card()
        player_total = self.player_total()
        dealer_total = self.hand_total(self.dealer_hand)

        # Assignment 3 compares totals only. Card count and ranks never break ties.
        if player_total > 21:
            self.result = "Dealer wins! Player busts."
            self.dealer_score += 1
            self.statistics["losses"] += 1
        elif dealer_total > 21:
            self.result = "Player wins! Dealer busts."
            self.player_score += 1
            self.statistics["wins"] += 1
        elif player_total > dealer_total:
            self.result = "Player wins!"
            self.player_score += 1
            self.statistics["wins"] += 1

        elif dealer_total > player_total:
            self.result = "Dealer wins!"
            self.dealer_score += 1
            self.statistics["losses"] += 1

        else:
            self.result = "Push (tie)!"
            self.statistics["pushes"] += 1

        self.round_over = True

        return self.result

    def get_scores(self):
        """Return a pair of session win counts in player, dealer order."""
        return self.player_score, self.dealer_score

    def get_statistics(self):
        """Return a snapshot of wins, losses, pushes and the number of completed rounds."""
        total_rounds = (
            self.statistics["wins"]
            + self.statistics["losses"]
            + self.statistics["pushes"]
        )

        return {
            "wins": self.statistics["wins"],
            "losses": self.statistics["losses"],
            "pushes": self.statistics["pushes"],
            "total_rounds": total_rounds,
        }

    def reset_statistics(self):
        """Clear session counters without changing the current cards or turn."""
        self.statistics = {
            "wins": 0,
            "losses": 0,
            "pushes": 0
        }
        self.player_score = 0
        self.dealer_score = 0
