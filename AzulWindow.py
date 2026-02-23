import sys
import pygame
from enum import Enum


from Button import Button
from Cell import *
from DrawableCell import CELL_SIZE, BOARD_TOP, BOARD_LEFT, BOARD_RIGHT, BOARD_BOTTOM, AzulCardinality
import os
import csv
from Slider import Slider

# Color definitions
# -----------------------------
# ----------------------------------
DEBUG_DATA = False

start = False
FGCU_BLUE = (0, 45, 114, 255)

class AzulStates(Enum):
    STARTING = 0
    STARTED = 1
    MOVING = 2
    STOPPED = 3
    ROTATING = 4
    COLLIDING = 5
    CLOSING = 6


class DebugItem:
    def __init__(self):
        self.state = AzulStates.STARTING
        self.source = pygame.math.Vector2(0.0, 0.0)
        self.target = pygame.math.Vector2(0.0, 0.0)
        self.rect = pygame.math.Vector2(0.0, 0.0)
        self.speed = pygame.math.Vector2(0.0, 0.0)
        self.lag = 0.0
        self.speed_adjust = 0.0
        self.update = False
        self.at_target = False
        self.cap_scale = 0.75
        self.cap_text_size = 16

    def update_field(self, field, value):
        setattr(self, field, value)

class DebugData:
    def __init__(self):
        self.data=[]
        self.fields=['state','source','target','rect','speed','lag','speed_adjust','update','at_target']
        
    def append(self, data):
        self.data.append(data)

    def update_current(self, field, value):
        current = len(self.data) - 1
        self.data[current].update_field(field, value)

    def print_data(self):
        with open('data.csv', 'w', newline='') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=self.fields)

            writer.writeheader()
            for row in self.data:
                writer.writerow(row.__dict__)
    


class Animation:
    def __init__(self):
        self.image = 0
        self.frame = 0
        self.timer = 0
        self.from_pos = (0,0)
        self.to_pos = (0,0)

class AzulMove:
    def __init__(self, source, target, speed):
        self.source = pygame.math.Vector2(source)
        self.target = pygame.math.Vector2(target)
        self.speed = pygame.math.Vector2(speed)
        self.animation = Animation()


class RotateAzul:
    def __init__(self):
        self.source = 0
        self.target = 0
        self.speed = 0.0
        self.rotated = 0.0
        self.rotation = 0

    def set_rotation(self, rotation):
        self.rotation = rotation

    def get_rotation(self):
        return self.rotation

class AzulImageIndex(Enum):
    IMG_STAND = 0
    IMG_WALK = 1
    IMG_COLLIDING = 2
    IMG_CAP = 3


# ----------------------------------------------------------------
#Creating a window


class AzulWindow:
    def __init__(self, rows, columns, title):

        pygame.init()

        info = pygame.display.Info()
        screen_width = info.current_w
        screen_height = info.current_h

        # Calculate a safe top-left position
        safe_x = min(100, screen_width - WINDOW_WIDTH)
        safe_y = min(100, screen_height - WINDOW_HEIGHT)

        # Ensure it's not negative
        safe_x = max(0, safe_x)
        safe_y = max(0, safe_y)

        # Set window position before creating the window
        os.environ['SDL_VIDEO_WINDOW_POS'] = f"{safe_x},{safe_y}"

        self.dimensions = pygame.math.Vector2(columns, rows)
        self.board_size = pygame.math.Vector2(self.dimensions.x * AZUL_SPRITE_SIZE,
                                              self.dimensions.y * AZUL_SPRITE_SIZE)
        self.window_size = pygame.math.Vector2(self.board_size.x + 1.5 * AZUL_SPRITE_SIZE,
                                               self.board_size.y + 1.5 * AZUL_SPRITE_SIZE)

        self.cell_size = AZUL_SPRITE_SIZE
        self.title = title
        self.window = pygame.display.set_mode(self.window_size)

        self.clock = pygame.time.Clock()

        self.grid = []


        self.azul_state = AzulStates.STOPPED

        self.azul_logo = pygame.image.load('Images/AzulsWorld.png').convert_alpha()

        self.rows = rows
        self.columns = columns
        self.speed = 5
        self.azul_move = AzulMove((0,0), (0,0), self.speed)
        self.start_button = Button(25, BOARD_MARGIN_LEFT + 5, 90, 40, "START")
        self.azul_speed = Slider(20, 200, 300, 0, 100)



        self.azul_rotate = RotateAzul()

        self.board_position = (AZUL_SPRITE_SIZE, AZUL_SPRITE_SIZE)
        y = self.board_position[1]

        #create grid with cells
        for row in range(rows):
            row_cells = []
            x = self.board_position[0]
            for column in range(columns):
                position = (x,y)
                cell = Cell(self.cell_size, position, row, column)

                #set background color
                cell.set_background(cell.lighten_color(FGCU_BLUE, 0.15))

                row_cells.append(cell)
                x += self.cell_size #move right to next cell
            self.grid.append(row_cells)
            y += self.cell_size #move down to next row

        self.azul_image = pygame.image.load('Images/azul_sprites.png').convert_alpha()
        self.azul_image = pygame.transform.scale(self.azul_image, (180,180))
        self.azul_image_index = AzulImageIndex.IMG_STAND

        self.azul_clip_regions = [
            pygame.math.Vector2(0, 0), pygame.math.Vector2(1, 0), pygame.math.Vector2(0, 1), pygame.math.Vector2(1, 1)
        ]

        clip_region = self.azul_clip_regions[self.azul_image_index.value]
        clip_rect = pygame.Rect(clip_region.x * self.cell_size, clip_region.y * self.cell_size, self.cell_size,
                                self.cell_size)
        azul_clip_image = self.azul_image.subsurface(clip_rect)
        self.azul_rect = azul_clip_image.get_rect(center=cell.get_cell_center())



        self.data = DebugData()
