import pygame as pg
from settings import *
from pygame.sprite import Sprite#sprite attributes
from utils import *

from os import path

from random import randint

vec = pg.math.Vector2

def collide_hit_rect(one, two):#object that was getting collided with
    return one.hit_rect.colliderect(two.rect)

def collide_with_vines(player, vine):
    # shrink the vine's box a little so only the thorny middle hurts, not the empty corners of its tile
    return player.hit_rect.colliderect(vine.rect.inflate(-12, -4))#inflate came with help of cs50

def collide_with_walls(sprite, group, dir):#collision physics
    # check for x collision
    landed="False"
    if dir == 'x':
        # checking to see if we've collided with hitrects from left or right
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # this line checks to see if we're to the left of the wall
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                # reposition the player (sprite) to the left side of the wall
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                # reposition the player (sprite) to the right side of the wall
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2 
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x#collision location on sprite to decide where hits are happening from x
    if dir == 'y':
        # checking to see if we've collided with hitrects from top or bottom
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # this line checks to see if we're above the wall
            if hits[0].rect.centery > sprite.hit_rect.centery:
                # reposition the player (sprite) to the top of the wall
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
                landed="True"
            #checks if we are below the wall
            if hits[0].rect.centery < sprite.hit_rect.centery:
                #reposition to bottom of wall
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2 
            sprite.vel.y = 0#reset velocity after collision
            sprite.hit_rect.centery = sprite.pos.y#collision location on sprite to decide where hits are happening from x
    return landed

