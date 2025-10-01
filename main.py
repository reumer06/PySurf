import pygame
from os.path import join

class Game:
    def __init__(self):
        pygame.init()
        self.WINDOW_WIDTH = 1000
        self.WINDOW_HEIGHT = 600
        self.clock = pygame.time.Clock()
        self.screen = pygame.display.set_mode((self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
        pygame.display.set_caption('Flash Fish')
        self.running = True
        
        image = pygame.image.load(join('resources', 'ski', 'bg.png')).convert_alpha()
        image1 = pygame.image.load(join('resources', 'surf', 'bg.png')).convert_alpha()
        
        self.background = pygame.transform.scale(image, (self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
        self.background1 = pygame.transform.scale(image1, (self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
    
    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
            
            self.screen.fill("#08c2df")
            self.screen.blit(self.background, (0, 0))
            self.screen.blit(self.background1, (0, 0))
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()

game = Game()
game.run()