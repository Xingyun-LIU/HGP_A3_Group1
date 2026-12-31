import random

class Game21:
    def __init__(self):
        #Hatice Hazal - initalise the scoreboard for both player and dealer
        self.player_score = 0
        self.dealer_score = 0

        #initialise counters to track the outcomes of completed game rounds
        self.statistics = {
            "wins": 0,
            "losses": 0,
            "pushes": 0
        }
        #to store the result of the current round
        self.result = None
        self.new_round()

    #ROUND MANAGEMENT
    #Hatice Hazal - Initialise a new game round by resetting the deck, hands and round state
    def new_round(self):
        #create a new deck and randomly shuffle the cards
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

        #mark the round as active and clear past results
        self.round_over = False
        self.result = None

        #deal two starting cards for each player
        self.deal_initial_cards()

    def deal_initial_cards(self):
        #deal two cards to the player and dealer
        #the cards are taken from shuffled deck
        self.player_hand = [self.draw_card(), self.draw_card()]
        self.dealer_hand = [self.draw_card(), self.draw_card()]

    #DECK AND CARD DRAWING
    #Hatice Hazal - This is to create a standard 52-card deck represented as text strings
    #Each card contains a rank and a suit, for example 'A♠' or '10♥'
    def create_deck(self):
        #define all possible cards and suits
        ranks = ["A"] + [str(n) for n in range(2, 11)] + ["J", "Q", "K"]
        suits = ["♠", "♥", "♦", "♣"]

        #combine every rank with every suit to create a full deck
        return [f"{rank}{suit}" for rank in ranks for suit in suits]

    def draw_card(self):
        #draw the next card from the deck and increment the position pointer
        if self.deck_position >= len(self.deck):
            raise ValueError("No more cards in the deck")
        
        #get the next card using the current deck position
        card = self.deck[self.deck_position]

        #move the position forward so the same card is not drawn again
        self.deck_position += 1

        return card
    
        #debugging output
        print(f"Drawn card: {card}")

    #HAND VALUES + ACE HANDLING
    #Hatice Hazal - Convert a card string into it's numerical value
    #Number cards are worth their face value,
    #J, Q and K are worth 10
    #An Ace initially counts as 11, however depending on how the round goes it can also be counted 1
    def card_value(self, card):

        #remove the suit symbol to identift the card's rank
        rank = card[:-1]  

        #face cards are worth 10 points
        if rank in ["J", "Q", "K"]:
            return 10

        #initially count ace as 11 points
        if rank == "A":
            return 11 ,

        #convert number cards into integers
        return int(rank)

    def hand_total(self, hand):
        #add together the values of all cards in hand
        total=sum(self.card_value(card) for card in hand)

        #adjust for Aces if total is over 21
        aces = sum(1 for card in hand if card[:-1] == "A")
        while total > 21 and aces:
            #count one Ace as 1 instead of 11 if the total is over 21
            total -= 10 
            aces -= 1
        return total    
 
    #PLAYER TOTALS
    #Hatice Hazal - This is to return the player's current hand total
    #this method is used by app.py
    def player_total(self):
        return self.hand_total(self.player_hand)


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

    #This is to allow the player to surrender their hand and end the current round
    def player_surrender(self):
        #dont allow surrender if the round is finished
        if self.round_over:
            return None
        #to record the surrender as a player loss and display message
        self.result = "Player surrendered. Dealer wins."
        self.dealer_score += 1
        self.statistics["losses"] += 1
        self.round_over = True
        return self.result

    #Hatice Hazal - DEALER ACTIONS
    def reveal_dealer_card(self):
        #reveal the dealer's previously hidden card when player stands.
        self.dealer_hidden_revealed = True

    def dealer_total(self):
        #if the hidden card has been revealed, calculate the dealer's full total
        if self.dealer_hidden_revealed:
            return self.hand_total(self.dealer_hand)
        else:
            ##otherwise, only return the value of the dealer's visible first card
            return self.card_value(self.dealer_hand[0])

    #Hatice Hazal - Handle the dealer's turn by drawing cards until reaching a total of 17 or higher
    def play_dealer_turn(self):
        #reveal the dealer's hidden card before calculating their total
        self.reveal_dealer_card()

        #create a list to keep track of the cards drawn during this turn
        new_cards = []

        #the dealer draw another card while their total is below 17
        while self.dealer_total() < 17:
         card = self.draw_card()
         self.dealer_hand.append(card)
         new_cards.append(card)

        #return the newly drawn cards so the ui can display them
        return new_cards
    
    #WINNER DETERMINATION
    #Hatice Hazal - Compare the final player and dealer totals to determine the round outcome
    def decide_winner(self):
        if self.round_over:
            return self.result

        self.reveal_dealer_card()
        player_total = self.player_total()
        dealer_total = self.hand_total(self.dealer_hand)

        player_blackjack = self.is_natural_blackjack(
            self.player_hand
        )
        dealer_blackjack = self.is_natural_blackjack(
            self.dealer_hand
        )

        #To return win or lose messages in game
        #Natural Blackjack conditions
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
        #bust conditions
        elif player_total > 21:
            self.result = "Dealer wins! Player busts."
            self.dealer_score += 1
            self.statistics["losses"] += 1
        elif dealer_total > 21:
            self.result = "Player wins! Dealer busts."
            self.player_score += 1
            self.statistics["wins"] += 1
        #special winning conditions for player
        elif self.has_triple_sevens(self.player_hand):
            self.result = "Player wins with Triple Sevens!"
            self.player_score += 1
            self.statistics["wins"] += 1
        elif self.has_five_card_charlie(self.player_hand):
            self.result = "Player wins with Five-Card Charlie!"
            self.player_score += 1
            self.statistics["wins"] += 1
        #normal comparison, only comparing card totals
        elif player_total > dealer_total:
            self.result = "Player wins!"
            self.player_score += 1
            self.statistics["wins"] += 1

        elif dealer_total > player_total:
            self.result = "Dealer wins!"
            self.dealer_score += 1
            self.statistics["losses"] += 1

        else:
            self.result = "It's a tie!"
            self.statistics["pushes"] += 1

        self.round_over = True

        return self.result

    def get_scores(self):
        #return the current scores as a tuple (player_score, dealer_score)
        return self.player_score, self.dealer_score

    #Hatice Hazal - STATISTICS
    #This will calculate the wins for player by tracking wins, losses and ties
    def get_statistics(self):
        #calculate the number of completed rounds
        total_rounds = (
            self.statistics["wins"]
            + self.statistics["losses"]
            + self.statistics["pushes"]
        )
    
        #return the statistics for the UI
        return {
            "wins": self.statistics["wins"],
            "losses": self.statistics["losses"],
            "pushes": self.statistics["pushes"],
            "total_rounds": total_rounds,
        }
    
    #reset all accumulated statistics and scoreboard values when the application closes
    def reset_statistics(self):
        self.statistics = {
            "wins": 0,
            "losses": 0,
            "pushes": 0
        }
        self.player_score = 0
        self.dealer_score = 0
