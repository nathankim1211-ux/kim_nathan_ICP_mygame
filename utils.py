import pygame as pg
from settings import TILESIZE
from math import floor
#got some of code from Chatgpt as we went over possible bug fixes and suggestions to improve the code and game
#changed the code to make the map class and spritesheet class to be able to load the map and spritesheet from a file rather than coding it in the code
class Map:
    def __init__(self, filename):
        self.data = []
        #made it so that the map file can be loaded from a text file rather than coding it in the code
        with open(filename, "rt", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                #using this to make sure that the map file is not empty and that every row has the same number of tiles
                if line:
                    self.data.append(line)
        #added this code to make sure that the map file is not empty and that every row has the same number of tiles
        if not self.data:
            raise ValueError(f"Map file is empty: {filename}")
        self.tilewidth = len(self.data[0])
        #added this code to make sure that every row has the same number of tiles
        if any(len(row) != self.tilewidth for row in self.data):
            raise ValueError("Every map row must have the same number of tiles.")
        self.tileheight = len(self.data)
        self.width = self.tilewidth * TILESIZE
        self.height = self.tileheight * TILESIZE


class Spritesheet:
    def __init__(self, filename):
        #changed to convert_alpha() to make the spritesheet have a transparent background rather than a black background
        self.spritesheet = pg.image.load(filename).convert_alpha()

    def get_image(self, x, y, width, height):
        #changed to convert_alpha() to make the image have a transparent background rather than a black background
        image = pg.Surface((width, height), pg.SRCALPHA)
        image.blit(self.spritesheet, (0, 0), (x, y, width, height))
        return image


class Cooldown:
    def __init__(self):
        self.event_time = 0
        self.current_time = 0
        self.delta = 0

    def ticking(self):
        #changed the code to make the cooldown class to be able to check if the cooldown is over or not and to be able to start the cooldown
        self.current_time = floor(pg.time.get_ticks() / 1000)
        self.delta = self.current_time - self.event_time

    def start(self):
        #changed the code to make the cooldown class to be able to check if the cooldown is over or not and to be able to start the cooldown
        self.event_time = floor(pg.time.get_ticks() / 1000)

