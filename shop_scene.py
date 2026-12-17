import pygame
from data import AREAS, UPGRADES
from save import save_game
from scene import Scene

ROW_X = 40
ROW_WIDTH = 720
ROW_HEIGHT = 28

RESET_RECT = pygame.Rect(620, 20, 160, 32)
CONFIRM_YES = pygame.Rect(215, 340, 175, 46)
CONFIRM_NO = pygame.Rect(410, 340, 175, 46)


class ShopScene(Scene):
    def __init__(self, manager, player):
        super().__init__(manager)
        self.player = player
        self.font = pygame.font.Font(None, 30)
        self.title_font = pygame.font.Font(None, 48)
        self.message = ""
        self.confirming = False

    def on_enter(self):
        self.message = ""
        self.confirming = False

    def build_rows(self):
        """Returns a list of (rect, text, color, action) for every clickable row."""
        player = self.player
        rows = []

        def add(y, text, color, action):
            rows.append((pygame.Rect(ROW_X, y, ROW_WIDTH, ROW_HEIGHT), text, color, action))

        y = 128
        for name, info in AREAS.items():
            fish = ", ".join(info["fish"])
            if name == player.area:
                add(y, f"{name.title()} - CURRENT ({fish})", "#7CFC7C", ("area", name))
            elif name in player.owned_areas:
                add(y, f"{name.title()} - click to switch ({fish})", "white", ("area", name))
            else:
                color = "white" if player.money >= info["cost"] else "gray"
                add(y, f"{name.title()} - locked, ${info['cost']} ({fish})", color, ("area", name))
            y += 32

        y = 308
        for key, info in UPGRADES.items():
            level = player.level(key)
            cost = player.upgrade_cost(key)
            label = f"{info['name']} Lv {level}/{info['max']} ({info['desc']})"
            if cost is None:
                add(y, f"{label} - MAXED", "#7CFC7C", ("upgrade", key))
            else:
                color = "white" if player.money >= cost else "gray"
                add(y, f"{label} - ${cost}", color, ("upgrade", key))
            y += 32

        add(560, "< Back (Esc)", "white", ("back", None))
        return rows

    def handle_confirm(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.confirming = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if CONFIRM_YES.collidepoint(event.pos):
                self.player.reset()
                save_game(self.player)
                self.confirming = False
                self.message = "Progress reset."
            elif CONFIRM_NO.collidepoint(event.pos):
                self.confirming = False

    def draw_confirm(self, surface):
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 210))
        surface.blit(overlay, (0, 0))
        self.draw_text(surface, self.title_font, "Reset all progress?", "white", center=(400, 230))
        self.draw_text(surface, self.font, "Money, areas, upgrades and your win will be erased.", "gray", center=(400, 280))
        self.draw_text(surface, self.font, "This can't be undone.", "gray", center=(400, 306))
        for rect, words, color in ((CONFIRM_YES, "Reset", "#B42318"), (CONFIRM_NO, "Cancel (Esc)", "#444444")):
            pygame.draw.rect(surface, color, rect, border_radius=8)
            self.draw_text(surface, self.font, words, "white", center=rect.center)

    def handle_event(self, event):
        if self.confirming:
            self.handle_confirm(event)
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.manager.switch("game")
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if RESET_RECT.collidepoint(event.pos):
                self.confirming = True
                return
            for rect, _text, _color, action in self.build_rows():
                if rect.collidepoint(event.pos):
                    self.activate(action)
                    break

    def activate(self, action):
        kind, name = action
        player = self.player
        if kind == "back":
            self.manager.switch("game")
            return
        if kind == "area":
            if name in player.owned_areas:
                self.message = player.switch_area(name)
            else:
                self.message = player.buy_area(name)
        elif kind == "upgrade":
            self.message = player.buy_upgrade(name)
        save_game(player)

    def draw_text(self, surface, font, text, color, **position):
        image = font.render(text, True, color)
        surface.blit(image, image.get_rect(**position))

    def draw(self, surface):
        surface.fill("#202020")
        self.draw_text(surface, self.title_font, "SHOP", "white", midtop=(400, 15))
        self.draw_text(surface, self.font, f"Money: ${self.player.money}", "#FFD700", midtop=(400, 62))
        self.draw_text(surface, self.font, "AREAS", "#8AB4F8", topleft=(ROW_X, 100))
        self.draw_text(surface, self.font, "UPGRADES", "#8AB4F8", topleft=(ROW_X, 280))

        mouse = pygame.mouse.get_pos()
        hovered = RESET_RECT.collidepoint(mouse) and not self.confirming
        color = "#FF5A5F" if hovered else "#A05050"
        pygame.draw.rect(surface, color, RESET_RECT, 2, border_radius=8)
        self.draw_text(surface, self.font, "Reset progress", color, center=RESET_RECT.center)
        for rect, text, color, _action in self.build_rows():
            if rect.collidepoint(mouse) and not self.confirming:
                color = "yellow"
            self.draw_text(surface, self.font, text, color, topleft=rect.topleft)

        self.draw_text(surface, self.font, self.message, "#FFA500", midtop=(400, 525))
        if self.confirming:
            self.draw_confirm(surface)
