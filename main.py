import pygame
from os.path import join
import math

class Background:
    def __init__(self, image_path, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.background = pygame.transform.scale(
            pygame.image.load(image_path).convert_alpha(),
            (self.screen_width, self.screen_height)
        )
   
    def draw(self, screen):
        screen.blit(self.background, (0, 0))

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
       
        self.rect.x += dx
        self.rect.y += dy
       
        if self.rect.x < 0:
            self.rect.x = 0
        if self.rect.x + self.rect.width > screen_width:
            self.rect.x = screen_width - self.rect.width
        if self.rect.y < 0:
            self.rect.y = 0
        if self.rect.y + self.rect.height > screen_height:
            self.rect.y = screen_height - self.rect.height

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
            sprite_y=704,
            sprite_x2=64,
            sprite_y2=704,
            sprite_x3=320,
            sprite_y3=704,
            width=64,
            height=64,
            start_x=self.WINDOW_WIDTH / 2,
            start_y=50
        )
   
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
           
            self.player.update(dx, dy, self.WINDOW_WIDTH, self.WINDOW_HEIGHT, moving_left, moving_right)
           
            self.screen.fill("#08c2df")
            self.background.draw(self.screen)
            self.player.draw(self.screen)
            pygame.display.flip()
            self.clock.tick(60)
       
        pygame.quit()

game = Game()
game.run()