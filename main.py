import pygame, random
from button import Button
from data import AREAS
from player import Player
from minigame import Minigame

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Fishing Game")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)

player = Player()
minigame = Minigame(font)

cast_btn_img = pygame.image.load("assets/cast_btn.jpg").convert()
cast_btn = Button(100, 100, cast_btn_img, 1)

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

running = True
while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            direction = KEY_DIRECTIONS.get(event.key)
            if direction and player.fish_hooked:
                minigame.handle_input(direction)

    if player.line_cast and not player.fish_hooked:
        if random.randint(1, 100) == 1:
            player.hook_fish()
            minigame.start(5)

    if player.fish_hooked and minigame.finished:
        player.sell_fish()
        print(player.money)

    screen.fill(AREAS[player.area]["bg_color"])

    if not player.line_cast:
        if cast_btn.draw(screen):
            player.line_cast = True

    if player.fish_hooked:
        minigame.draw(screen)

    pygame.display.flip()

pygame.quit()