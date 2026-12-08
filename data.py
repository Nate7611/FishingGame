FISH = {
    "crappie": {"value": 5},
    "bass": {"value": 10},
    "trout": {"value": 20},
    "catfish": {"value": 35},
    "salmon": {"value": 60},
    "tuna": {"value": 120},
    "shark": {"value": 300},
}

AREAS = {
    "pond": {"cost": 0, "bg_color": "#25712F",
             "fish": {"crappie": 80, "bass": 20}},
    "lake": {"cost": 150, "bg_color": "#1F6F6B",
             "fish": {"crappie": 45, "bass": 35, "trout": 20}},
    "river": {"cost": 600, "bg_color": "#3A6B8C",
              "fish": {"bass": 35, "trout": 40, "catfish": 20, "salmon": 5}},
    "ocean": {"cost": 2000, "bg_color": "#16406B",
              "fish": {"salmon": 50, "tuna": 35, "shark": 15}},
}

UPGRADES = {
    "rod": {"name": "Better Rod", "desc": "+25% bite chance",
            "max": 5, "base_cost": 50, "growth": 1.8},
    "line": {"name": "Strong Line", "desc": "+5 sec reel time",
             "max": 5, "base_cost": 40, "growth": 1.6},
    "reel": {"name": "Light Reel", "desc": "-1 arrow to hit",
             "max": 2, "base_cost": 150, "growth": 3},
    "bait": {"name": "Lucky Bait", "desc": "+50% rare fish odds",
             "max": 5, "base_cost": 100, "growth": 1.8},
    "market": {"name": "Fish Market Deal", "desc": "+10% fish value",
               "max": 10, "base_cost": 75, "growth": 1.7},
    "quiet": {"name": "Quiet Spot", "desc": "-15% popups",
              "max": 5, "base_cost": 80, "growth": 1.7},
}