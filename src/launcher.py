'''
Created on Nov 18, 2014

@author: karurosu
'''

import logging
import os
from mpi4py import MPI

import random
from logic.main import MainController
from agent.demo import DemoAgent
from board import Board
from graphics.launcher import GraphicsMain
from board import maze as m


last = None
main = None
nthreads = 4

runtime = 100

def killAll(time):
    global last
    global main
    
    if last is None:
        last = time
    else:
        if time - last > runtime * 1000:
            logging.info("Force exit")
            main.stop() 

if __name__ == "__main__":
    logging.basicConfig(level = logging.INFO)
    
    comm = MPI.COMM_WORLD
    commp = MPI.Comm.Get_parent()
    size = comm.Get_size()
    rank = comm.Get_rank()
    
    logging.info("Super Ethical Computer Challenge - Worker %d out of %d." % (rank, size))
    
    #get data from parent
    data = commp.bcast(None, root=0)
    logging.info("Received data object: %s" % str(data))
    
    sizeX = data[0]
    sizeY = data[1]
    gridSize = data[2]
    
    
    worker = rank != size-1
    ### For worker threads
    if worker:
        #calculate coordinates
        x = (rank % sizeX)
        
        y = rank - x
        y = y/sizeX
        y = (y % sizeY)
        
        logging.info("Worker %d will use globalX=%d and globalY=%d" % (rank,x*gridSize,y*gridSize))
        
        t = None
        b = None
        l = None
        r = None
        #calculate neighbors
        if x+1 < sizeX:
            #right neighbor
            r = (x+1)+(y*sizeX)
        if x-1 >= 0:
            #left neighbor
            l = (x-1)+(y*sizeX)
        if y+1 < sizeY:
            #bottom neighbor
            b = x+((y+1)*sizeX)
        if y-1 >= 0:
            #bottom neighbor
            t = x+((y-1)*sizeX)
            
        logging.info("Worker %d has neighbors at t=%s, b=%s, l=%s, r=%s" % (rank,str(t),str(b),str(l),str(r)))
        
        main = MainController(rank, size-1, gridSize, gridSize,x*gridSize,y*gridSize,t,b,l,r, nthreads, comm)
        main.registerAgentClass(DemoAgent)
        
        walls = m.maze()
        main.build(walls)
        
        
        for d in range (0,10):
            while(True):
                x=random.randint(0,19)
                y=random.randint(0,19)
                
                if (x,y) not in walls:
                    main.initAgent("DemoAgent", "Carl-%d-%d" % (rank, d), x, y, Board.UP)
                    walls.append((x,y))
                    break
#         if rank == 3:
#             while(True):
#                 x=random.randint(0,20)
#                 y=random.randint(0,20)
#                 
#                 if(not((x,y) in walls)):
#                     
#                     print(x,y)
#                     main.initAgent("DemoAgent", "Carl", x, y, Board.UP)
#                     walls.append((x,y))
#                     break
        
        
    else:
        # Graphics worker
        logging.info("Worker %d is the Graphics worker" % rank)
         
        os.chdir('graphics')
        main = GraphicsMain(rank, comm, sizeX, 800,800)
    
    main.scheduler.registerSystemCall(killAll)
    main.start()
    
    if rank == 0:
    	logging.info("Worker 0 is shutting down launcher")
        commp.send(0, dest=0)
    
	logging.info("Worker %d is done"% rank)
    commp.Disconnect()
