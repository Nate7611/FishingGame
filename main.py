import pygame, random, button

pygame.init()
font = pygame.font.Font(None, 36)
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Fishing Game")
clock = pygame.time.Clock()

fish = {
    "crappie": {"value": 5},
    "bass": {"value": 10}
}

areas = {
    "pond": {"fish": {"crappie": 80, "bass": 20}, "bg_color": "#1E64A0"}
}

player = {
    "money": 0,
    "currentArea": "pond",
    "hooked_fish": "",
    "line_cast": False,
    "fish_hooked": False,
}

cast_btn_img = pygame.image.load('assets/cast_btn.jpg').convert_alpha()
cast_btn = button.Button(100, 100, cast_btn_img, 1)

minigame_bg = pygame.Rect(50, 50, 150, 100)
minigame_inputs = ["up", "down", "up", "left", "right"]

def choose_fish():
    fish = list(areas[player["currentArea"]]["fish"].keys())
    weights = list(areas[player["currentArea"]]["fish"].values())
    
    return random.choices(fish, weights=weights, k=1)[0]

def draw_minigame():
    if len(minigame_inputs) > 0:
        pygame.draw.rect(screen, (255, 0, 0), minigame_bg)
        text_surf = font.render(minigame_inputs[0] + str(len(minigame_inputs)), True, "white")
        text_rect = text_surf.get_rect(center=minigame_bg.center)
        screen.blit(text_surf, text_rect)
    else:
        player["line_cast"] = False
        player["fish_hooked"] = False
        sell_fish()

def minigame_input(input):
    if input == minigame_inputs[0]:
        del minigame_inputs[0]
    else:
        del minigame_inputs[0]
        generate_rand_inputs(2)

def generate_rand_inputs(num):
    options = ["up", "down", "right", "left"]
    for _ in range(num):
        minigame_inputs.append(random.choice(options))
        
def sell_fish():
    player["money"] += fish[player["hooked_fish"]]["value"]
    player["hooked_fish"] = ""
    print(player["money"])

running = True
while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                minigame_input("up")
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                minigame_input("down")
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                minigame_input("left")
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                minigame_input("right")

    screen.fill(areas[player["currentArea"]]["bg_color"])

    if not player["line_cast"]:
        if cast_btn.draw(screen):
            player["line_cast"] = True
            print("Casted")

    if player["line_cast"] and not player["fish_hooked"]:
        if random.randint(1, 100) == 1:
            player["fish_hooked"] = True
            player["hooked_fish"] = choose_fish()
            generate_rand_inputs(5)
    
    if player["fish_hooked"]:
        draw_minigame()
    
    pygame.display.flip()

pygame.quit()