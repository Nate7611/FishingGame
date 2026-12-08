import random
import pygame
from popups import DEEP_WATER, DIRECTIONS, KEY_DIRECTIONS, POPUP_TYPES, WATER
from sound import load_sounds, play_random

TIME_LIMIT = 30

POPUP_CHANCE = 1 / 200
POPUP_COOLDOWN = 1.5

CENTER_X = 400
CENTER_Y = 300
BAR_WIDTH = 300
BAR_HEIGHT = 18
ROPE = "#E8C27A"

# distance right of center, size, opacity 0-255
SLOTS = [(0, 100, 255), (95, 70, 180), (170, 55, 120), (230, 40, 70)]


class Minigame:
    def __init__(self):
        self.images = {}
        for direction in DIRECTIONS:
            path = f"assets/arrow_{direction}.png"
            self.images[direction] = pygame.image.load(path).convert_alpha()
        self.fish_image = pygame.image.load("assets/progress_fish.png").convert_alpha()
        self.bobber_image = pygame.image.load("assets/bobber.png").convert_alpha()
        self.hit_sounds = load_sounds("assets/audio/hit")
        self.miss_sounds = load_sounds("assets/audio/miss")
        for sound in self.hit_sounds + self.miss_sounds:
            sound.set_volume(0.2)
        self.inputs = []
        self.popups = []
        self.time_left = 0
        self.correct_count = 0
        self.popup_cooldown = 0
        self.on_popup_beaten = None
        self.time_limit = TIME_LIMIT
        self.popup_chance = POPUP_CHANCE

    def start(self, length, time_limit=TIME_LIMIT, popup_chance=POPUP_CHANCE):
        self.inputs = random.choices(DIRECTIONS, k=length)
        self.popups = []
        self.time_limit = time_limit
        self.popup_chance = popup_chance
        self.time_left = time_limit
        self.correct_count = 0
        self.popup_cooldown = 0

    @property
    def finished(self):
        return len(self.inputs) == 0

    @property
    def failed(self):
        return not self.finished and self.time_left <= 0

    def update(self, dt):
        self.time_left -= dt
        self.popup_cooldown -= dt
        if self.finished or self.failed:
            return
        if self.popup_cooldown <= 0 and random.random() < self.popup_chance:
            self.spawn_popup()
        if self.popups:
            self.popups[-1].update(dt)
            self.remove_finished_popup()

    def spawn_popup(self):
        if self.popups:
            self.popups[-1].on_covered()
        self.popup_cooldown = POPUP_COOLDOWN
        shift = len(self.popups) % 5 * 8
        popup_type = random.choice(POPUP_TYPES)
        self.popups.append(popup_type((CENTER_X + shift, CENTER_Y - shift)))

    def remove_finished_popup(self):
        if self.popups and self.popups[-1].done:
            popup = self.popups.pop()
            if self.on_popup_beaten:
                self.on_popup_beaten(popup.VOICE)

    def handle_event(self, event):
        if self.finished or self.failed:
            return
        
        if self.popups:
            result = self.popups[-1].handle_event(event)
            if result == "hit":
                play_random(self.hit_sounds)
            elif result == "miss":
                play_random(self.miss_sounds)
            self.remove_finished_popup()
        elif event.type == pygame.KEYDOWN and event.key in KEY_DIRECTIONS:
            self.handle_input(KEY_DIRECTIONS[event.key])

    def handle_input(self, direction):
        correct = self.inputs.pop(0)
        if direction == correct:
            self.correct_count += 1
            play_random(self.hit_sounds)
        else:
            self.inputs.extend(random.choices(DIRECTIONS, k=3))
            play_random(self.miss_sounds)

    def draw(self, surface):
        if self.finished:
            return

        for direction, (offset, size, opacity) in zip(self.inputs, SLOTS):
            image = pygame.transform.smoothscale(self.images[direction], (size, size))
            image.set_alpha(opacity)
            rect = image.get_rect(center=(CENTER_X + offset, CENTER_Y))
            surface.blit(image, rect)

        progress = self.correct_count / (self.correct_count + len(self.inputs))
        self.draw_bar(surface, CENTER_Y - 95, progress, WATER, self.fish_image)

        time = max(self.time_left, 0) / self.time_limit
        self.draw_bar(surface, CENTER_Y + 85, time, ROPE, self.bobber_image)

        self.draw_popups(surface)

    def draw_popups(self, surface):
        visible = self.popups[-5:]
        for popup in visible:
            popup.draw_panel(surface)
        if visible:
            visible[-1].draw_content(surface)

    def draw_bar(self, surface, center_y, amount, color, icon):
        bar = pygame.Rect(0, 0, BAR_WIDTH, BAR_HEIGHT)
        bar.center = (CENTER_X, center_y)
        fill_width = int(BAR_WIDTH * amount)

        pygame.draw.rect(surface, DEEP_WATER, bar)
        pygame.draw.rect(surface, color, (bar.x, bar.y, fill_width, bar.height))
        surface.blit(icon, icon.get_rect(center=(bar.x + fill_width, center_y)))