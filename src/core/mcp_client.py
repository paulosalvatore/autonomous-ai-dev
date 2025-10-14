"""Cliente MCP para operações de sistema de arquivos."""

from pathlib import Path
from typing import Optional, List, Dict, Any
import json

from src.core.logger import LoggerMixin


class MCPFileSystemClient(LoggerMixin):
    """Cliente MCP para operações de sistema de arquivos."""

    def __init__(self, root_dir: Optional[Path] = None):
        """
        Inicializa o cliente MCP.

        Args:
            root_dir: Diretório raiz do projeto
        """
        from src.core.config import get_config
        config = get_config()

        self.root_dir = root_dir or config.system.project_root
        self.backup_dir = config.system.project_root / config.system.backups_dir
        self.enable_backups = config.system.enable_backups

        # Inicializa diretórios
        if self.enable_backups:
            self.backup_dir.mkdir(parents=True, exist_ok=True)

    def _normalize_path(self, path: Path) -> Path:
        """Normaliza um caminho relativo ao root_dir."""
        if path.is_absolute():
            return path
        return self.root_dir / path

    async def read_file(self, path: Path) -> str:
        """
        Lê um arquivo usando MCP.

        Args:
            path: Caminho do arquivo

        Returns:
            Conteúdo do arquivo
        """
        full_path = self._normalize_path(path)

        self.logger.debug("MCP: Reading file", path=str(full_path))

        try:
            content = full_path.read_text(encoding="utf-8")
            self.logger.info("MCP: File read successfully", path=str(path), size=len(content))
            return content
        except Exception as e:
            self.logger.error("MCP: Failed to read file", path=str(path), error=str(e))
            raise

    async def write_file(self, path: Path, content: str) -> Dict[str, Any]:
        """
        Escreve em um arquivo usando MCP.

        Args:
            path: Caminho do arquivo
            content: Conteúdo a escrever

        Returns:
            Resultado da operação
        """
        full_path = self._normalize_path(path)

        # Cria backup se arquivo existe
        if self.enable_backups and full_path.exists():
            await self._create_backup(full_path)

        self.logger.debug("MCP: Writing file", path=str(full_path))

        try:
            # Garante que diretório existe
            full_path.parent.mkdir(parents=True, exist_ok=True)

            # Escreve arquivo
            full_path.write_text(content, encoding="utf-8")

            self.logger.info("MCP: File written successfully", path=str(path), size=len(content))

            return {
                "success": True,
                "path": str(path),
                "size": len(content),
            }
        except Exception as e:
            self.logger.error("MCP: Failed to write file", path=str(path), error=str(e))
            raise

    async def list_directory(self, path: Path, pattern: str = "*") -> List[Dict[str, Any]]:
        """
        Lista arquivos em um diretório usando MCP.

        Args:
            path: Caminho do diretório
            pattern: Padrão glob

        Returns:
            Lista de arquivos/diretórios
        """
        full_path = self._normalize_path(path)

        self.logger.debug("MCP: Listing directory", path=str(full_path), pattern=pattern)

        try:
            items = []
            for item in full_path.glob(pattern):
                items.append({
                    "name": item.name,
                    "path": str(item.relative_to(self.root_dir)),
                    "type": "directory" if item.is_dir() else "file",
                    "size": item.stat().st_size if item.is_file() else None,
                })

            self.logger.info("MCP: Directory listed", path=str(path), count=len(items))

            return items
        except Exception as e:
            self.logger.error("MCP: Failed to list directory", path=str(path), error=str(e))
            raise

    async def create_directory(self, path: Path) -> Dict[str, Any]:
        """
        Cria um diretório usando MCP.

        Args:
            path: Caminho do diretório

        Returns:
            Resultado da operação
        """
        full_path = self._normalize_path(path)

        self.logger.debug("MCP: Creating directory", path=str(full_path))

        try:
            full_path.mkdir(parents=True, exist_ok=True)

            self.logger.info("MCP: Directory created", path=str(path))

            return {
                "success": True,
                "path": str(path),
            }
        except Exception as e:
            self.logger.error("MCP: Failed to create directory", path=str(path), error=str(e))
            raise

    async def delete_file(self, path: Path) -> Dict[str, Any]:
        """
        Deleta um arquivo usando MCP.

        Args:
            path: Caminho do arquivo

        Returns:
            Resultado da operação
        """
        full_path = self._normalize_path(path)

        if not full_path.exists():
            self.logger.warning("MCP: File not found", path=str(path))
            return {"success": False, "error": "File not found"}

        # Cria backup antes de deletar
        if self.enable_backups:
            await self._create_backup(full_path)

        self.logger.debug("MCP: Deleting file", path=str(full_path))

        try:
            full_path.unlink()

            self.logger.info("MCP: File deleted", path=str(path))

            return {
                "success": True,
                "path": str(path),
            }
        except Exception as e:
            self.logger.error("MCP: Failed to delete file", path=str(path), error=str(e))
            raise

    async def file_exists(self, path: Path) -> bool:
        """
        Verifica se um arquivo existe.

        Args:
            path: Caminho do arquivo

        Returns:
            True se existe
        """
        full_path = self._normalize_path(path)
        return full_path.exists() and full_path.is_file()

    async def _create_backup(self, file_path: Path) -> Optional[Path]:
        """
        Cria backup de um arquivo.

        Args:
            file_path: Caminho do arquivo

        Returns:
            Caminho do backup
        """
        if not file_path.exists():
            return None

        try:
            from datetime import datetime
            import shutil

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"{file_path.name}.{timestamp}.bak"
            backup_path = self.backup_dir / backup_name

            shutil.copy2(file_path, backup_path)
            self.logger.info("MCP: Backup created", file=str(file_path), backup=str(backup_path))

            return backup_path
        except Exception as e:
            self.logger.error("MCP: Backup failed", file=str(file_path), error=str(e))
            return None


# Instância global
_mcp_client: Optional[MCPFileSystemClient] = None


def get_mcp_client() -> MCPFileSystemClient:
    """Retorna a instância global do cliente MCP."""
    global _mcp_client
    if _mcp_client is None:
        _mcp_client = MCPFileSystemClient()
    return _mcp_client

