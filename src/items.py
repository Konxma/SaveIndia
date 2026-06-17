import pygame
import os
import math
import random
from src.settings import *

class Item(pygame.sprite.Sprite):
  def __init__(self, item_type, lane, lanes=None, axis='x'):
    super().__init__()
    self.type = item_type
    self.axis = axis
    if lanes is None:
      lanes = LANES

    # Визначаємо, яку картинку завантажити залежно від типу
    if self.type == 'good':
      filename = "мусор.png"
    elif self.type == 'bad1':
      filename = "мило.png"
    elif self.type == 'bad2':
      filename = "мило2.png"
    elif self.type == 'mango':
      filename = "mango.png"
    elif self.type == 'health':
      filename = "здоров'я.png"  # Наша нова аптечка!

    image_path = os.path.join(IMG_DIR, filename)
    self.original_image = pygame.image.load(image_path).convert_alpha()
    self.image = pygame.transform.scale(self.original_image, (ITEM_SIZE, ITEM_SIZE))
    self.base_image = self.image.copy()

    self.rect = self.image.get_rect()
    if self.axis == 'x':
      self.rect.centerx = lanes[lane]
      self.rect.bottom = 0
      self.spawn_fixed = lanes[lane]
    else:
      self.rect.centery = lanes[lane]
      self.rect.right = 0
      self.spawn_fixed = lanes[lane]

    self.angle = 0
    self.wobble_seed = random.uniform(0, math.pi * 2)
    self.hitbox = self.rect.inflate(-40, -40)

  def update(self, speed):
    if self.axis == 'x':
      self.rect.y += speed
    else:
      self.rect.x += speed
    t = pygame.time.get_ticks() * 0.001

    if self.type == 'mango':
      self.angle = (self.angle + 2.5) % 360
      bob = int(math.sin(t * 4 + self.wobble_seed) * 12)
      rotated = pygame.transform.rotate(self.base_image, self.angle)
      center = self.rect.center
      self.image = rotated
      self.rect = self.image.get_rect(center=center)
      if self.axis == 'x':
        self.rect.centerx = self.spawn_fixed + bob
      else:
        self.rect.centery = self.spawn_fixed + bob

    elif self.type in ('bad1', 'bad2'):
      wobble = math.sin(t * 5 + self.wobble_seed) * 14
      rotated = pygame.transform.rotate(self.base_image, wobble)
      center = self.rect.center
      self.image = rotated
      self.rect = self.image.get_rect(center=center)

    self.hitbox.center = self.rect.center

    if self.axis == 'x' and self.rect.top > HEIGHT:
      self.kill()
    elif self.axis == 'y' and self.rect.left > 2000:
      self.kill()

class BossBomb(pygame.sprite.Sprite):
  def __init__(self):
    super().__init__()
    image_path = os.path.join(IMG_DIR, "mangoend.png")
    self.original_image = pygame.image.load(image_path).convert_alpha()

    self.image = pygame.transform.scale(self.original_image, (LANE_WIDTH - 20, 400))
    self.rect = self.image.get_rect()
    self.rect.centerx = WIDTH // 2
    self.rect.bottom = -50

    self.hitbox = self.rect.inflate(-100, -100)

  def update(self, speed):
    self.rect.y += 70
    self.hitbox.center = self.rect.center


class BossAttack(pygame.sprite.Sprite):
  def __init__(self, start_pos, target_pos, speed=13):
    super().__init__()
    self.image = pygame.Surface((48, 48), pygame.SRCALPHA)
    pygame.draw.circle(self.image, (140, 20, 180), (24, 24), 22)
    pygame.draw.circle(self.image, (230, 110, 255), (24, 24), 22, 3)
    pygame.draw.circle(self.image, (255, 200, 255), (16, 16), 6)
    self.base_image = self.image.copy()
    self.rect = self.image.get_rect(center=start_pos)
    self.hitbox = self.rect.inflate(-10, -10)

    dx = target_pos[0] - start_pos[0]
    dy = target_pos[1] - start_pos[1]
    dist = max(1.0, math.hypot(dx, dy))
    self.vx = (dx / dist) * speed
    self.vy = (dy / dist) * speed
    self.angle = 0
    self.fx = float(self.rect.centerx)
    self.fy = float(self.rect.centery)

  def update(self, *args):
    self.fx += self.vx
    self.fy += self.vy
    self.angle = (self.angle + 14) % 360
    rotated = pygame.transform.rotate(self.base_image, self.angle)
    self.image = rotated
    self.rect = self.image.get_rect(center=(int(self.fx), int(self.fy)))
    self.hitbox.center = self.rect.center
    if (self.rect.left > 2000 or self.rect.right < -100 or
        self.rect.top > 1200 or self.rect.bottom < -100):
      self.kill()


