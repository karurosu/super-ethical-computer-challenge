'''
Created on Nov 22, 2014

@author: karurosu
'''

from mpi4py import MPI
import sys

if __name__ == "__main__":
    print "Hello from MPILIB test!"
    print 'Python found at:', sys.executable
    print
    
    launcher = "mpilib.py"
    
    print "Main launcher", launcher
    
    #Build data for each process
    
    comm = MPI.COMM_SELF.Spawn(sys.executable,
                               args=[launcher],
                               maxprocs=5)


    print "Created processes"
    
    comm.Disconnect()

    print "Launcher exit"