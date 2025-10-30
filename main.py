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
                wave_rect = pygame.Rect(1540, 0, 180, 180)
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

                for wave in self.waves:
                        wave['x'] += wave['vx']
                        wave['y'] += wave['vy']
                        wave['alpha'] = max(0, wave['alpha'] - 2)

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

                current_time = pygame.time.get_ticks() / 1000.0
                for wave in self.waves:
                        screen_x = wave['x'] - self.offset_x
                        screen_y = wave['y'] - self.offset_y

                        ripple_offset = math.sin(current_time * 4 + wave['x'] * 0.01) * 2
                        screen_y += ripple_offset

                        scaled_wave = pygame.transform.scale(self.wave, (
                                int(180 * wave['scale']),
                                int(180 * wave['scale'])
                        ))
                        scaled_wave.set_alpha(wave['alpha'])

                        screen.blit(scaled_wave, (screen_x - 90, screen_y - 90))


class Object:
        def __init__(self, image, sprite_x, sprite_y, width, height, world_x, world_y):
                self.sprite_rect = pygame.Rect(sprite_x, sprite_y, width, height)
                self.one = image.subsurface(self.sprite_rect)
                self.world_x = world_x
                self.world_y = world_y
                self.width = width
                self.height = height

        def draw(self, screen, offset_x, offset_y):
                screen_x = self.world_x - offset_x
                screen_y = self.world_y - offset_y
                screen.blit(self.one, (screen_x, screen_y))

        def get_rect(self):
                return pygame.Rect(self.world_x, self.world_y, self.width, self.height)


class Island:
        def __init__(self, image, sprite_x, sprite_y, width, height, world_x, world_y):
                self.sprite_rect = pygame.Rect(sprite_x, sprite_y, width, height)
                self.island = image.subsurface(self.sprite_rect)
                self.world_x = world_x
                self.world_y = world_y
                self.width = width
                self.height = height

        def draw(self, screen, offset_x, offset_y):
                screen_x = self.world_x - offset_x
                screen_y = self.world_y - offset_y
                screen.blit(self.island, (screen_x, screen_y))

        def get_rect(self):
                return pygame.Rect(self.world_x, self.world_y, self.width, self.height)


class Island1:
        def __init__(self, image, sprite_x, sprite_y, width, height, world_x, world_y):
                self.sprite_rect = pygame.Rect(sprite_x, sprite_y, width, height)
                self.island1 = image.subsurface(self.sprite_rect)
                self.world_x = world_x
                self.world_y = world_y
                self.width = width
                self.height = height

        def draw(self, screen, offset_x, offset_y):
                screen_x = self.world_x - offset_x
                screen_y = self.world_y - offset_y
                screen.blit(self.island1, (screen_x, screen_y))

        def get_rect(self):
                return pygame.Rect(self.world_x, self.world_y, self.width, self.height)


