"""CLI principal do Autonomous AI Developer."""

import sys
import asyncio
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from src.core.config import get_config
from src.core.logger import setup_logging, get_logger
from src.agents.autonomous_agent import create_agent
from src.agents.remote_github_agent import create_remote_github_agent

console = Console()
logger = get_logger(__name__)


@click.group()
@click.option("--verbose", "-v", is_flag=True, help="Modo verbose")
@click.option("--config", "-c", type=click.Path(exists=True), help="Arquivo de configuração")
@click.pass_context
def cli(ctx, verbose, config):
    """Autonomous AI Developer - Sistema de IA autônoma para desenvolvimento."""
    ctx.ensure_object(dict)

    # Setup logging
    setup_logging(verbose=verbose)

    # Load config
    ctx.obj["config"] = get_config()
    ctx.obj["verbose"] = verbose

    if verbose:
        console.print("[bold green]✓[/] Autonomous AI Developer iniciado")


@cli.command()
@click.argument("task", required=True)
@click.option("--model", "-m", help="Modelo LLM a usar")
@click.option("--provider", "-p", help="Provider (openai/anthropic)")
@click.pass_context
def run(ctx, task, model, provider):
    """Executa uma tarefa única."""
    console.print(Panel.fit(
        f"[bold cyan]Tarefa:[/] {task}",
        title="🤖 Autonomous AI Developer",
    ))

    async def execute():
        agent = create_agent(provider=provider, model=model)

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="Executando tarefa...", total=None)
            result = await agent.execute_task(task)

        if result["success"]:
            console.print(f"\n[green]✓ Tarefa concluída com sucesso![/]")
            console.print(f"\n[bold]Resultado:[/]\n{result['result']}")
        else:
            console.print(f"\n[red]✗ Erro ao executar tarefa[/]")
            console.print(f"\n[bold]Erro:[/]\n{result['error']}")

    asyncio.run(execute())


@cli.command()
@click.option("--provider", "-p", help="Provider (openai/anthropic)")
@click.option("--model", "-m", help="Modelo LLM a usar")
@click.pass_context
def interactive(ctx, provider, model):
    """Inicia modo interativo."""
    console.print(Panel.fit(
        "[bold green]Modo Interativo[/]\n"
        "Descreva tarefas de desenvolvimento e o agente as executará\n"
        "Digite 'exit' para sair",
        title="🤖 Autonomous AI Developer",
    ))

    async def run_interactive():
        agent = create_agent(provider=provider, model=model)
        await agent.interactive_mode()

    asyncio.run(run_interactive())


@cli.command()
@click.argument("plan_file", type=click.Path(exists=True))
@click.option("--auto", "-a", is_flag=True, help="Execução automática sem confirmações")
@click.option("--provider", "-p", help="Provider (openai/anthropic)")
@click.option("--model", "-m", help="Modelo LLM a usar")
@click.pass_context
def execute(ctx, plan_file, auto, provider, model):
    """Executa um plano de desenvolvimento."""
    console.print(Panel.fit(
        f"[bold cyan]Plano:[/] {plan_file}",
        title="🤖 Autonomous AI Developer",
    ))

    async def execute_plan():
        # Lê o arquivo de plano
        with open(plan_file, 'r') as f:
            plan_content = f.read()

        agent = create_agent(provider=provider, model=model)

        # Executa o plano como uma tarefa
        task = f"Execute o seguinte plano de desenvolvimento:\n\n{plan_content}"

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="Executando plano...", total=None)
            result = await agent.execute_task(task)

        if result["success"]:
            console.print(f"\n[green]✓ Plano executado com sucesso![/]")
            console.print(f"\n[bold]Resultado:[/]\n{result['result']}")
        else:
            console.print(f"\n[red]✗ Erro ao executar plano[/]")
            console.print(f"\n[bold]Erro:[/]\n{result['error']}")

    asyncio.run(execute_plan())


