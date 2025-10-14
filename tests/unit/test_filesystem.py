"""Testes para o sistema de arquivos."""

import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.core.filesystem import FileSystem


def test_read_write_file():
    """Testa leitura e escrita de arquivos."""
    with TemporaryDirectory() as tmpdir:
        fs = FileSystem(root_dir=Path(tmpdir), enable_backups=False)

        # Escreve arquivo
        content = "Hello, World!"
        file_path = Path("test.txt")

        fs.write_file(file_path, content)

        # Lê arquivo
        read_content = fs.read_file(file_path)

        assert read_content == content


def test_file_backup():
    """Testa criação de backup."""
    with TemporaryDirectory() as tmpdir:
        fs = FileSystem(root_dir=Path(tmpdir), enable_backups=True)

        file_path = Path("test.txt")

        # Escreve arquivo inicial
        fs.write_file(file_path, "Original content", create_backup=False)

        # Atualiza arquivo (deve criar backup)
        fs.write_file(file_path, "Updated content", create_backup=True)

        # Verifica que arquivo foi atualizado
        content = fs.read_file(file_path)
        assert content == "Updated content"

        # Verifica que backup foi criado
        backups = list(fs.backup_dir.glob("test.txt.*.bak"))
        assert len(backups) == 1


def test_list_files():
    """Testa listagem de arquivos."""
    with TemporaryDirectory() as tmpdir:
        fs = FileSystem(root_dir=Path(tmpdir), enable_backups=False)

        # Cria alguns arquivos
        fs.write_file(Path("file1.txt"), "content1")
        fs.write_file(Path("file2.txt"), "content2")
        fs.write_file(Path("file3.py"), "content3")

        # Lista todos arquivos .txt
        txt_files = fs.list_files(Path("."), pattern="*.txt")

        assert len(txt_files) == 2


def test_file_exists():
    """Testa verificação de existência de arquivo."""
    with TemporaryDirectory() as tmpdir:
        fs = FileSystem(root_dir=Path(tmpdir), enable_backups=False)

        file_path = Path("test.txt")

        # Arquivo não existe ainda
        assert fs.file_exists(file_path) is False

        # Cria arquivo
        fs.write_file(file_path, "content")

        # Agora existe
        assert fs.file_exists(file_path) is True


def test_delete_file():
    """Testa deleção de arquivo."""
    with TemporaryDirectory() as tmpdir:
        fs = FileSystem(root_dir=Path(tmpdir), enable_backups=True)

        file_path = Path("test.txt")

        # Cria arquivo
        fs.write_file(file_path, "content")
        assert fs.file_exists(file_path) is True

        # Delete arquivo
        fs.delete_file(file_path, create_backup=True)
        assert fs.file_exists(file_path) is False

        # Verifica que backup foi criado
        backups = list(fs.backup_dir.glob("test.txt.*.bak"))
        assert len(backups) == 1

