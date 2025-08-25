import logging
from app.core.config import settings
from app.core.request_id import get_request_id


class RequestIDFilter(logging.Filter):
    """Logging filter to inject request ID into log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = get_request_id()
        return True


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    logger.setLevel(level)

    handler = logging.StreamHandler()
    handler.addFilter(RequestIDFilter())
    fmt = logging.Formatter(
        (
            # Structured, greppable JSON
            '{"level": "%(levelname)s", '
            '"name": "%(name)s", '
            '"request_id": "%(request_id)s", '
            '"message": "%(message)s"}'
        )
    )
    handler.setFormatter(fmt)
    logger.addHandler(handler)
    return logger
