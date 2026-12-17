import random
from minigame import CENTER_X, CENTER_Y, Minigame
from popups import DIRECTIONS, FishBoxingPopup, get_font

PHASES = [
    ("THE LEVIATHAN", 24, 35, 5),
    ("THE LEVIATHAN IS ANGRY", 30, 40, 7),
    ("THE LEVIATHAN IS FURIOUS", 36, 45, 9),
]
MIN_PHASE_ARROWS = 10


class BossBoxingPopup(FishBoxingPopup):
    def __init__(self, center, hits, guard_time):
        self.HITS_NEEDED = hits
        self.GUARD_TIME = guard_time
        super().__init__(center)


class BossMinigame(Minigame):
    def __init__(self):
        super().__init__()
        self.phase = len(PHASES)
        self.boxing = None

    def start(self, reel_level, time_bonus, popup_chance):
        self.reel_level = reel_level
        self.time_bonus = time_bonus
        self.phase = 0
        super().start(0, popup_chance=popup_chance)
        self.start_phase()

    def start_phase(self):
        _, arrows, seconds, _ = PHASES[self.phase]
        length = max(MIN_PHASE_ARROWS, arrows - self.reel_level)
        self.inputs = random.choices(DIRECTIONS, k=length)
        self.correct_count = 0
        self.popups = []
        self.boxing = None
        self.time_limit = self.time_left = seconds + self.time_bonus

    @property
    def finished(self):
        return self.phase >= len(PHASES)

    def update(self, dt):
        if self.boxing:
            self.time_left -= dt
            if not self.failed:
                self.boxing.update(dt)
            return
        super().update(dt)
        self.check_arrows_done()

    def check_arrows_done(self):
        if self.finished or self.failed or self.inputs or self.boxing:
            return
        guard = [(0.6, 1.1), (0.5, 0.9), (0.4, 0.75)][self.phase]
        self.boxing = BossBoxingPopup((CENTER_X, CENTER_Y), PHASES[self.phase][3], guard)
        self.popups = [self.boxing]

    def remove_finished_popup(self):
        if self.boxing and self.boxing.done:
            if self.on_popup_beaten:
                self.on_popup_beaten(self.boxing.VOICE)
            self.phase += 1
            if self.finished:
                self.popups = []
                self.boxing = None
            else:
                self.start_phase()
        else:
            super().remove_finished_popup()

    def handle_event(self, event):
        super().handle_event(event)
        self.check_arrows_done()

    def draw(self, surface):
        if self.finished:
            return
        if self.inputs:
            super().draw(surface)
        else:
            time = max(self.time_left, 0) / self.time_limit
            self.draw_popups(surface)
            self.draw_bar(surface, CENTER_Y + 175, time, "#E8C27A", self.bobber_image)
        words = f"{PHASES[self.phase][0]}  ({self.phase + 1}/{len(PHASES)})"
        text = get_font(42).render(words, True, "#FF5A5F")
        surface.blit(text, text.get_rect(center=(CENTER_X, 115)))
