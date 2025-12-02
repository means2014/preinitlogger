import atexit

from src.preinitlogger import logging, PreInitMessage
from src.preinitlogger.config import config

logger = logging.getLogger("preinitlogger")
logging_config = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'simple': {
            'format': '%(levelname)s: %(message)s',
        },
        'detailed': {
            #'format': '[%(levelname)s|%(filename)s|L%(lineno)d] %(asctime)s: %(message)s',
            'format': '[%(levelname)s | %(asctime)s] file: %(filename)s, function: %(funcName)s, lineno: %(lineno)d: "%(message)s"',
            'datefmt': '%Y-%m-%dT%H:%M:%S%z',
        },
    },
    'handlers': {
        'stdout': {
            'class': 'logging.StreamHandler',
            #'level': 'DETAIL',
            'verbosity': 0,
            'formatter': 'detailed',
            'stream': 'ext://sys.stdout'
        },
        'stderr': {
            'class': 'logging.StreamHandler',
            'level': 'WARNING',
            'formatter': 'detailed',
            'stream': 'ext://sys.stderr',
        },
        'queue_handler': {
            'class': 'logging.handlers.QueueHandler',
            'handlers': [
                #'stderr',
                'stdout',
             ],
             'respect_handler_level': True,
        },
    },
    'loggers': {
        'root': {
            'level': 'DETAIL',
            'verbosity': 3,
            'handlers': [
                'queue_handler',
            ]
        },
    },
}


def setup_logger(preinitmsgs= None):
    config.dictConfig(logging_config)
    queue_handler = logging.getHandlerByName('queue_handler')
    if queue_handler is not None:
        queue_handler.listener.start()
        atexit.register(queue_handler.listener.stop)
    if preinitmsgs is not None:
        logger.log_msg_list(*preinitmsgs)


if __name__=='__main__':
    pre = [PreInitMessage(time=1654538883949823000, msg='initial', level=logging.INFO)]
    setup_logger(pre)
    
    #critical('test', logger = logger)
    #error('test', logger=logger)
    #exception('test', logger=logger, exc_info=False)
    #warning('test', logger=logger)
    #info('test', logger=logger)
    #debug('test', logger=logger)
    #detail('test', logger=logger)
    #output('test', logger=logger)
    #logging.output('test')
    #logging.detail('test')
    print(logging.getLogger('root'))
    print(logging.root.level)
    print(logging.root.verbosity)
    
    print(logging.getLogger('root') == logging.root)
    logging.critical('test', logger='root')
    print(logging.getHandlerByName('stdout'))
    logging.output
