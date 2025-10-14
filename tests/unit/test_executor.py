"""Testes para o executor de comandos."""

import pytest
from pathlib import Path

from src.core.executor import CommandExecutor, CommandResult


@pytest.mark.asyncio
async def test_simple_command_execution():
    """Testa execução de comando simples."""
    executor = CommandExecutor()

    result = await executor.execute("echo 'Hello World'")

    assert result.success is True
    assert result.exit_code == 0
    assert "Hello World" in result.stdout


@pytest.mark.asyncio
async def test_blocked_command():
    """Testa bloqueio de comando perigoso."""
    executor = CommandExecutor()

    result = await executor.execute("rm -rf /")

    assert result.success is False
    assert result.exit_code == -1
    assert "bloqueado" in result.stderr.lower()


@pytest.mark.asyncio
async def test_command_timeout():
    """Testa timeout de comando."""
    executor = CommandExecutor()

    result = await executor.execute("sleep 10", timeout=1)

    assert result.success is False
    assert "timeout" in result.stderr.lower()


@pytest.mark.asyncio
async def test_allowed_commands_whitelist():
    """Testa whitelist de comandos permitidos."""
    executor = CommandExecutor(allowed_commands=["echo", "ls"])

    # Comando permitido
    result1 = await executor.execute("echo 'test'")
    assert result1.success is True

    # Comando não permitido
    result2 = await executor.execute("python --version")
    assert result2.success is False

