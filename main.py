import pygame
from game_scene import GameScene
from menu_scene import MenuScene
from scene import SceneManager
from sound import play_music
from shop_scene import ShopScene

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Fishing Game")
clock = pygame.time.Clock()
play_music("assets/audio/song")

manager = SceneManager()
manager.add("menu", MenuScene(manager))
game = GameScene(manager)
manager.add("game", game)
manager.add("shop", ShopScene(manager, game.player))
manager.switch("menu")

while manager.running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            manager.quit()
        else:
            manager.current.handle_event(event)

    manager.current.update(dt)
    manager.current.draw(screen)
    pygame.display.flip()

pygame.quit()