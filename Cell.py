import pygame
from DrawableCell import *


class Cell(AzulDrawableCell):
    def __init__(self, size, position, row, column):
        super().__init__(size, position, row, column)
        self.row = row
        self.column = column


    def has_walls(self, wall):
        wall = AzulCardinality(wall)
        return wall in self.walls

    def add_wall(self, wall):
        wall = AzulCardinality(wall)
        self.walls.add(wall)
        self.turn_on_wall(wall)

    def cap_count(self):
        return self.caps

    def set_caps(self, caps):
        self.caps = caps
        self.set_cap_texture(self.caps)
        self.show_caps = self.caps > 0

    def increment_caps(self):
        self.caps += 1
        self.set_cap_texture(self.caps)
        self.show_caps = self.caps > 0

    def decrement_caps(self):
        self.caps -= 1
        self.set_cap_texture(self.caps)
        self.show_caps = self.caps > 0

    def has_caps(self):
        return self.caps > 0