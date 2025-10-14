# Plano Completo - Agente Programador Autônomo

> **Versão:** 1.0 - MVP com LangChain  
> **Data:** 14 de Outubro de 2025  
> **Status:** 📋 Pronto para Implementação

---

## 📑 Índice

1. [Visão Geral](#visão-geral)
2. [Conceito e Arquitetura](#conceito-e-arquitetura)
3. [Stack Tecnológica](#stack-tecnológica)
4. [Workflow Detalhado](#workflow-detalhado)
5. [Estrutura do Projeto](#estrutura-do-projeto)
6. [Implementação por Fases](#implementação-por-fases)
7. [LangChain Integration](#langchain-integration)
8. [Integração com Copilot CLI](#integração-com-copilot-cli)
9. [Configuração e Setup](#configuração-e-setup)
10. [Checklist e Validação](#checklist-e-validação)
11. [Roadmap Futuro](#roadmap-futuro)
12. [Recursos e Referências](#recursos-e-referências)

---

## 1. Visão Geral

### 🎯 Objetivo

Criar um agente autônomo capaz de:
- **Monitorar issues** em repositórios GitHub
- **Usar LangChain** para raciocínio e tomada de decisões inteligentes
- **Operar o GitHub Copilot CLI** para implementar soluções
- **Documentar progresso** nas issues automaticamente
- **Criar Pull Requests** para revisão humana

### 🔑 Conceito Chave

**Arquitetura Híbrida Inteligente**: LangChain como cérebro estratégico + Copilot CLI como executor técnico!

```
┌─────────────────────────────────────────────────────────┐
│              LANGCHAIN AGENT                             │
│           (Cérebro Estratégico)                          │
│  - Raciocínio complexo e planejamento                    │
│  - Análise de issues e contexto                          │
│  - Tomada de decisões inteligentes                       │
│  - Geração de prompts otimizados                         │
│  - Memory e contexto de longo prazo                      │
└───────────────────┬─────────────────────────────────────┘
                    │
                    │ (orchestration)
                    │
        ┌───────────┴───────────┐
        │                       │
        ▼                       ▼
┌──────────────────┐   ┌──────────────────────┐
│  GITHUB API      │   │  COPILOT CLI TOOL    │
│  - Issues        │   │  - Planning          │
│  - PRs           │   │  - Implementation    │
│  - Comments      │   │  - Code execution    │
└──────────────────┘   └──────────────────────┘
```

### 🎬 Repositórios

- **Este projeto**: `autonomous-ai-dev`
- **Repositório Demo**: https://github.com/paulosalvatore/landing-page-demo
- **Codespaces**: https://upgraded-chainsaw-6x7jj7g4w6crjrq.github.dev/

---

## 2. Conceito e Arquitetura

### 🏗️ Componentes Principais

#### 1. LangChain Agent (Cérebro)
- **Reasoning**: Analisa issues e decide estratégias
- **Planning**: Cria planos de alto nível
- **Tools Management**: Coordena tools (GitHub API, Copilot CLI)
- **Memory**: Mantém contexto de conversas e decisões anteriores
- **Chain of Thought**: Raciocínio explícito e auditável

#### 2. Copilot CLI Tool (Mãos)
- **LangChain Tool** que encapsula Copilot CLI
- Executa planejamento técnico detalhado
- Implementa código
- Gerencia git operations

#### 3. GitHub Tools (Integração)
- **LangChain Tools** para GitHub API
- Busca issues
- Cria PRs
- Gerencia comentários e labels

#### 4. Memory & State
- **ConversationBufferMemory**: contexto de cada issue
- **State persistence**: JSON para recovery
- **History**: decisões anteriores para aprendizado

### 💡 Por que LangChain + Copilot CLI?

**LangChain**:
- ✅ Raciocínio complexo e abstrato
- ✅ Decomposição de problemas
- ✅ Tool orchestration nativo
- ✅ Memory management
- ✅ Chain composability
- ✅ Observability (LangSmith)

**Copilot CLI**:
- ✅ Execução técnica especializada
- ✅ Conhecimento profundo de código
- ✅ GitHub integration nativa
- ✅ Mantido oficialmente

**Resultado**: O melhor dos dois mundos! 🚀

---

## 3. Stack Tecnológica

### Runtime

```yaml
# Requisitos
node: ">=22"
npm: ">=10"
python: "^3.11"
```

### Dependências Python (requirements.txt)

```txt
# LangChain Core
langchain>=0.1.0
langchain-openai>=0.0.5
langchain-community>=0.0.20

# GitHub Integration
PyGithub>=2.1.1

# Utilities
python-dotenv>=1.0.0
pydantic>=2.5.0

# Optional: Enhanced features
langsmith>=0.0.70  # Para observability
chromadb>=0.4.0    # Para vector store (futuro)
```

**Total**: ~7-8 dependências Python principais

### Dependências Node.js

```bash
npm install -g @github/copilot
```

### Por que LangChain Agora?

**Vantagens que justificam o uso**:
- ✅ **Raciocínio complexo**: Issues podem ser ambíguas, LangChain ajuda a entender
- ✅ **Tool orchestration**: Gerencia múltiplas tools de forma elegante
- ✅ **Memory**: Contexto entre tentativas e issues
- ✅ **Flexibility**: Fácil adicionar novas capabilities
- ✅ **Observability**: LangSmith para debug e melhoria
- ✅ **Ecosystem**: Integrações prontas (GitHub, Git, etc.)

**Tradeoff aceitável**:
- ❌ Mais complexidade inicial (+30% código)
- ✅ Mas muito mais poder e extensibilidade

---

## 4. Workflow Detalhado

### 🚀 Workflow com LangChain: REASON → PLAN → IMPLEMENT

```
┌─────────────────────────────────────────────────────────┐
│ 1. [LangChain Agent - INITIALIZATION]                   │
│    └─> Agent inicia com system prompt                   │
│    └─> Tools carregadas: GitHubTool, CopilotCLITool    │
│    └─> Memory vazia (início de sessão)                  │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│ 2. [LangChain Agent - MONITORING]                       │
│    └─> Usa GitHubTool.list_todo_issues()               │
│    └─> Encontra issue #42: "Adicionar botão de login"  │
│    └─> Thought: "Encontrei uma issue. Vou analisar"    │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│ 3. [LangChain Agent - REASONING]                        │
│    └─> Thought: "Preciso entender melhor esta issue"   │
│    └─> Action: GitHubTool.get_issue_details(42)        │
│    └─> Observation: Issue body, labels, comments       │
│    └─> Thought: "Issue é clara. Preciso de um plano"   │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│ 4. [LangChain Agent - CLAIM]                            │
│    └─> Action: GitHubTool.claim_issue(42)              │
│    └─> Observation: "Issue claimed successfully"        │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│ 5. [LangChain Agent - HIGH-LEVEL PLANNING]             │
│    └─> Thought: "Vou criar um plano estruturado"       │
│    └─> Raciocínio interno:                              │
│        - Issue pede botão de login                      │
│        - Provavelmente precisa modificar homepage       │
│        - Precisa verificar se rota /login existe        │
│    └─> Decisão: "Vou usar Copilot para plano técnico"  │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│ 6. [LangChain Agent → Copilot CLI Tool - PLANNING]     │
│    └─> Action: CopilotCLITool.create_plan(             │
│          issue_title="Adicionar botão de login",        │
│          issue_body="...",                              │
│          context="Homepage precisa botão login"         │
│        )                                                 │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│ 7. [Copilot CLI - Análise Técnica]                     │
│    └─> Analisa codebase                                 │
│    └─> Retorna plano técnico detalhado:                 │
│        {                                                 │
│          "files_to_modify": ["src/pages/Home.jsx"],    │
│          "changes": ["Add button component"],           │
│          "considerations": ["Check /login route"]       │
│        }                                                 │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│ 8. [LangChain Agent - PLAN VALIDATION]                 │
│    └─> Observation: Recebe plano do Copilot            │
│    └─> Thought: "Plano faz sentido? Vou validar"       │
│    └─> Reasoning:                                        │
│        - Home.jsx é o arquivo correto ✓                 │
│        - Mudanças são razoáveis ✓                       │
│        - Considerações importantes ✓                    │
│    └─> Decision: "Plano aprovado. Vou implementar"     │
│    └─> Action: GitHubTool.comment_on_issue(42, plan)   │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│ 9. [LangChain Agent → Copilot CLI Tool - IMPLEMENT]    │
│    └─> Action: CopilotCLITool.implement_plan(          │
│          plan=validated_plan,                           │
│          commit_message="feat: add login button (#42)"  │
│        )                                                 │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│ 10. [Copilot CLI - Implementation]                      │
│     └─> Executa mudanças nos arquivos                   │
│     └─> Faz commit automaticamente                      │
│     └─> Retorna: {                                       │
│           "success": true,                              │
│           "files_changed": ["src/pages/Home.jsx"],     │
│           "commit_hash": "abc123"                       │
│         }                                                │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│ 11. [LangChain Agent - VALIDATION & PR]                │
│     └─> Observation: Implementation successful          │
│     └─> Thought: "Vou criar PR agora"                  │
│     └─> Action: GitHubTool.create_pull_request(        │
│           issue_number=42,                              │
│           plan=plan,                                    │
│           changes=changes                               │
│         )                                                │
│     └─> Observation: PR #43 created                    │
│     └─> Action: GitHubTool.update_issue_with_pr(42,43) │
│     └─> Final Thought: "Task completed successfully!"  │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│ 12. [Memory Updated]                                    │
│     └─> Salva experiência na memória:                  │
│         - Issue #42 resolvida com sucesso               │
│         - Estratégia usada funcionou                    │
│         - Padrões aprendidos                            │
│     └─> Volta para monitoring                          │
└─────────────────────────────────────────────────────────┘
```

### 💡 Vantagens do Workflow com LangChain

1. **Reasoning Explícito**: Cada decisão é auditável via "Thought → Action → Observation"
2. **Adaptive**: Agent pode mudar estratégia se algo falhar
3. **Context-aware**: Memory mantém aprendizados entre tentativas
4. **Tool Agnostic**: Fácil adicionar novas tools (testes, linting, etc.)
5. **Observability**: LangSmith mostra exatamente o que agent pensou

---

## 5. Estrutura do Projeto

### 📁 Diretórios e Arquivos

```
autonomous-ai-dev/
├── README.md                          # Documentação principal
├── planning/
│   └── PLANO-COMPLETO.md             # Este arquivo
├── src/
│   ├── __init__.py
│   ├── main.py                        # Entry point - inicia LangChain agent
│   ├── config.py                      # Configurações e variáveis
│   │
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── autonomous_agent.py        # LangChain Agent principal
│   │   ├── prompts.py                 # System prompts e templates
│   │   └── memory.py                  # Memory management
│   │
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── github_tool.py             # LangChain Tool para GitHub
│   │   ├── copilot_cli_tool.py        # LangChain Tool para Copilot CLI
│   │   └── git_tool.py                # LangChain Tool para Git ops
│   │
│   └── utils/
│       ├── __init__.py
│       ├── logger.py                  # Logging setup
│       └── helpers.py                 # Funções auxiliares
│
├── data/
│   ├── state/
│   │   ├── agent_state.json           # Estado do agent
│   │   └── memory.json                # Persistência de memória
│   └── repos/                         # Repositórios clonados
│
├── logs/                              # Logs de execução
├── .env.example                       # Template de variáveis
├── .gitignore
├── requirements.txt                   # Dependências Python
├── package.json                       # Para Copilot CLI
└── setup.sh                          # Script de instalação
```

### 📄 Arquivos Principais

#### `src/main.py`
- Inicializa LangChain Agent
- Setup de tools
- Loop de monitoring
- Error handling global

#### `src/agent/autonomous_agent.py`
- Classe `AutonomousAgent`
- Configura LangChain AgentExecutor
- Define tools disponíveis
- Configura memory e callbacks

#### `src/agent/prompts.py`
- System prompt do agent
- Templates de prompts
- Exemplos few-shot

#### `src/tools/github_tool.py`
- `GitHubTool(BaseTool)` - LangChain tool
- Métodos: list_issues, claim_issue, create_pr, etc.
- Integração com PyGithub

#### `src/tools/copilot_cli_tool.py`
- `CopilotCLITool(BaseTool)` - LangChain tool
- Métodos: create_plan, implement_plan
- Subprocess management

#### `src/tools/git_tool.py`
- `GitTool(BaseTool)` - LangChain tool
- Métodos: create_branch, push_branch, get_status
- Gerencia operações git

---

## 6. Implementação por Fases

### 📅 Timeline: 3-4 dias

---

### **Fase 1: Setup + LangChain Basics** (6 horas)

#### Objetivos
- ✅ Ambiente configurado
- ✅ LangChain instalado e testado
- ✅ Agent básico funcionando
- ✅ GitHub tool implementado

#### Tarefas

1. **Setup inicial**
   ```bash
   mkdir -p src/agent src/tools src/utils data/state data/repos logs
   python -m venv venv
   source venv/bin/activate
   pip install langchain langchain-openai PyGithub python-dotenv pydantic
   npm install -g @github/copilot
   ```

2. **Criar `src/config.py`**
   ```python
   from pydantic_settings import BaseSettings
   
   class Settings(BaseSettings):
       # OpenAI (para LangChain)
       openai_api_key: str
       openai_model: str = "gpt-4-turbo-preview"
       
       # GitHub
       github_token: str
       github_repo: str
       
       # Agent
       agent_name: str = "autonomous-dev-bot"
       max_iterations: int = 15
       verbose: bool = True
       
       # Paths
       repos_dir: str = "./data/repos"
       state_dir: str = "./data/state"
       
       class Config:
           env_file = ".env"
   
   settings = Settings()
   ```

3. **Criar `src/agent/prompts.py`**
   ```python
   SYSTEM_PROMPT = """You are an autonomous software development agent.

Your capabilities:
- Analyze GitHub issues and understand requirements
- Create implementation plans
- Use GitHub Copilot CLI to write code
- Create pull requests for human review

Your workflow:
1. Monitor issues with "todo" label
2. Claim issue by adding comment and changing label
3. Reason about the issue and create high-level plan
4. Use CopilotCLITool to create detailed technical plan
5. Validate the plan makes sense
6. Use CopilotCLITool to implement the plan
7. Create pull request with detailed description
8. Update issue with PR link

Guidelines:
- Think step by step
- Validate before acting
- Document your reasoning
- Ask for human help if uncertain (comment on issue)

Available tools:
{tools}

Tool names: {tool_names}

Format your responses using this structure:
Thought: [your reasoning]
Action: [tool name]
Action Input: [tool input as JSON]
Observation: [tool output]
... (repeat Thought/Action/Observation as needed)
Thought: I now know the final answer
Final Answer: [your conclusion]
"""

   HUMAN_PROMPT = """Current task: {input}

Previous context:
{agent_scratchpad}
"""
   ```

4. **Criar `src/tools/github_tool.py`**
   ```python
   from langchain.tools import BaseTool
   from github import Github
   from typing import Optional, Dict, Any
   from pydantic import Field
   
   class GitHubTool(BaseTool):
       name: str = "github"
       description: str = """Useful for interacting with GitHub.
       
       Available operations (specify in 'operation' field):
       - list_todo_issues: List issues with 'todo' label
       - get_issue: Get details of specific issue (requires 'issue_number')
       - claim_issue: Claim an issue (requires 'issue_number')
       - comment_on_issue: Add comment (requires 'issue_number', 'comment')
       - create_pull_request: Create PR (requires 'title', 'body', 'head', 'base')
       - update_issue_with_pr: Link PR to issue (requires 'issue_number', 'pr_number')
       
       Input should be JSON with 'operation' and required fields.
       """
       
       github_token: str = Field(exclude=True)
       repo_name: str = Field(exclude=True)
       
       def __init__(self, github_token: str, repo_name: str):
           super().__init__(github_token=github_token, repo_name=repo_name)
           self.github = Github(github_token)
           self.repo = self.github.get_repo(repo_name)
       
       def _run(self, operation: str, **kwargs: Any) -> str:
           """Execute GitHub operation"""
           try:
               if operation == "list_todo_issues":
                   return self._list_todo_issues()
               elif operation == "get_issue":
                   return self._get_issue(kwargs['issue_number'])
               elif operation == "claim_issue":
                   return self._claim_issue(kwargs['issue_number'])
               elif operation == "comment_on_issue":
                   return self._comment_on_issue(
                       kwargs['issue_number'],
                       kwargs['comment']
                   )
               elif operation == "create_pull_request":
                   return self._create_pr(**kwargs)
               elif operation == "update_issue_with_pr":
                   return self._update_issue_with_pr(
                       kwargs['issue_number'],
                       kwargs['pr_number']
                   )
               else:
                   return f"Unknown operation: {operation}"
           except Exception as e:
               return f"Error: {str(e)}"
       
       def _list_todo_issues(self) -> str:
           issues = self.repo.get_issues(state='open', labels=['todo'])
           if issues.totalCount == 0:
               return "No issues with 'todo' label found."
           
           result = []
           for issue in issues[:5]:  # Max 5
               result.append(f"#{issue.number}: {issue.title}")
           
           return "\n".join(result)
       
       def _get_issue(self, issue_number: int) -> str:
           issue = self.repo.get_issue(issue_number)
           return f"""Issue #{issue.number}: {issue.title}
Body: {issue.body or 'No description'}
Labels: {', '.join([l.name for l in issue.labels])}
State: {issue.state}
"""
       
       def _claim_issue(self, issue_number: int) -> str:
           issue = self.repo.get_issue(issue_number)
           issue.add_to_labels('in-progress')
           issue.remove_from_labels('todo')
           issue.create_comment(
               "🤖 Autonomous agent started working on this issue!"
           )
           return f"Successfully claimed issue #{issue_number}"
       
       def _comment_on_issue(self, issue_number: int, comment: str) -> str:
           issue = self.repo.get_issue(issue_number)
           issue.create_comment(comment)
           return f"Comment added to issue #{issue_number}"
       
       def _create_pr(
           self,
           title: str,
           body: str,
           head: str,
           base: str = "main"
       ) -> str:
           pr = self.repo.create_pull(
               title=title,
               body=body,
               head=head,
               base=base
           )
           return f"PR #{pr.number} created: {pr.html_url}"
       
       def _update_issue_with_pr(
           self,
           issue_number: int,
           pr_number: int
       ) -> str:
           issue = self.repo.get_issue(issue_number)
           pr = self.repo.get_pull(pr_number)
           
           issue.create_comment(
               f"✅ Pull Request created: {pr.html_url}\n\n"
               f"Please review and merge if the changes look good."
           )
           issue.add_to_labels('review-needed')
           issue.remove_from_labels('in-progress')
           
           return f"Issue #{issue_number} updated with PR #{pr_number}"
       
       async def _arun(self, *args, **kwargs):
           raise NotImplementedError("Async not implemented")
   ```

5. **Criar `src/tools/copilot_cli_tool.py`**
   ```python
   from langchain.tools import BaseTool
   import subprocess
   import json
   from typing import Dict, Any
   from pydantic import Field
   
   class CopilotCLITool(BaseTool):
       name: str = "copilot_cli"
       description: str = """Useful for working with code using GitHub Copilot CLI.
       
       Available operations:
       - create_plan: Create implementation plan (requires 'issue_title', 'issue_body')
       - implement_plan: Implement code changes (requires 'plan', 'commit_message')
       
       Input should be JSON with 'operation' and required fields.
       """
       
       repo_path: str = Field(exclude=True)
       
       def __init__(self, repo_path: str):
           super().__init__(repo_path=repo_path)
       
       def _run(self, operation: str, **kwargs: Any) -> str:
           """Execute Copilot CLI operation"""
           try:
               if operation == "create_plan":
                   return self._create_plan(
                       kwargs['issue_title'],
                       kwargs.get('issue_body', '')
                   )
               elif operation == "implement_plan":
                   return self._implement_plan(
                       kwargs['plan'],
                       kwargs.get('commit_message', 'chore: update code')
                   )
               else:
                   return f"Unknown operation: {operation}"
           except Exception as e:
               return f"Error: {str(e)}"
       
       def _create_plan(self, issue_title: str, issue_body: str) -> str:
           """Ask Copilot to create implementation plan"""
           prompt = f"""Issue: {issue_title}

{issue_body}

Create a detailed implementation plan:
1. Which files need to be modified?
2. What specific changes in each file?
3. Are there any dependencies or important considerations?

Respond in structured format. Do NOT implement yet, only plan.
"""
           
           result = self._execute_copilot(prompt)
           return result
       
       def _implement_plan(self, plan: str, commit_message: str) -> str:
           """Ask Copilot to implement the plan"""
           prompt = f"""Plan approved! Now implement these changes:

{plan}

Execute the necessary modifications in the files.
When done, commit with message: "{commit_message}"
"""
           
           result = self._execute_copilot(prompt)
           return result
       
       def _execute_copilot(self, prompt: str) -> str:
           """Execute copilot command and return output"""
           # TODO: Implement proper interactive session
           # For now, simplified version
           
           try {
               # Try non-interactive mode if available
               process = subprocess.Popen(
                   ['copilot'],
                   stdin=subprocess.PIPE,
                   stdout=subprocess.PIPE,
                   stderr=subprocess.PIPE,
                   text=True,
                   cwd=self.repo_path
               )
               
               stdout, stderr = process.communicate(
                   input=prompt + "\n/exit\n",
                   timeout=120
               )
               
               if stderr:
                   return f"Copilot output:\n{stdout}\n\nErrors: {stderr}"
               
               return stdout
               
           } except subprocess.TimeoutExpired {
               process.kill()
               return "Error: Copilot CLI timeout"
           } except Exception as e {
               return f"Error executing Copilot: {str(e)}"
           }
       
       async def _arun(self, *args, **kwargs):
           raise NotImplementedError("Async not implemented")
   ```

6. **Criar `src/tools/git_tool.py`**
   ```python
   from langchain.tools import BaseTool
   import subprocess
   from typing import Any
   
   class GitTool(BaseTool):
       name: str = "git"
       description: str = """Git operations.
       
       Operations:
       - create_branch: Create new branch (requires 'branch_name')
       - push_branch: Push branch to remote (requires 'branch_name')
       - get_status: Get current git status
       """
       
       repo_path: str
       
       def _run(self, operation: str, **kwargs: Any) -> str:
           """Execute Git operation"""
           if operation == "create_branch":
               return self._create_branch(kwargs['branch_name'])
           elif operation == "push_branch":
               return self._push_branch(kwargs['branch_name'])
           elif operation == "get_status":
               return self._get_status()
           return f"Unknown operation: {operation}"
       
       def _create_branch(self, branch_name: str) -> str:
           subprocess.run(
               ['git', 'checkout', '-b', branch_name],
               cwd=self.repo_path,
               check=True
           )
           return f"Branch {branch_name} created"
       
       def _push_branch(self, branch_name: str) -> str:
           subprocess.run(
               ['git', 'push', 'origin', branch_name],
               cwd=self.repo_path,
               check=True
           )
           return f"Branch {branch_name} pushed"
       
       def _get_status(self) -> str:
           result = subprocess.run(
               ['git', 'status', '--short'],
               cwd=self.repo_path,
               capture_output=True,
               text=True
           )
           return result.stdout or "No changes"
       
       async def _arun(self, *args, **kwargs):
           raise NotImplementedError()
   ```

7. **Criar `src/agent/autonomous_agent.py`**
   ```python
   from langchain.agents import AgentExecutor, create_openai_functions_agent
   from langchain_openai import ChatOpenAI
   from langchain.memory import ConversationBufferMemory
   from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
   from typing import List
   from langchain.tools import BaseTool
   
   from .prompts import SYSTEM_PROMPT
   from ..config import settings
   
   class AutonomousAgent:
       def __init__(self, tools: List[BaseTool]):
           self.tools = tools
           self.llm = ChatOpenAI(
               model=settings.openai_model,
               temperature=0.1,
               api_key=settings.openai_api_key
           )
           
           # Memory para contexto
           self.memory = ConversationBufferMemory(
               memory_key="chat_history",
               return_messages=True
           )
           
           # Setup agent
           self.agent_executor = self._create_agent()
       
       def _create_agent(self) -> AgentExecutor:
           """Create LangChain agent with tools"""
           
           # Prompt template
           prompt = ChatPromptTemplate.from_messages([
               ("system", SYSTEM_PROMPT),
               MessagesPlaceholder(variable_name="chat_history"),
               ("human", "{input}"),
               MessagesPlaceholder(variable_name="agent_scratchpad"),
           ])
           
           # Create agent
           agent = create_openai_functions_agent(
               llm=self.llm,
               tools=self.tools,
               prompt=prompt
           )
           
           # Create executor
           agent_executor = AgentExecutor(
               agent=agent,
               tools=self.tools,
               memory=self.memory,
               verbose=settings.verbose,
               max_iterations=settings.max_iterations,
               handle_parsing_errors=True
           )
           
           return agent_executor
       
       def run(self, task: str) -> str:
           """Execute task using agent"""
           try:
               result = self.agent_executor.invoke({"input": task})
               return result.get("output", "No output")
           except Exception as e:
               return f"Agent error: {str(e)}"
       
       def run_monitoring_cycle(self) -> str:
           """One monitoring cycle"""
           task = """Check for new issues with 'todo' label.
           
If you find an issue:
1. Claim it
2. Analyze and create implementation plan using Copilot
3. Validate the plan
4. Implement using Copilot
5. Create pull request
6. Update issue with PR link

If no issues, report that."""
           
           return self.run(task)
   ```

8. **Criar `src/main.py`**
   ```python
   #!/usr/bin/env python3
   import time
   import subprocess
   from pathlib import Path
   
   from agent.autonomous_agent import AutonomousAgent
   from tools.github_tool import GitHubTool
   from tools.copilot_cli_tool import CopilotCLITool
   from tools.git_tool import GitTool
   from config import settings
   
   def setup_repo():
       """Clone repo if doesn't exist"""
       repo_name = settings.github_repo.split('/')[-1]
       repo_path = Path(settings.repos_dir) / repo_name
       
       if not repo_path.exists():
           print(f"📦 Cloning {settings.github_repo}...")
           repo_path.parent.mkdir(parents=True, exist_ok=True)
           subprocess.run([
               'git', 'clone',
               f'https://github.com/{settings.github_repo}.git',
               str(repo_path)
           ], check=True)
       
       return repo_path
   
   def main():
       print("🤖 Autonomous Agent v1.0 (LangChain + Copilot CLI)")
       print(f"📡 Monitoring: {settings.github_repo}")
       print(f"🧠 Model: {settings.openai_model}")
       print()
       
       # Setup
       repo_path = setup_repo()
       
       # Initialize tools
       github_tool = GitHubTool(
           github_token=settings.github_token,
           repo_name=settings.github_repo
       )
       
       copilot_tool = CopilotCLITool(
           repo_path=str(repo_path)
       )
       
       git_tool = GitTool(
           repo_path=str(repo_path)
       )
       
       # Initialize agent
       agent = AutonomousAgent(tools=[github_tool, copilot_tool, git_tool])
       
       print("✅ Agent initialized")
       print("⏳ Starting monitoring loop...")
       print()
       
       # Main loop
       while True:
           try:
               print("=" * 60)
               print("🔍 Running monitoring cycle...")
               print("=" * 60)
               
               result = agent.run_monitoring_cycle()
               
               print()
               print("📊 Cycle result:")
               print(result)
               print()
               
               print(f"⏰ Waiting 60 seconds before next cycle...")
               time.sleep(60)
               
           except KeyboardInterrupt:
               print("\n👋 Agent stopped by user")
               break
           except Exception as e:
               print(f"❌ Error in cycle: {e}")
               print("⏰ Waiting 60 seconds before retry...")
               time.sleep(60)
   
   if __name__ == "__main__":
       main()
   ```

9. **Testar End-to-End**
   ```bash
   python src/main.py
   ```

#### ✅ Validação Fase 3
- Workflow completo funciona (issue → PR)
- Git operations sem erros
- PR criado com descrição adequada
- Issue atualizada corretamente
- Logs completos e legíveis

---

## 7. LangChain Integration

### 🧠 Componentes LangChain Usados

#### 1. **AgentExecutor**
- Executa loop: Thought → Action → Observation
- Gerencia tools
- Handle parsing errors
- Max iterations protection

#### 2. **ChatOpenAI**
- LLM para reasoning
- Function calling para tools
- Streaming (opcional)

#### 3. **ConversationBufferMemory**
- Mantém contexto da conversa
- Histórico de ações
- Compartilhado entre ciclos

#### 4. **Tools (BaseTool)**
- GitHubTool: operações GitHub
- CopilotCLITool: operações Copilot
- GitTool: operações Git
- Extensível para novos tools

### 📊 Observability com LangSmith (Opcional)

```python
# Habilitar LangSmith tracing
import os
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = "..."  # LangSmith API key
os.environ["LANGCHAIN_PROJECT"] = "autonomous-ai-dev"

# Agora todos traces vão para LangSmith dashboard
```

**Vantagens**:
- Ver exatamente o que agent pensou
- Debug de decisões
- Identificar onde agent erra
- Otimizar prompts baseado em dados

### 🔧 Customizações LangChain

#### Custom Callbacks

```python
from langchain.callbacks.base import BaseCallbackHandler

class AgentCallbackHandler(BaseCallbackHandler):
    def on_agent_action(self, action, **kwargs):
        print(f"🤔 Thought: {action.log}")
        print(f"🔧 Action: {action.tool} - {action.tool_input}")
    
    def on_tool_end(self, output, **kwargs):
        print(f"📊 Observation: {output}")

# Adicionar ao agent
agent_executor = AgentExecutor(
    ...,
    callbacks=[AgentCallbackHandler()]
)
```

### 💾 Memory Persistence

```python
# src/agent/memory.py
import json
from pathlib import Path
from langchain.memory import ConversationBufferMemory

class PersistentMemory:
    def __init__(self, memory_file: str):
        self.memory_file = Path(memory_file)
        self.memory = self._load_or_create()
    
    def _load_or_create(self) -> ConversationBufferMemory:
        if self.memory_file.exists():
            data = json.loads(self.memory_file.read_text())
            memory = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True
            )
            # Restaurar mensagens
            for msg in data.get("messages", []):
                memory.chat_memory.add_message(msg)
            return memory
        else:
            return ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True
            )
    
    def save(self):
        messages = self.memory.chat_memory.messages
        data = {"messages": [msg.dict() for msg in messages]}
        self.memory_file.parent.mkdir(parents=True, exist_ok=True)
        self.memory_file.write_text(json.dumps(data, indent=2))
```

---

## 8. Integração com Copilot CLI

### 🔑 Instalação e Autenticação

```bash
# Instalar globalmente
npm install -g @github/copilot

# Primeira autenticação (interativa)
copilot
# Usar comando /login e seguir instruções

# OU via PAT (Personal Access Token)
export GITHUB_TOKEN=ghp_xxxxx
export GH_TOKEN=ghp_xxxxx  # fallback

# Verificar instalação
copilot --version
```

### 📡 Uso Programático

#### Opção 1: Modo Interativo (stdin/stdout)

```python
import subprocess

process = subprocess.Popen(
    ['copilot'],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    cwd='/path/to/repo'
)

# Enviar prompt
process.stdin.write("Create a plan to add a button\n")
process.stdin.flush()

# Ler resposta
response = process.stdout.readline()
```

#### Opção 2: Modo Non-Interactive (se disponível)

```bash
# Testar se existe
copilot --help | grep -i "non-interactive\|batch\|prompt"

# Se existir, usar:
copilot --non-interactive --prompt "Create a plan..."
```

### 🔍 Questões a Investigar

1. **Modo non-interactive existe?**
    - Testar: `copilot --help`
    - Se sim: facilita muito a automação
    - Se não: usar stdin/stdout interativo

2. **Como detectar fim da resposta?**
    - Prompt reaparece? (ex: `copilot>`)
    - Timeout + buffer?
    - Markers específicos?

3. **Como auto-aprovar ações?**
    - Copilot pede confirmação antes de editar arquivos
    - Enviar "yes" automaticamente?
    - Flag `--auto-approve`?

### 📋 Comportamentos do Copilot CLI

**A documentar durante testes**:

- Formato de prompt
- Como pede confirmação
- Tempo médio de resposta
- Formato de saída (JSON? Plain text?)
- Como reporta sucesso/falha
- Mensagens de erro

---

## 9. Configuração e Setup

### 📝 Variáveis de Ambiente

#### `.env.example`

```env
# OpenAI (para LangChain)
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-4-turbo-preview

# GitHub Configuration
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
GITHUB_REPO=paulosalvatore/landing-page-demo

# GitHub CLI (fallback se Copilot CLI usar)
GH_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Agent Configuration
AGENT_NAME=autonomous-dev-bot
MAX_ITERATIONS=15
VERBOSE=true

# Paths
REPOS_DIR=./data/repos
STATE_DIR=./data/state

# Labels
LABEL_TODO=todo
LABEL_IN_PROGRESS=in-progress
LABEL_REVIEW_NEEDED=review-needed

# LangSmith (Optional - para observability)
# LANGCHAIN_TRACING_V2=true
# LANGCHAIN_API_KEY=ls__xxxxx
# LANGCHAIN_PROJECT=autonomous-ai-dev
```

### 📦 requirements.txt

```txt
# LangChain Core
langchain>=0.1.0
langchain-openai>=0.0.5
langchain-community>=0.0.20

# GitHub Integration
PyGithub>=2.1.1

# Core utilities
python-dotenv>=1.0.0
pydantic>=2.5.0
pydantic-settings>=2.1.0

# Optional: Observability
langsmith>=0.0.70
```

### 🔧 setup.sh

```bash
#!/bin/bash

echo "🤖 Setting up Autonomous AI Developer Agent (LangChain Edition)..."

# Check Node.js version
echo "Checking Node.js version..."
node_version=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$node_version" -lt 22 ]; then
    echo "❌ Node.js 22+ required. Current: $(node -v)"
    exit 1
fi

# Install Copilot CLI
echo "📦 Installing GitHub Copilot CLI..."
npm install -g @github/copilot

# Setup Python environment
echo "🐍 Setting up Python environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "📦 Installing Python dependencies (including LangChain)..."
pip install -r requirements.txt

# Create directories
echo "📁 Creating directories..."
mkdir -p data/repos data/state logs

# Copy .env.example
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env with your tokens!"
fi

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env with your tokens (OpenAI + GitHub)"
echo "2. Authenticate Copilot CLI: copilot"
echo "3. Run the agent: python src/main.py"
```

### 🚀 Comandos de Instalação

```bash
# 1. Clonar e setup
git clone https://github.com/paulosalvatore/autonomous-ai-dev.git
cd autonomous-ai-dev
chmod +x setup.sh
./setup.sh

# 2. Configurar .env (IMPORTANTE: adicionar OPENAI_API_KEY)
cp .env.example .env
nano .env

# 3. Autenticar Copilot
copilot
# Usar /login

# 4. Rodar agent
source venv/bin/activate
python src/main.py
```

---

## 10. Checklist e Validação

### ✅ Checklist de Setup

**Ambiente**:

- [ ] Node.js 22+ instalado
- [ ] Python 3.11+ instalado
- [ ] Git configurado
- [ ] GitHub CLI instalado (opcional)

**Copilot CLI**:

- [ ] Instalado via npm: `npm install -g @github/copilot`
- [ ] Autenticado: testado com `copilot`
- [ ] Subscription ativa do GitHub Copilot

**Projeto**:

- [ ] Repositório clonado
- [ ] Virtualenv Python criado
- [ ] Dependências instaladas: `pip install -r requirements.txt`
- [ ] `.env` configurado com tokens válidos
- [ ] Diretórios criados: `data/`, `logs/`

**GitHub**:

- [ ] Token criado com permissões corretas
- [ ] Labels criadas no repo demo: `todo`, `in-progress`, `review-needed`
- [ ] Repo demo acessível

**LangChain**:
- [ ] OpenAI API key configurada e válida
- [ ] LangChain importa sem erros
- [ ] Agent executor criado com sucesso
- [ ] Tools registradas corretamente
- [ ] Memory funciona (contexto mantido)
- [ ] Reasoning visível nos logs (Thought/Action/Observation)
- [ ] LangSmith configurado (opcional)

### ✅ Checklist de Funcionalidades

**Core**:

- [ ] Busca issues com label "todo"
- [ ] Claim issue (adiciona label + comenta)
- [ ] Inicia sessão Copilot CLI no repo
- [ ] Envia prompt de PLANEJAMENTO
- [ ] Recebe e valida plano
- [ ] Comenta plano na issue
- [ ] Envia prompt de IMPLEMENTAÇÃO
- [ ] Copilot faz mudanças e commits
- [ ] Detecta mudanças foram commitadas
- [ ] Push branch para GitHub
- [ ] Cria Pull Request
- [ ] PR linkado à issue (closes #N)
- [ ] Comenta na issue com link do PR
- [ ] Atualiza labels da issue
- [ ] Loop contínuo funciona

**Error Handling**:

- [ ] Trata issue sem label "todo"
- [ ] Trata erro de autenticação GitHub
- [ ] Trata erro de Copilot CLI
- [ ] Trata timeout de resposta
- [ ] Trata commit falhou
- [ ] Trata push falhou
- [ ] Trata PR já existe

**Logging**:

- [ ] Logs informativos no console
- [ ] Logs salvos em arquivo
- [ ] Timestamps nos logs
- [ ] Níveis de log (INFO, ERROR, DEBUG)

**LangChain Specific**:
- [ ] OpenAI API key configurada e válida
- [ ] LangChain importa sem erros
- [ ] Agent executor criado com sucesso
- [ ] Tools registradas corretamente
- [ ] Memory funciona (contexto mantido)
- [ ] Reasoning visível nos logs (Thought/Action/Observation)
- [ ] LangSmith configurado (opcional)

### ✅ Checklist de Funcionalidades

**Core**:

- [ ] Busca issues com label "todo"
- [ ] Claim issue (adiciona label + comenta)
- [ ] Inicia sessão Copilot CLI no repo
- [ ] Envia prompt de PLANEJAMENTO
- [ ] Recebe e valida plano
- [ ] Comenta plano na issue
- [ ] Envia prompt de IMPLEMENTAÇÃO
- [ ] Copilot faz mudanças e commits
- [ ] Detecta mudanças foram commitadas
- [ ] Push branch para GitHub
- [ ] Cria Pull Request
- [ ] PR linkado à issue (closes #N)
- [ ] Comenta na issue com link do PR
- [ ] Atualiza labels da issue
- [ ] Loop contínuo funciona

**Error Handling**:

- [ ] Trata issue sem label "todo"
- [ ] Trata erro de autenticação GitHub
- [ ] Trata erro de Copilot CLI
- [ ] Trata timeout de resposta
- [ ] Trata commit falhou
- [ ] Trata push falhou
- [ ] Trata PR já existe

**Logging**:

- [ ] Logs informativos no console
- [ ] Logs salvos em arquivo
- [ ] Timestamps nos logs
- [ ] Níveis de log (INFO, ERROR, DEBUG)

**LangChain Specific**:
- [ ] OpenAI API key configurada e válida
- [ ] LangChain importa sem erros
- [ ] Agent executor criado com sucesso
- [ ] Tools registradas corretamente
- [ ] Memory funciona (contexto mantido)
- [ ] Reasoning visível nos logs (Thought/Action/Observation)
- [ ] LangSmith configurado (opcional)

### 🎯 Critérios de Sucesso MVP

**MVP é considerado sucesso se**:

1. ✅ **Detection**: Agent detecta issue automaticamente via polling
2. ✅ **Planning**: Copilot CLI cria plano estruturado e válido
3. ✅ **Implementation**: Copilot CLI implementa mudanças corretamente
4. ✅ **Integration**: PR é criado com código funcional
5. ✅ **Documentation**: Issue é atualizada com progresso
6. ✅ **Review**: Humano consegue revisar e aprovar/rejeitar

**Métricas Qualitativas**:

- Código gerado compila/funciona
- PR tem descrição clara
- Plano faz sentido
- Mudanças seguem padrões do projeto

---

## 10. Roadmap Futuro

### 🚧 Limitações Conhecidas do MVP

**Aceitáveis para v0.1**:

- ✅ Apenas 1 issue por vez (sem paralelização)
- ✅ Sem retry automático se Copilot falhar
- ✅ Confia que Copilot fez certo (não valida código compilando)
- ✅ Sem execução de testes antes do PR
- ✅ Sem rollback se algo quebrar
- ✅ Issues simples (1-3 arquivos de preferência)
- ✅ Polling (não webhooks em tempo real)

**Filosofia**: Provar conceito primeiro, refinar depois

---

### 📈 Versões Futuras

#### **v0.2 - Enhanced Reasoning** (1 semana)

**LangChain Features**:
- Chain of Thought prompting otimizado
- ReAct pattern refinado
- Self-correction: agent detecta e corrige erros
- Better tool descriptions

**Memory**:
- Persistent memory entre sessões
- Summary memory para conversas longas
- Learning from past issues

---

#### **v0.3 - Advanced Tools** (1-2 semanas)

**New Tools**:
- TestingTool: rodar testes automaticamente
- LintingTool: análise estática de código
- DocumentationTool: atualizar docs
- ReviewTool: auto-review antes de PR

**Tool Composition**:
- Sequential chains: PLAN → TEST → IMPLEMENT → TEST → PR
- Conditional chains: se testes falham, tenta de novo

---

#### **v0.4 - Vector Store & RAG** (2 semanas)

**RAG Integration**:
- Indexar codebase em ChromaDB
- Tool para buscar código similar
- Tool para buscar docs relevantes
- Context-aware planning

**Better Understanding**:
- Agent entende arquitetura do projeto
- Aprende padrões de código
- Sugere refactorings

---

#### **v0.5 - Multi-Agent** (2-3 semanas)

**Agent Specialization**:
- PlannerAgent: cria planos
- ImplementerAgent: implementa código
- ReviewerAgent: revisa mudanças
- TesterAgent: valida qualidade

**Collaboration**:
- Agents se comunicam via LangChain
- Workflow: Planner → Implementer → Tester → Reviewer → PR

---

#### **v1.0 - Production + Learning** (1-2 meses)

**Advanced LangChain**:
- Fine-tuned prompts baseado em feedback
- Custom LLM para tasks específicos (opcional)
- Prompt optimization automático
- A/B testing de strategies

**Infrastructure**:
- LangServe para API
- LangSmith analytics completo
- Custom LangChain runnables
- Streaming para real-time updates

---

## 12. Recursos e Referências

### 📚 Documentação LangChain

- [LangChain Docs](https://python.langchain.com/docs/get_started/introduction)
- [Agents](https://python.langchain.com/docs/modules/agents/)
- [Tools](https://python.langchain.com/docs/modules/agents/tools/)
- [Memory](https://python.langchain.com/docs/modules/memory/)
- [LangSmith](https://docs.smith.langchain.com/)

### 🔗 Links do Projeto

- **Este repositório**: `paulosalvatore/autonomous-ai-dev`
- **Repo Demo**: https://github.com/paulosalvatore/landing-page-demo
- **Codespaces Demo**: https://upgraded-chainsaw-6x7jj7g4w6crjrq.github.dev/

### 💡 Inspiração e Projetos Similares

- [Auto-GPT](https://github.com/Significant-Gravitas/AutoGPT) - Autonomous AI agent
- [gpt-engineer](https://github.com/gpt-engineer-org/gpt-engineer) - AI that writes code
- [Devin](https://www.cognition-labs.com/blog) - AI software engineer (conceito)
- [Sweep](https://sweep.dev/) - AI junior developer

### 📖 Artigos e Tutoriais

- [Building Autonomous Agents](https://www.anthropic.com/research/building-autonomous-agents)
- [GitHub Copilot Best Practices](https://github.blog/developer-skills/github/how-to-use-github-copilot-in-your-ide-tips-tricks-and-best-practices/)
- [MCP Introduction](https://modelcontextprotocol.io/introduction)

---

## 📊 Resumo Executivo

### 🎯 O que mudou com LangChain?

**Adicionado**:
- ✅ **LangChain Agent** como camada de reasoning
- ✅ **Tools** estruturadas (GitHub, Copilot, Git)
- ✅ **Memory** para contexto persistente
- ✅ **Observability** via LangSmith
- ✅ **Extensibility** fácil (novos tools)

**Mantido**:
- ✅ **Copilot CLI** para execução técnica de código
- ✅ **Workflow 2 passos**: PLAN → IMPLEMENT
- ✅ **Simplicidade** do conceito core

### 💪 Capacidades com LangChain

✅ **Reasoning complexo**: Agent pensa antes de agir  
✅ **Tool orchestration**: Usa múltiplas tools de forma inteligente  
✅ **Adaptive**: Muda estratégia se algo falha  
✅ **Context-aware**: Memory mantém aprendizados  
✅ **Auditable**: Thought/Action/Observation rastreável  
✅ **Extensible**: Adicionar tools é trivial  

### 📅 Timeline Atualizado

- **Fase 1** (6h): Setup + LangChain + GitHub Tool
- **Fase 2** (1.5 dias): Copilot Tool + Agent completo
- **Fase 3** (1 dia): Git Tool + Refinamento + Production
- **Total**: 3-4 dias para MVP com LangChain

### 🎓 Por que LangChain Vale a Pena?

1. **Reasoning Explícito**: Vemos o que agent está pensando
2. **Flexibility**: Fácil adicionar capabilities novas
3. **Reliability**: Error handling e retry já resolvidos
4. **Observability**: LangSmith para debug
5. **Community**: Integrações e exemplos abundantes
6. **Future-proof**: Base sólida para features avançadas (RAG, multi-agent, etc.)

**Tradeoff**: +30% complexidade inicial, mas 10x mais poder!

---

**Status Final**: 📋 PLANO COMPLETO COM LANGCHAIN - PRONTO PARA EXECUÇÃO  
**Complexidade**: 🟡 Média (LangChain adiciona estrutura, mas vale a pena)  
**Confiança**: 🟢 Alta (LangChain + Copilot CLI = combo poderoso)  
**Tempo Estimado**: 3-4 dias para MVP funcional  

**Última Atualização**: 14 de Outubro de 2025  
**Versão do Documento**: 2.0 - LangChain Edition
