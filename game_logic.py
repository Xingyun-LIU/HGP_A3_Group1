import random

class Game21:
    def __init__(self):
        self.player_score = 0
        self.dealer_score = 0
        #Hatice Hazal - initialise counters to track the outcomes of completed game rounds
        self.statistics = {
            "wins": 0,
            "losses": 0,
            "pushes": 0
        }
        #Hatice Hazal - to store the result of the current round
        self.result = None
        self.new_round()

    #ROUND MANAGEMENT
    #Hatice Hazal - Initialise a new game round by resetting the deck, hands and round state
    def new_round(self):
        self.deck = self.create_deck()
        random.shuffle(self.deck)
        #Instead of removing cards from the deck,
        #we keep an index of the "next card" to deal.
        self.deck_position = 0
        #Hands start empty; cards will be dealt after UI calls deal_initial_cards()
        self.player_hand = []
        self.dealer_hand = []
        #The first dealer card starts hidden until Stand is pressed
        self.dealer_hidden_revealed = False
        self.round_over = False
        self.result = False
        #deal two starting cards for each player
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

    def draw_card(self):
        #draw the next card from the deck and increment the position pointer
        if self.deck_position >= len(self.deck):
            raise ValueError("No more cards in the deck")
        card = self.deck[self.deck_position]
        self.deck_position += 1
        return card
        print(f"Drawn card: {card}")  # Debugging output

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

    #Hatice Hazal - BLACKJACK RULES
    #I implemented additional winning conditions
    #Natural Blackjack: an Ace and a 10-value card in the initial hand
    #Triple Sevens: exactly three cards with a value of seven is a win
    #Five-Card Charlie: five cards without exceeding 21 is a win

    #check whether a hand contains a natural Blackjack
    def is_natural_blackjack(self, hand):
        if len(hand) != 2:
            return False
        ranks = [card[:-1] for card in hand]
        return (
            "A" in ranks
            and any(rank in ["10", "J", "Q", "K"] for rank in ranks)
        )
    #check whether the hand contains exactly three sevens.
    def has_triple_sevens(self, hand):
        return (
            len(hand) == 3
            and all(card[:-1] == "7" for card in hand)
        )
    #check whether the player has five cards that isn,t more than 21
    def has_five_card_charlie(self, hand):
        return len(hand) == 5 and self.hand_total(hand) <= 21

    #PLAYER ACTIONS

    #Hatice Hazal - This is a method to handle the player's Hit action by drawing a card and checking for a bust
    def player_hit(self):
      #to prevent further actions after the round ends.
        if self.round_over:
            return None
        #to draw one card and add it to the player's hand.
        card = self.draw_card()
        self.player_hand.append(card)
        #to check whether the player has exceeded 21.
        if self.player_total() > 21:
            self.decide_winner()
        return card

    #Hatice Hazal - This is to allow the player to surrender their hand and end the current round
    def player_surrender(self):
        if self.round_over:
            return None
        self.result = "Player surrendered. Dealer wins."
        self.dealer_score += 1
        self.statistics["losses"] += 1
        self.round_over = True
        return self.result

    #DEALER ACTIONS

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

    #Hatice Hazal - Handle the dealer,s turn by drawing cards until reaching a total of 17 or higher
    def play_dealer_turn(self):
        #dealer must hit until their total is 17 or more, then stand
        #Remove pass when complete.
        if not self.dealer_hidden_revealed:
            self.reveal_dealer_card()
            #store any additional cards drawn by the dealer
            new_cards = []
        #the dealer must draw while their total is below 17
        while self.dealer_total() < 17:
            card= self.draw_card()
            self.dealer_hand.append(self.draw_card())
            new_cards.append(card)
        return new_cards 
    
    #WINNER DETERMINATION
    #Hatice Hazal - Compare the final player and dealer totals to determine the round outcome
    def decide_winner(self):
         #to prevent the same round from being scored more than once
        if self.round_over:
            return self.result
        
        #reveal the dealer's full hand before comparing totals
        self.reveal_dealer_card()
        player_total = self.player_total()
        dealer_total = self.hand_total(self.dealer_hand)

        #check for natural Blackjack before other winning conditions
        player_blackjack = self.is_natural_blackjack(self.player_hand)
        dealer_blackjack = self.is_natural_blackjack(self.dealer_hand)

        #to determine the winner based on the final totals
        if player_blackjack and dealer_blackjack:
            self.result = "Both have Blackjack! It's a tie."
            self.statistics["pushes"] += 1
        elif player_blackjack:
            self.result = "Player wins with Natural Blackjack!"
            self.player_score += 1
            self.statistics["wins"] += 1
        elif dealer_blackjack:
            self.result = "Dealer wins with Natural Blackjack!"
            self.dealer_score += 1
            self.statistics["losses"] += 1
        if player_total > 21:
            self.result = "Dealer wins! Player busts."
            self.dealer_score += 1
            self.statistics["losses"] += 1
        elif dealer_total > 21:
            self.result = "Player wins! Dealer busts."
            self.player_score += 1
            self.statistics["wins"] += 1
        elif self.has_triple_sevens(self.player_hand):
            self.result = "Player wins with Triple Sevens!"
            self.player_score += 1
            self.statistics["wins"] += 1
        elif self.has_five_card_charlie(self.player_hand):
            self.result = "Player wins with Five-Card Charlie!"
            self.player_score += 1
            self.statistics["wins"] += 1
        elif player_total > dealer_total:
            self.result = "Player wins!"
            self.player_score += 1
            self.statistics["losses"] += 1
            self.statistics["wins"] += 1
        elif dealer_total > player_total:
            self.result = "Dealer wins!"
            self.dealer_score += 1
            self.statistics["losses"] += 1
        else:
            self.result = "It's a tie!"
            self.statistics["pushes"] += 1
        #mark the round as finished
        self.round_over = True
        return self.result

    def get_scores(self):
        # Return the current scores as a tuple (player_score, dealer_score)
        return self.player_score, self.dealer_score

    #Hatice Hazal - STATISTICS
    #This will calculate the win rate for player by tracking wins, losses and ties
    # Calculate and return the player's overall game statistics and win percentage.
    def get_statistics(self):
        #calculate the number of completed rounds.
        total_rounds = (
            self.statistics["wins"]
            + self.statistics["losses"]
            + self.statistics["pushes"]
        )
        #calculate the percentage of rounds won.
        if total_rounds > 0:
            win_percentage = (
                self.statistics["wins"] / total_rounds
            ) * 100
        else:
            win_percentage = 0
        #return the statistics for the UI.
        return {
            "wins": self.statistics["wins"],
            "losses": self.statistics["losses"],
            "pushes": self.statistics["pushes"],
            "total_rounds": total_rounds,
            "win_percentage": round(win_percentage, 2)
        }
    #reset all accumulated statistics and scoreboard values.
    def reset_statistics(self):
        self.statistics = {
            "wins": 0,
            "losses": 0,
            "pushes": 0
        }
        self.player_score = 0
        self.dealer_score = 0