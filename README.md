# Billy's Fishing Store

![alt text](main_menu.png)
![alt text](game.png)

A small pygame fishing game. Cast your line, hook a fish, beat the arrow minigame, sell your catch, and spend your money in the shop. Reach $100,000 to win.

## Running

1. Install Python 3 and the dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Run from the game folder:
   ```
   python main.py
   ```

## Controls

| Action | Input |
|---|---|
| Cast line | Click the cast button |
| Reel in a fish | Arrow keys or WASD, matching the arrows shown |
| Open shop | Click "Shop (S)" or press `S` (not while a fish is hooked) |
| Menu | Click the menu button or press `Esc` |
| Shop | Click a row to buy, unlock or switch. `Esc` goes back |

A wrong arrow adds 3 more arrows. Running out of time loses the fish.

## Current scope

- 4 areas each with its own fish. Areas are unlocked in the shop.
- 7 fish. Harder (more valuable) fish need more arrows and bring more popups.
- 6 upgrades: Better Rod, Strong Line, Light Reel, Lucky Bait, Fish Market Deal, Quiet Spot.
- Win at $100,000.
- Progress is saved to `save.json` after each catch, purchase or area switch.
- Looping background music.

## Limits / Roadmap

- Missing story and tutorials.
- Difficulty and prices have not been balanced.
- No in-game way to reset progress.
- More stuff on the map
- Boss fight