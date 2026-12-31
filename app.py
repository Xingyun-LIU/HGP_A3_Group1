import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, QSize, QUrl
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton, QGroupBox,
    QVBoxLayout, QHBoxLayout, QGridLayout, QSizePolicy,
)

from game_logic import Game21
from statistics_panel import StatisticsPanel

try:
    from PyQt6.QtMultimedia import QSoundEffect
    SOUND_AVAILABLE = True
except ImportError:
    SOUND_AVAILABLE = False


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Game of 21")
        self.resize(1000, 860)
        self.setMinimumSize(800, 750)

        self.game = Game21()
        self.current_theme = "dark"
        self.base_path = Path(__file__).resolve().parent

        # dealer draws one card per tick
        self.dealer_timer = QTimer(self)
        self.dealer_timer.timeout.connect(self.dealer_draw_step)
        self.dealer_pending_cards = []

        self.sounds = {}
        self.init_sounds()
        self.initUI()
        self.load_theme()
        self.new_round_setup()

    #sound

    def init_sounds(self):
        if not SOUND_AVAILABLE:
            print("Sound support unavailable.")
            return
       # add sound files
        sound_files = {
            "hit": "hitsound.wav",
            "stand": "filpcard.wav",
            "win": "youwin.wav",
            "lose": "youlose.wav",
            "card": "newround.wav",
            "surrender": "surrender.wav",
        }
        for name, filename in sound_files.items():
            path = self.base_path / "sounds" / filename
            #make sure the path is worked
            if not path.exists():
                print(f"Sound file not found: {path}")
                continue

            sound = QSoundEffect(self)
            sound.setSource(QUrl.fromLocalFile(str(path)))
            sound.setVolume(0.45)
            self.sounds[name] = sound

    def play_sound(self, sound_name):
        sound = self.sounds.get(sound_name)
        if sound is not None:
            sound.play()

    #UI

    def initUI(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(25, 20, 25, 20)
        #main title
        self.title_label = self.make_label("♠ GAME OF 21 ♥", "title")
        main_layout.addWidget(self.title_label)

        self.subtitle_label = self.make_label(
            "Beat the dealer. Get as close to 21 as possible!", "subtitle"
        )
        main_layout.addWidget(self.subtitle_label)
        #score board
        self.score_label = self.make_label("", "scoreboard")
        self.score_label.setWordWrap(True)
        self.score_label.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred
        )
        main_layout.addWidget(self.score_label)

        # dealer and player areas
        self.dealer_group, self.dealerCardsLayout, self.dealer_total_label = (
            self.make_card_area("DEALER", "Dealer Total: Hidden")
        )
        main_layout.addWidget(self.dealer_group, stretch=1)

        self.player_group, self.playerCardsLayout, self.player_total_label = (
            self.make_card_area("PLAYER", "Player Total: 0")
        )
        main_layout.addWidget(self.player_group, stretch=1)
        #messege
        self.feedback_label = self.make_label(
            "Your turn! Choose Hit or Stand.", "feedback"
        )
        self.feedback_label.setWordWrap(True)
        self.feedback_label.setMinimumHeight(60)
        self.feedback_label.setMaximumHeight(70)
        main_layout.addWidget(self.feedback_label)

        # action buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)

        self.hit_button = self.make_button("HIT", self.on_hit)
        self.stand_button = self.make_button("STAND", self.on_stand)
        self.new_round_button = self.make_button("NEW ROUND", self.on_new_round)
        self.surrender_button = self.make_button("SURRENDER", self.on_surrender)

        for button in (self.hit_button, self.stand_button,
                       self.new_round_button, self.surrender_button):
            button_layout.addWidget(button)
        main_layout.addLayout(button_layout)

        # Reuse the theme row and scoreboard for session statistics.
        theme_layout = QHBoxLayout()
        self.theme_button = self.make_button("THEME: DARK", self.toggle_theme)
        theme_layout.addStretch()
        theme_layout.addWidget(self.theme_button)
        self.reset_button = QPushButton("RESET STATISTICS")
        self.reset_button.setMinimumHeight(self.theme_button.minimumHeight())
        theme_layout.addWidget(self.reset_button)
        self.statistics_panel = StatisticsPanel(self.game, self.score_label, self.reset_button)
        theme_layout.addStretch()
        main_layout.addLayout(theme_layout)

        self.footer_label = self.make_label(
            "Dealer hits below 17 and stands at 17 or above.", "footer"
        )
        main_layout.addWidget(self.footer_label)

        self.set_button_icons()

    def make_label(self, text, name):
        label = QLabel(text)
        label.setObjectName(name)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return label

    def make_button(self, text, handler):
        button = QPushButton(text)
        button.setMinimumHeight(55)
        button.clicked.connect(handler)
        return button

    def make_card_area(self, title, total_text):
        group = QGroupBox(title)
        group.setMinimumHeight(230)

        layout = QVBoxLayout(group)
        layout.setContentsMargins(15, 25, 15, 15)
        layout.setSpacing(10)

        cards = QGridLayout()
        cards.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cards.setSpacing(10)
        cards.setRowMinimumHeight(0, 105)

        total = self.make_label(total_text, "total")
        total.setFixedHeight(35)

        layout.addLayout(cards, 1)
        layout.addWidget(total)
        return group, cards, total

    def set_button_icons(self):
        icon_files = {
            self.hit_button: "circle-plus.png",
            self.stand_button: "hand.png",
            self.new_round_button: "refresh-cw.png",
            self.theme_button: "sun-moon.png",
            self.surrender_button: "flag.png",
        }
        for button, filename in icon_files.items():
            path = self.base_path / "icons" / filename
            if path.exists():
                button.setIcon(QIcon(str(path)))
                button.setIconSize(QSize(24, 24))
            else:
                print(f"Icon not found: {path}")

    #theme

    def load_theme(self):
        dark = self.current_theme == "dark"
        path = self.base_path / ("style.qss" if dark else "style_light.qss")
        #make sure path is worked
        if not path.exists():
            print(f"Theme file not found: {path}")
            return

        with open(path, "r", encoding="utf-8") as file:
            self.setStyleSheet(file.read())
        self.theme_button.setText("THEME: DARK" if dark else "THEME: LIGHT")

    def toggle_theme(self):
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        self.load_theme()

    #button actions

    def on_hit(self):
        if self.game.round_over:
            return

        card = self.game.player_hit()
        if card is None:
            return

        self.add_card(self.playerCardsLayout, card)
        self.play_sound("hit")
        total = self.game.player_total()
        self.player_total_label.setText(f"Player Total: {total}")

        if total > 21:
            self.game.reveal_dealer_card()
            self.update_dealer_cards(full=True)
            self.show_result("BUST! " + str(self.game.result), "lose")
            self.play_sound("lose")
            self.end_round()

        # five-card Charlie or three sevens win straight away
        elif (self.game.has_five_card_charlie(self.game.player_hand)
              or self.game.has_triple_sevens(self.game.player_hand)):
            self.show_result(self.game.decide_winner(), "win")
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
        self.game.reveal_dealer_card()

        # copy the hand first, so the new cards can be shown one by one
        initial_cards = list(self.game.dealer_hand)
        self.dealer_pending_cards = list(self.game.play_dealer_turn())

        self.clear_layout(self.dealerCardsLayout)
        for card in initial_cards:
            self.add_card(self.dealerCardsLayout, card)

        self.dealer_total_label.setText("Dealer is drawing...")
        self.surrender_button.setEnabled(False)
        self.hit_button.setEnabled(False)
        self.stand_button.setEnabled(False)
        self.feedback_label.setText("Dealer's turn...")

        if self.dealer_pending_cards:
            self.dealer_timer.start(650)
        else:
            self.finish_dealer_turn()

    def on_surrender(self):
        #game over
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
        self.show_result(result, "lose")
        self.end_round()

    def on_new_round(self):
        self.dealer_timer.stop()
        self.dealer_pending_cards = []
        self.game.new_round()
        self.new_round_setup()
        self.play_sound("card")

    #dealer turn

    def dealer_draw_step(self):
        if self.dealer_pending_cards:
            card = self.dealer_pending_cards.pop(0)
            self.add_card(self.dealerCardsLayout, card)
            self.play_sound("card")

        if not self.dealer_pending_cards:
            self.dealer_timer.stop()
            self.finish_dealer_turn()

    def finish_dealer_turn(self):
        self.dealer_timer.stop()
        self.update_dealer_cards(full=True)

        result = str(self.game.decide_winner())
        if result.startswith("Player wins"):
            self.show_result(result, "win")
            self.play_sound("win")
        elif result.startswith("Dealer wins"):
            self.show_result(result, "lose")
            self.play_sound("lose")
        else:
            self.show_result(result, "draw")

        self.end_round()

    #helpers

    def show_result(self, text, outcome):
        # "result" is used by the stylesheet to colour the message
        self.feedback_label.setText(text)
        self.feedback_label.setProperty("result", outcome)

    def refresh_feedback_style(self):
        self.feedback_label.style().unpolish(self.feedback_label)
        self.feedback_label.style().polish(self.feedback_label)

    def clear_layout(self, layout):
        while layout.count():
            widget = layout.takeAt(0).widget()
            if widget:
                widget.deleteLater()

    def add_card(self, layout, card_text):
        label = QLabel(str(card_text))
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setProperty("card", True)
        label.setFixedSize(75, 105)

        row, column = divmod(layout.count(), 5)  # 5 cards per row
        layout.addWidget(label, row, column)

    def update_dealer_cards(self, full=False):
        self.clear_layout(self.dealerCardsLayout)

        for i, card in enumerate(self.game.dealer_hand):
            hidden = i == 0 and not full
            self.add_card(self.dealerCardsLayout, "??" if hidden else card)

        total = self.game.dealer_total() if full else "Hidden"
        self.dealer_total_label.setText(f"Dealer Total: {total}")

    def new_round_setup(self):
        self.dealer_timer.stop()
        self.dealer_pending_cards = []

        self.clear_layout(self.playerCardsLayout)
        for card in self.game.player_hand:
            self.add_card(self.playerCardsLayout, card)
        self.update_dealer_cards(full=False)

        self.player_total_label.setText(
            f"Player Total: {self.game.player_total()}"
        )
        self.show_result("Your turn! Choose Hit or Stand.", "")

        for button in (self.hit_button, self.stand_button,
                       self.surrender_button):
            button.setEnabled(True)
        self.new_round_button.setEnabled(False)

        self.refresh_feedback_style()

    def end_round(self):
        self.dealer_timer.stop()
        self.statistics_panel.refresh()
        self.new_round_button.setEnabled(True)

        for button in (self.hit_button, self.stand_button,
                       self.surrender_button):
            button.setEnabled(False)

        self.refresh_feedback_style()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # needed on macOS, otherwise icons may not show
    app.setAttribute(Qt.ApplicationAttribute.AA_DontShowIconsInMenus, False)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())