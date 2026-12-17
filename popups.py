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


class FishBoxingPopup(Popup):
    SIZE = (340, 280)
    VOICE = "boxing"
    HITS_NEEDED = 4
    GUARD_TIME = (0.6, 1.1)
    GRACE = 0.4

    def __init__(self, center):
        super().__init__(center)
        self.health = self.HITS_NEEDED
        self.open_side = random.choice(["left", "right"])
        self.guard_timer = random.uniform(*self.GUARD_TIME)
        self.grace = self.GRACE
        self.flash = 0
        self.time = 0

    def on_covered(self):
        self.grace = self.GRACE

    def update(self, dt):
        self.time += dt
        self.grace = max(0, self.grace - dt)
        self.flash = max(0, self.flash - dt)
        self.guard_timer -= dt
        if self.guard_timer <= 0:
            self.open_side = random.choice(["left", "right"])
            self.guard_timer = random.uniform(*self.GUARD_TIME)

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN or self.grace > 0 or self.done:
            return None
        side = KEY_DIRECTIONS.get(event.key)
        if side not in ("left", "right"):
            return None
        if side == self.open_side:
            self.health -= 1
            self.done = self.health <= 0
            self.flash = 0.15
            self.open_side = "right" if side == "left" else "left"
            self.guard_timer = random.uniform(*self.GUARD_TIME)
            return "hit"
        self.health = min(self.HITS_NEEDED, self.health + 1)
        return "miss"

    def draw_content(self, surface):
        r = self.rect
        self.draw_text(surface, get_font(34), "FISH FIGHT!", r.top + 28)
        self.draw_text(surface, get_font(23), "Punch the open side (left / right)", r.top + 56)

        bar = pygame.Rect(0, 0, 220, 14)
        bar.center = (r.centerx, r.top + 82)
        pygame.draw.rect(surface, "#5A1F1F", bar)
        width = bar.width * self.health // self.HITS_NEEDED
        pygame.draw.rect(surface, "#E5484D", (bar.x, bar.y, width, bar.height))

        x, y = r.centerx, r.top + 185 + round(math.sin(self.time * 5) * 6)
        body = "white" if self.flash else "#F4A259"
        pygame.draw.polygon(surface, body, [(x, y + 45), (x - 38, y + 85), (x + 38, y + 85)])
        pygame.draw.ellipse(surface, body, (x - 65, y - 75, 130, 140))
        for side in (-1, 1):
            eye = (x + side * 25, y - 32)
            pygame.draw.circle(surface, "white", eye, 17)
            pygame.draw.circle(surface, "black", eye, 7)
            pygame.draw.line(surface, "black", (x + side * 8, y - 62), (x + side * 43, y - 50), 5)
        pygame.draw.ellipse(surface, "#8C2F1B", (x - 24, y + 10, 48, 22))

        for name, side in (("left", -1), ("right", 1)):
            is_open = name == self.open_side
            glove = (x + side * (120 if is_open else 78), y + (50 if is_open else -20))
            pygame.draw.circle(surface, "#C1121F", glove, 36)
            pygame.draw.circle(surface, "#780000", glove, 36, 4)


class BystanderPopup(Popup):
    SIZE = (380, 290)
    VOICE = "bystander"
    ROUNDS = 1
    MAX_ROUNDS = 3
    QUESTIONS = [
        "So... catching anything?",
        "You using worms? I'd use worms.",
        "My cousin caught one THIS big.",
        "You know you're holding that wrong?",
        "Is fishing, like, your job?",
        "Do the fish know you're here?",
        "Mind if I watch? I'll just watch.",
        "Have you tried catching more fish?",
    ]
    BRUSH_OFFS = ["Uh huh.", "Mhm.", "Cool.", "Yep.", "Sure."]
    ENGAGING = [
        "Tell me more!", "What do you think?", "Funny story...",
        "Oh really? How?", "Pull up a chair!", "Great question!",
        "And then what?", "What's your name?",
    ]

    def __init__(self, center):
        super().__init__(center)
        self.rounds_left = self.ROUNDS
        self.question = None
        self.next_question()

    def next_question(self):
        self.question = random.choice([q for q in self.QUESTIONS if q != self.question])
        self.correct = random.randrange(3)
        self.replies = random.sample(self.ENGAGING, 2)
        self.replies.insert(self.correct, random.choice(self.BRUSH_OFFS))
        self.buttons = [
            pygame.Rect(self.rect.left + 40, self.rect.top + 150 + i * 44, 300, 36)
            for i in range(3)
        ]

    def handle_event(self, event):
        if not left_click(event) or self.done:
            return None
        for i, button in enumerate(self.buttons):
            if button.collidepoint(event.pos):
                if i == self.correct:
                    self.rounds_left -= 1
                    result = "hit"
                else:
                    self.rounds_left = min(self.MAX_ROUNDS, self.rounds_left + 1)
                    result = "miss"
                self.done = self.rounds_left <= 0
                if not self.done:
                    self.next_question()
                return result
        return None

    def draw_content(self, surface):
        r = self.rect
        self.draw_text(surface, get_font(30), "Don't encourage him.", r.top + 24)

        head = (r.left + 45, r.top + 80)
        pygame.draw.circle(surface, "#F2C9A0", head, 28)
        for dx in (-10, 10):
            pygame.draw.circle(surface, "black", (head[0] + dx, head[1] - 7), 4)
        pygame.draw.ellipse(surface, "#8C2F1B", (head[0] - 13, head[1] + 6, 26, 15))

        bubble = pygame.Rect(r.left + 85, r.top + 50, 285, 60)
        pygame.draw.rect(surface, "white", bubble, border_radius=14)
        text = get_font(21).render(self.question, True, "black")
        surface.blit(text, text.get_rect(center=bubble.center))
        self.draw_text(surface, get_font(22), f"{self.rounds_left} to go", r.top + 130)

        for button, reply in zip(self.buttons, self.replies):
            pygame.draw.rect(surface, WATER, button, border_radius=8)
            label = get_font(26).render(reply, True, DEEP_WATER)
            surface.blit(label, label.get_rect(center=button.center))


POPUP_TYPES = [PhonePopup, BaitPopup, SeagullPopup, FishBoxingPopup, BystanderPopup]
