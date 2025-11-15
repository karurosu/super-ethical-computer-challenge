'''
Created on Nov 12, 2014

@author: karurosu
'''

from messages import PostBox, Message
from board import Board
from logic.pool import ThreadPool
from logic.scheduler import Scheduler
from agent.loader import AgentLoader
from comm.mpilib import MPIMessageAdapter

import logging
import time
from agent.base import MiniAgent, BaseAgent

class LogicError(Exception):
    def __init__(self, msg):
        self.msg = msg
    
    def __str__(self):
        return self.msg

class MainController(object):
    MAIN_SLEEP = 0.01
    
    _directions = {
                    "up":Board.UP,
                    "down":Board.DOWN,
                    "left": Board.LEFT,
                    "right": Board.RIGHT
                    }
    _rdirections = dict([(v,k) for k,v in _directions.items()])
    
    _gdirections = {
                            Board.UP: -4,
                            Board.DOWN: -1,
                            Board.LEFT: -2,
                            Board.RIGHT: -3
                            }
    
    def __init__(self, rank, displayRank, x, y, globalX = 0, globalY = 0, top = None, bottom = None, left = None, right = None, nthreads = 4, comm = None):
        self.post = PostBox()
        #Main is a reserved name
        self.post.register("main")
        
        self.board = Board(x, y, globalX, globalY, top, bottom, left, right)
        self.rank = rank
        self.display = displayRank
        self.localAgents = {}
        self.scheduler = Scheduler()
        self.threadPool = ThreadPool(nthreads, self.scheduler)
        self.signal = False
        self.agentLoader = AgentLoader()
        self.mpiAdapter = MPIMessageAdapter(comm, rank, self.post)
        
        self.scheduler.registerSystemCall(self.updateScreen)
        
        self._pendingPerceptions = {}
        
        self._handlers = {
                          Message.types.MOVE: self.handleMove,
                          Message.types.MOVE_COMPLETE: self.handleMoveComplete,
                          Message.types.PERCEIVE: self.handlePerceive,
                          Message.types.PERCEIVE_COMPLETE: self.handlePerceiveComplete
                          }
        
        self._updMessage = Message(str(self.rank), Message.types.DRAW, {'board': None, 'r': self.rank})
        

    def build(self, walls):
        self.board.build(walls)
    
    def registerAgentClass(self, cls):
        logging.info("Registering agent class: %s" % cls.__name__)
        self.agentLoader.registerClass(cls)
    
    def initAgent(self, agentName, name, x, y, f):
        agent = None
        try:
            if isinstance(agentName, MiniAgent):
                agent = self.agentLoader.expandAgent(agentName, self.post)
            else:
                agent = self.agentLoader.newAgent(agentName, name, self.post)
        except Exception,e:
            logging.critical("There was a problem instantiating the agent")
            logging.exception(e)
            raise LogicError("Problem with new agent instance")
        
        try:
            agent.initialize()
        except Exception,e:
            logging.critical("There was a problem initializing the agent")
            logging.exception(e)
            raise LogicError("Problem with new agent initialization")
        
        if agent.name in self.localAgents.keys():
            logging.error("Repeated agent name: %s" % agent.name)
            raise LogicError("Repeated agent name: %s" % agent.name)
        
        self.board.addAgent(agent, x, y, f)
        x,y = self.board.toGlobal(x, y)
        agent.setPosition(x,y,self._rdirections[f])
        self.scheduler.registerAgent(agent)
        
        self.localAgents[agent.name] = agent
        return agent
    
    def removeAgent(self, agent):
        agentobj = self.localAgents.get(agent, None)
        
        if agentobj is None:
            logging.error("Asked to remove non exiting agent: %s" % agent)
            return False
        
        r = self.board.remove(agentobj)
        
        if not r[0]: 
            logging.error("There was a problem removing agent from board")
            return False
            
        if not self.scheduler.deregisterAgent(agentobj):
            logging.error("There was a problem de-registering agent")
            return False
        
        if not self.post.deregister(agent):
            logging.error("There was a problem removing the post box")
        
        del self.localAgents[agent]
        
        return True
    
    def start(self):
        self.threadPool.start()
        self.signal = True
        while self.signal:
            #read mail
            self.mpiAdapter.checkMessage()
            m = self.post.readMail("main", None)
            if m is None:
                time.sleep(MainController.MAIN_SLEEP)
                continue
            
            agent = self.localAgents.get(m.source, None)
            if not m.source.startswith("main:") and agent is None:
                logging.error("Received a message from an unknown agent: %s" % m.source)
                continue
            
            handler = self._handlers.get(m.type, None)
            
            if handler is None:
                logging.critical("Unsupported message type: %s" % Message.types.toString(m.type))
                continue
            
            try:
                handler(m, agent)
            except Exception,e:
                logging.critical("Unhandled exception in handler")
                logging.exception(e)
                continue
        
        self.threadPool.stop()
    
    def handleMove(self, m, agent):
        if agent is not None:
            result,x,y = None,None,None
            if m.data['direction'] == 'fwd':
                result,x,y,f = self.board.move(agent)
                if result is True or result is False:
                    if result is False:
                        logging.info("Asked to move to invalid location, ignoring")
                    
                    x,y = self.board.toGlobal(x, y)
                    m2 = Message("main", Message.types.MOVE_COMPLETE, {"position": (x,y,self._rdirections[f])})
                    self.post.sendMail(m.source, m2)
                    return
                
            else:
                if m.data['direction'] not in MainController._directions.keys():
                    raise LogicError("Invalid direction: %s" % m.data["direction"])
                x,y,f = self.board.rotate(agent, MainController._directions[m.data['direction']])
                x,y = self.board.toGlobal(x, y)
                m2 = Message("main", Message.types.MOVE_COMPLETE, {"position": (x,y,self._rdirections[f])})
                self.post.sendMail(m.source, m2)
                return
            
            #If control reaches here, this is a remote movement
            logging.info("Moving agent %s to rank %d" % (agent.name, result))
            m2 = Message("main:%d" % self.rank, Message.types.MOVE, {'start': (x,y,f), "agent": agent.minimize()})
            self.mpiAdapter.sendMessage(result, m2)
            return
        else:
            x,y = self.board.toLocal(m.data['start'][0], m.data['start'][1])
            f = m.data['start'][2]
            agent = m.data['agent']
            
            try:
                rank = int(m.source.split(":")[1])
            except Exception,e:
                logging.critical("Malfomed remote message received")
                logging.exception(e)
            
            if not self.board.validateCoords(x, y):
                logging.error("Attempted to add a new agent at an invalid location")
                m2 = Message("main:%d" % self.rank, Message.types.MOVE_COMPLETE, { 'result': False , 'agent': agent.name})
                self.mpiAdapter.sendMessage(rank, m2)
                return
            
            if agent.name in self.localAgents.keys():
                logging.error("There is already an agent with the name: %s" % agent.name)
                m2 = Message("main:%d" % self.rank, Message.types.MOVE_COMPLETE, { 'result': False , 'agent': agent.name})
                self.mpiAdapter.sendMessage(rank, m2)
                return
            
            self.initAgent(agent, None, x, y, f)
            m2 = Message("main:%d" % self.rank, Message.types.MOVE_COMPLETE, { 'result': True , 'agent': agent.name})
            self.mpiAdapter.sendMessage(rank, m2)
            return
            
    
    def handlePerceive(self, m, agent):
        if agent is not None:
            #If the request came from an agent
            a = m.data['ahead']
            p,x,y,f, pending = self.board.perceive(agent, a)
            if pending is None:
                #everything is local
                m2 = Message("main", Message.types.PERCEIVE_COMPLETE, {'vision': p})
                self.post.sendMail(m.source, m2)
            else:
                logging.debug("Agent %s is requesting a remote perception to rank %d" % (m.source, pending[0]))
                pp = (p,x,y,f,pending,m.source)
                tid = id(pp)
                self._pendingPerceptions[tid] = pp
                m2 = Message("main:%d" % self.rank, Message.types.PERCEIVE, {'start': pending[1], "end": pending[2], "tid": tid})
                self.mpiAdapter.sendMessage(pending[0], m2)
        else:
            #The request came from another process
            x1 = m.data['start']
            x2 = m.data['end']
            
            try:
                rank = int(m.source.split(":")[1])
            except Exception,e:
                logging.critical("Malfomed remote message received")
                logging.exception(e)
            
            perception = self.board.perceiveLocal(x1, x2)
            
            m2 = Message("main:%d" % self.rank, Message.types.PERCEIVE_COMPLETE, {"perception": perception, "tid": m.data["tid"]})
            self.mpiAdapter.sendMessage(rank, m2)
    
    def handlePerceiveComplete(self, m, agent):
        tid = m.data['tid']
        per = m.data['perception']
        
        if tid not in self._pendingPerceptions:
            logging.error("Received an unknown tid for confirmation")
        
        pp = self._pendingPerceptions[tid]
        del self._pendingPerceptions[tid]
        
        p = pp[0]+per
        
        logging.debug("Agent %s received remote perception" % (pp[5]))
        m2 = Message("main", Message.types.PERCEIVE_COMPLETE, {'vision': p})
        self.post.sendMail(pp[5], m2)
    
    def handleMoveComplete(self, m, agent):
        agent = m.data['agent']
        result = m.data['result']
        
        if agent not in self.localAgents.keys():
            logging.error("Received a notification for an unknown agent: %s" % agent)
            
        if result:
            if not self.removeAgent(agent):
                logging.error("Error while removing agent")
                return
            logging.info("Migration complete")
        else:
            logging.info("Could not move agent")
            x,y,f = self.board.getLocation(agent)
            x,y = self.board.toGlobal(x, y)
            m2 = Message("main", Message.types.MOVE_COMPLETE, {'position': (x,y,self._rdirections[f])})
            self.post.sendMail(agent, m2)

    def updateScreen(self,currentTime):
        self._updMessage.data['board'] = [ [ MainController._gdirections[self.board.getLocation(obj)[2]] if isinstance(obj, BaseAgent) else obj for obj in col ] for col in self.board._board ]
        self.mpiAdapter.sendMessage(self.display, self._updMessage)
        #self.board.debugPrint()
        
    def get_pending_perceptions(self):
        return self.__pendingPerceptions

    def set_pending_perceptions(self, value):
        self.__pendingPerceptions = value

    def del_pending_perceptions(self):
        del self.__pendingPerceptions
    
    def get_agent_loader(self):
        return self.__agentLoader

    def set_agent_loader(self, value):
        self.__agentLoader = value

    def del_agent_loader(self):
        del self.__agentLoader
    
    def stop(self):
        self.signal = False

    def get_mpi_adapter(self):
        return self.__mpiAdapter


    def set_mpi_adapter(self, value):
        self.__mpiAdapter = value


    def del_mpi_adapter(self):
        del self.__mpiAdapter

    def get_signal(self):
        return self.__signal


    def set_signal(self, value):
        self.__signal = value


    def del_signal(self):
        del self.__signal


    def get_scheduler(self):
        return self.__scheduler


    def set_scheduler(self, value):
        self.__scheduler = value


    def del_scheduler(self):
        del self.__scheduler


    def get_post(self):
        return self.__post


    def get_board(self):
        return self.__board


    def get_rank(self):
        return self.__rank


    def get_display(self):
        return self.__display


    def get_local_agents(self):
        return self.__localAgents


    def get_thread_pool(self):
        return self.__threadPool


    def set_post(self, value):
        self.__post = value


    def set_board(self, value):
        self.__board = value


    def set_rank(self, value):
        self.__rank = value


    def set_display(self, value):
        self.__display = value


    def set_local_agents(self, value):
        self.__localAgents = value


    def set_thread_pool(self, value):
        self.__threadPool = value


    def del_post(self):
        del self.__post


    def del_board(self):
        del self.__board


    def del_rank(self):
        del self.__rank


    def del_display(self):
        del self.__display


    def del_local_agents(self):
        del self.__localAgents


    def del_thread_pool(self):
        del self.__threadPool

    post = property(get_post, set_post, del_post, "post's docstring")
    board = property(get_board, set_board, del_board, "board's docstring")
    rank = property(get_rank, set_rank, del_rank, "rank's docstring")
    display = property(get_display, set_display, del_display, "display's docstring")
    localAgents = property(get_local_agents, set_local_agents, del_local_agents, "localAgents's docstring")
    threadPool = property(get_thread_pool, set_thread_pool, del_thread_pool, "threadPool's docstring")
    scheduler = property(get_scheduler, set_scheduler, del_scheduler, "scheduler's docstring")
    signal = property(get_signal, set_signal, del_signal, "signal's docstring")
    agentLoader = property(get_agent_loader, set_agent_loader, del_agent_loader, "agentLoader's docstring")
    mpiAdapter = property(get_mpi_adapter, set_mpi_adapter, del_mpi_adapter, "mpiAdapter's docstring")
    _pendingPerceptions = property(get_pending_perceptions, set_pending_perceptions, del_pending_perceptions, "pendingPerceptions's docstring")
        
