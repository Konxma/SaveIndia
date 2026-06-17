import pygame
import math
import random
from src.settings import *
from src.items import Explosion


class UI:
  def __init__(self, screen, assets):
    self.screen = screen
    self.assets = assets
    self.particles = []
    self.floats = []
    self.explosions = []  # для game over каші

    pygame.font.init()
    try:
      self.emoji_font = pygame.font.SysFont("segoe ui emoji", 24)
    except:
      self.emoji_font = self.assets.ui_font
    self.float_font = pygame.font.SysFont("arial", 22, bold=True)

  def add_float(self, text, x, y):
    self.floats.append([text, x, y, pygame.time.get_ticks()])

  def draw_floats(self):
    now = pygame.time.get_ticks()
    for f in self.floats[:]:
      text, x, y, t0 = f
      elapsed = now - t0
      if elapsed > 800:
        self.floats.remove(f)
        continue
      progress = elapsed / 800
      alpha = int(255 * (1 - progress))
      offset_y = int(50 * progress)
      surf = self.float_font.render(text, True, (255, 230, 80))
      surf.set_alpha(alpha)
      self.screen.blit(surf, surf.get_rect(center=(x, y - offset_y)))

  def draw_hud(self, score, dirt_health, lives, mangoes_caught=0):
    ui_bg = pygame.Surface((WIDTH, 80), pygame.SRCALPHA)
    ui_bg.fill((0, 0, 0, 150))
    self.screen.blit(ui_bg, (0, 0))

    score_text = self.assets.main_font.render(f"Очки: {score}", True,
                                              (255, 255, 255))
    self.screen.blit(score_text, (20, 20))

    dirt_label = self.assets.ui_font.render("Мусор:", True, (255, 255, 255))
    self.screen.blit(dirt_label, (WIDTH - 295, 10))

    bar_width = 200
    bar_height = 20
    outline_rect = pygame.Rect(WIDTH - 220, 12, bar_width, bar_height)
    fill_width = max(0, min(bar_width, (dirt_health / 100.0) * bar_width))
    if dirt_health > 30:
      bar_color = (139, 69, 19)
    elif dirt_health > 20:
      bar_color = (255, 0, 0)
    else:
      bar_color = (255, 0, 0) if (pygame.time.get_ticks() // 250) % 2 == 0 else (120, 0, 0)

    pygame.draw.rect(self.screen, bar_color,
                     (WIDTH - 220, 12, fill_width, bar_height))
    pygame.draw.rect(self.screen, (255, 255, 255), outline_rect, 2)

    water_label = self.assets.ui_font.render("Вода:", True, (255, 255, 255))
    self.screen.blit(water_label, (WIDTH - 280, 42))

    start_x = WIDTH - 220
    drop_text = self.emoji_font.render("💧", True, (0, 191, 255))

    for i in range(lives):
      self.screen.blit(drop_text, (start_x + (i * 30), 40))

    for i in range(mangoes_caught):
      self.screen.blit(self.assets.mango_icon, (20 + i * 34, 46))

  def draw_boss_hud(self, score, lives, ammo, boss_hp, boss_max, arena_width, phase=1):
    ui_bg = pygame.Surface((arena_width, 80), pygame.SRCALPHA)
    ui_bg.fill((0, 0, 0, 170))
    self.screen.blit(ui_bg, (0, 0))

    boss_label = self.assets.main_font.render("BOSS — ZOLO", True, (255, 80, 80))
    self.screen.blit(boss_label, boss_label.get_rect(midtop=(arena_width // 2, 4)))

    bw, bh = 460, 20
    bx = (arena_width - bw) // 2
    by = 44
    pct = max(0, boss_hp / boss_max) if boss_max else 0
    pygame.draw.rect(self.screen, (50, 0, 0), (bx, by, bw, bh))
    # колір по фазах
    bar_color = {1: (50, 200, 60), 2: (250, 180, 30), 3: (230, 30, 30)}.get(phase, (220, 30, 30))
    pygame.draw.rect(self.screen, bar_color, (bx, by, int(bw * pct), bh))
    pygame.draw.rect(self.screen, (255, 255, 255), (bx, by, bw, bh), 2)

    # маркер фази на барі
    phase_text = self.assets.ui_font.render(f"Фаза {phase}", True, (255, 255, 255))
    self.screen.blit(phase_text, (bx + bw + 12, by + 1))
    hp_text = self.assets.ui_font.render(f"{boss_hp}/{boss_max}", True, (255, 255, 255))
    self.screen.blit(hp_text, (bx - 65, by + 1))

    score_text = self.assets.ui_font.render(f"Очки: {score}", True, (255, 255, 255))
    self.screen.blit(score_text, (15, 15))

    start_x = arena_width - 130
    drop_text = self.emoji_font.render("💧", True, (0, 191, 255))
    for i in range(lives):
      self.screen.blit(drop_text, (start_x + i * 30, 10))

    ammo_label = self.assets.ui_font.render(f"Снаряди (SPACE): {ammo}/6", True, (255, 220, 80))
    self.screen.blit(ammo_label, (15, HEIGHT - 35))
    for i in range(min(ammo, 6)):
      self.screen.blit(self.assets.mango_icon, (240 + i * 32, HEIGHT - 38))

  def draw_game_win(self, score, arena_width, boss_rect=None, elapsed_ms=0):
    t = pygame.time.get_ticks()
    # Через 2 сек після появи напису — шейкер пропадає
    if elapsed_ms > 2000:
      shake_x = 0
      shake_y = 0
    else:
      shake_x = random.randint(-7, 7)
      shake_y = random.randint(-7, 7)

    # Пульсуючий золотий overlay (на бос-фоні)
    pulse = abs(math.sin(t / 180.0))
    ov = pygame.Surface((arena_width, HEIGHT), pygame.SRCALPHA)
    ov.fill((int(60 + pulse * 50), int(40 + pulse * 30), 0, int(80 + pulse * 50)))
    self.screen.blit(ov, (0, 0))

    # === ВИБУХИ — тільки на zolo ===
    if boss_rect and random.random() < 0.06:
      pos = (boss_rect.centerx + random.randint(-boss_rect.width // 3, boss_rect.width // 3),
             boss_rect.centery + random.randint(-boss_rect.height // 3, boss_rect.height // 3))
      self.explosions.append(Explosion(pos))
      if 'endgame' in self.assets.sounds:
        self.assets.sounds['endgame'].play()
    for ex in list(self.explosions):
      ex.update()
      if ex.finished:
        self.explosions.remove(ex)
      else:
        self.screen.blit(ex.image, ex.rect)

    # === БАГАТО частинок (золоті + святкові кольори) ===
    colors = [(255, 220, 0), (255, 180, 0), (255, 240, 100),
              (255, 100, 100), (100, 255, 100), (255, 255, 255),
              (100, 200, 255), (255, 150, 200)]
    for _ in range(8):
      self.particles.append([
        random.randint(0, arena_width),
        random.randint(0, HEIGHT),
        random.uniform(-3.5, 3.5),
        random.uniform(-5, 1),
        random.randint(2, 7),
        random.choice(colors),
        255
      ])
    for p in reversed(self.particles):
      p[0] += p[2]; p[1] += p[3]; p[4] -= 0.07; p[6] -= 6
      if p[4] <= 0 or p[6] <= 0:
        self.particles.remove(p)
      else:
        pygame.draw.circle(self.screen, p[5], (int(p[0]), int(p[1])), int(p[4]))

    # === Випадкові спалахи ===
    if random.random() < 0.05:
      flash = pygame.Surface((arena_width, HEIGHT), pygame.SRCALPHA)
      flash.fill((255, 255, 220, random.randint(40, 110)))
      self.screen.blit(flash, (0, 0))

    # === Тріщини / випадкові жовті лінії ===
    if random.random() < 0.2:
      x1 = random.randint(0, arena_width)
      y1 = random.randint(0, HEIGHT)
      x2 = x1 + random.randint(-220, 220)
      y2 = y1 + random.randint(-220, 220)
      pygame.draw.line(self.screen, (255, 200, 50), (x1, y1), (x2, y2), 2)

    # === Темний overlay для читабельності тексту ===
    text_bg = pygame.Surface((arena_width, HEIGHT), pygame.SRCALPHA)
    text_bg.fill((0, 0, 0, 110))
    self.screen.blit(text_bg, (0, 0))

    # === Тексти ===
    flicker = int(abs(math.sin(t / 90.0)) * 60)
    title = self.assets.big_font.render("YOU SAVE INDIA", True, (255, 220 - flicker, flicker))
    score_msg = self.assets.main_font.render(f"Очки: {score}", True, (255, 255, 255))
    restart_msg = self.assets.main_font.render("ПРОБІЛ — Заново", True, (255, 220, 0))

    # ТІЛЬКИ заголовок крутиться і падає через 2 сек
    spin_age = max(0, elapsed_ms - 2000)
    if spin_age > 0:
      angle = (-spin_age * 1.2) % 360
      drop_y = int((spin_age / 1000.0) ** 2 * 350)
      rotated = pygame.transform.rotate(title, angle)
      rect = rotated.get_rect(center=(arena_width // 2, HEIGHT // 2 - 60 + drop_y))
      self.screen.blit(rotated, rect)
    else:
      self.screen.blit(title, title.get_rect(center=(arena_width // 2 + shake_x, HEIGHT // 2 - 60 + shake_y)))

    # Score і restart — статичні
    self.screen.blit(score_msg, score_msg.get_rect(center=(arena_width // 2, HEIGHT // 2 + 50)))
    self.screen.blit(restart_msg, restart_msg.get_rect(center=(arena_width // 2, HEIGHT // 2 + 110)))

  def draw_game_over(self, score):
    sw, sh = self.screen.get_size()
    t = pygame.time.get_ticks()
    shake_x = random.randint(-7, 7)
    shake_y = random.randint(-7, 7)

    # === Фон з тряскою ===
    bg = self.assets.fail_img if sw == WIDTH else pygame.transform.scale(self.assets.fail_img, (sw, sh))
    self.screen.blit(bg, (shake_x, shake_y))

    # === Пульсуючий червоний overlay ===
    pulse = abs(math.sin(t / 180.0))
    ov = pygame.Surface((sw, sh), pygame.SRCALPHA)
    ov.fill((90 + int(pulse * 60), 0, 0, int(70 + pulse * 50)))
    self.screen.blit(ov, (0, 0))

    # === Індія (підстрибує, з тряскою) ===
    india_img = self.assets.india_img
    bob = int(math.sin(t / 200.0) * 8)
    india_x = sw // 2 + shake_x
    india_y = sh // 2 + 30 + bob + shake_y
    india_rect = india_img.get_rect(center=(india_x, india_y))
    self.screen.blit(india_img, india_rect)

    # === Бос ===
    boss_img = self.assets.boss_face_img
    bw_, bh_ = boss_img.get_size()
    bx = max(10, india_rect.left - bw_ + 130) + shake_x
    by = india_rect.centery - bh_ // 2 + shake_y
    self.screen.blit(boss_img, (bx, by))

    # === ВИБУХИ — створюються рандомно навколо/на Індії ===
    if random.random() < 0.08:
      pos = (india_x + random.randint(-160, 160),
             india_y + random.randint(-170, 170))
      self.explosions.append(Explosion(pos))
    for ex in list(self.explosions):
      ex.update()
      if ex.finished:
        self.explosions.remove(ex)
      else:
        self.screen.blit(ex.image, ex.rect)

    # === БАГАТО частинок різних кольорів ===
    colors = [(255, 80, 30), (255, 150, 0), (255, 220, 80),
              (255, 60, 60), (255, 255, 255), (255, 180, 0)]
    for _ in range(7):
      self.particles.append([
        india_x + random.randint(-180, 180),
        india_y + random.randint(-180, 180),
        random.uniform(-3.5, 3.5),
        random.uniform(-5, 1),
        random.randint(2, 7),
        random.choice(colors),
        255
      ])
    for p in reversed(self.particles):
      p[0] += p[2]; p[1] += p[3]; p[4] -= 0.07; p[6] -= 6
      if p[4] <= 0 or p[6] <= 0:
        self.particles.remove(p)
      else:
        pygame.draw.circle(self.screen, p[5], (int(p[0]), int(p[1])), int(p[4]))

    # === Випадкові білі спалахи ===
    if random.random() < 0.05:
      flash = pygame.Surface((sw, sh), pygame.SRCALPHA)
      flash.fill((255, 255, 220, random.randint(40, 110)))
      self.screen.blit(flash, (0, 0))

    # === Тріщини / випадкові жовті лінії ===
    if random.random() < 0.2:
      x1 = random.randint(0, sw)
      y1 = random.randint(0, sh)
      x2 = x1 + random.randint(-220, 220)
      y2 = y1 + random.randint(-220, 220)
      pygame.draw.line(self.screen, (255, 200, 50), (x1, y1), (x2, y2), 2)

    # === Текст (ПРОГРАШ! мерехтить) ===
    flicker = int(abs(math.sin(t / 90.0)) * 50)
    fail_title = self.assets.big_font.render("ПРОГРАШ!", True,
                                             (255, 40 + flicker, 40 + flicker))
    self.screen.blit(fail_title, fail_title.get_rect(midtop=(sw // 2 + shake_x, 15 + shake_y)))

    score_msg = self.assets.main_font.render(f"Твій рахунок: {score}", True, (255, 255, 255))
    self.screen.blit(score_msg, score_msg.get_rect(midbottom=(sw // 2, sh - 55)))

    restart_msg = self.assets.main_font.render("ПРОБІЛ — РЕСТАРТ", True, (255, 220, 0))
    self.screen.blit(restart_msg, restart_msg.get_rect(midbottom=(sw // 2, sh - 15)))

  def draw_quiz(self, choice):
    t = pygame.time.get_ticks()
    is_left = (choice == 'left')
    pulse = abs(math.sin(t / 300.0)) * 40

    self.screen.blit(self.assets.quiz_bg, (0, 0))
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    if is_left:
      pygame.draw.rect(overlay, (0, 100, 255, 40 + int(pulse)), (0, 0, WIDTH // 2, HEIGHT))
      pygame.draw.rect(overlay, (0, 0, 0, 150), (WIDTH // 2, 0, WIDTH // 2, HEIGHT))
      for _ in range(4):
        self.particles.append([
          random.randint(0, WIDTH // 2), random.randint(HEIGHT // 2, HEIGHT),
          random.uniform(-2, 2), random.uniform(-5, -1),
          random.randint(3, 8), (0, 150, 255), 255
        ])
    else:
      pygame.draw.rect(overlay, (255, 50, 0, 40 + int(pulse)), (WIDTH // 2, 0, WIDTH // 2, HEIGHT))
      pygame.draw.rect(overlay, (0, 0, 0, 150), (0, 0, WIDTH // 2, HEIGHT))
      for _ in range(4):
        self.particles.append([
          random.randint(WIDTH // 2, WIDTH), random.randint(HEIGHT // 2, HEIGHT),
          random.uniform(-2, 2), random.uniform(-5, -1),
          random.randint(3, 8), (255, random.randint(50, 150), 0), 255
        ])

    for p in reversed(self.particles):
      p[0] += p[2]; p[1] += p[3]; p[4] -= 0.1; p[6] -= 5
      if p[4] <= 0 or p[6] <= 0:
        self.particles.remove(p)
      else:
        pygame.draw.circle(overlay, (*p[5], int(p[6])), (int(p[0]), int(p[1])), int(p[4]))

    self.screen.blit(overlay, (0, 0))