# End of Constructor

    # Process events function
    def process_events(self):
        if not pygame.get_init():
            print("Pygame not initialized!")  # For debugging
            return False, []

        keys = pygame.key.get_pressed()
        global start
        running = True

        for event in pygame.event.get():

            #Handle quit button
            if event.type == pygame.QUIT:
                self.azul_state = AzulStates.CLOSING
                running = False

            if self.start_button.is_clicked(event):
                self.azul_state = AzulStates.STARTED
                self.start_button.enabled = False
                start = True

            self.azul_speed.check_pressed(event)
            self.azul_speed.check_dragged(event)
            self.azul_speed.check_released(event)

        return running, keys
    # end of processEvents
    # ---------------------


    def draw_window(self, row, column):
        self.window.fill(ROYAL_BLUE) #Fill window with color
        pygame.display.set_caption(self.title)

        board_rect = pygame.Rect(self.board_position[0] - 5, self.board_position[1] - 5, self.columns * AZUL_SPRITE_SIZE + 10, self.rows * AZUL_SPRITE_SIZE + 10)

        # Shadow
        shadow_offset = 5
        shadow_rect = board_rect.move(shadow_offset, shadow_offset)
        pygame.draw.rect(self.window, (56, 56, 56), shadow_rect, border_radius=7)

        #Gradient fill
        draw_gradient_rect(self.window, board_rect, (220, 230, 250), (150, 170, 210))

        #Outline
        pygame.draw.rect(self.window, (255, 255, 255), board_rect, width=2, border_radius=15)


        logo_scaled = pygame.transform.smoothscale(self.azul_logo, (200, 200))
        logo_rect = logo_scaled.get_rect(center=(400, 60))
        self.window.blit(logo_scaled, logo_rect)
        current_position = pygame.math.Vector2(row, column)

        # Start button
        self.start_button.draw(self.window)

        #Slider
        self.azul_speed.draw(self.window)

        #Draw grid
        self.load_grid()


        #Draw Azul
        clip_region = self.azul_clip_regions[self.azul_image_index.value]
        clip_rect = pygame.Rect(clip_region.x * self.cell_size, clip_region.y * self.cell_size, self.cell_size, self.cell_size)
        azul_clip_image = self.azul_image.subsurface(clip_rect)
        rotated = pygame.transform.rotate(azul_clip_image, self.azul_rotate.rotation)
        #scaled = pygame.transform.scale(rotated, (CELL_SIZE, CELL_SIZE))
        rect = rotated.get_rect(center=self.azul_rect.center)

        #Draw Azul in window
        self.window.blit(rotated, rect)



    def azul_collision(self, lag):
        colliding = True

        if self.azul_move.animation.frame == 0:
            if not self.moveAzul(lag):
                #self.azul_move.source, self.azul_move.target = self.azul_move.target, self.azul_move.source

                # reverse direction
                if abs(self.azul_move.speed.x) > 0.0:
                    self.azul_move.speed.x *= -1
                    #self.azul_move.target.x = self.azul_move.source.x + self.azul_move.speed.x * 0.5
                else:
                    self.azul_move.speed.y *= -1
                    #self.azul_move.target.y = self.azul_move.source.y + self.azul_move.speed.y * 0.5
                # Start collision animation
                self.azul_move.animation.frame += 1
                self.azul_move.animation.timer = 20  # show for 10 frames (0.16s at 60FPS)
                self.azul_image_index = AzulImageIndex.IMG_COLLIDING

        elif self.azul_move.animation.frame == 1:
            if not self.moveAzul(lag):
                self.azul_move.animation.timer -= 1

                if self.azul_move.animation.timer <= 0:
                    # Reset image after animation
                    colliding = False
                    self.azul_image_index = AzulImageIndex.IMG_STAND
                    self.azul_move.animation.frame = 0

        return colliding
    # End of Azul collision

    
    def update(self, lag):
        done = True

        if not self.azul_state == AzulStates.CLOSING:

            match self.azul_state:
                case AzulStates.STARTING:
                    pass
                case AzulStates.STARTED:
                    pass
                case AzulStates.STOPPED:
                    pass

                case AzulStates.MOVING:
                    if not self.moveAzul(lag):
                        self.azul_move.speed = pygame.math.Vector2(0.0, 0.0)
                        self.azul_state = AzulStates.STOPPED
                    else:
                        done = False

                case AzulStates.COLLIDING:
                    if not self.azul_collision(lag):
                        self.azul_move.speed = pygame.math.Vector2(0.0, 0.0)
                        self.azul_state = AzulStates.STOPPED
                    else:
                        done = False


                case AzulStates.ROTATING:
                    if not self.rotateAzul(lag):
                        self.azul_state = AzulStates.STOPPED
                    else:
                        done = False

        return done


    # Azul's default grid
    def load_grid(self):
        for row in self.grid:
            for cell in row:
                cell.draw(self.window)
    # End of default grid drawing


    def is_closing(self):
        return self.azul_state == AzulStates.CLOSING

