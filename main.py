import pygame

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Fishing Game")
clock = pygame.time.Clock()

fish = {
    "crappie": {"value": 5},
    "bass": {"value": 10}
}

areas = {
    "pond": {"fish": {"crappie": 70, "bass": 30}}
}

player = {
    "money": 0,
}

running = True
while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((30, 100, 160))
    pygame.display.flip()

pygame.quit()