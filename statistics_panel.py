"""Additional feature: display session results using the existing scoreboard."""


class StatisticsPanel:
    """Connect the existing score label and reset button to Game21's counters."""

    def __init__(self, game, label, reset_button):
        self.game = game
        self.label = label
        self.reset_button = reset_button
        self.reset_button.clicked.connect(self.reset)
        self.reset_button.setToolTip("Clear session results without changing the current hand")
        self.refresh()

    def refresh(self):
        """Read completed rounds only. Pushes count towards the win-rate denominator."""
        stats = self.game.get_statistics()
        rounds = stats["total_rounds"]
        rate = stats["wins"] / rounds if rounds else 0
        self.label.setText(
            f"Rounds: {rounds}  |  Wins: {stats['wins']}  |  Losses: {stats['losses']}  |  "
            f"Pushes: {stats['pushes']}  |  Win rate: {rate:.1%}"
        )
        self.reset_button.setEnabled(rounds > 0)

    def reset(self):
        """Clear session totals without changing the cards, turn or dealer timer."""
        self.game.reset_statistics()
        self.refresh()
