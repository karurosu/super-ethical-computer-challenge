#!/usr/bin/env ran 
# -*- coding: utf-8 -*-

import pygame 
from pygame.locals import *

from random import randrange

from board.board import Board

import logging
import sys
  
# Modulos 
  
# Constantes
#logging.getLogger().setLevel(logging.DEBUG)
  
WIDTH = 600
RANK_ROW = 3
GRID_SIZE = 20

IMAGE_GROUND = "images/ground.jpg"
IMAGE_WALL = "images/wall.jpg"
IMAGE_PIECE = "images/piece.png"

HEIGHT = WIDTH
RANK_COLUMN = RANK_ROW

STR_WINDOW_CAPTION = "Super Ethical Computer Challenge"
RED = 255, 0, 0
GRID_COLOR = (150,150,150)

IMG_PIECE0 = "images/pieces/0.png"
IMG_PIECE1 = "images/pieces/down.png"
IMG_PIECE2 = "images/pieces/left.png"
IMG_PIECE3 = "images/pieces/rigth.png"
IMG_PIECE4 = "images/pieces/up.png"
IMG_PIECE5 = "images/pieces/5.png"
IMG_PIECE6 = "images/pieces/6.png"
IMG_PIECE7 = "images/pieces/7.png"
IMG_PIECE8 = "images/pieces/8.png"
IMG_PIECE9 = "images/pieces/9.png"

IMG_PIECE = [IMG_PIECE0,
             IMG_PIECE1,
             IMG_PIECE2,
             IMG_PIECE3,
             IMG_PIECE4,
             IMG_PIECE5,
             IMG_PIECE6,
             IMG_PIECE7,
             IMG_PIECE8,
             IMG_PIECE9]
#wall
X = Board.WALL
#ground
O = Board.EMPTY

#image globals
ground_img = None
wall_img = None
pieces_img = None

def updateScreen():
    return
    #pygame.display.flip()

    # Clases 
    # --------------------------------------------------------------------- 
class team(object):
    def __init__(self, color):
        
        self.color_r, self.color_g, self.color_b = color
        self.color = self.color_r, self.color_g, self.color_b
  
class rank(object):
    size = 0
    
    current_column = 0
    current_row = 0
    def __getitem__(self, key1):
        return self.grid_space[key1]

    
    def __init__(self, screen, id, x, y, rankManager):
        
        self.rankManager = rankManager
        self.grid_space = [ [ 0 for i in range(GRID_SIZE) ] for j in range(GRID_SIZE) ]        
        self.id = id
        self.x = x
        self.y = y
        
        self.color_r = randrange(256)
        self.color_g = randrange(256)
        self.color_b = randrange(256)
        
        self.color = (self.color_r,self.color_g,self.color_b)
        
        rank.screen = screen
        w, _ = rank.screen.get_size()
        rank.size = int(w/RANK_ROW)
        
        logging.debug("New Rank (%d,%d)"%(self.x, self.y))
        for x in range(0, GRID_SIZE*GRID_SIZE):
            self.add_grid_space()

        
    def add_grid_space(self):
        
        logging.debug("Adding space in rank[%d] to [%d][%d]" % (self.id,
                                               self.current_column,
                                               self.current_row
                                               ))
        
        
        size = int(rank.size/GRID_SIZE)
        
        space = rank_grid_space(rank.screen,
                                (int((self.current_column)*size))+self.x,
                                (int((self.current_row)*size))+self.y,
                                int((rank.size)/GRID_SIZE), self)
        #space = rank_grid_space(rank.screen,
        #                        (int((self.current_column)*(rank.size/GRID_SIZE)))+self.x,
        #                        (int((self.current_row)*(rank.size/GRID_SIZE)))+self.y,
        #                        int((rank.size)/GRID_SIZE), self.color)
              
        #Add rank in next available space
        self.grid_space[self.current_column][self.current_row]=space

        #Increase row and column
        self.current_column += 1
        if(self.current_column >= GRID_SIZE):
            self.current_column = 0
            self.current_row += 1
            assert self.current_row <= GRID_SIZE, "Space execeded"

        
    def draw_rank(self):
        logging.debug("Drawing Rank[%d]" % self.id)

        self.color = (self.color_r,self.color_g,self.color_b)
        
        #pygame.draw.rect(self.screen,
        #                      (self.color_r, self.color_g, self.color_b),
        #                      (self.x,self.y,
        #                       rank.size,
        #                       rank.size
        #                       ),
        #                      0)
    
        #
        #Draw ground for all spaces
        #
        for i in range (0, GRID_SIZE):
            for j in range (0, GRID_SIZE):
                self.grid_space[i][j].draw_ground()
        #
        #Boundary
        #
        #self.draw_boundary()
        
    def draw_boundary(self):
        
        pygame.draw.rect(self.screen,
                              (178,195,189),
                              (self.x,self.y,
                               rank.size,
                               rank.size
                               ),
                              5)
        updateScreen()
                              
    def drawGridTexture(self, grid):
        assert len(grid)<=GRID_SIZE
        for x in range(0,len(grid)):
            for y in range(0,len(grid[x])):
                if(grid[x][y] == O):
                    self.grid_space[x][y].draw_ground()
                if(grid[x][y] == X):
                    self.grid_space[x][y].draw_wall()
                if(grid[x][y]<0): 
                    self.grid_space[x][y].draw_piece(-1*grid[x][y])
        self.draw_boundary()
    
    def drawRandomGrid(self):
        for x in range(0,GRID_SIZE):
            for y in range(0,GRID_SIZE):
            
                r = randrange(-2,9,1)
                if(r == O):
                    self.grid_space[y][x].draw_ground()
                if(r == X):
                    self.grid_space[y][x].draw_wall()
                if(r>=0): 
                    self.grid_space[y][x].draw_piece(r)
        self.draw_boundary()     
                    
        

