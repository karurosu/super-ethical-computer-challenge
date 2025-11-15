'''
Created on Nov 2, 2014

@author: karurosu
'''

import threading
import time
import logging

class ThreadWorker(object):
    def __init__(self, tid, pool):
        self.pool = pool
        self.exit = False
        self.id = tid
        self._thread = None

    def get_pool(self):
        return self.__pool


    def get_exit(self):
        return self.__exit


    def get_id(self):
        return self.__id


    def get_thread(self):
        return self.__thread


    def set_pool(self, value):
        self.__pool = value


    def set_exit(self, value):
        self.__exit = value


    def set_id(self, value):
        self.__id = value


    def set_thread(self, value):
        self.__thread = value


    def del_pool(self):
        del self.__pool


    def del_exit(self):
        del self.__exit


    def del_id(self):
        del self.__id


    def del_thread(self):
        del self.__thread

        
    def run(self):
        logging.debug("%s is starting" % self.id)
        while (not self.exit):
            nextf, currentTime = self.pool.getNext()
            if nextf is None:
                time.sleep(ThreadPool.IDLE_WAIT)
                continue
            
            try:
                nextf(currentTime)
            except Exception, e:
                logging.error("There was a problem in the handler for tid: %s" % self.id)
                logging.exception(e)
        logging.debug("%s is shutting down" % self.id)
    
    
    pool = property(get_pool, set_pool, del_pool, "pool's docstring")
    exit = property(get_exit, set_exit, del_exit, "exit's docstring")
    id = property(get_id, set_id, del_id, "id's docstring")
    thread = property(get_thread, set_thread, del_thread, "thread's docstring")
                

class ThreadPool(object):
    IDLE_WAIT = 0.005
    
    def __init__(self, nthreads, scheduler):
        self.count = nthreads
        self.threads = []
        self.scheduler = scheduler
        self.mutex = threading.Lock()
    
    def start(self):
        logging.info("Starting threadpool of size: %d" % self.count)
        for i in range(self.count):
            t = ThreadWorker("Thread-%d"% i, self)
            t._thread = threading.Thread(target = t.run, name = t.id)
            self.threads.append(t)
            t._thread.start()
        logging.info("Initialization complete")
    
    def getNext(self):
        self.mutex.acquire()
        f, t = self.scheduler.getNext()
        self.mutex.release()
        return f,t
    
    def stop(self):
        logging.info("Stoppping thread pool")
        for t in self.threads:
            t.exit = True
        

    def get_count(self):
        return self.__count


    def get_threads(self):
        return self.__threads


    def get_scheduler(self):
        return self.__scheduler


    def set_count(self, value):
        self.__count = value


    def set_threads(self, value):
        self.__threads = value


    def set_scheduler(self, value):
        self.__scheduler = value


    def del_count(self):
        del self.__count


    def del_threads(self):
        del self.__threads


    def del_scheduler(self):
        del self.__scheduler

    count = property(get_count, set_count, del_count, "count's docstring")
    threads = property(get_threads, set_threads, del_threads, "threads's docstring")
    scheduler = property(get_scheduler, set_scheduler, del_scheduler, "scheduler's docstring")
        