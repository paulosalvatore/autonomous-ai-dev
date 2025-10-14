"""Agente autônomo principal."""

from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from pathlib import Path

from src.core.config import get_config
from src.core.logger import LoggerMixin
from src.core.llm_manager import get_llm_manager
from src.core.mcp_client import get_mcp_client
from src.core.executor import CommandExecutor


@dataclass
class Task:
    """Representa uma tarefa a ser executada."""

    description: str
    status: str = "pending"  # pending, in_progress, completed, failed
    result: Optional[str] = None
    error: Optional[str] = None


class AutonomousAgent(LoggerMixin):
    """Agente autônomo capaz de executar tarefas de desenvolvimento."""

    def __init__(
        self,
        provider: Optional[str] = None,
        model: Optional[str] = None,
    ):
        """
        Inicializa o agente autônomo.

        Args:
            provider: Provider LLM a usar
            model: Modelo LLM a usar
        """
        self.config = get_config()
        self.llm_manager = get_llm_manager()
        self.mcp_client = get_mcp_client()
        self.executor = CommandExecutor()

        self.provider = provider
        self.model = model

        self.tasks: List[Task] = []
        self.context: Dict[str, Any] = {}

    async def execute_task(self, task_description: str) -> Dict[str, Any]:
        """
        Executa uma tarefa de desenvolvimento.

        Args:
            task_description: Descrição da tarefa

        Returns:
            Resultado da execução
        """
        self.logger.info("Executing task", task=task_description)

        task = Task(description=task_description, status="in_progress")
        self.tasks.append(task)

        try:
            # 1. Analisa a tarefa e cria um plano
            plan = await self._analyze_and_plan(task_description)

            # 2. Executa o plano
            result = await self._execute_plan(plan)

            task.status = "completed"
            task.result = result

            self.logger.info("Task completed successfully", task=task_description)

            return {
                "success": True,
                "task": task_description,
                "result": result,
            }

        except Exception as e:
            task.status = "failed"
            task.error = str(e)

            self.logger.error("Task failed", task=task_description, error=str(e))

            return {
                "success": False,
                "task": task_description,
                "error": str(e),
            }

    async def _analyze_and_plan(self, task_description: str) -> Dict[str, Any]:
        """
        Analisa a tarefa e cria um plano de execução.

        Args:
            task_description: Descrição da tarefa

        Returns:
            Plano de execução
        """
        self.logger.info("Analyzing task and creating plan")

        system_message = """Você é um assistente de desenvolvimento de software experiente.
Sua tarefa é analisar a solicitação do usuário e criar um plano de ação detalhado.

O plano deve incluir:
1. Análise do que precisa ser feito
2. Passos específicos para implementação
3. Arquivos que precisam ser criados ou modificados
4. Comandos que precisam ser executados
5. Verificações de sucesso

Responda em formato JSON com a seguinte estrutura:
{
    "analysis": "análise da tarefa",
    "steps": [
        {
            "description": "descrição do passo",
            "type": "file_operation|command|code_generation",
            "details": {...}
        }
    ]
}"""

        response = await self.llm_manager.generate(
            prompt=f"Tarefa: {task_description}\n\nCrie um plano detalhado para executar esta tarefa.",
            system_message=system_message,
            provider=self.provider,
            model=self.model,
        )

        # Parse JSON response
        import json
        try:
            plan = json.loads(response)
        except json.JSONDecodeError:
            # Fallback: tenta extrair JSON do texto
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                plan = json.loads(json_match.group())
            else:
                plan = {"analysis": response, "steps": []}

        self.logger.info("Plan created", steps=len(plan.get("steps", [])))

        return plan

    async def _execute_plan(self, plan: Dict[str, Any]) -> str:
        """
        Executa o plano criado.

        Args:
            plan: Plano de execução

        Returns:
            Resultado da execução
        """
        self.logger.info("Executing plan", steps=len(plan.get("steps", [])))

        results = []

        for i, step in enumerate(plan.get("steps", []), 1):
            self.logger.info(f"Executing step {i}", description=step.get("description"))

            step_type = step.get("type")

            if step_type == "file_operation":
                result = await self._execute_file_operation(step)
            elif step_type == "command":
                result = await self._execute_command(step)
            elif step_type == "code_generation":
                result = await self._execute_code_generation(step)
            else:
                result = f"Unknown step type: {step_type}"

            results.append(f"Step {i}: {result}")

        return "\n".join(results)

    async def _execute_file_operation(self, step: Dict[str, Any]) -> str:
        """Executa operação de arquivo."""
        details = step.get("details", {})
        operation = details.get("operation")
        path = Path(details.get("path", ""))

        if operation == "create" or operation == "write":
            content = details.get("content", "")
            await self.mcp_client.write_file(path, content)
            return f"File written: {path}"

        elif operation == "read":
            content = await self.mcp_client.read_file(path)
            return f"File read: {path} ({len(content)} bytes)"

        elif operation == "delete":
            await self.mcp_client.delete_file(path)
            return f"File deleted: {path}"

        else:
            return f"Unknown file operation: {operation}"

    async def _execute_command(self, step: Dict[str, Any]) -> str:
        """Executa comando shell."""
        details = step.get("details", {})
        command = details.get("command", "")

        result = await self.executor.execute(command)

        if result.success:
            return f"Command executed: {command}"
        else:
            return f"Command failed: {command} - {result.stderr}"

    async def _execute_code_generation(self, step: Dict[str, Any]) -> str:
        """Gera código."""
        details = step.get("details", {})
        description = details.get("description", "")
        file_path = Path(details.get("path", ""))

        # Gera código usando LLM
        system_message = """Você é um desenvolvedor Python experiente.
Gere código limpo, bem documentado e seguindo as melhores práticas.
Retorne apenas o código, sem explicações adicionais."""

        code = await self.llm_manager.generate(
            prompt=f"Gere o código para: {description}\nArquivo: {file_path}",
            system_message=system_message,
            provider=self.provider,
            model=self.model,
        )

        # Remove markdown code blocks se presentes
        code = code.replace("```python", "").replace("```", "").strip()

        # Escreve código no arquivo
        await self.mcp_client.write_file(file_path, code)

        return f"Code generated and written to: {file_path}"

    async def interactive_mode(self):
        """Modo interativo do agente."""
        from rich.console import Console

        console = Console()
        console.print("[bold green]Modo Interativo do Agente Autônomo[/]")
        console.print("Digite 'exit' para sair\n")

        while True:
            try:
                task = console.input("[cyan]Tarefa>[/] ")

                if not task.strip():
                    continue

                if task.lower() in ["exit", "quit"]:
                    break

                console.print("[yellow]Executando tarefa...[/]")
                result = await self.execute_task(task)

                if result["success"]:
                    console.print(f"[green]✓ Sucesso:[/] {result['result']}")
                else:
                    console.print(f"[red]✗ Erro:[/] {result['error']}")

            except KeyboardInterrupt:
                break
            except Exception as e:
                console.print(f"[red]Erro:[/] {str(e)}")


def create_agent(provider: Optional[str] = None, model: Optional[str] = None) -> AutonomousAgent:
    """
    Cria uma nova instância do agente autônomo.

    Args:
        provider: Provider LLM
        model: Modelo LLM

    Returns:
        Instância do agente autônomo
    """
    return AutonomousAgent(provider=provider, model=model)