class StartingPoint:
        def __init__(self, image, sprite_x, sprite_y, width, height, world_x, world_y):
                self.sprite_rect = pygame.Rect(sprite_x, sprite_y, width, height)
                starting_point_surface = image.subsurface(self.sprite_rect)
                self.starting_point = pygame.transform.rotate(starting_point_surface, 180)
                self.world_x = world_x
                self.world_y = world_y
                self.width = width
                self.height = height

        def draw(self, screen, offset_x, offset_y):
                screen_x = self.world_x - offset_x
                screen_y = self.world_y - offset_y
                screen.blit(self.starting_point, (screen_x, screen_y))

        def get_rect(self):
                return pygame.Rect(self.world_x, self.world_y, self.width, self.height)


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

        def update(self, dx, dy, screen_width, screen_height, moving_left, moving_right, is_paused):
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
                self.WINDOW_WIDTH = 1200
                self.WINDOW_HEIGHT = 800
                self.player_speed = 0
                self.max_player_speed = 5
                self.acceleration = 0.07
                self.screen = pygame.display.set_mode((self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
                pygame.display.set_caption('Flash Fish')
                self.clock = pygame.time.Clock()
                self.running = True
                self.death_time = None

                self.score = 0
                self.game_start_time = None
                self.font = pygame.font.Font(None, 74)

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
                        start_x=self.WINDOW_WIDTH / 2,
                        start_y=50
                )

                self.objects = {}
                self.islands = {}
                self.islands_1 = {}

                self.object_spacing = 300
                self.island_spacing = 800
                self.spawn_radius = 1200
                self.last_spawn_pos = (0, 0)
                self.spawn_threshold = 150
                self.object_image = pygame.image.load(join('resources', 'surf', 'objects.png')).convert_alpha()

                self.starting_point_image = pygame.image.load(join('resources', 'ski', 'objects.png')).convert_alpha()
                self.init_starting_point()

        def init_starting_point(self):
                player_start_x = self.WINDOW_WIDTH / 2
                player_start_y = 50

                starting_point_width = 383
                starting_point_height = 256

                starting_point_x = player_start_x - starting_point_width / 2
                starting_point_y = player_start_y - starting_point_height + 80

                self.starting_point = StartingPoint(
                        self.starting_point_image,
                        sprite_x=0,
                        sprite_y=254,
                        width=starting_point_width,
                        height=starting_point_height,
                        world_x=starting_point_x,
                        world_y=starting_point_y
                )

        def spawn_objects_around_player(self):
                player_grid_x = int(self.player.world_x // self.object_spacing)
                player_grid_y = int(self.player.world_y // self.object_spacing)
                spawn_range = int(self.spawn_radius // self.object_spacing)

                keys_to_remove = [key for key in self.objects.keys()
                                  if abs(key[0] - player_grid_x) > spawn_range + 1
                                  or abs(key[1] - player_grid_y) > spawn_range + 1]
                for key in keys_to_remove:
                        del self.objects[key]

                for grid_y in range(player_grid_y - spawn_range, player_grid_y + spawn_range + 1):
                        for grid_x in range(player_grid_x - spawn_range, player_grid_x + spawn_range + 1):
                                grid_key = (grid_x, grid_y)
                                if grid_key in self.objects:
                                        continue

                                rnd = random.Random((grid_x * 73856093) ^ (grid_y * 19349663) ^ 0x9E3779B9)
                                if rnd.random() >= 0.08:
                                        continue

                                cell_center_x = grid_x * self.object_spacing
                                cell_center_y = grid_y * self.object_spacing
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

                                temp_obj = Object(self.object_image,
                                                  sprite_x=128, sprite_y=64,
                                                  width=64, height=64,
                                                  world_x=world_x, world_y=world_y)
                                temp_rect = temp_obj.get_rect()

                                collision = False
                                for island in list(self.islands.values()) + list(self.islands_1.values()):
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
                                  if abs(key[0] - player_grid_x) > spawn_range + 1
                                  or abs(key[1] - player_grid_y) > spawn_range + 1]
                for key in keys_to_remove:
                        del self.islands[key]

                keys_to_remove = [key for key in self.islands_1.keys()
                                  if abs(key[0] - player_grid_x) > spawn_range + 1
                                  or abs(key[1] - player_grid_y) > spawn_range + 1]
                for key in keys_to_remove:
                        del self.islands_1[key]

                for grid_y in range(player_grid_y - spawn_range, player_grid_y + spawn_range + 1):
                        for grid_x in range(player_grid_x - spawn_range, player_grid_x + spawn_range + 1):
                                grid_key = (grid_x, grid_y)
                                if grid_key in self.islands:
                                        continue

                                rnd = random.Random((grid_x * 73856093) ^ (grid_y * 19349663) ^ 0x12345678)
                                if rnd.random() >= 0.15:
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

                                island = Island(
                                        self.object_image,
                                        sprite_x=385,
                                        sprite_y=128,
                                        width=191,
                                        height=124,
                                        world_x=world_x,
                                        world_y=world_y
                                )

                                collision = False
                                for other_island in list(self.islands.values()) + list(self.islands_1.values()):
                                        if island.get_rect().colliderect(other_island.get_rect()):
                                                collision = True
                                                break

                                if not collision:
                                        self.islands[grid_key] = island

                for grid_y in range(player_grid_y - spawn_range, player_grid_y + spawn_range + 1):
                        for grid_x in range(player_grid_x - spawn_range, player_grid_x + spawn_range + 1):
                                grid_key = (grid_x, grid_y)
                                if grid_key in self.islands_1:
                                        continue

                                rnd = random.Random((grid_x * 19349663) ^ (grid_y * 73856093) ^ 0x87654321)
                                if rnd.random() >= 0.12:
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

                                island = Island1(
                                        self.object_image,
                                        sprite_x=575,
                                        sprite_y=136,
                                        width=190,
                                        height=117,
                                        world_x=world_x,
                                        world_y=world_y
                                )

                                collision = False
                                for other_island in list(self.islands.values()) + list(self.islands_1.values()):
                                        if island.get_rect().colliderect(other_island.get_rect()):
                                                collision = True
                                                break

                                if not collision:
                                        self.islands_1[grid_key] = island

        def check_collisions(self):
                player_rect = self.player.get_rect()

                if player_rect.colliderect(self.starting_point.get_rect()):
                        return True

                for obj in self.objects.values():
                        if player_rect.colliderect(obj.get_rect()):
                                return True

                for island in self.islands.values():
                        if player_rect.colliderect(island.get_rect()):
                                return True

                for island in self.islands_1.values():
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
                        start_x=self.WINDOW_WIDTH / 2,
                        start_y=50
                )
                self.background = Background(
                        join('resources', 'surf', 'bg.png'),
                        self.WINDOW_WIDTH, self.WINDOW_HEIGHT
                )
                self.objects = {}
                self.islands = {}
                self.islands_1 = {}
                self.last_spawn_pos = (0, 0)
                self.death_time = None
                self.player_speed = 0
                self.init_starting_point()
                self.score = 0
                self.game_start_time = None
                self.init_starting_point()
                self.score = 0
                self.game_start_time = None

        def run(self):
                while self.running:
                        for event in pygame.event.get():
                                if event.type == pygame.QUIT:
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
                                if self.game_start_time is None and not self.player.is_dead:
                                        self.game_start_time = pygame.time.get_ticks()

                                if self.player_speed < self.max_player_speed:
                                        self.player_speed += self.acceleration
                                dy = self.player_speed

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
                                is_paused
                        )

                        self.background.update(scroll_dx, scroll_dy, self.player.world_x, self.player.world_y)
                        self.spawn_islands_around_player()
                        self.spawn_objects_around_player()

                        if self.game_start_time is not None and not self.player.is_dead:
                                elapsed_time = (pygame.time.get_ticks() - self.game_start_time) / 1000.0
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

                        self.starting_point.draw(self.screen, self.background.offset_x, self.background.offset_y)

                        for island in self.islands.values():
                                island.draw(self.screen, self.background.offset_x, self.background.offset_y)
                        for island in self.islands_1.values():
                                island.draw(self.screen, self.background.offset_x, self.background.offset_y)
                        for obj in self.objects.values():
                                obj.draw(self.screen, self.background.offset_x, self.background.offset_y)

                        self.player.draw(self.screen)

                        score_text = self.font.render(f'Score: {self.score}', True, (255, 255, 255))
                        score_shadow = self.font.render(f'Score: {self.score}', True, (0, 0, 0))
                        self.screen.blit(score_shadow, (52, 52))
                        self.screen.blit(score_text, (50, 50))

                        pygame.display.flip()
                        self.clock.tick(60)

                pygame.quit()


game = Game()
game.run()