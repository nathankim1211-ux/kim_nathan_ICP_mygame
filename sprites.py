from random import randint

import pygame as pg
from settings import *
from pygame.sprite import Sprite
from utils import *

from os import path

vec = pg.math.Vector2

#collision detection
def collide_hit_rect(one, two):
    return one.hit_rect.colliderect(two.rect)

#changed the collision as before did not return anything, now when a collision occurs it returns true and the player can no longer move in that direction
#got part of the code from CS50 and modified it to fit my game
def collide_with_walls(sprite, group, direction):
    #line below is from CS50, but I modified it to fit my game and added a return statement to return true if a collision occurs
    """Resolve collisions on one axis. Return True if a collision occurred."""
    hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
    if not hits:
        return False

    wall = hits[0]
    #also changed dir to direction to make it more clear and easier to understand for myself
    if direction == "x":
        #the code below is checking if the wall is to the left or right of the player and then moving the player to the left or right of the wall
        if wall.rect.centerx > sprite.hit_rect.centerx:
            sprite.pos.x = wall.rect.left - sprite.hit_rect.width / 2
        else:
            sprite.pos.x = wall.rect.right + sprite.hit_rect.width / 2
        sprite.vel.x = 0
        #with the help of Chatgpt decided to round the position of the player to make it more accurate and not have the player get stuck in the wall 
        sprite.hit_rect.centerx = round(sprite.pos.x)

    elif direction == "y":
        if wall.rect.centery > sprite.hit_rect.centery:
            sprite.pos.y = wall.rect.top - sprite.hit_rect.height / 2
        else:
            sprite.pos.y = wall.rect.bottom + sprite.hit_rect.height / 2
        sprite.vel.y = 0
        sprite.hit_rect.centery = round(sprite.pos.y)

    return True

#making class player, wall, coin, and mob
class Player(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.load_images()
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        # self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        #made the self.hit_rect to be the same as the player hitbox in settings.py
        #so that the player can collide with walls and coins
        self.hit_rect = PLAYER_HIT_RECT.copy()
        self.vel = vec(0,0)
        self.acc = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.spawn_pos = self.pos.copy()
        # animation stuff
        self.last_update = 0
        self.current_frame = 0
        self.dir = "none"
        self.coins = 0
        self.jumping = False
        print('player instantiated')
        print(self.pos)

#making the keys for player movement and the direction of the player
#changed small bits of code to debug and fix key binds and movement
    def get_keys(self):
        self.dir = "none"
        keys = pg.key.get_pressed()
        #checks if the shop, fishing, inventory, or battle is open and if so then the player cannot move
        if self.game.shop_open or self.game.fishing_state is not None or self.game.inventory_open or self.game.battle is not None:
            self.acc = vec(0, 0)
            self.vel = vec(0, 0)
            return

        if keys[pg.K_LEFT] or keys[pg.K_a]:
            self.acc.x = -PLAYER_SPEED
            self.dir = "left"
        #changed the if to elif to fix the issue of the player moving diagonally when pressing two keys at once
        elif keys[pg.K_RIGHT] or keys[pg.K_d]:
            self.acc.x = PLAYER_SPEED
            self.dir = "right"

        if keys[pg.K_UP] or keys[pg.K_w]:
            self.acc.y = -PLAYER_SPEED
        #same here 
        elif keys[pg.K_DOWN] or keys[pg.K_s]:
            self.acc.y = PLAYER_SPEED

        # Normalize diagonal input so diagonal movement is not faster.
        if self.acc.x and self.acc.y:
            self.acc *= 0.7071

        if keys[pg.K_p]:
            self.pos = self.spawn_pos.copy()
            self.vel = vec(0, 0)
            self.acc = vec(0, 0)
            self.hit_rect.center = self.pos
            self.rect.center = self.pos

    def animate(self):
        now = pg.time.get_ticks()
        #added moving variable to check if the player is moving or not, if not then the player will be idle
        moving = self.acc.length_squared() > 0
        #used to check if the player is moving or not, if not then the player will be idle
        frames = self.run_frames if moving else self.idle_frames
        if not frames:
            return
        #made the animation speed faster by changing the time from 350 to 150
        if now - self.last_update > 150:
            self.last_update = now
            self.current_frame = (self.current_frame + 1) % len(frames)
            bottom = self.rect.bottom
            #added centerx to keep the player in the same position when changing frames
            centerx = self.rect.centerx
            self.image = frames[self.current_frame].copy()
            self.image.set_colorkey(BLACK)
            #added the if statement to flip the player image when moving left
            if self.dir == "left":
                self.image = pg.transform.flip(self.image, True, False)
            self.rect = self.image.get_rect()
            self.rect.bottom = bottom
            self.rect.centerx = centerx
        #removed the elif self.dir == "right": because it was causing the player to not animate when moving right

    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
                            ]
        self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
                            ]
    #updating the player position and checking for collisions with walls and coins
    def jump(self):
        # jump only if standing something
        self.rect.y += 2
        hits = pg.sprite.spritecollide(self, self.game.all_walls, False)
        self.rect.y -= 2
        if hits and not self.jumping:
            self.game.jump_sound.play()
            self.jumping = True
            self.vel.y = -PLAYER_JUMP
    
    def is_jumping(self):
        if self.vel.y > 0:
            hits = pg.sprite.spritecollide(self, self.game.all_walls, False)
            if hits:
                self.jumping = False

    def update(self):
        #added animation
        self.animate()
        #added jumping
        self.is_jumping()
        #giving gravity so it constantly falls unless jumping
        self.acc = vec(0,0)
        self.get_keys()
        self.acc.x += self.vel.x * PLAYER_FRIC
        self.acc.y += self.vel.y * PLAYER_FRIC
        self.vel += self.acc
        if abs(self.vel.x) < 0.1:
            self.vel.x = 0
        if abs(self.vel.y) < 0.1:
            self.vel.y = 0
        # self.rect.center = self.pos
        self.pos += self.vel + 0.5 * self.acc
        # self.pos += self.vel * self.game.dt + 0.5 * self.acc
        # self.pos += self.vel * self.game.dt
        hits = pg.sprite.spritecollide(self, self.game.all_coins, True)
        if hits:
            for i in range(25):
                p = Particle(self.game, hits[0].rect.centerx, hits[0].rect.centery)
            self.coins += 1
            self.game.pickup_snd.play()
            self.game.score += 1
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        if collide_with_walls(self, self.game.all_walls, 'y'):
            self.jumping = False
        self.rect.center = self.hit_rect.center

    
