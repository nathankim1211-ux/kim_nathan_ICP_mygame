# This file was created by Nathan Kim
# Code inspired by game dev Chris Bradfield who was inspired by Notch

#imports python & changes abbreviation to pg
import pygame as pg
import ast
from random import randint

from os import path
#imports sprites
from sprites import *

#imports settings
from settings import *

from utils import *

# Why are wer making game a class?
# Why is it capitalized
# What is init?
# What is pass?

# Data types: boolean, JSON, integer, strings
# Input (events): Keyboard, mouse, right click, voice,
# power button, eye tracking, camera, gyroscoping, electrostatic, location, volume
# microphone - zelda game where you blow out a candle with the mic

# Process: cursor position, position of the player, score, enemy position, velocity,
# aim in FPS,

# Output: Graphics - things are drawn, sounds: jump, power, walking, haptics

# GOALS: Explore the map, fish, collect different fish, and improve your fish.
# RULES: Use F near a lake to fish. Use E near the merchant to open the store.
# FEEDBACK: The game displays messages when you buy, sell, or cannot afford an item.
# FREEDOM: Choose which fish to keep, sell, and which items to buy.


# DESIGN GOALS
# 1. Goals: Collect rare fish, level them up, and evolve them.
# 2. Rules: Fish can only be caught when their health is below 20%.
# 3. Feedback: Display messages when catching fish, winning battles,
#    buying items, and selling fish.
# 4. Freedom: Allow players to explore, choose which fish to keep,
#    buy items, and decide which fish to use in battle.
# creating the class game


class Game:
    def __init__(self):
        pg.init()
        pg.mixer.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        print("game initialized...")
        pg.display.set_caption(TITLE)
        self.running = True
        self.playing = True
        self.clock = pg.time.Clock()
        self.score = 0
        self.high_score = 0
        self.shop_open = False
        self.shop_message = ""
        self.show_fish = False
        self.show_evolution = False
        self.evolution_scroll = 0
        self.inventory_open = False
        self.inventory_scroll = 0
        self.help_open = False
        self.battle = None
        self.battle_mob = None
        self.battle_message = ""
        self.battle_message_until = 0
        self.battle_swap_open = False
        self.potion_inventory = 0
        self.medic = Medic()

    # adding the images and audio
    def load_data(self, map):
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "highscore.txt")
        self.progress_save_file = path.join(self.game_dir, "savegame.txt")

        self.img_dir = path.join(self.game_dir, 'images')
        # sound handling
        self.snd_dir = path.join(self.game_dir, 'audio')
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "audio_pickup.wav"))
        self.jump_sound = pg.mixer.Sound(path.join(self.snd_dir, "audio_pickup.wav"))
        self.map = Map(path.join(self.game_dir, map))
        #added the try and except to fix the error with the high score file not being created
        try:
            #added the encoding to utf-8 to fix the error with the high score file
            with open(self.game_save_file, 'x', encoding="utf-8") as file:
                file.write("0")
            print("High score file created.")
        except FileExistsError:
            print("File already exists")

        with open(self.game_save_file, 'r') as file:
            try:
                self.high_score = int(file.read())
            except:
                # self.high_score = 0
                print("high score not read...")

    def new(self):
        #loading the map and all of the sprites
        self.load_data('level1.txt')
        print(self.map.data)
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.all_floors = pg.sprite.Group()
        self.all_lakes = pg.sprite.Group()
        self.all_merchants = pg.sprite.Group()
        self.all_houses = pg.sprite.Group()

        # player fish and items
        # The player starts without fish. Their first fishing attempt uses the roulette.
        self.fish_collection = []
        self.fishing_state = None
        self.fishing_message = ""
        self.fishing_message_until = 0
        self.fishing_bite_at = 0
        self.fishing_bite_deadline = 0
        self.fishing_result_until = 0
        self.fishing_selected_fish = None
        self.fishing_spin_started = 0
        self.fishing_last_spin = 0
        self.fishing_spin_interval = 70
        self.fishing_spin_index = 0
        self.fishing_fish_names = [
            "Salmon", "Trout", "Bass", "Catfish", "Pike",
            "Rainbow Trout", "Walleye", "Perch", "Bluegill", "Crappie",
            "Sturgeon", "Muskellunge", "Jellyfish", "Eel", "Swordfish",
            "Golden Trout", "Fish with gun", "Shark", "Whale", "Kraken",
            "Mermaid", "Sea Serpent", "Alien", "Godzilla", "Fisherman"
        ]
        self.nets = [Net()]
        self.evolution_stones = 0

        #enumerating the rows and columns of the map to create all of the walls, mobs, and coins
        #Adding floor as well
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == '.':
                    floor1(self, col, row)
                if tile == 'G':
                    floor2(self, col, row)

        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == '1':
                    Wall(self, col, row)
                if tile == ';':
                    Mob(self, col, row)
                if tile == 'C':
                    Coin(self, col, row)
                #added lake now
                if tile == 'L':
                    Lake(self, col, row)
                if tile == 'M':
                    Merchant(self, col, row)
                if tile == 'H':
                    house(self, col, row)

        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == 'P':
                    self.player = Player(self, col, row)

        # Load saved progress after creating the player and starting inventory.
        self.load_game()

        pg.mixer.music.load(path.join(self.snd_dir, "bg.mp3"))
        pg.mixer.music.play(loops=-1)

    # Save the player's progress in a separate JSON file.
    def save_game(self):
        if not hasattr(self, "player"):
            return

        save_data = {
            "coins": self.player.coins,
            "score": self.score,
            "player_x": self.player.pos.x,
            "player_y": self.player.pos.y,
            "evolution_stones": self.evolution_stones,
            "potions": self.potion_inventory,
            "nets": [{"name": net.name, "uses": net.uses} for net in self.nets],
            "fish": []
        }

        for fish in self.fish_collection:
            save_data["fish"].append({
                "name": fish.name,
                "rarity": fish.rarity,
                "weight": fish.weight,
                "health": fish.health,
                "max_health": fish.max_health,
                "attack": fish.attack,
                "traits": fish.traits,
                "level": fish.level,
                "xp": fish.xp,
                "xp_to_next_level": fish.xp_to_next_level,
                "level_cap": fish.level_cap,
                "evolution_stage": fish.evolution_stage,
                "evolutions": fish.evolutions,
                "crit_chance": fish.crit_chance,
                "evolution_bonus_percent": getattr(fish, "evolution_bonus_percent", 0)
            })

        try:
            with open(self.progress_save_file, "w", encoding="utf-8") as file:
                file.write(str(save_data))
        except (OSError, TypeError) as error:
            print("Could not save game:", error)

    # Restore saved progress. If there is no save file, keep the starter inventory.
    def load_game(self):
        if not path.exists(self.progress_save_file):
            return

        try:
            with open(self.progress_save_file, "r", encoding="utf-8") as file:
                save_data = ast.literal_eval(file.read())

            self.player.coins = save_data.get("coins", 0)
            self.score = save_data.get("score", 0)
            if "player_x" in save_data and "player_y" in save_data:
                self.player.pos.x = save_data["player_x"]
                self.player.pos.y = save_data["player_y"]
                self.player.hit_rect.center = (self.player.pos.x, self.player.pos.y)
                self.player.rect.center = self.player.hit_rect.center
            self.evolution_stones = save_data.get("evolution_stones", 0)
            self.potion_inventory = save_data.get("potions", 0)
            self.nets = [Net(item.get("name", "Basic Net"), item.get("uses", 10))
                         for item in save_data.get("nets", [])]

            saved_fish = save_data.get("fish", [])
            if "fish" in save_data:
                self.fish_collection = []
                for item in saved_fish:
                    fish = Fish()
                    for attribute in ("name", "rarity", "weight", "health", "max_health",
                                      "attack", "traits", "level", "xp", "xp_to_next_level",
                                      "evolution_stage", "evolutions", "crit_chance",
                                      "evolution_bonus_percent"):
                        if attribute in item:
                            setattr(fish, attribute, item[attribute])

                    # Existing save files have no level_cap field, so their fish stay grandfathered in.
                    # New fish save level_cap=100 and keep that cap after loading.
                    fish.level_cap = item.get("level_cap", None)

                    # Reload the correct sprite after restoring the saved fish name.
                    fish.sprite_name = fish.SPRITE_NAMES.get(fish.name, "salmon")
                    fish.image = fish.load_sprite()
                    self.fish_collection.append(fish)

            if not self.nets:
                self.nets = [Net()]

            print("Game progress loaded!")
        except (OSError, ValueError, TypeError, KeyError) as error:
            print("Could not load save file:", error)
