# 🤖 Como Resolver a Issue #1 no GitHub Codespaces

## Resumo Rápido

O sistema agora está **totalmente funcional** para resolver issues do GitHub automaticamente e criar Pull Requests!

## 🚀 Setup no Codespaces (5 minutos)

### 1. Abra o Codespace
```
https://upgraded-chainsaw-6x7jj7g4w6crjrq.github.dev/
```

### 2. Clone e Configure o Agente (Terminal do Codespaces)

```bash
# Baixar e executar setup automático
cd /workspaces
git clone https://github.com/paulosalvatore/autonomous-ai-dev.git
cd autonomous-ai-dev
./setup-codespaces.sh
```

### 3. Configure as Chaves de API

```bash
nano .env
```

Adicione:
```env
OPENAI_API_KEY=sk-proj-...
GITHUB__TOKEN=ghp_...
```

**Como obter o GitHub Token:**
- Vá em: https://github.com/settings/tokens
- "Generate new token (classic)"
- Selecione: `repo`, `workflow`, `write:packages`
- Copie o token

### 4. Ative o Alias

```bash
source ~/.bashrc
```

## ✨ Resolver a Issue #1

```bash
# Navegue para o repositório do projeto
cd /workspaces/landing-page-demo

# Execute o agente
aidev solve-issue https://github.com/paulosalvatore/landing-page-demo/issues/1
```

## 🎯 O que o Agente Vai Fazer

1. **Buscar a Issue** - Lê o título, descrição e detalhes
2. **Analisar com LLM** - Usa GPT-4/Claude para entender o que precisa ser feito
3. **Criar Plano** - Gera um plano detalhado de implementação
4. **Criar Branch** - `issue-1` automaticamente
5. **Implementar** - Cria todos os arquivos necessários (HTML, CSS, JS)
6. **Commit & Push** - Faz commit com mensagem apropriada
7. **Criar PR** - Abre Pull Request automaticamente
8. **Comentar na Issue** - Adiciona link do PR na issue

## 📋 Comandos Disponíveis

### Resolver Issue com PR Automático
```bash
aidev solve-issue https://github.com/owner/repo/issues/NUMBER
```

### Resolver Issue SEM criar PR (para testar)
```bash
aidev solve-issue URL --no-pr
```

### Usar Modelo Específico
```bash
aidev solve-issue URL --provider anthropic --model claude-3-5-sonnet-20241022
```

### Ver Informações do Sistema
```bash
aidev info
```

### Modo Verbose (debug)
```bash
aidev -v solve-issue URL
```

## 🔍 Estrutura Criada

O agente vai criar automaticamente:

```
landing-page-demo/
├── index.html          # Landing page principal
├── styles.css          # Estilos CSS
├── script.js           # JavaScript (se necessário)
└── assets/             # Imagens/recursos (se necessário)
```

## 📊 Fluxo Completo

```mermaid
graph TD
    A[Issue no GitHub] --> B[aidev solve-issue]
    B --> C[LLM Analisa Issue]
    C --> D[Cria Plano Detalhado]
    D --> E[Cria Branch issue-1]
    E --> F[Gera Código HTML/CSS/JS]
    F --> G[Commit & Push]
    G --> H[Cria Pull Request]
    H --> I[Comenta na Issue]
    I --> J[Pronto para Review!]
```

## 🛠️ Troubleshooting

### "GitHub token not configured"
```bash
# Verificar se .env está correto
cat /workspaces/autonomous-ai-dev/.env

# Editar se necessário
nano /workspaces/autonomous-ai-dev/.env
```

### "Not a git repository"
```bash
cd /workspaces/landing-page-demo
git init
git remote add origin https://github.com/paulosalvatore/landing-page-demo.git
git fetch
git checkout -b main origin/main
```

### "Permission denied"
- Verifique se o GitHub token tem permissões corretas
- Vá em https://github.com/settings/tokens e revise

### "Failed to push"
```bash
# Configurar Git
git config --global user.name "Seu Nome"
git config --global user.email "seu@email.com"
```

## 💡 Exemplo Real

```bash
# 1. Setup (primeira vez)
cd /workspaces
git clone https://github.com/paulosalvatore/autonomous-ai-dev.git
cd autonomous-ai-dev
./setup-codespaces.sh

# 2. Configurar .env com suas chaves
nano .env

# 3. Ativar alias
source ~/.bashrc

# 4. Ir para o projeto
cd /workspaces/landing-page-demo

# 5. Resolver a issue!
aidev solve-issue https://github.com/paulosalvatore/landing-page-demo/issues/1

# 6. Aguardar (~2-5 minutos)
# O agente vai:
# ✓ Analisar a issue
# ✓ Criar plano
# ✓ Gerar código
# ✓ Criar branch
# ✓ Fazer commit
# ✓ Fazer push
# ✓ Criar PR
# ✓ Comentar na issue

# 7. Verificar resultado
# Veja o PR em: https://github.com/paulosalvatore/landing-page-demo/pulls
```

## 🎨 O que Será Criado para a Issue #1

Baseado na issue de criar uma landing page, o agente vai gerar:

**index.html** - Estrutura HTML5 completa com:
- Hero section
- Features section
- Call-to-action
- Footer
- Meta tags SEO

**styles.css** - Estilos modernos com:
- Design responsivo
- Cores e tipografia
- Animações suaves
- Mobile-first approach

**script.js** (se necessário) - Interatividade:
- Smooth scroll
- Menu mobile
- Validação de formulários

## 🎯 Depois do PR

1. **Review o código** no GitHub
2. **Teste localmente** se quiser (opcional)
3. **Aprove e faça merge**
4. **Issue será fechada automaticamente**

## 📚 Documentação Completa

- [Guia do Codespaces](docs/CODESPACES_GUIDE.md)
- [Guia de Início Rápido](docs/QUICKSTART.md)
- [Plano Completo](planning/PLANO-COMPLETO.md)
- [Progresso](planning/PROGRESSO.md)

## 🚀 Pronto!

Agora você tem um agente de IA totalmente autônomo que pode:
- ✅ Ler issues do GitHub
- ✅ Analisar e planejar implementação
- ✅ Gerar código HTML/CSS/JS
- ✅ Fazer commits e push
- ✅ Criar Pull Requests
- ✅ Comentar nas issues

**Basta executar um comando e deixar a IA trabalhar!** 🎉

