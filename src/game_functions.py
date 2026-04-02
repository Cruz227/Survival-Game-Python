import pygame
from settings import *

def draw_text(surface, text, size, x, y, color=WHITE):
    font_name = pygame.font.match_font('arial')
    font = pygame.font.Font(font_name, size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.midtop = (x, y)
    surface.blit(text_surface, text_rect)



def load_spritesheet(filename, width, height, scale=1):
    try:
        sheet = pygame.image.load(filename).convert_alpha()
        sheet_width = sheet.get_width()
        
        sprites = []
        num_frames = sheet_width // width
        
        for i in range(num_frames):
            frame = pygame.Surface((width, height), pygame.SRCALPHA).convert_alpha()
            frame.blit(sheet, (0, 0), (i * width, 0, width, height))
            frame = pygame.transform.scale(frame, (int(width * scale), int(height * scale)))
            sprites.append(frame)
            
        return sprites
    except pygame.error as e:
        print(f"Error cargando spritesheet {filename}: {e}")
        return []
