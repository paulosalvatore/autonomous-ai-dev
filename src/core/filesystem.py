"""Sistema de arquivos seguro com backup."""

import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

from src.core.config import get_config
from src.core.logger import LoggerMixin


class FileSystem(LoggerMixin):
    """Sistema de arquivos com operações seguras."""

    def __init__(self, root_dir: Optional[Path] = None, enable_backups: bool = True):
        """
        Inicializa o sistema de arquivos.

        Args:
            root_dir: Diretório raiz do projeto
            enable_backups: Se deve fazer backups automáticos
        """
        config = get_config()
        self.root_dir = root_dir or config.system.project_root
        self.backup_dir = config.system.project_root / config.system.backups_dir
        self.enable_backups = enable_backups and config.system.enable_backups

        # Garante que diretório de backup existe
        if self.enable_backups:
            self.backup_dir.mkdir(parents=True, exist_ok=True)

    def _create_backup(self, file_path: Path) -> Optional[Path]:
        """
        Cria backup de um arquivo.

        Args:
            file_path: Caminho do arquivo

        Returns:
            Caminho do backup ou None
        """
        if not self.enable_backups or not file_path.exists():
            return None

        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"{file_path.name}.{timestamp}.bak"
            backup_path = self.backup_dir / backup_name

            shutil.copy2(file_path, backup_path)
            self.logger.info("Backup created", file=str(file_path), backup=str(backup_path))

            return backup_path

        except Exception as e:
            self.logger.error("Backup failed", file=str(file_path), error=str(e))
            return None

    def read_file(self, file_path: Path) -> str:
        """
        Lê o conteúdo de um arquivo.

        Args:
            file_path: Caminho do arquivo

        Returns:
            Conteúdo do arquivo
        """
        try:
            full_path = self.root_dir / file_path if not file_path.is_absolute() else file_path

            self.logger.debug("Reading file", file=str(full_path))
            content = full_path.read_text(encoding="utf-8")

            return content

        except Exception as e:
            self.logger.error("Failed to read file", file=str(file_path), error=str(e))
            raise

    def write_file(self, file_path: Path, content: str, create_backup: bool = True) -> bool:
        """
        Escreve conteúdo em um arquivo.

        Args:
            file_path: Caminho do arquivo
            content: Conteúdo a escrever
            create_backup: Se deve criar backup

        Returns:
            True se sucesso
        """
        try:
            full_path = self.root_dir / file_path if not file_path.is_absolute() else file_path

            # Cria backup se arquivo existe
            if create_backup and full_path.exists():
                self._create_backup(full_path)

            # Garante que diretório pai existe
            full_path.parent.mkdir(parents=True, exist_ok=True)

            # Escreve arquivo
            full_path.write_text(content, encoding="utf-8")

            self.logger.info("File written", file=str(full_path), size=len(content))
            return True

        except Exception as e:
            self.logger.error("Failed to write file", file=str(file_path), error=str(e))
            raise

    def delete_file(self, file_path: Path, create_backup: bool = True) -> bool:
        """
        Delete um arquivo.

        Args:
            file_path: Caminho do arquivo
            create_backup: Se deve criar backup

        Returns:
            True se sucesso
        """
        try:
            full_path = self.root_dir / file_path if not file_path.is_absolute() else file_path

            if not full_path.exists():
                self.logger.warning("File not found for deletion", file=str(full_path))
                return False

            # Cria backup antes de deletar
            if create_backup:
                self._create_backup(full_path)

            full_path.unlink()
            self.logger.info("File deleted", file=str(full_path))

            return True

        except Exception as e:
            self.logger.error("Failed to delete file", file=str(file_path), error=str(e))
            raise

    def list_files(
        self,
        directory: Path,
        pattern: str = "*",
        recursive: bool = False,
    ) -> list[Path]:
        """
        Lista arquivos em um diretório.

        Args:
            directory: Diretório a listar
            pattern: Padrão de busca (glob)
            recursive: Se deve buscar recursivamente

        Returns:
            Lista de arquivos
        """
        try:
            full_dir = self.root_dir / directory if not directory.is_absolute() else directory

            if recursive:
                files = list(full_dir.rglob(pattern))
            else:
                files = list(full_dir.glob(pattern))

            # Filtra apenas arquivos
            files = [f for f in files if f.is_file()]

            self.logger.debug("Files listed", directory=str(full_dir), count=len(files))

            return files

        except Exception as e:
            self.logger.error("Failed to list files", directory=str(directory), error=str(e))
            raise

    def file_exists(self, file_path: Path) -> bool:
        """
        Verifica se arquivo existe.

        Args:
            file_path: Caminho do arquivo

        Returns:
            True se existe
        """
        full_path = self.root_dir / file_path if not file_path.is_absolute() else file_path
        return full_path.exists() and full_path.is_file()

