import pygame
import sys

def main():
    pygame.init()

    WINDOW_WIDTH = 1000
    WINDOWS_HEIGHT = 600
    
    clock = pygame.time.Clock()

    screen = pygame.display.set_mode((WINDOW_WIDTH,WINDOWS_HEIGHT))
    pygame.display.set_caption('Flash Fish')

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
    
        screen.fill('red')   
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == '__main__':
    main()

