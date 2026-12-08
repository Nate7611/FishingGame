import pygame


class Button:
    def __init__(self, x, y, image, scale, center=False):
        size = (int(image.get_width() * scale), int(image.get_height() * scale))
        self.image = pygame.transform.scale(image, size)
        self.rect = self.image.get_rect()
        if center:
            self.rect.center = (x, y)
        else:
            self.rect.topleft = (x, y)
        self.clicked = False

    def draw(self, surface):
        action = False
        pressed = pygame.mouse.get_pressed()[0]

        if pressed and not self.clicked and self.rect.collidepoint(pygame.mouse.get_pos()):
            self.clicked = True
            action = True
        if not pressed:
            self.clicked = False

        surface.blit(self.image, self.rect)
        return action

    def wait_for_release(self):
        self.clicked = True