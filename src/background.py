import pygame
import os
from settings import *

class ParallaxBackground:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.images = []
        self.scroll = 0
        self.load_images()

    def load_images(self):
        for i in range(1, 6):
            filename = f"plx-{i}.png"
            path = os.path.join(PARALLAX_DIR, filename)
            try:
                img = pygame.image.load(path).convert_alpha()
                img = pygame.transform.scale(img, (self.width, self.height))
                self.images.append(img)
            except pygame.error as e:
                print(f"Error cargando imagen parallax {filename}: {e}")

    def update(self, scroll_speed):
        self.scroll += scroll_speed
        
    def draw(self, surface):
        for i, img in enumerate(self.images):
            speed_factor = 0.2 * (i + 1) 
            
            rel_x = (self.scroll * speed_factor) % self.width
            
            surface.blit(img, (rel_x - self.width, 0))
            if rel_x < self.width:
                surface.blit(img, (rel_x, 0))

class Ground(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        try:
            ground_path = os.path.join(PARALLAX_DIR, "ground.png")
            image = pygame.image.load(ground_path).convert_alpha()
            self.image = image
        except:
            self.image = pygame.Surface((100, 50))
            self.image.fill((34, 139, 34))

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speedx = -SCROLL_SPEED 

    def update(self, scroll_speed=SCROLL_SPEED):
        self.rect.x -= scroll_speed

