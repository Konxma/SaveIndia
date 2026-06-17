import os
import sys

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

# Базова папка — у фрозен .exe ресурси лежать поруч з виконуваним файлом,
# у dev-режимі — на 2 рівні вище від settings.py
if getattr(sys, 'frozen', False):
  BASE_DIR = os.path.dirname(sys.executable)
else:
  BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

IMG_DIR = os.path.join(BASE_DIR, "objekts")
AUDIO_DIR = os.path.join(BASE_DIR, "musik")
EXPLOSION_IMG_DIR = os.path.join(IMG_DIR, "vubuh")