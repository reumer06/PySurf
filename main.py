import pygame
from os.path import join
import math
import random
import json
import os

pygame.mixer.pre_init(44100, -16, 2, 512)


class Background:
    def __init__(self, image_path, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.background = pygame.transform.scale(
            pygame.image.load(image_path).convert_alpha(),
            (self.screen_width, self.screen_height)
        )
        self.offset_x = 0
        self.offset_y = 0

        objects_image = pygame.image.load(join('resources', 'surf', 'objects.png')).convert_alpha()
        wave_rect = pygame.Rect(1540, 0, 180, 180)
        self.wave = objects_image.subsurface(wave_rect)

        self.waves = []
        self.last_wave_time = 0
        self.wave_spawn_delay = 0.5
        self.max_waves = 20

        swap_rect = pygame.Rect(1725, 0, 193, 128)
        self.swap_surface = objects_image.subsurface(swap_rect)
        self.swap_width = swap_rect.width
        self.swap_height = swap_rect.height
        self.swamps = {}
        self.swamp_spacing = 1000
        self.spawn_radius = 1200

    def update(self, dx, dy, player_world_x, player_world_y, game_objects=None, game_islands=None):
        self.offset_x += dx
        self.offset_y += dy

        current_time = pygame.time.get_ticks() / 1000.0
        if current_time - self.last_wave_time >= self.wave_spawn_delay:
            self.spawn_waves(current_time, player_world_x, player_world_y)

        self.spawn_swamps_around_player(player_world_x, player_world_y, game_objects, game_islands)

        for wave in self.waves:
            wave['x'] += wave['vx']
            wave['y'] += wave['vy']
            wave['alpha'] = max(0, wave['alpha'] - 2)

    def spawn_waves(self, current_time, player_world_x, player_world_y):
        for _ in range(4):
            wave_x = player_world_x + random.randint(-600, 600)
            wave_y = player_world_y + random.randint(-400, 400)
            self.waves.append({
                'x': wave_x,
                'y': wave_y,
                'vx': random.uniform(-0.5, 0.5),
                'vy': random.uniform(-0.2, 0.2),
                'alpha': 255,
                'scale': random.uniform(0.8, 1.2),
                'spawn_time': current_time
            })

        if len(self.waves) > self.max_waves:
            self.waves = self.waves[-self.max_waves:]

        self.last_wave_time = current_time

    def spawn_swamps_around_player(self, player_world_x, player_world_y, game_objects=None, game_islands=None):
        player_grid_x = int(player_world_x // self.swamp_spacing)
        player_grid_y = int(player_world_y // self.swamp_spacing)
        spawn_range = int(self.spawn_radius // self.swamp_spacing) + 1

        keys_to_remove = [key for key in self.swamps.keys()
                        if abs(key[0] - player_grid_x) > spawn_range + 2
                        or abs(key[1] - player_grid_y) > spawn_range + 2]
        for key in keys_to_remove:
            del self.swamps[key]

        for grid_y in range(player_grid_y - spawn_range, player_grid_y + spawn_range + 1):
            for grid_x in range(player_grid_x - spawn_range, player_grid_x + spawn_range + 1):
                grid_key = (grid_x, grid_y)
                if grid_key in self.swamps:
                    continue

                rnd = random.Random((grid_x * 73856093) ^ (grid_y * 19349663) ^ 0xABCDEF12)
                spawn_chance = rnd.random()
                
                if spawn_chance >= 0.12:
                    continue

                cell_center_x = grid_x * self.swamp_spacing
                cell_center_y = grid_y * self.swamp_spacing
                jitter_x = rnd.randint(-self.swamp_spacing // 4, self.swamp_spacing // 4)
                jitter_y = rnd.randint(-self.swamp_spacing // 4, self.swamp_spacing // 4)
                world_x = cell_center_x + jitter_x
                world_y = cell_center_y + jitter_y

                dxp = world_x - player_world_x
                dyp = world_y - player_world_y
                if math.hypot(dxp, dyp) > self.spawn_radius:
                    continue
                if math.hypot(dxp, dyp) < 300:
                    continue

                swamp_rect = pygame.Rect(world_x, world_y, self.swap_width, self.swap_height)

                collision = False
                if game_objects:
                    for obj in game_objects.values():
                        if swamp_rect.colliderect(obj.get_rect()):
                            collision = True
                            break
                
                if not collision and game_islands:
                    for island in game_islands.values():
                        if swamp_rect.colliderect(island.get_rect()):
                            collision = True
                            break
                
                if not collision:
                    for other_swamp in self.swamps.values():
                        other_rect = pygame.Rect(other_swamp['x'], other_swamp['y'], self.swap_width, self.swap_height)
                        if swamp_rect.colliderect(other_rect):
                            collision = True
                            break
                
                if not collision:
                    self.swamps[grid_key] = {'x': world_x, 'y': world_y}

    def draw(self, screen, player_world_x, player_world_y):
        bg_width = self.background.get_width()
        bg_height = self.background.get_height()
        
        offset_x = self.offset_x % bg_width
        offset_y = self.offset_y % bg_height
        
        screen.blit(self.background, (-offset_x, -offset_y))
        if offset_x > 0:
            screen.blit(self.background, (bg_width - offset_x, -offset_y))
        if offset_y > 0:
            screen.blit(self.background, (-offset_x, bg_height - offset_y))
        if offset_x > 0 and offset_y > 0:
            screen.blit(self.background, (bg_width - offset_x, bg_height - offset_y))
        
        screen_width = screen.get_width()
        screen_height = screen.get_height()
        current_time = pygame.time.get_ticks() / 1000.0

        for swap in self.swamps.values():
            screen_x = swap['x'] - self.offset_x
            screen_y = swap['y'] - self.offset_y
            if -self.swap_width < screen_x < screen_width + self.swap_width and -self.swap_height < screen_y < screen_height + self.swap_height:
                screen.blit(self.swap_surface, (screen_x, screen_y))
        
        for wave in self.waves:
            screen_x = wave['x'] - self.offset_x
            screen_y = wave['y'] - self.offset_y
            
            if -200 < screen_x < screen_width + 200 and -200 < screen_y < screen_height + 200:
                ripple_offset = math.sin(current_time * 4 + wave['x'] * 0.01) * 2
                screen_y += ripple_offset
                
                if not hasattr(wave, 'cached_surface') or wave.get('last_scale') != wave['scale'] or wave.get('last_alpha') != wave['alpha']:
                    scaled_wave = pygame.transform.scale(self.wave, (
                        int(180 * wave['scale']),
                        int(180 * wave['scale'])
                    ))
                    scaled_wave.set_alpha(wave['alpha'])
                    wave['cached_surface'] = scaled_wave
                    wave['last_scale'] = wave['scale']
                    wave['last_alpha'] = wave['alpha']
                
                screen.blit(wave['cached_surface'], (screen_x - 90, screen_y - 90))


class Object:
    def __init__(self, image, sprite_x, sprite_y, width, height, world_x, world_y, shrink_factor=0.2):
        self.sprite_rect = pygame.Rect(sprite_x, sprite_y, width, height)
        self.one = image.subsurface(self.sprite_rect).convert_alpha()
        self.world_x = world_x
        self.world_y = world_y
        self.width = width
        self.height = height
        self.shrink_factor = shrink_factor
        self.collision_rect = None
    
    def draw(self, screen, offset_x, offset_y):
        screen_x = self.world_x - offset_x
        screen_y = self.world_y - offset_y
        if -self.width < screen_x < screen.get_width() and -self.height < screen_y < screen.get_height():
            screen.blit(self.one, (screen_x, screen_y))
    
    def get_rect(self):
        if self.collision_rect is None:
            rect = pygame.Rect(self.world_x, self.world_y, self.width, self.height)
            shrink_x = int(rect.width * self.shrink_factor)
            shrink_y = int(rect.height * self.shrink_factor)
            rect.inflate_ip(-shrink_x, -shrink_y)
            self.collision_rect = rect
        return self.collision_rect


class Player:
    def __init__(self, image_path, sprite_x, sprite_y, sprite_x2, sprite_y2, sprite_x3, sprite_y3, width, height, start_x, start_y):
        self.image = pygame.image.load(image_path).convert_alpha()
        
        self.sprite_rect = pygame.Rect(sprite_x, sprite_y, width, height)
        self.fish = self.image.subsurface(self.sprite_rect)
        
        self.sprite_rect2 = pygame.Rect(sprite_x2, sprite_y2, width, height)
        self.fish2 = self.image.subsurface(self.sprite_rect2)
        
        self.sprite_rect3 = pygame.Rect(sprite_x3, sprite_y3, width, height)
        self.fish3 = self.image.subsurface(self.sprite_rect3)
        
        self.ski_player_rect = pygame.Rect(576, 764, width, height)
        self.ski_player = self.image.subsurface(self.ski_player_rect)
        
        self.player_die_sprite_rect = pygame.Rect(384, 764, width, height)
        self.player_die = self.image.subsurface(self.player_die_sprite_rect)
        
        self.current_fish = self.fish
        self.rect = pygame.Rect(start_x, start_y, width, height)
        self.world_x = start_x
        self.world_y = start_y
        self.is_dead = False
   
    def draw(self, screen):
        screen.blit(self.current_fish, (self.rect.x, self.rect.y))
   
    def update(self, dx, dy, screen_width, screen_height, moving_left, moving_right, is_paused, dt):
        if self.is_dead:
            return 0, 0
        
        if is_paused:
            self.current_fish = self.ski_player
            return 0, 0  
        elif moving_left:
            self.current_fish = self.fish2
        elif moving_right:
            self.current_fish = self.fish3
        else:
            self.current_fish = self.fish
        
        if dx != 0 and dy != 0:
            dx = dx / math.sqrt(2)
            dy = dy / math.sqrt(2)
       
        self.world_x += dx
        self.world_y += dy
        
        edge_threshold_x = screen_width // 3
        edge_threshold_y = screen_height // 3
        
        scroll_dx = 0
        scroll_dy = 0
        
        if self.rect.x < edge_threshold_x and dx < 0:
            scroll_dx = dx
        elif self.rect.x > screen_width - edge_threshold_x and dx > 0:
            scroll_dx = dx
        else:
            self.rect.x += dx
            
        if self.rect.y < edge_threshold_y and dy < 0:
            scroll_dy = dy
        elif self.rect.y > screen_height - edge_threshold_y and dy > 0:
            scroll_dy = dy
        else:
            self.rect.y += dy
       
        if self.rect.x < 0:
            self.rect.x = 0
        if self.rect.x + self.rect.width > screen_width:
            self.rect.x = screen_width - self.rect.width
        if self.rect.y < 0:
            self.rect.y = 0
        if self.rect.y + self.rect.height > screen_height:
            self.rect.y = screen_height - self.rect.height
            
        return scroll_dx, scroll_dy
    
    def die(self):
        self.is_dead = True
        self.current_fish = self.player_die
    
    def get_rect(self):
        rect = pygame.Rect(self.world_x, self.world_y, self.rect.width, self.rect.height)
        shrink_x = int(rect.width * 0.2)
        shrink_y = int(rect.height * 0.2)
        rect.inflate_ip(-shrink_x, -shrink_y)
        return rect


class Game:
    def __init__(self):
        pygame.init()
        
        display_info = pygame.display.Info()
        self.WINDOW_WIDTH = display_info.current_w
        self.WINDOW_HEIGHT = display_info.current_h
        
        self.player_speed = 0
        self.max_player_speed = 5
        self.acceleration = 0.07    
        self.screen = pygame.display.set_mode((self.WINDOW_WIDTH, self.WINDOW_HEIGHT), pygame.FULLSCREEN | pygame.HWSURFACE | pygame.DOUBLEBUF)
        pygame.display.set_caption('Py Surf')
        self.clock = pygame.time.Clock()
        self.running = True
        self.death_time = None
        
        self.score = 0
        self.game_start_time = None
        self.font = pygame.font.Font(None, 36)
       
        self.background = Background(
            join('resources', 'surf', 'bg.png'),
            self.WINDOW_WIDTH, self.WINDOW_HEIGHT
        )
        self.player = Player(
            join('resources', 'ski', 'player.png'),
            sprite_x=192,
            sprite_y=764,
            sprite_x2=64,
            sprite_y2=764,
            sprite_x3=320,
            sprite_y3=764,
            width=64,
            height=64,
            start_x=self.WINDOW_WIDTH // 2 - 32,
            start_y=200
        )
        self.objects = {}
        self.islands = {}
        
        self.object_spacing = 300
        self.island_spacing = 800
        self.spawn_radius = 1200
        self.last_spawn_pos = (0, 0)
        self.spawn_threshold = 150
        self.object_image = pygame.image.load(join('resources', 'surf', 'objects.png')).convert_alpha()
        self.show_scorecard = False
        self.pause_start_time = None
        self.pause_accumulated = 0
   
    def spawn_objects_around_player(self):
        player_grid_x = int(self.player.world_x // self.object_spacing)
        player_grid_y = int(self.player.world_y // self.object_spacing)
        spawn_range = int(self.spawn_radius // self.object_spacing)

        keys_to_remove = [key for key in self.objects.keys()
                        if abs(key[0] - player_grid_x) > spawn_range + 2
                        or abs(key[1] - player_grid_y) > spawn_range + 2]
        for key in keys_to_remove:
            del self.objects[key]

        for grid_y in range(player_grid_y - spawn_range, player_grid_y + spawn_range + 1):
            for grid_x in range(player_grid_x - spawn_range, player_grid_x + spawn_range + 1):
                grid_key = (grid_x, grid_y)
                if grid_key in self.objects:
                    continue

                rnd = random.Random((grid_x * 73856093) ^ (grid_y * 19349663) ^ 0x9E3779B9)
                spawn_chance = rnd.random()
                
                if spawn_chance >= 0.51:
                    continue

                cell_center_x = grid_x * self.object_spacing
                cell_center_y = grid_y * self.object_spacing
                
                distance_ahead = cell_center_y - self.player.world_y
                if 100 < distance_ahead < 600 and rnd.random() < 0.4:
                    offset_range = 100
                    jitter_x = rnd.randint(-offset_range, offset_range)
                    jitter_y = 0
                else:
                    jitter_x = rnd.randint(-self.object_spacing // 3, self.object_spacing // 3)
                    jitter_y = rnd.randint(-self.object_spacing // 3, self.object_spacing // 3)
                
                world_x = cell_center_x + jitter_x
                world_y = cell_center_y + jitter_y

                dxp = world_x - self.player.world_x
                dyp = world_y - self.player.world_y
                if math.hypot(dxp, dyp) > self.spawn_radius:
                    continue
                if math.hypot(dxp, dyp) < self.object_spacing * 0.6:
                    continue

                if spawn_chance < 0.03:
                    temp_obj = Object(self.object_image, 128, 64, 64, 64, world_x, world_y)
                elif spawn_chance < 0.06:
                    temp_obj = Object(self.object_image, 386, 76, 60, 47, world_x, world_y)
                elif spawn_chance < 0.09:
                    temp_obj = Object(self.object_image, 449, 68, 65, 56, world_x, world_y)
                elif spawn_chance < 0.12:
                    temp_obj = Object(self.object_image, 512, 77, 63, 47, world_x, world_y)
                elif spawn_chance < 0.15:
                    temp_obj = Object(self.object_image, 572, 60, 66, 69, world_x, world_y)
                elif spawn_chance < 0.18:
                    temp_obj = Object(self.object_image, 641, 71, 62, 56, world_x, world_y)
                elif spawn_chance < 0.21:
                    temp_obj = Object(self.object_image, 701, 65, 55, 66, world_x, world_y)
                elif spawn_chance < 0.24:
                    temp_obj = Object(self.object_image, 382, 16, 64, 46, world_x, world_y)
                elif spawn_chance < 0.27:
                    temp_obj = Object(self.object_image, 518, 0, 48, 64, world_x, world_y)
                elif spawn_chance < 0.30:
                    temp_obj = Object(self.object_image, 584, 0, 51, 64, world_x, world_y)
                elif spawn_chance < 0.33:
                    temp_obj = Object(self.object_image, 453, 18, 58, 43, world_x, world_y)
                elif spawn_chance < 0.36:
                    temp_obj = Object(self.object_image, 645, 4, 62, 52, world_x, world_y)
                elif spawn_chance < 0.39:
                    temp_obj = Object(self.object_image, 708, 10, 51, 47, world_x, world_y)
                elif spawn_chance < 0.42:
                    temp_obj = Object(self.object_image, 768, 9, 60, 47, world_x, world_y)
                elif spawn_chance < 0.45:
                    temp_obj = Object(self.object_image, 832, 10, 62, 49, world_x, world_y)
                elif spawn_chance < 0.46:
                    temp_obj = Object(self.object_image, 3, 70, 56, 53, world_x, world_y)
                elif spawn_chance < 0.47:
                    temp_obj = Object(self.object_image, 65, 68, 60, 57, world_x, world_y)
                elif spawn_chance < 0.48:
                    temp_obj = Object(self.object_image, 192, 86, 61, 34, world_x, world_y)
                else:
                    temp_obj = Object(self.object_image, 900, 18, 51, 37, world_x, world_y)
                
                temp_rect = temp_obj.get_rect()

                collision = False
                for island in self.islands.values():
                    if temp_rect.colliderect(island.get_rect()):
                        collision = True
                        break
                
                if collision:
                    continue
                
                if any(temp_rect.colliderect(o.get_rect()) for o in self.objects.values()):
                    continue

                self.objects[grid_key] = temp_obj
    
    def spawn_islands_around_player(self):
        player_grid_x = int(self.player.world_x // self.island_spacing)
        player_grid_y = int(self.player.world_y // self.island_spacing)
        spawn_range = int(self.spawn_radius // self.island_spacing) + 1
        
        keys_to_remove = [key for key in self.islands.keys()
                        if abs(key[0] - player_grid_x) > spawn_range + 2
                        or abs(key[1] - player_grid_y) > spawn_range + 2]
        for key in keys_to_remove:
            del self.islands[key]

        for grid_y in range(player_grid_y - spawn_range, player_grid_y + spawn_range + 1):
            for grid_x in range(player_grid_x - spawn_range, player_grid_x + spawn_range + 1):
                grid_key = (grid_x, grid_y)
                if grid_key in self.islands:
                    continue

                rnd = random.Random((grid_x * 73856093) ^ (grid_y * 19349663) ^ 0x12345678)
                spawn_type = rnd.random()
                
                if spawn_type >= 0.27:
                    continue

                cell_center_x = grid_x * self.island_spacing
                cell_center_y = grid_y * self.island_spacing
                jitter_x = rnd.randint(-self.island_spacing // 4, self.island_spacing // 4)
                jitter_y = rnd.randint(-self.island_spacing // 4, self.island_spacing // 4)
                world_x = cell_center_x + jitter_x
                world_y = cell_center_y + jitter_y

                dxp = world_x - self.player.world_x
                dyp = world_y - self.player.world_y
                if math.hypot(dxp, dyp) > self.spawn_radius:
                    continue
                if math.hypot(dxp, dyp) < 300:
                    continue

                if spawn_type < 0.15:
                    island = Object(self.object_image, 385, 128, 191, 124, world_x, world_y, 0.3)
                elif spawn_type < 0.21:
                    island = Object(self.object_image, 772, 139, 182, 111, world_x, world_y, 0.3)
                else:
                    island = Object(self.object_image, 575, 136, 190, 117, world_x, world_y, 0.3)
                
                collision = False
                for other_island in self.islands.values():
                    if island.get_rect().colliderect(other_island.get_rect()):
                        collision = True
                        break
                
                if not collision:
                    self.islands[grid_key] = island

    def check_collisions(self):
        player_rect = self.player.get_rect()
        
        for obj in self.objects.values():
            obj_rect = obj.get_rect()
            dx = abs(player_rect.centerx - obj_rect.centerx)
            dy = abs(player_rect.centery - obj_rect.centery)
            
            if dx < 200 and dy < 200:
                if player_rect.colliderect(obj_rect):
                    return True
        
        for island in self.islands.values():
            island_rect = island.get_rect()
            dx = abs(player_rect.centerx - island_rect.centerx)
            dy = abs(player_rect.centery - island_rect.centery)
            
            if dx < 300 and dy < 300:
                if player_rect.colliderect(island_rect):
                    return True
        
        for island in self.islands.values():
            if player_rect.colliderect(island.get_rect()):
                return True
        
        return False
    
    def restart_game(self):
        self.player = Player(
            join('resources', 'ski', 'player.png'),
            sprite_x=192,
            sprite_y=764,
            sprite_x2=64,
            sprite_y2=764,
            sprite_x3=320,
            sprite_y3=764,
            width=64,
            height=64,
            start_x=self.WINDOW_WIDTH // 2 - 32,
            start_y=200
        )
        self.background = Background(
            join('resources', 'surf', 'bg.png'),
            self.WINDOW_WIDTH, self.WINDOW_HEIGHT
        )
        self.objects = {}
        self.islands = {}
        self.last_spawn_pos = (0, 0)
        self.death_time = None
        self.player_speed = 0
        self.score = 0
        self.game_start_time = None
        self.show_scorecard = False
        self.pause_start_time = None
        self.pause_accumulated = 0

    def get_elapsed_time_ms(self):
        if self.game_start_time is None:
            return 0
        current_ticks = pygame.time.get_ticks()
        paused_extra = 0
        if self.pause_start_time is not None:
            paused_extra = current_ticks - self.pause_start_time
        elapsed = current_ticks - self.game_start_time - self.pause_accumulated - paused_extra
        return max(0, elapsed)

    def get_elapsed_time_seconds(self):
        return self.get_elapsed_time_ms() / 1000.0

    def draw_scorecard(self):
        overlay = pygame.Surface((self.WINDOW_WIDTH, self.WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        body_font = pygame.font.Font(None, 40)
        hint_font = pygame.font.Font(None, 30)

        center_x = self.WINDOW_WIDTH // 2
        center_y = self.WINDOW_HEIGHT // 2

        score_value = body_font.render(f'Score: {self.score}', True, (235, 240, 255))
        score_rect = score_value.get_rect(center=(center_x, center_y - 30))
        self.screen.blit(score_value, score_rect)

        elapsed_seconds = int(self.get_elapsed_time_seconds())
        time_value = body_font.render(f'Time: {elapsed_seconds}s', True, (235, 240, 255))
        time_rect = time_value.get_rect(center=(center_x, center_y + 20))
        self.screen.blit(time_value, time_rect)

        hint = hint_font.render('Release W to resume surfing', True, (215, 225, 240))
        hint_rect = hint.get_rect(center=(center_x, center_y + 90))
        self.screen.blit(hint, hint_rect)
    
    def run(self):
        while self.running:
            dt = self.clock.tick(64) / 1000.0
            previously_paused = self.show_scorecard
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False

            keys = pygame.key.get_pressed()
            dx = 0
            moving_left = False
            moving_right = False
            is_paused = False

            if keys[pygame.K_w]:
                self.player_speed = 0
                dy = 0
                is_paused = True
            else:
                if self.player_speed < self.max_player_speed:
                    self.player_speed += self.acceleration
                dy = self.player_speed
                
                if self.game_start_time is None and not self.player.is_dead:
                    self.game_start_time = pygame.time.get_ticks()

            self.show_scorecard = is_paused
            if self.show_scorecard and not previously_paused:
                self.pause_start_time = pygame.time.get_ticks()
            elif not self.show_scorecard and previously_paused and self.pause_start_time is not None:
                if self.game_start_time is not None:
                    self.pause_accumulated += pygame.time.get_ticks() - self.pause_start_time
                self.pause_start_time = None

            if keys[pygame.K_a] and not keys[pygame.K_d]:
                dx = -5
                moving_left = True
            elif keys[pygame.K_d] and not keys[pygame.K_a]:
                dx = 5
                moving_right = True

            scroll_dx, scroll_dy = self.player.update(
                dx, dy,
                self.WINDOW_WIDTH, self.WINDOW_HEIGHT,
                moving_left, moving_right,
                is_paused,
                dt
            )

            if not is_paused:
                self.background.update(scroll_dx, scroll_dy, self.player.world_x, self.player.world_y, self.objects, self.islands)
                self.spawn_islands_around_player()
                self.spawn_objects_around_player()
                
                if self.game_start_time is not None and not self.player.is_dead:
                    elapsed_time = self.get_elapsed_time_seconds()
                    self.score = int(elapsed_time)

                if self.check_collisions() and not self.player.is_dead:
                    self.player.die()
                    self.death_time = pygame.time.get_ticks()

            if self.player.is_dead and self.death_time:
                elapsed_time = (pygame.time.get_ticks() - self.death_time) / 1000.0
                if elapsed_time >= 3:
                    self.restart_game()

            self.screen.fill("#08c2df")
            self.background.draw(self.screen, self.player.world_x, self.player.world_y)
            for island in self.islands.values():
                island.draw(self.screen, self.background.offset_x, self.background.offset_y)
            for obj in self.objects.values():
                obj.draw(self.screen, self.background.offset_x, self.background.offset_y)

            self.player.draw(self.screen)
            
            self.font = pygame.font.SysFont("verdana", 24)

            capsule_x = self.WINDOW_WIDTH // 2 - 60
            capsule_y = 10
            capsule_width = 120
            capsule_height = 40
            capsule_radius = capsule_height // 2

            progress = min(self.score / 60.0, 0.5)

            capsule_rect = pygame.Rect(capsule_x, capsule_y, capsule_width, capsule_height)
            pygame.draw.rect(self.screen, (200, 200, 200), capsule_rect, border_radius=capsule_radius)

            if progress > 0:
                margin = 6
                inner_width = capsule_width - margin * 2
                inner_height = capsule_height - margin * 2
                fill_width = int(inner_width * progress)
                fill_rect = pygame.Rect(capsule_x + margin, capsule_y + margin, fill_width, inner_height)
                pygame.draw.rect(self.screen, (255, 220, 0), fill_rect, border_radius=capsule_radius - margin)

            pygame.draw.rect(self.screen, (80, 80, 80), capsule_rect, 3, border_radius=capsule_radius)

            score_text = self.font.render(str(self.score), True, (0, 0, 0))
            text_rect = score_text.get_rect(center=(capsule_x + capsule_width // 2, capsule_y + capsule_height // 2))
            self.screen.blit(score_text, text_rect)

            if self.show_scorecard:
                self.draw_scorecard()

            
            pygame.display.flip()

        pygame.quit()


game = Game()
game.run()
