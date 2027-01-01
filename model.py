# Ivan Spinko 3151675
# Game logic for 21 (no PyQt here, the UI only calls the Game methods).

import random
from enum import Enum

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


# cards of the player or the dealer
class Hand:

    def __init__(self):
        self.cards = []

    def add(self, card):
        self.cards.append(card)

    def clear(self):
        self.cards = []

    # used when the dealer shows the hidden card
    def reveal_all(self):
        for card in self.cards:
            card.reveal()

    # Aces count as 11, then as 1 while the total is over 21
    @staticmethod
    def best_total(cards):
        total = sum(card.value() for card in cards)
        aces = sum(1 for card in cards if card.rank == "A")
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        return total

    # total of all cards, hidden ones included
    def value(self):
        return Hand.best_total(self.cards)

    # total of face up cards only
    def visible_value(self):
        return Hand.best_total([card for card in self.cards if card.face_up])

    def is_bust(self):
        return self.value() > 21

    def __len__(self):
        return len(self.cards)

    def __str__(self):
        return " ".join(str(card) for card in self.cards)


# stages of a round (the UI uses them to enable buttons)
class RoundState(Enum):
    NOT_STARTED = "not started"
    PLAYER_TURN = "player turn"
    DEALER_TURN = "dealer turn"
    ROUND_OVER = "round over"


# result of a finished round
class Result(Enum):
    PLAYER_WIN = "player win"
    DEALER_WIN = "dealer win"
    PUSH = "push"  # tie


# hand totals of the current round and counts of finished rounds
class Scoreboard:

    def __init__(self):
        self.player_total = 0
        self.dealer_total = 0  # face up cards only until the reveal
        self.wins = 0
        self.losses = 0
        self.pushes = 0

    def update_totals(self, player_hand, dealer_hand):
        self.player_total = player_hand.value()
        self.dealer_total = dealer_hand.visible_value()

    # counts one finished round
    def record(self, result):
        if result == Result.PLAYER_WIN:
            self.wins += 1
        elif result == Result.DEALER_WIN:
            self.losses += 1
        elif result == Result.PUSH:
            self.pushes += 1

    def rounds_played(self):
        return self.wins + self.losses + self.pushes

    def reset(self):
        self.__init__()


# one game: deck, hands, round state and scoreboard
class Game:

    # dealer_auto_play=False lets the UI call dealer_step() itself (e.g. with a QTimer)
    def __init__(self, dealer_auto_play=True):
        self.dealer_auto_play = dealer_auto_play
        self.deck = Deck()
        self.player_hand = Hand()
        self.dealer_hand = Hand()
        self.scoreboard = Scoreboard()
        self.state = RoundState.NOT_STARTED
        self.result = None  # set when the round is over
        self.message = "Press New Round to start."  # status text for the UI

    # new shuffled deck, two cards each, dealer's second card face down
    def new_round(self):
        self.deck = Deck()
        self.player_hand.clear()
        self.dealer_hand.clear()
        self.result = None

        self.player_hand.add(self.deck.draw())
        self.dealer_hand.add(self.deck.draw())
        self.player_hand.add(self.deck.draw())
        self.dealer_hand.add(self.deck.draw(face_up=False))

        self.state = RoundState.PLAYER_TURN
        self.message = "Your turn: Hit or Stand?"
        self.scoreboard.update_totals(self.player_hand, self.dealer_hand)

        # 21 cannot be beaten, so the player stands automatically
        if self.player_hand.value() == 21:
            self.stand()

    # highest total not over 21 wins, equal totals are a push
    def decide_result(self):
        player = self.player_hand.value()
        dealer = self.dealer_hand.value()
        if player > 21:
            return Result.DEALER_WIN, "Player busts. Dealer wins!"
        if dealer > 21:
            return Result.PLAYER_WIN, "Dealer busts. Player wins!"
        if player > dealer:
            return Result.PLAYER_WIN, f"Player wins {player} to {dealer}!"
        if dealer > player:
            return Result.DEALER_WIN, f"Dealer wins {dealer} to {player}."
        return Result.PUSH, f"Push: both have {player}."

    # reveals the dealer card, saves the result and updates the scoreboard
    def finish_round(self):
        self.dealer_hand.reveal_all()
        self.result, self.message = self.decide_result()
        self.state = RoundState.ROUND_OVER
        self.scoreboard.update_totals(self.player_hand, self.dealer_hand)
        self.scoreboard.record(self.result)

    def start_dealer_turn(self):
        self.state = RoundState.DEALER_TURN
        self.dealer_hand.reveal_all()
        self.message = "Dealer's turn..."
        self.scoreboard.update_totals(self.player_hand, self.dealer_hand)

    # dealer hits below 17 and stands on 17 or more
    def dealer_should_hit(self):
        return self.dealer_hand.value() < 17

    # one dealer move, returns True if a card was taken
    def dealer_step(self):
        if self.state != RoundState.DEALER_TURN:
            return False
        if self.dealer_should_hit():
            self.dealer_hand.add(self.deck.draw())
            self.scoreboard.update_totals(self.player_hand, self.dealer_hand)
            return True
        self.finish_round()
        return False

    def play_dealer(self):
        while self.state == RoundState.DEALER_TURN:
            self.dealer_step()

    # bust ends the round at once, 21 stands automatically
    def hit(self):
        if self.state != RoundState.PLAYER_TURN:
            return
        self.player_hand.add(self.deck.draw())
        self.scoreboard.update_totals(self.player_hand, self.dealer_hand)
        if self.player_hand.is_bust():
            self.finish_round()
        elif self.player_hand.value() == 21:
            self.stand()

    def stand(self):
        if self.state != RoundState.PLAYER_TURN:
            return
        self.start_dealer_turn()
        if self.dealer_auto_play:
            self.play_dealer()

    # True while Hit and Stand can be used
    def can_hit(self):
        return self.state == RoundState.PLAYER_TURN

    def is_round_over(self):
        return self.state == RoundState.ROUND_OVER
