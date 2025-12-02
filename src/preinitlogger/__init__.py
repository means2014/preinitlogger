"""Simple extension to Python's base logging module.

IMPORTANT: When imported, this script makes changes to the logging module.
If your program has already defined a loglevel at either DEBUG-5 (5) or
INFO+5 (25), or has set an alternative log class (this is uncommon), then
importing this module may create problems.

This module extends the base logging module in 3 ways:

First, it provides 2 new log levels, DETAIL and OUTPUT.
These make for a logical 4-tier verbosity system (following -v, -vv, -vvv logic):
    logging.OUTPUT: To include only the essential results/data
    logging.INFO: To include information relative to program execution,
                  and status updates
    logging.DEBUG: To include debug information such as intermediate state and
                   context which may assist in troubleshooting
    logging.DETAIL: To include very detailed debugging output which may be
                    necessary to debug deep issues
In service to the verbosity logic, a verbosity property is added, which may be used
instead of level on either a logger or a handler.

Second, it overrides the makeRecord method to allow users to specify the timestamp
on the log message.  In some use-cases, a program may generate log messages before
the logger is instantiated.  Store each of these messages as a PreInitMessage, and,
after instantiation of the logger, send them to log_msg_list. They will be sorted
by the given timestamp, and logged as though they were received at the time stated.

Finally, it replaces the log, debug, info, etc... functions to accept an optional
logger argument.  If logger argument is provided, the message will 
be passed to that logger's handlers.  Otherwise, the message will be ignored.  
This is meant to replace the common 
    if my_logger is not None:
        my_logger.log(...)
syntax.
"""
__author__ = 'Chris Means'
__maintainer__ = 'chris-means@proton.me'
__version__ = '1.1.0'


import logging as _logging


from dataclasses import InitVar, dataclass, field
from time import time_ns
from typing import Any, List, override


_logging.DETAIL = _logging.DEBUG-5
_logging.OUTPUT = _logging.INFO+5
_logging.addLevelName(_logging.DETAIL,'DETAIL')
_logging.addLevelName(_logging.OUTPUT,'OUTPUT')


def log(level:int, msg:str, *args, logger:_logging.Logger|str|None = None,
        stacklevel:int=2, **kwargs):
    """ Log 'msg % args' with the integer severity 'level' on the given logger.
    If the given logger is root, and no handlers have been configured, call
    logging.basicConfig() to add a console handler with a pre-defined format.
    
    Args:
        level: 
            integer severity level
        msg:
            string to be formatted and logged
        *args:
            arguments to be passed to string formatting
        logger:
            logging.Logger -> logger object which will log the string
            str -> name of an existing logger object
            None -> message will be ignored
            
    Returns:
        None
        
    Raises:
        ValueError if type(logger) is unrecognized    
    """
    if logger is None:
        return
    if isinstance(logger, str):
        logger = _logging.getLogger(logger)
    if not isinstance(logger, _logging.Logger):
        err_msg = f'Invalid logger argument.'\
                  f' Expected logging.Logger or string,'\
                  f' {type(logger)} given.'
        raise ValueError(err_msg)
    if logger == _logging.root and len(logger.handlers) == 0:
        _logging.basicConfig()
    logger.log(level, msg, *args, stacklevel=stacklevel, **kwargs)
_logging.log = log


def critical(msg, *args, logger:_logging.Logger|str|None=None,
             stacklevel:int=3, **kwargs):
    """ Log a message with severity 'CRITICAL'."""
    return log(_logging.CRITICAL, msg, *args, logger=logger,
               stacklevel=stacklevel, **kwargs)
_logging.critical = critical


def error(msg, *args, logger:_logging.Logger|str|None=None,
          stacklevel:int=3, **kwargs):
    """ Log a message with severity 'ERROR'."""
    return log(_logging.ERROR, msg, *args, logger=logger,
               stacklevel=stacklevel, **kwargs)
_logging.error = error


def exception(msg, *args, logger:_logging.Logger|str|None=None,
              exc_info:bool=True, stacklevel:int=3, **kwargs):
    """ Log a message with severity 'ERROR' with exception traceback. """
    return log(_logging.ERROR, msg, *args, logger=logger, exc_info=exc_info,
               stacklevel=stacklevel, **kwargs)
_logging.exception = exception

def warning(msg, *args, logger:_logging.Logger|str|None=None,
            stacklevel:int=3, **kwargs):
    """ Log a message with severity 'WARNING'. """
    return log(_logging.WARNING, msg, *args, logger=logger,
               stacklevel=stacklevel, **kwargs)
_logging.warning = warning


def info(msg, *args, logger:_logging.Logger|str|None=None,
         stacklevel:int=3, **kwargs):
    """ Log a message with severity 'INFO'. """
    return log(_logging.INFO, msg, *args, logger=logger,
               stacklevel=stacklevel, **kwargs)
_logging.info = info


def debug(msg, *args, logger:_logging.Logger|str|None=None,
          stacklevel:int=3, **kwargs):
    """ Log a message with severity 'DEBUG'. """
    return log(_logging.DEBUG, msg, *args, logger=logger,
               stacklevel=stacklevel, **kwargs)
