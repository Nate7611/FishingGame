import glob
import random
import numpy
import pygame

SKIP = 8
STEP = 256


def load_8bit_sound(path):
    samples = pygame.sndarray.array(pygame.mixer.Sound(path))
    crushed = numpy.repeat(samples[::SKIP], SKIP, axis=0)
    crushed = crushed // STEP * STEP
    return pygame.sndarray.make_sound(crushed)


def load_sounds(folder):
    paths = []
    for extension in ["mp3", "wav", "ogg"]:
        paths += glob.glob(f"{folder}/*.{extension}")
    return [load_8bit_sound(path) for path in paths]


def play_random(sounds, channel=None):
    if not sounds:
        return
    sound = random.choice(sounds)
    if channel:
        channel.play(sound)
    else:
        sound.play()


def play_music(folder, volume=0.5):
    songs = glob.glob(f"{folder}/*.*")
    if songs:
        pygame.mixer.music.load(songs[0])
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(-1)