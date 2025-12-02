import logging.config as config
import warnings


from typing import override


class VerbosityConfigurator(config.DictConfigurator):
    @override
    def configure_handler(self, conf):
        verbosity = conf.pop('verbosity')
        level = conf.get('level')
        h = super().configure_handler(conf)
        if verbosity is None:
            return h
        if level is not None:
            name = conf.get('name')
            warning_msg = f'Verbosity and level both set for handler {name}.'\
                          ' The verbosity value will override the level value.'
            warnings.warn(warning_msg)
        try:
            h.verbosity = int(verbosity)
        except ValueError as e:
            err_msg = f'Invalid value for verbosity: {verbosity}.'
            raise ValueError(err_msg) from e
        return h

    @override
    def common_logger_config(self, logger, config, incremental=False):
        level = config.pop('level', None)
        verbosity = config.pop('verbosity', None)
        if level is not None:
            if verbosity is not None:
                warning_msg = f'Verbosity and level both set for logger {logger.name}.'\
                              ' The verbosity value will override the level value.'
                warnings.warn(warning_msg)
            else:
                logger.setLevel(logging._checkLevel(level))
        if verbosity is not None:
            try:
                logger.verbosity = int(verbosity)
            except ValueError as e:
                err_msg = f'Invalid value for verbosity: {verbosity}.'
                raise ValueError(err_msg) from e
        super().common_logger_config(logger, config, incremental)


config.dictConfigClass = VerbosityConfigurator
