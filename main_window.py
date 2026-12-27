# Main window of the game (UI part).
# The window keeps one Game object from model.py, calls its methods when
# a button is pressed and then shows the new state with refresh().

import os

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame, QGroupBox, QHBoxLayout, QLabel, QMainWindow, QPushButton,
    QScrollArea, QVBoxLayout, QWidget,
)

from model import Game

# folder with card images and icons, the path works on any computer
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# size of one text card in pixels
CARD_WIDTH = 64
CARD_HEIGHT = 90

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
QScrollArea, #qt_scrollarea_viewport, #cards { background: transparent; }
"""

# face up card: white with black or red text, face down card: blue back
CARD_FRONT_STYLE = (
    "background-color: white; color: {color}; border: 1px solid #333333;"
    "border-radius: 6px; font-size: 22px; font-weight: bold;"
)
CARD_BACK_STYLE = (
    "background-color: #2f5fa7; color: white; border: 2px solid white;"
    "border-radius: 6px; font-size: 22px; font-weight: bold;"
)


# single window of the game
class MainWindow(QMainWindow):

    # creates the window and the game model
    def __init__(self):
        super().__init__()
        self.game = Game()
        self.setWindowTitle("Game of 21")
        self.setStyleSheet(STYLE)
        self.resize(900, 700)
        self.setMinimumSize(480, 600)
        self.build_ui()
        self.refresh()

    # creates the widgets and layouts: scoreboard and dealer area at the top,
    # result line in the middle, player area below and the buttons at the bottom
    def build_ui(self):
        scoreboard_box = self.make_scoreboard()
        dealer_box, self.dealer_row, self.dealer_total = self.make_hand_area(
            "Dealer"
        )
        player_box, self.player_row, self.player_total = self.make_hand_area(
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
        buttons_row = QHBoxLayout()
        buttons_row.addWidget(self.hit_button)
        buttons_row.addWidget(self.stand_button)
        buttons_row.addWidget(self.new_round_button)

        # number 1 means that the hand areas share all the free space
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addWidget(scoreboard_box)
        layout.addWidget(dealer_box, 1)
        layout.addWidget(self.result_label)
        layout.addWidget(player_box, 1)
        layout.addLayout(buttons_row)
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

    # group box for one hand: a row for the text cards and the total under it
    def make_hand_area(self, title):
        cards_widget = QWidget()
        cards_widget.setObjectName("cards")
        cards_row = QHBoxLayout(cards_widget)

        # the cards stay in the middle, a scroll bar appears if they do not fit
        scroll = QScrollArea()
        scroll.setWidget(cards_widget)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setMinimumHeight(CARD_HEIGHT + 40)

        total_label = QLabel()
        total_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        box = QGroupBox(title)
        layout = QVBoxLayout(box)
        layout.addWidget(scroll, 1)
        layout.addWidget(total_label)
        return box, cards_row, total_label

    # one card as a text label, e.g. "A♠" or "??", red suits are red
    def make_card_label(self, card):
        label = QLabel(str(card))
        label.setFixedSize(CARD_WIDTH, CARD_HEIGHT)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if not card.face_up:
            label.setStyleSheet(CARD_BACK_STYLE)
        elif card.is_red():
            label.setStyleSheet(CARD_FRONT_STYLE.format(color="#c0392b"))
        else:
            label.setStyleSheet(CARD_FRONT_STYLE.format(color="black"))
        return label

    # removes the old card labels and adds one label for every card
    def show_cards(self, row, cards):
        # Source: https://doc.qt.io/qt-6/qlayout.html#takeAt
        while row.count():
            item = row.takeAt(0)
            if item.widget():
                item.widget().hide()
                item.widget().deleteLater()
        row.addStretch()
        for card in cards:
            row.addWidget(self.make_card_label(card))
        row.addStretch()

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
        self.show_cards(self.dealer_row, dealer_cards)
        self.show_cards(self.player_row, player_cards)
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
        self.result_label.setText(self.game.message)

        # before the first round and after a round only New Round works
        self.hit_button.setEnabled(self.game.can_hit())
        self.stand_button.setEnabled(self.game.can_hit())
