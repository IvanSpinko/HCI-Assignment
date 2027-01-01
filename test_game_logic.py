# Ivan Spinko 3151675
# Unit tests for the game logic in game_logic.py.
# Run: python -m unittest test_game_logic.py

import unittest
from unittest.mock import patch

from game_logic import Card, Deck, Game21, Hand, Result, RoundState


# makes a hand from short names like "A", "10", "K" (the suit does not matter here)
def make_hand(*ranks):
    hand = Hand()
    for rank in ranks:
        hand.add(Card(rank, "spades"))
    return hand


# makes a deck that gives out the cards in the given order
def stacked_deck(*ranks):
    deck = Deck()
    deck.cards = [Card(rank, "hearts") for rank in reversed(ranks)]
    return deck


# makes a game in the player turn with fixed hands and the next cards in the deck
def game_with(player, dealer, next_cards=()):
    game = Game21()
    game.player_hand = make_hand(*player)
    game.dealer_hand = make_hand(*dealer)
    game.deck = stacked_deck(*next_cards)
    game.state = RoundState.PLAYER_TURN
    return game


# checks card values and the deck
class TestCardAndDeck(unittest.TestCase):

    def test_card_values(self):
        self.assertEqual(Card("7", "clubs").value(), 7)
        self.assertEqual(Card("10", "clubs").value(), 10)
        self.assertEqual(Card("K", "clubs").value(), 10)
        self.assertEqual(Card("A", "clubs").value(), 11)

    def test_hidden_card_text(self):
        self.assertEqual(str(Card("A", "spades")), "A♠")
        self.assertEqual(str(Card("A", "spades", face_up=False)), "??")

    def test_deck_has_52_different_cards(self):
        deck = Deck()
        self.assertEqual(len(deck), 52)
        self.assertEqual(len({str(card) for card in deck.cards}), 52)


# checks the hand totals, mostly the Ace rule
class TestHandValue(unittest.TestCase):

    def test_ace_and_king_is_21(self):
        self.assertEqual(make_hand("A", "K").value(), 21)

    def test_two_aces_is_12(self):
        self.assertEqual(make_hand("A", "A").value(), 12)

    def test_two_aces_and_nine_is_21(self):
        self.assertEqual(make_hand("A", "A", "9").value(), 21)

    def test_ace_becomes_1_to_avoid_bust(self):
        self.assertEqual(make_hand("A", "5", "K").value(), 16)

    def test_four_aces_is_14(self):
        self.assertEqual(make_hand("A", "A", "A", "A").value(), 14)

    def test_bust(self):
        self.assertTrue(make_hand("K", "Q", "5").is_bust())
        self.assertFalse(make_hand("K", "A").is_bust())

    def test_visible_value_skips_hidden_card(self):
        hand = make_hand("9")
        hand.add(Card("7", "spades", face_up=False))
        self.assertEqual(hand.visible_value(), 9)
        self.assertEqual(hand.value(), 16)


# checks the dealer rule: hit below 17, stand on 17 or more
class TestDealer(unittest.TestCase):

    def test_dealer_hits_on_16(self):
        game = game_with(["K", "8"], ["10", "6"], ["2"])
        game.stand()
        self.assertEqual(len(game.dealer_hand), 3)
        self.assertEqual(game.dealer_hand.value(), 18)

    def test_dealer_stands_on_17(self):
        game = game_with(["K", "8"], ["10", "7"], ["5"])
        game.stand()
        self.assertEqual(len(game.dealer_hand), 2)

    def test_dealer_stands_on_soft_17(self):
        game = game_with(["K", "8"], ["A", "6"], ["5"])
        game.stand()
        self.assertEqual(len(game.dealer_hand), 2)

    def test_dealer_step_by_step(self):
        game = game_with(["K", "8"], ["10", "4"], ["2", "3"])
        game.dealer_auto_play = False
        game.stand()
        self.assertEqual(game.state, RoundState.DEALER_TURN)
        self.assertTrue(game.dealer_step())  # 16, takes a card
        self.assertTrue(game.dealer_step())  # 19 after this card
        self.assertFalse(game.dealer_step())  # stands and ends the round
        self.assertEqual(game.state, RoundState.ROUND_OVER)


