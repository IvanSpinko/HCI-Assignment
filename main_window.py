# Main window of the game (UI part).
# The window keeps one Game object from model.py, calls its methods when
# a button is pressed and then shows the new state with refresh().

import os

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel, QMainWindow, QVBoxLayout, QWidget

from model import Game

# folder with card images and icons, the path works on any computer
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


# single window of the game
class MainWindow(QMainWindow):

    # creates the window and the game model
    def __init__(self):
        super().__init__()
        self.game = Game()
        self.setWindowTitle("Game of 21")
        self.resize(900, 700)
        self.build_ui()
        self.refresh()

    # creates the widgets and layouts
    # TODO: dealer area, player area, scoreboard, Hit / Stand / New Round buttons, result text
    def build_ui(self):
        central = QWidget()
        layout = QVBoxLayout(central)
        placeholder = QLabel("Game of 21\nThe game window will be built here.")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(placeholder)
        self.setCentralWidget(central)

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

    # shows the current game state on screen
    # TODO: show the cards, the totals from self.game.scoreboard and self.game.message,
    # enable Hit and Stand only when self.game.can_hit() is True
    def refresh(self):
        pass
