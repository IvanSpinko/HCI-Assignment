# Ivan Spinko 3151675
# Console version of 21 for checking the game logic without the window.
# Run: python console_game.py

import sys

from game_logic import Game21, RoundState

# lets the Windows console print the suit symbols (♠ ♥ ♦ ♣)
sys.stdout.reconfigure(encoding="utf-8")


# prints both hands and their totals
# the dealer total counts only the face up cards until the reveal
def show_table(game):
    print(f"Dealer: {game.dealer_hand}    Total: {game.scoreboard.dealer_total}")
    print(f"Player: {game.player_hand}    Total: {game.scoreboard.player_total}")
    print()


# plays rounds in the console until the player stops
def main():
    game = Game21()
    while True:
        print("--- New round ---")
        game.new_round()
        game.deal_initial_cards()
        show_table(game)

        # player turn: ask until the player stands or busts
        while game.state == RoundState.PLAYER_TURN:
            choice = input("(h)it or (s)tand? ").strip().lower()
            if choice == "h":
                game.player_hit()
                show_table(game)
            elif choice == "s":
                game.stand()

        # the round is over, the dealer card is revealed
        print("Final hands:")
        show_table(game)
        print("Result:", game.message)
        board = game.scoreboard
        print(f"Wins: {board.wins}  Losses: {board.losses}  Pushes: {board.pushes}")
        print()

        if input("Play again? (y/n) ").strip().lower() != "y":
            break


if __name__ == "__main__":
    main()
