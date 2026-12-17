import os
import random
import pygame
from boss import BossMinigame
from button import Button
from data import AREAS
from fisherman import Fisherman
from minigame import POPUP_CHANCE, TIME_LIMIT, Minigame
from player import Player
from save import load_game, save_game
from scene import Scene


WIN_MONEY = 100000
CATCH_DURATION = 2.5
CATCH_FADE = 1.0
POND_POS = (520, 590)
BUILDING_POS = (30, 30)
BUILDING_SCALE = 0.6
TREE_SCALE = 0.5
TREE_POSITIONS = [
    (500, 170), (740, 220), (765, 430), (70, 480),
    (300, 320), (430, 400),
]


class GameScene(Scene):
    def __init__(self, manager):
        super().__init__(manager)
        self.player = Player()
        load_game(self.player)
        self.normal_minigame = Minigame()
        self.boss_minigame = BossMinigame()
        self.minigame = self.normal_minigame
        money_img = pygame.image.load("assets/money.png").convert_alpha()
        width = round(money_img.get_width() * 48 / money_img.get_height())
        self.money_img = pygame.transform.scale(money_img, (width, 48))
        self.font = pygame.font.Font(None, 48)
        self.fisherman = Fisherman(200, 600)
        for minigame in (self.normal_minigame, self.boss_minigame):
            minigame.on_popup_beaten = self.fisherman.say_popup_line
        cast_btn_img = pygame.image.load("assets/cast_btn.png").convert_alpha()
        self.cast_btn = Button(100, 100, cast_btn_img, 1)
        menu_img = pygame.image.load("assets/menu_btn.png").convert_alpha()
        self.menu_btn = Button(710, 50, menu_img, 1, center=True)
        self.big_font = pygame.font.Font(None, 96)
        self.catch_lines = ()
        self.catch_time = 0
        self.win_screen = False
        self.area_images = {}
        for name in AREAS:
            path = f"assets/{name}.png"
            if os.path.exists(path):
                self.area_images[name] = pygame.image.load(path).convert_alpha()
        building_path = "assets/fishing_building.png"
        self.building_image = None
        if os.path.exists(building_path):
            building = pygame.image.load(building_path).convert_alpha()
            size = (round(building.get_width() * BUILDING_SCALE),
                    round(building.get_height() * BUILDING_SCALE))
            self.building_image = pygame.transform.scale(building, size)
        tree_path = "assets/tree.png"
        self.tree_image = None
        if os.path.exists(tree_path):
            tree = pygame.image.load(tree_path).convert_alpha()
            size = (round(tree.get_width() * TREE_SCALE),
                    round(tree.get_height() * TREE_SCALE))
            self.tree_image = pygame.transform.scale(tree, size)
        self.shop_font = pygame.font.Font(None, 36)
        self.shop_rect = pygame.Rect(0, 0, 130, 40)
        self.shop_rect.center = (570, 50)

    def on_exit(self):
        self.fisherman.channel.pause()

    def on_enter(self):
        self.fisherman.channel.unpause()
        self.cast_btn.wait_for_release()
        self.menu_btn.wait_for_release()

    def dismiss_win(self):
        self.win_screen = False
        self.player.won = True
        save_game(self.player)
        for button in (self.cast_btn, self.menu_btn):
            button.wait_for_release()

    def handle_event(self, event):
        if self.win_screen:
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                self.dismiss_win()
            return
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
        if self.win_screen:
            return
        self.fisherman.update(dt)
        self.catch_time = max(0, self.catch_time - dt)

        if not player.won and player.boss_beaten and player.money >= WIN_MONEY:
            self.win_screen = True
            return

        if player.line_cast and not player.fish_hooked and random.random() < player.bite_chance:
            player.hook_fish()
            popup_chance = POPUP_CHANCE * player.popup_multiplier
            final_catch = (not player.won and not player.boss_beaten
                           and player.money + player.fish_value >= WIN_MONEY)
            if final_catch:
                self.minigame = self.boss_minigame
                boss_popup_chance = POPUP_CHANCE * player.boss_popup_multiplier
                self.minigame.start(player.level("reel"), player.time_bonus, boss_popup_chance)
            else:
                self.minigame = self.normal_minigame
                self.minigame.start(
                    player.reel_length, TIME_LIMIT + player.time_bonus, popup_chance
                )
            self.fisherman.say_random_line("hook")

        if not player.fish_hooked:
            return

        self.minigame.update(dt)
        if self.minigame.finished:
            fish = player.hooked_fish
            before = player.money
            player.sell_fish()
            if self.minigame is self.boss_minigame:
                player.boss_beaten = True
                fish = "the Leviathan"
            self.catch_lines = (f"Caught {fish.title()}!", f"+${player.money - before}")
            self.catch_time = CATCH_DURATION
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

    def draw_catch(self, surface):
        if self.catch_time <= 0:
            return
        alpha = int(255 * min(1, self.catch_time / CATCH_FADE))
        drift = (1 - self.catch_time / CATCH_DURATION) * 30
        for i, line in enumerate(self.catch_lines):
            text = self.font.render(line, True, "#FFD700" if i else "white")
            text.set_alpha(alpha)
            surface.blit(text, text.get_rect(center=(400, 130 - drift + i * 36)))

    def draw_win(self, surface):
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        surface.blit(overlay, (0, 0))
        lines = [
            (self.big_font, "YOU WIN!", "#FFD700", 240),
            (self.font, f"You earned ${WIN_MONEY:,}", "white", 320),
            (self.font, "Click or press any key to keep fishing", "gray", 380),
        ]
        for font, words, color, y in lines:
            text = font.render(words, True, color)
            surface.blit(text, text.get_rect(center=(400, y)))

    def draw(self, surface):
        surface.fill(AREAS[self.player.area]["bg_color"])
        if self.tree_image:
            for position in sorted(TREE_POSITIONS, key=lambda p: p[1]):
                surface.blit(self.tree_image, self.tree_image.get_rect(midbottom=position))
        if self.building_image:
            surface.blit(self.building_image, BUILDING_POS)
        image = self.area_images.get(self.player.area)
        if image:
            surface.blit(image, image.get_rect(midbottom=POND_POS))
        self.fisherman.draw(surface)
        self.draw_money(surface)

        if self.win_screen:
            self.draw_win(surface)
            return

        if not self.player.line_cast and self.cast_btn.draw(surface):
            self.player.line_cast = True

        if self.player.fish_hooked:
            self.minigame.draw(surface)

        color = "gray" if self.player.fish_hooked else "white"
        label = self.shop_font.render("Shop (S)", True, color)
        surface.blit(label, label.get_rect(center=self.shop_rect.center))

        self.draw_catch(surface)

        if self.menu_btn.draw(surface):
            self.manager.switch("menu")
