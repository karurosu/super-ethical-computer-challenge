'''
Created on Nov 19, 2014

@author: karurosu
'''
from agent.base import BaseAgent

class AgentLoader(object):
    '''
    classdocs
    '''

    def __init__(self):
        '''
        Constructor
        '''
        self.agentClasses = {}
    
    def registerClass(self, agentClass):
        if not issubclass(agentClass, BaseAgent):
            raise ValueError("Agent classes must derive from BaseAgent")
        
        self.agentClasses[agentClass.__name__] = agentClass
        
    def newAgent(self, className, agentName, pb):
        if className not in self.agentClasses.keys():
            raise ValueError("Invalid agent class name: %s" % className)
        
        cls = self.agentClasses[className]
        return cls(agentName,pb)
    
    def expandAgent(self, miniAgent, pb):
        agent = self.newAgent(miniAgent.className, miniAgent.name, pb)
        agent.restore(miniAgent)
        
        return agent
        