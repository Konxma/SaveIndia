import pygame
import sys
from src.settings import WIDTH, HEIGHT
from src.game import Game

if __name__ == "__main__":
  pygame.init()
  pygame.mixer.init()

  screen = pygame.display.set_mode((WIDTH, HEIGHT))
  pygame.display.set_caption("Чистий Світ")


  game = Game(screen)
  try:
    game.run()
  except KeyboardInterrupt:
    pass

  pygame.quit()
  sys.exit(0)