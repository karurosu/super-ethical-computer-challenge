'''
Created on Nov 23, 2014

@author: karurosu
'''

import logging
import time
from comm.mpilib import MPIMessageAdapter
from logic.messages import PostBox, Message
from logic.scheduler import Scheduler
from graphics import rank_manager, GRID_SIZE, O

import pygame

last = None

GRAPHICS_SLEEP = 0.01

class GraphicsMain(object):
    def __init__(self, rank, comm, gridSize, width, height):
        self.post = PostBox()
        #graphics is a reserved name
        self.post.register("main")
        
        self.rank = rank
        self.scheduler = Scheduler()
        self.signal = False
        
        self.mpiAdapter = MPIMessageAdapter(comm, rank, self.post)
        
        self.screen = None
        self.screen_width = width
        self.screen_height = height
        self.gridSize = gridSize
        
        self.scheduler.registerSystemCall(self.redraw)
        
        #Creates new rank manager
        self.rankManager = None
        
        #cache for rank data
        self.cache = [[[O]*GRID_SIZE]*GRID_SIZE]*rank
        
        
    
    def redraw(self, ct):
        for y in range(0,self.gridSize):
            for x in range(0,self.gridSize):
                index = (y*self.gridSize)+x
                self.rankManager[x][y].drawGridTexture(self.cache[index]) 
        
        pygame.display.flip()
    
    def start(self):
        pygame.init()
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Super Ethical Computer Challenge Vision 2000(TM)")
        self.rankManager = rank_manager(self.gridSize,self.screen)
        
        for x in range(0, self.gridSize*self.gridSize):
            self.rankManager.add_rank(x)
        
        self.signal = True
        while self.signal:
            #check for work:
            f, t = self.scheduler.getNext()
            if f is not None:
                try:
                    f(t)
                except Exception, e:
                    logging.error("Unhandled exception in graphics loop")
                    logging.exception(e)
            #read mail
            self.mpiAdapter.checkMessage()
            m = self.post.readMail("main", Message.types.DRAW)
            if m is None:
                time.sleep(GRAPHICS_SLEEP)
                continue
            else:
                self.cache[int(m.source)] = m.data['board']
    
    def stop(self):
        self.signal = False
    
    def get_post(self):
        return self.__post


    def get_rank(self):
        return self.__rank


    def get_scheduler(self):
        return self.__scheduler


    def get_mpi_adapter(self):
        return self.__mpiAdapter


    def set_post(self, value):
        self.__post = value


    def set_rank(self, value):
        self.__rank = value


    def set_scheduler(self, value):
        self.__scheduler = value


    def set_mpi_adapter(self, value):
        self.__mpiAdapter = value


    def del_post(self):
        del self.__post


    def del_rank(self):
        del self.__rank


    def del_scheduler(self):
        del self.__scheduler


    def del_mpi_adapter(self):
        del self.__mpiAdapter

    post = property(get_post, set_post, del_post, "post's docstring")
    rank = property(get_rank, set_rank, del_rank, "rank's docstring")
    scheduler = property(get_scheduler, set_scheduler, del_scheduler, "scheduler's docstring")
    mpiAdapter = property(get_mpi_adapter, set_mpi_adapter, del_mpi_adapter, "mpiAdapter's docstring")




if __name__ == "__main__":
    logging.basicConfig(level = logging.INFO)
    
    main = GraphicsMain(0, None,3,800,800)
    def killAll(time):
        logging.info("tick")
        global last
        
        if last is None:
            last = time
        else:
            if time - last > 5000:
                logging.info("Force exit")
                main.stop() 
    
    main.scheduler.registerSystemCall(killAll)
    main.start()
    
    print "Done!"
    