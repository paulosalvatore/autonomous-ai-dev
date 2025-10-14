# Guia de Uso no GitHub Codespaces

Este guia explica como usar o Autonomous AI Developer no GitHub Codespaces para resolver issues automaticamente.

## 🚀 Setup Inicial no Codespaces

### 1. Clonar o Repositório do Agente

```bash
# No terminal do Codespaces
cd /workspaces
git clone https://github.com/paulosalvatore/autonomous-ai-dev.git
cd autonomous-ai-dev
```

### 2. Instalar Dependências

```bash
# Criar ambiente virtual
python -m venv venv
source venv/bin/activate

# Instalar o agente
pip install -e .
pip install PyGithub
```

### 3. Configurar Variáveis de Ambiente

```bash
# Copiar exemplo
cp .env.example .env

# Editar .env
nano .env
```

Adicione suas chaves:
```env
OPENAI_API_KEY=sk-...
GITHUB__TOKEN=ghp_...
```

**Como obter o GitHub Token:**
1. Vá em: https://github.com/settings/tokens
2. Clique em "Generate new token (classic)"
3. Selecione permissões: `repo`, `workflow`, `write:packages`
4. Copie o token e cole no `.env`

### 4. Configurar Git no Codespaces

```bash
git config --global user.name "Seu Nome"
git config --global user.email "seu@email.com"
```

## 🎯 Resolver a Issue #1

### Opção 1: Usando o Comando Direto

```bash
# Navegue para o repositório do projeto
cd /workspaces/landing-page-demo

# Execute o agente
/workspaces/autonomous-ai-dev/venv/bin/aidev solve-issue https://github.com/paulosalvatore/landing-page-demo/issues/1
```

### Opção 2: Criar um Alias

```bash
# Adicionar ao ~/.bashrc
echo 'alias aidev="/workspaces/autonomous-ai-dev/venv/bin/aidev"' >> ~/.bashrc
source ~/.bashrc

# Agora pode usar diretamente
cd /workspaces/landing-page-demo
aidev solve-issue https://github.com/paulosalvatore/landing-page-demo/issues/1
```

### Opção 3: Script de Setup Automatizado

Crie um arquivo `setup-codespaces.sh`:

```bash
#!/bin/bash

echo "🚀 Configurando Autonomous AI Developer no Codespaces..."

# Navegar para workspace
cd /workspaces

# Clonar se ainda não existe
if [ ! -d "autonomous-ai-dev" ]; then
    git clone https://github.com/paulosalvatore/autonomous-ai-dev.git
fi

cd autonomous-ai-dev

# Criar venv se não existe
if [ ! -d "venv" ]; then
    python -m venv venv
fi

source venv/bin/activate

# Instalar dependências
pip install -e . -q
pip install PyGithub -q

# Criar alias
echo 'alias aidev="/workspaces/autonomous-ai-dev/venv/bin/aidev"' >> ~/.bashrc

echo "✅ Setup completo!"
echo ""
echo "Configure suas chaves de API:"
echo "  nano /workspaces/autonomous-ai-dev/.env"
echo ""
echo "Depois, execute:"
echo "  source ~/.bashrc"
echo "  cd /workspaces/seu-repositorio"
echo "  aidev solve-issue URL_DA_ISSUE"
```

Torne executável e rode:
```bash
chmod +x setup-codespaces.sh
./setup-codespaces.sh
```

## 📝 Comandos Disponíveis

### Resolver Issue
```bash
aidev solve-issue https://github.com/owner/repo/issues/NUMBER
```

Opções:
- `--no-pr` - Não criar PR automaticamente
- `--provider openai` - Usar OpenAI (padrão)
- `--provider anthropic` - Usar Claude
- `--model gpt-4` - Especificar modelo

### Informações do Sistema
```bash
aidev info
```

### Executar Tarefa Customizada
```bash
aidev run "Criar um arquivo index.html com uma landing page"
```

## 🔄 Workflow Completo

### 1. Preparar Ambiente