class WinMango(pygame.sprite.Sprite):
  """Велике манго (mangoend.png) що падає на боса в анімації перемоги."""
  def __init__(self, pos):
    super().__init__()
    raw = pygame.image.load(os.path.join(IMG_DIR, "mangoend.png")).convert_alpha()
    rw, rh = raw.get_size()
    target_h = 360
    target_w = int(rw * target_h / rh)
    self.image = pygame.transform.scale(raw, (target_w, target_h))
    self.base_image = self.image.copy()
    self.rect = self.image.get_rect(center=pos)
    self.fall_speed = 18
    self.angle = 0

  def update(self, *args):
    self.rect.y += self.fall_speed
    self.angle = (self.angle + 6) % 360
    rotated = pygame.transform.rotate(self.base_image, self.angle)
    c = self.rect.center
    self.image = rotated
    self.rect = self.image.get_rect(center=c)


class Boss(pygame.sprite.Sprite):
  def __init__(self, arena_height, lanes=None):
    super().__init__()
    self.arena_height = arena_height
    self.home_x = 140
    self.lanes = lanes or []

    # Розмір боса — фіксована висота, ширина пропорційно
    target_h = 240
    target_w = 240  # буде перевизначено з реального розміру default

    self.images = {}
    for key, file in [('default', 'zolodefault.png'),
                      ('rage', 'zolorage.png'),
                      ('damaged', 'youdamgedorwinzolo.png')]:
      try:
        raw = pygame.image.load(os.path.join(IMG_DIR, file)).convert_alpha()
        if key == 'default':
          rw, rh = raw.get_size()
          target_w = int(rw * target_h / rh)
        self.images[key] = pygame.transform.scale(raw, (target_w, target_h))
      except Exception as e:
        print(f"Помилка завантаження {file}: {e}")
        self.images[key] = None

    if self.images['default'] is None:
      fallback = pygame.Surface((target_w, target_h), pygame.SRCALPHA)
      fallback.fill((180, 40, 40))
      pygame.draw.rect(fallback, (255, 255, 255), fallback.get_rect(), 3)
      self.images['default'] = fallback

    self.image = self.images['default']
    self.rect = self.image.get_rect()
    self.rect.left = 30
    self.rect.centery = arena_height // 2
    # Hitbox — пропорційно меншу частину спрайта (центр)
    self.hitbox = self.rect.inflate(-int(self.rect.width * 0.4), -40)

    self.direction = 1
    self.speed = 4.5
    self.hp = 10
    self.max_hp = 10
    self.hit_flash = 0

    self.attack_timer = 0
    self.dash_timer = 0
    self.dashing = False
    self.dash_phase = 0
    self.pending_attacks = []

    # Лазер з очей
    self.laser_state = 'idle'  # idle / telegraph / active
    self.laser_timer = 0
    self.laser_lane_idx = 0
    self.laser_lane_y = 0
    self.laser_dealt = False

    # Позиції очей як ВІДСОТКИ від розміру спрайта
    # (працюють для будь-яких пропорцій картинки)
    self.eye_left_pct = (0.45, 0.36)
    self.eye_right_pct = (0.61, 0.36)
    self.laser_eye = 'left'  # з якого ока виходить лазер

    # Прапор переможеності
    self.defeated = False

  def eye_pos(self, which='right'):
    pct = self.eye_left_pct if which == 'left' else self.eye_right_pct
    return (self.rect.left + int(pct[0] * self.rect.width),
            self.rect.top + int(pct[1] * self.rect.height))

  def laser_origin(self):
    return self.eye_pos(self.laser_eye)

  def defeat(self):
    self.defeated = True
    self.hit_flash = 0
    self.pending_attacks = []
    self.laser_state = 'idle'
    self.dashing = False
    self.dash_phase = 0
    self.fall_velocity = 0
    self.fall_angle = 0
    self.win_hits = 0

  def take_winhit(self):
    """Манго влучило в боса під час анімації перемоги."""
    # Перші ~10 ударів — стрибки вгору, потім вниз
    self.fall_velocity = -11 + self.win_hits * 0.9
    self.win_hits += 1
    self.hit_flash = 12

  def update_falling(self):
    """Анімація — бос обертається і падає вниз."""
    self.fall_velocity += 0.35  # м'якша гравітація (раніше 0.7)
    self.rect.y += int(self.fall_velocity)
    self.fall_angle = (self.fall_angle - 7) % 360
    src = self.images.get('damaged') or self.images['default']
    rotated = pygame.transform.rotate(src, self.fall_angle)
    c = self.rect.center
    self.image = rotated
    self.rect = self.image.get_rect(center=c)

  @property
  def phase(self):
    if self.hp > 6: return 1
    if self.hp > 2: return 2
    return 3

  def _pick_image(self):
    if self.defeated and self.images.get('damaged'):
      return self.images['damaged']
    if self.hit_flash > 0 and self.images.get('damaged'):
      return self.images['damaged']
    if self.hp <= 2 and self.images.get('rage'):
      return self.images['rage']
    return self.images['default']

  def update(self, player_pos=None):
    if self.defeated:
      # тільки оновлюємо картинку (на damaged), нічого більше
      new_img = self._pick_image()
      if new_img is not self.image:
        center = self.rect.center
        self.image = new_img
        self.rect = self.image.get_rect(center=center)
        self.hitbox.center = center
      return

    # Лазер з очей (фаза 1+ для тесту; в нормі phase >= 2)
    if self.lanes:
      self.laser_timer += 1
      if self.laser_state == 'idle':
        idle_dur = {1: 180, 2: 130, 3: 80}[self.phase]
        if self.laser_timer >= idle_dur:
          self.laser_timer = 0
          self.laser_state = 'telegraph'
          self.laser_lane_idx = random.randint(0, len(self.lanes) - 1)
          self.laser_lane_y = self.lanes[self.laser_lane_idx]
          self.laser_dealt = False
      elif self.laser_state == 'telegraph':
        if self.laser_timer >= 40:  # ~0.67 сек попередження
          self.laser_timer = 0
          self.laser_state = 'active'
      elif self.laser_state == 'active':
        active_dur = {1: 50, 2: 65, 3: 90}[self.phase]
        if self.laser_timer >= active_dur:
          self.laser_timer = 0
          self.laser_state = 'idle'
          self.laser_dealt = False

    # Атака — куля у бік гравця
    self.attack_timer += 1
    cooldown = {1: 140, 2: 95, 3: 55}[self.phase]
    if self.attack_timer >= cooldown and player_pos and not self.dashing:
      self.attack_timer = 0
      atk = BossAttack(
        (self.rect.right - 20, self.rect.centery),
        player_pos,
        speed=11 + self.phase * 1.5
      )
      self.pending_attacks.append(atk)

    # Dash (тільки в фазі 3): рветься вправо потім назад
    if self.phase == 3:
      self.dash_timer += 1
      if self.dash_timer >= 200 and not self.dashing:
        self.dash_timer = 0
        self.dashing = True
        self.dash_phase = 1
      if self.dashing:
        if self.dash_phase == 1:
          self.rect.x += 12
          if self.rect.centerx > self.home_x + 220:
            self.dash_phase = 2
        elif self.dash_phase == 2:
          self.rect.x -= 7
          if self.rect.centerx <= self.home_x:
            self.rect.centerx = self.home_x
            self.dashing = False
            self.dash_phase = 0

    # Вертикальний рух
    self.rect.y += int(self.speed * self.direction)
    if self.rect.bottom >= self.arena_height - 30:
      self.direction = -1
    elif self.rect.top <= 90:
      self.direction = 1
    self.hitbox.center = self.rect.center

    if self.hit_flash > 0:
      self.hit_flash -= 1

    new_img = self._pick_image()
    if new_img is not self.image:
      center = self.rect.center
      self.image = new_img
      self.rect = self.image.get_rect(center=center)
      self.hitbox.center = center

  def consume_attacks(self):
    a = self.pending_attacks
    self.pending_attacks = []
    return a

  def take_damage(self):
    self.hp -= 1
    self.hit_flash = 15
    self.speed = min(9.5, self.speed + 0.6)


