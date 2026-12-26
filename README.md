# Game of 21

A single-window desktop card game "21" (similar to Blackjack) built with PyQt6.
The player plays one round at a time against the dealer (computer).

## How to run

1. Install Python 3.10 or newer.
2. Install the requirements:

```
pip install -r requirements.txt
```

3. Start the game:

```
python main.py
```

Other commands:

```
python console_game.py           # play in the console
python -m unittest test_model.py # run the logic tests
```

## Project structure

| File | What it is |
|------|------------|
| `main.py` | Starts the application. |
| `main_window.py` | Main window (UI). |
| `card_widget.py` | Card and hand widgets that draw the card images. |
| `model.py` | Game logic, no PyQt code. |
| `console_game.py` | Console version of the game for checking the logic. |
| `test_model.py` | Tests for the game logic. |
| `assets/` | Card images and icons, sources are in `image_sources.md`. |

## Game rules

- Cards 2-10 are worth their number, J Q K are worth 10, Ace is 1 or 11.
- Player and dealer get two cards each, one dealer card is face down.
- The player can Hit (take a card) or Stand (stop).
- Over 21 is a bust and loses.
- The dealer takes cards while the total is under 17.
- The higher total wins, equal totals are a push (tie).
