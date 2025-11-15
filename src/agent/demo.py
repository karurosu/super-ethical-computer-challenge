'''
Created on Nov 2, 2014

@author: karurosu
'''


from base import BaseAgent
from board import Board
from logic.states import Action



class DemoAgent(BaseAgent):
    '''
    classdocs
    '''


    def __init__(self, name, pb):
        '''
        Constructor
        '''
        super(DemoAgent, self).__init__("DemoAgent:%s" % name, pb)
        self.lastcall = 0
        self.next = 0
        self.waiting = False
        self.waitingp = False
        
        
        self.dir = ['up', 'down', 'left', 'right']
        self.rotation = {
                         'up': 'left', 
                         'down': 'right', 
                         'left': 'down', 
                         'right': 'up'
                         }
    
    def hello(self, currentTime):
        #middle one is always front
        #print self.name, currentTime - self.lastcall, "-"
        self.lastcall = currentTime
        if self.perception is not None:
            #print "Agent:",self.name, "sees:", "="+"".join([Board._symbols[x] for x in self.perception['vision']])+"="
            #print "Agent %s is in %s" % (self.name, str(self.perception['position']))
            if self.perception['vision'][0] != Board.EMPTY:
                r = self.rotation[self.perception['position'][2]]
                #print "Rotating:",r
                return Action(Action.MOVE, {'direction': r})
            else:
                #print "Move fwd"
                return Action(Action.MOVE, {'direction': 'fwd'})
            
        
    def initialize(self):
        super(DemoAgent, self).initialize()
        self.addHandler(self.hello)
        
        