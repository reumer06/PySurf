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
            (self.screen_width * 3, self.screen_height * 3)
        )
        self.offset_x = 0
        self.offset_y = 0
        self.max_offset_x = self.background.get_width() - screen_width
        self.max_offset_y = self.background.get_height() - screen_height
   
    def update(self, dx, dy):
        self.offset_x += dx
        self.offset_y += dy
        
        self.offset_x = max(0, min(self.offset_x, self.max_offset_x))
        self.offset_y = max(0, min(self.offset_y, self.max_offset_y))
   
    def draw(self, screen):
        screen.blit(self.background, (-self.offset_x, -self.offset_y))

class Object:
    def __init__(self, image_path, sprite_x, sprite_y, width, height, world_x, world_y):
        self.image = pygame.image.load(image_path).convert_alpha()
        self.sprite_rect = pygame.Rect(sprite_x, sprite_y, width, height)
        self.one = self.image.subsurface(self.sprite_rect)
        self.world_x = world_x
        self.world_y = world_y
        self.width = width
        self.height = height
    
    def draw(self, screen, offset_x, offset_y):
        screen_x = self.world_x - offset_x
        screen_y = self.world_y - offset_y
        screen.blit(self.one, (screen_x, screen_y))

class Player:
    def __init__(self, image_path, sprite_x, sprite_y, sprite_x2, sprite_y2, sprite_x3, sprite_y3, width, height, start_x, start_y):
        self.image = pygame.image.load(image_path).convert_alpha()
        
        self.sprite_rect = pygame.Rect(sprite_x, sprite_y, width, height)
        self.fish = self.image.subsurface(self.sprite_rect)
        
        self.sprite_rect2 = pygame.Rect(sprite_x2, sprite_y2, width, height)
        self.fish2 = self.image.subsurface(self.sprite_rect2)
        
        self.sprite_rect3 = pygame.Rect(sprite_x3, sprite_y3, width, height)
        self.fish3 = self.image.subsurface(self.sprite_rect3)
        
        self.current_fish = self.fish
        self.rect = pygame.Rect(start_x, start_y, width, height)
        self.world_x = start_x
        self.world_y = start_y
   
    def draw(self, screen):
        screen.blit(self.current_fish, (self.rect.x, self.rect.y))
   
    def update(self, dx, dy, screen_width, screen_height, moving_left, moving_right):
        if moving_left:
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
            self.rect.x = max(0, self.rect.x)
        elif self.rect.x > screen_width - edge_threshold_x and dx > 0:
            scroll_dx = dx
            self.rect.x = min(screen_width - self.rect.width, self.rect.x)
        else:
            self.rect.x += dx
            
        if self.rect.y < edge_threshold_y and dy < 0:
            scroll_dy = dy
            self.rect.y = max(0, self.rect.y)
        elif self.rect.y > screen_height - edge_threshold_y and dy > 0:
            scroll_dy = dy
            self.rect.y = min(screen_height - self.rect.height, self.rect.y)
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

class Game:
    def __init__(self):
        pygame.init()
        self.WINDOW_WIDTH = 1280
        self.WINDOW_HEIGHT = 720
        self.screen = pygame.display.set_mode((self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
        pygame.display.set_caption('Flash Fish')
        self.clock = pygame.time.Clock()
        self.running = True
       
        self.background = Background(
            join('resources', 'surf', 'bg.png'),
            self.WINDOW_WIDTH, self.WINDOW_HEIGHT
        )
        self.player = Player(
            join('resources', 'ski', 'player.png'),
            sprite_x=0,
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
        
        self.objects = []
        world_width = self.WINDOW_WIDTH * 3
        world_height = self.WINDOW_HEIGHT * 3
        num_objects = 20
        
        for i in range(num_objects):
            grid_x = random.randint(0, 5)
            grid_y = random.randint(0, 5)
            
            world_x = grid_x * (world_width // 6) + random.randint(-100, 100)
            world_y = grid_y * (world_height // 6) + random.randint(-100, 100)
            
            obj = Object(
                join('resources', 'surf', 'objects.png'),
                sprite_x=128,
                sprite_y=64,
                width=64,
                height=64,
                world_x=world_x,
                world_y=world_y
            )
            self.objects.append(obj)
   
    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
           
            keys = pygame.key.get_pressed()
            dx, dy = 0, 0
            moving_left = False
            moving_right = False
            
            if keys[pygame.K_a]:
                dx = -5
                moving_left = True
            if keys[pygame.K_d]:
                dx = 5
                moving_right = True
            if keys[pygame.K_w]:
                dy = -5
            if keys[pygame.K_s]:
                dy = 5
           
            scroll_dx, scroll_dy = self.player.update(dx, dy, self.WINDOW_WIDTH, self.WINDOW_HEIGHT, moving_left, moving_right)
            self.background.update(scroll_dx, scroll_dy)
           
            self.screen.fill("#08c2df")
            self.background.draw(self.screen)
            
            for obj in self.objects:
                obj.draw(self.screen, self.background.offset_x, self.background.offset_y)
            
            self.player.draw(self.screen)
            pygame.display.flip()
            self.clock.tick(60)
       
        pygame.quit()

game = Game()
game.run()