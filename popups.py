import random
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


class Popup:
    SIZE = (220, 90)

    def __init__(self, center):
        self.rect = pygame.Rect((0, 0), self.SIZE)
        self.rect.center = center
        self.done = False

    def handle_event(self, event):
        return None

    def update(self, dt):
        pass

    def draw_panel(self, surface):
        pygame.draw.rect(surface, DEEP_WATER, self.rect)
        pygame.draw.rect(surface, WATER, self.rect, width=3)

    def draw_content(self, surface):
        pass


class PhonePopup(Popup):
    SIZE = (180, 300)
    BUTTON_SIZE = (64, 64)
    CALLERS = ["Wife", "Boss", "Unknown"]

    def __init__(self, center):
        super().__init__(center)
        self.caller = random.choice(self.CALLERS)
        self.small_font = pygame.font.Font(None, 26)
        self.big_font = pygame.font.Font(None, 36)

        phone = pygame.image.load("assets/phone.png").convert_alpha()
        self.phone_image = pygame.transform.scale(phone, self.SIZE)

        decline = pygame.image.load("assets/phone_decline_btn.png").convert_alpha()
        self.button_image = pygame.transform.scale(decline, self.BUTTON_SIZE)
        self.button = self.button_image.get_rect(
            center=(self.rect.centerx, self.rect.bottom - 60)
        )

    def handle_event(self, event):
        left_click = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
        if left_click and self.button.collidepoint(event.pos):
            self.done = True
            return "hit"
        return None

    def draw_panel(self, surface):
        surface.blit(self.phone_image, self.rect)

    def draw_content(self, surface):
        self.draw_text(surface, self.small_font, "Incoming call", self.rect.top + 60)
        self.draw_text(surface, self.big_font, self.caller, self.rect.top + 100)
        surface.blit(self.button_image, self.button)

    def draw_text(self, surface, font, words, center_y):
        text = font.render(words, True, "white")
        surface.blit(text, text.get_rect(center=(self.rect.centerx, center_y)))


POPUP_TYPES = [PhonePopup]
