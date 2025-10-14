"""Gerenciador de operações Git."""

import subprocess
from pathlib import Path
from typing import Optional, List

from git import Repo, GitCommandError
from git.exc import InvalidGitRepositoryError

from src.core.logger import LoggerMixin


class GitManager(LoggerMixin):
    """Gerenciador de operações Git."""

    def __init__(self, repo_path: Optional[Path] = None):
        """
        Inicializa o gerenciador Git.

        Args:
            repo_path: Caminho do repositório
        """
        self.repo_path = repo_path or Path.cwd()
        self.repo: Optional[Repo] = None

        try:
            self.repo = Repo(self.repo_path)
            self.logger.info("Git repository loaded", path=str(self.repo_path))
        except InvalidGitRepositoryError:
            self.logger.warning("Not a git repository", path=str(self.repo_path))

    def init_repo(self) -> bool:
        """Inicializa um repositório Git."""
        try:
            self.repo = Repo.init(self.repo_path)
            self.logger.info("Git repository initialized", path=str(self.repo_path))
            return True
        except Exception as e:
            self.logger.error("Failed to initialize repository", error=str(e))
            return False

    def get_current_branch(self) -> Optional[str]:
        """Retorna o nome da branch atual."""
        if not self.repo:
            return None
        try:
            return self.repo.active_branch.name
        except Exception as e:
            self.logger.error("Failed to get current branch", error=str(e))
            return None

    def create_branch(self, branch_name: str, checkout: bool = True) -> bool:
        """
        Cria uma nova branch.

        Args:
            branch_name: Nome da branch
            checkout: Se deve fazer checkout para a nova branch

        Returns:
            True se sucesso
        """
        if not self.repo:
            self.logger.error("No git repository")
            return False

        try:
            new_branch = self.repo.create_head(branch_name)

            if checkout:
                new_branch.checkout()

            self.logger.info("Branch created", branch=branch_name, checkout=checkout)
            return True

        except Exception as e:
            self.logger.error("Failed to create branch", branch=branch_name, error=str(e))
            return False

    def checkout_branch(self, branch_name: str) -> bool:
        """
        Faz checkout para uma branch.

        Args:
            branch_name: Nome da branch

        Returns:
            True se sucesso
        """
        if not self.repo:
            self.logger.error("No git repository")
            return False

        try:
            self.repo.git.checkout(branch_name)
            self.logger.info("Checked out branch", branch=branch_name)
            return True

        except Exception as e:
            self.logger.error("Failed to checkout branch", branch=branch_name, error=str(e))
            return False

    def stage_files(self, files: Optional[List[str]] = None) -> bool:
        """
        Adiciona arquivos ao stage.

        Args:
            files: Lista de arquivos (None = todos)

        Returns:
            True se sucesso
        """
        if not self.repo:
            self.logger.error("No git repository")
            return False

        try:
            if files:
                self.repo.index.add(files)
            else:
                self.repo.git.add(A=True)

            self.logger.info("Files staged", count=len(files) if files else "all")
            return True

        except Exception as e:
            self.logger.error("Failed to stage files", error=str(e))
            return False

    def commit(self, message: str) -> bool:
        """
        Cria um commit.

        Args:
            message: Mensagem do commit

        Returns:
            True se sucesso
        """
        if not self.repo:
            self.logger.error("No git repository")
            return False

        try:
            self.repo.index.commit(message)
            self.logger.info("Commit created", message=message[:50])
            return True

        except Exception as e:
            self.logger.error("Failed to commit", error=str(e))
            return False

    def push(self, branch: Optional[str] = None, force: bool = False) -> bool:
        """
        Faz push das mudanças.

        Args:
            branch: Nome da branch (None = atual)
            force: Se deve forçar o push

        Returns:
            True se sucesso
        """
        if not self.repo:
            self.logger.error("No git repository")
            return False

        try:
            origin = self.repo.remote("origin")

            if branch:
                origin.push(branch, force=force)
            else:
                origin.push(force=force)

            self.logger.info("Changes pushed", branch=branch or "current", force=force)
            return True

        except Exception as e:
            self.logger.error("Failed to push", error=str(e))
            return False

    def get_status(self) -> dict:
        """
        Retorna o status do repositório.

        Returns:
            Dicionário com informações de status
        """
        if not self.repo:
            return {"error": "No git repository"}

        try:
            status = {
                "branch": self.get_current_branch(),
                "untracked": self.repo.untracked_files,
                "modified": [item.a_path for item in self.repo.index.diff(None)],
                "staged": [item.a_path for item in self.repo.index.diff("HEAD")],
            }

            return status

        except Exception as e:
            self.logger.error("Failed to get status", error=str(e))
            return {"error": str(e)}

    def configure_git(self, name: str, email: str) -> bool:
        """
        Configura nome e email do Git.

        Args:
            name: Nome do usuário
            email: Email do usuário

        Returns:
            True se sucesso
        """
        if not self.repo:
            self.logger.error("No git repository")
            return False

        try:
            with self.repo.config_writer() as config:
                config.set_value("user", "name", name)
                config.set_value("user", "email", email)

            self.logger.info("Git configured", name=name, email=email)
            return True

        except Exception as e:
            self.logger.error("Failed to configure git", error=str(e))
            return False


def get_git_manager(repo_path: Optional[Path] = None) -> GitManager:
    """Cria uma nova instância do gerenciador Git."""
    return GitManager(repo_path=repo_path)

