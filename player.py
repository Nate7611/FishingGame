import random
from data import FISH, AREAS

class Player:
    def __init__(self):
        self.money = 0
        self.area = "pond"
        self.line_cast = False
        self.hooked_fish = None

    @property
    def fish_hooked(self):
        return self.hooked_fish is not None

    def hook_fish(self):
        fish = AREAS[self.area]["fish"]
        self.hooked_fish = random.choices(list(fish), weights=list(fish.values()), k=1)[0]

    def sell_fish(self):
        self.money += FISH[self.hooked_fish]["value"]
        self.hooked_fish = None
        self.line_cast = False

    def lose_fish(self):
        self.hooked_fish = None
        self.line_cast = False