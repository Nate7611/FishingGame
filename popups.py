import math
import random
from functools import lru_cache
import pygame

DIRECTIONS = ["up", "down", "left", "right"]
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

DEEP_WATER = "#0D3555"
WATER = "#4FC3F7"


@lru_cache(maxsize=None)
def get_font(size):
    return pygame.font.Font(None, size)


@lru_cache(maxsize=None)
def load_image(path, size):
    image = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(image, size)


def left_click(event):
    return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1


class Popup:
    SIZE = (220, 90)
    VOICE = None  # voice lines live in assets/audio/popup_<VOICE>/

    def __init__(self, center):
        self.rect = pygame.Rect((0, 0), self.SIZE)
        self.rect.center = center
        self.done = False

    def handle_event(self, event):
        return None

    def update(self, dt):
        pass

    def on_covered(self):
        """Called when another popup spawns on top of this one."""

    def draw_panel(self, surface):
        pygame.draw.rect(surface, DEEP_WATER, self.rect)

    def draw_content(self, surface):
        pass

    def draw_text(self, surface, font, words, center_y):
        text = font.render(words, True, "white")
        surface.blit(text, text.get_rect(center=(self.rect.centerx, center_y)))


class PhonePopup(Popup):
    SIZE = (180, 300)
    VOICE = "phone"
    BUTTON_SIZE = (64, 64)
    CALLERS = ["Wife", "Boss", "Son"]

    def __init__(self, center):
        super().__init__(center)
        self.caller = random.choice(self.CALLERS)
        self.phone_image = load_image("assets/phone.png", self.SIZE)
        self.button_image = load_image("assets/phone_decline_btn.png", self.BUTTON_SIZE)
        self.button = self.button_image.get_rect(
            center=(self.rect.centerx, self.rect.bottom - 60)
        )

    def handle_event(self, event):
        if left_click(event) and self.button.collidepoint(event.pos):
            self.done = True
            return "hit"
        return None

    def draw_panel(self, surface):
        surface.blit(self.phone_image, self.rect)

    def draw_content(self, surface):
        self.draw_text(surface, get_font(26), "Incoming call", self.rect.top + 60)
        self.draw_text(surface, get_font(36), self.caller, self.rect.top + 100)
        surface.blit(self.button_image, self.button)


class BaitPopup(Popup):
    SIZE = (320, 200)
    VOICE = "bait"
    BAIT_SIZE = (40, 40)
    BOX_SIZE = (96, 72)

    def __init__(self, center):
        super().__init__(center)
        self.bait_image = load_image("assets/bait.png", self.BAIT_SIZE)
        self.box_image = load_image("assets/bait_box.png", self.BOX_SIZE)
        self.box = self.box_image.get_rect(
            center=(self.rect.right - 70, self.rect.centery + 25)
        )
        self.bait = self.bait_image.get_rect()
        self.start = (
            self.rect.left + random.randint(40, 100),
            self.rect.top + random.randint(70, self.rect.height - 30),
        )
        self.bait.center = self.start
        self.dragging = False
        self.grab_offset = (0, 0)

    def on_covered(self):
        self.dragging = False
        self.bait.center = self.start

    def handle_event(self, event):
        if left_click(event) and self.bait.collidepoint(event.pos):
            self.dragging = True
            self.grab_offset = (self.bait.x - event.pos[0], self.bait.y - event.pos[1])
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.bait.topleft = (
                event.pos[0] + self.grab_offset[0],
                event.pos[1] + self.grab_offset[1],
            )
            self.bait.clamp_ip(self.rect)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragging:
            self.dragging = False
            if self.box.collidepoint(self.bait.center):
                self.done = True
                return "hit"
            self.bait.center = self.start
            return "miss"
        return None

    def draw_content(self, surface):
        self.draw_text(surface, get_font(30), "Put the bait away!", self.rect.top + 28)
        surface.blit(self.box_image, self.box)
        surface.blit(self.bait_image, self.bait)


class SeagullPopup(Popup):
    SIZE = (320, 170)
    VOICE = "seagull"
    GULL_SIZE = (64, 64)
    SPEED = 170
    SPEED_UP = 50
    HITS_NEEDED = 3

    def __init__(self, center):
        super().__init__(center)
        self.image = load_image("assets/seagull.png", self.GULL_SIZE)
        self.flipped_image = pygame.transform.flip(self.image, True, False)
        self.direction = random.choice([-1, 1])
        self.hits = 0
        self.speed = self.SPEED
        self.time = 0
        self.x = self.rect.right - 40 if self.direction < 0 else self.rect.left + 40
        self.gull = self.image.get_rect()
        self.move(0)

    def move(self, dt):
        self.time += dt
        self.x += self.direction * self.speed * dt
        half = self.GULL_SIZE[0] / 2
        if self.x < self.rect.left + half or self.x > self.rect.right - half:
            self.direction *= -1
            self.x = max(self.rect.left + half, min(self.x, self.rect.right - half))
        y = self.rect.centery + 15 + math.sin(self.time * 6) * 20
        self.gull.center = (self.x, y)

    def update(self, dt):
        self.move(dt)

    def handle_event(self, event):
        if left_click(event) and self.rect.collidepoint(event.pos):
            if self.gull.collidepoint(event.pos):
                self.hits += 1
                self.speed += self.SPEED_UP
                self.direction *= -1
                self.done = self.hits >= self.HITS_NEEDED
                return "hit"
            return "miss"
        return None

    def draw_content(self, surface):
        left = self.HITS_NEEDED - self.hits
        words = f"Seagull! Shoo it! ({left})"
        self.draw_text(surface, get_font(30), words, self.rect.top + 26)
        image = self.flipped_image if self.direction > 0 else self.image
        surface.blit(image, self.gull)


POPUP_TYPES = [PhonePopup, BaitPopup, SeagullPopup]