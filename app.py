from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel,QPushButton,QWidget,QVBoxLayout,QGroupBox,QMessageBox,QSizePolicy
from PyQt6.QtCore import Qt,QTimer
import sys

# this project should use a modular approach - try to keep UI logic and game logic separate
from game_logic import Game21

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Game of 21")

        #initial window size
        self.resize(900,700)

        #prevent the window from limitation
        self.setMinimumSize(650,550)

        # set the windows dimensions
        self.setGeometry(200, 200, 400, 400)

        self.game = Game21()

        #theme switching
        self.current_theme='dark'

        #control the dealer's automatic card dealing
        self.dealer_timer=QTimer(self)
        self.dealer_timer.timeout.connect(self.dealer_draw_step)
        self.dealer_pending_cards=[]

        #create the interface
        self.initUI()

        #load the default theme
        self.load_theme()

        #display the initial game cards
        self.new_round_setup()

    #user interface
    def initUI(self):
        # The central widget holds all other interface elements.
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main vertical layout.
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(25, 20, 25, 20)

        central_widget.setLayout(main_layout)

        #title
        self.title_label = QLabel("♠ GAME OF 21 ♥")
        self.title_label.setObjectName("title")

        self.title_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        main_layout.addWidget(self.title_label)

        self.subtitle_label = QLabel(
            "Beat the dealer. Get as close to 21 as possible!"
        )

        self.subtitle_label.setObjectName("subtitle")

        self.subtitle_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        main_layout.addWidget(self.subtitle_label)

        #score board
        self.score_label = QLabel(
            "PLAYER: 0     |     DEALER: 0"
        )

        self.score_label.setObjectName("scoreboard")

        self.score_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.score_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred
        )

        main_layout.addWidget(self.score_label)

        #dealer section
        self.dealer_group = QGroupBox("DEALER")

        dealer_layout = QVBoxLayout()

        self.dealerCardsLayout = QHBoxLayout()

        self.dealerCardsLayout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.dealerCardsLayout.setSpacing(10)

        self.dealer_total_label = QLabel(
            "Dealer Total: Hidden"
        )

        self.dealer_total_label.setObjectName("total")

        self.dealer_total_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        
        dealer_layout.addLayout(
            self.dealerCardsLayout
        )

        dealer_layout.addWidget(
            self.dealer_total_label
        )

        self.dealer_group.setLayout(dealer_layout)

        main_layout.addWidget(
            self.dealer_group,
            stretch=1
        )

        #player section
        self.player_group = QGroupBox("PLAYER")

        player_layout = QVBoxLayout()

        self.playerCardsLayout = QHBoxLayout()

        self.playerCardsLayout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.playerCardsLayout.setSpacing(10)

        self.player_total_label = QLabel(
            "Player Total: 0"
        )

        self.player_total_label.setObjectName("total")

        self.player_total_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        player_layout.addLayout(
            self.playerCardsLayout
        )

        player_layout.addWidget(
            self.player_total_label
        )

        self.player_group.setLayout(player_layout)

        main_layout.addWidget(
            self.player_group,
            stretch=1
        )

        #feedback message
        self.feedback_label = QLabel(
            "Your turn! Choose Hit or Stand."
        )

        self.feedback_label.setObjectName("feedback")

        self.feedback_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.feedback_label.setWordWrap(True)

        main_layout.addWidget(
            self.feedback_label
        )

        #buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)

        self.hit_button = QPushButton("HIT")
        self.stand_button = QPushButton("STAND")
        self.new_round_button = QPushButton("NEW ROUND")

        # Connect buttons to their event handlers.
        self.hit_button.clicked.connect(self.on_hit)
        self.stand_button.clicked.connect(self.on_stand)

        self.new_round_button.clicked.connect(
            self.on_new_round
        )

        button_layout.addWidget(self.hit_button)
        button_layout.addWidget(self.stand_button)
        button_layout.addWidget(self.new_round_button)

        main_layout.addLayout(button_layout)

        #theme button
        theme_layout = QHBoxLayout()

        theme_layout.addStretch()

        self.theme_button = QPushButton("THEME: DARK")

        self.theme_button.clicked.connect(
            self.toggle_theme
        )

        theme_layout.addWidget(self.theme_button)

        theme_layout.addStretch()

        main_layout.addLayout(theme_layout)

        #footer
        self.footer_label = QLabel(
            "Dealer hits below 17 and stands at 17 or above."
        )

        self.footer_label.setObjectName("footer")

        self.footer_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        main_layout.addWidget(self.footer_label)


    # BUTTON ACTIONS

    def on_hit(self):
        # Player takes a card
        card = self.game.player_hit()
        self.add_card(self.playerCardsLayout, card)

        # Ignore input if the round has already ended.
        if self.game.round_over:
            return


        if card is None:
            return

        # Get the updated player total.
        total = self.game.player_total()

        self.player_total_label.setText(
            f"Player Total: {total}"
        )

        # Check whether the player has gone over 21.
        if total > 21:

            self.game.reveal_dealer_card()

            self.update_dealer_cards(full=True)

            result = self.game.decide_winner()

            self.feedback_label.setText(
                "BUST! " + result
            )

            self.feedback_label.setProperty(
                "result", "lose"
            )

            self.end_round()
        else:

            self.feedback_label.setText(
                f"You drew {card}. Your total is {total}."
            )


    def on_stand(self):
        if self.game.round_over:
            return

        # Reveal the dealer's hidden card.
        self.game.reveal_dealer_card()

        # Get the cards the dealer needs to draw.
        self.dealer_pending_cards = (
            self.game.play_dealer_turn()
        )

        # Reveal the dealer's original cards.
        self.update_dealer_cards(full=True)

        # Display the dealer's current total.
        self.dealer_total_label.setText(
            f"Dealer Total: {self.game.dealer_total()}"
        )
        # Disable player actions during the dealer's turn.
        self.hit_button.setEnabled(False)
        self.stand_button.setEnabled(False)

        # If the dealer has no new cards to draw, finish immediately.
        if not self.dealer_pending_cards:
            self.finish_dealer_turn()
            return

        # Show newly drawn dealer cards one at a time.
        self.dealer_timer.start(650)

        self.feedback_label.setText(
            "Dealer's turn..."
        )

    def on_new_round(self):
        self.game.new_round()
        self.new_round_setup()

    # HELPER METHODS

    def clear_layout(self, layout):
        # Remove all widgets from a layout
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def add_card(self, layout, card_text):
        # Create a QLabel showing the card value and add it to the chosen layout.
        label = QLabel(card_text)
        layout.addWidget(label)
        label.setProperty("card", True)

    def update_dealer_cards(self, full=False):
        # Show dealer cards; hide the first card until revealed
        self.clear_layout(self.dealerCardsLayout)

        for i, card in enumerate(self.game.dealer_hand):
            if i == 0 and not full:
                self.add_card(self.dealerCardsLayout, "??")   # face-down
            else:
                self.add_card(self.dealerCardsLayout, card)

        # TODO: update relevant labels in response to dealer actions. Remove pass when complete
        if full:
            pass
        else:
            pass

    def new_round_setup(self):
        # TODO: Prepare a fresh visual layout

        # TODO: update relevant labels (reset dealer and player totals)

        # TODO: display new cards for dealers and players

        # TODO: enable buttons for Stand and Hit - Remove pass when complete
        pass


    def end_round(self):
        # TODO: Disable button actions after the round ends. Remove pass when complete
        pass


# complete

if __name__ == '__main__':
    app = QApplication(sys.argv)

    # macOS only fix for icons appearing
    app.setAttribute(Qt.ApplicationAttribute.AA_DontShowIconsInMenus, False)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
