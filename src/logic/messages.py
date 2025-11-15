'''
Created on Nov 9, 2014

@author: karurosu
'''

import logging
import threading

class _MessageTypes(object):
    MOVE = 0
    MOVE_COMPLETE = 1
    PERCEIVE = 2
    PERCEIVE_COMPLETE = 3
    ATTACK = 4
    DRAW = 5
    
    _strings = {
              MOVE: "MOVE",
              MOVE_COMPLETE: "MOVE_COMPLETE",
              PERCEIVE: "PERCEIVE",
              PERCEIVE_COMPLETE: "PERCEIVE_COMPLETE",
              ATTACK: "ATTACK",
              DRAW: "DRAW"
              }
    
    @staticmethod
    def toString(mtype):
        return _MessageTypes._strings.get(mtype, "INVALID_MESSAGE_TYPE")

class Message(object):
    types = _MessageTypes
    
    def __init__(self, source, mtype, data):
        self.type = mtype
        self.source = source
        self.data = data
    
    def __str__(self):
        return "Type: {0} Source:{1} Data: {2}".format(Message.types.toString(self.type), self.source, str(self.data))
    
    def get_source(self):
        return self.__source


    def set_source(self, value):
        self.__source = value


    def del_source(self):
        del self.__source


    def get_type(self):
        return self.__type


    def get_data(self):
        return self.__data


    def set_type(self, value):
        self.__type = value


    def set_data(self, value):
        if value not in Message.types._strings.keys():
            self.__data = value


    def del_type(self):
        del self.__type


    def del_data(self):
        del self.__data

    type = property(get_type, set_type, del_type, "type's docstring")
    data = property(get_data, set_data, del_data, "data's docstring")
    source = property(get_source, set_source, del_source, "source's docstring")

class PostBox(object):
    def __init__(self):
        self.boxes = {}
        self.locks = {}

    def get_locks(self):
        return self.__locks


    def set_locks(self, value):
        self.__locks = value


    def del_locks(self):
        del self.__locks


    def get_boxes(self):
        return self.__boxes


    def set_boxes(self, value):
        self.__boxes = value


    def del_boxes(self):
        del self.__boxes

        
    def register(self, instance):
        logging.info("Registering box for %s" % str(instance))
        if instance not in self.boxes:
            o = {}
            for tp in _MessageTypes._strings.keys():
                o[tp] = []
            
            self.locks[instance] = threading.Lock()
            self.boxes[instance] = o
        else:
            raise ValueError("Repeated post box destination")
    
    def deregister(self, instance):
        logging.info("Removing box for %s" % instance)
        if instance in self.boxes:
            lock = self.locks[instance]
            
            lock.acquire()
            del self.locks[instance]
            del self.boxes[instance]
            lock.release()
            
            del lock
        else:
            raise ValueError("Unknown post box destination")
    
    def _lock(self, instance):
        self.locks[instance].acquire()
        
    def _unlock(self, instance):
        self.locks[instance].release()
    
    def readMail(self, instance, mtype):
        if instance not in self.boxes:
            raise ValueError("Instance does not have a post box")
        
        self._lock(instance)
        m = None
        if mtype is None:
            for tp in _MessageTypes._strings.keys():
                if len(self.boxes[instance][tp]) != 0:
                    mtype = tp
                    break
        if mtype is not None:
            try:
                m = self.boxes[instance][mtype].pop()
            except IndexError:
                m = None
        self._unlock(instance)
        return m
    
    def sendMail(self, destination, msg):
        if destination not in self.boxes:
            raise Exception("Invalid destination")
        
        self._lock(destination)
        self.boxes[destination][msg.type].append(msg)
        self._unlock(destination)
    
    boxes = property(get_boxes, set_boxes, del_boxes, "boxes's docstring")
    locks = property(get_locks, set_locks, del_locks, "locks's docstring")
        
    