import json
import os
from data import AREAS

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "save.json")


def save_game(player):
    data = {"money": player.money, "area": player.area}
    temp_file = SAVE_FILE + ".tmp"
    with open(temp_file, "w") as file:
        json.dump(data, file)
    os.replace(temp_file, SAVE_FILE)


def load_game(player):
    try:
        with open(SAVE_FILE) as file:
            data = json.load(file)
        money = int(data["money"])
        area = data["area"]
        if area not in AREAS:
            area = player.area
    except FileNotFoundError:
        return
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Could not load save file: {error}")
        return
    player.money = money
    player.area = area
