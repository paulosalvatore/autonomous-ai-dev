"""Sistema de logging estruturado."""

import sys
from pathlib import Path
from typing import Any

import structlog
from structlog.typing import EventDict, WrappedLogger

from src.core.config import get_config


def add_log_level(
    logger: WrappedLogger, method_name: str, event_dict: EventDict
) -> EventDict:
    """Adiciona o nível de log ao event dict."""
    event_dict["level"] = method_name.upper()
    return event_dict


def setup_logging(verbose: bool = False) -> None:
    """Configura o sistema de logging."""
    config = get_config()

    # Garante que o diretório de logs existe
    log_dir = config.system.project_root / config.system.logs_dir
    log_dir.mkdir(parents=True, exist_ok=True)

    # Configura processadores
    processors = [
        structlog.contextvars.merge_contextvars,
        add_log_level,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    if verbose or config.system.verbose:
        processors.append(structlog.dev.ConsoleRenderer())
    else:
        processors.append(structlog.processors.JSONRenderer())

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.BoundLogger,
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str = __name__) -> structlog.BoundLogger:
    """
    Retorna um logger configurado.

    Args:
        name: Nome do logger (geralmente __name__)

    Returns:
        Logger configurado
    """
    return structlog.get_logger(name)


class LoggerMixin:
    """Mixin para adicionar logging a classes."""

    @property
    def logger(self) -> structlog.BoundLogger:
        """Retorna logger para a classe."""
        if not hasattr(self, "_logger"):
            self._logger = get_logger(self.__class__.__name__)
        return self._logger