#Move Azul in Window
    def moveAzul(self, lag):
        moving = True
        speed_adjust = self.azul_speed.update_value() * 0.05
        self.azul_move.source.x += self.azul_move.speed.x * speed_adjust * lag
        self.azul_move.source.y += self.azul_move.speed.y * speed_adjust * lag

        at_target = False

        if abs(self.azul_move.speed.x) > 0.0000001:
            if self.azul_move.speed.x > 0:
                at_target = self.azul_move.source.x >= self.azul_move.target.x
            else:
                at_target = self.azul_move.source.x <= self.azul_move.target.x

        else:

            if self.azul_move.speed.y < 0:
                at_target = self.azul_move.source.y <= self.azul_move.target.y
            else:
                at_target = self.azul_move.source.y >= self.azul_move.target.y

        if at_target:
            self.azul_move.source = self.azul_move.target.copy()
            moving = False
            self.azul_rect.center = (int(self.azul_move.source.x), int(self.azul_move.source.y))

        else:
            self.azul_rect = self.azul_image.get_rect(center=self.azul_move.source)

        if DEBUG_DATA:
            self.data.update_current('source', self.azul_move.source.copy())
            self.data.update_current('target', self.azul_move.target.copy())
            self.data.update_current('rect', self.azul_rect.copy())
            self.data.update_current('speed', self.azul_move.speed.copy())
            self.data.update_current('speed_adjust', speed_adjust)
            self.data.update_current('at_target', at_target)

        return moving

    #End of Move Azul in Window

    def swap(self, first, second):
        return second, first


    #Rotate Azul to the left of the direction he is facing
    def rotateAzul(self, lag):
        rotating = True

        speed_adjust = self.azul_speed.update_value() * 0.05
        current_rotation = self.azul_rotate.rotation
        rotate_adjust = self.azul_rotate.speed * speed_adjust * lag
        self.azul_rotate.rotated += abs(rotate_adjust)
        next_rotation = current_rotation - rotate_adjust

        if self.azul_rotate.rotated >= 90:
            self.azul_rotate.set_rotation(self.azul_rotate.target)
            rotating = False

        else:
            self.azul_rotate.set_rotation(next_rotation)


        return rotating

