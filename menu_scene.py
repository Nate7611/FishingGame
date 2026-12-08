import pygame
from button import Button
from scene import Scene

PINK = (255, 170, 200)


def text_button(font, text, center_y):
    image = pygame.Surface((220, 70))
    image.fill("black")
    label = font.render(text, True, PINK)
    image.blit(label, label.get_rect(center=image.get_rect().center))
    return Button(400 - 110, center_y - 35, image, 1)


class MenuScene(Scene):
    def __init__(self, manager):
        super().__init__(manager)
        self.title_font = pygame.font.Font(None, 96)
        button_font = pygame.font.Font(None, 48)
        self.play_btn = text_button(button_font, "Play", 300)
        self.quit_btn = text_button(button_font, "Quit", 400)

    def on_enter(self):
        self.play_btn.wait_for_release()
        self.quit_btn.wait_for_release()

    def draw(self, surface):
        surface.fill("#1E64A0")
        title = self.title_font.render("Fishing Game", True, "white")
        surface.blit(title, title.get_rect(center=(400, 150)))

        if self.play_btn.draw(surface):
            self.manager.switch("game")
        if self.quit_btn.draw(surface):
            self.manager.quit()
