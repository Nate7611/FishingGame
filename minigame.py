import random
import pygame

DIRECTIONS = ["up", "down", "left", "right"]

class Minigame:
    def __init__(self, font, rect=(50, 50, 150, 100)):
        self.font = font
        self.rect = pygame.Rect(rect)
        self.inputs = []

    def start(self, length):
        self.inputs = random.choices(DIRECTIONS, k=length)

    @property
    def finished(self):
        return len(self.inputs) == 0

    @property
    def failed(self):
        pass

    def handle_input(self, direction):
        if self.finished or self.failed:
            return
        correct = self.inputs.pop(0)
        if direction != correct:
            self.inputs.extend(random.choices(DIRECTIONS, k=2))

    def draw(self, surface):
        if self.finished:
            return
        pygame.draw.rect(surface, (255, 0, 0), self.rect)
        label = f"{self.inputs[0]} {len(self.inputs)}"
        text = self.font.render(label, True, "white")
        surface.blit(text, text.get_rect(center=self.rect.center))