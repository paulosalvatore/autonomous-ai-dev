"""Agente redesenhado para trabalhar totalmente via GitHub API."""

from typing import Optional, Dict, Any
from pathlib import Path
import base64

from src.core.logger import LoggerMixin
from src.core.llm_manager import get_llm_manager
from src.tools.github_client import get_github_client


class RemoteGitHubAgent(LoggerMixin):
    """Agente que opera totalmente via GitHub API, sem clone local."""

    def __init__(
        self,
        github_token: str,
        provider: Optional[str] = None,
        model: Optional[str] = None,
    ):
        """
        Inicializa o agente remoto.

        Args:
            github_token: Token do GitHub
            provider: Provider LLM
            model: Modelo LLM
        """
        self.llm_manager = get_llm_manager()
        self.github_client = get_github_client(token=github_token)

        self.provider = provider
        self.model = model

    async def solve_issue(
        self,
        repo_name: str,
        issue_number: int,
        auto_pr: bool = True,
    ) -> Dict[str, Any]:
        """
        Resolve uma issue completamente via API do GitHub.

        Args:
            repo_name: Nome do repositório (owner/repo)
            issue_number: Número da issue
            auto_pr: Se deve criar PR automaticamente

        Returns:
            Resultado da execução
        """
        self.logger.info("Starting remote issue solving", repo=repo_name, issue=issue_number)

        try:
            # 1. Buscar detalhes da issue
            issue_details = self.github_client.get_issue_details(repo_name, issue_number)
            self.logger.info("Issue fetched", title=issue_details["title"])

            # 2. Analisar a issue e criar plano
            plan = await self._analyze_issue(issue_details, repo_name)

            # 3. Criar branch via API
            branch_name = f"issue-{issue_number}"
            branch_created = await self._create_branch_remote(repo_name, branch_name)

            if not branch_created:
                return {"success": False, "error": "Failed to create branch"}

            # 4. Executar o plano (criar arquivos via API)
            execution_result = await self._execute_plan_remote(
                repo_name,
                branch_name,
                plan,
                issue_details
            )

            # 5. Criar Pull Request
            pr_result = None
            if auto_pr:
                pr_result = await self._create_pull_request(
                    repo_name,
                    issue_details,
                    branch_name,
                    execution_result,
                )

            return {
                "success": True,
                "issue": issue_details,
                "plan": plan,
                "branch": branch_name,
                "execution_result": execution_result,
                "pull_request": pr_result,
            }

        except Exception as e:
            self.logger.error("Failed to solve issue", error=str(e))
            return {
                "success": False,
                "error": str(e),
            }

    async def _analyze_issue(self, issue_details: Dict[str, Any], repo_name: str) -> Dict[str, Any]:
        """Analisa a issue e cria um plano."""
        self.logger.info("Analyzing issue with LLM")

        # Buscar estrutura do repositório
        repo_structure = await self._get_repo_structure(repo_name)

        system_message = """Você é um desenvolvedor experiente analisando uma issue do GitHub.

Analise a issue e crie um plano COMPLETO de implementação.

Para cada arquivo que precisa ser criado/modificado, forneça o CONTEÚDO COMPLETO do arquivo.

Retorne em formato JSON:
{
    "analysis": "análise detalhada",
    "files": [
        {
            "path": "caminho/arquivo.html",
            "action": "create",
            "content": "CONTEÚDO COMPLETO DO ARQUIVO AQUI",
            "description": "descrição do que o arquivo faz"
        }
    ]
}

IMPORTANTE:
- Inclua o conteúdo COMPLETO de cada arquivo
- Para landing pages, crie HTML, CSS e JS separados
- Use design moderno e responsivo
- Inclua todos os elementos mencionados na issue"""

        prompt = f"""Issue #{issue_details['number']}: {issue_details['title']}

Descrição:
{issue_details['body']}

Estrutura atual do repositório:
{repo_structure}

Crie um plano completo com o conteúdo de todos os arquivos necessários."""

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
            # Tentar extrair JSON
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                plan = json.loads(json_match.group())
            else:
                plan = {"analysis": response, "files": []}

        self.logger.info("Plan created", files=len(plan.get("files", [])))
        return plan

    async def _get_repo_structure(self, repo_name: str) -> str:
        """Obtém a estrutura do repositório via API."""
        try:
            repo = self.github_client.get_repository(repo_name)

            try:
                contents = repo.get_contents("")
                files = []

                while contents:
                    file_content = contents.pop(0)
                    if file_content.type == "dir":
                        contents.extend(repo.get_contents(file_content.path))
                    else:
                        files.append(file_content.path)

                if files:
                    return "\n".join(files)
                else:
                    return "Repositório vazio"

            except:
                return "Repositório vazio ou sem acesso"

        except Exception as e:
            self.logger.warning("Could not fetch repo structure", error=str(e))
            return "Estrutura não disponível"

    async def _create_branch_remote(self, repo_name: str, branch_name: str) -> bool:
        """Cria branch via GitHub API."""
        try:
            repo = self.github_client.get_repository(repo_name)

            # Obter SHA do branch principal
            try:
                default_branch = repo.default_branch
                ref = repo.get_git_ref(f"heads/{default_branch}")
                sha = ref.object.sha
            except:
                # Se não conseguir, criar commit inicial
                self.logger.info("Creating initial commit")
                readme_content = f"# {repo_name.split('/')[-1]}\n\nRepositório criado automaticamente."
                repo.create_file("README.md", "Initial commit", readme_content)
                ref = repo.get_git_ref(f"heads/{repo.default_branch}")
                sha = ref.object.sha

            # Criar nova branch
            try:
                repo.create_git_ref(f"refs/heads/{branch_name}", sha)
                self.logger.info("Branch created via API", branch=branch_name)
                return True
            except Exception as e:
                if "already exists" in str(e).lower():
                    self.logger.info("Branch already exists", branch=branch_name)
                    return True
                raise

        except Exception as e:
            self.logger.error("Failed to create branch", error=str(e))
            return False

    async def _execute_plan_remote(
        self,
        repo_name: str,
        branch_name: str,
        plan: Dict[str, Any],
        issue_details: Dict[str, Any]
    ) -> str:
        """Executa o plano criando arquivos via GitHub API."""
        self.logger.info("Executing plan remotely")

        repo = self.github_client.get_repository(repo_name)
        results = []

        for i, file_info in enumerate(plan.get("files", []), 1):
            file_path = file_info.get("path", "")
            content = file_info.get("content", "")
            action = file_info.get("action", "create")
            description = file_info.get("description", "")

            # Se conteúdo não foi fornecido, gerar
            if not content:
                content = await self._generate_file_content(file_info, issue_details)

            try:
                # Verificar se arquivo já existe
                try:
                    existing_file = repo.get_contents(file_path, ref=branch_name)
                    # Arquivo existe, atualizar
                    commit_message = f"Update {file_path}: {description}"
                    repo.update_file(
                        file_path,
                        commit_message,
                        content,
                        existing_file.sha,
                        branch=branch_name
                    )
                    results.append(f"✓ Updated: {file_path}")
                    self.logger.info("File updated", path=file_path)

                except:
                    # Arquivo não existe, criar
                    commit_message = f"Add {file_path}: {description}"
                    repo.create_file(
                        file_path,
                        commit_message,
                        content,
                        branch=branch_name
                    )
                    results.append(f"✓ Created: {file_path}")
                    self.logger.info("File created", path=file_path)

            except Exception as e:
                results.append(f"✗ Failed: {file_path} - {str(e)}")
                self.logger.error("File operation failed", path=file_path, error=str(e))

        return "\n".join(results)

    async def _generate_file_content(
        self,
        file_info: Dict[str, Any],
        issue_details: Dict[str, Any]
    ) -> str:
        """Gera conteúdo de arquivo usando LLM."""
        file_path = file_info.get("path", "")
        description = file_info.get("description", "")

        # Detectar tipo de arquivo
        extension = Path(file_path).suffix

        file_type_map = {
            ".html": "HTML",
            ".css": "CSS",
            ".js": "JavaScript",
            ".py": "Python",
            ".md": "Markdown",
        }

        file_type = file_type_map.get(extension, "código")

        system_message = f"""Você é um desenvolvedor experiente gerando {file_type}.
Gere código limpo, moderno e seguindo as melhores práticas.
Retorne APENAS o código, sem explicações ou blocos markdown."""

        prompt = f"""Gere o conteúdo COMPLETO para o arquivo: {file_path}

Descrição: {description}

Contexto da Issue: {issue_details['title']}
{issue_details['body']}

Gere o código completo e funcional."""

        content = await self.llm_manager.generate(
            prompt=prompt,
            system_message=system_message,
            provider=self.provider,
            model=self.model,
        )

        # Limpar markdown se presente
        content = content.replace("```html", "").replace("```css", "")
        content = content.replace("```javascript", "").replace("```js", "")
        content = content.replace("```python", "").replace("```", "")
        content = content.strip()

        return content

    async def _create_pull_request(
        self,
        repo_name: str,
        issue_details: Dict[str, Any],
        branch_name: str,
        execution_result: str,
    ) -> Optional[Dict[str, Any]]:
        """Cria Pull Request via API."""
        self.logger.info("Creating pull request")

        try:
            title = f"Fix #{issue_details['number']}: {issue_details['title']}"

            body = f"""## Resolves #{issue_details['number']}

### 📋 Mudanças realizadas:
{execution_result}

### 📝 Issue original:
{issue_details['title']}

{issue_details['body'][:500]}{'...' if len(issue_details['body']) > 500 else ''}

---
🤖 Este PR foi criado automaticamente pelo **Autonomous AI Developer**

Para testar localmente:
```bash
git fetch origin {branch_name}
git checkout {branch_name}
```"""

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
                    comment=f"🤖 **Pull Request criado automaticamente!**\n\n"
                            f"📎 {pr.html_url}\n\n"
                            f"O código foi implementado e está pronto para review."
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


def create_remote_github_agent(
    github_token: str,
    provider: Optional[str] = None,
    model: Optional[str] = None,
) -> RemoteGitHubAgent:
    """Cria uma nova instância do agente remoto."""
    return RemoteGitHubAgent(
        github_token=github_token,
        provider=provider,
        model=model,
    )

