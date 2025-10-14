"""Testes para o módulo de configuração."""

import pytest
from pathlib import Path

from src.core.config import Config, get_config, set_config


def test_config_initialization():
    """Testa inicialização da configuração."""
    config = Config()

    assert config.llm is not None
    assert config.executor is not None
    assert config.system is not None


def test_config_defaults():
    """Testa valores padrão da configuração."""
    config = Config()

    # LLM defaults
    assert config.llm.default_provider == "openai"
    assert config.llm.temperature == 0.7
    assert config.llm.max_tokens == 4000

    # Executor defaults
    assert "git" in config.executor.allowed_commands
    assert "rm" in config.executor.blocked_commands

    # System defaults
    assert config.system.enable_backups is True
    assert config.system.max_retries == 3


def test_get_config_singleton():
    """Testa singleton de configuração."""
    config1 = get_config()
    config2 = get_config()

    assert config1 is config2


def test_set_config():
    """Testa definição de configuração customizada."""
    custom_config = Config()
    custom_config.system.verbose = True

    set_config(custom_config)

    retrieved_config = get_config()
    assert retrieved_config.system.verbose is True

