import pygame
from button import Button
from scene import Scene


class MenuScene(Scene):
    def __init__(self, manager):
        super().__init__(manager)
        self.title_img = pygame.image.load("assets/title.png").convert_alpha()
        play_img = pygame.image.load("assets/play_btn.png").convert_alpha()
        quit_img = pygame.image.load("assets/quit_btn.png").convert_alpha()
        self.play_btn = Button(400, 330, play_img, 1, center=True)
        self.quit_btn = Button(400, 480, quit_img, 1, center=True)

    def on_enter(self):
        self.play_btn.wait_for_release()
        self.quit_btn.wait_for_release()

    def draw(self, surface):
        surface.fill("#1E64A0")
        surface.blit(self.title_img, self.title_img.get_rect(center=(400, 120)))

        if self.play_btn.draw(surface):
            self.manager.switch("game")
        if self.quit_btn.draw(surface):
            self.manager.quit()