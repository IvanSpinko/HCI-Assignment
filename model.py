# Game logic for 21 (no PyQt here, the UI only calls the Game methods).

import random

# suit name -> symbol shown on screen
SUITS = {"spades": "♠", "hearts": "♥", "diamonds": "♦", "clubs": "♣"}
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
FACE_CARDS = ["J", "Q", "K"]


# one playing card
class Card:

    def __init__(self, rank, suit, face_up=True):
        self.rank = rank  # "A", "2" ... "K"
        self.suit = suit  # "spades", "hearts", "diamonds" or "clubs"
        self.face_up = face_up

    # J Q K = 10, Ace = 11 (Hand counts it as 1 when needed)
    def value(self):
        if self.rank == "A":
            return 11
        if self.rank in FACE_CARDS:
            return 10
        return int(self.rank)

    def symbol(self):
        return SUITS[self.suit]

    # hearts and diamonds are shown in red
    def is_red(self):
        return self.suit in ("hearts", "diamonds")

    def reveal(self):
        self.face_up = True

    # "A♠", or "??" for a face down card
    def __str__(self):
        if not self.face_up:
            return "??"
        return self.rank + self.symbol()


# standard deck of 52 cards
class Deck:

    def __init__(self):
        self.cards = []
        self.build()
        self.shuffle()

    def build(self):
        self.cards = [Card(rank, suit) for suit in SUITS for rank in RANKS]

    def shuffle(self):
        random.shuffle(self.cards)

    # takes the top card (makes a new deck if it is empty)
    def draw(self, face_up=True):
        if not self.cards:
            self.build()
            self.shuffle()
        card = self.cards.pop()
        card.face_up = face_up
        return card

    def __len__(self):
        return len(self.cards)
