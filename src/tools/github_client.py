"""Cliente para integração com GitHub."""

from typing import Optional, Dict, Any, List
from pathlib import Path

from github import Github, GithubException
from github.Repository import Repository
from github.Issue import Issue
from github.PullRequest import PullRequest

from src.core.logger import LoggerMixin


class GitHubClient(LoggerMixin):
    """Cliente para operações com GitHub API."""

    def __init__(self, token: Optional[str] = None):
        """
        Inicializa o cliente GitHub.

        Args:
            token: GitHub personal access token
        """
        self.token = token
        self.client = Github(token) if token else None

        if not self.client:
            self.logger.warning("GitHub client initialized without token - some operations may fail")

    def get_repository(self, repo_name: str) -> Repository:
        """
        Obtém um repositório.

        Args:
            repo_name: Nome do repositório (formato: owner/repo)

        Returns:
            Objeto Repository
        """
        try:
            self.logger.info("Fetching repository", repo=repo_name)
            repo = self.client.get_repo(repo_name)
            return repo
        except GithubException as e:
            self.logger.error("Failed to fetch repository", repo=repo_name, error=str(e))
            raise

    def get_issue(self, repo_name: str, issue_number: int) -> Issue:
        """
        Obtém uma issue.

        Args:
            repo_name: Nome do repositório
            issue_number: Número da issue

        Returns:
            Objeto Issue
        """
        try:
            self.logger.info("Fetching issue", repo=repo_name, issue=issue_number)
            repo = self.get_repository(repo_name)
            issue = repo.get_issue(issue_number)
            return issue
        except GithubException as e:
            self.logger.error("Failed to fetch issue", repo=repo_name, issue=issue_number, error=str(e))
            raise

    def get_issue_details(self, repo_name: str, issue_number: int) -> Dict[str, Any]:
        """
        Obtém detalhes de uma issue.

        Args:
            repo_name: Nome do repositório
            issue_number: Número da issue

        Returns:
            Dicionário com detalhes da issue
        """
        issue = self.get_issue(repo_name, issue_number)

        details = {
            "number": issue.number,
            "title": issue.title,
            "body": issue.body or "",
            "state": issue.state,
            "labels": [label.name for label in issue.labels],
            "assignees": [assignee.login for assignee in issue.assignees],
            "created_at": issue.created_at.isoformat(),
            "updated_at": issue.updated_at.isoformat(),
            "url": issue.html_url,
        }

        self.logger.info("Issue details retrieved", issue=issue_number, title=issue.title)

        return details

    def create_branch(self, repo_name: str, branch_name: str, from_branch: str = "main") -> bool:
        """
        Cria uma nova branch.

        Args:
            repo_name: Nome do repositório
            branch_name: Nome da nova branch
            from_branch: Branch base

        Returns:
            True se sucesso
        """
        try:
            repo = self.get_repository(repo_name)

            # Obtém SHA da branch base
            base_ref = repo.get_git_ref(f"heads/{from_branch}")
            base_sha = base_ref.object.sha

            # Cria nova branch
            repo.create_git_ref(f"refs/heads/{branch_name}", base_sha)

            self.logger.info("Branch created", branch=branch_name, from_branch=from_branch)
            return True

        except GithubException as e:
            self.logger.error("Failed to create branch", branch=branch_name, error=str(e))
            return False

    def create_pull_request(
        self,
        repo_name: str,
        title: str,
        body: str,
        head_branch: str,
        base_branch: str = "main",
    ) -> Optional[PullRequest]:
        """
        Cria um Pull Request.

        Args:
            repo_name: Nome do repositório
            title: Título do PR
            body: Descrição do PR
            head_branch: Branch com as mudanças
            base_branch: Branch destino

        Returns:
            Objeto PullRequest ou None
        """
        try:
            repo = self.get_repository(repo_name)

            pr = repo.create_pull(
                title=title,
                body=body,
                head=head_branch,
                base=base_branch,
            )

            self.logger.info("Pull request created", pr=pr.number, url=pr.html_url)

            return pr

        except GithubException as e:
            self.logger.error("Failed to create pull request", error=str(e))
            return None

    def comment_on_issue(self, repo_name: str, issue_number: int, comment: str) -> bool:
        """
        Adiciona um comentário em uma issue.

        Args:
            repo_name: Nome do repositório
            issue_number: Número da issue
            comment: Texto do comentário

        Returns:
            True se sucesso
        """
        try:
            issue = self.get_issue(repo_name, issue_number)
            issue.create_comment(comment)

            self.logger.info("Comment added to issue", issue=issue_number)
            return True

        except GithubException as e:
            self.logger.error("Failed to comment on issue", issue=issue_number, error=str(e))
            return False

    def close_issue(self, repo_name: str, issue_number: int) -> bool:
        """
        Fecha uma issue.

        Args:
            repo_name: Nome do repositório
            issue_number: Número da issue

        Returns:
            True se sucesso
        """
        try:
            issue = self.get_issue(repo_name, issue_number)
            issue.edit(state="closed")

            self.logger.info("Issue closed", issue=issue_number)
            return True

        except GithubException as e:
            self.logger.error("Failed to close issue", issue=issue_number, error=str(e))
            return False


# Instância global
_github_client: Optional[GitHubClient] = None


def get_github_client(token: Optional[str] = None) -> GitHubClient:
    """Retorna a instância global do cliente GitHub."""
    global _github_client
    if _github_client is None:
        _github_client = GitHubClient(token=token)
    return _github_client