class rank_grid_space(object):
    size = 0
    
    def __init__(self, screen,x,y,size, rank):
        self.x = x
        self.y = y
        self.rank = rank
        logging.debug("New space (%d,%d)"%(self.x,self.y))
        self.spaceSize = int((size));
        self.screen = screen
        rank_grid_space.size = size
        
        global ground_img
        global wall_img
        global pieces_img
        
        if ground_img is None:
            ground_img = pygame.transform.scale(pygame.image.load(IMAGE_GROUND), (self.spaceSize, self.spaceSize))
            ground_img.convert()
        
        if wall_img is None:
            wall_img = pygame.transform.scale(pygame.image.load(IMAGE_WALL), (self.spaceSize, self.spaceSize))
            wall_img.convert()
        
        if pieces_img is None:

            pieces_img = []
            for piece in IMG_PIECE:
                img = pygame.transform.scale(pygame.image.load(piece), (self.spaceSize, self.spaceSize))
                img.convert()
                pieces_img.append(img)

  
                

    def draw_ground(self):
        global ground_img
        logging.debug("Drawing ground(%d,%d, %d)" % (self.x, self.y, self.size))
        self.screen.blit(ground_img,(self.x,self.y))
        updateScreen()
        
 
    def draw_wall(self):
        global wall_img
        logging.debug("Drawing wall(%d,%d, %d)" % (self.x, self.y, self.size))
        self.screen.blit(wall_img,(self.x,self.y))
        updateScreen()
    
    def draw_piece(self,index):
        global pieces_img
        assert index < len(IMG_PIECE)
        
        self.draw_ground()
        
        logging.debug("Drawing wall(%d,%d, %d)" % (self.x, self.y, self.size))
        
        self.screen.blit(pieces_img[index],(self.x,self.y))
        updateScreen()

class rank_manager:
        
    rank_space = 0
    drawing_size = 0
    screen = 0
    row = 0
    column = 0

    #To keep track of next available space
    current_row = 0
    current_column = 0

    
    def init_size(self):
        x, _ = self.screen.get_size()
        #todo: width and heigth assume is the same (x and y vars)
        self.drawing_size = int(x/self.column)
        
    
    def add_team(self):
        r = randrange(0,255,1)
        g = randrange(0,255,1)
        b = randrange(0,255,1)
        self.teamList.append(team((r,g,b)))
    
    def add_rank(self,rid):
        rankx = rank(self.screen,
                     rid,
                     self.current_column*self.drawing_size,
                     self.current_row*self.drawing_size, self)

        logging.debug("Adding rank[%d] to [%d][%d]" % (rankx.id,
                                               self.current_column,
                                               self.current_row
                                               ))
              
        #Add rank in next available space
        self.rank_space[self.current_column][self.current_row]=rankx


        #Increase row and column
        self.current_column += 1
        if(self.current_column >= self.column):
            self.current_column = 0
            self.current_row += 1
            assert self.current_row <= self.row, "More ranks than space"

            
    def draw_ranks(self):
        for i in range (0, self.column):
            for j in range (0, self.row):
                self.rank_space[i][j].draw_rank()
        
        updateScreen()       
               

    def __getitem__(self, key1):
        return self.rank_space[key1]
    
    def __init__(self, row,screen):
        self.teamList = []
        self.row = row
        self.column = row
        self.screen = screen
        self.init_size()    

        #Create matrix to hold ranks
        logging.debug("Creating rank space[%d][%d]" %(self.row,self.column))
        rank_manager.rank_space = [ [ 0 for i in range(self.column) ] for j in range(self.row) ]
               