class Player(Sprite):
    def __init__(self, game, x, y):#player class initialized, init runs once
        self.groups = game.all_sprites#sprite group
        Sprite.__init__(self, self.groups)#initialized sprite
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))#importing spritesheet for the directory from main
        self.load_images()#loading images from sprite_sheet file
        #player dimensions, image, and color
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0, 0, TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        #self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.hit_rect = PLAYER_HIT_RECT
        #player base speed
        self.vel = vec(0,0)#starting at 0
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.start_pos = vec(x*TILESIZE, y*TILESIZE)   # remember the spawn point so we can return here after dying
        self.acc = vec(0,0)
        #frames for animation
        self.last_update = 0
        self.current_frame = 0
        self.dir = "none"
        self.coins = 0
        self.cofric = -0.1
        self.dead = False        # becomes True when a vine kills the player
        self.death_time = 0      # remembers when we died so we can wait a moment before restarting
        self.moving = True   # False while the player is stuck against a wall; the game timer reads this
    #def get_keys(self):
        # reset v to 0
        # listen for event specific to keys pressed
        # change velocity based on which key is pressed
        #self.vel = vec(0,0)
        #self.dir = "none"
        #keys = pg.key.get_pressed()
        #if keys[pg.K_LEFT] or keys[pg.K_a]:#if left arrow or a, move left
            #self.acc.x = -PLAYER_ACC
            ##self.vel.x = -PLAYER_SPEED
        #if keys[pg.K_RIGHT] or keys[pg.K_d]:#if right arrow or d, move right
            #self.dir = "right"
            #self.acc.x = PLAYER_ACC
            #self.vel.x = PLAYER_SPEED
        #if keys[pg.K_UP] or keys[pg.K_w]:#up on up arrow key or w key
            #self.acc.y = -PLAYER_ACC
            ##self.vel.y = -PLAYER_SPEED#y axis is inverted, going up means you have to minus player speed
        #if keys[pg.K_DOWN] or keys[pg.K_s]:#down on down arrow key or s key
            #self.acc.y = PLAYER_ACC
            ##self.vel.y = PLAYER_SPEED
        #if keys[pg.K_SPACE]:
            #self.jump()
        #check to see if player is moving diagonally
        #if self.vel.x != 0 and self.vel.y != 0:
            #self.vel.normalize() didnt work well
            #self.vel *= 0.7071
    def get_keys(self):
        self.dir = "none"
        keys = pg.key.get_pressed()
        # the only control is jump: space, up arrow, or w
        if keys[pg.K_SPACE] or keys[pg.K_UP] or keys[pg.K_w]:
            self.jump()    
        #x != 0 and self.vy != 0:
        #   self.vx *= 0.7071
        #   self.vy *= 0.7071
    def animate(self):
        # use the time element to get now
        now = pg.time.get_ticks()
        if self.dir == "none":#not moving
            if now - self.last_update > 100000:
                self.last_update = now#resetting current frame
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]#shifting through frames
                self.image.set_colorkey(BLACK)#background to black
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
        elif self.dir == "right":
            pass
    def load_images(self):#loading images from spritesheet. Each image is one tilesize apart, and their dimensions are one tilesize long, allowing us to go through sprite sheet and access full image
        self.idle_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
                            ]
        self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
                            ]

    #cs50 helped me write this
    def on_ground(self):
        # a thin box just under the player's feet (3 pixels tall)
        feet = pg.Rect(self.hit_rect.left, self.hit_rect.bottom, self.hit_rect.width, 3)
        # standing on the ground means that box is touching a wall tile
        # using only the feet (not the whole body) stops you from jumping off a wall's side mid-air
        return any(feet.colliderect(wall.rect) for wall in self.game.all_walls)

    def jump(self):
        # only jump if standing on something, so there is no double jump or flying
        if self.on_ground():
            self.vel.y = -PLAYER_JUMP   # negative y is up

    #cs50 helped me write this
    def die(self):
        self.dead = True# freeze the player; update() will wait and then restart
        self.death_time = pg.time.get_ticks()# remember the moment we died
        self.game.save_high_score()   # this attempt just ended, so save the time if it's a new best
        self.game.deaths += 1        # count this death
        for i in range(40):
            Particle(self.game, self.pos.x, self.pos.y)   # burst of particles where we died
        self.game.death_snd.play()                    # death sound
        self.image = pg.Surface((TILESIZE, TILESIZE), pg.SRCALPHA)   # swap in a see-through image so the player vanishes

    #cs50 and claude helped me write this
    def reset(self):
        self.pos = vec(self.start_pos.x, self.start_pos.y)   # back to the spawn point
        self.vel = vec(0, 0)                                  # stop all movement
        self.acc = vec(0, 0)
        self.dead = False                                     # alive again, so update() runs normally
        self.coins = 0                                        # coins are counted per attempt
        self.image = self.spritesheet.get_image(0, 0, TILESIZE, TILESIZE)   # restore the picture (die() made it invisible)
        self.image.set_colorkey(BLACK)
        self.hit_rect.center = self.pos                       # move the collision box with the player
        self.rect.center = self.pos
        self.moving = True   # a fresh attempt starts out moving
    def update(self):
        # if we already died, wait for the particles to play, then restart the level
        if self.dead:
            if pg.time.get_ticks() - self.death_time > 800:   # 800 ms = 0.8 seconds
                self.game.playing = False                      # ends run(); the main loop then calls new() = fresh level
            return                                             # skip all movement while dead
        self.animate()
        old_x = self.pos.x   # remember where we were, to measure how far we actually moved this frame
        self.acc = vec(0,PLAYER_GRAV)
        self.get_keys()#keys for movement
        #self.acc.x += self.vel.x * PLAYER_FRIC
        self.acc.y += self.vel.y * PLAYER_FRIC
        self.vel += self.acc
        self.vel.x = PLAYER_RUN_SPEED   # AUTO-RUN: sideways speed is forced to the same value every frame
        if abs(self.vel.y) < 0.1:
            self.vel.y = 0
        # self.rect.center = self.pos
        self.pos += self.vel + 0.5 * self.acc
        # self.pos += self.vel * self.game.dt + 0.5 * self.acc
        # self.pos += self.vel * self.game.dt
        hits = pg.sprite.spritecollide(self, self.game.all_coins, True)
        if hits:
            for i in range(25):
                p = Particle(self.game, hits[0].pos.x, hits[0].pos.y)
            self.coins += 1
            self.game.pickup_snd.play()
            self.game.score += 1
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')#x collisions - left or right
        # if the wall pushed us back, we barely moved even though the auto-run kept pushing right
        # moving less than 1 pixel in a frame counts as "stuck"
        self.moving = (self.pos.x - old_x) > 1
        self.hit_rect.centery = self.pos.y#colliding with center, not corners
        collide_with_walls(self, self.game.all_walls, 'y')#y collisions - up or down
        self.rect.center = self.hit_rect.center#colliding with center, not corners
        # VINE DAMAGE: checked last, after the player's position is final for this frame
        if pg.sprite.spritecollide(self, self.game.all_mobs, False, collide_with_vines):
            self.die()
        elif self.pos.x > self.game.camera.width - TILESIZE * 3:   # reached the far right end of the level
            self.game.level_done = True                             # tells Game to show the end screen
        
class Particle(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/8, TILESIZE/8))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.vel = vec(randint(-180,180),randint(-180,180))
        self.pos = vec(x,y)
        self.speed = .5
        self.countdown = Timer()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)
        # print(self.pos.x)
        # print(self.pos.y)
        # print(str(len(self.game.all_particles)))

    def update(self):

        self.pos += self.vel * self.speed * self.game.dt
        # use the countdown to eliminate particles after 2 seconds
        if self.countdown.get_delta() > 2:
            self.kill()
            #print("im dead")

        #print(self.countdown.delta)
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

