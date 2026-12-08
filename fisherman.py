import glob
import math
import random
import numpy
import pygame

SKIP = 12
STEP = 512


def load_8bit_sound(path):
    samples = pygame.sndarray.array(pygame.mixer.Sound(path))
    crushed = numpy.repeat(samples[::SKIP], SKIP, axis=0)
    crushed = crushed // STEP * STEP
    return pygame.sndarray.make_sound(crushed)


def load_sounds(folder):
    return [load_8bit_sound(path) for path in glob.glob(folder + "/*.mp3")]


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
        pygame.mixer.set_reserved(1)
        self.channel = pygame.mixer.Channel(0)
        self.time = 0

    def say_random_line(self, scenario):
        if self.sounds[scenario]:
            self.channel.play(random.choice(self.sounds[scenario]))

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