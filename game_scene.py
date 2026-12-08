import random
import pygame
from button import Button
from data import AREAS
from fisherman import Fisherman
from minigame import POPUP_CHANCE, TIME_LIMIT, Minigame
from player import Player
from save import load_game, save_game
from scene import Scene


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
        self.minigame.on_popup_beaten = self.fisherman.say_popup_line
        cast_btn_img = pygame.image.load("assets/cast_btn.png").convert_alpha()
        self.cast_btn = Button(100, 100, cast_btn_img, 1)
        menu_img = pygame.image.load("assets/menu_btn.png").convert_alpha()
        self.menu_btn = Button(710, 50, menu_img, 1, center=True)
        self.shop_font = pygame.font.Font(None, 36)
        self.shop_rect = pygame.Rect(0, 0, 130, 40)
        self.shop_rect.center = (570, 50)

    def on_exit(self):
        self.fisherman.channel.pause()

    def on_enter(self):
        self.fisherman.channel.unpause()
        self.cast_btn.wait_for_release()
        self.menu_btn.wait_for_release()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.manager.switch("menu")
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_s and not self.player.fish_hooked:
            self.manager.switch("shop")
        elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
              and self.shop_rect.collidepoint(event.pos) and not self.player.fish_hooked):
            self.manager.switch("shop")
        elif self.player.fish_hooked:
            self.minigame.handle_event(event)

    def update(self, dt):
        player = self.player
        self.fisherman.update(dt)

        if player.line_cast and not player.fish_hooked and random.random() < player.bite_chance:
            player.hook_fish()
            self.minigame.start(
                player.reel_length,
                TIME_LIMIT + player.time_bonus,
                POPUP_CHANCE * player.popup_multiplier,
            )
            self.fisherman.say_random_line("hook")

        if not player.fish_hooked:
            return

        self.minigame.update(dt)
        if self.minigame.finished:
            player.sell_fish()
            save_game(player)
            self.fisherman.say_random_line("catch")
        elif self.minigame.failed:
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

        if not self.player.line_cast and self.cast_btn.draw(surface):
            self.player.line_cast = True

        if self.player.fish_hooked:
            self.minigame.draw(surface)

        color = "gray" if self.player.fish_hooked else "white"
        label = self.shop_font.render("Shop (S)", True, color)
        surface.blit(label, label.get_rect(center=self.shop_rect.center))

        if self.menu_btn.draw(surface):
            self.manager.switch("menu")