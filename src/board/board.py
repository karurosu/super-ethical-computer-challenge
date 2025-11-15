'''
Created on Nov 2, 2014

@author: karurosu
'''

import logging

class Board(object):
    """
    Basic representation for the board
    """
    #Scenery
    EMPTY = 0
    WALL = 1
    
    #facing
    UP = 10
    DOWN = 11
    LEFT = 12
    RIGHT = 13
    
    _symbols = {
                EMPTY: " ",
                WALL: "X",
                UP: "^",
                DOWN: "v",
                LEFT:"<",
                RIGHT:">"
                }
    
    
                
    def __init__(self, x, y, globalX = 0, globalY = 0, top = None, bottom = None, left = None, right = None):
        self.x = x
        self.y = y
        self.globalX = globalX
        self.globalY = globalY
        self.bottom = bottom
        self.top = top
        self.left = left
        self.right = right
        self._board = []
        
        self._locationcache = {}
    
    def validateCoords(self, x, y):
        if x < 0 or x >= self.x:
            return False
        
        if y < 0 or y >= self.y:
            return False
        
        if self._board[x][y] != Board.EMPTY:
            return False
        
        return True
    
    def toGlobal(self, x, y):
        return x+self.globalX, y+self.globalY
    
    def toLocal(self, x, y):
        return x-self.globalX, y-self.globalY
    
    def addAgent(self, agent,x,y, facing):
        print(x,y)
        if not self.validateCoords(x, y):
            raise Exception("Invalid starting coordinates")
        self._board[x][y] = agent
        self._locationcache[agent] = (x,y,facing)
        
    def move(self, agent):
        """
        Move agent, it can return 3 options:
        True,x,y,f -> local movement
        False,x,y,f -> Invalid movement
        number,x,y,f -> remote movement
        
        x and y are local for true/false, and global for number
        """
        x,y,f = self._locationcache[agent]
        nx, ny = x, y
        
        if f == Board.UP:
            ny = y - 1
        elif f == Board.DOWN:
            ny = y + 1
        elif f == Board.LEFT:
            nx = x - 1
        elif f == Board.RIGHT:
            nx = x + 1
        
        owner = self.validateOwner(nx, ny)
        
        if owner is None:
            return False, nx, ny, f
        elif owner is True:
            self._board[nx][ny] = agent
            self._board[x][y] = Board.EMPTY
            self._locationcache[agent] = (nx,ny,f)
            return True, nx, ny, f
        else:
            nx, ny = self.toGlobal(nx, ny)
            return owner, nx, ny, f
    
    def remove(self, agent):
        """
        Remove agent from board and return last known location
        """
        if agent not in self._locationcache:
            return False, None, None, None
        
        x,y,f = self._locationcache[agent]
        
        if self._board[x][y] != agent:
            logging.error("Inconsistent cache!")
            return False, None, None, None
        
        del self._locationcache[agent]
        self._board[x][y] = Board.EMPTY
        
        return True, x,y,f
    
    def getLocation(self, agent):
        return self._locationcache[agent]
    
    def rotate(self, agent, facing):
        self._locationcache[agent] = (self._locationcache[agent][0], self._locationcache[agent][1], facing)
        return self._locationcache[agent]
    
    def build(self, walls =[]):
        logging.debug("Creating array of size: %d, %d" % (self.x, self.y))
        for _ in range(self.x):
            self._board.append([Board.EMPTY] * self.y)
            
        for wall in walls:
            self._board[wall[0]][wall[1]] = Board.WALL
    
    def perceive(self, agent, ahead = 1):
        x,y,f = self._locationcache[agent]
        
        x1,x2 = None,None
        xc, yc = 0,0
        
        if f == Board.UP:
            x1 = [x,y - 1 ]
            x2 = [x,y - ahead ]
            yc = -1
        elif f == Board.DOWN:
            x1 = [x,y + 1 ]
            x2 = [x,y + ahead ]
            yc = 1
        elif f == Board.LEFT:
            x1 = [x - 1,y]
            x2 = [x - ahead,y]
            xc = -1
        elif f == Board.RIGHT:
            x1 = [x + 1,y]
            x2 = [x + ahead,y]
            xc = 0
        
        perception = []
        pending = None
        
        while True:
            owner = self.validateOwner(x1[0], x1[1])
            if owner is True:
                #local cell
                cell = self._board[x1[0]][x1[1]]
                if isinstance(cell, BaseAgent):
                    perception.append(cell.name)
                else:
                    perception.append(cell)
                #if found wall, stop
                if cell == Board.WALL:
                    break
            elif owner is None:
                perception.append(Board.WALL)
                break
            else:
                pending = [ owner,
                           (x1[0]+self.globalX,x1[1]+self.globalY),
                           (x2[0]+self.globalX,x2[1]+self.globalY)
                           ]
                break
            if x1 == x2:
                break
            x1[0] = x1[0] + xc
            x1[1] = x1[1] + yc

        return perception, x, y, f, pending
    
    def perceiveLocal(self, x1, x2):
        x1 = list(x1)
        x2 = list(x2)
        xc = 0
        yc = 0
        if x1[0] == x2[0]:
            if x1[1] > x2[1]:
                yc = -1
            else:
                yc = 1
        elif x1[1] == x2[1]:
            if x1[0] > x2[10]:
                xc = -1
            else:
                xc = 1
        else:
            logging.error("Invalid range received:"+str([x1, x2]))
            return []
        
        #normalize coords
        x1[0] = x1[0] - self.globalX
        x2[0] = x2[0] - self.globalX
        
        x1[1] = x1[1] - self.globalY
        x2[1] = x2[1] - self.globalY
        
        perception = []
        while True:
            if not self.validateCoords(x1[0], x2[0]):
                perception.append(Board.WALL)
                break
            print x1
            cell = self._board[x1[0]][x1[1]]
            if isinstance(cell, BaseAgent):
                perception.append(cell.name)
            else:
                perception.append(cell)
            #if found wall, stop
            if cell == Board.WALL:
                break
        
            if x1 == x2:
                break
            
            x1[0] = x1[0] + xc
            x1[1] = x1[1] + yc
        
        return perception
        
    def validateOwner(self, x, y):
        """
        This method checks who is the owner of the coordinates.
        None -> invalid coordinates
        True -> local coordinates
        Number -> rank that owns it
        """
        if self.validateCoords(x, y):
            return True
        
        if x < 0 and self.left is not None:
            return self.left
        
        if x >= self.x and self.right is not None:
            return self.right
        
        if y < 0 and self.top is not None:
            return self.top
        
        if y >= self.y and self.bottom is not None:
            return self.bottom
        
        return None
        
    
    def debugPrint(self):
        print "_"*(self.x+2)
        for y in range(self.y):
            w = []
            for x in range(self.x):
                cell = self._board[x][y]
                symb = self._symbols.get(cell, None)
                if symb is not None:
                    w.append(symb)
                    continue
                if isinstance(cell, BaseAgent):
                    w.append(Board._symbols.get(self._locationcache[cell][2]))
                    continue
            print "|{0}|".format("".join(w))
        print "~"*(self.x+2)
    
    def get_x(self):
        return self.__x


    def get_y(self):
        return self.__y


    def get_bottom(self):
        return self.__bottom


    def get_top(self):
        return self.__top


    def get_left(self):
        return self.__left


    def get_right(self):
        return self.__right


    def set_x(self, value):
        self.__x = value


    def set_y(self, value):
        self.__y = value


    def set_bottom(self, value):
        self.__bottom = value


    def set_top(self, value):
        self.__top = value


    def set_left(self, value):
        self.__left = value


    def set_right(self, value):
        self.__right = value


    def del_x(self):
        del self.__x


    def del_y(self):
        del self.__y


    def del_bottom(self):
        del self.__bottom


    def del_top(self):
        del self.__top


    def del_left(self):
        del self.__left


    def del_right(self):
        del self.__right
        
    def get_global_x(self):
        return self.__globalX


    def get_global_y(self):
        return self.__globalY


    def set_global_x(self, value):
        self.__globalX = value


    def set_global_y(self, value):
        self.__globalY = value


    def del_global_x(self):
        del self.__globalX


    def del_global_y(self):
        del self.__globalY


    x = property(get_x, set_x, del_x, "x's docstring")
    y = property(get_y, set_y, del_y, "y's docstring")
    bottom = property(get_bottom, set_bottom, del_bottom, "bottom's docstring")
    top = property(get_top, set_top, del_top, "top's docstring")
    left = property(get_left, set_left, del_left, "left's docstring")
    right = property(get_right, set_right, del_right, "right's docstring")
    globalX = property(get_global_x, set_global_x, del_global_x, "globalX's docstring")
    globalY = property(get_global_y, set_global_y, del_global_y, "globalY's docstring")


from agent.base import BaseAgent
        