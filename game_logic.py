gitimport random

class Game21:
    def __init__(self):
        self.player_score = 0
        self.dealer_score = 0
        self.new_round()

    # ROUND MANAGEMENT

    def new_round(self):
        """
        Prepares for a new round
        Suggested process:
        - Create and shuffle a new deck
        - Reset card pointer
        - Empty both hands
        - Reset whether the dealer's hidden card has been revealed
        """
        self.deck = self.create_deck()
        random.shuffle(self.deck)

        # Instead of removing cards from the deck,
        # we keep an index of the "next card" to deal.
        self.deck_position = 0

        # Hands start empty; cards will be dealt after UI calls deal_initial_cards()
        self.player_hand = []
        self.dealer_hand = []

        # The first dealer card starts hidden until Stand is pressed
        self.dealer_hidden_revealed = False
        self.round_over=False
        self.deal_initial_cards()

    def deal_initial_cards(self):
        """
        Deal two cards each to player and dealer.
        """
        self.player_hand = [self.draw_card(), self.draw_card()]
        self.dealer_hand = [self.draw_card(), self.draw_card()]

    # DECK AND CARD DRAWING

    def create_deck(self):
        """
        Create a standard 52-card deck represented as text strings, e.g.:
        'A♠', '10♥', 'K♦'.

        Ranks: A, 2–10, J, Q, K
        Suits: spades, hearts, diamonds, clubs (with unicode symbols)
        """
        ranks = ["A"] + [str(n) for n in range(2, 11)] + ["J", "Q", "K"]
        suits = ["♠", "♥", "♦", "♣"]
        return [f"{rank}{suit}" for rank in ranks for suit in suits]

    #HHG I fixed the draw card method provided in the template.
    #The original method had a print() statement after return card. Python never executes code after a return statement, so that debug statement was unreachable.
    #So I chose to remove it.
    def draw_card(self):
        #draw the next card from the deck and increment the position pointer
        if self.deck_position >= len(self.deck):
            raise ValueError("No more cards in the deck")
        card = self.deck[self.deck_position]
        self.deck_position += 1
        return card
        

    # HAND VALUES + ACE HANDLING

    def card_value(self, card):
        """
        Convert a card string into its numeric value.

        Rules:
        - Number cards = their number (2–10)
        - J, Q, K = 10
        - A is normally 11, may later count as 1 if needed
        """
        rank = card[:-1]  # everything except the suit symbol

        if rank in ["J", "Q", "K"]:
            return 10

        if rank == "A":
            return 11  # Initially treat Ace as 11

        # Otherwise it's a number from 2 to 10
        return int(rank)

    def hand_total(self, hand):
        total=sum(self.card_value(card) for card in hand)
        # Adjust for Aces if total is over 21
        aces = sum(1 for card in hand if card[:-1] == "A")
        while total > 21 and aces:
            total -= 10  # Count one Ace as 1 instead of 11
            aces -= 1
        return total    

    # PLAYER ACTIONS

    def player_hit(self):
        # Player takes a card from the deck and adds it to their hand.
        if self.round_over:
            return None  # No action if the round is over
        card = self.draw_card()
        self.player_hand.append(card)
        return card

    def player_total(self):
        #Return the player's total. Remove pass when complete.
        return self.hand_total(self.player_hand)

    # DEALER ACTIONS

    def reveal_dealer_card(self):
        # Called when the player presses Stand. After this, the UI should show both dealer cards. Remove pass when complete.
        self.dealer_hidden_revealed = True


    def dealer_total(self):
        # Return the dealer's total. Remove pass when complete.
        if self.dealer_hidden_revealed:
            return self.hand_total(self.dealer_hand)
        else:
            # Hide the value of the hidden card
            return self.card_value(self.dealer_hand[0])

    def play_dealer_turn(self):
        # Dealer must hit until their total is 17 or more, then stand.  Remove pass when complete.
        if not self.dealer_hidden_revealed:
            self.reveal_dealer_card()
            new_cards = []
        
        while self.dealer_total() < 17:
            card= self.draw_card()
            self.dealer_hand.append(self.draw_card())
            new_cards.append(card)
        return new_cards  # Return the list of new cards drawn by the dealer

    # WINNER DETERMINATION

    def decide_winner(self):
        # Determine the winner of the round based on the final totals. Remove pass when complete.
        player_total = self.player_total()
        dealer_total = self.dealer_total()
        if player_total > 21:
            result = "Dealer wins! Player busts."
            self.dealer_score += 1
        elif dealer_total > 21:
            result = "Player wins! Dealer busts."
            self.player_score += 1
        elif player_total > dealer_total:
            result = "Player wins!"
            self.player_score += 1
        elif dealer_total > player_total:
            result = "Dealer wins!"
            self.dealer_score += 1
        else:
            result = "It's a tie!"
        self.round_over = True
        return result

    def get_scores(self):
        # Return the current scores as a tuple (player_score, dealer_score)
        return self.player_score, self.dealer_score

