"""Display Game of 21 in a single PyQt6 window. Game21 owns the rules and scores."""

# Based on the lecturer’s Assignment 3 starter script, app.py.

from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel,QPushButton,QWidget,QVBoxLayout,QHBoxLayout,QGroupBox,QGridLayout,QScrollArea,QLayout
from PyQt6.QtCore import Qt,QTimer,QSize,QUrl
from PyQt6.QtGui import QIcon
from pathlib import Path
import sys

from game_logic import Game21

try:
    from PyQt6.QtMultimedia import QSoundEffect
    SOUND_AVAILABLE = True
except ImportError:
    SOUND_AVAILABLE = False

class MainWindow(QMainWindow):
    """Connect player actions to the model and display its current round."""
    def __init__(self):
        """Prepare the game, dealer timer and assets before displaying the opening deal."""
        super().__init__()
        self.setWindowTitle("Game of 21")

        self.resize(1000,860)

        self.setMinimumSize(640, 520)

        self.game = Game21()

        self.current_theme='dark'

        self.dealer_timer=QTimer(self)
        self.dealer_timer.timeout.connect(self.dealer_draw_step)
        self.dealer_pending_cards=[]

        # Resolve assets relative to this script even when launched from another folder.
        self.assets_path = Path(__file__).resolve().parent / "assets"

        self.sounds = {}
        self.init_sounds()

        self.initUI()

        self.load_theme()

        self.new_round_setup()

    def init_sounds(self):
        """Cache available effects by action name so missing audio never blocks play."""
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

            sound_path = self.assets_path / "sounds" / filename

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
        """Play the effect keyed by sound_name, or stay silent if it was unavailable."""
        sound = self.sounds.get(sound_name)

        if sound is not None:
            sound.play()

    def initUI(self):
        """Build the two hands, turn feedback and controls in keyboard navigation order."""
        central_widget = QWidget()
        # Keep every control reachable when a long hand needs extra rows.
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setWidget(central_widget)
        self.setCentralWidget(scroll)

        main_layout = QVBoxLayout()
        main_layout.setSizeConstraint(QLayout.SizeConstraint.SetMinAndMaxSize)
        main_layout.setSpacing(7)
        main_layout.setContentsMargins(14, 8, 14, 8)

        central_widget.setLayout(main_layout)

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

        # Additional feature: session statistics. Hand totals stay beside the cards.
        self.score_label = QLabel()
        self.score_label.setObjectName("scoreboard")
        self.score_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.score_label.setWordWrap(True)
        main_layout.addWidget(self.score_label)

        self.dealer_group = QGroupBox("DEALER")
        self.dealer_group.setMinimumHeight(175)

        dealer_layout = QVBoxLayout()
        dealer_layout.setContentsMargins(6, 12, 6, 4)
        dealer_layout.setSpacing(10)

        self.dealerCardsLayout = QGridLayout()
        self.dealerCardsLayout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
            )
        self.dealerCardsLayout.setSpacing(10)
        self.dealerCardsLayout.setRowMinimumHeight(0, 86)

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

        self.player_group = QGroupBox("PLAYER")
        self.player_group.setMinimumHeight(175)

        player_layout = QVBoxLayout()
        player_layout.setContentsMargins(6, 12, 6, 4)
        player_layout.setSpacing(10)

        self.playerCardsLayout = QGridLayout()
        self.playerCardsLayout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.playerCardsLayout.setSpacing(10)
        self.playerCardsLayout.setRowMinimumHeight(0, 86)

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

        self.feedback_label = QLabel(
            "Your turn! Choose Hit or Stand."
        )

        self.feedback_label.setObjectName("feedback")

        self.feedback_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.feedback_label.setWordWrap(True)
        self.feedback_label.setMinimumHeight(46)
        self.feedback_label.setAccessibleName("Turn and round result")

        main_layout.addWidget(
            self.feedback_label
        )

        button_layout = QHBoxLayout()
        button_layout.setSpacing(6)

        self.hit_button = QPushButton("HIT")
        self.stand_button = QPushButton("STAND")
        self.new_round_button = QPushButton("NEW ROUND")
        self.surrender_button = QPushButton("SURRENDER")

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

        self.hit_button.setMinimumHeight(44)
        self.stand_button.setMinimumHeight(44)
        self.surrender_button.setMinimumHeight(44)
        self.new_round_button.setMinimumHeight(44)

        theme_layout = QHBoxLayout()

        theme_layout.addStretch()

        self.theme_button = QPushButton("THEME: DARK")

        self.theme_button.clicked.connect(
            self.toggle_theme
        )

        theme_layout.addWidget(self.theme_button)
        self.reset_button = QPushButton("RESET STATISTICS")
        self.reset_button.setMinimumHeight(44)
        self.reset_button.setToolTip("Clear session results without changing the current hand")
        self.reset_button.clicked.connect(self.reset_session)
        theme_layout.addWidget(self.reset_button)
        self.update_scoreboard()

        theme_layout.addStretch()

        main_layout.addLayout(theme_layout)
        self.theme_button.setMinimumHeight(44)

        self.footer_label = QLabel(
            "Dealer hits below 17 and stands at 17 or above."
        )

        self.footer_label.setObjectName("footer")

        self.footer_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        main_layout.addWidget(self.footer_label)

        self.set_button_icons()
        # Explicit focus support also permits Tab navigation on macOS.
        for button in self.findChildren(QPushButton):
            button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.footer_label.setText(
            "Dealer stands on 17 or more.   •   Tab to move, Space to select."
        )

    def load_theme(self):
        """Load the selected stylesheet and synchronise the theme button with it."""
        if self.current_theme == "dark":
            filename = "style.qss"
        else:
            filename = "style_light.qss"

        theme_path = self.assets_path / "styles" / filename

        if theme_path.exists():

            with open(theme_path, "r", encoding="utf-8") as file:
                self.setStyleSheet(file.read())

            if self.current_theme == "dark":
                self.theme_button.setText("THEME: DARK")
            else:
                self.theme_button.setText("THEME: LIGHT")

        else:
            print(f"Theme file not found: {theme_path}")

    def toggle_theme(self):
        """Switch between light and dark without resetting the current hand."""
        if self.current_theme == "dark":
           self.current_theme = "light"

        else:
           self.current_theme = "dark"

        self.load_theme()

    def update_scoreboard(self):
        """Display session totals. The win rate includes pushes in completed rounds."""
        stats = self.game.get_statistics()
        rounds = stats["total_rounds"]
        rate = stats["wins"] / rounds if rounds else 0
        self.score_label.setText(
            f"Rounds: {rounds}   |   Wins: {stats['wins']}   |   "
            f"Losses: {stats['losses']}   |   Pushes: {stats['pushes']}   |   "
            f"Win rate: {rate:.1%}"
        )
        self.reset_button.setEnabled(rounds > 0)

    def reset_session(self):
        """Clear session totals while preserving the cards and the current turn."""
        self.game.reset_statistics()
        self.update_scoreboard()

    def set_button_icons(self):
        """Attach local icons to buttons, keeping text labels usable without images."""
        icon_files={
            self.hit_button:"circle-plus.png",
            self.stand_button:"hand.png",
            self.new_round_button:"refresh-cw.png",
            self.theme_button:"sun-moon.png",
            self.surrender_button: "flag.png"
        }
        for button, filename in icon_files.items():

            icon_path = self.assets_path / "icons" / filename

            if icon_path.exists():

                button.setIcon(QIcon(str(icon_path)))
                button.setIconSize(QSize(24, 24))

            else:
                print(f"Icon not found: {icon_path}")

    def on_hit(self):
        """Display the drawn card and finish the round if the model reports a bust."""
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

        # The model resolves a bust. Otherwise the player can still Hit or Stand.
        if self.game.round_over:
            self.update_dealer_cards(full=True)
            self.feedback_label.setText(self.game.result)
            self.feedback_label.setProperty("result", "lose")
            self.play_sound("lose")
            self.end_round()
        else:
            self.feedback_label.setText(
                f"You drew {card}. Your total is {total}. Choose Hit or Stand."
            )

    def on_stand(self):
        """Lock player actions while displaying the dealer's draws in order."""
        if self.game.round_over:
            return
        self.play_sound("stand")

        self.game.reveal_dealer_card()

        # Save the opening hand because play_dealer_turn updates the model immediately.
        initial_dealer_cards = list(self.game.dealer_hand)

        self.dealer_pending_cards = list(
            self.game.play_dealer_turn()
        )

        self.clear_layout(self.dealerCardsLayout)

        for card in initial_dealer_cards:
            self.add_card(self.dealerCardsLayout, card)

        self.dealer_total_label.setText(
            "Dealer is drawing..."
        )

        # Disable player actions during dealer's turn
        self.hit_button.setEnabled(False)
        self.stand_button.setEnabled(False)
        self.surrender_button.setEnabled(False)
        self.new_round_button.setEnabled(False)

        self.feedback_label.setText("Dealer's turn...")

        if not self.dealer_pending_cards:
            self.finish_dealer_turn()
            return

        self.dealer_timer.start(650)

    def on_surrender(self):
        """Record one loss, reveal the dealer's hand and show the final totals."""
        if self.game.round_over:
            return

        self.dealer_timer.stop()
        self.dealer_pending_cards = []

        result = self.game.player_surrender()

        if result is None:
            return

        self.play_sound("surrender")

        self.game.reveal_dealer_card()
        self.update_dealer_cards(full=True)

        self.dealer_total_label.setText(
            f"Dealer Total: {self.game.dealer_total()}"
        )

        self.feedback_label.setText(result)
        self.feedback_label.setProperty("result", "lose")

        self.end_round()

    def on_new_round(self):
        """Discard pending animation frames and request one fresh deal from Game21."""
        self.dealer_timer.stop()
        self.dealer_pending_cards = []

        self.game.new_round()

        self.new_round_setup()

        self.play_sound("card")

    def dealer_draw_step(self):
        """Show one queued card per timer tick and resolve after the last card."""
        if not self.dealer_pending_cards:

            self.dealer_timer.stop()
            self.finish_dealer_turn()
            return

        card = self.dealer_pending_cards.pop(0)

        self.add_card(self.dealerCardsLayout, card)

        self.play_sound("card")
        if not self.dealer_pending_cards:

            self.dealer_timer.stop()
            self.finish_dealer_turn()

    def finish_dealer_turn(self):
        """Show the final hand and match feedback styling and sound to the result."""
        self.dealer_timer.stop()

        self.update_dealer_cards(full=True)

        dealer_total = self.game.dealer_total()

        self.dealer_total_label.setText(
            f"Dealer Total: {dealer_total}"
        )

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
        self.end_round()

    def clear_layout(self, layout):
        """Remove card widgets from the supplied hand layout before redrawing."""
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                # Hide immediately because Qt deletes the widget on a later event cycle.
                widget.hide()
                widget.deleteLater()

    def add_card(self, layout, card_text):
        """Add card_text to the hand grid layout. The token ?? hides the rank and suit."""
        label = QLabel(str(card_text))
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setProperty("card", True)
        label.setFixedSize(66, 86)
        suits = {"♠": "spades", "♥": "hearts", "♦": "diamonds", "♣": "clubs"}
        if card_text == "??":
            label.setAccessibleName("Face-down card")
        else:
            label.setAccessibleName(f"{card_text[:-1]} of {suits[card_text[-1]]}")
        layout.addWidget(label, 0, layout.count())
        self.arrange_hand(layout)

    def arrange_hand(self, layout):
        """Reflow the supplied hand grid layout in deal order as the window changes width."""
        # Allow 112 pixels for margins and 76 per card including its gap.
        columns = max(1, (self.width() - 112) // 76)
        cards = [layout.itemAt(i).widget() for i in range(layout.count())]
        # Reserve vertical space for each extra row before laying out the total.
        extra_rows = max(0, (len(cards) - 1) // columns)
        layout.parentWidget().setMinimumHeight(180 + extra_rows * 96)
        for index, card in enumerate(cards):
            layout.addWidget(card, *divmod(index, columns))

    def resizeEvent(self, event):
        """Pass the Qt resize event to the base window before reflowing both hands."""
        super().resizeEvent(event)
        if hasattr(self, "playerCardsLayout"):
            self.arrange_hand(self.dealerCardsLayout)
            self.arrange_hand(self.playerCardsLayout)

    def update_dealer_cards(self, full=False):
        """Redraw the dealer. Set full=True after reveal to show every card and the total."""
        self.clear_layout(self.dealerCardsLayout)

        for i, card in enumerate(self.game.dealer_hand):
            if i == 0 and not full:
                self.add_card(self.dealerCardsLayout, "??")   # face-down
            else:
                self.add_card(self.dealerCardsLayout, card)

        if full:
            self.dealer_total_label.setText(
                f"Dealer Total: {self.game.dealer_total()}"
            )
        else:
            self.dealer_total_label.setText(
                "Dealer Total: Hidden"
            )

    def new_round_setup(self):
        """Render the model's existing deal and return keyboard focus to Hit."""
        self.dealer_timer.stop()
        self.dealer_pending_cards = []

        self.clear_layout(self.dealerCardsLayout)
        self.clear_layout(self.playerCardsLayout)

        for card in self.game.player_hand:
            self.add_card(self.playerCardsLayout, card)

        self.update_dealer_cards(full=False)

        self.player_total_label.setText(
            f"Player Total: {self.game.player_total()}"
        )

        self.dealer_total_label.setText(
            "Dealer Total: Hidden"
        )

        self.feedback_label.setText(
            "Your turn! Choose Hit or Stand."
        )

        self.feedback_label.setProperty("result", "")

        self.hit_button.setEnabled(True)
        self.stand_button.setEnabled(True)
        self.surrender_button.setEnabled(True)
        self.new_round_button.setEnabled(False)
        self.hit_button.setFocus()

        self.feedback_label.style().unpolish(self.feedback_label)
        self.feedback_label.style().polish(self.feedback_label)

    def end_round(self):
        """Refresh statistics and move focus to New Round after scoring is complete."""
        self.dealer_timer.stop()
        self.update_scoreboard()
        self.new_round_button.setEnabled(True)
        self.hit_button.setEnabled(False)
        self.stand_button.setEnabled(False)
        self.surrender_button.setEnabled(False)

        self.new_round_button.setFocus()

        self.feedback_label.style().unpolish(self.feedback_label)
        self.feedback_label.style().polish(self.feedback_label)

if __name__ == '__main__':
    app = QApplication(sys.argv)

    app.setAttribute(Qt.ApplicationAttribute.AA_DontShowIconsInMenus, False)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