class Projectile(pygame.sprite.Sprite):
  def __init__(self, center):
    super().__init__()
    raw = pygame.image.load(os.path.join(IMG_DIR, "mango.png")).convert_alpha()
    self.image = pygame.transform.scale(raw, (60, 60))
    self.base_image = self.image.copy()
    self.rect = self.image.get_rect(center=center)
    self.hitbox = self.rect.inflate(-10, -10)
    self.angle = 0
    self.speed = 14

  def update(self, *args):
    self.rect.x -= self.speed
    self.angle = (self.angle + 18) % 360
    rotated = pygame.transform.rotate(self.base_image, self.angle)
    center = self.rect.center
    self.image = rotated
    self.rect = self.image.get_rect(center=center)
    self.hitbox.center = self.rect.center
    if self.rect.right < 0:
      self.kill()


class Explosion(pygame.sprite.Sprite):
  def __init__(self, center):
    super().__init__()
    self.frames = []

    for i in range(1, 21):
      filename = f"{i:04d}.png"
      image_path = os.path.join(EXPLOSION_IMG_DIR, filename)
      try:
        img = pygame.image.load(image_path).convert_alpha()
        img = pygame.transform.scale(img, (PLAYER_SIZE + 100, PLAYER_SIZE + 100))
        self.frames.append(img)
      except Exception as e:
        print(f"Помилка завантаження {filename}: {e}")

    if not self.frames:
      surface = pygame.Surface((10, 10))
      self.frames.append(surface)

    self.current_frame = 0
    self.image = self.frames[self.current_frame]
    self.rect = self.image.get_rect()
    self.rect.center = center

    self.frame_delay = 2
    self.current_delay = 0
    self.finished = False

  def update(self, *args):
    self.current_delay += 1
    if self.current_delay >= self.frame_delay:
      self.current_delay = 0
      self.current_frame += 1

      if self.current_frame < len(self.frames):
        self.image = self.frames[self.current_frame]
      else:
        self.finished = True
        self.kill()