# Main window of the game (UI part).
# The window keeps one Game21 object from game_logic.py, calls its methods when
# a button is pressed and then shows the new state with refresh().

import os
import sys

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QApplication, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QMainWindow,
    QMessageBox, QPushButton, QVBoxLayout, QWidget,
)

from card_widget import HandWidget
from game_logic import Game21, RoundState
from theme import BANNER_COLORS, BANNER_TEXT_COLOR, apply_theme

# folder with card images and icons, the path works on any computer
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# in a window smaller than this New Round goes to the second row
NARROW_WIDTH = 520

# theme button icon and tooltip
THEME_BUTTON_ICON = {"dark": "☀", "light": "☾"}
THEME_BUTTON_TOOLTIP = {
    "dark": "Switch to light mode (key T)",
    "light": "Switch to dark mode (key T)",
}

# border colour of the active hand panel
ACTIVE_HAND_BORDER = {
    "dark": "#f2c94c",
    "light": "#2e7d32",
}


# single window of the game
class MainWindow(QMainWindow):

    # creates the window and the game model
    def __init__(self):
        super().__init__()
        self.game = Game21(dealer_auto_play=False)
        # current theme
        self.current_theme = "dark"
        # the dealer makes one move every 900 milliseconds
        self.dealer_timer = QTimer()
        self.dealer_timer.setInterval(900)
        self.dealer_timer.timeout.connect(self.on_dealer_step)
        self.setWindowTitle("Game of 21")
        # load theme
        apply_theme(self, self.current_theme)
        self.resize(900, 700)
        # the layout sets the minimum height, so the cards never cover the totals
        self.setMinimumWidth(380)
        self.initUI()
        self.refresh()

    # builds the widgets
    def initUI(self):
        # theme and help button row
        self.theme_button = self.make_button(
            THEME_BUTTON_ICON[self.current_theme], "T", self.on_toggle_theme
        )
        self.theme_button.setToolTip(THEME_BUTTON_TOOLTIP[self.current_theme])
        self.theme_button.setMinimumWidth(40)
        self.help_button = self.make_button("?", "F1", self.on_help)
        self.help_button.setMinimumWidth(40)
        top_bar = QHBoxLayout()
        top_bar.addStretch(1)
        top_bar.addWidget(self.theme_button)
        top_bar.addWidget(self.help_button)

        scoreboard_box = self.make_scoreboard()
        self.dealer_box, self.dealer_cards, self.dealer_total = self.make_hand_area(
            "Dealer"
        )
        self.player_box, self.player_cards, self.player_total = self.make_hand_area(
            "You"
        )

        # status text from the game, e.g. "Dealer busts. Player wins!"
        self.result_label = QLabel()
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_label.setWordWrap(True)
        self.result_label.setObjectName("result")

        self.hit_button = self.make_button("Hit", "H", self.on_hit)
        self.stand_button = self.make_button("Stand", "S", self.on_stand)
        self.new_round_button = self.make_button(
            "New Round", "N", self.on_new_round
        )
        self.new_round_button.setObjectName("new_round")
        self.button_grid = QGridLayout()
        self.place_buttons()

        # number 1 means that the hand areas share all the free space
        central = QWidget()
        central.setObjectName("central")
        layout = QVBoxLayout(central)
        layout.addLayout(top_bar)
        layout.addWidget(scoreboard_box)
        layout.addWidget(self.dealer_box, 1)
        layout.addWidget(self.result_label)
        layout.addWidget(self.player_box, 1)
        layout.addLayout(self.button_grid)
        self.setCentralWidget(central)

    # scoreboard with the hand totals and the counts of finished rounds
    def make_scoreboard(self):
        self.totals_label = QLabel()
        self.totals_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.rounds_label = QLabel()
        self.rounds_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        box = QGroupBox("Scoreboard")
        layout = QVBoxLayout(box)
        layout.addWidget(self.totals_label)
        layout.addWidget(self.rounds_label)
        return box

    # button with a keyboard shortcut that calls the given method
    def make_button(self, text, shortcut, action):
        button = QPushButton(text)
        button.setShortcut(shortcut)
        button.setToolTip(f"{text} (key {shortcut})")
        button.clicked.connect(action)
        return button

    # group box for one hand: the card images and the total under them
    def make_hand_area(self, title):
        cards = HandWidget(ASSETS_DIR)
        total_label = QLabel()
        total_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        box = QGroupBox(title)
        layout = QVBoxLayout(box)
        layout.addWidget(cards, 1)
        layout.addWidget(total_label)
        return box, cards, total_label

    # puts the buttons in one row, or in two rows in a narrow window
    def place_buttons(self):
        self.button_grid.addWidget(self.hit_button, 0, 0)
        self.button_grid.addWidget(self.stand_button, 0, 1)
        if self.width() < NARROW_WIDTH:
            self.button_grid.addWidget(self.new_round_button, 1, 0, 1, 2)
        else:
            self.button_grid.addWidget(self.new_round_button, 0, 2)

    # Qt calls this when the window size changes
    def resizeEvent(self, event):
        self.place_buttons()

    # Maksym Marochko 3152029
    # Qt calls this when the user closes the window
    def closeEvent(self, event):
        if self.game.state == RoundState.PLAYER_TURN:
            reply = QMessageBox.question(
                self, "Quit",
                "Quit the game? The current round will be lost.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
        event.accept()

    # Hit button: the player takes a card
    def on_hit(self):
        self.game.player_hit()
        self.refresh()

    # Stand button: the player stops and the dealer plays
    def on_stand(self):
        self.game.stand()
        self.refresh()

    # Maksym Marochko 3152029
    # New Round button: deals new cards
    def on_new_round(self):
        if self.game.state == RoundState.PLAYER_TURN:
            reply = QMessageBox.question(
                self, "New round",
                "Start a new round? The current one will be lost",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        self.game.new_round()
        self.game.deal_initial_cards()
        self.refresh()

    # timer for dealer
    def on_dealer_step(self):
        self.game.dealer_step()
        self.refresh()

    # Help button shows the rules
    def on_help(self):
        QMessageBox.information(
            self, "How to play",
            "Get closer to 21 than the dealer without going over.\n\n"
            "- Number cards = their value, J Q K = 10, Ace = 1 or 11.\n"
            "- Hit takes a card, Stand ends your turn.\n"
            "- Dealer hits under 17, stands on 17 or more.\n"
            "- Over 21 = bust (you lose).\n"
            "- Equal totals = push (tie)."
        )

    # ADDITIONAL FEATURE: switches between the dark and light theme
    def on_toggle_theme(self):
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        apply_theme(self, self.current_theme)
        self.theme_button.setText(THEME_BUTTON_ICON[self.current_theme])
        self.theme_button.setToolTip(THEME_BUTTON_TOOLTIP[self.current_theme])
        self.refresh()

    # total text, "+ ?" shows that a face down card is not counted yet
    def total_text(self, total, cards):
        if any(not card.face_up for card in cards):
            return f"Total: {total} + ?"
        return f"Total: {total}"

    # shows the current game state on screen
    def refresh(self):
        board = self.game.scoreboard
        dealer_cards = self.game.dealer_hand.cards
        player_cards = self.game.player_hand.cards
        self.dealer_cards.show_hand(self.game.dealer_hand)
        self.player_cards.show_hand(self.game.player_hand)
        self.dealer_total.setText(
            self.total_text(board.dealer_total, dealer_cards)
        )
        self.player_total.setText(
            self.total_text(board.player_total, player_cards)
        )
        self.totals_label.setText(
            f"You: {board.player_total}    Dealer: {board.dealer_total}"
        )
        self.rounds_label.setText(
            f"Wins: {board.wins}    Losses: {board.losses}    "
            f"Pushes: {board.pushes}"
        )
        self.show_banner()

        # before the first round and after a round only New Round works
        self.hit_button.setEnabled(self.game.can_hit())
        self.stand_button.setEnabled(self.game.can_hit())

        # the timer works only during the dealer's turn
        dealer_turn = self.game.state == RoundState.DEALER_TURN
        self.new_round_button.setEnabled(not dealer_turn)
        if not dealer_turn:
            self.dealer_timer.stop()
        elif not self.dealer_timer.isActive():
            self.dealer_timer.start()

        # highlight the active hand with a border in the theme colour
        active = f"QGroupBox {{ border: 3px solid {ACTIVE_HAND_BORDER[self.current_theme]}; }}"
        if self.game.state == RoundState.PLAYER_TURN:
            self.player_box.setStyleSheet(active)
            self.dealer_box.setStyleSheet("")
        elif dealer_turn:
            self.player_box.setStyleSheet("")
            self.dealer_box.setStyleSheet(active)
        else:
            self.player_box.setStyleSheet("")
            self.dealer_box.setStyleSheet("")

    # shows the game message, with a colour when the round is over
    def show_banner(self):
        self.result_label.setText(self.game.message)
        if self.game.result is None:
            self.result_label.setStyleSheet("")
        else:
            # colour from theme
            color = BANNER_COLORS[self.current_theme][self.game.result.value]
            self.result_label.setStyleSheet(
                f"background-color: {color}; color: {BANNER_TEXT_COLOR};"
            )

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # macOS only fix for icons appearing
    app.setAttribute(Qt.ApplicationAttribute.AA_DontShowIconsInMenus, False)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
