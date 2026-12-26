# Main window of the game (UI part).
# The window keeps one Game object from model.py, calls its methods when
# a button is pressed and then shows the new state with refresh().

import os

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QGridLayout, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget,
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

# setting colours and fonts of the window
STYLE = """
QMainWindow { background-color: #173f2f; }
QLabel { color: white; font-size: 17px; }
QPushButton {
    background-color: #f4d03f; color: black;
    border-radius: 8px; padding: 10px;
    font-size: 17px; font-weight: bold;
}
QPushButton:hover { background-color: #f7dc6f; }
QPushButton:disabled { background-color: #3d5a4d; color: #a9b8b0; }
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
        self.setMinimumSize(360, 520)
        self.build_ui()
        self.refresh()

    # creates the widgets and layouts
    def build_ui(self):
        self.score_label = self.make_label()
        self.dealer_label = self.make_label()
        self.dealer_cards = HandWidget(ASSETS_DIR)
        self.banner = self.make_label()
        self.player_label = self.make_label()
        self.player_cards = HandWidget(ASSETS_DIR)
        #hit button
        self.hit_button = QPushButton("Hit")
        #stand button
        self.hit_button.clicked.connect(self.on_hit)
        self.stand_button = QPushButton("Stand")
        self.stand_button.clicked.connect(self.on_stand)
        self.new_round_button = QPushButton("New Round")
        self.new_round_button.clicked.connect(self.on_new_round)

        self.button_grid = QGridLayout()
        self.place_buttons()

        # number 1 means that the cards take all the free space
        layout = QVBoxLayout()
        layout.addWidget(self.score_label)
        layout.addWidget(self.dealer_label)
        layout.addWidget(self.dealer_cards, 1)
        layout.addWidget(self.banner)
        layout.addWidget(self.player_label)
        layout.addWidget(self.player_cards, 1)
        layout.addLayout(self.button_grid)

        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

    # making an empty label with the text in the centre
    def make_label(self):
        label = QLabel()
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return label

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

    # hit button: the player takes a card
    def on_hit(self):
        self.game.hit()
        self.refresh()

    # stand button: the player stops and the dealer plays
    def on_stand(self):
        self.game.stand()
        self.refresh()

    # new Round button: deals new cards
    def on_new_round(self):
        self.game.new_round()
        self.refresh()

    # timer for dealer 
    def on_dealer_step(self):
        self.game.dealer_step()
        self.refresh()

    # shows the current game state on screen
    def refresh(self):
        board = self.game.scoreboard
        self.score_label.setText(
            f"Wins: {board.wins}  Losses: {board.losses}  Pushes: {board.pushes}"
        )
        self.dealer_label.setText(f"Dealer: {board.dealer_total}")
        self.player_label.setText(f"You: {board.player_total}")
        self.dealer_cards.show_hand(self.game.dealer_hand)
        self.player_cards.show_hand(self.game.player_hand)
        self.show_banner()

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
        self.banner.setText(self.game.message)
        self.banner.setStyleSheet(
            f"background-color: {color}; border-radius: 8px;"
            "padding: 10px; font-size: 20px; font-weight: bold;"
        )