# checks the result of a round
class TestResult(unittest.TestCase):

    def test_player_bust_loses_and_dealer_does_not_play(self):
        game = game_with(["K", "6"], ["10", "2"], ["Q", "5"])
        game.player_hit()
        self.assertEqual(game.result, Result.DEALER_WIN)
        self.assertEqual(len(game.dealer_hand), 2)
        self.assertEqual(game.message, "Player busts. Dealer wins!")

    def test_dealer_bust_player_wins(self):
        game = game_with(["K", "8"], ["10", "6"], ["9"])
        game.stand()
        self.assertEqual(game.result, Result.PLAYER_WIN)
        self.assertEqual(game.message, "Dealer busts. Player wins!")

    def test_higher_total_wins(self):
        game = game_with(["K", "9"], ["10", "8"])
        game.stand()
        self.assertEqual(game.result, Result.PLAYER_WIN)

    def test_lower_total_loses(self):
        game = game_with(["K", "7"], ["10", "9"])
        game.stand()
        self.assertEqual(game.result, Result.DEALER_WIN)

    def test_equal_totals_push(self):
        game = game_with(["K", "8"], ["10", "8"])
        game.stand()
        self.assertEqual(game.result, Result.PUSH)
        self.assertEqual(game.message, "Push: both have 18.")

    def test_hit_to_21_stands_automatically(self):
        game = game_with(["K", "5"], ["10", "8"], ["6"])
        game.player_hit()
        self.assertEqual(game.state, RoundState.ROUND_OVER)
        self.assertEqual(game.result, Result.PLAYER_WIN)

    def test_scoreboard_counts_results(self):
        game = game_with(["K", "8"], ["10", "8"])
        game.stand()
        game2 = game_with(["K", "9"], ["10", "8"])
        game2.scoreboard = game.scoreboard
        game2.stand()
        self.assertEqual(game.scoreboard.pushes, 1)
        self.assertEqual(game.scoreboard.wins, 1)
        self.assertEqual(game.scoreboard.rounds_played(), 2)


# checks the start of a round
class TestNewRound(unittest.TestCase):

    # the dealer does not play here, even if the player is dealt 21
    def test_new_round_deals_two_cards_each(self):
        game = Game21(dealer_auto_play=False)
        game.new_round()
        game.deal_initial_cards()
        self.assertEqual(len(game.player_hand), 2)
        self.assertEqual(len(game.dealer_hand), 2)
        self.assertEqual(len(game.deck), 48)

    def test_dealer_second_card_is_hidden(self):
        with patch("game_logic.Deck", return_value=stacked_deck("5", "9", "6", "7")):
            game = Game21()
            game.new_round()
            game.deal_initial_cards()
        self.assertEqual(game.state, RoundState.PLAYER_TURN)
        self.assertTrue(game.dealer_hand.cards[0].face_up)
        self.assertFalse(game.dealer_hand.cards[1].face_up)
        self.assertEqual(game.scoreboard.dealer_total, 9)
        self.assertEqual(game.scoreboard.player_total, 11)

    def test_21_on_deal_ends_player_turn(self):
        with patch("game_logic.Deck", return_value=stacked_deck("A", "9", "K", "8")):
            game = Game21()
            game.new_round()
            game.deal_initial_cards()
        self.assertEqual(game.state, RoundState.ROUND_OVER)
        self.assertEqual(game.result, Result.PLAYER_WIN)

    def test_hit_does_nothing_after_round_over(self):
        game = game_with(["K", "8"], ["10", "8"], ["2"])
        game.stand()
        game.player_hit()
        self.assertEqual(len(game.player_hand), 2)


if __name__ == "__main__":
    unittest.main()