class Coin(Sprite):#another sprite that is a coin, comments and format copied from player
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        # self.image.fill(RED)
        pg.draw.circle(self.image, (YELLOW), (16, 16), 16)#different shape and color that player is here
        self.rect = self.image.get_rect()
        self.image.set_colorkey(BLACK)
        self.pos = vec(x*TILESIZE, y*TILESIZE)
        #self.x = x*TILESIZE
        #self.y = y*TILESIZE
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
        self.last_update = 0
        self.current_frame = 0
        #print(self.rect.x)
        #print(self.rect.y)
    def update(self):
        pass

class Wall(Sprite):#another sprite that is a green wall, comments and format copied from player
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        #self.image=pg.Surface((TILESIZE, TILESIZE))
        #self.image.fill(NEARLY_BLACK)
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "jungle_sheet.png"))#importing new spritesheet from main
        self.image = self.spritesheet.get_image(0, 0, TILESIZE, TILESIZE)#wall is the first 32 by 32 on the sheet
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0, 0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x=self.x
        self.rect.y=self.y
        #print("wall initialized")

class Mob(Sprite):#another sprite that is a green wall, comments and format copied from player
    def __init__(self, game, x, y):#basical initilization and attributes
        self.groups = game.all_sprites, game.all_mobs
        Sprite.__init__(self, self.groups)
        self.game = game
        #self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))#getting spritesheet to give mob an image
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "jungle_sheet.png"))#new spritesheet with the vine on it
        self.load_images()
        #self.image = pg.Surface((TILESIZE, TILESIZE))
        #self.image.fill(RED)
        self.image = self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
        #print("vine pixel:", self.image.get_at((16, 16)))#Harvard cs50 used to help me come up with this print statement
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        #self.speed = 1
        #self.vx, self.vy = 500,0
        self.speed = 100
        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y

        self.dir = "none"
        self.last_update = 0
        self.current_frame = 0
        self.hit_rect = MOB_HIT_RECT
        #print("mob initialized")
        #print(self.rect.x)
        #print(self.rect.y)

    def load_images(self):#loading images from spritesheet. Each image is one tilesize apart, and their dimensions are one tilesize long, allowing us to go through sprite sheet and access full image
            self.idle_frames = [self.spritesheet.get_image(64,0,TILESIZE, TILESIZE),
                                self.spritesheet.get_image(96,0,TILESIZE, TILESIZE)
                                ]
            self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                                self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
                                ]    
    def animate(self):#same animate as earlier, same comments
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
    def chase(self, obj):#made by an LLM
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
    
    def update(self):#keeping mob in map bounds and chasing player
        #self.animate()
        #self.chase(self.game.player) not using chase until it is fixed
        #self.rect.center = self.pos
        #self.pos += self.vel * self.game.dt
        #self.hit_rect.centerx = self.pos.x
        #collide_with_walls(self, self.game.all_walls, 'x')
        #self.hit_rect.centery = self.pos.y
        #collide_with_walls(self, self.game.all_walls, 'y')
        #self.rect.center = self.hit_rect.center
        pass
#entire class built with help of cs50 and claude
class Camera:#made with harvard cs50
    def __init__(self, width, height):
        # width and height are the size of the WHOLE level in pixels (not the window shown)
        self.width = width
        self.height = height
        # this rectangle stores how far the world is shifted on screen
        # (0, 0) means no shift, so the level starts at its left edge
        self.camera = pg.Rect(0, 0, width, height)

    def apply(self, entity):
        #called once per sprite when drawing
        #takes the sprite's real position in the level and moves it by the camera's shift
        #so the sprite lands in the right spot on the screen
        #(the sprite's own rect is NOT changed, so collisions still work normally)
        return entity.rect.move(self.camera.topleft)

    def update(self, target):
        #target is the player; this works out how far to shift the world each frame
        #shifting the world LEFT (negative x) makes it look like the player moves right
        #the player's x is subtracted so they stay at a fixed spot on the screen,
        #and WIDTH/3 puts that spot a third of the way across the window
        #I decided to do at 1/3 of the screen instead of the original 1/2 
        x = -target.rect.centerx + int(WIDTH/3)
        #min(0, x): stops the camera from showing empty space left of the level
        #(at the start, x would be positive, which would shift the level right)
        x = min(0, x)
        #max(...): stops the camera from scrolling past the right end of the level
        #the furthest left the world can shift is (level width - window width)
        x = max(-(self.width - WIDTH), x)
        #y is always 0 because a side scroller only scrolls sideways
        #rebuild the camera rectangle with the new x shift
        self.camera = pg.Rect(x, 0, self.width, self.height)