import pygame
from button import Button
from scene import Scene


class MenuScene(Scene):
    def __init__(self, manager):
        super().__init__(manager)
        self.title_font = pygame.font.Font(None, 96)
        play_img = pygame.image.load("assets/play_btn.jpg").convert()
        quit_img = pygame.image.load("assets/quit_btn.jpg").convert()
        self.play_btn = Button(400, 300, play_img, 1, center=True)
        self.quit_btn = Button(400, 450, quit_img, 1, center=True)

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