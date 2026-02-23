import pygame
from enum import Enum
from AzulBoard import *
import AzulUtility

INFINITE_CAPS = -1

class AzulExercise(Enum):
    Default = 0
    Demo = 1
    Step = 2
    Steeplechase = 3
    Graduation = 4

class Azul:

    def __init__(self, exercise, rows = 7, columns = 8):

        #Creating board
        self.board = AzulBoard(rows, columns, exercise)

        self.row = rows
        self.column = columns
        self.current_facing = AzulCardinality.NONE
        self.current_cell = pygame.math.Vector2(0,0)
        self.target = self.current_cell.copy()
        self.next_facing = AzulCardinality.NONE
        self.speed = 5
        self.state = AzulStates.STOPPED
        self.exercise = AzulExercise(exercise)
        self.caps = 0
        self.infinite_caps = False

        self.loadExercise(rows, columns)

    def loadExercise(self, rows, columns):
        loaded = False

        match self.exercise:
            case AzulExercise.Demo:
                loaded = self.load_demo()

            case AzulExercise.Step:
                loaded = self.load_step(rows, columns)

            case AzulExercise.Steeplechase:
                loaded = self.load_steeplechase(rows, columns)

            case AzulExercise.Graduation:
                loaded = self.load_graduation(rows, columns)

            case AzulExercise.Default:
                loaded = self.load_default(rows, columns)

        if loaded:
            self.current_cell = self.board.startCell
            self.current_facing = self.board.startFacing
            self.caps = self.board.get_start_caps()
            self.infinite_caps = self.caps == -1
            self.board.start_azul()

        return loaded

    #Azul moves forward until he finds a wall
    #Checks for collision before movement
    def move_forward(self):
        if not self.board.is_closing():
            # Set up next cell that will be his target based on his facing direction
            # Adds one for each cell depending on direction, to set up next cell
            next_cell = self.get_next_cell(self.current_cell, self.current_facing)

            # Checks for collision (walls and border walls)
            collision = not self.board.can_move(self.current_cell, self.current_facing.value)

            # Calls movement function that handles collision and movement
            self.board.move_azul(self.current_cell, next_cell, collision)

            # Sets up current cell to be the cell he just moved to (target to source)
            if not collision:
                self.current_cell = next_cell




    def load_demo(self):
        self.board.__init__(7, 7, "Azul Demo")
        self.board.initialized = True
        self.board.set_start_cell((0, self.row -1))
        self.board.startFacing = AzulCardinality.EAST
        self.board.set_start_caps(INFINITE_CAPS)
        return True


    def load_step(self, rows, columns):
        self.board.__init__(rows, columns, "Azul Step")
        self.board.initialized = True
        self.board.set_start_cell((0, rows - 1))
        self.board.startFacing = AzulCardinality.EAST
        self.board.set_start_caps(0)
        #add walls
        self.board.addCellWall(2, rows - 1, AzulCardinality.EAST)
        for column in range(3, columns):
            self.board.addCellWall(column, rows - 1, AzulCardinality.NORTH)
        # Add caps
        self.board.add_cell_caps(rows - 2, columns - 4, 1)

        return True

    def load_steeplechase(self, rows, columns):
        self.board.__init__(rows, columns, "Azul Steeplechase")
        self.board.initialized = True

        #Set up Azul
        self.board.set_start_cell((0, rows - 1))
        self.board.startFacing = AzulCardinality.EAST
        self.board.set_start_caps(0)

        #add Walls
        for column in range(columns - 1):
            height = AzulUtility.AzulUtility.get_random_number(0, rows-1)
            for row in range(rows, rows - height, -1):
                self.board.addCellWall(column, row - 1, AzulCardinality.EAST)

        return True


    def load_graduation(self, rows=8, columns=8):
        if rows < 3:
            rows = 3
        self.board.__init__(rows, columns, "Azul Graduation")
        self.board.initialized = True

        # Set up Azul
        self.board.set_start_cell((0, rows - 1))
        self.board.startFacing = AzulCardinality.EAST
        self.board.set_start_caps(0)

        # Get number of graduation caps to place
        max_caps = (rows - 2) * 2 #Max number
        min_caps = max_caps // 2
        total_caps = AzulUtility.AzulUtility.get_random_number(min_caps, max_caps)
        #for row in range(rows):
            #for column in range(columns):
                #if (row + column) % 2 == 0:
                    #self.caps = self.board.cell_caps_count(row, column)
                    #self.board.add_cell_caps(row, column, self.caps + 1)
        while total_caps > 0:
            #Pick a random row
            cap_row = AzulUtility.AzulUtility.get_random_number(2, rows - 2)

            #Pick a random column
            cap_column = AzulUtility.AzulUtility.get_random_number(0, columns - 1)
            caps = self.board.cell_caps_count(cap_row, cap_column)
            self.board.add_cell_caps(cap_row, cap_column, caps + 1)
            total_caps -= 1
        return True

    def load_default(self, rows, columns):
        self.board.__init__(rows, columns, "Azul")
        self.board.initialized = True
        self.board.set_start_cell((0, rows - 1))
        self.board.startFacing = AzulCardinality.EAST
        self.board.set_start_caps(INFINITE_CAPS)
        return True

    def is_closing(self):
        return self.board.is_closing()

    def get_next_cell(self, current_cell, facing):
        next_cell = pygame.math.Vector2(current_cell)

        if facing == AzulCardinality.NORTH:
            next_cell.y -= 1
        elif facing == AzulCardinality.SOUTH:
            next_cell.y += 1
        elif facing == AzulCardinality.WEST:
            next_cell.x -= 1
        elif facing == AzulCardinality.EAST:
            next_cell.x += 1

        return next_cell

    def stop(self):
        if not self.board.is_closing():
            self.board.stop_azul()



    def can_move_forward(self):
        return self.board.can_move(self.current_cell, self.current_facing)


    def is_border_wall(self):
        return self.board.has_border_wall(self.current_cell, self.current_facing)

    def turn_left(self):
        if not self.board.is_closing():
            match self.current_facing:
                case AzulCardinality.NORTH:
                    self.next_facing = AzulCardinality.WEST

                case AzulCardinality.SOUTH:
                    self.next_facing = AzulCardinality.EAST

                case AzulCardinality.EAST:
                    self.next_facing = AzulCardinality.NORTH

                case AzulCardinality.WEST:
                    self.next_facing = AzulCardinality.SOUTH

            self.board.rotate_azul(self.current_facing.value, self.next_facing.value)
            self.current_facing = self.next_facing

    def bag_has_caps(self):
        return self.infinite_caps or self.caps > 0

    def bag_cap_count(self):
        return self.caps

    def can_pick_up_cap(self):
        return self.board.cell_has_caps(self.current_cell)

    def pick_up_cap(self):
        if not self.board.is_closing():
            if self.board.cell_has_caps(self.current_cell):
                self.board.remove_cell_caps(self.current_cell)
                self.caps += 1

    def put_down_cap(self):
        if not self.board.is_closing():
            if self.bag_has_caps():
                self.board.add_cell_cap(self.current_cell)
                if self.caps > 0:
                    self.caps -= 1



