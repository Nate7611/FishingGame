import math
import pygame
from popups import POPUP_TYPES
from sound import load_sounds, play_random

class Fisherman:
    def __init__(self, x, y):
        self.image = pygame.image.load("assets/fisher.png").convert_alpha()
        self.image = pygame.transform.flip(self.image, True, False)
        self.x = x
        self.y = y
        self.sounds = {
            "hook": load_sounds("assets/audio/hook"),
            "catch": load_sounds("assets/audio/catch"),
            "lose": load_sounds("assets/audio/lose"),
        }
        for popup_type in POPUP_TYPES:
            folder = f"assets/audio/popup_{popup_type.VOICE}"
            self.sounds[f"popup_{popup_type.VOICE}"] = load_sounds(folder)
        pygame.mixer.set_reserved(1)
        self.channel = pygame.mixer.Channel(0)
        self.time = 0

    def say_random_line(self, scenario):
        play_random(self.sounds[scenario], self.channel)

    def say_popup_line(self, voice):
        self.say_random_line(f"popup_{voice}")

    def update(self, dt):
        self.time += dt

    def draw(self, surface):
        width, height = self.image.get_size()

        if self.channel.get_busy():
            squish = abs(math.sin(self.time * 15)) * 0.08
            width = int(width * (1 + squish))
            height = int(height * (1 - squish))

        image = pygame.transform.scale(self.image, (width, height))
        rect = image.get_rect(midbottom=(self.x, self.y))
        surface.blit(image, rect)