import random
import pygame
from button import Button
from data import AREAS
from fisherman import Fisherman
from minigame import Minigame
from player import Player
from save import load_game, save_game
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
    def __init__(self, manager):
        super().__init__(manager)
        self.player = Player()
        load_game(self.player)
        self.minigame = Minigame()
        money_img = pygame.image.load("assets/money.png").convert_alpha()
        width = round(money_img.get_width() * 48 / money_img.get_height())
        self.money_img = pygame.transform.scale(money_img, (width, 48))
        self.font = pygame.font.Font(None, 48)
        self.fisherman = Fisherman(200, 600)
        cast_btn_img = pygame.image.load("assets/cast_btn.png").convert_alpha()
        self.cast_btn = Button(100, 100, cast_btn_img, 1)
        menu_img = pygame.image.load("assets/menu_btn.png").convert_alpha()
        self.menu_btn = Button(710, 50, menu_img, 1, center=True)

    def on_exit(self):
        self.fisherman.channel.pause()

    def on_enter(self):
        self.fisherman.channel.unpause()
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
        self.fisherman.update(dt)
        player = self.player
        if player.line_cast and not player.fish_hooked:
            if random.randint(1, 100) == 1:
                player.hook_fish()
                print(player.hooked_fish)
                self.minigame.start(5)
                self.fisherman.say_random_line("hook")

        if player.fish_hooked:
            self.minigame.update(dt)

        if player.fish_hooked and self.minigame.finished:
            player.sell_fish()
            save_game(player)
            print(player.money)
            self.fisherman.say_random_line("catch")

        if player.fish_hooked and self.minigame.failed:
            player.lose_fish()
            self.fisherman.say_random_line("lose")

    def draw_money(self, surface):
        icon_rect = surface.blit(self.money_img, (20, 20))
        text = self.font.render(str(self.player.money), True, "white")
        position = (icon_rect.right + 10, icon_rect.centery)
        surface.blit(text, text.get_rect(midleft=position))

    def draw(self, surface):
        surface.fill(AREAS[self.player.area]["bg_color"])
        self.fisherman.draw(surface)
        self.draw_money(surface)

        if not self.player.line_cast:
            if self.cast_btn.draw(surface):
                self.player.line_cast = True

        if self.player.fish_hooked:
            self.minigame.draw(surface)

        if self.menu_btn.draw(surface):
            self.manager.switch("menu")