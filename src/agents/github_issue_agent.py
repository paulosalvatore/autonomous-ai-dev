"""Agente especializado para resolver issues do GitHub."""

from typing import Optional, Dict, Any
from pathlib import Path

from src.core.logger import LoggerMixin
from src.core.llm_manager import get_llm_manager
from src.core.mcp_client import get_mcp_client
from src.core.executor import CommandExecutor
from src.tools.github_client import get_github_client
from src.tools.git_manager import get_git_manager


class GitHubIssueAgent(LoggerMixin):
    """Agente especializado para resolver issues do GitHub."""

    def __init__(
        self,
        github_token: Optional[str] = None,
        repo_path: Optional[Path] = None,
        provider: Optional[str] = None,
        model: Optional[str] = None,
    ):
        """
        Inicializa o agente de issues.

        Args:
            github_token: Token do GitHub
            repo_path: Caminho do repositório local
            provider: Provider LLM
            model: Modelo LLM
        """
        self.llm_manager = get_llm_manager()
        self.github_client = get_github_client(token=github_token)
        self.git_manager = get_git_manager(repo_path=repo_path)
        self.mcp_client = get_mcp_client()
        self.executor = CommandExecutor()

        self.provider = provider
        self.model = model
        self.repo_path = repo_path or Path.cwd()

    async def solve_issue(
        self,
        repo_name: str,
        issue_number: int,
        auto_pr: bool = True,
    ) -> Dict[str, Any]:
        """
        Resolve uma issue do GitHub.

        Args:
            repo_name: Nome do repositório (owner/repo)
            issue_number: Número da issue
            auto_pr: Se deve criar PR automaticamente

        Returns:
            Resultado da execução
        """
        self.logger.info("Starting to solve issue", repo=repo_name, issue=issue_number)

        try:
            # 1. Buscar detalhes da issue
            issue_details = self.github_client.get_issue_details(repo_name, issue_number)

            self.logger.info("Issue fetched", title=issue_details["title"])

            # 2. Criar branch para a issue
            branch_name = f"issue-{issue_number}"

            # 3. Analisar a issue e criar plano
            plan = await self._analyze_issue(issue_details)

            # 4. Executar o plano
            result = await self._execute_plan(plan, issue_details)

            # 5. Commit das mudanças
            commit_result = await self._commit_changes(issue_details, branch_name)

            # 6. Criar Pull Request (se solicitado)
            pr_result = None
            if auto_pr and commit_result["success"]:
                pr_result = await self._create_pull_request(
                    repo_name,
                    issue_details,
                    branch_name,
                    result,
                )

            return {
                "success": True,
                "issue": issue_details,
                "plan": plan,
                "execution_result": result,
                "commit": commit_result,
                "pull_request": pr_result,
            }

        except Exception as e:
            self.logger.error("Failed to solve issue", error=str(e))
            return {
                "success": False,
                "error": str(e),
            }

    async def _analyze_issue(self, issue_details: Dict[str, Any]) -> Dict[str, Any]:
        """Analisa a issue e cria um plano."""
        self.logger.info("Analyzing issue")

        system_message = """Você é um desenvolvedor experiente analisando uma issue do GitHub.

Crie um plano DETALHADO para resolver a issue. O plano deve incluir:
1. Análise do que precisa ser feito
2. Arquivos que precisam ser criados ou modificados
3. Conteúdo específico de cada arquivo
4. Estrutura HTML/CSS/JS necessária
5. Testes ou validações necessárias

Retorne em formato JSON:
{
    "analysis": "análise detalhada da issue",
    "tasks": [
        {
            "description": "descrição da tarefa",
            "type": "create_file|modify_file|delete_file|run_command",
            "file_path": "caminho/do/arquivo",
            "content": "conteúdo completo do arquivo (se aplicável)",
            "command": "comando a executar (se aplicável)"
        }
    ],
    "testing": "como testar a implementação"
}"""

        prompt = f"""Issue #{issue_details['number']}: {issue_details['title']}

Descrição:
{issue_details['body']}

Labels: {', '.join(issue_details['labels'])}

Crie um plano completo e detalhado para resolver esta issue."""

        response = await self.llm_manager.generate(
            prompt=prompt,
            system_message=system_message,
            provider=self.provider,
            model=self.model,
        )

        # Parse JSON
        import json
        import re

        try:
            plan = json.loads(response)
        except json.JSONDecodeError:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                plan = json.loads(json_match.group())
            else:
                plan = {
                    "analysis": response,
                    "tasks": [],
                    "testing": "Manual testing required"
                }

        self.logger.info("Plan created", tasks=len(plan.get("tasks", [])))

        return plan

    async def _execute_plan(
        self,
        plan: Dict[str, Any],
        issue_details: Dict[str, Any]
    ) -> str:
        """Executa o plano criado."""
        self.logger.info("Executing plan")

        results = []

        for i, task in enumerate(plan.get("tasks", []), 1):
            self.logger.info(f"Executing task {i}", description=task.get("description"))

            task_type = task.get("type")

            if task_type == "create_file" or task_type == "modify_file":
                file_path = Path(task.get("file_path", ""))
                content = task.get("content", "")

                # Se o conteúdo não foi fornecido, gerar com LLM
                if not content:
                    content = await self._generate_file_content(task, issue_details)

                await self.mcp_client.write_file(self.repo_path / file_path, content)
                results.append(f"✓ Task {i}: File {'created' if task_type == 'create_file' else 'modified'}: {file_path}")

            elif task_type == "delete_file":
                file_path = Path(task.get("file_path", ""))
                await self.mcp_client.delete_file(self.repo_path / file_path)
                results.append(f"✓ Task {i}: File deleted: {file_path}")

            elif task_type == "run_command":
                command = task.get("command", "")
                result = await self.executor.execute(command, cwd=self.repo_path)
                if result.success:
                    results.append(f"✓ Task {i}: Command executed: {command}")
                else:
                    results.append(f"✗ Task {i}: Command failed: {command} - {result.stderr}")

        return "\n".join(results)

    async def _generate_file_content(
        self,
        task: Dict[str, Any],
        issue_details: Dict[str, Any]
    ) -> str:
        """Gera o conteúdo de um arquivo usando LLM."""
        file_path = task.get("file_path", "")
        description = task.get("description", "")

        system_message = """Você é um desenvolvedor experiente gerando código.
Gere código limpo, bem estruturado e seguindo as melhores práticas.
Retorne APENAS o código, sem explicações ou markdown."""

        prompt = f"""Gere o conteúdo completo para o arquivo: {file_path}

Tarefa: {description}

Issue original: {issue_details['title']}
{issue_details['body']}

Gere o código completo e funcional."""

        content = await self.llm_manager.generate(
            prompt=prompt,
            system_message=system_message,
            provider=self.provider,
            model=self.model,
        )

        # Remove markdown code blocks se presentes
        content = content.replace("```html", "").replace("```css", "").replace("```javascript", "").replace("```", "").strip()

        return content

    async def _commit_changes(
        self,
        issue_details: Dict[str, Any],
        branch_name: str
    ) -> Dict[str, Any]:
        """Faz commit das mudanças."""
        self.logger.info("Committing changes", branch=branch_name)

        try:
            # Criar e checkout para nova branch
            self.git_manager.create_branch(branch_name, checkout=True)

            # Stage todos os arquivos
            self.git_manager.stage_files()

            # Commit
            commit_message = f"Fix #{issue_details['number']}: {issue_details['title']}"
            self.git_manager.commit(commit_message)

            # Push
            self.git_manager.push(branch=branch_name)

            return {
                "success": True,
                "branch": branch_name,
                "message": commit_message,
            }

        except Exception as e:
            self.logger.error("Failed to commit changes", error=str(e))
            return {
                "success": False,
                "error": str(e),
            }

    async def _create_pull_request(
        self,
        repo_name: str,
        issue_details: Dict[str, Any],
        branch_name: str,
        execution_result: str,
    ) -> Optional[Dict[str, Any]]:
        """Cria um Pull Request."""
        self.logger.info("Creating pull request")

        try:
            title = f"Fix #{issue_details['number']}: {issue_details['title']}"

            body = f"""## Resolves #{issue_details['number']}

### Mudanças realizadas:
{execution_result}

### Issue original:
{issue_details['body'][:500]}...

---
🤖 Este PR foi criado automaticamente pelo Autonomous AI Developer"""

            pr = self.github_client.create_pull_request(
                repo_name=repo_name,
                title=title,
                body=body,
                head_branch=branch_name,
                base_branch="main",
            )

            if pr:
                # Comentar na issue
                self.github_client.comment_on_issue(
                    repo_name=repo_name,
                    issue_number=issue_details['number'],
                    comment=f"🤖 Pull Request criado: {pr.html_url}"
                )

                return {
                    "number": pr.number,
                    "url": pr.html_url,
                    "title": pr.title,
                }

            return None

        except Exception as e:
            self.logger.error("Failed to create pull request", error=str(e))
            return None


def create_github_issue_agent(
    github_token: Optional[str] = None,
    repo_path: Optional[Path] = None,
    provider: Optional[str] = None,
    model: Optional[str] = None,
) -> GitHubIssueAgent:
    """Cria uma nova instância do agente de issues."""
    return GitHubIssueAgent(
        github_token=github_token,
        repo_path=repo_path,
        provider=provider,
        model=model,
    )

