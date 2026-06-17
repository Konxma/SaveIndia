import pygame
import os
from src.settings import *


class Player(pygame.sprite.Sprite):
  def __init__(self, lanes=None, axis='x', fixed_pos=None):
    super().__init__()
    self.lanes = list(lanes) if lanes else list(LANES)
    self.axis = axis
    self.fixed_pos = fixed_pos

    # 1. Звичайний вигляд
    image_path = os.path.join(IMG_DIR, "персонаж.png")
    self.original_image = pygame.image.load(image_path).convert_alpha()

    # 2. Вигляд при програші (здивований)
    dead_path = os.path.join(IMG_DIR, "персонаж_програш.png")
    try:
      self.dead_img_raw = pygame.image.load(dead_path).convert_alpha()
    except FileNotFoundError:
      print("ПОМИЛКА: Не знайдено персонаж_програш.png")
      self.dead_img_raw = self.original_image

    self.dead_image = pygame.transform.scale(self.dead_img_raw,
                                             (PLAYER_SIZE, PLAYER_SIZE))

    # 3. Вигляд при отриманні шкоди (сумне/вдарене)
    hit_path = os.path.join(IMG_DIR, "персонажвдарили.png")
    try:
      self.hit_img_raw = pygame.image.load(hit_path).convert_alpha()
      print("УСПІХ: Сумне обличчя завантажено!")
    except FileNotFoundError:
      print("ПОМИЛКА: Не знайдено персонажвдарили.png! Перевір назву файлу.")
      self.hit_img_raw = self.original_image

    self.hit_image = pygame.transform.scale(self.hit_img_raw,
                                            (PLAYER_SIZE, PLAYER_SIZE))

    # Змінні для анімації та станів
    self.angle = 0
    self.fall_velocity = 0

    # Змінні для таймера сумного обличчя
    self.is_hit = False
    self.hit_timer = 0

    self.reset()

  def reset(self):
    """Повертає гравця до нормального стану"""
    self.image = pygame.transform.scale(self.original_image,
                                        (PLAYER_SIZE, PLAYER_SIZE))
    self.current_lane = 1
    self.rect = self.image.get_rect()
    if self.axis == 'x':
      self.rect.centerx = self.lanes[self.current_lane]
      self.rect.bottom = HEIGHT - 20
    else:
      self.rect.centery = self.lanes[self.current_lane]
      if self.fixed_pos is not None:
        self.rect.centerx = self.fixed_pos
    self.hitbox = self.rect.inflate(-60, -60)

    self.angle = 0
    self.fall_velocity = 0
    self.is_hit = False
    self.hit_timer = 0

  def move(self, direction):
    if direction in ("left", "up") and self.current_lane > 0:
      self.current_lane -= 1
    elif direction in ("right", "down") and self.current_lane < len(self.lanes) - 1:
      self.current_lane += 1

    if self.axis == 'x':
      self.rect.centerx = self.lanes[self.current_lane]
    else:
      self.rect.centery = self.lanes[self.current_lane]
    self.hitbox.center = self.rect.center

  def set_lanes(self, lanes, axis=None, fixed_pos=None):
    self.lanes = list(lanes)
    if axis is not None:
      self.axis = axis
    if fixed_pos is not None:
      self.fixed_pos = fixed_pos
    if self.current_lane >= len(self.lanes):
      self.current_lane = len(self.lanes) // 2
    if self.axis == 'x':
      self.rect.centerx = self.lanes[self.current_lane]
      self.rect.bottom = HEIGHT - 20
    else:
      self.rect.centery = self.lanes[self.current_lane]
      if self.fixed_pos is not None:
        self.rect.centerx = self.fixed_pos
    self.hitbox.center = self.rect.center

  def take_hit(self):
    """Активує сумне обличчя на короткий час"""
    self.is_hit = True
    self.hit_timer = pygame.time.get_ticks()
    self.image = self.hit_image

  def update(self):
    """Оновлюється кожен кадр, щоб скинути сумне обличчя"""
    if self.is_hit:
      current_time = pygame.time.get_ticks()
      # 800 мілісекунд (0.8 секунди) сумного обличчя
      if current_time - self.hit_timer > 800:
        self.is_hit = False
        # Повертаємо нормальне обличчя
        self.image = pygame.transform.scale(self.original_image,
                                            (PLAYER_SIZE, PLAYER_SIZE))

  def set_dead(self):
    """Вмикає режим 'здивований і відлітає'"""
    self.image = self.dead_image
    self.angle = 0
    self.fall_velocity = -30  # Більш різкий ривок вгору з диму (було -25)

  def update_fall(self):
    """Анімація швидкого обертання і падіння"""
    self.fall_velocity += 2.5  # Гравітація збільшена (було 1.5) — падає швидше!
    self.rect.y += self.fall_velocity
    self.angle -= 20  # Крутиться ще швидше

    rotated_image = pygame.transform.rotate(self.dead_image, self.angle)
    old_center = self.rect.center
    self.image = rotated_image
    self.rect = self.image.get_rect()
    self.rect.center = old_center