import pygame
from enum import Enum
from Button import draw_gradient_rect

class AzulCardinality(Enum):
    NONE = 0
    NORTH = 1  # 0001
    EAST = 2  # 0010
    SOUTH = 4  # 0100
    WEST = 8


WHITE = (255, 255, 255)
GRAY = (50, 50, 50)
LIGHT_BLUE = (143, 204, 247)
BLACK = (0, 0, 0)
ROYAL_BLUE = (173, 216, 230)
CELL_SIZE = 90
DOT_RADIUS = 2
WALL_WIDTH = 1
BACKGROUND_COLOR = (17, 125, 62)
BORDER_COLOR = GRAY
WINDOW_WIDTH = 750
WINDOW_HEIGHT = 750
BOARD_WIDTH = 700
BOARD_HEIGHT = 700
BOARD_MARGIN_TOP = 20
BOARD_MARGIN_LEFT = 20
BOARD_TOP = (WINDOW_HEIGHT - BOARD_HEIGHT) / 2.0 + BOARD_MARGIN_TOP
BOARD_LEFT = (WINDOW_WIDTH - BOARD_WIDTH) / 2.0 + BOARD_MARGIN_LEFT
BOARD_RIGHT = (WINDOW_WIDTH + BOARD_WIDTH) / 2.0 - BOARD_MARGIN_LEFT
BOARD_BOTTOM = (WINDOW_HEIGHT + BOARD_HEIGHT) / 2.0 - BOARD_MARGIN_TOP
AZUL_SPRITE_SIZE = CELL_SIZE

class AzulDrawableCell:
    def __init__(self, size = 0.0, position= pygame.math.Vector2(10,10), row = 0, column= 0):
        self.size = size
        self.position = position
        self.row = row
        self.column = column
        self.show_caps = False
        self.walls = set()
        x, y = self.position

        self.block = pygame.Rect(x, y, size, size)
        self.block_color = BACKGROUND_COLOR
        self.block_border_color = BORDER_COLOR
        self.block_border_width = 1

        self.dot_pos = (x + size / 2, y + size / 2)
        self.dot_radius = DOT_RADIUS
        self.dot_color = BACKGROUND_COLOR


        self.wall_top = pygame.Rect(x,y,size,WALL_WIDTH)
        self.wall_bottom = pygame.Rect(x, y + size - WALL_WIDTH, size, WALL_WIDTH)
        self.wall_right = pygame.Rect(x + size - WALL_WIDTH, y, WALL_WIDTH, size)
        self.wall_left = pygame.Rect(x, y, WALL_WIDTH, size)

        self.show_caps = False
        self.caps = 0
        self.cap_text = pygame.font.SysFont("comicsans", CELL_SIZE, bold= True)
        self.cap_image = pygame.image.load("Images/azul_cap.png")
        self.cap_scaled = pygame.transform.smoothscale(self.cap_image, (int(CELL_SIZE*0.9), int(CELL_SIZE*0.9)))
        self.cap_rect = self.cap_scaled.get_rect()

        self.wall_colors = {
            "top": LIGHT_BLUE,
            "right": LIGHT_BLUE,
            "bottom": LIGHT_BLUE,
            "left": LIGHT_BLUE,
        }

    def draw(self, window):

        #Draw background
        pygame.draw.rect(window, self.block_color, self.block)
        pygame.draw.rect(window, self.block_border_color, self.block, self.block_border_width)

        #draw dot
        pygame.draw.circle(window, self.dot_color, self.dot_pos, self.dot_radius)

        #draw walls
        if self.wall_colors["top"]:
            pygame.draw.rect(window, self.wall_colors["top"], self.wall_top)
        if self.wall_colors["right"]:
            pygame.draw.rect(window, self.wall_colors["right"], self.wall_right)
        if self.wall_colors["bottom"]:
            pygame.draw.rect(window, self.wall_colors["bottom"], self.wall_bottom)
        if self.wall_colors["left"]:
            pygame.draw.rect(window, self.wall_colors["left"], self.wall_left)


        if self.show_caps:
            window.blit(self.cap_scaled, self.cap_rect.topleft)


    def getCellPosition (self):
        return self.block.topleft

    def get_cell_center (self):
        return self.block.center

    def get_cell_bounds(self):
        return self.block

    def set_background(self, color):
        self.block_color = color

    def lighten_color(self, color, factor):
        r, g, b = color[:3]
        r = min(int(r + (255 - r) * factor), 255)
        g = min(int(g + (255 - g) * factor), 255)
        b = min(int(b + (255 - b) * factor), 255)
        return r, g, b

    def turn_on_wall(self, side, color=(255, 255, 0)):
        if side == AzulCardinality.NORTH:
            self.wall_colors["top"] = color
            #self.wall_top.width = WALL_WIDTH + 5
        elif side == AzulCardinality.SOUTH:
            self.wall_colors["bottom"] = color
            #self.wall_bottom.width = WALL_WIDTH + 5
        elif side == AzulCardinality.EAST:
            self.wall_colors["right"] = color
            #self.wall_right.width = WALL_WIDTH + 5
        elif side == AzulCardinality.WEST:
            self.wall_colors["left"] = color
            #self.wall_left.width = WALL_WIDTH + 5

    def set_cap_texture(self, caps):
        if caps > 0:
            self.cap_rect.center = (int(self.block.x + self.size / 2),
                                int(self.block.y + self.size / 2))
        else:
            self.cap_rect.center = (-100, -100)




