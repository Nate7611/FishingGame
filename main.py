import pygame, random, button

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Fishing Game")
clock = pygame.time.Clock()

fish = {
    "crappie": {"value": 5},
    "bass": {"value": 10}
}

areas = {
    "pond": {"fish": {"crappie": 99, "bass": 1}, "bg_color": "#1E64A0"}
}

player = {
    "money": 0,
    "currentArea": "pond",
    "line_cast": False,
    "fish_hooked": False,
}

cast_btn_img = pygame.image.load('assets/cast_btn.jpg').convert_alpha()
cast_btn = button.Button(100, 100, cast_btn_img, 1)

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

    screen.fill(areas[player["currentArea"]]["bg_color"])

    if not player["line_cast"]:
        if cast_btn.draw(screen):
            player["line_cast"] = True
            print("Casted")

    if player["line_cast"] and not player["fish_hooked"]:
        if random.randint(1, 1000) == 1:
            hooked_fish = choose_fish()
            player["money"] += fish[hooked_fish]["value"]
            player["line_cast"] = False
            
            print(player["money"])
    
    pygame.display.flip()

pygame.quit()