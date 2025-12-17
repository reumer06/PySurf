import pygame
from os.path import join
import math
import random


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
        wave_rect = pygame.FRect(1540, 0, 180, 180)
        self.wave = objects_image.subsurface(wave_rect)

        self.waves = []
        self.last_wave_time = 0
        self.wave_spawn_delay = 0.5
        self.max_waves = 20

    def update(self, dx, dy, player_world_x, player_world_y):
        self.offset_x += dx
        self.offset_y += dy

        current_time = pygame.time.get_ticks() / 1000.0
        if current_time - self.last_wave_time >= self.wave_spawn_delay:
            self.spawn_waves(current_time, player_world_x, player_world_y)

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
        self.sprite_rect = pygame.FRect(sprite_x, sprite_y, width, height)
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
            rect = pygame.FRect(self.world_x, self.world_y, self.width, self.height)
            shrink_x = rect.width * self.shrink_factor
            shrink_y = rect.height * self.shrink_factor
            rect.inflate_ip(-shrink_x, -shrink_y)
            self.collision_rect = rect
        return self.collision_rect


class Animations:
    def __init__(self, image, sprite_x1, sprite_y1, width1, height1, sprite_x2, sprite_y2, width2, height2, world_x, world_y, shrink_factor=0.2):
        self.sprite_rect1 = pygame.FRect(sprite_x1, sprite_y1, width1, height1)
        self.frame1 = image.subsurface(self.sprite_rect1).convert_alpha()
        self.sprite_rect2 = pygame.FRect(sprite_x2, sprite_y2, width2, height2)
        self.frame2 = image.subsurface(self.sprite_rect2).convert_alpha()
        self.world_x = world_x
        self.world_y = world_y
        self.width = max(width1, width2)
        self.height = max(height1, height2)
        self.shrink_factor = shrink_factor
        self.collision_rect = None
        self.animation_speed = 300
        self.last_frame_time = 0
        self.current_frame = 0
    
    def draw(self, screen, offset_x, offset_y):
        screen_x = self.world_x - offset_x
        screen_y = self.world_y - offset_y
        if -self.width < screen_x < screen.get_width() and -self.height < screen_y < screen.get_height():
            current_time = pygame.time.get_ticks()
            if current_time - self.last_frame_time >= self.animation_speed:
                self.current_frame = 1 - self.current_frame
                self.last_frame_time = current_time
            
            if self.current_frame == 0:
                screen.blit(self.frame1, (screen_x, screen_y))
            else:
                screen.blit(self.frame2, (screen_x, screen_y))
    
    def get_rect(self):
        if self.collision_rect is None:
            rect = pygame.FRect(self.world_x, self.world_y, self.width, self.height)
            shrink_x = rect.width * self.shrink_factor
            shrink_y = rect.height * self.shrink_factor
            rect.inflate_ip(-shrink_x, -shrink_y)
            self.collision_rect = rect
        return self.collision_rect


class Player:
    def __init__(self, image_path, sprite_x, sprite_y, sprite_x2, sprite_y2, sprite_x3, sprite_y3, width, height, start_x, start_y):
        self.image = pygame.image.load(image_path).convert_alpha()
        
        self.sprite_rect = pygame.FRect(sprite_x, sprite_y, width, height)
        self.fish = self.image.subsurface(self.sprite_rect)
        
        self.sprite_rect2 = pygame.FRect(sprite_x2, sprite_y2, width, height)
        self.fish2 = self.image.subsurface(self.sprite_rect2)
        
        self.sprite_rect3 = pygame.FRect(sprite_x3, sprite_y3, width, height)
        self.fish3 = self.image.subsurface(self.sprite_rect3)
        
        self.ski_player_rect = pygame.FRect(576, 764, width, height)
        self.ski_player = self.image.subsurface(self.ski_player_rect)
        
        self.player_die_sprite_rect = pygame.FRect(384, 764, width, height)
        self.player_die = self.image.subsurface(self.player_die_sprite_rect)
        
        self.current_fish = self.fish
        self.rect = pygame.FRect(start_x, start_y, width, height)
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
        rect = pygame.FRect(self.world_x, self.world_y, self.rect.width, self.rect.height)
        shrink_x = rect.width * 0.2
        shrink_y = rect.height * 0.2
        rect.inflate_ip(-shrink_x, -shrink_y)
        return rect

