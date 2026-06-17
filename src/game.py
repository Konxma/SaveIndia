import pygame
import random
from src.settings import *
from src.player import Player
from src.items import Item, BossBomb, Explosion, Boss, Projectile, BossAttack, WinMango
from src.settings import get_lanes, BOSS_WIDTH

from src.assets import Assets
from src.ui import UI


class Game:
  def __init__(self, screen):
    self.screen = screen
    self.clock = pygame.time.Clock()
    self.running = True

    self.assets = Assets()
    self.ui = UI(self.screen, self.assets)

    self.all_sprites = pygame.sprite.Group()
    self.items_group = pygame.sprite.Group()
    self.projectiles = pygame.sprite.Group()
    self.boss_attacks = pygame.sprite.Group()

    self.arena_width = WIDTH
    self.lanes = list(LANES)
    self.player = Player(self.lanes)
    self.all_sprites.add(self.player)
    self.boss = None

    self.reset_game()

  def play_sound(self, sound_name):
    if sound_name in self.assets.sounds:
      self.assets.sounds[sound_name].play()

  def _quiz_confirm(self, side):
    if side == 'left':
      self.start_death_sequence(with_boss=False)
    else:
      self.mangoes_caught += 1
      self.score += 50
      self.mango_mode = True
      self._start_boss_fight()

  def _start_boss_fight(self):
    self.arena_width = BOSS_WIDTH
    self.screen = pygame.display.set_mode((BOSS_WIDTH, HEIGHT))
    self.ui.screen = self.screen
    # горизонтальні смуги: 4 рівні по Y (тест)
    play_top, play_bot = 130, HEIGHT - 60
    num_lanes = 4
    lane_h = (play_bot - play_top) // num_lanes
    self.lanes = [play_top + lane_h // 2 + i * lane_h for i in range(num_lanes)]
    self.player.current_lane = num_lanes // 2  # стартуємо ближче до середини
    self.player.set_lanes(self.lanes, axis='y', fixed_pos=BOSS_WIDTH - 120)
    # Прибрати всі старі sprites крім гравця (мусор/мило/манго з PLAYING лишаються в all_sprites)
    for sprite in list(self.all_sprites):
      if sprite is not self.player:
        sprite.kill()
    self.items_group.empty()
    self.projectiles.empty()
    self.boss_attacks.empty()
    self.boss = Boss(HEIGHT, lanes=self.lanes)
    self.all_sprites.add(self.boss)
    self.state = "BOSS_FIGHT"
    self.mango_ammo = 0
    self.boss_spawn_timer = 0
    pygame.mixer.music.unpause()

  def reset_game(self):
    self.score = 0
    self.fall_speed = 7.5
    self.spawn_timer = 0
    self.spawn_delay = 35

    self.dirt_health = 100.0
    self.dirt_drain = 0.08
    self.lives = 3

    self.mangoes_caught = 0
    self.mango_thresholds = [250, 550, 800]
    self.mango_mode = False
    self.last_speed_level = 0

    self.quiz_choice = 'right'
    self.quiz_last_key_time = 0

    self.boss_mode = False
    self.boss_timer_start = 0
    self.boss_bomb = None
    self.boss = None
    self.mango_ammo = 0
    self.boss_spawn_timer = 0
    self.last_shot_time = 0
    self.shake_frames = 0
    self.win_mango = None
    self.win_mango_timer = 0
    self.win_phase = None  # 'exploding' / 'mango' / 'falling'
    self.win_phase_timer = 0
    self.win_text_started_at = None  # коли з'явився фінальний напис

    self.state = "PLAYING"
    self.first_explosion = None
    self.second_explosion = None
    self.player_launched = False

    if self.arena_width != WIDTH or self.player.axis != 'x':
      self.arena_width = WIDTH
      self.lanes = list(LANES)
      self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
      self.ui.screen = self.screen
      self.player.set_lanes(self.lanes, axis='x')

    self.items_group.empty()
    self.projectiles.empty()
    self.boss_attacks.empty()
    for sprite in self.all_sprites:
      if sprite != self.player:
        sprite.kill()

    if self.player not in self.all_sprites:
      self.all_sprites.add(self.player)

    self.player.reset()
    pygame.mixer.music.play(-1)

  def handle_events(self):
    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        self.running = False

      # ЛОГІКА ДЛЯ КВІЗУ (миша + клавіатура)
      if self.state == "QUIZ":
        if event.type == pygame.MOUSEMOTION:
          self.quiz_choice = 'left' if event.pos[0] < WIDTH // 2 else 'right'
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
          side = 'left' if event.pos[0] < WIDTH // 2 else 'right'
          self._quiz_confirm(side)
        elif event.type == pygame.KEYDOWN:
          new_side = None
          if event.key in (pygame.K_LEFT, pygame.K_a):
            new_side = 'left'
          elif event.key in (pygame.K_RIGHT, pygame.K_d):
            new_side = 'right'
          if new_side:
            now = pygame.time.get_ticks()
            if self.quiz_choice == new_side and now - self.quiz_last_key_time < 500:
              self._quiz_confirm(new_side)
            else:
              self.quiz_choice = new_side
              self.quiz_last_key_time = now

      elif event.type == pygame.KEYDOWN:
        if self.state == "PLAYING" and not self.boss_mode:
          if event.key in (pygame.K_LEFT, pygame.K_a):
            self.player.move("left")
          elif event.key in (pygame.K_RIGHT, pygame.K_d):
            self.player.move("right")
          elif event.key == pygame.K_ESCAPE:
            self.mango_mode = True
            self._start_boss_fight()
        elif self.state == "BOSS_FIGHT":
          if event.key in (pygame.K_UP, pygame.K_w):
            self.player.move("up")
          elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.player.move("down")
          elif event.key == pygame.K_SPACE and self.mango_ammo > 0:
            now = pygame.time.get_ticks()
            if now - self.last_shot_time >= 200:
              self.last_shot_time = now
              self.mango_ammo -= 1
              proj = Projectile((self.player.rect.left, self.player.rect.centery))
              self.projectiles.add(proj)
              self.all_sprites.add(proj)
          elif event.key == pygame.K_1 and self.boss:
            self.boss.hp = 1  # чіт: швидко дійти до фіналу
        elif self.state == "FINALE":
          if event.key == pygame.K_SPACE:
            # Скіп анімації смерті — одразу до GAME_OVER
            if self.first_explosion:
              self.first_explosion.kill()
              self.first_explosion = None
            if self.second_explosion:
              self.second_explosion.kill()
              self.second_explosion = None
            if self.player.alive():
              self.player.kill()
            self.state = "GAME_OVER"
        elif self.state in ("GAME_OVER", "GAME_WIN"):
          if event.key == pygame.K_SPACE:
            # GAME_WIN — заборонити рестарт поки бос ще падає або не минуло 2 сек з показу напису
            if self.state == "GAME_WIN":
              if self.boss is not None:
                continue  # анімація ще йде
              if self.win_text_started_at and pygame.time.get_ticks() - self.win_text_started_at < 2000:
                continue  # ще не минуло 2 сек
            self.reset_game()
          if event.key == pygame.K_ESCAPE:
            self.running = False

  def spawn_items(self):
    if self.boss_mode or self.state != "PLAYING":
      return

    self.spawn_timer += 1
    if self.spawn_timer >= self.spawn_delay:
      self.spawn_timer = 0

      num_items = random.choices([1, 2], weights=[60, 40])[0]
      chosen_lanes = random.sample([0, 1, 2], num_items)
      is_mango_alive = any(
          isinstance(i, Item) and i.type == 'mango' for i in self.items_group)

      force_mango = False
      next_threshold = (self.mango_thresholds[self.mangoes_caught]
                        if self.mangoes_caught < len(self.mango_thresholds) else None)
      if next_threshold and self.score >= next_threshold and not is_mango_alive:
        force_mango = True

      for lane in chosen_lanes:
        if force_mango:
          item_type = 'mango'
          force_mango = False
          is_mango_alive = True
        elif not is_mango_alive and self.mangoes_caught < 3 and random.random() < 0.02:
          item_type = 'mango'
          is_mango_alive = True
        else:
          if self.dirt_health < 30:
            weights = [80, 9, 9, 2]
          elif self.dirt_health < 60:
            weights = [68, 14, 14, 4]
          else:
            weights = [57, 20, 20, 3]
          item_type = random.choices(['good', 'bad1', 'bad2', 'health'],
                                     weights=weights)[0]

        new_item = Item(item_type, lane, self.lanes)
        self.all_sprites.add(new_item)
        self.items_group.add(new_item)

  def spawn_boss_items(self):
    self.boss_spawn_timer += 1
    phase = self.boss.phase if self.boss else 1
    spawn_delay = {1: 32, 2: 22, 3: 14}[phase]
    if self.boss_spawn_timer < spawn_delay:
      return
    self.boss_spawn_timer = 0

    # У вищих фазах інколи спавн одразу на двох смугах
    num = 1
    if phase == 2 and random.random() < 0.25: num = 2
    elif phase == 3 and random.random() < 0.45: num = 2

    lanes_pool = random.sample(range(len(self.lanes)), min(num, len(self.lanes)))
    # Більше мила у вищих фазах
    weights = {1: [55, 23, 22], 2: [45, 28, 27], 3: [35, 33, 32]}[phase]
    for lane in lanes_pool:
      item_type = random.choices(['mango', 'bad1', 'bad2'], weights=weights)[0]
      new_item = Item(item_type, lane, self.lanes, axis='y')
      self.all_sprites.add(new_item)
      self.items_group.add(new_item)

  def start_death_sequence(self, with_boss=False):
    self.state = "FINALE"
    pygame.mixer.music.stop()
    for item in self.items_group:
      item.kill()

    self.play_sound('endgame')
    self.first_explosion = Explosion(self.player.rect.center)
    self.all_sprites.add(self.first_explosion)

  def check_boss_collisions(self):
    def _take_hit():
      self.lives -= 1
      self.shake_frames = 10
      if self.lives == 2: self.play_sound('trolldamage2')
      elif self.lives == 1: self.play_sound('trolldamage3')
      else: self.play_sound('trolldamage1')
      self.player.take_hit()

    for item in self.items_group:
      if self.player.hitbox.colliderect(item.hitbox):
        if item.type == 'mango':
          self.mango_ammo = min(6, self.mango_ammo + 1)
        else:
          _take_hit()
        item.kill()
        if self.lives <= 0:
          self.start_death_sequence(with_boss=False)
          return

    # Атаки боса (фіолетові кулі) — більше шкоди
    for atk in self.boss_attacks:
      if self.player.hitbox.colliderect(atk.hitbox):
        atk.kill()
        _take_hit()
        if self.lives <= 0:
          self.start_death_sequence(with_boss=False)
          return

    # Лазер з очей — шкода ОДИН раз за активацію
    if (self.boss and self.boss.laser_state == 'active' and not self.boss.laser_dealt):
      laser_rect = pygame.Rect(self.boss.rect.right - 25,
                               self.boss.laser_lane_y - 9,
                               self.arena_width, 18)
      if laser_rect.colliderect(self.player.hitbox):
        self.boss.laser_dealt = True
        _take_hit()
        self.shake_frames = 14
        if self.lives <= 0:
          self.start_death_sequence(with_boss=False)
          return

    # Прямий контакт з босом під час dash — теж шкода
    if self.boss and self.boss.dashing and self.player.hitbox.colliderect(self.boss.hitbox):
      _take_hit()
      self.shake_frames = 15
      # відштовхуємо боса назад щоб не закусило
      self.boss.dash_phase = 2
      if self.lives <= 0:
        self.start_death_sequence(with_boss=False)
        return

    if self.boss:
      for proj in self.projectiles:
        if proj.hitbox.colliderect(self.boss.hitbox):
          proj.kill()
          self.boss.take_damage()
          self.play_sound('damage1')
          if self.boss.hp <= 0:
            self.score += 1000
            self.boss.defeat()
            for a in self.boss_attacks: a.kill()
            self.state = "GAME_WIN"
            self.win_phase = 'exploding'
            self.win_phase_timer = 0
            pygame.mixer.music.stop()
            self.play_sound('endgame')
            return

  def check_collisions(self):
    if self.state != "PLAYING":
      return

    if self.boss_bomb:
      if self.player.hitbox.colliderect(
          self.boss_bomb.hitbox) or self.boss_bomb.rect.top > HEIGHT - 150:
        self.boss_bomb.kill()
        self.boss_bomb = None
        self.start_death_sequence(with_boss=True)
        return

    for item in self.items_group:
      if self.player.hitbox.colliderect(item.hitbox):

        if item.type == 'good':
          self.score += 25
          self.dirt_health = min(100.0, self.dirt_health + 20)
          speed_level = self.score // 100
          if speed_level > self.last_speed_level:
            self.last_speed_level = speed_level
            self.fall_speed = min(13.0, self.fall_speed + 0.5)
            if self.spawn_delay > 18: self.spawn_delay -= 2

        elif item.type == 'health':
          self.lives = min(3, self.lives + 1)
          self.score += 10

        elif item.type == 'mango':
          if self.mangoes_caught < 2:
            self.mangoes_caught += 1
            self.score += 50
          else:
            self.state = "QUIZ"
            pygame.mixer.music.pause()

        else:
          self.lives -= 1

          if self.lives == 2:
            self.play_sound('damage3')
          elif self.lives == 1:
            self.play_sound('damage2')
          else:
            self.play_sound('damage1')

          self.player.take_hit()

        item.kill()

        if self.lives <= 0 or self.dirt_health <= 0:
          self.start_death_sequence(with_boss=False)
          return

  def update(self):
    if self.state in ("GAME_OVER", "QUIZ"):
      return

    if self.state == "GAME_WIN":
      # Оновлюємо ВСІ активні вибухи (інакше зависають на першому кадрі)
      for sprite in list(self.all_sprites):
        if isinstance(sprite, Explosion):
          sprite.update()

      if self.boss:
        self.win_phase_timer += 1

        # === ФАЗА 1: ВИБУХИ (~3 секунди) ===
        if self.win_phase == 'exploding':
          # Легкий шейк від вибухів
          self.shake_frames = 3
          # Вибухи рандомно на босі + звук
          if random.random() < 0.18:
            ex = Explosion((
              self.boss.rect.centerx + random.randint(-100, 100),
              self.boss.rect.centery + random.randint(-90, 90)
            ))
            self.all_sprites.add(ex)
            self.play_sound('endgame')
          # Повільне опускання
          self.boss.rect.y += 1

          # Через ~3 сек (180 кадрів) → фаза манго
          if self.win_phase_timer >= 180:
            self.win_phase = 'mango'
            self.win_phase_timer = 0
            x = self.boss.rect.centerx
            self.win_mango = WinMango((x, -150))
            self.all_sprites.add(self.win_mango)

        # === ФАЗА 2: ВЕЛИКЕ МАНГО ПАДАЄ ===
        elif self.win_phase == 'mango':
          if self.win_mango:
            self.win_mango.update()
            if self.win_mango.rect.colliderect(self.boss.rect):
              # Удар! Великий вибух + бос різко вниз
              self.play_sound('endgame')
              ex = Explosion(self.win_mango.rect.center)
              self.all_sprites.add(ex)
              for _ in range(4):
                ex2 = Explosion((
                  self.boss.rect.centerx + random.randint(-100, 100),
                  self.boss.rect.centery + random.randint(-80, 80)
                ))
                self.all_sprites.add(ex2)
              self.win_mango.kill()
              self.win_mango = None
              # Стартуємо різке падіння
              self.boss.fall_velocity = 22
              self.boss.fall_angle = 0
              self.win_phase = 'falling'

        # === ФАЗА 3: ШВИДКЕ ПАДІННЯ ===
        elif self.win_phase == 'falling':
          self.boss.update_falling()
          # МАКСИМУМ шейку поки падає
          self.shake_frames = 12
          # Багато вибухів поки летить
          if random.random() < 0.35:
            ex = Explosion((
              self.boss.rect.centerx + random.randint(-100, 100),
              self.boss.rect.centery + random.randint(-80, 80)
            ))
            self.all_sprites.add(ex)
            if random.random() < 0.5:
              self.play_sound('endgame')

        # Перевірка — бос випав
        if self.boss.rect.top > HEIGHT:
          self.boss.kill()
          self.boss = None
          self.win_text_started_at = pygame.time.get_ticks()
          if self.win_mango:
            self.win_mango.kill()
            self.win_mango = None
      return

    if self.state == "BOSS_FIGHT":
      self.player.update()
      if self.boss:
        self.boss.update(self.player.rect.center)
        for atk in self.boss.consume_attacks():
          self.boss_attacks.add(atk)
          self.all_sprites.add(atk)
      self.spawn_boss_items()
      # швидкість предметів росте з фазою
      item_speed = 7.5 + (self.boss.phase if self.boss else 1) * 1.2
      self.items_group.update(item_speed)
      self.projectiles.update()
      self.boss_attacks.update()
      self.check_boss_collisions()
      if self.shake_frames > 0:
        self.shake_frames -= 1
      return

    if self.state == "FINALE":
      if self.first_explosion and not self.first_explosion.finished:
        self.first_explosion.update()
        if self.first_explosion.current_frame >= 14 and not self.player_launched:
          self.player.set_dead()
          self.player_launched = True

      if self.player_launched and self.player.alive():
        self.player.update_fall()
        if self.player.fall_velocity > 0 and self.player.rect.top > HEIGHT - 50:
          self.second_explosion = Explosion(self.player.rect.center)
          self.all_sprites.add(self.second_explosion)
          self.player.kill()

      if self.second_explosion and not self.second_explosion.finished:
        self.second_explosion.update()
        if self.second_explosion.finished:
          self.state = "GAME_OVER"

      return

    self.player.update()

    if not self.boss_mode:
      self.dirt_drain = 0.06 + (self.score // 100) * 0.02
      self.dirt_health -= self.dirt_drain

    if self.dirt_health <= 0:
      self.start_death_sequence(with_boss=False)
      return

    if self.score >= 1000 and not self.mango_mode and not self.boss_mode:
      self.boss_mode = True
      self.boss_timer_start = pygame.time.get_ticks()
      pygame.mixer.music.stop()
      for item in self.items_group: item.kill()
      self.player.current_lane = 1
      self.player.rect.centerx = self.lanes[1]
      self.player.hitbox.center = self.player.rect.center

    if not self.boss_mode:
      self.spawn_items()
      self.items_group.update(self.fall_speed)
    else:
      time_passed = (pygame.time.get_ticks() - self.boss_timer_start) / 1000
      if time_passed >= 1.0 and self.boss_bomb is None:
        self.boss_bomb = BossBomb()
        self.all_sprites.add(self.boss_bomb)
        self.play_sound('endgame')

      if self.boss_bomb:
        self.boss_bomb.update(self.fall_speed)

    self.check_collisions()

  def draw(self):
    if self.state == "QUIZ":
      self.ui.draw_quiz(self.quiz_choice)
    elif self.state in ("BOSS_FIGHT", "GAME_WIN"):
      # Максимум шейку у фазі падіння боса
      shake_amp = 6
      if self.state == "GAME_WIN" and self.win_phase == 'falling':
        shake_amp = 18
      ox = random.randint(-shake_amp, shake_amp) if self.shake_frames > 0 else 0
      oy = random.randint(-shake_amp, shake_amp) if self.shake_frames > 0 else 0

      self.screen.blit(self.assets.boss_bg, (ox, oy))

      play_top, play_bot = 130, HEIGHT - 60
      n = len(self.lanes) if self.lanes else 3
      lane_h = (play_bot - play_top) // n
      lane_surf = pygame.Surface((self.arena_width, 2), pygame.SRCALPHA)
      lane_surf.fill((255, 200, 100, 50))
      for i in range(1, n):
        self.screen.blit(lane_surf, (ox, play_top + lane_h * i + oy))

      # rage overlay у фазі 3
      if self.boss and self.boss.phase == 3:
        rage = pygame.Surface((self.arena_width, HEIGHT), pygame.SRCALPHA)
        pulse = abs(__import__('math').sin(pygame.time.get_ticks() / 220.0)) * 40
        rage.fill((180, 0, 0, int(25 + pulse)))
        self.screen.blit(rage, (0, 0))

      for sprite in self.all_sprites:
        self.screen.blit(sprite.image, (sprite.rect.x + ox, sprite.rect.y + oy))

      # Лазер з боса (один промінь з точки між очима)
      if self.boss and self.boss.laser_state != 'idle':
        origin = self.boss.laser_origin()
        start = (origin[0] + ox, origin[1] + oy)
        end = (self.arena_width + ox, self.boss.laser_lane_y + oy)
        eyes = [self.boss.eye_pos('left'), self.boss.eye_pos('right')]
        eyes = [(ex + ox, ey + oy) for ex, ey in eyes]

        if self.boss.laser_state == 'telegraph':
          blink_on = (pygame.time.get_ticks() // 90) % 2 == 0
          color = (255, 220, 0) if blink_on else (160, 130, 0)
          import math as _m
          dx, dy = end[0] - start[0], end[1] - start[1]
          dist = max(1.0, _m.hypot(dx, dy))
          ux, uy = dx / dist, dy / dist
          pos = 0
          while pos < dist:
            sx, sy = start[0] + ux * pos, start[1] + uy * pos
            seg_end = min(pos + 12, dist)
            exx, eyy = start[0] + ux * seg_end, start[1] + uy * seg_end
            pygame.draw.line(self.screen, color, (sx, sy), (exx, eyy), 3)
            pos += 22
        else:  # active
          glow = pygame.Surface((self.arena_width + 40, HEIGHT), pygame.SRCALPHA)
          for w, a in [(22, 50), (16, 100), (10, 160)]:
            pygame.draw.line(glow, (255, 40, 40, a), start, end, w)
          pygame.draw.line(glow, (255, 110, 110, 240), start, end, 6)
          pygame.draw.line(glow, (255, 230, 230, 245), start, end, 3)
          # Вогники на ОБОХ очах — ефект "заряджених очей"
          for ex, ey in eyes:
            pygame.draw.circle(glow, (255, 255, 255, 230), (ex, ey), 6)
            pygame.draw.circle(glow, (255, 100, 100, 200), (ex, ey), 10, 2)
          self.screen.blit(glow, (0, 0))
      self.ui.draw_boss_hud(self.score, self.lives, self.mango_ammo,
                            self.boss.hp if self.boss else 0,
                            self.boss.max_hp if self.boss else 10,
                            self.arena_width,
                            self.boss.phase if self.boss else 1)
      if self.state == "GAME_WIN" and self.boss is None:
        elapsed = pygame.time.get_ticks() - self.win_text_started_at if self.win_text_started_at else 0
        self.ui.draw_game_win(self.score, self.arena_width, None, elapsed)
    else:
      self.screen.blit(self.assets.bg_img, (0, 0))

      lane_surf = pygame.Surface((2, HEIGHT - 80), pygame.SRCALPHA)
      lane_surf.fill((255, 255, 255, 35))
      self.screen.blit(lane_surf, (LANE_WIDTH, 80))
      self.screen.blit(lane_surf, (LANE_WIDTH * 2, 80))

      self.all_sprites.draw(self.screen)

      if self.state != "GAME_OVER":
        self.ui.draw_hud(self.score, self.dirt_health, self.lives, self.mangoes_caught)
      else:
        self.ui.draw_game_over(self.score)

    pygame.display.flip()

  def run(self):
    while self.running:
      self.handle_events()
      self.update()
      self.draw()
      self.clock.tick(FPS)