'''
Created on Nov 5, 2014

@author: karurosu
'''

class Action(object):
    NONE = 0
    MOVE = 1
    DONE = 2
    ATTACK = 3
    JUMP = 4
    ATTACKED = 5
    
    __strings = {
                 NONE: "NONE",
                 MOVE: "MOVE",
                 DONE: "DONE",
                 ATTACK: "ATTACK",
                 JUMP: "JUMP",
                 ATTACKED: "ATTACKED"
                 }
    
    @staticmethod
    def toString(action):
        return Action.__strings.get(action, "INVALID_ACTION")
    
    def __init__(self, actionType, data):
        self.type = actionType
        self.data = data

    def get_type(self):
        return self.__type


    def get_data(self):
        return self.__data


    def set_type(self, value):
        if value in self.__strings.keys():
            self.__type = value


    def set_data(self, value):
        self.__data = value


    def del_type(self):
        del self.__type


    def del_data(self):
        del self.__data

    type = property(get_type, set_type, del_type, "type's docstring")
    data = property(get_data, set_data, del_data, "data's docstring")


class State(object):
    """
    A class used to manage states, it takes care of the namespace, and conversion
    """
    IDLE = 0
    MOVING = 1
    DEAD = 2
    ATTACKING = 3
    ATTACKED = 4
    
    #a property used to map strings
    __strings = {
                 IDLE: "IDLE",
                 MOVING: "MOVING",
                 DEAD:"DEAD",
                 ATTACKING: "ATTACKING",
                 ATTACKED: "ATTACKED"
                 }
    
    __transitions = {
                 IDLE: {
                        Action.NONE: IDLE,
                        Action.MOVE: MOVING,
                        Action.DONE: None,
                        Action.ATTACK: ATTACKING,
                        Action.ATTACKED: ATTACKED,
                        Action.JUMP: None
                        },
                 MOVING: {
                        Action.NONE: MOVING,
                        Action.MOVE: None,
                        Action.DONE: IDLE,
                        Action.ATTACK: None,
                        Action.ATTACKED: None,
                        Action.JUMP: None
                        },
                 DEAD:{
                        Action.NONE: DEAD,
                        Action.MOVE: DEAD,
                        Action.DONE: DEAD,
                        Action.ATTACK: DEAD,
                        Action.ATTACKED: DEAD,
                        Action.JUMP: DEAD
                        },
                 ATTACKING: {
                        Action.NONE: ATTACKING,
                        Action.MOVE: None,
                        Action.DONE: IDLE,
                        Action.ATTACK: None,
                        Action.ATTACKED: ATTACKED,
                        Action.JUMP: None
                        },
                 ATTACKED: {
                        Action.NONE: ATTACKED,
                        Action.MOVE: None,
                        Action.DONE: DEAD,
                        Action.ATTACK: ATTACKING,
                        Action.ATTACKED: None,
                        Action.JUMP: IDLE
                        },
                 }
    
    @staticmethod
    def getNext(initial, action):
        return State.__transitions[initial][action]
    
    @staticmethod
    def toString(state):
        return State.__strings.get(state, "INVALID_STATE")

