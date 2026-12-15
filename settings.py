import pygame as pg
#straightforward, just constants to use for the rest of the program
WIDTH=1024 
HEIGHT=768
TITLE = "Best Game Ever!!!"
TILESIZE = 32
FPS = 30
RESPAWN_TIME = 300   # milliseconds to show the death particles before respawning (lower = faster)

#colors
BGCOLOR = (173, 216, 230)
WHITE = (255,255,255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
NEARLY_BLACK   = (1, 1, 1)

#player settings
PLAYER_SPEED = 30
PLAYER_ACC = 2
PLAYER_GRAV = 4
PLAYER_FRIC = -0.12
PLAYER_HIT_RECT = pg.Rect(0,0, TILESIZE-5, TILESIZE-5)
PLAYER_JUMP = 50    
PLAYER_RUN_SPEED = 9   # pixels the player moves right every frame, constant (this is the auto-run speed)

# mob settings
MOB_HIT_RECT = pg.Rect(0,0, TILESIZE-5, TILESIZE-5)