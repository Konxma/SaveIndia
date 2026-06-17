import os

# Розміри екрану
WIDTH = 800
HEIGHT = 600
BOSS_WIDTH = 1100
FPS = 60

def get_lanes(width):
  lane_w = width // 3
  return lane_w, [lane_w // 2, width // 2, width - (lane_w // 2)]

LANE_WIDTH, LANES = get_lanes(WIDTH)

# Розміри графіки
PLAYER_SIZE = 150
ITEM_SIZE = 100

# Автоматичні шляхи до папок
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(BASE_DIR, "objekts")   # Твоя папка з картинками
AUDIO_DIR = os.path.join(BASE_DIR, "musik")   # Твоя папка зі звуками

# НОВИЙ ШЛЯХ: Папка з кадрами вибуху
EXPLOSION_IMG_DIR = os.path.join(IMG_DIR, "vubuh")