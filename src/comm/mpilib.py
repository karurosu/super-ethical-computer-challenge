'''
Created on Nov 18, 2014

@author: karurosu
'''
from mpi4py import MPI

from logic.messages import Message

import logging

class MPIMessageAdapter(object):
    def __init__(self, comm, rank, pb):
        self.rank = rank
        self.comm = comm
        self.pb = pb
        self.request = None
        self.srequest = None
        self.queue = []

    def checkMessage(self):
        #reception
        if self.request is None:
            self.request = self.comm.irecv(dest=MPI.ANY_SOURCE)
        
        s = MPI.Status()
        r = self.request.test(s)
        if r[0]:
            self.request = None
            m = r[1]
            if not isinstance(m, Message):
                logging.error("Received invalid communication: %s" % str(m))
                return
            
            #inter process messages are only allowed between main controllers
            self.pb.sendMail("main",m)
        
        #sending
        if self.srequest is None:
            if len(self.queue) > 0:
                m = self.queue.pop()
                self.srequest = self.comm.isend(m[1], dest = m[0])
        else:
            if self.srequest.test()[0]:
                self.srequest = None
            
    
    def sendMessage(self, rank, m):
        self.queue.insert(0, (rank,m))
    
    def get_srequest(self):
        return self.__srequest


    def get_queue(self):
        return self.__queue


    def set_srequest(self, value):
        self.__srequest = value


    def set_queue(self, value):
        self.__queue = value


    def del_srequest(self):
        del self.__srequest


    def del_queue(self):
        del self.__queue

    
    def get_rank(self):
        return self.__rank


    def get_comm(self):
        return self.__comm


    def get_pb(self):
        return self.__pb


    def get_request(self):
        return self.__request


    def set_rank(self, value):
        self.__rank = value


    def set_comm(self, value):
        self.__comm = value


    def set_pb(self, value):
        self.__pb = value


    def set_request(self, value):
        self.__request = value


    def del_rank(self):
        del self.__rank


    def del_comm(self):
        del self.__comm


    def del_pb(self):
        del self.__pb


    def del_request(self):
        del self.__request

    rank = property(get_rank, set_rank, del_rank, "rank's docstring")
    comm = property(get_comm, set_comm, del_comm, "comm's docstring")
    pb = property(get_pb, set_pb, del_pb, "pb's docstring")
    request = property(get_request, set_request, del_request, "request's docstring")
    srequest = property(get_srequest, set_srequest, del_srequest, "srequest's docstring")
    queue = property(get_queue, set_queue, del_queue, "queue's docstring")
    
    

if __name__ == "__main__":
    comm2 = MPI.COMM_WORLD
    commp = MPI.Comm.Get_parent()
    size = comm2.Get_size()
    rank = comm2.Get_rank()
    import time
    from agent.demo import DemoAgent
    
    print "I am rank",rank,"out of",size
    
    class PBStandin(object):
        def __init__(self, rank):
            self.rank = rank
        
        def sendMail(self,d,m):
            print "Rank",self.rank,"received message",m
        
        def register(self, i):
            return
    pbs = PBStandin(rank)
    a = MPIMessageAdapter(comm2, rank, pbs)
    
    if rank in [0,2]:
        agent = DemoAgent('Carlton', pbs)
        agent.state = agent.states.ATTACKING
        agent.memory['count'] = rank + 3
        x = Message("Peter-%d" % rank, Message.types.MOVE, {"agent": agent.minimize()})
        a.sendMessage(0, x)
    
    for _ in range(10):
        time.sleep(0.05)
        a.checkMessage(0)
    
    print "Rank", rank, "is done."
    comm2.Barrier()
    print "Exit"
    commp.Disconnect()