```bash
# Terminal 1: Navegar para o projeto
cd /workspaces/landing-page-demo

# Verificar que está na branch main
git branch

# Atualizar repositório
git pull origin main
```

### 2. Executar o Agente

```bash
# Resolver a issue
aidev solve-issue https://github.com/paulosalvatore/landing-page-demo/issues/1

# O agente vai:
# 1. Buscar detalhes da issue
# 2. Analisar e criar plano
# 3. Criar branch: issue-1
# 4. Implementar as mudanças
# 5. Fazer commit
# 6. Fazer push
# 7. Criar Pull Request
```

### 3. Revisar o Resultado

```bash
# Ver o que foi criado
ls -la

# Ver mudanças
git status
git log --oneline -5

# Ver a branch criada
git branch
```

### 4. Testar Localmente (Opcional)

```bash
# Se for HTML/CSS/JS, pode usar Live Server
# Ou simplesmente abrir o arquivo no browser do Codespaces

# Para Node.js
npm install
npm start

# Para Python
python -m http.server 8000
```

## 🐛 Troubleshooting

### Erro: "GitHub token not configured"
```bash
# Verificar se .env existe
cat /workspaces/autonomous-ai-dev/.env

# Verificar se token está correto
echo $GITHUB__TOKEN
```

### Erro: "Not a git repository"
```bash
# Inicializar git se necessário
cd /workspaces/landing-page-demo
git init
git remote add origin https://github.com/paulosalvatore/landing-page-demo.git
git pull origin main
```

### Erro: "Permission denied"
```bash
# Verificar permissões do token
# Vai em: https://github.com/settings/tokens
# E revalida as permissões: repo, workflow
```

### Erro: "Failed to push"
```bash
# Configurar credenciais
git config --global credential.helper store

# Ou usar token no URL
git remote set-url origin https://TOKEN@github.com/owner/repo.git
```

## 💡 Dicas

1. **Use o Codespaces Secrets**: Configure as chaves como secrets do Codespaces para não precisar editar `.env` toda vez
   - Vá em: Repository Settings → Codespaces → Secrets
   - Adicione: `OPENAI_API_KEY`, `GITHUB__TOKEN`

2. **Logs**: Os logs ficam em `/workspaces/autonomous-ai-dev/data/logs/`

3. **Backups**: Backups automáticos em `/workspaces/autonomous-ai-dev/data/backups/`

4. **Modo Verbose**: Use `-v` para ver mais detalhes:
   ```bash
   aidev -v solve-issue URL
   ```

5. **Dry Run**: Use `--no-pr` para testar sem criar PR:
   ```bash
   aidev solve-issue URL --no-pr
   ```

## 🎓 Exemplo Completo

```bash
# 1. Setup (primeira vez)
cd /workspaces
git clone https://github.com/paulosalvatore/autonomous-ai-dev.git
cd autonomous-ai-dev
python -m venv venv
source venv/bin/activate
pip install -e .
pip install PyGithub

# 2. Configurar
cp .env.example .env
nano .env  # Adicionar suas chaves

# 3. Configurar Git
git config --global user.name "Paulo Salvatore"
git config --global user.email "paulo@example.com"

# 4. Navegar para o projeto
cd /workspaces/landing-page-demo

# 5. Resolver issue
/workspaces/autonomous-ai-dev/venv/bin/aidev solve-issue https://github.com/paulosalvatore/landing-page-demo/issues/1

# 6. Aguardar o resultado
# O agente vai criar automaticamente:
# - Nova branch
# - Arquivos necessários
# - Commit
# - Push
# - Pull Request

# 7. Verificar PR no GitHub
# Abra: https://github.com/paulosalvatore/landing-page-demo/pulls
```

## 🚀 Próximos Passos

Depois que o PR for criado:
1. Revise o código no GitHub
2. Teste localmente se necessário
3. Faça merge do PR
4. A issue será fechada automaticamente!

---

**Pronto para começar? Execute o setup e resolva sua primeira issue! 🎉**

