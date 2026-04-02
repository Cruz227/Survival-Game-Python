import pygame
import os

WIDTH = 800
HEIGHT = 600

TITLE = "Archer's Adventures"

FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
BONE_COLOR = (240, 240, 230)
GOLD = (255, 215, 0)

PLAYER_SPEED = 5
PLAYER_JUMP = 15
GRAVITY = 0.8
MAX_ARROWS = 3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
IMG_DIR = os.path.join(ASSETS_DIR, "img")
SND_DIR = os.path.join(ASSETS_DIR, "snd")

PARALLAX_DIR = os.path.join(IMG_DIR, "parallax")
PLAYER_IMG_DIR = os.path.join(IMG_DIR, "sprites_player")
MENU_DIR = os.path.join(IMG_DIR, "Menu")
BUTTONS_DIR = os.path.join(MENU_DIR, "botones")
ENEMY_IMG_DIR = os.path.join(IMG_DIR, "Enemy")

SCROLL_SPEED = 0
ARROW_SPEED = 12
