'''
Created on Nov 18, 2014

@author: karurosu
'''

from mpi4py import MPI
import sys, os, time

sizeX = 3
sizeY = 3
gridSize = 20

if __name__ == "__main__":
    print "Hello from Super Ethical Challenge!"
    print 'Python found at:', sys.executable
    print
    print "We will now generate",sizeX*sizeY,"processes of", gridSize," squares per side"
    print "and an additional process for graphics."
    
    launcher = "launcher.py"
    
    print "Main launcher", launcher
    
    data = [sizeX, sizeY, gridSize]
    #Build data for each process
    
    comm = MPI.COMM_SELF.Spawn(sys.executable,
                               args=[launcher],
                               maxprocs=(sizeX*sizeY) + 1)


    print "Created processes, my pid is", os.getpid()
    
    comm.bcast(data, root=MPI.ROOT)
    
    p = comm.irecv(dest = 0)
    while True:
        if p.test()[0]:
            print "Done waiting"
            break
        time.sleep(1.0)
    
    print "Shutting down launcher"
    comm.Disconnect()

    print "Launcher exit"