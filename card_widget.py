# Sofiia Vedenieva 3150837

#showing cards on our game table

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QGridLayout, QLabel, QWidget

# short rank for words to be used in the image file name
RANK_NAMES = {"A": "ace", "J": "jack", "Q": "queen", "K": "king"}


# label that shows one card
class CardWidget(QLabel):

    def __init__(self, card, images_dir):
        super().__init__()
        self.card = card
        # card images  https://github.com/hayeah/playing-cards-assets
        # card back https://github.com/saulspatz/SVGCards
        self.image = QPixmap(f"{images_dir}/{self.image_name()}")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

        color = "black"
        if card.face_up and card.is_red():
            color = "red"
        self.setStyleSheet(
            f"background-color: white; color: {color}; "
            f"border: 2px solid #b0b0b0; border-radius: 6px;"
        )

        # showing text if there is no image
        if self.image.isNull():
            self.setText(str(card))

    # setting name for the image
    def image_name(self):
        if not self.card.face_up:
            return "back.png"
        rank = RANK_NAMES.get(self.card.rank, self.card.rank)
        return f"{rank}_of_{self.card.suit}.png"

    # changes the card size, the image is keeping its proportions
    def set_card_height(self, height):
        width = int(height * 0.7)
        self.setFixedSize(width, height)
        if not self.image.isNull():
            self.setPixmap(self.image.scaled(
                width - 6, height - 6,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))

    # showing all cards of one hand
class HandWidget(QWidget):

    def __init__(self, images_dir):
        super().__init__()
        self.images_dir = images_dir
        self.cards = []
        self.setMinimumSize(300, 90)
        self.grid = QGridLayout()
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(8)
        self.grid.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setLayout(self.grid)

    # removing the old cards and adds the new ones
    def show_hand(self, hand):
        for card_widget in self.cards:
            self.grid.removeWidget(card_widget)
            card_widget.hide()
            card_widget.deleteLater()
        self.cards = []
        for card in hand.cards:
            self.cards.append(CardWidget(card, self.images_dir))
        self.place_cards()

    # puts the cards in one row if no space using 2nd row
    def place_cards(self):
        if not self.cards:
            return
        rows = 1
        if self.width() / len(self.cards) < 70:
            rows = 2
        columns = (len(self.cards) + rows - 1) // rows

        # putting biggesy height that fits, but not more than 240
        height_limit = self.height() // rows - 8
        width_limit = self.width() // columns - 8
        height = min(height_limit, int(width_limit / 0.7), 240)

        for i, card_widget in enumerate(self.cards):
            card_widget.set_card_height(height)
            self.grid.addWidget(card_widget, i // columns, i % columns)

    # Qt calls this when the window size changes
    def resizeEvent(self, event):
        self.place_cards()