#added and changed to make it so that the player can fish and catch a fish when the fishing state is "bite" and the player presses the space key
    # Start fishing when the player is close enough to a lake.
    def start_fishing(self):
        if self.fishing_state is not None:
            return

        now = pg.time.get_ticks()

        # If the player has no fish, use the roulette to award a permanent starter fish.
        if not self.fish_collection:
            self.fishing_state = "roulette"
            self.fishing_selected_fish = Fish(random_traits=False)
            self.fishing_spin_started = now
            self.fishing_last_spin = now
            self.fishing_spin_interval = 70
            self.fishing_spin_index = 0
            self.fishing_message = "Choosing your first fish..."
            self.fishing_message_until = 0
        else:
            self.fishing_state = "waiting"
            self.fishing_bite_at = now + randint(3000, 7000)
            self.fishing_message = "You cast your line. Wait for a bite..."
            self.fishing_message_until = 0

    # Update the fishing timer and the first-fish roulette animation.
    def update_fishing(self):
        now = pg.time.get_ticks()
        if self.fishing_state is None:
            if self.fishing_message and self.fishing_message_until and now >= self.fishing_message_until:
                self.fishing_message = ""
            return

        if self.fishing_state == "waiting" and now >= self.fishing_bite_at:
            self.fishing_state = "bite"
            self.fishing_bite_deadline = now + 3000
            self.fishing_message = "A fish is biting! Press SPACE!"

        elif self.fishing_state == "bite" and now >= self.fishing_bite_deadline:
            self.fishing_state = None
            self.fishing_message = "The fish got away. Press F to try again."
            self.fishing_message_until = now + 3000

        elif self.fishing_state == "result" and now >= self.fishing_result_until:
            self.fishing_state = None

        elif self.fishing_state == "roulette":
            elapsed = now - self.fishing_spin_started
            # The roulette slows down as it approaches the selected fish.
            self.fishing_spin_interval = 70 + int((min(elapsed, 3500) / 3500) ** 2 * 300)

            if now - self.fishing_last_spin >= self.fishing_spin_interval:
                self.fishing_last_spin = now
                self.fishing_spin_index = (self.fishing_spin_index + 1) % len(self.fishing_fish_names)

            if elapsed >= 3500:
                fish = self.fishing_selected_fish
                self.fish_collection.append(fish)
                self.fishing_spin_index = self.fishing_fish_names.index(fish.name)
                self.fishing_selected_fish = None
                self.fishing_state = "result"
                self.fishing_result_until = now + 1400
                self.fishing_message = "Your first fish is " + fish.name + "! It has been added permanently."
                self.fishing_message_until = now + 3500
                self.save_game()

    # Catch a normal fish after the player reacts to the bite.
    def catch_fishing_fish(self):
        fish = Fish()
        self.fish_collection.append(fish)
        self.fishing_state = None
        self.fishing_message = "You caught a " + fish.rarity + " " + fish.name + "!"
        self.fishing_message_until = pg.time.get_ticks() + 3500
        self.save_game()

    # The player must always keep at least one fish.
    def can_remove_fish(self):
        return len(self.fish_collection) > 1

    def can_fish(self):
        for lake in self.all_lakes:
            if lake.rect.inflate(TILESIZE * 2, TILESIZE * 2).colliderect(self.player.rect):
                return True
        return False

    # checking whether the player is close enough to a merchant
    def can_shop(self):
        for merchant in self.all_merchants:
            if merchant.rect.inflate(TILESIZE * 2, TILESIZE * 2).colliderect(self.player.rect):
                return True
        return False

    # finding a net that still has uses remaining
    def get_net(self):
        for net in self.nets:
            if net.uses > 0:
                return net
        return None

    # opening the merchant store and handling purchases and sales
    def shop_events(self, key):
        if key == pg.K_ESCAPE or key == pg.K_e:
            if self.show_evolution:
                self.show_evolution = False
                self.shop_message = "Returned to the merchant store."
            else:
                self.shop_open = False
                self.show_fish = False
            return

        # Evolution Chamber controls take priority over normal merchant controls.
        if self.show_evolution:
            if key == pg.K_UP:
                self.evolution_scroll = max(0, self.evolution_scroll - 1)
                return
            if key == pg.K_DOWN:
                max_page = max(0, (len(self.fish_collection) - 1) // 9)
                self.evolution_scroll = min(max_page, self.evolution_scroll + 1)
                return
            if pg.K_1 <= key <= pg.K_9:
                fish_index = self.evolution_scroll * 9 + (key - pg.K_1)
                if fish_index >= len(self.fish_collection):
                    self.shop_message = "There is no fish in that slot."
                    return

                fish = self.fish_collection[fish_index]
                if fish.evolution_stage > 0:
                    self.shop_message = fish.name + " has already evolved."
                elif fish.level < 20:
                    self.shop_message = fish.name + " must reach level 20 first."
                elif self.evolution_stones < 1:
                    self.shop_message = "You need an Evolution Stone. Buy one for 15 coins."
                else:
                    earned_bonus = max(0, (fish.level - 20) // 10)
                    fish.evolution_bonus_percent = getattr(fish, "evolution_bonus_percent", 0) + earned_bonus
                    multiplier = 1 + earned_bonus / 100
                    fish.attack = max(1, round(fish.attack * multiplier))
                    fish.max_health = max(1, round(fish.max_health * multiplier))
                    fish.health = fish.max_health
                    fish.crit_chance = min(100, fish.crit_chance + earned_bonus)
                    fish.evolution_stage = 1
                    fish.evolutions = list(getattr(fish, "evolutions", [])) + ["Evolved"]
                    fish.level = 1
                    fish.xp = 0
                    fish.xp_to_next_level = 100
                    self.evolution_stones -= 1
                    fish.image = fish.load_sprite()
                    self.shop_message = (
                        fish.name + " evolved! Level reset to 1. Permanent bonus: "
                        + str(earned_bonus) + "%. Total evolution bonus: "
                        + str(fish.evolution_bonus_percent) + "%"
                    )
                    self.save_game()
                return
            return

        if key == pg.K_o:
            self.show_evolution = True
            self.show_fish = False
            self.evolution_scroll = 0
            self.shop_message = "Choose a fish to evolve. It must be level 20 or higher."
            return

        if key == pg.K_n:
            if self.player.coins >= 5:
                self.player.coins -= 5
                self.nets.append(Net())
                self.shop_message = "Bought a Basic Net for 5 coins."
            else:
                self.shop_message = "You need 5 coins to buy a net."

        elif key == pg.K_c:
            if self.player.coins >= 10:
                self.player.coins -= 10
                fish = Fish(random_traits=False)
                common_names = ["Salmon", "Trout", "Bass", "Catfish", "Pike"]
                fish.name = common_names[randint(0, len(common_names) - 1)]
                fish.rarity = "common"
                fish.attack = 10
                fish.health = 100
                fish.max_health = 100
                fish.traits = "none"
                fish.sprite_name = fish.SPRITE_NAMES.get(fish.name, "salmon")
                fish.image = fish.load_sprite()
                self.fish_collection.append(fish)
                self.shop_message = "Bought a common " + fish.name + " for 10 coins."
            else:
                self.shop_message = "You need 10 coins to buy a common fish."

        elif key == pg.K_m:
            if not self.fish_collection:
                self.shop_message = "You have no fish to heal."
            elif self.player.coins >= 1:
                self.player.coins -= 1
                healed_count = self.medic.heal_all(self.fish_collection)
                self.save_game()
                self.shop_message = "Medic restored all " + str(healed_count) + " fish to full health for 1 coin."
            else:
                self.shop_message = "You need 1 coin to use the Medic."

        elif key == pg.K_p:
            if self.player.coins >= 10:
                self.player.coins -= 10
                self.potion_inventory += 1
                self.shop_message = "Bought a Potion for 10 coins."
            else:
                self.shop_message = "You need 10 coins to buy a potion."

        elif key == pg.K_s:
            if self.player.coins >= 15:
                self.player.coins -= 15
                self.evolution_stones += 1
                self.shop_message = "Bought an Evolution Stone for 15 coins."
            else:
                self.shop_message = "You need 15 coins to buy an Evolution Stone."

        elif key == pg.K_v:
            self.show_fish = not self.show_fish
            self.shop_message = "Press a fish number to sell it." if self.show_fish else ""

        elif self.show_fish and pg.K_1 <= key <= pg.K_9:
            fish_number = key - pg.K_1
            if fish_number < len(self.fish_collection):
                if not self.can_remove_fish():
                    self.shop_message = "You must keep at least one fish."
                else:
                    fish = self.fish_collection[fish_number]
                    sell_prices = {
                        "common": 5,
                        "uncommon": 10,
                        "rare": 20,
                        "legendary": 50,
                        "impossible": 100
                    }
                    base_price = sell_prices.get(fish.rarity, 5)
                    fish_level = max(1, getattr(fish, "level", 1))
                    price = round(base_price * (1.05 ** (fish_level - 1)))
                    self.player.coins += price
                    self.fish_collection.pop(fish_number)
                    self.shop_message = "Sold " + fish.name + " (Level " + str(fish_level) + ") for " + str(price) + " coins."
            else:
                self.shop_message = "There is no fish with that number."

        self.save_game()

#battle functions to make it so that the player can battle a mob when fishing
#gpt helped a ton with battle code as I did not know how to make it work properly, but majority of code was self made just needed help on the names for variables and such
    def start_battle(self, mob):
        #goes anc checks if the player has any fish to battle with and if the player is already in a battle
        if self.battle is not None or not self.fish_collection:
            return
        available = [fish for fish in self.fish_collection if fish.health > 0]
        if not available:
            #if the player has no fish to battle with, the player is returned to their spawn point and a message is displayed
            self.battle_message = "All your fish have fainted. Visit a clinic to recover."
            self.battle_message_until = pg.time.get_ticks() + 3500
            return
        #if the player has fish to battle with, a new battle is started with the first available fish and a new enemy fish is created
        enemy = Fish()
        self.battle = Battle(available[0], enemy, self.fish_collection, self.get_net(), self.potion_inventory)
        self.battle_mob = mob
        self.battle_message = mob.name if hasattr(mob, "name") else "A wild fish appeared!"
        self.battle_swap_open = False
    #checks if the battle is over and handles the outcome, including awarding XP to surviving fish, displaying messages, and saving the game state
    def finish_battle_if_needed(self):
        if self.battle is None:
            return
        battle = self.battle
        #if the enemy health is zero or the battle is over and the enemy is in the players fish collection, it awards XP to surviving fish, displays a victory message, and saves the game state
        if battle.enemy.health <= 0 or (battle.battle_over and battle.enemy in self.fish_collection):
            battle.enemy.health = max(0, battle.enemy.health)
            for fish in self.fish_collection:
                if fish.health > 0:
                    fish.gain_xp(50)
            self.battle_message = "Victory! Your fish gained 50 XP."
            self.battle_message_until = pg.time.get_ticks() + 3500
            #checks if the battle mob exists and removes it from the game
            if self.battle_mob:
                self.battle_mob.kill()
            self.battle = None
            self.battle_mob = None
            self.save_game()
            return
        # if the player health is zero, it checks if there are any surviving fish in the player's collection.
        living = [fish for fish in self.fish_collection if fish.health > 0]
        #checks if there are any surviving fish in the player's collection.
        if battle.player.health <= 0:
            if living:
                battle.player = living[0]
                #goes and resets the player's attacks to the new fish's attacks and sets swap_used to False, allowing the player to continue battling with a new fish.
                battle.player_attacks = [Attack_1(battle.player), Attack_2(battle.player), Attack_3(battle.player)]
                battle.swap_used = False
                self.battle_message = "Your fish fainted. " + living[0].name + " was sent out."
                battle.enemy_turn()
            #checks if there are no surviving fish in the team
            else:
                self.battle_message = "Your team has fainted. You were returned to your starting point."
                self.battle_message_until = pg.time.get_ticks() + 3500
                self.player.pos = self.player.spawn_pos.copy()
                self.player.hit_rect.center = self.player.pos
                self.player.rect.center = self.player.hit_rect.center
                self.battle = None
                self.battle_mob = None
                self.save_game()
                return
        #checks if battle is over.
        if battle.battle_over:
            self.battle_message = "Battle ended. Press ENTER to continue."
    #handles the player input during the battle
    def handle_battle_key(self, key):
        #checks if the battle is none, if it is does nothing
        if self.battle is None:
            return
        battle = self.battle
        #checks to see if the battle is over, if it is, it calls finish_battle_if_needed and returns
        if battle.battle_over:
            self.finish_battle_if_needed()
            return
        #checks to see if the battle swap menu is open, if it is, it checks for the escape or tab key to close the menu
        if self.battle_swap_open:
            if key == pg.K_ESCAPE or key == pg.K_TAB:
                self.battle_swap_open = False
                return
            #checks to see if the key pressed is between 1 and 9, if it is, it calculates the index of the fish to switch to based on the key pressed and checks if the index is valid. If it is, it switches to that fish
            if pg.K_1 <= key <= pg.K_9:
                index = key - pg.K_1
                living = [fish for fish in self.fish_collection if fish.health > 0 and fish is not battle.player]
                if index < len(living):
                    target = living[index]
                    battle.player = target
                    battle.player_attacks = [Attack_1(target), Attack_2(target), Attack_3(target)]
                    battle.swap_used = True
                    # Switching fish is a selection action, so it does not
                    # consume a turn or allow the enemy to attack immediately.
                    self.battle_message = "Switched to " + target.name
            return
        #the nine keys correspond to the three attacks, the special attack, using a potion, and attempting to catch the enemy fish. The tab key opens the battle swap menu.
        if key == pg.K_1:
            battle.attack(1)
            self.battle_message = "You used " + battle.player_attacks[0].name
        elif key == pg.K_2:
            battle.attack(2)
            self.battle_message = "You used " + battle.player_attacks[1].name
        elif key == pg.K_3:
            battle.attack(3)
            self.battle_message = "You used " + battle.player_attacks[2].name
        elif key == pg.K_4:
            if battle.special_ready:
                battle.special_attack()
                self.battle_message = "Special attack used!"
            else:
                self.battle_message = "Your special attack is not ready yet."
        elif key == pg.K_5:
            before = battle.potions
            battle.use_item()
            self.potion_inventory = battle.potions
            self.save_game()
            self.battle_message = "Potion used." if battle.potions < before else "No potion used."
        elif key == pg.K_6:
            before = len(self.fish_collection)
            battle.catch_fish()
            self.battle_message = "Fish caught!" if len(self.fish_collection) > before else "Catch attempt finished."
        elif key == pg.K_TAB:
            self.battle_swap_open = True
            return
        self.finish_battle_if_needed()
        self.save_game()
    #drawing the fish from the fish collection to the screen
    #got code from gpt since I was having trouble with the code and it was not working properly
    def draw_fish_icon(self, fish, x, y, size=(92, 58)):
        self.screen.blit(fish.get_sprite(size), (x, y))
    #showing the inventory of the player and all of the fish in the inventory
    #got majority from gpt since I had no clue how to make inventory work
    def draw_inventory(self):
        overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 215))
        self.screen.blit(overlay, (0, 0))
        #could do draw text by myself
        self.draw_text("FISH COLLECTION", 32, WHITE, 28, 20)
        self.draw_text("TAB: Close   |   Keep at least one fish", 18, YELLOW, 30, 62)
        self.draw_text("Coins: " + str(self.player.coins) + "    Nets: " + str(len(self.nets)), 18, WHITE, 30, 90)
        columns = 3
        cell_w = max(150, (WIDTH - 60) // columns)
        cell_h = 112
        visible_rows = max(1, (HEIGHT - 145) // cell_h)
        start = self.inventory_scroll * columns
        #needed help for this
        for i, fish in enumerate(self.fish_collection[start:start + visible_rows * columns]):
            index = start + i
            col = i % columns
            row = i // columns
            x = 28 + col * cell_w
            y = 125 + row * cell_h
        #did most of this code myself, but got help from gpt to make it look better and more organized
            pg.draw.rect(self.screen, (35, 42, 55), (x, y, cell_w - 12, cell_h - 8), border_radius=8)
            self.draw_fish_icon(fish, x + 5, y + 20, (92, 62))
            self.draw_text(str(index + 1) + ". " + fish.name, 17, WHITE, x + 98, y + 12)
            self.draw_text(fish.rarity.title() + "  Lv." + str(fish.level), 14, YELLOW, x + 98, y + 37)
            self.draw_text("HP " + str(max(0, fish.health)) + "/" + str(fish.max_health), 14, WHITE, x + 98, y + 59)
            self.draw_text("ATK " + str(fish.attack) + "  " + fish.traits, 12, WHITE, x + 98, y + 80)
        self.draw_text("Use UP and DOWN to scroll", 15, WHITE, 30, HEIGHT - 28)
    #drawing the battle screen and all of the information about the player and enemy fish
    def draw_battle(self):
        overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        overlay.fill((7, 12, 24, 238))
        self.screen.blit(overlay, (0, 0))
        battle = self.battle
        #did text myself, but got help from gpt to change size as it was little off
        self.draw_text("WILD ENCOUNTER", 30, WHITE, 30, 20)
        self.draw_text("Enemy", 20, YELLOW, WIDTH - 330, 82)
        self.draw_fish_icon(battle.enemy, WIDTH - 310, 105, (230, 145))
        self.draw_text(battle.enemy.name + "  " + battle.enemy.rarity.title(), 20, WHITE, WIDTH - 330, 255)
        self.draw_text("HP " + str(max(0, battle.enemy.health)) + "/" + str(battle.enemy.max_health), 18, WHITE, WIDTH - 330, 285)
        self.draw_text("Your fish", 20, YELLOW, 30, 82)
        self.draw_fish_icon(battle.player, 35, 110, (230, 145))
        self.draw_text(battle.player.name + "  Lv." + str(battle.player.level), 20, WHITE, 30, 255)
        self.draw_text("HP " + str(max(0, battle.player.health)) + "/" + str(battle.player.max_health), 18, WHITE, 30, 285)
        pg.draw.rect(self.screen, (65, 65, 75), (30, 320, 230, 14), border_radius=5)
        ratio = max(0, battle.player.health) / max(1, battle.player.max_health)
        pg.draw.rect(self.screen, (60, 205, 105), (30, 320, int(230 * ratio), 14), border_radius=5)
        pg.draw.rect(self.screen, (65, 65, 75), (WIDTH - 330, 320, 230, 14), border_radius=5)
        ratio = max(0, battle.enemy.health) / max(1, battle.enemy.max_health)
        pg.draw.rect(self.screen, (205, 75, 75), (WIDTH - 330, 320, int(230 * ratio), 14), border_radius=5)

        # Show the enemy's remaining health percentage beside its health bar.
        enemy_health_percent = max(0, min(100, ratio * 100))
        self.draw_text(f"{enemy_health_percent:.1f}%", 16, WHITE, WIDTH - 90, 316)
        pg.draw.line(self.screen, (100, 110, 130), (25, 355), (WIDTH - 25, 355), 2)
        #checks to see if the battle swap menu is open
        if self.battle_swap_open:
            self.draw_text("CHOOSE A FISH TO SWITCH TO", 22, YELLOW, 30, 375)
            choices = [fish for fish in self.fish_collection if fish.health > 0 and fish is not battle.player]
            for i, fish in enumerate(choices[:9]):
                x = 30 + (i % 3) * 260
                y = 415 + (i // 3) * 105
                #goes and draws the fish icon, name, and health of the fish in the battle swap menu
                self.draw_fish_icon(fish, x, y, (100, 68))
                self.draw_text(str(i + 1) + ". " + fish.name, 16, WHITE, x + 105, y + 8)
                self.draw_text("HP " + str(fish.health) + "/" + str(fish.max_health), 14, WHITE, x + 105, y + 32)
            self.draw_text("TAB or ESC to go back", 16, WHITE, 30, HEIGHT - 35)
        #checks to see if the battle is over and displays a message accordingly
        elif battle.battle_over:
            self.draw_text(self.battle_message or "Battle finished", 25, YELLOW, 30, 390)
            self.draw_text("Press ENTER to continue", 18, WHITE, 30, 440)
        #checks to see if the battle is not over and displays the player's turn and available actions
        else:
            self.draw_text("YOUR TURN", 22, YELLOW, 30, 375)
            self.draw_text("1  " + battle.player_attacks[0].name + "     2  " + battle.player_attacks[1].name + "     3  " + battle.player_attacks[2].name, 17, WHITE, 30, 415)
            self.draw_text("4  Special: " + ("READY" if battle.special_ready else "Charging"), 17, WHITE, 30, 450)
            self.draw_text("5  Potion (" + str(battle.potions) + ")     6  Catch (enemy below 20% HP)     TAB  Switch fish", 17, WHITE, 30, 485)
            self.draw_text(self.battle_message, 16, YELLOW, 30, HEIGHT - 40)

    def run(self):
        self.playing = True
        while self.playing:
            #adding a clock to later use for the game
            self.dt = self.clock.tick(FPS) / 1000
            self.events()
            self.update()
            self.draw()

    #seeing if the user has quit the game or not as well as if the user has pressed the f key to fish and are near a lake
    def events(self):
        #helps see if the user has quit the game or not as well as if the user has pressed the f key to fish and are near a lake
        for event in pg.event.get():
            if event.type == pg.KEYDOWN:
                if self.battle is not None:
                    #checks if the battle is over and the user has pressed the enter key to finish the battle, otherwise it handles the battle key input
                    if self.battle.battle_over and event.key == pg.K_RETURN:
                        self.finish_battle_if_needed()
                    else:
                        self.handle_battle_key(event.key)

                elif self.inventory_open:
                    #checks if the user has pressed the tab or escape key to close the inventory
                    if event.key == pg.K_TAB or event.key == pg.K_ESCAPE:
                        self.inventory_open = False
                    elif event.key == pg.K_DOWN:
                        max_rows = max(1, (HEIGHT - 145) // 112)
                        #needed chatgpt help to make it so that the player can scroll through the inventory and see all of the fish in the inventory
                        self.inventory_scroll = min(max(0, (len(self.fish_collection) - 1) // 3 - max_rows + 1), self.inventory_scroll + 1)
                    elif event.key == pg.K_UP:
                        self.inventory_scroll = max(0, self.inventory_scroll - 1)
                    
                #added this code so player can open the help menu by pressing i
                elif self.help_open:
                    if event.key in (pg.K_i, pg.K_ESCAPE):
                        self.help_open = False

                elif event.key == pg.K_i:
                    self.help_open = True

                #makes it so that the player can open the inventory by pressing the tab key
                elif event.key == pg.K_TAB:
                    self.inventory_open = True
                    self.inventory_scroll = 0

                elif self.shop_open:
                    self.shop_events(event.key)

                elif event.key == pg.K_e:
                    if self.can_shop():
                        self.shop_open = True
                        self.shop_message = "Welcome! Choose an option below."
                    else:
                        print("You need to be near a merchant!")
#added this code to make it so that the player can stop fishing by pressing the escape key and to make it so that the player can catch a fish by pressing the space key when the fishing state is
                elif self.fishing_state is not None:
                    if event.key == pg.K_SPACE and self.fishing_state == "bite":
                        # Hooking a fish starts a turn-based battle instead of catching it immediately.
                        self.fishing_state = None
                        self.fishing_message = ""
                        self.start_battle(None)
                    elif event.key == pg.K_ESCAPE and self.fishing_state in ("waiting", "bite"):
                        self.fishing_state = None
                        self.fishing_message = "You stopped fishing."
                        self.fishing_message_until = pg.time.get_ticks() + 2500

                elif event.key == pg.K_f:
                    if self.can_fish():
                        self.start_fishing()
                    else:
                        print("You need to be near a lake!")

            if event.type == pg.QUIT:
                self.save_game()
                with open(self.game_save_file, 'w') as f:
                    f.write(str(max(self.high_score, self.score)))
                if self.playing:
                    self.playing = False
                self.running = False

    # drawing text on the screen
    def draw_text(self, text, size, color, x, y):
        font_name = pg.font.match_font('arial')
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.topleft = (x, y)
        self.screen.blit(text_surface, text_rect)

    #updating the screen and all of the sprites
    def update(self):
        if not self.help_open:
            self.all_sprites.update()
        if self.battle is None and not self.inventory_open and not self.shop_open and not self.help_open:
            for mob in self.all_mobs:
                if self.player.rect.colliderect(mob.rect):
                    self.start_battle(mob)
                    break
        #to make it so that the player can fish and catch a fish when the fishing state is "bite" and the player presses the space key
        self.update_fishing()

    #drawing the screen and all of the sprites
    def draw(self):
        # this order matters: the first things are on the bottom because they are the first to be drawn
        # the last lines in this method are drawn on top or last
        self.screen.fill(GRASS_GREEN)
        self.all_sprites.draw(self.screen)

        # Inventory and battle overlays take priority over the world.
        if self.inventory_open and self.battle is None:
            self.draw_inventory()
        #checks if the battle is not none and draws the battle screen
        if self.battle is not None:
            self.draw_battle()

        # drawing the merchant store over the game
        if self.shop_open and self.battle is None and not self.inventory_open:
            overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
            overlay.fill((0, 0, 0, 190))
            self.screen.blit(overlay, (0, 0))
            #made it so that the player can see the merchant store and all of the options available to them
            if self.show_evolution:
                self.draw_text("EVOLUTION CHAMBER", 32, WHITE, 30, 25)
                self.draw_text("Evolution Stones: " + str(self.evolution_stones), 20, WHITE, 30, 75)
                self.draw_text("Choose a fish with keys 1 to 9. Fish must be level 20+.", 18, WHITE, 30, 112)
                self.draw_text("Every 10 levels above 20 adds 1% permanent bonus. UP/DOWN changes page.", 16, WHITE, 30, 140)
                start_index = self.evolution_scroll * 9
                for i, fish in enumerate(self.fish_collection[start_index:start_index + 9]):
                    fish_y = 185 + i * 52
                    self.draw_fish_icon(fish, 30, fish_y, (48, 34))
                    state = "EVOLVED" if fish.evolution_stage > 0 else "Level " + str(fish.level)
                    bonus = getattr(fish, "evolution_bonus_percent", 0)
                    self.draw_text(str(i + 1) + ": " + fish.name + "  " + state + "  Bonus " + str(bonus) + "%", 18, WHITE, 92, fish_y + 7)
                self.draw_text("E or ESC: Return to merchant", 18, WHITE, 30, HEIGHT - 45)
            else:
                self.draw_text("MERCHANT STORE", 32, WHITE, 30, 25)
                self.draw_text("Coins: " + str(self.player.coins), 22, WHITE, 30, 75)
                self.draw_text("Nets owned: " + str(len(self.nets)), 18, WHITE, 400, 75)
                self.draw_text("Evolution Stones: " + str(self.evolution_stones), 18, WHITE, 400, 100)
                self.draw_text("Potions owned: " + str(self.potion_inventory), 18, WHITE, 400, 125)
                self.draw_text("N: Buy Basic Net (10 uses)  |  5 coins", 20, WHITE, 30, 125)
                self.draw_text("C: Buy Common Fish  |  10 coins", 20, WHITE, 30, 160)
                self.draw_text("S: Buy Evolution Stone  |  15 coins", 20, WHITE, 30, 195)
                self.draw_text("O: Enter Evolution Chamber", 20, WHITE, 30, 230)
                self.draw_text("P: Buy Potion (+50 HP)  |  10 coins", 20, WHITE, 400, 160)
                self.draw_text("M: Medic (heal all fish)  |  1 coin", 20, WHITE, 400, 195)
                self.draw_text("V: View and sell fish", 20, WHITE, 30, 265)
                self.draw_text("E or ESC: Close store", 20, WHITE, 30, 300)
            if self.show_fish and not self.show_evolution:
                self.draw_text("YOUR FISH", 22, WHITE, 30, 280)
                for i, fish in enumerate(self.fish_collection[:9]):
                    fish_y = 310 + i * 32
                    self.draw_fish_icon(fish, 30, fish_y, (42, 27))
                    self.draw_text(
                        str(i + 1) + ": " + fish.name + " (" + fish.rarity + ")",
                        18, WHITE, 82, fish_y + 3
                    )
                self.draw_text("Press the fish number to sell it.", 18, WHITE, 400, 315)

            self.draw_text(self.shop_message, 18, YELLOW, 30, HEIGHT - 45)
#added this code to make it so that the player can see the fishing messages and the first-fish roulette over the game
        # Display fishing messages and the first-fish roulette over the game.
        if (self.fishing_state is not None or self.fishing_message) and self.battle is None and not self.inventory_open:
            overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            self.screen.blit(overlay, (0, 0))

            if self.fishing_state in ("roulette", "result"):
                current_name = self.fishing_fish_names[self.fishing_spin_index]
                self.draw_text("YOUR FIRST FISH", 34, WHITE, WIDTH // 2 - 150, HEIGHT // 2 - 100)
                self.draw_text(current_name, 30, YELLOW, WIDTH // 2 - 100, HEIGHT // 2 - 35)
                if self.fishing_state == "roulette":
                    self.draw_text("The roulette is slowing down...", 20, WHITE, WIDTH // 2 - 150, HEIGHT // 2 + 25)
                else:
                    self.draw_text("Fish selected!", 20, WHITE, WIDTH // 2 - 75, HEIGHT // 2 + 25)
            else:
                self.draw_text(self.fishing_message, 24, WHITE, 30, HEIGHT - 90)
                if self.fishing_state == "bite":
                    self.draw_text("PRESS SPACE!", 32, YELLOW, WIDTH // 2 - 110, HEIGHT // 2)
        #checks if the battle is none and the battle message is not empty and the current time is less than the battle message until time
        if self.battle is None and self.battle_message and pg.time.get_ticks() < self.battle_message_until:
            panel = pg.Surface((WIDTH - 40, 42), pg.SRCALPHA)
            panel.fill((0, 0, 0, 190))
            self.screen.blit(panel, (20, HEIGHT - 55))
            self.draw_text(self.battle_message, 18, YELLOW, 32, HEIGHT - 47)
        #checks if the battle is none and the battle message is not empty and the current time is less than the battle message until time
        if self.battle is None and self.battle_message and pg.time.get_ticks() < self.battle_message_until:
            panel = pg.Surface((WIDTH - 40, 42), pg.SRCALPHA)
            panel.fill((0, 0, 0, 190))
            self.screen.blit(panel, (20, HEIGHT - 55))
            self.draw_text(self.battle_message, 18, YELLOW, 32, HEIGHT - 47)

        # Show general controls when the player presses I. Shop commands are intentionally excluded.
        #made chat gpt write all this, was not going to do it myself since it would be really time consuming
        # it is just a list of all controls in the game
        if self.help_open:
            overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
            overlay.fill((0, 0, 0, 225))
            self.screen.blit(overlay, (0, 0))
            self.draw_text("KEYBOARD CONTROLS", 32, WHITE, 30, 25)
            self.draw_text("MOVEMENT", 21, YELLOW, 30, 85)
            self.draw_text("W A S D  Move around", 19, WHITE, 45, 120)
            self.draw_text("WORLD", 21, YELLOW, 30, 175)
            self.draw_text("F  Fish near a lake", 19, WHITE, 45, 210)
            self.draw_text("E  Interact with a merchant", 19, WHITE, 45, 245)
            self.draw_text("TAB  Open or close your fish collection", 19, WHITE, 45, 280)
            self.draw_text("FISHING", 21, YELLOW, 30, 335)
            self.draw_text("SPACE  Hook a fish when it bites", 19, WHITE, 45, 370)
            self.draw_text("ESC  Stop fishing", 19, WHITE, 45, 405)
            self.draw_text("BATTLES", 21, YELLOW, WIDTH // 2 + 20, 85)
            self.draw_text("1, 2, 3  Use your regular attacks", 18, WHITE, WIDTH // 2 + 35, 120)
            self.draw_text("4  Use your special attack", 18, WHITE, WIDTH // 2 + 35, 155)
            self.draw_text("5  Use a potion", 18, WHITE, WIDTH // 2 + 35, 190)
            self.draw_text("6  Try to catch the enemy fish", 18, WHITE, WIDTH // 2 + 35, 225)
            self.draw_text("TAB  Switch to another fish", 18, WHITE, WIDTH // 2 + 35, 260)
            self.draw_text("ENTER  Continue after a battle", 18, WHITE, WIDTH // 2 + 35, 295)
            self.draw_text("Press I or ESC to close", 19, YELLOW, 30, HEIGHT - 50)

        # Keep a small reminder visible in the top-right corner during gameplay.
        #got this stuff from claude, but like changed values since they were hard to see
        if not self.help_open:
            guide_text = "Press I for guide"
            guide_font = pg.font.Font(pg.font.match_font("arial"), 34)
            guide_width = guide_font.size(guide_text)[0]
            guide_x = WIDTH - guide_width - 18
            self.draw_text(guide_text, 34, BLACK, guide_x, 13)

        pg.display.flip()


if __name__ == "__main__":
    g = Game()

while g.running:
    g.new()
    g.run()

# SOURCES
# Original game engine: Class repository.
# Pygame documentation: https://www.pygame.org/docs/
# Python documentation: https://docs.python.org/3/
# AI assistance: OpenAI ChatGPT and CSai50, used for debugging,
# programming assistance, and development suggestions.
# IMPORTANT: Used Ai to create images, cleaned by myself and fitted by myself