# Guia de Início Rápido

## 🚀 Começando

### 1. Configurar Ambiente

```bash
# Clone o repositório (se ainda não fez)
cd /Users/paulosalvatore/Documents/GitHub/autonomous-ai-dev

# Crie um ambiente virtual
python -m venv venv

# Ative o ambiente virtual
source venv/bin/activate  # macOS/Linux
# ou
venv\Scripts\activate  # Windows

# Instale as dependências
pip install -e .
```

### 2. Configurar Variáveis de Ambiente

```bash
# Copie o arquivo de exemplo
cp .env.example .env

# Edite o arquivo .env e adicione suas chaves de API
# .env
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
LLM__DEFAULT_PROVIDER=openai
LLM__DEFAULT_MODEL=gpt-4
```

### 3. Testar a Instalação

```bash
# Ver informações do sistema
aidev info

# Teste com uma tarefa simples
aidev run "Criar um arquivo hello.py com um hello world"

# Modo interativo
aidev interactive
```

## 📋 Comandos Disponíveis

### `aidev run <tarefa>`
Executa uma tarefa única.

**Exemplos:**
```bash
aidev run "Criar uma função que calcula fibonacci"
aidev run "Criar um servidor web básico com FastAPI"
aidev run "Adicionar testes para o módulo config"
```

### `aidev interactive`
Inicia modo interativo onde você pode conversar com o agente.

**Exemplo:**
```bash
aidev interactive
# Depois digite suas tarefas:
Tarefa> Criar um módulo de autenticação
Tarefa> Adicionar validação de email
Tarefa> exit
```

### `aidev execute <arquivo-plano>`
Executa um plano de desenvolvimento completo.

**Exemplo:**
```bash
aidev execute planning/PLANO-COMPLETO.md
```

### `aidev info`
Mostra informações sobre a configuração do sistema.

## 🎯 Exemplos de Uso

### Exemplo 1: Criar um novo módulo
```bash
aidev run "Criar um módulo tools/code_analyzer.py que analisa código Python e retorna métricas de complexidade"
```

### Exemplo 2: Refatorar código
```bash
aidev run "Refatorar src/core/executor.py para usar async/await em vez de subprocess síncrono"
```

### Exemplo 3: Adicionar features
```bash
aidev run "Adicionar suporte a cache Redis no LLMManager para evitar chamadas duplicadas"
```

### Exemplo 4: Gerar documentação
```bash
aidev run "Gerar documentação API completa em docs/api.md para todos os módulos em src/core/"
```

## 🔧 Configurações Avançadas

### Mudar o Provider/Modelo

```bash
# Usar Anthropic Claude
aidev run "sua tarefa" --provider anthropic --model claude-3-5-sonnet-20241022

# Usar GPT-4
aidev run "sua tarefa" --provider openai --model gpt-4
```

### Modo Verbose

```bash
aidev -v run "sua tarefa"
```

## 🐛 Troubleshooting

### Erro: "OpenAI API key not configured"
- Verifique se o arquivo `.env` existe e contém `OPENAI_API_KEY=sua-chave`
- Certifique-se de que o ambiente virtual está ativado

### Erro: "Command blocked"
- O comando que você tentou executar está na lista de comandos bloqueados
- Edite `src/core/config.py` para ajustar a lista de comandos permitidos/bloqueados

### Erro de importação
- Reinstale as dependências: `pip install -e .`
- Verifique se todas as dependências foram instaladas: `pip list`

## 📚 Próximos Passos

1. **Explore os exemplos** - Teste diferentes tipos de tarefas
2. **Leia o código** - Entenda como o agente funciona
3. **Contribua** - Adicione novas features ou melhore as existentes
4. **Crie seus próprios agentes** - Estenda `AutonomousAgent` para casos específicos

## 💡 Dicas

- Seja específico nas tarefas - quanto mais detalhes, melhor o resultado
- Use o modo interativo para tarefas complexas que precisam de refinamento
- Verifique os logs em `data/logs/` se algo der errado
- Os backups automáticos ficam em `data/backups/`

## 🔗 Links Úteis

- [Documentação LangChain](https://python.langchain.com/)
- [OpenAI API](https://platform.openai.com/docs)
- [Anthropic Claude](https://docs.anthropic.com/)

