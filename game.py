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
            (self.screen_width, self.screen_height),
        )
        self.offset_x = 0
        self.offset_y = 0

        objects_image = pygame.image.load(
            join("resources", "surf", "objects.png")
        ).convert_alpha()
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
            wave["x"] += wave["vx"]
            wave["y"] += wave["vy"]
            wave["alpha"] = max(0, wave["alpha"] - 2)

    def spawn_waves(self, current_time, player_world_x, player_world_y):
        for _ in range(4):
            wave_x = player_world_x + random.randint(-600, 600)
            wave_y = player_world_y + random.randint(-400, 400)
            self.waves.append(
                {
                    "x": wave_x,
                    "y": wave_y,
                    "vx": random.uniform(-0.5, 0.5),
                    "vy": random.uniform(-0.2, 0.2),
                    "alpha": 255,
                    "scale": random.uniform(0.8, 1.2),
                    "spawn_time": current_time,
                }
            )

        if len(self.waves) > self.max_waves:
            self.waves = self.waves[-self.max_waves :]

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
            screen_x = wave["x"] - self.offset_x
            screen_y = wave["y"] - self.offset_y

            if (
                -200 < screen_x < screen_width + 200
                and -200 < screen_y < screen_height + 200
            ):
                ripple_offset = math.sin(current_time * 4 + wave["x"] * 0.01) * 2
                screen_y += ripple_offset

                if (
                    not hasattr(wave, "cached_surface")
                    or wave.get("last_scale") != wave["scale"]
                    or wave.get("last_alpha") != wave["alpha"]
                ):
                    scaled_wave = pygame.transform.scale(
                        self.wave, (int(180 * wave["scale"]), int(180 * wave["scale"]))
                    )
                    scaled_wave.set_alpha(wave["alpha"])
                    wave["cached_surface"] = scaled_wave
                    wave["last_scale"] = wave["scale"]
                    wave["last_alpha"] = wave["alpha"]

                screen.blit(wave["cached_surface"], (screen_x - 90, screen_y - 90))


class Object:
    def __init__(
        self,
        image,
        sprite_x,
        sprite_y,
        width,
        height,
        world_x,
        world_y,
        shrink_factor=0.2,
    ):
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
        if (
            -self.width < screen_x < screen.get_width()
            and -self.height < screen_y < screen.get_height()
        ):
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
    def __init__(
        self,
        image,
        sprite_x1,
        sprite_y1,
        width1,
        height1,
        sprite_x2,
        sprite_y2,
        width2,
        height2,
        world_x,
        world_y,
        shrink_factor=0.2,
    ):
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
        self.animation_speed = 600
        self.last_frame_time = 0
        self.current_frame = 0

    def draw(self, screen, offset_x, offset_y):
        screen_x = self.world_x - offset_x
        screen_y = self.world_y - offset_y
        if (
            -self.width < screen_x < screen.get_width()
            and -self.height < screen_y < screen.get_height()
        ):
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


class Coin:
    def __init__(self, image, world_x, world_y):
        self.frames = [
            image.subsurface(pygame.FRect(974, 268, 37, 37)).convert_alpha(),
            image.subsurface(pygame.FRect(980, 332, 23, 37)).convert_alpha(),
            image.subsurface(pygame.FRect(988, 396, 6, 37)).convert_alpha(),
            image.subsurface(pygame.FRect(980, 460, 24, 37)).convert_alpha(),
        ]
        self.world_x = world_x
        self.world_y = world_y
        self.width = 37
        self.height = 37
        self.animation_speed = 150
        self.last_frame_time = 0
        self.current_frame = 0
        self.collected = False

    def draw(self, screen, offset_x, offset_y):
        if self.collected:
            return

        screen_x = self.world_x - offset_x
        screen_y = self.world_y - offset_y

        if (
            -self.width < screen_x < screen.get_width()
            and -self.height < screen_y < screen.get_height()
        ):
            current_time = pygame.time.get_ticks()
            if current_time - self.last_frame_time >= self.animation_speed:
                self.current_frame = (self.current_frame + 1) % 4
                self.last_frame_time = current_time

            frame = self.frames[self.current_frame]
            frame_width = frame.get_width()
            offset_x_center = (self.width - frame_width) // 2
            screen.blit(frame, (screen_x + offset_x_center, screen_y))

    def get_rect(self):
        return pygame.FRect(self.world_x, self.world_y, self.width, self.height)

    def collect(self):
        self.collected = True


