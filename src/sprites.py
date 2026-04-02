import pygame
import os

from settings import *
from game_functions import load_spritesheet

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.scale = 2.0
        
        
        self.animations = {'idle': [], 'run': [], 'jump': [], 'fall': [], 'death': []}
        
        def load_anim(name, count):
            path = os.path.join(PLAYER_IMG_DIR, f"{name}.png")
            try:
                sheet = pygame.image.load(path).convert_alpha()
                w = sheet.get_width()
                h = sheet.get_height()
                
                fw = w // count
                fh = h
                return load_spritesheet(path, fw, fh, self.scale)
            except:
                return []

        self.animations['idle'] = load_anim("Idle", 10) 
        self.animations['run'] = load_anim("Run", 8)
        self.animations['jump'] = load_anim("Jump", 2)
        self.animations['fall'] = load_anim("Fall", 2)
        self.animations['death'] = load_anim("Death", 10) 
        
        self.state = 'idle'
        self.current_frame = 0
        self.anim_speed = 0.20 
        
        self.image = self.animations['idle'][0] if self.animations['idle'] else pygame.Surface((30, 50))
        if not self.animations['idle']: self.image.fill(GREEN)
            
        self.rect = self.image.get_rect()
        self.mask = pygame.mask.from_surface(self.image)
        
        self.rect.centerx = WIDTH // 2
        self.rect.bottom = HEIGHT - 110 
        
        self.speedx = 0
        self.speedy = 0
        self.direction = "right"
        
        self.last_jump_time = 0
        self.jump_delay = 500 
        self.last_shoot_time = 0
        self.shoot_delay = 300
        self.max_arrows = MAX_ARROWS
        self.arrows = self.max_arrows
        self.max_health = 100
        self.health = self.max_health
        self.invincible = False
        self.invincible_timer = 0

    def take_damage(self, amount):
        if not self.invincible and self.state != 'death':
            self.health -= amount
            if self.health <= 0:
                self.health = 0
                self.die()
            else:
                self.invincible = True
                self.invincible_timer = pygame.time.get_ticks()

    def update(self, *args):
        if self.state == 'death':
            anim = self.animations.get('death', [])
            if anim:
                self.current_frame += self.anim_speed
                if self.current_frame >= len(anim):
                    self.current_frame = len(anim) - 1
                frame = anim[int(self.current_frame)]
                if self.direction == "left":
                    frame = pygame.transform.flip(frame, True, False)
                pb = self.rect.bottom
                pc = self.rect.centerx
                self.image = frame
                self.mask = pygame.mask.from_surface(self.image)
                self.rect = self.image.get_rect()
                self.rect.bottom = pb
                self.rect.centerx = pc
            return

        self.speedx = 0
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.speedx = -PLAYER_SPEED
            self.direction = "left"
        if keys[pygame.K_RIGHT]:
            self.speedx = PLAYER_SPEED
            self.direction = "right"

        self.speedy += GRAVITY
        
        self.rect.x += self.speedx
        self.rect.y += self.speedy


        previous_state = self.state
        
        if self.speedy < 0:
            self.state = 'jump'
        elif self.speedy > 1:
            self.state = 'fall'
        elif self.speedx != 0:
            self.state = 'run'
        else:
            self.state = 'idle'
            
        if self.state != previous_state:
            self.current_frame = 0 
            
        anim = self.animations.get(self.state, self.animations['idle'])
        if not anim: anim = self.animations['idle']
        
        self.current_frame += self.anim_speed
        if self.current_frame >= len(anim):
            self.current_frame = 0
        
        frame = anim[int(self.current_frame)]
        
        if self.direction == "left":
            frame = pygame.transform.flip(frame, True, False)
        
        prev_bottom = self.rect.bottom
        prev_centerx = self.rect.centerx
        
        self.image = frame.copy()
        if self.invincible:
            now = pygame.time.get_ticks()
            if now - self.invincible_timer > 1500:
                self.invincible = False
            else:
                if (now // 100) % 2 == 0:
                    self.image.set_alpha(0)

        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect() 
        
        self.rect.bottom = prev_bottom
        self.rect.centerx = prev_centerx

    def jump(self):
        now = pygame.time.get_ticks()
        if now - self.last_jump_time > self.jump_delay:
            self.speedy = -PLAYER_JUMP
            self.last_jump_time = now

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shoot_time > self.shoot_delay and self.arrows > 0:
            self.last_shoot_time = now
            self.arrows -= 1
            return Arrow(self.rect.centerx, self.rect.centery, self.direction)
        return None

    def add_arrow(self):
        if self.arrows < self.max_arrows:
            self.arrows += 1

    def die(self):
        if self.state != 'death':
            self.state = 'death'
            self.current_frame = 0
            self.speedy = 0
            self.speedx = 0

class SkeletonEnemy(pygame.sprite.Sprite):
    def __init__(self, x, y, is_red=False):
        super().__init__()
        self.is_red = is_red
        self.scale = 2 
        sprite_width = 22 
        sprite_height = 33
        self.animations = {}
        self.animations['walk'] = load_spritesheet(os.path.join(ENEMY_IMG_DIR, "Skeleton Walk.png"), sprite_width, sprite_height, self.scale)
        self.animations['dead'] = load_spritesheet(os.path.join(ENEMY_IMG_DIR, "Skeleton Dead.png"), sprite_width, sprite_height, self.scale)
        
        if self.is_red:
            def tint(anim_list):
                for i in range(len(anim_list)):
                    surf = anim_list[i].copy()
                    surf.fill((255, 50, 50, 255), special_flags=pygame.BLEND_RGBA_MULT)
                    anim_list[i] = surf
            tint(self.animations['walk'])
            tint(self.animations['dead'])
            
        self.state = 'walk'
        self.current_frame = 0
        self.anim_speed = 0.15
        self.image = self.animations['walk'][0] if self.animations['walk'] else pygame.Surface((30, 50))
        if not self.animations['walk']: self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.mask = pygame.mask.from_surface(self.image)
        self.rect.x = x
        self.rect.bottom = y
        self.speedx = 0 
        self.vy = 0 
        self.direction = "right"

    def update(self, player_pos=(0, 0), scroll_speed=0):
        if self.state == 'dead':
            self.current_frame += self.anim_speed
            if self.current_frame < len(self.animations['dead']):
                 self.image = self.animations['dead'][int(self.current_frame)]
                 self.mask = pygame.mask.from_surface(self.image)
            else:
                 self.kill() 
            return

        if player_pos[0] < self.rect.centerx:
            self.speedx = -2
            self.direction = "left"
        else:
            self.speedx = 2
            self.direction = "right"

        self.rect.x += self.speedx
        self.vy += GRAVITY
        self.rect.y += self.vy
        
        self.current_frame += self.anim_speed
        if self.current_frame >= len(self.animations['walk']):
            self.current_frame = 0
        
        frame = self.animations['walk'][int(self.current_frame)]
        if self.direction == "left":
            frame = pygame.transform.flip(frame, True, False)
        
        self.image = frame
        self.mask = pygame.mask.from_surface(self.image)

    def die(self):
        if self.state != 'dead':
            self.state = 'dead'
            self.current_frame = 0
            self.speedx = 0

class Arrow(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        super().__init__()
        path = os.path.join(IMG_DIR, "Arrow", "Move.png")
        try:
            self.image = pygame.image.load(path).convert_alpha()
            self.image = pygame.transform.scale(self.image, (32, 10))
            if direction == "left":
                self.image = pygame.transform.flip(self.image, True, False)
        except:
            self.image = pygame.Surface((20, 5))
            self.image.fill(WHITE)
        
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.direction = direction
        self.speed = ARROW_SPEED if direction == "right" else -ARROW_SPEED
        self.mask = pygame.mask.from_surface(self.image)

    def update(self, *args):
        self.rect.x += self.speed
        pass

class DroppedArrow(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        try:
            path = os.path.join(IMG_DIR, "Arrow", "Move.png")
            self.image = pygame.image.load(path).convert_alpha()
            self.image = pygame.transform.scale(self.image, (24, 8))
            self.image = pygame.transform.rotate(self.image, -45)
        except:
            self.image = pygame.Surface((15, 5))
            self.image.fill(GOLD)
        
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speedy = 0

    def update(self, platforms=None, *args):
        self.speedy += GRAVITY
        self.rect.y += self.speedy
        if platforms:
            hits = pygame.sprite.spritecollide(self, platforms, False)
            if hits:
                lowest = hits[0]
                self.rect.bottom = lowest.rect.top
                self.speedy = 0

class QuiverUpgrade(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((20, 20))
        self.image.fill(GREEN)
        pygame.draw.rect(self.image, GOLD, self.image.get_rect(), 3)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speedy = -5

    def update(self, platforms=None, *args):
        self.speedy += GRAVITY
        self.rect.y += self.speedy
        if platforms:
            hits = pygame.sprite.spritecollide(self, platforms, False)
            if hits:
                lowest = hits[0]
                self.rect.bottom = lowest.rect.top
                self.speedy = 0

import random

class Particle(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        size = random.randint(3, 6)
        self.image = pygame.Surface((size, size))
        self.image.fill(BONE_COLOR)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-6, -2)
        self.timer = random.randint(30, 60)

    def update(self, *args):
        self.rect.x += self.vx
        self.vy += GRAVITY
        self.rect.y += self.vy
        self.timer -= 1
        if self.timer <= 0:
            self.kill()

class FloatingText(pygame.sprite.Sprite):
    def __init__(self, x, y, text, color=GOLD, size=24):
        super().__init__()
        font = pygame.font.Font(None, size)
        self.image = font.render(text, True, color)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.vy = -2
        self.alpha = 255

    def update(self, *args):
        self.rect.y += self.vy
        self.alpha -= 5
        if self.alpha <= 0:
             self.kill()
        else:
             self.image.set_alpha(self.alpha)

