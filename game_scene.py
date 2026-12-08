import random
import pygame
from button import Button
from data import AREAS
from minigame import Minigame
from player import Player
from scene import Scene

KEY_DIRECTIONS = {
    pygame.K_UP: "up",
    pygame.K_w: "up",
    pygame.K_DOWN: "down",
    pygame.K_s: "down",
    pygame.K_LEFT: "left",
    pygame.K_a: "left",
    pygame.K_RIGHT: "right",
    pygame.K_d: "right",
}


class GameScene(Scene):
    def __init__(self, manager, font):
        super().__init__(manager)
        self.player = Player()
        self.minigame = Minigame(font)
        cast_btn_img = pygame.image.load("assets/cast_btn.png").convert_alpha()
        self.cast_btn = Button(100, 100, cast_btn_img, 1)
        menu_img = pygame.image.load("assets/menu_btn.png").convert_alpha()
        self.menu_btn = Button(710, 50, menu_img, 1, center=True)

    def on_enter(self):
        self.cast_btn.wait_for_release()
        self.menu_btn.wait_for_release()

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.manager.switch("menu")
            return
        direction = KEY_DIRECTIONS.get(event.key)
        if direction and self.player.fish_hooked:
            self.minigame.handle_input(direction)

    def update(self, dt):
        player = self.player
        if player.line_cast and not player.fish_hooked:
            if random.randint(1, 100) == 1:
                player.hook_fish()
                print(player.hooked_fish)
                self.minigame.start(5)

        if player.fish_hooked and self.minigame.finished:
            player.sell_fish()
            print(player.money)

    def draw(self, surface):
        surface.fill(AREAS[self.player.area]["bg_color"])

        if not self.player.line_cast:
            if self.cast_btn.draw(surface):
                self.player.line_cast = True

        if self.player.fish_hooked:
            self.minigame.draw(surface)

        if self.menu_btn.draw(surface):
            self.manager.switch("menu")