class Heart:
    def __init__(self, image, world_x, world_y):
        self.frames = [
            image.subsurface(pygame.FRect(1096, 12, 44, 37)).convert_alpha(),
            image.subsurface(pygame.FRect(1096, 76, 44, 37)).convert_alpha(),
            image.subsurface(pygame.FRect(1096, 140, 44, 37)).convert_alpha(),
            image.subsurface(pygame.FRect(1096, 204, 44, 37)).convert_alpha(),
        ]
        self.world_x = world_x
        self.world_y = world_y
        self.width = 44
        self.height = 37
        self.animation_speed = 150
        self.last_frame_time = 0
        self.current_frame = 0
        self.collected = False

    def draw(self, screen, offset_x, offset_y):
        if self.collected:
            return

        screen_x = self.world_x - offset_x
        screen_y = self.world_y - offset_y

        if (
            -self.width < screen_x < screen.get_width()
            and -self.height < screen_y < screen.get_height()
        ):
            current_time = pygame.time.get_ticks()
            if current_time - self.last_frame_time >= self.animation_speed:
                self.current_frame = (self.current_frame + 1) % 4
                self.last_frame_time = current_time

            frame = self.frames[self.current_frame]
            screen.blit(frame, (screen_x, screen_y))

    def get_rect(self):
        return pygame.FRect(self.world_x, self.world_y, self.width, self.height)

    def collect(self):
        self.collected = True


class AnimatedObject:
    def __init__(self, image, world_x, world_y, shrink_factor=0.2, frame_coords=None):
        self.frames = [
            image.subsurface(pygame.FRect(*coords)).convert_alpha()
            for coords in frame_coords
        ]
        self.world_x = world_x
        self.world_y = world_y
        self.width = max(coord[2] for coord in frame_coords)
        self.height = max(coord[3] for coord in frame_coords)
        self.shrink_factor = shrink_factor
        self.animation_speed = 200
        self.last_frame_time = 0
        self.current_frame = 0
        self.collision_rect = None

    def draw(self, screen, offset_x, offset_y):
        screen_x = self.world_x - offset_x
        screen_y = self.world_y - offset_y

        if (
            -self.width < screen_x < screen.get_width()
            and -self.height < screen_y < screen.get_height()
        ):
            current_time = pygame.time.get_ticks()
            if current_time - self.last_frame_time >= self.animation_speed:
                self.current_frame = (self.current_frame + 1) % 4
                self.last_frame_time = current_time

            frame = self.frames[self.current_frame]
            screen.blit(frame, (screen_x, screen_y))

    def get_rect(self):
        if self.collision_rect is None:
            rect = pygame.FRect(self.world_x, self.world_y, self.width, self.height)
            shrink_x = rect.width * self.shrink_factor
            shrink_y = rect.height * self.shrink_factor
            rect.inflate_ip(-shrink_x, -shrink_y)
            self.collision_rect = rect
        return self.collision_rect


class Player:
    def __init__(
        self,
        image_path,
        sprite_x,
        sprite_y,
        sprite_x2,
        sprite_y2,
        sprite_x3,
        sprite_y3,
        width,
        height,
        start_x,
        start_y,
    ):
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

    def update(
        self,
        dx,
        dy,
        screen_width,
        screen_height,
        moving_left,
        moving_right,
        is_paused,
        dt,
    ):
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
        rect = pygame.FRect(
            self.world_x, self.world_y, self.rect.width, self.rect.height
        )
        shrink_x = rect.width * 0.2
        shrink_y = rect.height * 0.2
        rect.inflate_ip(-shrink_x, -shrink_y)
        return rect


