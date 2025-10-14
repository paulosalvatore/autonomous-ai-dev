"""Executor seguro de comandos shell."""

import asyncio
import shlex
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from src.core.config import get_config
from src.core.logger import LoggerMixin


@dataclass
class CommandResult:
    """Resultado da execução de um comando."""

    command: str
    exit_code: int
    stdout: str
    stderr: str
    duration: float
    success: bool


class CommandExecutor(LoggerMixin):
    """Executor seguro de comandos shell."""

    def __init__(
        self,
        allowed_commands: Optional[list[str]] = None,
        blocked_commands: Optional[list[str]] = None,
        timeout: Optional[int] = None,
        cwd: Optional[Path] = None,
    ):
        """
        Inicializa o executor de comandos.

        Args:
            allowed_commands: Lista de comandos permitidos
            blocked_commands: Lista de comandos bloqueados
            timeout: Timeout padrão em segundos
            cwd: Diretório de trabalho
        """
        config = get_config()
        self.allowed_commands = allowed_commands or config.executor.allowed_commands
        self.blocked_commands = blocked_commands or config.executor.blocked_commands
        self.timeout = timeout or config.executor.timeout
        self.cwd = cwd or config.system.project_root

    def _is_command_allowed(self, command: str) -> tuple[bool, str]:
        """
        Verifica se um comando é permitido.

        Args:
            command: Comando a verificar

        Returns:
            (permitido, mensagem)
        """
        try:
            parts = shlex.split(command)
            if not parts:
                return False, "Comando vazio"

            base_command = parts[0]

            # Verifica se está na lista de bloqueados
            if base_command in self.blocked_commands:
                return False, f"Comando '{base_command}' está bloqueado"

            # Verifica se está na lista de permitidos
            if self.allowed_commands and base_command not in self.allowed_commands:
                return False, f"Comando '{base_command}' não está na lista de permitidos"

            return True, "OK"

        except Exception as e:
            return False, f"Erro ao validar comando: {e}"

    async def execute(
        self,
        command: str,
        timeout: Optional[int] = None,
        cwd: Optional[Path] = None,
        env: Optional[dict] = None,
    ) -> CommandResult:
        """
        Executa um comando de forma segura.

        Args:
            command: Comando a executar
            timeout: Timeout em segundos (override)
            cwd: Diretório de trabalho (override)
            env: Variáveis de ambiente adicionais

        Returns:
            Resultado da execução
        """
        import time

        start_time = time.time()

        # Valida comando
        allowed, message = self._is_command_allowed(command)
        if not allowed:
            self.logger.warning("Command blocked", command=command, reason=message)
            return CommandResult(
                command=command,
                exit_code=-1,
                stdout="",
                stderr=message,
                duration=0,
                success=False,
            )

        self.logger.info("Executing command", command=command)

        try:
            # Executa comando
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(cwd or self.cwd),
                env=env,
            )

            # Aguarda com timeout
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=timeout or self.timeout,
            )

            duration = time.time() - start_time

            result = CommandResult(
                command=command,
                exit_code=process.returncode,
                stdout=stdout.decode("utf-8", errors="replace"),
                stderr=stderr.decode("utf-8", errors="replace"),
                duration=duration,
                success=process.returncode == 0,
            )

            self.logger.info(
                "Command completed",
                command=command,
                exit_code=result.exit_code,
                duration=f"{duration:.2f}s",
            )

            return result

        except asyncio.TimeoutError:
            duration = time.time() - start_time
            self.logger.error("Command timeout", command=command, timeout=timeout)

            try:
                process.kill()
                await process.wait()
            except:
                pass

            return CommandResult(
                command=command,
                exit_code=-1,
                stdout="",
                stderr=f"Command timeout after {timeout}s",
                duration=duration,
                success=False,
            )

        except Exception as e:
            duration = time.time() - start_time
            self.logger.error("Command execution failed", command=command, error=str(e))

            return CommandResult(
                command=command,
                exit_code=-1,
                stdout="",
                stderr=str(e),
                duration=duration,
                success=False,
            )

