FISH = {
    "crappie": {"value": 5, "arrows": 7, "popups": 1.0},
    "bass": {"value": 10, "arrows": 9, "popups": 1.6},
    "trout": {"value": 20, "arrows": 12, "popups": 2.4},
    "catfish": {"value": 35, "arrows": 16, "popups": 3.4},
    "salmon": {"value": 60, "arrows": 20, "popups": 4.6},
    "tuna": {"value": 120, "arrows": 25, "popups": 5.6},
    "shark": {"value": 300, "arrows": 32, "popups": 7.2},
}
AREAS = {
    "pond": {"cost": 0, "bg_color": "#25712F", "fish": {"crappie": 80, "bass": 20}},
    "lake": {"cost": 200, "bg_color": "#1F6F6B", "fish": {"crappie": 45, "bass": 35, "trout": 20}},
    "river": {"cost": 900, "bg_color": "#3A6B8C", "fish": {"bass": 35, "trout": 40, "catfish": 20, "salmon": 5}},
    "ocean": {"cost": 3000, "bg_color": "#16406B", "fish": {"salmon": 50, "tuna": 35, "shark": 15}},
}
UPGRADES = {
    "rod": {"name": "Better Rod", "desc": "+25% bite chance", "max": 5, "base_cost": 60, "growth": 1.85},
    "line": {"name": "Strong Line", "desc": "+5 sec reel time", "max": 5, "base_cost": 50, "growth": 1.65},
    "reel": {"name": "Light Reel", "desc": "-2 arrows to hit", "max": 8, "base_cost": 120, "growth": 1.8},
    "bait": {"name": "Lucky Bait", "desc": "+50% rare fish odds", "max": 5, "base_cost": 120, "growth": 1.8},
    "market": {"name": "Fish Market Deal", "desc": "+10% fish value", "max": 10, "base_cost": 80, "growth": 1.62},
    "quiet": {"name": "Quiet Spot", "desc": "-15% popups", "max": 5, "base_cost": 100, "growth": 1.7},
}
