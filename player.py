import random
from data import FISH, AREAS, UPGRADES

BASE_BITE_CHANCE = 0.009
MIN_ARROWS = 4
BOSS_POPUPS = 4.0
RARE_WEIGHT = 25


class Player:
    def __init__(self):
        self.money = 0
        self.area = "pond"
        self.owned_areas = {"pond"}
        self.upgrades = {key: 0 for key in UPGRADES}
        self.won = False
        self.boss_beaten = False
        self.line_cast = False
        self.hooked_fish = None

    def reset(self):
        self.__init__()

    @property
    def fish_hooked(self):
        return self.hooked_fish is not None

    def level(self, key):
        return self.upgrades.get(key, 0)

    @property
    def bite_chance(self):
        return BASE_BITE_CHANCE * (1 + 0.25 * self.level("rod"))

    @property
    def time_bonus(self):
        return 5 * self.level("line")

    @property
    def reel_length(self):
        arrows = FISH[self.hooked_fish]["arrows"] - 2 * self.level("reel")
        return max(MIN_ARROWS, arrows)

    @property
    def popup_multiplier(self):
        quiet = max(0.1, 1 - 0.15 * self.level("quiet"))
        return quiet * FISH[self.hooked_fish]["popups"]

    @property
    def boss_popup_multiplier(self):
        return max(0.1, 1 - 0.15 * self.level("quiet")) * BOSS_POPUPS

    @property
    def value_multiplier(self):
        return 1 + 0.1 * self.level("market")

    def hook_fish(self):
        fish = AREAS[self.area]["fish"]
        luck = 1 + 0.5 * self.level("bait")
        weights = [w * luck if w <= RARE_WEIGHT else w for w in fish.values()]
        self.hooked_fish = random.choices(list(fish), weights=weights, k=1)[0]

    @property
    def fish_value(self):
        return max(1, round(FISH[self.hooked_fish]["value"] * self.value_multiplier))

    def sell_fish(self):
        self.money += self.fish_value
        self.hooked_fish = None
        self.line_cast = False

    def lose_fish(self):
        self.hooked_fish = None
        self.line_cast = False

    def upgrade_cost(self, key):
        info = UPGRADES[key]
        level = self.level(key)
        if level >= info["max"]:
            return None
        return int(info["base_cost"] * info["growth"] ** level)

    def buy_upgrade(self, key):
        cost = self.upgrade_cost(key)
        name = UPGRADES[key]["name"]
        if cost is None:
            return f"{name} is already maxed."
        if self.money < cost:
            return f"Not enough money for {name}."
        self.money -= cost
        self.upgrades[key] = self.level(key) + 1
        return f"Bought {name} level {self.upgrades[key]}!"

    def buy_area(self, name):
        cost = AREAS[name]["cost"]
        if name in self.owned_areas:
            return f"You already own the {name}."
        if self.money < cost:
            return f"Not enough money for the {name}."
        self.money -= cost
        self.owned_areas.add(name)
        return f"Unlocked the {name}! Click it again to go there."

    def switch_area(self, name):
        if name not in self.owned_areas:
            return f"The {name} is locked."
        self.area = name
        self.line_cast = False
        return f"Now fishing at the {name}."