class Features:
    def __init__(self, objects_image):
        self.objects_image = objects_image
        
    def hearts(self, screen, invincible=False, invincible_start_time=None):
        red_heart = self.objects_image.subsurface(pygame.FRect(0, 0, 24, 22)).convert_alpha()
        blank_heart = self.objects_image.subsurface(pygame.FRect(0, 25, 23, 20)).convert_alpha()
        
        if not hasattr(self, 'lives'):
            self.lives = 3
        
        heart_spacing = 30
        heart_x_start = 20
        heart_y = 20
        
        for i in range(3):
            x_pos = heart_x_start + (i * heart_spacing)
            if i < self.lives:
                screen.blit(red_heart, (x_pos, heart_y))
            elif i == self.lives and invincible and invincible_start_time:
                blink_speed = 150
                if (pygame.time.get_ticks() // blink_speed) % 2 == 0:
                    screen.blit(red_heart, (x_pos, heart_y))
                else:
                    screen.blit(blank_heart, (x_pos, heart_y))
            else:
                screen.blit(blank_heart, (x_pos, heart_y))
    
    def lose_life(self):
        if not hasattr(self, 'lives'):
            self.lives = 3
        if self.lives > 0:
            self.lives -= 1
        return self.lives
    
    def reset_lives(self):
        self.lives = 3


class Decorations:
    def __init__(self, image, sprite_x, sprite_y, width, height, world_x, world_y):
        self.image = image
        self.sprite_x = sprite_x
        self.sprite_y = sprite_y
        self.width = width
        self.height = height
        self.world_x = world_x
        self.world_y = world_y
        
        sprite_rect = pygame.FRect(sprite_x, sprite_y, width, height)
        self.sprite = image.subsurface(sprite_rect).convert_alpha()
    
    def draw(self, screen, offset_x, offset_y):
        screen_x = self.world_x - offset_x
        screen_y = self.world_y - offset_y
        screen.blit(self.sprite, (screen_x, screen_y))
    
    def get_rect(self):
        return pygame.FRect(self.world_x, self.world_y, self.width, self.height)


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
        self.invincible = False
        self.invincible_start_time = None
        self.invincible_duration = 2000
        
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
        self.decorations = {}
        
        self.object_spacing = 300
        self.island_spacing = 800
        self.decoration_spacing = 250
        self.spawn_radius = 1200
        self.last_spawn_pos = (0, 0)
        self.spawn_threshold = 150
        self.object_image = pygame.image.load(join('resources', 'surf', 'objects.png')).convert_alpha()
        self.show_scorecard = False
        self.pause_start_time = None
        self.pause_accumulated = 0
        self.show_game_over = False
        self.final_score = 0
        self.final_time = 0
        
        self.features = Features(self.object_image)
        
        self.mouse_control_enabled = True
        pygame.mouse.set_visible(True)
   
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

                if spawn_chance < 0.01:
                    temp_obj = Animations(self.object_image, 1805, 193, 35, 54, 1858, 197, 59, 59, world_x, world_y)
                elif spawn_chance < 0.03:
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
                
                if spawn_type >= 0.45:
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

                if spawn_type < 0.08:
                    island = Object(self.object_image, 385, 128, 191, 124, world_x, world_y, 0.3)
                elif spawn_type < 0.15:
                    island = Object(self.object_image, 772, 139, 182, 111, world_x, world_y, 0.3)
                elif spawn_type < 0.22:
                    island = Object(self.object_image, 575, 136, 190, 117, world_x, world_y, 0.3)
                elif spawn_type < 0.29:
                    island = Object(self.object_image, 388, 258, 116, 113, world_x, world_y, 0.3)
                elif spawn_type < 0.36:
                    island = Object(self.object_image, 514, 266, 121, 110, world_x, world_y, 0.3)
                elif spawn_type < 0.38:
                    island = Object(self.object_image,769,272,62,100,world_x,world_y,0.3)
                elif spawn_type < 0.40:
                    island = Object(self.object_image,833,265,63,104,world_x,world_y,0.3)
                elif spawn_type < 0.42:
                    island = Object(self.object_image,898,275,61,94,world_x,world_y,0.3)
                elif spawn_type < 0.43:
                    island = Object(self.object_image,834,405,61,93,world_x,world_y,0.3)
                elif spawn_type < 0.44:
                    island = Object(self.object_image,896,419,64,79,world_x,world_y,0.3)
                else:
                    island = Object(self.object_image, 641, 263, 123, 109, world_x, world_y, 0.3)
                
                collision = False
                for other_island in self.islands.values():
                    if island.get_rect().colliderect(other_island.get_rect()):
                        collision = True
                        break
                
                if not collision:
                    self.islands[grid_key] = island

    def spawn_decorations_around_player(self):
        player_grid_x = int(self.player.world_x // self.decoration_spacing)
        player_grid_y = int(self.player.world_y // self.decoration_spacing)
        spawn_range = int(self.spawn_radius // self.decoration_spacing) + 1

        keys_to_remove = [key for key in self.decorations.keys()
                        if abs(key[0] - player_grid_x) > spawn_range + 2
                        or abs(key[1] - player_grid_y) > spawn_range + 2]
        for key in keys_to_remove:
            del self.decorations[key]

        for grid_y in range(player_grid_y - spawn_range, player_grid_y + spawn_range + 1):
            for grid_x in range(player_grid_x - spawn_range, player_grid_x + spawn_range + 1):
                grid_key = (grid_x, grid_y)
                if grid_key in self.decorations:
                    continue

                rnd = random.Random((grid_x * 73856093) ^ (grid_y * 19349663) ^ 0xABCDEF01)
                spawn_chance = rnd.random()
                
                if spawn_chance >= 0.30:
                    continue

                cell_center_x = grid_x * self.decoration_spacing
                cell_center_y = grid_y * self.decoration_spacing
                jitter_x = rnd.randint(-self.decoration_spacing // 3, self.decoration_spacing // 3)
                jitter_y = rnd.randint(-self.decoration_spacing // 3, self.decoration_spacing // 3)
                world_x = cell_center_x + jitter_x
                world_y = cell_center_y + jitter_y

                dxp = world_x - self.player.world_x
                dyp = world_y - self.player.world_y
                if math.hypot(dxp, dyp) > self.spawn_radius:
                    continue
                if math.hypot(dxp, dyp) < 100:
                    continue

                if spawn_chance < 0.075:
                    decoration = Decorations(self.object_image, 388, 385, 24, 30, world_x, world_y)
                elif spawn_chance < 0.15:
                    decoration = Decorations(self.object_image,450,392,27,22,world_x,world_y)
                elif spawn_chance < 0.225:
                    decoration = Decorations(self.object_image,480,395,31,19,world_x,world_y)
                else:
                    decoration = Decorations(self.object_image, 418, 392, 28, 21, world_x, world_y)
                
                self.decorations[grid_key] = decoration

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
        self.decorations = {}
        self.last_spawn_pos = (0, 0)
        self.death_time = None
        self.player_speed = 0
        self.score = 0
        self.game_start_time = None
        self.show_scorecard = False
        self.pause_start_time = None
        self.pause_accumulated = 0
        self.invincible = False
        self.invincible_start_time = None
        self.features.reset_lives()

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
    
    def get_mouse_input(self):
        if not self.mouse_control_enabled:
            return 0, False, False
        
        mouse_x, mouse_y = pygame.mouse.get_pos()
        left_third = self.WINDOW_WIDTH // 3
        right_third = 2 * self.WINDOW_WIDTH // 3
        
        if mouse_x < left_third:
            return -5, True, False
        elif mouse_x > right_third:
            return 5, False, True
        else:
            return 0, False, False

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
    
    def draw_game_over_screen(self):
        overlay = pygame.Surface((self.WINDOW_WIDTH, self.WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))

        title_font = pygame.font.SysFont('Arial', 72, bold=True)
        body_font = pygame.font.SysFont('Arial', 48)
        button_font = pygame.font.SysFont('Arial', 40, bold=True)

        center_x = self.WINDOW_WIDTH // 2
        center_y = self.WINDOW_HEIGHT // 2

        game_over_text = title_font.render('GAME OVER', True, (255, 100, 100))
        game_over_rect = game_over_text.get_rect(center=(center_x, center_y - 150))
        self.screen.blit(game_over_text, game_over_rect)

        score_text = body_font.render(f'Score: {self.final_score}', True, (255, 255, 255))
        score_rect = score_text.get_rect(center=(center_x, center_y - 50))
        self.screen.blit(score_text, score_rect)

        time_text = body_font.render(f'Time: {self.final_time}s', True, (255, 255, 255))
        time_rect = time_text.get_rect(center=(center_x, center_y + 20))
        self.screen.blit(time_text, time_rect)

        button_width = 250
        button_height = 70
        button_spacing = 50

        play_again_rect = pygame.FRect(center_x - button_width - button_spacing // 2, center_y + 120, button_width, button_height)
        exit_rect = pygame.FRect(center_x + button_spacing // 2, center_y + 120, button_width, button_height)

        mouse_pos = pygame.mouse.get_pos()
        play_again_hover = play_again_rect.collidepoint(mouse_pos)
        exit_hover = exit_rect.collidepoint(mouse_pos)

        play_again_color = (100, 200, 100) if play_again_hover else (70, 150, 70)
        exit_color = (200, 100, 100) if exit_hover else (150, 70, 70)

        pygame.draw.rect(self.screen, play_again_color, play_again_rect, border_radius=10)
        pygame.draw.rect(self.screen, exit_color, exit_rect, border_radius=10)

        play_again_text = button_font.render('PLAY AGAIN', True, (255, 255, 255))
        play_again_text_rect = play_again_text.get_rect(center=play_again_rect.center)
        self.screen.blit(play_again_text, play_again_text_rect)

        exit_text = button_font.render('EXIT', True, (255, 255, 255))
        exit_text_rect = exit_text.get_rect(center=exit_rect.center)
        self.screen.blit(exit_text, exit_text_rect)

        return play_again_rect, exit_rect
    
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
                elif event.type == pygame.MOUSEBUTTONDOWN and self.show_game_over:
                    mouse_pos = pygame.mouse.get_pos()
                    button_width = 200
                    button_height = 60
                    button_spacing = 40
                    center_x = self.WINDOW_WIDTH // 2
                    center_y = self.WINDOW_HEIGHT // 2
                    play_again_rect = pygame.FRect(center_x - button_width - button_spacing // 2, center_y + 120, button_width, button_height)
                    exit_rect = pygame.FRect(center_x + button_spacing // 2, center_y + 120, button_width, button_height)
                    if play_again_rect.collidepoint(mouse_pos):
                        self.show_game_over = False
                        self.restart_game()
                    elif exit_rect.collidepoint(mouse_pos):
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
            else:
                mouse_dx, mouse_left, mouse_right = self.get_mouse_input()
                if mouse_dx != 0 or mouse_left or mouse_right:
                    dx = mouse_dx
                    moving_left = mouse_left
                    moving_right = mouse_right

            scroll_dx, scroll_dy = self.player.update(
                dx, dy,
                self.WINDOW_WIDTH, self.WINDOW_HEIGHT,
                moving_left, moving_right,
                is_paused,
                dt
            )

            if not is_paused:
                self.background.update(scroll_dx, scroll_dy, self.player.world_x, self.player.world_y)
                self.spawn_islands_around_player()
                self.spawn_objects_around_player()
                self.spawn_decorations_around_player()
                
                if self.game_start_time is not None and not self.player.is_dead:
                    elapsed_time = self.get_elapsed_time_seconds()
                    self.score = int(elapsed_time)

                if self.invincible and self.invincible_start_time:
                    if pygame.time.get_ticks() - self.invincible_start_time >= self.invincible_duration:
                        self.invincible = False
                        self.invincible_start_time = None

                if self.check_collisions() and not self.player.is_dead and not self.invincible:
                    remaining_lives = self.features.lose_life()
                    self.invincible = True
                    self.invincible_start_time = pygame.time.get_ticks()
                    if remaining_lives == 0:
                        self.player.die()
                        self.death_time = pygame.time.get_ticks()
                        self.final_score = self.score
                        self.final_time = int(self.get_elapsed_time_seconds())

            if self.player.is_dead and self.death_time and not self.show_game_over:
                elapsed_time = (pygame.time.get_ticks() - self.death_time) / 1000.0
                if elapsed_time >= 2:
                    self.show_game_over = True

            self.screen.fill("#08c2df")
            self.background.draw(self.screen, self.player.world_x, self.player.world_y)
            for island in self.islands.values():
                island.draw(self.screen, self.background.offset_x, self.background.offset_y)
            for decoration in self.decorations.values():
                decoration.draw(self.screen, self.background.offset_x, self.background.offset_y)
            for obj in self.objects.values():
                obj.draw(self.screen, self.background.offset_x, self.background.offset_y)

            if self.invincible and not self.player.is_dead:
                blink_speed = 150
                if (pygame.time.get_ticks() // blink_speed) % 2 == 0:
                    self.player.draw(self.screen)
            else:
                self.player.draw(self.screen)
            
            self.features.hearts(self.screen, self.invincible, self.invincible_start_time)
            
            self.font = pygame.font.SysFont("verdana", 24)

            capsule_x = self.WINDOW_WIDTH // 2 - 60
            capsule_y = 10
            capsule_width = 120
            capsule_height = 40
            capsule_radius = capsule_height // 2

            progress = min(self.score / 60.0, 0.5)

            capsule_rect = pygame.FRect(capsule_x, capsule_y, capsule_width, capsule_height)
            pygame.draw.rect(self.screen, (200, 200, 200), capsule_rect, border_radius=capsule_radius)

            if progress > 0:
                margin = 6
                inner_width = capsule_width - margin * 2
                inner_height = capsule_height - margin * 2
                fill_width = int(inner_width * progress)
                fill_rect = pygame.FRect(capsule_x + margin, capsule_y + margin, fill_width, inner_height)
                pygame.draw.rect(self.screen, (255, 220, 0), fill_rect, border_radius=capsule_radius - margin)

            pygame.draw.rect(self.screen, (80, 80, 80), capsule_rect, 3, border_radius=capsule_radius)

            score_text = self.font.render(str(self.score), True, (0, 0, 0))
            text_rect = score_text.get_rect(center=(capsule_x + capsule_width // 2, capsule_y + capsule_height // 2))
            self.screen.blit(score_text, text_rect)

            if self.show_scorecard:
                self.draw_scorecard()
            
            if self.show_game_over:
                self.draw_game_over_screen()

            
            pygame.display.flip()

        pygame.quit()


game = Game()
game.run()