# making class wall
class Wall(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        # print("wall initialized")
        # print(self.rect.x)
        # print(self.rect.y)
# class coin
class Coin(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)
        self.game = game
        #size of coin
        self.image = pg.Surface((TILESIZE, TILESIZE))
        pg.draw.circle(self.image, YELLOW, (TILESIZE//2, TILESIZE//2), TILESIZE//2)
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
#making the particles for the coin
class Particle(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((5, 5))
        #particle color
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.vel = vec(randint(-180, 180), randint(-180, 180))
        self.pos = vec(x, y)
        self.speed = randint(1, 3)
        self.cooldown = Cooldown()
        self.cooldown.event_time = floor(pg.time.get_ticks()/1000)
        # print(self.pos.x)
        # print(self.pos.y)
        # print(str(len(self.game.all_particles)))

    def update(self):
        self.cooldown.ticking()
        self.pos += self.vel * self.speed * self.game.dt
    #killing the particle when cooldown is more than 1
        if self.cooldown.delta > 1:
            self.kill()
            #goes and update the particles on to the screen
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

#floor 2 for my game, maybe will finish maybe not
class floor3(Sprite):
    pass


#makign floor class 1 and 2 for each to have their own sprite from the grass.png file
#copied from wall and mob and took a bunch of code from them
#also had do ask the CS50 to get the positioning for the grass.png
class floor1(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.image.load(path.join(self.game.img_dir, "grass.png")).convert()
        #got this line from CS50
        self.image = self.image.subsurface((0, 0, 32, 32))
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y

class floor2(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        #copied code from the mob
        self.image = pg.image.load(path.join(self.game.img_dir, "grass.png")).convert()
        self.image = self.image.subsurface((0, 32, 32, 32))
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y

#copied wall, but changed color has no collision detection and is just the lake
class Lake(Sprite):
    def __init__(self, game, x, y):
        #allows the player to actually detect the lake
        self.groups = game.all_sprites, game.all_lakes
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y

#Copied base for merchant from wall and lake and floor for the sprite to show up

class Merchant(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_merchants
        Sprite.__init__(self, self.groups)
        self.game = game
        #new code from chatgpt asking to help make the backround of the sprite into the same color
        self.image = pg.image.load(path.join(self.game.img_dir, "merchant.png")).convert_alpha()
        self.image = self.image.subsurface((0, 0, 32, 32))
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y


# got the code from wall just changed how it looks like, and also made it have collision detection
class house(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(BROWN)
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y

#added fish class which is the main part of the game and made it have special effects from random and chances from 1-100
class Fish:
    #made it into a library of fish and their sprites to make it easier to add new fish and their sprites
    SPRITE_NAMES = {
        "Salmon": "salmon", "Trout": "trout", "Bass": "bass", "Catfish": "catfish", "Pike": "pike",
        "Rainbow Trout": "rainbow_trout", "Walleye": "walleye", "Perch": "perch", "Bluegill": "bluegill", "Crappie": "crappie",
        "Sturgeon": "sturgeon", "Muskellunge": "muskellunge", "Jellyfish": "jellyfish", "Eel": "eel", "Swordfish": "swordfish",
        "Golden Trout": "golden_trout", "Fish with gun": "fish_with_gun", "Shark": "shark", "Whale": "whale", "Kraken": "kraken",
        "Mermaid": "mermaid", "Sea Serpent": "sea_serpent", "Alien": "alien", "Godzilla": "godzilla", "Fisherman": "fisherman"
    }

    def __init__(self, random_traits=True):
        #determining the rarity of the fish based on a random number between 1 and 100
        number = randint(1, 10000)
        type = randint(1, 5)

        if number <= 4000:
            self.rarity = "common"
            if type == 1:
                self.name = "Salmon"
            if type == 2:
                self.name = "Trout"
            if type == 3:
                self.name = "Bass"
            if type == 4:
                self.name = "Catfish"
            if type == 5:
                self.name = "Pike"
        elif number <= 8000:
            self.rarity = "uncommon"
            if type == 1:
                self.name = "Rainbow Trout"
            if type == 2:
                self.name = "Walleye"
            if type == 3:
                self.name = "Perch"
            if type == 4:
                self.name = "Bluegill"
            if type == 5:
                self.name = "Crappie"
        elif number <= 9800:
            self.rarity = "rare"
            if type == 1:
                self.name = "Sturgeon"
            if type == 2:
                self.name = "Muskellunge"
            if type == 3:
                self.name = "Jellyfish"
            if type == 4:
                self.name = "Eel"
            if type == 5:
                self.name = "Swordfish"
        elif number == 10000:
            self.rarity = "impossible"
            if type == 1:
                self.name = "Mermaid"
            if type == 2:
                self.name = "Sea Serpent"
            if type == 3:
                self.name = "Alien"
            if type == 4:
                self.name = "Godzilla"
            if type == 5:
                self.name = "Fisherman"
        else:
            self.rarity = "legendary"
            if type == 1:
                self.name = "Golden Trout"
            if type == 2:
                self.name = "Fish with gun"
            if type == 3:
                self.name = "Shark"
            if type == 4:
                self.name = "Whale"
            if type == 5:
                self.name = "Kraken"

        self.weight = randint(1, 10)

        # base attack based on rarity
        if self.rarity == "common":
            base_attack = 10
        elif self.rarity == "uncommon":
            base_attack = 20
        elif self.rarity == "rare":
            base_attack = 35
        elif self.rarity == "legendary":
            base_attack = 50
        elif self.rarity == "impossible":
            base_attack = 100

        # base health based on rarity
        if self.rarity == "common":
            base_health = 100
        elif self.rarity == "uncommon":
            base_health = 200
        elif self.rarity == "rare":
            base_health = 350
        elif self.rarity == "legendary":
            base_health = 500
        elif self.rarity == "impossible":
            base_health = 1000

        self.health = base_health

        # storing the maximum health for healing and catching calculations
        self.max_health = base_health

        # experience and leveling
        self.level = 1
        self.xp = 0
        self.xp_to_next_level = 100
        # New fish have a level cap of 100. Older saved fish can be grandfathered in.
        self.level_cap = 100

        # evolution information
        self.evolution_stage = 0
        self.evolutions = []
        # Permanent percentage bonus earned when evolving with an Evolution Stone.
        self.evolution_bonus_percent = 0


        #got this code from chatgpt to make the attack of the fish have a random variation of -20% to +20% of the base attack
        if random_traits:
            variation = randint(-20, 20)
        else:
            # The first fish from the roulette has no random stat bonus.
            variation = 0
        self.attack = int(base_attack * (1 + variation / 100))

        effects = ["glowing", "poisonous", "electric", "frozen", "fiery", "radioactive", "mutated", "invisible", "ugly", "mogging", "agressive", "weird", "strong"]

        if random_traits:
            special = randint(1, 1000)

            if special <= 100:
                self.traits = effects[randint(0, len(effects) - 1)]
            elif special == 1000:
                self.traits = "One shot"
            else:
                self.traits = "none"
        else:
            # The roulette fish has no special trait.
            self.traits = "none"
#added crit chance to the fish, which is a 1% chance to do double damage
        self.crit_chance = 1
        self.sprite_name = self.SPRITE_NAMES.get(self.name, "salmon")
        self.image = self.load_sprite()
#added the load_sprite function to load the sprite of the fish based on its name and if it does not exist then it will create a default sprite
    # Each rectangle points to one creature on images/fish.png.
    # The coordinates follow the actual transparent sprite sheet, not equal-sized grid cells.
    SPRITE_RECTS = {
        "salmon": (0, 0, 300, 240),
        "trout": (300, 0, 300, 240),
        "bass": (600, 0, 300, 240),
        "catfish": (900, 0, 300, 240),
        "pike": (1200, 0, 300, 240),
        "rainbow_trout": (0, 240, 300, 240),
        "walleye": (300, 240, 300, 240),
        "perch": (600, 240, 300, 240),
        "bluegill": (900, 240, 300, 240),
        "crappie": (1200, 240, 300, 240),
        "sturgeon": (0, 480, 300, 240),
        "muskellunge": (300, 480, 300, 240),
        "jellyfish": (600, 480, 300, 240),
        "eel": (900, 480, 300, 240),
        "swordfish": (1200, 480, 300, 240),
        "mermaid": (0, 720, 300, 240),
        "sea_serpent": (300, 720, 300, 240),
        "alien": (600, 720, 300, 240),
        "godzilla": (900, 720, 300, 240),
        "fisherman": (1200, 720, 300, 240),
        "golden_trout": (0, 960, 300, 240),
        "fish_with_gun": (300, 960, 300, 240),
        "shark": (600, 960, 300, 240),
        "whale": (900, 960, 300, 240),
        "kraken": (1200, 960, 300, 240),
    }

    def load_sprite(self, size=(112, 72)):
        """Load this fish from the single combined base and evolution spritesheet."""
        sheet_path = path.join(path.dirname(__file__), "images", "aquatic_spritesheet.png")
        try:
            sheet = pg.image.load(sheet_path).convert_alpha()
            sprite_rect = self.SPRITE_RECTS.get(self.sprite_name)
            if sprite_rect is None:
                raise ValueError("No sprite rectangle for " + self.sprite_name)
            x, y, w, h = sprite_rect
            if getattr(self, "evolution_stage", 0) > 0:
                y += 5 * 240
            image = sheet.subsurface((x, y, w, h)).copy()
            # Remove transparent padding by cropping to the visible pixels.
            visible = image.get_bounding_rect()
            if visible.width and visible.height:
                image = image.subsurface(visible).copy()
            return pg.transform.scale(image, size)
        except (FileNotFoundError, pg.error, ValueError) as error:
            print("Could not load sprite for", self.name, ":", error)
            fallback = pg.Surface(size, pg.SRCALPHA)
            pg.draw.ellipse(fallback, (90, 170, 210), (8, 18, size[0] - 16, size[1] - 28))
            pg.draw.polygon(fallback, (90, 170, 210), [(size[0]-18, size[1]//2), (size[0]-2, 12), (size[0]-2, size[1]-12)])
            pg.draw.circle(fallback, (10, 10, 10), (size[0]//4, size[1]//2 - 3), 3)
            return fallback

    def get_sprite(self, size=(112, 72)):
        return pg.transform.scale(self.image, size)

    def deal_damage(self):
        damage = self.attack

        if randint(1, 100) <= self.crit_chance:
            damage = int(damage * 1.5)
            print("CRITICAL HIT!")

        return damage
    # giving the fish experience and leveling it up
    def gain_xp(self, amount):
        # Fish that have reached their cap cannot gain more experience.
        if self.level_cap is not None and self.level >= self.level_cap:
            return

        self.xp += amount

        while self.xp >= self.xp_to_next_level and (self.level_cap is None or self.level < self.level_cap):
            self.xp -= self.xp_to_next_level
            self.level += 1

            # increasing fish stats when leveling up
            self.max_health = int(self.max_health * 1.1)
            self.attack += 2
            self.health = self.max_health

            # increasing the amount of xp needed for the next level
            self.xp_to_next_level = int(self.xp_to_next_level * 1.25)

            print(self.name, "reached level", self.level, "!")

        # Do not keep leftover XP once a capped fish reaches level 100.
        if self.level_cap is not None and self.level >= self.level_cap:
            self.xp = 0

#added the attacks for the fish
#I had to individually make each one and it took a while
#also name them and each have different damage and accuracy based on the rarity of the fish and type of fish

class Attack_1:
    def __init__(self, fish):
        attacks = {
            "Salmon": ("Salmon Bite", 10, 90),
            "Trout": ("Trout Tail", 15, 85),
            "Bass": ("Bass Slam", 20, 80),
            "Catfish": ("Catfish Whip", 25, 75),
            "Pike": ("Pike Strike", 30, 70),

            "Rainbow Trout": ("Rainbow Tail", 20, 90),
            "Walleye": ("Walleye Bite", 25, 85),
            "Perch": ("Perch Slam", 30, 80),
            "Bluegill": ("Bluegill Whip", 35, 75),
            "Crappie": ("Crappie Strike", 40, 70),

            "Sturgeon": ("Sturgeon Tail", 30, 90),
            "Muskellunge": ("Muskellunge Bite", 35, 85),
            "Jellyfish": ("Jellyfish Slam", 40, 80),
            "Eel": ("Eel Whip", 45, 75),
            "Swordfish": ("Swordfish Strike", 50, 70),

            "Golden Trout": ("Money", 50, 90),
            "Fish with gun": ("Shoot", 55, 85),
            "Shark": ("Shark Bite", 60, 80),
            "Whale": ("Whale Slam", 65, 75),
            "Kraken": ("Kraken Strike", 70, 70),

            "Mermaid": ("Mermaid Sing", 100, 90),
            "Sea Serpent": ("Sea Serpent Bite", 105, 85),
            "Alien": ("Alien Laser", 110, 80),
            "Godzilla": ("Godzilla Breath", 115, 75),
            "Fisherman": ("Fisherman Hook", 120, 70)
        }

        self.name, self.damage, self.accuracy = attacks.get(
            fish.name, ("Basic Bite", 10, 90)
        )


class Attack_2:
    def __init__(self, fish):
        attacks = {
            "Salmon": ("River Splash", 15, 85),
            "Trout": ("Rapid Current", 20, 80),
            "Bass": ("Headbutt", 25, 75),
            "Catfish": ("Whisker Hit", 30, 70),
            "Pike": ("Lunge", 35, 65),

            "Rainbow Trout": ("Rainbow Wave", 25, 85),
            "Walleye": ("Big Hit", 30, 80),
            "Perch": ("School Swarm", 35, 75),
            "Bluegill": ("Fin Hit", 40, 70),
            "Crappie": ("Water Burst", 45, 65),

            "Sturgeon": ("Sturgeon Charge", 35, 85),
            "Muskellunge": ("Eat and Bite", 40, 80),
            "Jellyfish": ("Electric Shock", 45, 75),
            "Eel": ("Lightning Shock", 50, 70),
            "Swordfish": ("Pierce", 55, 65),

            "Golden Trout": ("Golden Fortune", 60, 85),
            "Fish with gun": ("Double Shot", 65, 80),
            "Shark": ("Hungy Hungry Sharkie", 70, 75),
            "Whale": ("Big Bellyflop", 75, 70),
            "Kraken": ("Tentacle Crush", 80, 65),

            "Mermaid": ("Siren's Bad Song", 110, 85),
            "Sea Serpent": ("Big Chomp", 115, 80),
            "Alien": ("Blow up", 120, 75),
            "Godzilla": ("Big stomp", 125, 70),
            "Fisherman": ("Fishing Boat", 130, 65)
        }

        self.name, self.damage, self.accuracy = attacks.get(
            fish.name, ("Basic Splash", 15, 85)
        )


class Attack_3:
    def __init__(self, fish):
        attacks = {
            "Salmon": ("Upstream", 25, 70),
            "Trout": ("Crash Into", 30, 65),
            "Bass": ("Play the Base", 35, 60),
            "Catfish": ("Mudslide", 40, 55),
            "Pike": ("Pike Spike", 45, 50),

            "Rainbow Trout": ("Rain Bow", 35, 70),
            "Walleye": ("Wall and an Eye", 40, 65),
            "Perch": ("Fin", 45, 60),
            "Bluegill": ("Blue Burst", 50, 55),
            "Crappie": ("Really unusual Bite", 55, 50),

            "Sturgeon": ("Perform Surgery", 45, 70),
            "Muskellunge": ("Far Lunge", 50, 65),
            "Jellyfish": ("Electric Eel", 55, 60),
            "Eel": ("Electric Jellyfish", 60, 55),
            "Swordfish": ("Ultimate Piercing", 65, 50),

            "Golden Trout": ("Midas Touch", 70, 70),
            "Fish with gun": ("Big shot", 75, 65),
            "Shark": ("Jaws???", 80, 60),
            "Whale": ("Eat the Fish", 85, 55),
            "Kraken": ("Headbutt", 90, 50),

            "Mermaid": ("A really good song", 120, 70),
            "Sea Serpent": ("Eat itself", 125, 65),
            "Alien": ("A really big big bomb", 130, 60),
            "Godzilla": ("Fire a Missile", 135, 55),
            "Fisherman": ("Catch the Fish", 140, 50)
        }

        self.name, self.damage, self.accuracy = attacks.get(
            fish.name, ("Basic Crush", 25, 70)
        )


class Special_Attack:
    #added the code under this class to make the special attack based on the fish trait and have a random damage range based on the trait
    """Build a special attack from a fish's trait without changing its base stats."""
    #made special attack a library rather than a huge if statement to make it easier to add new traits and attacks in the future
    TRAIT_ATTACKS = {
        "glowing": ("Glowing Strike", 10, 30, 80),
        "poisonous": ("Poisonous Strike", 10, 30, 70),
        "electric": ("Electric Strike", 10, 30, 75),
        "frozen": ("Frozen Strike", 15, 30, 85),
        "fiery": ("Fiery Strike", 25, 45, 65),
        "radioactive": ("Radioactive Strike", 30, 50, 60),
        "mutated": ("Mutated Strike", 40, 60, 55),
        "invisible": ("Invisible Strike", 5, 15, 90),
        "ugly": ("Ugly Strike", 1, 10, 95),
        "mogging": ("Mogging Strike", 40, 50, 50),
        "agressive": ("Aggressive Strike", 10, 30, 80),
        "weird": ("Weird Strike", 20, 40, 70),
        "strong": ("Strong Strike", 30, 50, 60),
    }
    #added this code to make the special attack based on the fish trait and have a random damage range based on the trait
    def __init__(self, fish):
        self.name = "Basic Special"
        self.damage = fish.attack * 2
        self.accuracy = 75
        if fish.traits in self.TRAIT_ATTACKS:
            self.name, low, high, self.accuracy = self.TRAIT_ATTACKS[fish.traits]
            self.damage = fish.attack + randint(low, high)


class Item:
    def __init__(self, name, effect):
        pass


# creating a net that can be used to catch fish
# basically the pokeball in pokemmon
class Medic:
    """Restores every fish in the player's collection to its maximum health."""
    def heal_all(self, fish_collection):
        healed_count = 0
        for fish in fish_collection:
            # Assign unconditionally so fish with unusual or outdated health
            # values are normalized to their own maximum health as well.
            fish.health = fish.max_health
            healed_count += 1
        return healed_count


class Net:
    def __init__(self, name="Basic Net", uses=10):
        self.name = name
        self.uses = uses

    # using one net attempt
    def use(self):
        if self.uses <= 0:
            print("Your net is broken!")
            return False

        self.uses -= 1
        return True


#another class to add a battle, basically a pokemon style battle system where the player can attack, special attack, use item, swap fish, and enemy turn
#got majority of code from ChatGPT and then modified it as well as used a bunch of code I got myself
class Battle:
    def __init__(self, player, enemy, fish_collection=None, net=None, potions=0):
        # the two main entities for the battle
        self.player = player
        self.enemy = enemy

        self.fish_collection = fish_collection if fish_collection else [player]

        #first turn is the player turn, then enemy turn, then player turn, then enemy turn, etc
        self.turn = 0
        self.special_ready = False
        self.swap_used = False
        self.battle_over = False

        # Creating the player's attacks
        self.player_attacks = [
            Attack_1(player),
            Attack_2(player),
            Attack_3(player)
        ]

        # Creating the enemy's attacks
        self.enemy_attacks = [
            Attack_1(enemy),
            Attack_2(enemy),
            Attack_3(enemy)
        ]

        # Potions purchased from the merchant are carried into battle.
        self.potions = potions

        # using a net bought from the merchant when one is provided
        self.net = net if net else Net()

    # Counting player turns
    def next_turn(self):
        self.turn += 1
        #getting ready for the special attack every 3 turns
        if self.turn % 3 == 0:
            self.special_ready = True
            print("SPECIAL ATTACK READY!")

    # Checking whether the battle has ended
    def check_battle(self):
        if self.enemy.health <= 0:
            self.enemy.health = 0
            self.battle_over = True
            print(self.enemy.name, "has been defeated!")
            print("YOU WON!")
        #checking if the player has fainted and if they have another fish to swap to, if not then the player loses
        elif self.player.health <= 0:
            self.player.health = 0
            print(self.player.name, "has fainted!")
            available = [
                fish for fish in self.fish_collection
                #changed the code to check if the fish is not the player and if the fish has health greater than 0 so that then the player can swap to that fish
                if fish.health > 0 and fish is not self.player
            ]
            if available:
                print("Choose another fish!")
            else:
                #if there are no available fish to swap to, then the player loses
                self.battle_over = True
                print("YOU LOST!")

        return self.battle_over

    # Calculating damage
    def calculate_damage(self, attack, attacker):

        if randint(1, 100) > attack.accuracy:
            print("The attack missed!")
            return 0

        # Increase regular attack damage by 2 for every level above level 1.
        # This matches the +2 attack stat gained whenever a fish levels up.
        damage = attack.damage + ((attacker.level - 1) * 2)
        evolution_bonus = getattr(attacker, "evolution_bonus_percent", 0)
        damage = int(damage * (1 + evolution_bonus / 100))

        # Critical hit
        if randint(1, 100) <= attacker.crit_chance:
            damage = int(damage * 1.5)
            print("CRITICAL HIT!")

        return damage

    # Player regular attack
    def attack(self, attack_number):
        if self.battle_over:
            return

        if attack_number < 1 or attack_number > 3:
            print("Invalid attack!")
            return

        attack = self.player_attacks[attack_number - 1]

        print(self.player.name, "used", attack.name)

        damage = self.calculate_damage(attack, self.player)

        self.enemy.health -= damage

        print("Damage:", damage)
        print("Enemy health:", max(0, self.enemy.health))

        self.next_turn()
        self.check_battle()

        if not self.battle_over:
            self.enemy_turn()

    # Special attack
    def special_attack(self):
        if self.battle_over:
            return

        if not self.special_ready:
            print("Special attack is not ready!")
            return

        self.special_ready = False

        print(self.player.name, "used its SPECIAL ATTACK!")

        # One Shot trait
        if self.player.traits == "One shot":
            damage = 1000000
            print("ONE SHOT!")
#added the else statement to make the special attack based on the fish trait and have a random damage range based on the trait
        else:
            special = Special_Attack(self.player)
            print("Special move:", special.name)
            damage = special.damage
            if randint(1, 100) > special.accuracy:
                print("The special attack missed!")
                damage = 0

        self.enemy.health -= damage

        print("Special damage:", damage)
        print("Enemy health:", max(0, self.enemy.health))
#added the next turn and check battle to make sure the player can use the special attack every 3 turns
        self.next_turn()
        self.check_battle()

        if not self.battle_over:
            self.enemy_turn()

    # Using items
    def use_item(self):
        if self.battle_over:
            return

        if self.potions <= 0:
            print("You have no potions!")
            return

        if self.player.health >= self.player.max_health:
            print("Your fish does not need healing!")
            return

        self.potions -= 1

        self.player.health += 50

        if self.player.health > self.player.max_health:
            self.player.health = self.player.max_health

        print("Used a potion!")
        print("Your health:", self.player.health)
        print("Potions left:", self.potions)

        self.next_turn()
        self.enemy_turn()

    # Swapping fish
    def swap(self, fish):
        if self.battle_over:
            return

        if self.swap_used:
            print("You already swapped this battle!")
            return

        if fish not in self.fish_collection:
            print("You do not own this fish!")
            return

        if fish.health <= 0:
            print("This fish has fainted!")
            return

        if fish == self.player:
            print("This fish is already battling!")
            return

        self.player = fish

        self.player_attacks = [
            Attack_1(fish),
            Attack_2(fish),
            Attack_3(fish)
        ]

        self.swap_used = True

        print("Swapped to", fish.name)

        self.next_turn()
        self.enemy_turn()

    def catch_fish(self):
        if self.battle_over:
            return

        catch_chance = 50  # Base catch chance

        # Evolution bonuses improve the active fish's chance to catch opponents.
        catch_chance += getattr(self.player, "evolution_bonus_percent", 0)

        # Modify catch chance based on enemy rarity
        if self.enemy.rarity == "common":
            catch_chance += 20
        elif self.enemy.rarity == "uncommon":
            catch_chance += 10
        elif self.enemy.rarity == "rare":
            catch_chance -= 10
        elif self.enemy.rarity == "legendary":
            catch_chance -= 20
        elif self.enemy.rarity == "impossible":
            catch_chance -= 30

        # the fish must be below 10 percent health before it can be caught
        if self.enemy.health < self.enemy.max_health * 0.2:

            # using one net only when the fish is weak enough to catch
            if not self.net.use():
                return

            catch_chance = min(95, max(1, catch_chance))
            if randint(1, 100) <= catch_chance:
                print("You caught the", self.enemy.name + "!")
                self.fish_collection.append(self.enemy)
                self.battle_over = True
            else:
                print("The", self.enemy.name, "escaped!")
                self.next_turn()
                self.enemy_turn()
        else:
            print("The fish is too strong to catch! Lower its health first.")
            self.next_turn()
            self.enemy_turn()

    # Enemy turn
    def enemy_turn(self):
        if self.battle_over:
            return

        # Randomly choosing one of the enemy's attacks
        attack = self.enemy_attacks[randint(0, 2)]

        print(self.enemy.name, "used", attack.name)

        damage = self.calculate_damage(attack, self.enemy)

        self.player.health -= damage

        print("Damage taken:", damage)
        print("Your health:", max(0, self.player.health))

        self.check_battle()


#making mob
class Mob(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_mobs
        Sprite.__init__(self, self.groups)
        self.game = game
        #loading from the spritesheet and adding in mob
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.load_images()
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
        # self.image.fill(RED)
        self.rect = self.image.get_rect()
        #speed for mob
        self.speed = 80
        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        self.dir = "none"
        self.last_update = 0
        self.current_frame = 0
        #changed the hit rect to be smaller than the mob so that it can move around the player and not get stuck on the player
        self.hit_rect = MOB_HIT_RECT.copy()
        #debugging to see for mob and if it spawns or not
        print("mob initialized")
        print(self.rect.x)
        print(self.rect.y)
    #mob animation and movement
    def load_images(self):
            self.idle_frames = [self.spritesheet.get_image(64,0,TILESIZE, TILESIZE),
                                self.spritesheet.get_image(96,0,TILESIZE, TILESIZE)
                                ]
            self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                                self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
                                ]    
    #animation for mob
    def animate(self):
            # use the time element to get now
            now = pg.time.get_ticks()
            if self.dir == "none":
                if now - self.last_update > 350:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                    bottom = self.rect.bottom
                    self.image = self.idle_frames[self.current_frame]
                    self.image.set_colorkey(BLACK)
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
            elif self.dir == "right":
                pass

    # uses autocpomplete to fill in the rest of the code for the update method
    #chasing the player with the mob
    def chase(self, obj):
        if self.pos.x < obj.pos.x:
            self.vel.x = self.speed
            self.dir = "right"
        elif self.pos.x > obj.pos.x:
            self.vel.x = -self.speed
            self.dir = "left"
        else:
            self.vel.x = 0

        if self.pos.y < obj.pos.y:
            self.vel.y = self.speed
        elif self.pos.y > obj.pos.y:
            self.vel.y = -self.speed
        else:
            self.vel.y = 0
    #added the update method to make the mob chase the player and animate the mob
    def update(self):
        if self.game.battle is not None:
            return
        self.animate()

        self.chase(self.game.player)
        self.rect.center = self.pos
        self.pos += self.vel * self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center
