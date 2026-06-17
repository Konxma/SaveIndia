import pygame
import os
import sys
from src.settings import *


class Assets:
  def __init__(self):
    print("Завантаження ресурсів...")

    # --- ФОНИ ТА КАРТИНКИ ---
    try:
      bg_path = os.path.join(IMG_DIR, "основний фон.jpg")
      self.bg_img = pygame.transform.scale(pygame.image.load(bg_path).convert(),
                                           (WIDTH, HEIGHT))

      fail_path = os.path.join(IMG_DIR, "FAIL.jpg")
      self.fail_img = pygame.transform.scale(
        pygame.image.load(fail_path).convert(), (WIDTH, HEIGHT))

      quiz_path = os.path.join(IMG_DIR, "quiz.jpg")
      self.quiz_bg = pygame.transform.scale(
        pygame.image.load(quiz_path).convert(), (WIDTH, HEIGHT))

      mango_path = os.path.join(IMG_DIR, "mango.png")
      mango_raw = pygame.image.load(mango_path).convert_alpha()
      self.mango_icon = pygame.transform.scale(mango_raw, (28, 28))
      self.mango_icon_large = pygame.transform.scale(mango_raw, (72, 72))

      # Фон бос-локації (1100x600)
      boss_bg_path = os.path.join(IMG_DIR, "bossfightzolol.jpg")
      self.boss_bg = pygame.transform.scale(
        pygame.image.load(boss_bg_path).convert(), (BOSS_WIDTH, HEIGHT))

      # Карта Індії для game over анімації
      india_path = os.path.join(IMG_DIR, "india.png")
      self.india_img = pygame.transform.scale(
        pygame.image.load(india_path).convert_alpha(), (380, 380))

      # Облич боса для game over (поруч з Індією)
      boss_face_path = os.path.join(IMG_DIR, "zolowin.png")
      boss_raw = pygame.image.load(boss_face_path).convert_alpha()
      bw, bh = boss_raw.get_size()
      t_h = 280
      t_w = int(bw * t_h / bh)
      self.boss_face_img = pygame.transform.scale(boss_raw, (t_w, t_h))

    except FileNotFoundError as e:
      print(f"ПОМИЛКА: Не знайдено файл картинки: {e}")
      pygame.quit()
      sys.exit(1)

    # --- ШРИФТИ ---
    self.main_font = pygame.font.SysFont("arial", 32, bold=True)
    self.ui_font = pygame.font.SysFont("arial", 20, bold=True)
    self.big_font = pygame.font.SysFont("arial", 64, bold=True)

    # --- ЗВУКИ ---
    self.sounds = {}
    try:
      pygame.mixer.music.load(os.path.join(AUDIO_DIR, "indiamusik.wav"))
      pygame.mixer.music.set_volume(0.3)

      self.sounds['endgame'] = pygame.mixer.Sound(
        os.path.join(AUDIO_DIR, "Endgame.wav"))
      self.sounds['endgame'].set_volume(1.0)

      self.sounds['damage3'] = pygame.mixer.Sound(
        os.path.join(AUDIO_DIR, "damage3.wav"))
      self.sounds['damage2'] = pygame.mixer.Sound(
        os.path.join(AUDIO_DIR, "damage2.wav"))
      self.sounds['damage1'] = pygame.mixer.Sound(
        os.path.join(AUDIO_DIR, "damage1.wav"))

      self.sounds['trolldamage1'] = pygame.mixer.Sound(
        os.path.join(AUDIO_DIR, "trolldamage1.wav"))
      self.sounds['trolldamage2'] = pygame.mixer.Sound(
        os.path.join(AUDIO_DIR, "trolldamage2.wav"))
      self.sounds['trolldamage3'] = pygame.mixer.Sound(
        os.path.join(AUDIO_DIR, "trolldamage3.wav"))
    except Exception as e:
      print(f"Помилка завантаження звуків: {e}")