class Features:
    def __init__(self, objects_image):
        self.objects_image = objects_image

    def hearts(self, screen, invincible=False, invincible_start_time=None):
        red_heart = self.objects_image.subsurface(
            pygame.FRect(0, 0, 24, 22)
        ).convert_alpha()
        blank_heart = self.objects_image.subsurface(
            pygame.FRect(0, 25, 23, 20)
        ).convert_alpha()

        if not hasattr(self, "lives"):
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
        if not hasattr(self, "lives"):
            self.lives = 3
        if self.lives > 0:
            self.lives -= 1
        return self.lives

    def add_life(self):
        if not hasattr(self, "lives"):
            self.lives = 3
        if self.lives < 3:
            self.lives += 1
        return self.lives

    def reset_lives(self):
        self.lives = 3

    def coin_counter(self, screen, coins_collected):
        coin_icon = self.objects_image.subsurface(
            pygame.FRect(74, 2, 18, 18)
        ).convert_alpha()

        coin_x = 20
        coin_y = 60

        screen.blit(coin_icon, (coin_x, coin_y))

        font = pygame.font.SysFont("verdana", 24, bold=True)
        coin_text = font.render(str(coins_collected), True, (255, 255, 255))
        text_x = coin_x + 25
        text_y = coin_y - 7
        screen.blit(coin_text, (text_x, text_y))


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
        pygame.mixer.init()

        display_info = pygame.display.Info()
        self.WINDOW_WIDTH = display_info.current_w
        self.WINDOW_HEIGHT = display_info.current_h

        self.player_speed = 4.0
        self.min_player_speed = 4.0
        self.max_player_speed = 8.0
        self.speed_ramp_duration = 15.0
        self.screen = pygame.display.set_mode(
            (self.WINDOW_WIDTH, self.WINDOW_HEIGHT),
            pygame.FULLSCREEN | pygame.HWSURFACE | pygame.DOUBLEBUF,
        )
        pygame.display.set_caption("Py Surf")
        self.clock = pygame.time.Clock()
        self.running = True
        self.death_time = None
        self.invincible = False
        self.invincible_start_time = None
        self.invincible_duration = 2000

        self.score = 0
        self.coin_score = 0
        self.coins_collected = 0
        self.game_start_time = None
        self.font = pygame.font.Font(None, 36)
        self.gamesound = pygame.mixer.Sound("resources/audio/gamesound.mp3")
        self.coin_sound = pygame.mixer.Sound("resources/audio/coin.mp3")
        self.heart_sound = pygame.mixer.Sound("resources/audio/heart.mp3")
        self.gamesound.set_volume(0.5)
        self.coin_sound.set_volume(0.3)
        self.heart_sound.set_volume(0.3)
        
        self.background = Background(
            join("resources", "surf", "bg.png"), self.WINDOW_WIDTH, self.WINDOW_HEIGHT
        )
        self.player = Player(
            join("resources", "ski", "player.png"),
            sprite_x=192,
            sprite_y=764,
            sprite_x2=64,
            sprite_y2=764,
            sprite_x3=320,
            sprite_y3=764,
            width=64,
            height=64,
            start_x=self.WINDOW_WIDTH // 2 - 32,
            start_y=200,
        )
        self.objects = {}
        self.islands = {}
        self.decorations = {}
        self.coins = {}
        self.hearts = {}

        self.object_spacing = 300
        self.coin_spacing = 400
        self.heart_spacing = 600
        self.island_spacing = 800
        self.decoration_spacing = 250
        self.spawn_radius = 1200
        self.last_spawn_pos = (0, 0)
        self.spawn_threshold = 150
        self.object_image = pygame.image.load(
            join("resources", "surf", "objects.png")
        ).convert_alpha()
        self.show_scorecard = False
        self.pause_start_time = None
        self.pause_accumulated = 0
        self.show_game_over = False
        self.final_score = 0
        self.final_time = 0

        self.features = Features(self.object_image)

        self.mouse_control_enabled = True
        pygame.mouse.set_visible(True)
        pygame.mouse.set_pos(self.WINDOW_WIDTH // 2, self.WINDOW_HEIGHT // 2)

    def spawn_entities_around_player(self):
        spawn_configs = [
            {
                "dict": self.objects,
                "spacing": self.object_spacing,
                "seed": 0x9E3779B9,
                "max_spawn_chance": 0.51,
                "min_distance": self.object_spacing * 0.6,
                "jitter_divisor": 3,
                "check_collisions": True,
                "spawns": [
                    (
                        0.045,
                        lambda x, y: AnimatedObject(
                            self.object_image,
                            x,
                            y,
                            0.2,
                            [
                                (1100, 257, 40, 54),
                                (1101, 324, 41, 54),
                                (1102, 385, 40, 55),
                                (1103, 451, 38, 53),
                            ],
                        ),
                    ),
                    (
                        0.075,
                        lambda x, y: AnimatedObject(
                            self.object_image,
                            x,
                            y,
                            0.2,
                            [
                                (1433, 41, 16, 14),
                                (1429, 100, 23, 22),
                                (1422, 155, 34, 33),
                                (1422, 222, 32, 29),
                            ],
                        ),
                    ),
                    (
                        0.11,
                        lambda x, y: Object(self.object_image, 128, 64, 64, 64, x, y),
                    ),
                    (
                        0.092,
                        lambda x, y: Animations(
                            self.object_image,
                            1805,
                            193,
                            35,
                            54,
                            1858,
                            197,
                            59,
                            59,
                            x,
                            y,
                        ),
                    ),
                    (
                        0.13,
                        lambda x, y: Object(self.object_image, 386, 76, 60, 47, x, y),
                    ),
                    (
                        0.15,
                        lambda x, y: Object(self.object_image, 449, 68, 65, 56, x, y),
                    ),
                    (
                        0.17,
                        lambda x, y: Object(self.object_image, 512, 77, 63, 47, x, y),
                    ),
                    (
                        0.19,
                        lambda x, y: Object(self.object_image, 572, 60, 66, 69, x, y),
                    ),
                    (
                        0.21,
                        lambda x, y: Object(self.object_image, 641, 71, 62, 56, x, y),
                    ),
                    (
                        0.23,
                        lambda x, y: Object(self.object_image, 701, 65, 55, 66, x, y),
                    ),
                    (
                        0.25,
                        lambda x, y: Object(self.object_image, 382, 16, 64, 46, x, y),
                    ),
                    (
                        0.27,
                        lambda x, y: Object(self.object_image, 518, 0, 48, 64, x, y),
                    ),
                    (
                        0.29,
                        lambda x, y: Object(self.object_image, 584, 0, 51, 64, x, y),
                    ),
                    (
                        0.31,
                        lambda x, y: Object(self.object_image, 453, 18, 58, 43, x, y),
                    ),
                    (
                        0.33,
                        lambda x, y: Object(self.object_image, 645, 4, 62, 52, x, y),
                    ),
                    (
                        0.35,
                        lambda x, y: Object(self.object_image, 708, 10, 51, 47, x, y),
                    ),
                    (
                        0.37,
                        lambda x, y: Object(self.object_image, 768, 9, 60, 47, x, y),
                    ),
                    (
                        0.39,
                        lambda x, y: Object(self.object_image, 832, 10, 62, 49, x, y),
                    ),
                    (0.41, lambda x, y: Object(self.object_image, 3, 70, 56, 53, x, y)),
                    (
                        0.43,
                        lambda x, y: Object(self.object_image, 65, 68, 60, 57, x, y),
                    ),
                    (
                        0.45,
                        lambda x, y: Object(self.object_image, 192, 86, 61, 34, x, y),
                    ),
                    (
                        0.47,
                        lambda x, y: Object(self.object_image, 1536, 193, 62, 60, x, y),
                    ),
                    (
                        0.49,
                        lambda x, y: Object(self.object_image, 1611, 210, 40, 40, x, y),
                    ),
                    (
                        0.50,
                        lambda x, y: Object(self.object_image, 1665, 214, 62, 36, x, y),
                    ),
                    (
                        0.505,
                        lambda x, y: Object(self.object_image, 1742, 197, 34, 57, x, y),
                    ),
                    (
                        1.0,
                        lambda x, y: Object(self.object_image, 900, 18, 51, 37, x, y),
                    ),
                ],
                "special_jitter": lambda rnd, cell_y: (
                    (rnd.randint(-100, 100), 0)
                    if 100 < cell_y - self.player.world_y < 600 and rnd.random() < 0.4
                    else None
                ),
            },
            {
                "dict": self.islands,
                "spacing": self.island_spacing,
                "seed": 0x12345678,
                "max_spawn_chance": 0.55,
                "min_distance": 300,
                "jitter_divisor": 4,
                "check_collisions": True,
                "spawns": [
                    (
                        0.08,
                        lambda x, y: Object(
                            self.object_image, 385, 128, 191, 124, x, y, 0.3
                        ),
                    ),
                    (
                        0.15,
                        lambda x, y: Object(
                            self.object_image, 772, 139, 182, 111, x, y, 0.3
                        ),
                    ),
                    (
                        0.22,
                        lambda x, y: Object(
                            self.object_image, 575, 136, 190, 117, x, y, 0.3
                        ),
                    ),
                    (
                        0.29,
                        lambda x, y: Object(
                            self.object_image, 388, 258, 116, 113, x, y, 0.3
                        ),
                    ),
                    (
                        0.36,
                        lambda x, y: Object(
                            self.object_image, 514, 266, 121, 110, x, y, 0.3
                        ),
                    ),
                    (
                        0.38,
                        lambda x, y: Object(
                            self.object_image, 769, 272, 62, 100, x, y, 0.3
                        ),
                    ),
                    (
                        0.40,
                        lambda x, y: Object(
                            self.object_image, 833, 265, 63, 104, x, y, 0.3
                        ),
                    ),
                    (
                        0.42,
                        lambda x, y: Object(
                            self.object_image, 898, 275, 61, 94, x, y, 0.3
                        ),
                    ),
                    (
                        0.43,
                        lambda x, y: Object(
                            self.object_image, 834, 405, 61, 93, x, y, 0.3
                        ),
                    ),
                    (
                        0.44,
                        lambda x, y: Object(
                            self.object_image, 896, 419, 64, 79, x, y, 0.3
                        ),
                    ),
                    (
                        1.0,
                        lambda x, y: Object(
                            self.object_image, 641, 263, 123, 109, x, y, 0.3
                        ),
                    ),
                ],
            },
            {
                "dict": self.decorations,
                "spacing": self.decoration_spacing,
                "seed": 0xABCDEF01,
                "max_spawn_chance": 0.25,
                "min_distance": 150,
                "jitter_divisor": 3,
                "check_collisions": False,
                "spawns": [
                    (
                        0.06,
                        lambda x, y: AnimatedObject(
                            self.object_image,
                            x,
                            y,
                            0.2,
                            [
                                (1367, 39, 34, 20),
                                (1365, 84, 34, 39),
                                (1362, 155, 35, 31),
                                (1360, 230, 36, 21),
                            ],
                        ),
                    ),
                    (
                        0.090,
                        lambda x, y: AnimatedObject(
                            self.object_image,
                            x,
                            y,
                            0.2,
                            [
                                (1490, 47, 29, 10),
                                (1486, 108, 34, 12),
                                (1487, 169, 35, 15),
                                (1486, 232, 34, 15),
                            ],
                        ),
                    ),
                    (
                        0.10,
                        lambda x, y: Decorations(
                            self.object_image, 388, 385, 24, 30, x, y
                        ),
                    ),
                    (
                        0.16,
                        lambda x, y: Decorations(
                            self.object_image, 450, 392, 27, 22, x, y
                        ),
                    ),
                    (
                        0.22,
                        lambda x, y: Decorations(
                            self.object_image, 480, 395, 31, 19, x, y
                        ),
                    ),
                    (
                        1.0,
                        lambda x, y: Decorations(
                            self.object_image, 418, 392, 28, 21, x, y
                        ),
                    ),
                ],
            },
            {
                "dict": self.coins,
                "spacing": self.coin_spacing,
                "seed": 0xC01FACE,
                "max_spawn_chance": 0.25,
                "min_distance": 200,
                "jitter_divisor": 3,
                "check_collisions": True,
                "spawns": [(1.0, lambda x, y: Coin(self.object_image, x, y))],
            },
        ]

        current_lives = getattr(self.features, "lives", 3)
        if current_lives < 3:
            spawn_configs.append(
                {
                    "dict": self.hearts,
                    "spacing": self.heart_spacing,
                    "seed": 0xFEA7199,
                    "max_spawn_chance": 0.10,
                    "min_distance": 250,
                    "jitter_divisor": 3,
                    "check_collisions": True,
                    "spawns": [(1.0, lambda x, y: Heart(self.object_image, x, y))],
                }
            )

        for config in spawn_configs:
            entity_dict = config["dict"]
            spacing = config["spacing"]
            seed = config["seed"]
            max_spawn_chance = config["max_spawn_chance"]
            min_distance = config["min_distance"]
            jitter_divisor = config["jitter_divisor"]
            check_collisions = config["check_collisions"]
            spawns = config["spawns"]
            special_jitter = config.get("special_jitter")

            player_grid_x = int(self.player.world_x // spacing)
            player_grid_y = int(self.player.world_y // spacing)
            spawn_range = int(self.spawn_radius // spacing) + (
                1 if spacing != self.object_spacing else 0
            )

            keys_to_remove = [
                key
                for key in entity_dict.keys()
                if abs(key[0] - player_grid_x) > spawn_range + 2
                or abs(key[1] - player_grid_y) > spawn_range + 2
            ]
            for key in keys_to_remove:
                del entity_dict[key]

            for grid_y in range(
                player_grid_y - spawn_range, player_grid_y + spawn_range + 1
            ):
                for grid_x in range(
                    player_grid_x - spawn_range, player_grid_x + spawn_range + 1
                ):
                    grid_key = (grid_x, grid_y)
                    if grid_key in entity_dict:
                        continue

                    rnd = random.Random(
                        (grid_x * 73856093) ^ (grid_y * 19349663) ^ seed
                    )
                    spawn_chance = rnd.random()

                    if spawn_chance >= max_spawn_chance:
                        continue

                    cell_center_x = grid_x * spacing
                    cell_center_y = grid_y * spacing

                    if special_jitter:
                        special_result = special_jitter(rnd, cell_center_y)
                        if special_result:
                            jitter_x, jitter_y = special_result
                        else:
                            jitter_x = rnd.randint(
                                -spacing // jitter_divisor, spacing // jitter_divisor
                            )
                            jitter_y = rnd.randint(
                                -spacing // jitter_divisor, spacing // jitter_divisor
                            )
                    else:
                        jitter_x = rnd.randint(
                            -spacing // jitter_divisor, spacing // jitter_divisor
                        )
                        jitter_y = rnd.randint(
                            -spacing // jitter_divisor, spacing // jitter_divisor
                        )

                    world_x = cell_center_x + jitter_x
                    world_y = cell_center_y + jitter_y

                    dxp = world_x - self.player.world_x
                    dyp = world_y - self.player.world_y
                    if math.hypot(dxp, dyp) > self.spawn_radius:
                        continue
                    if math.hypot(dxp, dyp) < min_distance:
                        continue

                    entity = None
                    for threshold, spawn_func in spawns:
                        if spawn_chance < threshold:
                            entity = spawn_func(world_x, world_y)
                            break

                    if entity is None:
                        continue

                    if check_collisions:
                        entity_rect = entity.get_rect()
                        collision = False

                        for island in self.islands.values():
                            if entity_rect.colliderect(island.get_rect()):
                                collision = True
                                break

                        if collision:
                            continue

                        if entity_dict == self.objects:
                            if any(
                                entity_rect.colliderect(o.get_rect())
                                for o in self.objects.values()
                            ):
                                continue
                        elif entity_dict == self.islands:
                            if any(
                                entity_rect.colliderect(i.get_rect())
                                for i in self.islands.values()
                            ):
                                continue
                        elif entity_dict == self.coins:
                            if any(
                                entity_rect.colliderect(o.get_rect())
                                for o in self.objects.values()
                            ):
                                continue
                            if any(
                                entity_rect.colliderect(d.get_rect())
                                for d in self.decorations.values()
                            ):
                                continue
                            if any(
                                entity_rect.colliderect(c.get_rect())
                                for c in self.coins.values()
                            ):
                                continue
                        elif entity_dict == self.hearts:
                            if any(
                                entity_rect.colliderect(o.get_rect())
                                for o in self.objects.values()
                            ):
                                continue
                            if any(
                                entity_rect.colliderect(d.get_rect())
                                for d in self.decorations.values()
                            ):
                                continue
                            if any(
                                entity_rect.colliderect(h.get_rect())
                                for h in self.hearts.values()
                            ):
                                continue

                    entity_dict[grid_key] = entity

    def check_collisions(self):
        player_rect = self.player.get_rect()

        for obj in self.objects.values():
            obj_rect = obj.get_rect()
            dx = abs(player_rect.centerx - obj_rect.centerx)
            dy = abs(player_rect.centery - obj_rect.centery)

            if dx < 200 and dy < 200:
                if player_rect.colliderect(obj_rect):
                    return "normal"

        for island in self.islands.values():
            island_rect = island.get_rect()
            dx = abs(player_rect.centerx - island_rect.centerx)
            dy = abs(player_rect.centery - island_rect.centery)

            if dx < 300 and dy < 300:
                if player_rect.colliderect(island_rect):
                    return "normal"

        for island in self.islands.values():
            if player_rect.colliderect(island.get_rect()):
                return "normal"

        return False

    def check_coin_collection(self):
        if self.player.is_dead or self.invincible:
            return 0

        player_rect = self.player.get_rect()
        coins_collected = 0

        for coin in self.coins.values():
            if not coin.collected:
                coin_rect = coin.get_rect()
                if player_rect.colliderect(coin_rect):
                    coin.collect()
                    self.coin_sound.play()
                    coins_collected += 1

        return coins_collected

    def check_heart_collection(self):
        if self.player.is_dead:
            return 0

        player_rect = self.player.get_rect()
        hearts_collected = 0

        for heart in self.hearts.values():
            if not heart.collected:
                heart_rect = heart.get_rect()
                if player_rect.colliderect(heart_rect):
                    heart.collect()
                    self.heart_sound.play()
                    hearts_collected += 1

        return hearts_collected

    def restart_game(self):
        self.player = Player(
            join("resources", "ski", "player.png"),
            sprite_x=192,
            sprite_y=764,
            sprite_x2=64,
            sprite_y2=764,
            sprite_x3=320,
            sprite_y3=764,
            width=64,
            height=64,
            start_x=self.WINDOW_WIDTH // 2 - 32,
            start_y=200,
        )
        self.background = Background(
            join("resources", "surf", "bg.png"), self.WINDOW_WIDTH, self.WINDOW_HEIGHT
        )
        self.objects = {}
        self.islands = {}
        self.decorations = {}
        self.coins = {}
        self.hearts = {}
        self.last_spawn_pos = (0, 0)
        self.death_time = None
        self.player_speed = 4.0
        self.score = 0
        self.coin_score = 0
        self.coins_collected = 0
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
        elapsed = (
            current_ticks - self.game_start_time - self.pause_accumulated - paused_extra
        )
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

    def run(self):

        self.gamesound.play(-1)

        while self.running:
            dt = self.clock.tick(64) / 1000.0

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
                    play_again_rect = pygame.FRect(
                        center_x - button_width - button_spacing // 2,
                        center_y + 120,
                        button_width,
                        button_height,
                    )
                    exit_rect = pygame.FRect(
                        center_x + button_spacing // 2,
                        center_y + 120,
                        button_width,
                        button_height,
                    )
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

            if self.game_start_time is None and not self.player.is_dead:
                dy = 0
                self.player_speed = self.min_player_speed
            elif self.game_start_time is not None and not self.player.is_dead:
                elapsed_seconds = self.get_elapsed_time_seconds()
                if elapsed_seconds < self.speed_ramp_duration:
                    progress = min(elapsed_seconds / self.speed_ramp_duration, 1.0)
                    self.player_speed = (
                        self.min_player_speed
                        + (self.max_player_speed - self.min_player_speed) * progress
                    )
                else:
                    self.player_speed = self.max_player_speed
                dy = self.player_speed
            else:
                dy = 0

            if keys[pygame.K_a] and not keys[pygame.K_d]:
                dx = -5
                moving_left = True
                if self.game_start_time is None and not self.player.is_dead:
                    self.game_start_time = pygame.time.get_ticks()
                    dy = self.min_player_speed
            elif keys[pygame.K_d] and not keys[pygame.K_a]:
                dx = 5
                moving_right = True
                if self.game_start_time is None and not self.player.is_dead:
                    self.game_start_time = pygame.time.get_ticks()
                    dy = self.min_player_speed
            else:
                mouse_dx, mouse_left, mouse_right = self.get_mouse_input()
                if mouse_dx != 0 or mouse_left or mouse_right:
                    dx = mouse_dx
                    moving_left = mouse_left
                    moving_right = mouse_right
                    if self.game_start_time is None and not self.player.is_dead:
                        self.game_start_time = pygame.time.get_ticks()
                        dy = self.min_player_speed

            scroll_dx, scroll_dy = self.player.update(
                dx,
                dy,
                self.WINDOW_WIDTH,
                self.WINDOW_HEIGHT,
                moving_left,
                moving_right,
                is_paused,
                dt,
            )

            if not is_paused:
                self.background.update(
                    scroll_dx, scroll_dy, self.player.world_x, self.player.world_y
                )
                self.spawn_entities_around_player()

                coins_collected = self.check_coin_collection()
                if coins_collected > 0:
                    self.coin_score += coins_collected
                    self.coins_collected += coins_collected

                hearts_collected = self.check_heart_collection()
                if hearts_collected > 0:
                    for _ in range(hearts_collected):
                        self.features.add_life()

                if self.game_start_time is not None and not self.player.is_dead:
                    elapsed_time = self.get_elapsed_time_seconds()
                    self.score = int(elapsed_time) + self.coin_score

                if self.invincible and self.invincible_start_time:
                    if (
                        pygame.time.get_ticks() - self.invincible_start_time
                        >= self.invincible_duration
                    ):
                        self.invincible = False
                        self.invincible_start_time = None

                collision_type = self.check_collisions()
                if collision_type and not self.player.is_dead:
                    if collision_type == "instant_death":
                        self.player.die()
                        self.running = False
                    elif collision_type == "normal" and not self.invincible:
                        remaining_lives = self.features.lose_life()
                        self.invincible = True
                        self.invincible_start_time = pygame.time.get_ticks()
                        if remaining_lives == 0:
                            self.player.die()
                            self.running = False

            self.screen.fill("#08c2df")
            self.background.draw(self.screen, self.player.world_x, self.player.world_y)
            for island in self.islands.values():
                island.draw(
                    self.screen, self.background.offset_x, self.background.offset_y
                )
            for decoration in self.decorations.values():
                decoration.draw(
                    self.screen, self.background.offset_x, self.background.offset_y
                )
            for coin in self.coins.values():
                coin.draw(
                    self.screen, self.background.offset_x, self.background.offset_y
                )
            for heart in self.hearts.values():
                heart.draw(
                    self.screen, self.background.offset_x, self.background.offset_y
                )
            for obj in self.objects.values():
                obj.draw(
                    self.screen, self.background.offset_x, self.background.offset_y
                )

            if self.invincible and not self.player.is_dead:
                blink_speed = 150
                if (pygame.time.get_ticks() // blink_speed) % 2 == 0:
                    self.player.draw(self.screen)
            else:
                self.player.draw(self.screen)

            self.features.hearts(
                self.screen, self.invincible, self.invincible_start_time
            )
            self.features.coin_counter(self.screen, self.coins_collected)

            self.font = pygame.font.SysFont("verdana", 24)

            capsule_x = self.WINDOW_WIDTH // 2 - 60
            capsule_y = 10
            capsule_width = 120
            capsule_height = 40
            capsule_radius = capsule_height // 2

            progress = min(self.score / 60.0, 0.5)

            capsule_rect = pygame.FRect(
                capsule_x, capsule_y, capsule_width, capsule_height
            )
            pygame.draw.rect(
                self.screen, (200, 200, 200), capsule_rect, border_radius=capsule_radius
            )

            if progress > 0:
                margin = 6
                inner_width = capsule_width - margin * 2
                inner_height = capsule_height - margin * 2
                fill_width = int(inner_width * progress)
                fill_rect = pygame.FRect(
                    capsule_x + margin, capsule_y + margin, fill_width, inner_height
                )
                pygame.draw.rect(
                    self.screen,
                    (255, 220, 0),
                    fill_rect,
                    border_radius=capsule_radius - margin,
                )

            pygame.draw.rect(
                self.screen, (80, 80, 80), capsule_rect, 3, border_radius=capsule_radius
            )

            score_text = self.font.render(str(self.score), True, (0, 0, 0))
            text_rect = score_text.get_rect(
                center=(capsule_x + capsule_width // 2, capsule_y + capsule_height // 2)
            )
            self.screen.blit(score_text, text_rect)

            if self.show_scorecard:
                self.draw_scorecard()

            pygame.display.flip()

        pygame.quit()


game = Game()
game.run()