_logging.debug = debug


def detail(msg, *args, logger:_logging.Logger|str|None=None,
           stacklevel:int=3, **kwargs):
    """ Log a message with severity 'DETAIL'. """
    return log(_logging.DETAIL, msg, *args, logger=logger,
               stacklevel=stacklevel, **kwargs)
_logging.detail = detail


def output(msg, *args, logger:_logging.Logger|str|None=None,
           stacklevel:int=3, **kwargs):
    """ Log a message with severity 'OUTPUT'. """
    return log(_logging.OUTPUT, msg, *args, logger=logger,
               stacklevel=stacklevel, **kwargs)
_logging.output = output


def get_verbosity(self):
    if self.level < 10:
        return 3
    if self.level < 20:
        return 2
    if self.level < 25:
        return 1
    return 0


def set_verbosity(self, verbosity):
    if verbosity < 1:
        self.setLevel(_logging.OUTPUT)
        return
    if verbosity == 1:
        self.setLevel(_logging.INFO)
        return
    if verbosity == 2:
        self.setLevel(_logging.DEBUG)
        return
    self.setLevel(_logging.DETAIL)
    return


setattr(_logging.Handler, 'verbosity', property(get_verbosity, set_verbosity))
setattr(_logging.Logger, 'verbosity', property(get_verbosity, set_verbosity))


@dataclass(order=True)
class PreInitMessage:
    time: int = field(default_factory=time_ns)
    level: int = _logging.OUTPUT
    msg: str = field(default_factory=str)
    args: Any = field(default_factory=tuple)
    kwargs: dict[Any:Any] = field(default_factory=dict)
    stack_info: InitVar[bool] = False
    
    def __post_init__(self, stack_info):
        trace_info = _logging.root.findCaller(stack_info,stacklevel=5)
        self.filename, self.lineno, self.funcName, self.stack_info = trace_info


class PreInitLogger(_logging.Logger):
    def log_preinit_msgs(self,*messages:PreInitMessage):
        for msg in sorted(messages):
            extra = {'created': msg.time}
            record = self.makeRecord(self.name, msg.level, msg.filename,
                                     msg.lineno, msg.msg, msg.args,
                                     exc_info=msg.kwargs.get('exc_info'),
                                     func=msg.funcName, extra=extra,
                                     sinfo=msg.stack_info)
            self.handle(record)

    @property
    def verbosity(self):
        if self.level < 10:
            return 3
        if self.level < 20:
            return 2
        if self.level < 25:
            return 1
        return 0

    @verbosity.setter
    def verbosity(self, verbosity):
        if verbosity < 1:
            self.setLevel(_logging.OUTPUT)
            return
        if verbosity == 1:
            self.setLevel(_logging.INFO)
            return
        if verbosity == 2:
            self.setLevel(_logging.DEBUG)
            return
        self.setLevel(_logging.DETAIL)
        return

    def getVerbosity(self):
        return self.verbosity

    def setVerbosity(self, verbosity):
        self.verbosity = verbosity

    @override
    def makeRecord(self, name, level, fn, lno, msg, args, exc_info,
                   func=None, extra=None, sinfo=None):
        rv = _logging._logRecordFactory(name,level,fn,lno,msg,args,exc_info,func,sinfo)
        if extra is not None:
            for key in extra:
                if key == 'created':
                    if not isinstance(extra[key],int):
                        err_msg = "Attempt to overwrite 'created' in LogRecord,"
                        err_msg += " with invalid value"
                        raise KeyError(err_msg)
                    rv.created = extra[key]/1e9
                    rv.msecs = (extra[key]%1_000_000_000)//1_000_000_000+0.0
                    if 999.0==rv.msecs and rv.created!=extra[key]//1_000_000_000:
                        rv.msecs = 0.0
                    self.relativeCreated = (extra[key]-_logging._startTime)/1e6
                elif key == "message" or key in rv.__dict__:
                    raise KeyError("Attempt to overwrite %r in LogRecord" % key)
                else:
                    rv.__dict__[key] = extra[key]
        return rv

    @override
    def debug(self, msg, *args, **kwargs):
        pass
        
    @override
    def info(self, msg, *args, **kwargs):
        pass
        
    @override
    def warning(self, msg, *args, **kwargs):
        pass
        
    @override
    def error(self, msg, *args, **kwargs):
        pass
        
    @override
    def exception(self, msg, *args, **kwargs):
        pass

    @override
    def critical(self, msg, *args, **kwargs):
        pass
        
    @override
    def log(self, level, msg, *args, **kwargs):
        pass

    def output(self,message,*args,**kwargs):
        if self.isEnabledFor(_logging.OUTPUT):
            self._log(_logging.OUTPUT, message, args, **kwargs)

    def detail(self, message, *args, **kwargs):
        if self.isEnabledFor(_logging.DETAIL):
            self._log(_logging.DETAIL, message, args, **kwargs)
            

_logging.setLoggerClass(PreInitLogger)
logging = _logging