class graphics(object):
    def __init__(self,width, height, caption, row):
        self.screen_width = width
        self.screen_height = height
        pygame.init()
        screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption(caption)
        
        #Creates new rank manager
        r = rank_manager(row,screen)

        #Add ranks to rank manager
        for x in range(0, RANK_ROW*RANK_COLUMN):
            r.add_rank(x)
            
        
        grid0= [
              [X,O,O,O,O,O,O,O,O,O],
              [X,O,O,O,O,O,O,O,O,O],
              [1,O,O,O,O,O,O,O,O,O],
              [O,2,O,O,0,O,O,O,O,O],
              [O,O,O,3,O,O,O,O,O,O],
              [X,X,X,O,X,X,X,X,O,O],
              [X,O,O,4,O,5,O,X,O,O],
              [X,O,X,X,X,X,6,X,O,O],
              [X,O,8,O,7,X,O,X,O,O],
              [X,X,X,X,X,X,9,X,O,X],
              ]

        grid1= [
              [X,X,X,X,X,X,X,X,X,X],
              [X,O,O,O,O,O,O,O,O,X],
              [X,O,O,O,O,O,O,O,O,X],
              [X,O,0,O,O,O,O,O,O,X],
              [X,O,O,O,O,2,O,O,O,X],
              [X,O,O,O,O,O,O,5,O,X],
              [X,O,O,1,O,3,O,O,O,X],
              [X,O,O,O,O,O,O,O,O,X],
              [X,O,O,4,O,O,O,O,O,X],
              [X,X,X,X,X,X,X,X,X,X],
              ] 
        grid2= [
              [O,O,O,O,O,O,9,O,O,O],
              [O,O,O,O,O,O,O,O,O,O],
              [O,O,O,O,O,O,O,X,X,X],
              [O,X,X,O,O,X,O,X,O,O],
              [O,O,X,O,O,X,O,O,O,O],
              [O,O,X,O,O,X,O,O,8,O],
              [O,O,X,X,X,X,O,O,O,O],
              [O,1,O,O,O,O,O,O,O,O],
              [O,O,O,7,O,O,O,O,O,O],
              [O,O,O,O,O,O,O,O,O,O],
              ]           
        grid3= [
              [O,O,O,O,O,O,O,O,O,O],
              [O,O,O,O,O,O,O,O,O,O],
              [O,O,O,O,O,O,O,O,O,O],
              [O,O,X,O,O,O,O,O,O,O],
              [O,X,1,O,O,O,O,O,O,O],
              [O,O,X,O,X,8,O,O,O,O],
              [O,X,O,O,X,O,X,O,O,O],
              [O,X,O,O,X,O,X,O,O,O],
              [O,O,X,X,X,6,X,O,O,O],
              [O,O,O,O,O,O,X,O,O,O],
              ]    

        for x in range(0,RANK_ROW):
            for y in range(0,RANK_ROW):
                r[x][y ].drawRandomGrid()   
        #r[1][1].drawGridTexture(grid3)    
        #r[1][0].drawGridTexture(grid1)
        #r[0][1].drawGridTexture(grid2)
        #r[0][0].drawGridTexture(grid0)
        
        pygame.display.flip()
        while True: 
            for eventos in pygame.event.get(): 
                if eventos.type == QUIT: 
                    sys.exit(0)
            
    
  
def main():
    
    g = graphics(600,600,"Hola",3)
    
    
    
    return 0 
  
if __name__ == '__main__': 
    main() 

