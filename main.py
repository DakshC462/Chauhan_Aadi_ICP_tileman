#This file was created by: Daksh Chauhan
#Code inspired by game dev Chris Bradfield who was inspired by Notch

import pygame as pg
from sprites import *
from settings import *
from utils import *

from math import floor

'''
Data types: boolean, JSON, strongs

Input(events): keyboard, mouse, right click, voice, 
power button, eye tracking, camera, gyroscoping, electrostatic,
location, volume button, microphone

Process: cursor position, position of the player, score, enemy position, 
velocity, aim in FPS, 

Output:Graphics - things are drawn, sound, haptics

GAME: CS:GO

GOAL: Kill everyone on the other team, terrorist team needs to plant bomb on good team, defuse the bomb

RULES: 
'''

class Game:#something that contains objects, organized
    def __init__(self):#a method within class to add attributes to the class game
        pg.init()
        pg.mixer.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        #print("Game initialized...")
        pg.display.set_caption(TITLE)
        self.running=True#game running in the background(pause, home screen)
        self.playing=True#actual game being played
        self.clock = pg.time.Clock()
        self.high_score = 0
        self.score = 0
        self.deaths = 0   # starts at zero every time the game launches; nothing is loaded from a file anymore

    def load_data(self,map):#loads image and audio folders into program
        self.game_dir=path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "highscore.txt")
        self.img_dir = path.join(self.game_dir, 'images')#sets up image directory
        # sound handling
        self.snd_dir = path.join(self.game_dir, 'audio')
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "pickup.wav"))
        # death sound; this reuses pickup.wav for now, swap in a real death sound file when you have one
        self.death_snd = pg.mixer.Sound(path.join(self.snd_dir, "pickup.wav"))
        self.map = Map(path.join(self.game_dir,map))

        try:
            with open(self.game_save_file, 'x', encoding="utf-8") as file:
                file.write("hello world!")
            print("file created successfully!")

        except FileExistsError:
            print("File already exists")

        with open(self.game_save_file, 'r') as file:
            try:
                self.high_score = float(file.read())   # best time is now a decimal number of seconds
            except:
                # self.high_score = 0
                print("high score not read...")
    
    def new(self):#adding the sprite to the screen
        #map was built with the help of gemini
        self.load_data('level1.txt')
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        #self.player = Player(self, WIDTH/2, HEIGHT/2)
        #self.cactus = Wall(self, 2, 0)
        #self.enemy = Mob(self, 5, 0)

        for row, tiles in enumerate(self.map.data):#pulling out mobs and walls from text map and putting onto screen
            for col, tile, in enumerate(tiles):
                if tile=='1':#wall from map
                    Wall(self,col,row)
                if tile=="M":#mob from map
                    Mob(self,col, row)
                if tile == 'C':#coin from map
                    Coin(self, col, row)
        for row, tiles in enumerate(self.map.data):#pulling out player from text map and putting onto screen
            for col, tile, in enumerate(tiles):
                if tile=='P':
                    self.player = Player(self, col, row)
        pg.mixer.music.load(path.join(self.snd_dir, "Juhani Junkala_Stage 1.ogg"))
        pg.mixer.music.play(loops=-1)
        #build the camera once per level, using the size of the whole map
        #len(self.map.data[0]) = number of tiles across the first row (the level's width in tiles)
        #len(self.map.data) = number of rows (the level's height in tiles)
        #multiplying each by TILESIZE converts tiles to pixels
        #I worked with Harvards cs50 to come up with the camera, in terms of the location where I put everything and how I built the class
        self.camera = Camera(len(self.map.data[0]) * TILESIZE, len(self.map.data) * TILESIZE)
        self.start_time = pg.time.get_ticks()   # remember the moment this attempt began (in milliseconds)
        self.survival_time = 0                  # seconds survived so far in this attempt
        self.level_done = False   # becomes True when the player reaches the end of the level
        self.score = 0   # coin score starts at zero for every fresh run

    def run(self):#running the events/doing the drawing onto the screen
        self.playing = True
        while self.playing:#running game with ticks
            self.dt = self.clock.tick(FPS)/1000
            self.events()
            self.update()
            self.draw()

    def events(self):#starting and maintaining the screen
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.save_high_score()   # quitting mid-run still counts the time you survived
                if self.playing:
                    self.playing = False
                self.running=False
    def save_high_score(self):
        # only save if this attempt lasted longer than the best one so far
        if self.survival_time > self.high_score:
            self.high_score = round(self.survival_time, 1)   # keep one decimal place, like 12.4
            with open(self.game_save_file, 'w') as f:
                f.write(str(self.high_score))                # write it to highscore.txt so it survives restarts

    def respawn(self):
        # quick restart: reuse the level that is already built instead of rebuilding every tile
        for particle in self.all_particles:
            particle.kill()                       # clear leftover death particles
        for coin in self.all_coins:
            coin.kill()                           # clear any coins still in the level...
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == 'C':
                    Coin(self, col, row)          # ...then put the secret coin back where the map says
        self.player.reset()                       # move the player back to the start
        self.start_time = pg.time.get_ticks()     # restart the survival timer
        self.survival_time = 0
        self.score = 0   # coin score also resets after every death
    #Harvard cs50 helped me write this
    def show_end_screen(self):
        self.save_high_score()                    # a full clear counts as a survival time too
        waiting = True                            # stays True until the player picks something
        while waiting:
            self.clock.tick(FPS)                  # keeps this loop from running at full speed
            for event in pg.event.get():
                if event.type == pg.QUIT:         # window closed on the end screen
                    waiting = False
                    self.playing = False
                    self.running = False
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_SPACE:   # space = play again
                        waiting = False
                    if event.key == pg.K_ESCAPE:  # escape = quit
                        waiting = False
                        self.playing = False
                        self.running = False
            self.screen.fill(BGCOLOR)
            self.draw_text("LEVEL COMPLETE!", 64, WHITE, WIDTH/2, HEIGHT/5)
            self.draw_text(f"Time:{self.survival_time:.1f}s", 32, WHITE, WIDTH/2, HEIGHT/2.8)
            self.draw_text(f"Best Time:{self.high_score:.1f}s", 32, WHITE, WIDTH/2, HEIGHT/2.3)
            self.draw_text(f"Deaths:{self.deaths}", 32, WHITE, WIDTH/2, HEIGHT/2)
            found = "Found!" if self.player.coins > 0 else "Not found"   # did this attempt grab the secret coin?
            self.draw_text(f"Secret coin:{found}", 32, YELLOW, WIDTH/2, HEIGHT/1.75)
            self.draw_text("SPACE: play again     ESC: quit", 28, WHITE, WIDTH/2, HEIGHT/1.4)
            pg.display.flip()
        self.level_done = False                   # clear the flag so it doesn't trigger again
        if self.running:
            self.respawn()                        # start a fresh attempt (the death total is kept)
    #Harvard cs50 helped me write this
    def draw_text(self, text, size, color, x, y):#text on screen settings with location and font
        font_name = pg.font.match_font('arial')
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)

    def update(self):#updating sprite location when it receives an input
        self.all_sprites.update()
        # add this frame's duration to the timer, but only if the player is alive AND actually moving
        # self.dt is the length of the last frame in seconds, so stuck frames add nothing and the timer pauses
        if not self.player.dead and self.player.moving:
            self.survival_time += self.dt
        #after everything has moved this frame, recalculate the camera shift
        #so it follows the player's new position
        # the player reached the end of the level, so show the end screen
        #harvard cs50 helped me write this
        if self.level_done:
            self.show_end_screen()
        self.camera.update(self.player)

    #claude helped me write this
    def draw(self):
        # this order matters: the first things are on the bottom because they are the first to be drawn
        # the last lines in this method are drawn on top or last
        self.screen.fill(BGCOLOR)
        for sprite in self.all_sprites:
            # blit = paint this sprite's image onto the screen
            # camera.apply(sprite) tells it where on the screen to paint it
            screen_rect = self.camera.apply(sprite)# where this sprite would be drawn on screen
            # the new level has thousands of tiles, so don't bother drawing ones outside the window
            if screen_rect.right < 0 or screen_rect.left > WIDTH:
                continue
            self.screen.blit(sprite.image, screen_rect)
        self.draw_text(f"Best Time:{self.high_score:.1f}s", 24, WHITE, WIDTH/2, 10)    # longest survival so far
        self.draw_text(f"Time:{self.survival_time:.1f}s", 24, WHITE, WIDTH/2, 40)      # this attempt
        self.draw_text(f"Deaths:{self.deaths}", 24, WHITE, WIDTH/2, 70)                # total deaths, saved between sessions
        self.draw_text(f"Coins:{self.player.coins}", 24, WHITE, WIDTH/2, 100)
        # instruction text near the bottom of the window; HEIGHT - 40 puts it just above the bottom edge
        self.draw_text("Click the up arrow, space, or W key to jump over the vines", 24, WHITE, WIDTH/2, HEIGHT - 40)
        #self.draw_text(f"Frames per second:{floor(1/self.dt)}", 24, WHITE, WIDTH/2, 130)
        #self.draw_text(f"Score:{self.score}", 24, WHITE, WIDTH/2, HEIGHT/8)
        #self.draw_text(f"High Score:{self.high_score}", 24, WHITE, WIDTH/2, HEIGHT/12)
        pg.display.flip()

if __name__ == "__main__":
    g = Game()#calling Game class

while g.running:#running both methods
    g.new()
    g.run()