import pygame
from AzulWindow import *

move_delay = 150
last_move_time = 0

class AzulBoard(AzulWindow):

    def __init__(self, rows, columns, title):

        super().__init__(rows, columns, title)

        self.azul_state = AzulStates.STARTING
        self.rows = rows
        self.columns = columns
        self.title = title
        self.startFacing = AzulCardinality.NONE
        self.initialized = False
        self.start_caps = 0

    def get_start_caps(self):
        return self.start_caps

    def set_start_caps(self, caps):
        self.start_caps = caps

    def addCellWall(self, column, row, wall):
        self.add_cell_wall(column, row, wall)

    def add_cell_wall(self, column, row, wall):
        location = pygame.math.Vector2(column, row)
        print(location) #(2, 6)
        loc_x = int(location.x) # 2 columns
        loc_y = int(location.y) # 6 rows
        if self.initialized:
            self.grid[loc_y][loc_x].add_wall(wall)
            match wall:
                case AzulCardinality.NORTH:
                    if loc_y > 0:
                        self.grid[loc_y - 1][loc_x].add_wall(AzulCardinality.SOUTH)
                case AzulCardinality.SOUTH:
                    if loc_y < (self.dimensions.y - 1):
                        self.grid[loc_y + 1][loc_x].add_wall(AzulCardinality.NORTH)

                case AzulCardinality.EAST:
                    if loc_x < (self.dimensions.x - 1):
                        self.grid[loc_y][loc_x + 1].add_wall(AzulCardinality.WEST)

                case AzulCardinality.WEST:
                    if location.x > 0:
                        self.grid[loc_y][loc_x - 1].add_wall(AzulCardinality.EAST)

    def addCellCaps(self, location, caps):
        location = pygame.math.Vector2(location)
        col = int(location.x)
        row = int(location.y)
        if self.initialized:
            self.grid[row][col].set_caps(caps)

    def add_cell_caps(self, row, column, caps):
        self.addCellCaps(pygame.Vector2(column, row), caps)

    def cellCapsCount (self, location):
        if self.initialized:
            return self.grid[int(location.x)][int(location.y)].cap_count()
        return 0

    def cell_caps_count(self, row, column):
        return self.cellCapsCount(pygame.Vector2(row, column))

    # run function
    def run(self):
        running = True
        done = False
        start_time = pygame.time.get_ticks() / 1000
        lag = 0
        keys = []
        fps = (1 / 60.0)

        data_ndx = 0

        while running and not done:

            end_time = pygame.time.get_ticks() / 1000
            lag += end_time - start_time
            start_time = end_time
            running, keys = AzulWindow.process_events(self)

            if DEBUG_DATA:
                self.data.update_current('lag', lag)

            if running:
                if lag > fps:
                    if DEBUG_DATA:
                        self.data.update_current('update', True)
                    done = self.update(lag)
                    lag -= fps

                #Render
                self.draw_window(self.rows, self.columns)
                pygame.display.update()

                if DEBUG_DATA:
                    data_item = DebugItem()
                    data_item.state = self.azul_state
                    data_item.rect = pygame.math.Vector2(self.azul_rect.x, self.azul_rect.y)
                    data_item.source = self.azul_move.source.copy()
                    data_item.target = self.azul_move.target.copy()
                    data_item.update = False
                    data_item.at_target = False
                    self.data.append(data_item)

        if DEBUG_DATA:
            self.data.print_data()

        # End of run function
        return running

    def start_azul(self):
        running = True
        self.azul_state = AzulStates.STARTING
        if DEBUG_DATA:
            data_item = DebugItem()
            data_item.state = self.azul_state
            data_item.rect = pygame.math.Vector2(self.azul_rect.x, self.azul_rect.y)
            data_item.source = self.azul_move.source.copy()
            data_item.target = self.azul_move.target.copy()
            self.data.append(data_item)

        while running and self.azul_state == AzulStates.STARTING:
            running = self.run()

    def stop_azul(self):
        running = True
        self.azul_state = AzulStates.STOPPED
        while running and self.azul_state == AzulStates.STOPPED:
            running = self.run()

    def set_start_cell(self, cell):
        self.startCell = pygame.math.Vector2(cell)
        col, row = cell

        cell_center = self.grid[row][col].get_cell_center()
        self.azul_rect.center = cell_center

    def can_move(self, cell, direction):
        move = not self.has_border_wall(cell, direction)
        cell = pygame.math.Vector2(cell)
        direction = AzulCardinality(direction)
        row = int(cell.y)
        col = int(cell.x)

        if move:
            match direction:
                case AzulCardinality.NORTH:
                    if self.grid[row][col].has_walls(AzulCardinality.NORTH) or self.grid[row - 1][col].has_walls(AzulCardinality.SOUTH):
                        move = False

                case AzulCardinality.SOUTH:
                    if self.grid[row][col].has_walls(AzulCardinality.SOUTH) or self.grid[row + 1][col].has_walls(AzulCardinality.NORTH):
                        move = False

                case AzulCardinality.EAST:
                    if self.grid[row][col].has_walls(AzulCardinality.EAST) or self.grid[row][col + 1].has_walls(AzulCardinality.WEST):
                        move = False

                case AzulCardinality.WEST:
                    if self.grid[row][col].has_walls(AzulCardinality.WEST) or self.grid[row][col -1].has_walls(AzulCardinality.EAST):
                        move = False

        return move

    #HasBorderWall
    def has_border_wall(self, cell, direction):
        border = False
        cell = pygame.math.Vector2(cell)
        direction = AzulCardinality(direction)
        match direction:
            case AzulCardinality.NORTH:
                border = (cell.y == 0)

            case AzulCardinality.SOUTH:
                border = (cell.y == self.dimensions.y - 1)

            case AzulCardinality.EAST:
                border = (cell.x == self.dimensions.x - 1)

            case AzulCardinality.WEST:
                border = (cell.x == 0)
        #if border:
            #print(f"border at {cell}, in direction {direction}")

        return border
    #End of HasBorderWall

    # Move Azul handles movement and collision states
    def move_azul(self, source, target, collision):

        # Assign source and target from parameters to the class attributes
        self.azul_move.source = source
        self.azul_move.target = target
        # Turn positions to integers
        srow = int(source.y)
        scol = int(source.x)
        trow = int(target.y)
        tcol = int(target.x)

        # If there is not a collision
        if self.azul_state != AzulStates.CLOSING:

            # Set source cell to current cell he is on
            self.azul_move.source = pygame.math.Vector2(self.grid[srow][scol].get_cell_center())

            if not collision:

                # If not colliding set target to the next cell from parameters
                self.azul_move.target = pygame.math.Vector2(self.grid[trow][tcol].get_cell_center())
                # Set state to MOVING
                self.azul_state = AzulStates.MOVING

            # If there is a collision
            else:

                # Set target to source (since there will be no movement)
                self.azul_move.target = self.azul_move.source.copy()

                # Define bounds of cell
                source_bounds = self.grid[srow][scol].get_cell_bounds()

                # Get Azul to move only one quarter of its width to simulate bouncing
                azul_front = self.azul_rect.width * 0.25

                # If moving to the left
                if target.x < source.x:
                    self.azul_move.target.x = source_bounds.left + azul_front
                # If moving to the right
                elif target.x > source.x:
                    self.azul_move.target.x = source_bounds.left + source_bounds.width - azul_front
                # If moving up
                elif target.y < source.y:
                    self.azul_move.target.y = source_bounds.top + azul_front
                # If moving down
                elif target.y > source.y:
                    self.azul_move.target.y = source_bounds.top + source_bounds.height - azul_front
                self.azul_state = AzulStates.COLLIDING

                # Set target to source (since there will be no movement)


            self.azul_move.speed.x = self.azul_move.target.x - self.azul_move.source.x
            self.azul_move.speed.y = self.azul_move.target.y - self.azul_move.source.y

            self.azul_move.animation.frame = 0


            if DEBUG_DATA:
                self.data.update_current('source', self.azul_move.source.copy())
                self.data.update_current('target', self.azul_move.target.copy())
                self.data.update_current('rect', pygame.math.Vector2(self.azul_rect.x, self.azul_rect.y))
                self.data.update_current('speed', self.azul_move.speed.copy())

            self.run()


        # End of Move Azul
        # -------------------------------------------

    def rotate_azul(self, source, target):
        if self.azul_state != AzulStates.CLOSING:
            self.azul_rotate.source = source
            self.azul_rotate.target = target
            #print(f"Target: {self.azul_rotate.target}, Rotation: {self.azul_rotate.rotation}")
            # calculate degrees per millisecond (negative to rotate counterclockwise)
            self.azul_rotate.speed = -90.0
            # degrees rotated
            #self.azul_rotate.source = self.azul_rotate.rotation
            self.azul_rotate.target = self.azul_rotate.rotation + 90.0
            self.azul_rotate.rotated = 0.0
            # set state to rotating
            self.azul_state = AzulStates.ROTATING

        self.run()

    def remove_cell_caps(self, cell):
        removed = False
        cell_y = int(cell.y)
        cell_x = int(cell.x)
        if self.grid[cell_y][cell_x].has_caps():
            self.grid[cell_y][cell_x].decrement_caps()
            removed = True
        return removed

    def add_cell_cap(self, cell):
        add = False
        cell_y = int(cell.y)
        cell_x = int(cell.x)
        self.grid[cell_y][cell_x].increment_caps()
        add = True
        return add

    def cell_has_caps(self, cell):
        cell_y = int(cell.y)
        cell_x = int(cell.x)
        return self.grid[cell_y][cell_x].cap_count() > 0









