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
            f"background-color: white; color: {color}; border-radius: 6px;"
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