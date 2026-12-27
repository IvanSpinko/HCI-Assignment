# Main window of the game (UI part).
# The window keeps one Game object from model.py, calls its methods when
# a button is pressed and then shows the new state with refresh().

import os

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QGridLayout, QGroupBox, QLabel, QMainWindow, QPushButton, QVBoxLayout,
    QWidget,
)

from card_widget import HandWidget
from model import Game, Result, RoundState

# folder with card images and icons, the path works on any computer
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# in a window smaller than this New Round goes to the second row
NARROW_WIDTH = 520

# banner colour for every result
BANNER_COLORS = {
    Result.PLAYER_WIN: "#1e8449",  # green
    Result.DEALER_WIN: "#c0392b",  # red
    Result.PUSH: "#616a6b",  # grey
}

# colours and fonts of the window: green table, yellow buttons
STYLE = """
QMainWindow { background-color: #1d5c3a; }
QLabel { color: white; font-size: 16px; }
QLabel#result { font-size: 20px; font-weight: bold; padding: 6px; }
QGroupBox {
    color: white; font-size: 16px; font-weight: bold;
    border: 2px solid #3f8a60; border-radius: 8px;
    margin-top: 14px; padding: 6px;
}
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 4px; }
QPushButton {
    background-color: #f2c94c; color: black;
    font-size: 16px; font-weight: bold;
    border-radius: 6px; padding: 10px;
}
QPushButton:hover { background-color: #f6d776; }
QPushButton:disabled { background-color: #4f7a62; color: #a7bfb1; }
"""


# single window of the game
class MainWindow(QMainWindow):

    # creates the window and the game model
    def __init__(self):
        super().__init__()
        self.game = Game(dealer_auto_play=False)
        # the dealer makes one move every 900 milliseconds
        self.dealer_timer = QTimer()
        self.dealer_timer.setInterval(900)
        self.dealer_timer.timeout.connect(self.on_dealer_step)
        self.setWindowTitle("Game of 21")
        self.setStyleSheet(STYLE)
        self.resize(900, 700)
        self.setMinimumSize(360, 620)
        self.build_ui()
        self.refresh()

    # creates the widgets and layouts: scoreboard and dealer area at the top,
    # result line in the middle, player area below and the buttons at the bottom
    def build_ui(self):
        scoreboard_box = self.make_scoreboard()
        dealer_box, self.dealer_cards, self.dealer_total = self.make_hand_area(
            "Dealer"
        )
        player_box, self.player_cards, self.player_total = self.make_hand_area(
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
        self.button_grid = QGridLayout()
        self.place_buttons()

        # number 1 means that the hand areas share all the free space
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addWidget(scoreboard_box)
        layout.addWidget(dealer_box, 1)
        layout.addWidget(self.result_label)
        layout.addWidget(player_box, 1)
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

    # Hit button: the player takes a card
    def on_hit(self):
        self.game.hit()
        self.refresh()

    # Stand button: the player stops and the dealer plays
    def on_stand(self):
        self.game.stand()
        self.refresh()

    # New Round button: deals new cards
    def on_new_round(self):
        self.game.new_round()
        self.refresh()

    # timer for dealer
    def on_dealer_step(self):
        self.game.dealer_step()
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

    # shows the game message, with a colour when the round is over
    def show_banner(self):
        color = BANNER_COLORS.get(self.game.result, "transparent")
        self.result_label.setText(self.game.message)
        self.result_label.setStyleSheet(
            f"background-color: {color}; border-radius: 8px;"
        )
