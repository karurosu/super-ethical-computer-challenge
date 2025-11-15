'''
Created on Oct 29, 2014

@author: karurosu
'''

import logging

from logic.states import State, Action
from logic.messages import Message
from board.board import Board

class MiniAgent(object):
    """
    This is a very basic representation of an agent, used for pickling
    """
    def __init__(self, agent):
        self.name = agent.name
        self.state = agent.state
        self.className = agent.__class__.__name__
        self.memory = agent.memory
    
    def __repr__(self):
        return "MiniAgent Name: {0} State: {1} Class: {2} Memory: {3}".format(self.name, State.toString(self.state), self.className, self.memory)
    
    def get_name(self):
        return self.__name


    def get_state(self):
        return self.__state


    def get_class_name(self):
        return self.__className


    def get_memory(self):
        return self.__memory


    def set_name(self, value):
        self.__name = value


    def set_state(self, value):
        self.__state = value


    def set_class_name(self, value):
        self.__className = value


    def set_memory(self, value):
        self.__memory = value


    def del_name(self):
        del self.__name


    def del_state(self):
        del self.__state


    def del_class_name(self):
        del self.__className


    def del_memory(self):
        del self.__memory

    name = property(get_name, set_name, del_name, "name's docstring")
    state = property(get_state, set_state, del_state, "state's docstring")
    className = property(get_class_name, set_class_name, del_class_name, "className's docstring")
    memory = property(get_memory, set_memory, del_memory, "memory's docstring")

class BaseAgent(object):
    '''
    A basic agent
    '''
    
    #states
    states = State
    
    #cooldown before moving again
    MOVE_WAIT = 500

    def __init__(self, name, pb):
        '''
        Constructor
        '''
        self.name = name
        self.state = BaseAgent.states.IDLE
        self.handlers = []
        
        #perception placeholder
        self.perception = {'position': (0,0,0), 'vision': [Board.WALL]}
        
        self.inbox = pb
        self.current = 0
        
        self._perceptionWaiting = False
        self._busy = False
        
        self.lastTime = 0
        self.memory = {}
        
        self._actionHandlers = {
                                Action.MOVE: self._move
                                }

    
    def initialize(self):
        self.inbox.register(self.name)
    
    def minimize(self):
        return MiniAgent(self)
    
    def restore(self, miniagent):
        self.name = miniagent.name
        self.state = miniagent.state
        self.memory = miniagent.memory
    
    def addMessage(self, message):
        self.inbox.append(message)
    
    def setPosition(self, x,y,f):
        self.perception['position'] = (x,y,f)
    
    def step(self, currentTime):
        #first, perform time based actions:
        if self.state == self.states.MOVING:
            #first check if the movement has finished
            if self._busy:
                i = self.inbox.readMail(self.name, Message.types.MOVE_COMPLETE)
                if i is not None:
                    self._busy = False
                    self.perception['position'] = i.data['position']
                else:
                    return
            #this can only trigger if the confirmation was received and the cooldown is over
            if (currentTime - self.lastTime) > BaseAgent.MOVE_WAIT:
                logging.debug("Agent %s finished moving" % self.name)
                self.state = self.states.getNext(self.state, Action.DONE)
                return
            else:
                #no action can be performed, sleep
                logging.debug("Agent %s is in cooldown" % self.name)
                return
        
        #Wait for perception
        if self.current == 0:
            self.perceive(currentTime)
            if self._perceptionWaiting:
                return
        
        r = self.handlers[self.current](currentTime)
        if r is None:
            pass
        elif isinstance(r, Action):
            #reset call stack
            self.current = 0
            #check if its a valid action
            nextState = self.states.getNext(self.state, r.type)
            if nextState is None:
                logging.error("Invalid action: %s for state: %s" % (Action.toString(r.type), self.states.toString(self.state)))
                return
            
            handler = self._actionHandlers.get(r.type, None)
            
            if handler is None:
                logging.info("Unsupported action: %s" % Action.toString(r.type))
                return
            
            handler(r, currentTime)
            return
        else:
            raise ValueError("Handlers can only return an action or None")
        
        self.current = (self.current + 1) % len(self.handlers)
    
    def _move(self, action, currentTime):
        m = Message(self.name, Message.types.MOVE, {'direction': action.data['direction']})
        self.inbox.sendMail("main",m)
        self.state = self.states.getNext(self.state, action.type)
        self._busy = True
        self.lastTime = currentTime
        
    def perceive(self, currentTime):
        if not self._perceptionWaiting:
            logging.debug("Agent %s is requesting perception" % self.name)
            m = Message(self.name, Message.types.PERCEIVE, {'ahead':1})
            self.inbox.sendMail("main",m)
            self._perceptionWaiting = True
        else:
            logging.debug("Agent %s received perception" % self.name)
            i = self.inbox.readMail(self.name, Message.types.PERCEIVE_COMPLETE)
            if i is not None:
                self.perception['vision'] = i.data['vision']
                self._perceptionWaiting = False
        
    def get_memory(self):
        return self.__memory


    def set_memory(self, value):
        self.__memory = value


    def del_memory(self):
        del self.__memory
    
    def addHandler(self, handler):
        logging.debug("Registering handler %s" % str(handler))
        self.handlers.append(handler)
    
    def get_perception_ready(self):
        return self.__perceptionReady


    def set_perception_ready(self, value):
        self.__perceptionReady = value


    def del_perception_ready(self):
        del self.__perceptionReady

    
    def get_name(self):
        return self.__name


    def get_state(self):
        return self.__state


    def get_handlers(self):
        return self.__handlers

    def set_name(self, value):
        self.__name = value


    def set_state(self, value):
        self.__state = value


    def set_handlers(self, value):
        self.__handlers = value

    def del_name(self):
        del self.__name


    def del_state(self):
        del self.__state


    def del_handlers(self):
        del self.__handlers


    def get_perception(self):
        return self.__perception


    def get_inbox(self):
        return self.__inbox


    def get_current(self):
        return self.__current


    def set_perception(self, value):
        self.__perception = value


    def set_inbox(self, value):
        self.__inbox = value


    def set_current(self, value):
        self.__current = value


    def del_perception(self):
        del self.__perception


    def del_inbox(self):
        del self.__inbox


    def del_current(self):
        del self.__current

    def get_last_time(self):
        return self.__lastTime


    def set_last_time(self, value):
        self.__lastTime = value


    def del_last_time(self):
        del self.__lastTime

    def get_busy(self):
        return self.__busy


    def set_busy(self, value):
        self.__busy = value


    def del_busy(self):
        del self.__busy

    state = property(get_state, set_state, del_state, "state's docstring")
    perception = property(get_perception, set_perception, del_perception, "perception's docstring")
    inbox = property(get_inbox, set_inbox, del_inbox, "inbox's docstring")
    current = property(get_current, set_current, del_current, "current's docstring")
    name = property(get_name, set_name, del_name, "name's docstring")
    state = property(get_state, set_state, del_state, "state's docstring")
    handlers = property(get_handlers, set_handlers, del_handlers, "handlers's docstring")
    perceptionReady = property(get_perception_ready, set_perception_ready, del_perception_ready, "perceptionReady's docstring")
    lastTime = property(get_last_time, set_last_time, del_last_time, "lastTime's docstring")
    busy = property(get_busy, set_busy, del_busy, "busy's docstring")
    memory = property(get_memory, set_memory, del_memory, "memory's docstring")
