'''
Created on Nov 2, 2014

@author: karurosu
'''

import time
import logging
import threading

class Scheduler(object):
    """
    A simple round robin scheduler
    """
    
    SYSTEM_DELAY = 300
    AGENT_DELAY = 100
    
    def getCurrentMiliseconds(self):
        return int(round(time.time() * 1000))
    
    def __init__(self):
        self.agents = []
        self.systemCalls = []
        
        self.agentPointer = 0
        self.functionPointer = 0
        
        self.lock = threading.Lock()
        
        logging.info("Created scheduler")
    
    def registerSystemCall(self, call):
        self.systemCalls.append([self.getCurrentMiliseconds(),call])
        logging.info("Registered system function: %s" % call.func_name)
        
    def registerAgent(self, agent):
        self.agents.append([self.getCurrentMiliseconds(), agent])
        logging.info("Registered agent: %s" % agent.name)
        
    def deregisterAgent(self, agent):
        obj = None
        for d in self.agents:
            if d[1] is agent:
                obj = d
        if d is None:
            logging.error("Cannot find agent to deregister: %s" % agent.name)
            return False
        
        self.lock.acquire()
        self.agents.remove(obj)
        self.agentPointer = 0
        self.lock.release()
        
        logging.info("De-registered agent: %s" % agent.name)
        return True
        
    def getNext(self):
        now = self.getCurrentMiliseconds()
        f = None
        #First look for a system call
        if len(self.systemCalls) != 0:
            st = self.functionPointer
            while True:
                dispatch = False
                c = self.systemCalls[self.functionPointer]
                if now - c[0] > Scheduler.SYSTEM_DELAY:
                    logging.debug("Calling system call: {0} at {1}".format(c[1], now - c[0]))
                    c[0] = now
                    dispatch = True
                    f = c[1]
                
                self.functionPointer = (self.functionPointer + 1) % len(self.systemCalls) 
                
                if dispatch or st == self.functionPointer:
                    break
        
        #then ask agents
        self.lock.acquire()
        if f is None and len(self.agents) != 0:
            st = self.agentPointer
            while True:
                dispatch = False
                c = self.agents[self.agentPointer]
                if now - c[0] > Scheduler.AGENT_DELAY:
                    logging.debug("Calling agent: {0} at {1}".format(c[1].name, now - c[0]))
                    c[0] = now
                    dispatch = True
                    f = c[1].step
                
                self.agentPointer = (self.agentPointer + 1) % len(self.agents) 
                
                if dispatch or st == self.agentPointer:
                    break
        self.lock.release()
        return f, now
    
    def get_agents(self):
        return self.__agents


    def get_system_calls(self):
        return self.__systemCalls


    def get_agent_pointer(self):
        return self.__agentPointer


    def get_function_pointer(self):
        return self.__functionPointer


    def set_agents(self, value):
        self.__agents = value


    def set_system_calls(self, value):
        self.__systemCalls = value


    def set_agent_pointer(self, value):
        self.__agentPointer = value


    def set_function_pointer(self, value):
        self.__functionPointer = value


    def del_agents(self):
        del self.__agents


    def del_system_calls(self):
        del self.__systemCalls


    def del_agent_pointer(self):
        del self.__agentPointer


    def del_function_pointer(self):
        del self.__functionPointer
        
    def get_lock(self):
        return self.__lock


    def set_lock(self, value):
        self.__lock = value


    def del_lock(self):
        del self.__lock

    agents = property(get_agents, set_agents, del_agents, "agents's docstring")
    systemCalls = property(get_system_calls, set_system_calls, del_system_calls, "systemCalls's docstring")
    agentPointer = property(get_agent_pointer, set_agent_pointer, del_agent_pointer, "agentPointer's docstring")
    functionPointer = property(get_function_pointer, set_function_pointer, del_function_pointer, "functionPointer's docstring")
    lock = property(get_lock, set_lock, del_lock, "lock's docstring")
