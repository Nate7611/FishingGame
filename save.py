import json
import os
from data import AREAS, UPGRADES

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "save.json")


def save_game(player):
    data = {
        "money": player.money,
        "area": player.area,
        "owned_areas": sorted(player.owned_areas),
        "upgrades": player.upgrades,
        "won": player.won,
        "boss_beaten": player.boss_beaten,
    }
    temp_file = SAVE_FILE + ".tmp"
    with open(temp_file, "w") as file:
        json.dump(data, file)
    os.replace(temp_file, SAVE_FILE)


def load_game(player):
    try:
        with open(SAVE_FILE) as file:
            data = json.load(file)
        money = int(data["money"])
        owned = {a for a in data.get("owned_areas", []) if a in AREAS}
        owned.add("pond")
        area = data.get("area", player.area)
        if area not in owned:
            area = player.area
        upgrades = {}
        saved_upgrades = data.get("upgrades", {})
        for key, info in UPGRADES.items():
            level = int(saved_upgrades.get(key, 0))
            upgrades[key] = max(0, min(level, info["max"]))
        won = bool(data.get("won", False))
        boss_beaten = bool(data.get("boss_beaten", False))
    except FileNotFoundError:
        return
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"Could not load save file: {error}")
        return
    player.money = money
    player.area = area
    player.owned_areas = owned
    player.upgrades = upgrades
    player.won = won
    player.boss_beaten = boss_beaten