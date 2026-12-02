import pygame, random

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Fishing Game")
clock = pygame.time.Clock()

fish = {
    "crappie": {"value": 5},
    "bass": {"value": 10}
}

areas = {
    "pond": {"fish": {"crappie": 99, "bass": 1}}
}

player = {
    "money": 0,
    "currentArea": "pond",
    "cast": True,
    "bite": False,
}

def choose_fish():
    fish = list(areas[player["currentArea"]]["fish"].keys())
    weights = list(areas[player["currentArea"]]["fish"].values())
    
    return random.choices(fish, weights=weights, k=1)[0]

running = True
while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if player["cast"] and not player["bite"]:
        if random.randint(1, 60) == 1:
            hooked_fish = choose_fish()
            player["money"] += fish[hooked_fish]["value"]
            
            print(player["money"])
        
    screen.fill((30, 100, 160))
    pygame.display.flip()

pygame.quit()