@cli.command()
@click.argument("issue_url", required=True)
@click.option("--no-pr", is_flag=True, help="Não criar PR automaticamente")
@click.option("--provider", "-p", help="Provider (openai/anthropic)")
@click.option("--model", "-m", help="Modelo LLM a usar")
@click.option("--github-token", help="GitHub token (ou use GITHUB__TOKEN no .env)")
@click.pass_context
def solve_issue(ctx, issue_url, no_pr, provider, model, github_token):
    """Resolve uma issue do GitHub e cria um PR.

    Exemplo: aidev solve-issue https://github.com/owner/repo/issues/1
    """
    # Parse issue URL
    import re
    match = re.match(r'https://github\.com/([^/]+)/([^/]+)/issues/(\d+)', issue_url)

    if not match:
        console.print("[red]✗ URL inválida. Use o formato: https://github.com/owner/repo/issues/NUMBER[/]")
        return

    owner, repo, issue_number = match.groups()
    repo_name = f"{owner}/{repo}"
    issue_number = int(issue_number)

    console.print(Panel.fit(
        f"[bold cyan]Repository:[/] {repo_name}\n"
        f"[bold cyan]Issue:[/] #{issue_number}\n"
        f"[bold cyan]Auto PR:[/] {'No' if no_pr else 'Yes'}",
        title="🤖 Resolvendo Issue do GitHub",
    ))

    async def execute():
        config = ctx.obj["config"]
        token = github_token or config.github.token

        if not token:
            console.print("[red]✗ GitHub token não configurado.[/]")
            console.print("\n[yellow]Configure de uma das formas:[/]")
            console.print("  1. Use --github-token TOKEN")
            console.print("  2. Configure GITHUB__TOKEN no .env")
            console.print("  3. Use GITHUB_TOKEN como variável de ambiente")
            return

        # Usar o NOVO agente remoto que trabalha 100% via GitHub API
        agent = create_remote_github_agent(
            github_token=token,
            provider=provider,
            model=model,
        )

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task(description="🔍 Analisando issue...", total=None)

            result = await agent.solve_issue(
                repo_name=repo_name,
                issue_number=issue_number,
                auto_pr=not no_pr,
            )

            progress.update(task, completed=True)

        if result["success"]:
            console.print(f"\n[green]✓ Issue resolvida com sucesso![/]")

            console.print(f"\n[bold]Branch criada:[/] {result.get('branch', 'N/A')}")

            if result.get("pull_request"):
                pr = result["pull_request"]
                console.print(f"\n[bold green]Pull Request criado:[/]")
                console.print(f"  • Número: #{pr['number']}")
                console.print(f"  • URL: {pr['url']}")
                console.print(f"  • Título: {pr['title']}")

            console.print(f"\n[bold]Arquivos criados/modificados:[/]")
            console.print(result["execution_result"])

            console.print(f"\n[bold cyan]🎉 Tudo pronto![/]")
            console.print(f"Acesse o PR para review: {pr['url'] if result.get('pull_request') else 'N/A'}")
        else:
            console.print(f"\n[red]✗ Erro ao resolver issue[/]")
            console.print(f"\n[bold]Erro:[/]\n{result.get('error', 'Erro desconhecido')}")

    asyncio.run(execute())


@cli.command()
@click.pass_context
def info(ctx):
    """Mostra informações do sistema."""
    config = ctx.obj["config"]

    console.print(Panel.fit(f"""
[bold cyan]Autonomous AI Developer[/]
Version: 0.1.0

[bold]Configuração LLM:[/]
  Provider: {config.llm.default_provider}
  Modelo: {config.llm.default_model}
  Temperatura: {config.llm.temperature}
  Max Tokens: {config.llm.max_tokens}

[bold]Sistema:[/]
  Project Root: {config.system.project_root}
  Backups: {'✓ Ativado' if config.system.enable_backups else '✗ Desativado'}
  Git Integration: {'✓ Ativado' if config.system.enable_git_integration else '✗ Desativado'}
  Max Retries: {config.system.max_retries}

[bold]Executor:[/]
  Timeout: {config.executor.timeout}s
  Comandos Permitidos: {len(config.executor.allowed_commands)}
  Comandos Bloqueados: {len(config.executor.blocked_commands)}

[bold]Tecnologias:[/]
  • LangChain para comunicação com LLMs
  • MCP (Model Context Protocol) para sistema de arquivos
  • Execução segura de comandos com sandbox
    """, title="📊 Informações do Sistema"))


def main():
    """Entry point."""
    cli(obj={})


if __name__ == "__main__":
    main()
