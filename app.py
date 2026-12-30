from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel,QPushButton,QWidget,QVBoxLayout,QHBoxLayout,QGroupBox,QMessageBox,QSizePolicy,QGridLayout
from PyQt6.QtCore import Qt,QTimer,QSize,QUrl
from PyQt6.QtGui import QIcon
from pathlib import Path
import sys

# this project should use a modular approach - try to keep UI logic and game logic separate
from game_logic import Game21

try:
    from PyQt6.QtMultimedia import QSoundEffect
    SOUND_AVAILABLE = True
except ImportError:
    SOUND_AVAILABLE = False

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Game of 21")

        #initial window size
        self.resize(1000,860)

        #prevent the window from limitation
        self.setMinimumSize(800,750)

        self.game = Game21()

        #theme switching
        self.current_theme='dark'

        #control the dealer's automatic card dealing
        self.dealer_timer=QTimer(self)
        self.dealer_timer.timeout.connect(self.dealer_draw_step)
        self.dealer_pending_cards=[]

        # File paths
        self.base_path = Path(__file__).resolve().parent

        # Initialise sounds
        self.sounds = {}
        self.init_sounds()

        #create the interface
        self.initUI()

        #load the default theme
        self.load_theme()

        #display the initial game cards
        self.new_round_setup()

    #Sound setting
    def init_sounds(self):
        
                if not SOUND_AVAILABLE:
                    print("Sound support unavailable.")
                    return
                sound_files={
                    "hit":"hitsound.wav",
                    "stand":"filpcard.wav",
                    "win":"youwin.wav",
                    "lose":"youlose.wav",
                    "card":"newround.wav",
                    "surrender":"surrender.wav"
                }
                for name, filename in sound_files.items():
        
                    sound_path = self.base_path / "sounds" / filename
        
                    if sound_path.exists():
        
                        sound = QSoundEffect(self)
                        sound.setSource(
                            QUrl.fromLocalFile(str(sound_path))
                        )
                        sound.setVolume(0.45)
        
                        self.sounds[name] = sound
                    else:
                        print(f"Sound file not found: {sound_path}")
        
    def play_sound(self, sound_name):
        
                sound = self.sounds.get(sound_name)
        
                if sound is not None:
                    sound.play()

    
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
        self.dealer_group.setMinimumHeight(230)

        dealer_layout = QVBoxLayout()
        dealer_layout.setContentsMargins(15, 25, 15, 15)
        dealer_layout.setSpacing(10)

        self.dealerCardsLayout = QGridLayout()
        self.dealerCardsLayout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
            )
        self.dealerCardsLayout.setSpacing(10)
        self.dealerCardsLayout.setRowMinimumHeight(0, 105)

        self.dealer_total_label = QLabel("Dealer Total: Hidden")
        self.dealer_total_label.setObjectName("total")
        self.dealer_total_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.dealer_total_label.setFixedHeight(35)

        dealer_layout.addLayout(self.dealerCardsLayout, 1)
        dealer_layout.addWidget(self.dealer_total_label)

        self.dealer_group.setLayout(dealer_layout)

        main_layout.addWidget(self.dealer_group, stretch=1)

        #player section
        self.player_group = QGroupBox("PLAYER")
        self.player_group.setMinimumHeight(230)

        player_layout = QVBoxLayout()
        player_layout.setContentsMargins(15, 25, 15, 15)
        player_layout.setSpacing(10)

        self.playerCardsLayout = QGridLayout()
        self.playerCardsLayout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.playerCardsLayout.setSpacing(10)
        self.playerCardsLayout.setRowMinimumHeight(0, 105)

        self.player_total_label = QLabel("Player Total: 0")
        self.player_total_label.setObjectName("total")
        self.player_total_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.player_total_label.setFixedHeight(35)

        player_layout.addLayout(self.playerCardsLayout, 1)
        player_layout.addWidget(self.player_total_label)

        self.player_group.setLayout(player_layout)

        main_layout.addWidget(self.player_group, stretch=1)

        #feedback message
        self.feedback_label = QLabel(
            "Your turn! Choose Hit or Stand."
        )

        self.feedback_label.setObjectName("feedback")

        self.feedback_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.feedback_label.setWordWrap(True)
        self.feedback_label.setMinimumHeight(60)
        self.feedback_label.setMaximumHeight(70)

        main_layout.addWidget(
            self.feedback_label
        )

        #buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)

        self.hit_button = QPushButton("HIT")
        self.stand_button = QPushButton("STAND")
        self.new_round_button = QPushButton("NEW ROUND")
        self.surrender_button = QPushButton("SURRENDER")

        # Connect buttons to their event handlers.
        self.hit_button.clicked.connect(self.on_hit)
        self.stand_button.clicked.connect(self.on_stand)

        self.surrender_button.clicked.connect(
        self.on_surrender
        )

        self.new_round_button.clicked.connect(
           self.on_new_round
        )

        button_layout.addWidget(self.hit_button)
        button_layout.addWidget(self.stand_button)
        button_layout.addWidget(self.new_round_button)
        button_layout.addWidget(self.surrender_button)

        main_layout.addLayout(button_layout)

        self.hit_button.setMinimumHeight(55)
        self.stand_button.setMinimumHeight(55)
        self.surrender_button.setMinimumHeight(55)
        self.new_round_button.setMinimumHeight(55)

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
        self.theme_button.setMinimumHeight(55)

        #footer
        self.footer_label = QLabel(
            "Dealer hits below 17 and stands at 17 or above."
        )

        self.footer_label.setObjectName("footer")

        self.footer_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        main_layout.addWidget(self.footer_label)

        # Set PNG icons after creating all buttons
        self.set_button_icons()


    # THEME SETTINGS
    def load_theme(self):
    
        if self.current_theme == "dark":
            filename = "style.qss"
        else:
            filename = "style_light.qss"
    
        theme_path = self.base_path / filename
    
        if theme_path.exists():
    
            with open(theme_path, "r", encoding="utf-8") as file:
                self.setStyleSheet(file.read())
    
            # Update theme button text
            if self.current_theme == "dark":
                self.theme_button.setText("THEME: DARK")
            else:
                self.theme_button.setText("THEME: LIGHT")
    
        else:
            print(f"Theme file not found: {theme_path}")
    
    def toggle_theme(self):
    
         if self.current_theme == "dark":
            self.current_theme = "light"
    
         else:
            self.current_theme = "dark"
    
        # Apply the selected theme
         self.load_theme()



    def update_scoreboard(self):
         player_score, dealer_score = self.game.get_scores()
         self.score_label.setText(
            f"PLAYER: {player_score}     |     DEALER: {dealer_score}"
        )

    #Icons
    def set_button_icons(self):
        icon_files={
            self.hit_button:"circle-plus.png",
            self.stand_button:"hand.png",
            self.new_round_button:"refresh-cw.png",
            self.theme_button:"sun-moon.png",
            self.surrender_button: "flag.png"
        }
        for button, filename in icon_files.items():

            icon_path = self.base_path / "icons" / filename

            if icon_path.exists():

                button.setIcon(QIcon(str(icon_path)))
                button.setIconSize(QSize(24, 24))

            else:
                print(f"Icon not found: {icon_path}")


    # BUTTON ACTIONS

    def on_hit(self):

        if self.game.round_over:
            return

        card = self.game.player_hit()

        if card is None:
            return

        self.add_card(self.playerCardsLayout, card)
        self.play_sound("hit")
        total = self.game.player_total()

        self.player_total_label.setText(
            f"Player Total: {total}"
        )

        # Player bust
        if total > 21:
            self.game.reveal_dealer_card()
            self.update_dealer_cards(full=True)
            self.feedback_label.setText(
                "BUST! " + str(self.game.result)
            )
            self.feedback_label.setProperty("result", "lose")
            self.play_sound("lose")
            self.end_round()

        # Five-card Charlie
        elif self.game.has_five_card_charlie(
            self.game.player_hand
        ):
            result = self.game.decide_winner()
            self.feedback_label.setText(result)
            self.feedback_label.setProperty("result", "win")
            self.play_sound("win")
            self.update_dealer_cards(full=True)
            self.end_round()

        # Triple Sevens
        elif self.game.has_triple_sevens(
            self.game.player_hand
        ):
            result = self.game.decide_winner()
            self.feedback_label.setText(result)
            self.feedback_label.setProperty("result", "win")
            self.play_sound("win")
            self.update_dealer_cards(full=True)
            self.end_round()

        else:
            self.feedback_label.setText(
                f"You drew {card}. Your total is {total}."
            )


    def on_stand(self):
        if self.game.round_over:
            return
        self.play_sound("stand")

        # Reveal the dealer's hidden card.
        self.game.reveal_dealer_card()

        # Save the dealer's original cards before drawing
        initial_dealer_cards = list(self.game.dealer_hand)

        # Get the cards the dealer needs to draw.
        self.dealer_pending_cards = list(
            self.game.play_dealer_turn()
        )

        # Display only the original cards initially.
        # The additional cards will appear one at a time.
        self.clear_layout(self.dealerCardsLayout)

        for card in initial_dealer_cards:
            self.add_card(self.dealerCardsLayout, card)

        self.dealer_total_label.setText(
            "Dealer is drawing..."
        )

        # Disable player actions during dealer's turn
        self.hit_button.setEnabled(False)
        self.stand_button.setEnabled(False)

        self.feedback_label.setText("Dealer's turn...")

        # If no extra cards are needed, finish immediately
        if not self.dealer_pending_cards:
            self.finish_dealer_turn()
            return

        # Start automatic card dealing
        self.dealer_timer.start(650)

    def on_surrender(self):

        # Prevent surrender after the round has ended
        if self.game.round_over:
            return

        # Stop any dealer animation
        self.dealer_timer.stop()
        self.dealer_pending_cards = []

        # Surrender the current hand
        result = self.game.player_surrender()

        if result is None:
            return

        self.play_sound("surrender")

        # Reveal dealer's cards
        self.game.reveal_dealer_card()
        self.update_dealer_cards(full=True)

        # Update dealer total
        self.dealer_total_label.setText(
            f"Dealer Total: {self.game.dealer_total()}"
        )

        # Display surrender result
        self.feedback_label.setText(result)
        self.feedback_label.setProperty("result", "lose")

        # Finish the round and update scoreboard
        self.end_round()

    def on_new_round(self):
        # Stop any ongoing dealer animation
        self.dealer_timer.stop()
        self.dealer_pending_cards = []

        self.game.new_round()

        self.new_round_setup()

        self.play_sound("card")

    #Dealer animation
    def dealer_draw_step(self):

        if not self.dealer_pending_cards:

            self.dealer_timer.stop()
            self.finish_dealer_turn()
            return

        # Display the next dealer card
        card = self.dealer_pending_cards.pop(0)

        self.add_card(self.dealerCardsLayout, card)

        self.play_sound("card")
       # Finish when all cards have been displayed
        if not self.dealer_pending_cards:

            self.dealer_timer.stop()
            self.finish_dealer_turn()
    
    def finish_dealer_turn(self):

        self.dealer_timer.stop()

        # Display all dealer cards
        self.update_dealer_cards(full=True)

        # Update dealer total
        dealer_total = self.game.dealer_total()

        self.dealer_total_label.setText(
            f"Dealer Total: {dealer_total}"
        )

        # Determine winner
        result = self.game.decide_winner()
        result_text = str(result)

        self.feedback_label.setText(result_text)

        if result_text.startswith("Player wins"):
            self.feedback_label.setProperty("result","win")
            self.play_sound("win")
        elif result_text.startswith("Dealer wins"):
            self.feedback_label.setProperty("result","lose")
            self.play_sound("lose")
        else:
            self.feedback_label.setProperty("result","draw")
        #update scoreboard & disable palyer actions
        self.end_round()

    # HELPER METHODS

    def clear_layout(self, layout):
        # Remove all widgets from a layout
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def add_card(self, layout, card_text):
     label = QLabel(str(card_text))
     label.setAlignment(Qt.AlignmentFlag.AlignCenter)
     label.setProperty("card", True)
     label.setFixedSize(75, 105)
     # Five cards per row
     index = layout.count()
     row = index // 5
     column = index % 5
     layout.addWidget(label, row, column)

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
            self.dealer_total_label.setText(
                f"Dealer Total: {self.game.dealer_total()}"
            )
        else:
            self.dealer_total_label.setText(
                "Dealer Total: Hidden"
            )

    def new_round_setup(self):
        self.dealer_timer.stop()
        self.dealer_pending_cards = []

        # Clear old cards
        self.clear_layout(self.dealerCardsLayout)
        self.clear_layout(self.playerCardsLayout)

        # Display player's cards
        for card in self.game.player_hand:
            self.add_card(self.playerCardsLayout, card)

        # Display dealer's cards, hiding the first card
        self.update_dealer_cards(full=False)

        # Update totals
        self.player_total_label.setText(
            f"Player Total: {self.game.player_total()}"
        )

        self.dealer_total_label.setText(
            "Dealer Total: Hidden"
        )

        # Reset feedback message
        self.feedback_label.setText(
            "Your turn! Choose Hit or Stand."
        )

        self.feedback_label.setProperty("result", "")

        # Enable player buttons
        self.hit_button.setEnabled(True)
        self.stand_button.setEnabled(True)
        self.surrender_button.setEnabled(True)

        # Refresh styles
        self.feedback_label.style().unpolish(self.feedback_label)
        self.feedback_label.style().polish(self.feedback_label)


    def end_round(self):
        self.dealer_timer.stop()
        self.update_scoreboard()
        # Prevent further player actions
        self.hit_button.setEnabled(False)
        self.stand_button.setEnabled(False)
        self.surrender_button.setEnabled(False)

        # Ensure the game model is marked as finished
        # The game logic should set round_over when a result is decided.

        # Refresh feedback styling
        self.feedback_label.style().unpolish(self.feedback_label)
        self.feedback_label.style().polish(self.feedback_label)

  
    
    
# complete

if __name__ == '__main__':
    app = QApplication(sys.argv)

    # macOS only fix for icons appearing
    app.setAttribute(Qt.ApplicationAttribute.AA_DontShowIconsInMenus, False)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
