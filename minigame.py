import random
import pygame
from sound import load_sounds, play_random

DIRECTIONS = ["up", "down", "left", "right"]
TIME_LIMIT = 30

CENTER_X = 400
CENTER_Y = 300
BAR_WIDTH = 300
BAR_HEIGHT = 18
DEEP_WATER = "#0D3555"
WATER = "#4FC3F7"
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
        self.time_left = 0
        self.correct_count = 0

    def start(self, length):
        self.inputs = random.choices(DIRECTIONS, k=length)
        self.time_left = TIME_LIMIT
        self.correct_count = 0

    @property
    def finished(self):
        return len(self.inputs) == 0

    @property
    def failed(self):
        return not self.finished and self.time_left <= 0

    def update(self, dt):
        self.time_left -= dt

    def handle_input(self, direction):
        if self.finished or self.failed:
            return
        correct = self.inputs.pop(0)
        if direction == correct:
            self.correct_count += 1
            play_random(self.hit_sounds)
        else:
            self.inputs.extend(random.choices(DIRECTIONS, k=2))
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

        time = max(self.time_left, 0) / TIME_LIMIT
        self.draw_bar(surface, CENTER_Y + 85, time, ROPE, self.bobber_image)

    def draw_bar(self, surface, center_y, amount, color, icon):
        bar = pygame.Rect(0, 0, BAR_WIDTH, BAR_HEIGHT)
        bar.center = (CENTER_X, center_y)
        fill_width = int(BAR_WIDTH * amount)

        pygame.draw.rect(surface, DEEP_WATER, bar)
        pygame.draw.rect(surface, color, (bar.x, bar.y, fill_width, bar.height))
        surface.blit(icon, icon.get_rect(center=(bar.x + fill_width, center_y)))