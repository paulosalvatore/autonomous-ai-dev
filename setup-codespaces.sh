#!/bin/bash

echo "🚀 Configurando Autonomous AI Developer no GitHub Codespaces..."
echo ""

# Detectar se está no Codespaces
if [ -d "/workspaces" ]; then
    WORKSPACE_DIR="/workspaces"
    echo "✓ GitHub Codespaces detectado"
else
    WORKSPACE_DIR="$HOME"
    echo "⚠ Não está no Codespaces, usando $HOME"
fi

# Navegar para workspace
cd "$WORKSPACE_DIR"

# Clonar se ainda não existe
if [ ! -d "autonomous-ai-dev" ]; then
    echo "📥 Clonando repositório..."
    git clone https://github.com/paulosalvatore/autonomous-ai-dev.git
else
    echo "✓ Repositório já existe"
fi

cd autonomous-ai-dev

# Criar venv se não existe
if [ ! -d "venv" ]; then
    echo "🐍 Criando ambiente virtual..."
    python -m venv venv
else
    echo "✓ Ambiente virtual já existe"
fi

# Ativar venv
source venv/bin/activate

# Instalar dependências
echo "📦 Instalando dependências..."
pip install -e . -q
pip install PyGithub -q

# Criar .env se não existe
if [ ! -f ".env" ]; then
    echo "📝 Criando arquivo .env..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANTE: Configure suas chaves de API!"
    echo "   Edite: $WORKSPACE_DIR/autonomous-ai-dev/.env"
    echo ""
fi

# Criar alias no bashrc se não existe
if ! grep -q "alias aidev=" ~/.bashrc; then
    echo "🔗 Criando alias 'aidev'..."
    echo "" >> ~/.bashrc
    echo "# Autonomous AI Developer" >> ~/.bashrc
    echo "alias aidev=\"$WORKSPACE_DIR/autonomous-ai-dev/venv/bin/aidev\"" >> ~/.bashrc
fi

# Configurar git se ainda não configurado
if [ -z "$(git config --global user.name)" ]; then
    echo ""
    echo "⚙️  Configure o Git:"
    read -p "Seu nome: " git_name
    read -p "Seu email: " git_email
    git config --global user.name "$git_name"
    git config --global user.email "$git_email"
    echo "✓ Git configurado"
fi

echo ""
echo "✅ Setup completo!"
echo ""
echo "📋 Próximos passos:"
echo "   1. Configure suas chaves de API:"
echo "      nano $WORKSPACE_DIR/autonomous-ai-dev/.env"
echo ""
echo "   2. Recarregue o bashrc:"
echo "      source ~/.bashrc"
echo ""
echo "   3. Navegue para seu projeto:"
echo "      cd /workspaces/seu-repositorio"
echo ""
echo "   4. Resolva uma issue:"
echo "      aidev solve-issue https://github.com/owner/repo/issues/NUMBER"
echo ""
echo "💡 Veja o guia completo em: docs/CODESPACES_GUIDE.md"

