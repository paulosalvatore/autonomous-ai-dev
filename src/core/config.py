"""Configuração central do sistema."""

from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class LLMConfig(BaseSettings):
    """Configuração dos modelos de linguagem."""

    model_config = SettingsConfigDict(
        env_prefix="LLM__",
        extra="ignore",
    )

    openai_api_key: Optional[str] = Field(None, description="Chave API da OpenAI")
    anthropic_api_key: Optional[str] = Field(None, description="Chave API da Anthropic")
    default_provider: str = Field("openai", description="Provider padrão (openai/anthropic)")
    default_model: str = Field("gpt-4", description="Modelo padrão")
    temperature: float = Field(0.7, description="Temperatura para geração")
    max_tokens: int = Field(4000, description="Número máximo de tokens")
    timeout: int = Field(60, description="Timeout em segundos")


class GitHubConfig(BaseSettings):
    """Configuração do GitHub."""

    model_config = SettingsConfigDict(
        env_prefix="GITHUB__",
        extra="ignore",
    )

    token: Optional[str] = Field(None, description="GitHub Personal Access Token")
    default_branch: str = Field("main", description="Branch padrão")
    auto_pr: bool = Field(True, description="Criar PR automaticamente")


class ExecutorConfig(BaseSettings):
    """Configuração do executor de comandos."""

    model_config = SettingsConfigDict(
        env_prefix="EXECUTOR__",
        extra="ignore",
    )

    allowed_commands: list[str] = Field(
        default_factory=lambda: [
            "git", "python", "pip", "npm", "node", "pytest",
            "black", "ruff", "mypy", "ls", "cat", "echo"
        ],
        description="Comandos permitidos"
    )
    blocked_commands: list[str] = Field(
        default_factory=lambda: ["rm", "rmdir", "del", "format", "shutdown"],
        description="Comandos bloqueados"
    )
    timeout: int = Field(300, description="Timeout padrão em segundos")
    max_output_size: int = Field(1_000_000, description="Tamanho máximo de output")


class SystemConfig(BaseSettings):
    """Configuração geral do sistema."""

    model_config = SettingsConfigDict(
        env_prefix="SYSTEM__",
        extra="ignore",
    )

    project_root: Path = Field(default_factory=lambda: Path.cwd())
    data_dir: Path = Field(default_factory=lambda: Path("data"))
    cache_dir: Path = Field(default_factory=lambda: Path("data/cache"))
    logs_dir: Path = Field(default_factory=lambda: Path("data/logs"))
    backups_dir: Path = Field(default_factory=lambda: Path("data/backups"))

    enable_backups: bool = Field(True, description="Ativar backups automáticos")
    enable_git_integration: bool = Field(True, description="Ativar integração com Git")
    max_retries: int = Field(3, description="Número máximo de tentativas")
    verbose: bool = Field(False, description="Modo verbose")


class Config(BaseSettings):
    """Configuração principal do sistema."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        case_sensitive=False,
        extra="allow",  # Permite campos extras para compatibilidade
    )

    # Campos para aceitar as API keys diretamente
    openai_api_key: Optional[str] = Field(None, description="Chave API da OpenAI")
    anthropic_api_key: Optional[str] = Field(None, description="Chave API da Anthropic")

    llm: LLMConfig = Field(default_factory=LLMConfig)
    github: GitHubConfig = Field(default_factory=GitHubConfig)
    executor: ExecutorConfig = Field(default_factory=ExecutorConfig)
    system: SystemConfig = Field(default_factory=SystemConfig)

    def __init__(self, **kwargs):
        """Inicializa e cria diretórios necessários."""
        super().__init__(**kwargs)

        # Propaga as API keys para LLMConfig se fornecidas
        if self.openai_api_key and not self.llm.openai_api_key:
            self.llm.openai_api_key = self.openai_api_key
        if self.anthropic_api_key and not self.llm.anthropic_api_key:
            self.llm.anthropic_api_key = self.anthropic_api_key

        self._ensure_directories()

    def _ensure_directories(self) -> None:
        """Garante que os diretórios necessários existem."""
        for dir_path in [
            self.system.data_dir,
            self.system.cache_dir,
            self.system.logs_dir,
            self.system.backups_dir,
        ]:
            full_path = self.system.project_root / dir_path
            full_path.mkdir(parents=True, exist_ok=True)


# Instância global de configuração
_config: Optional[Config] = None


def get_config() -> Config:
    """Retorna a instância global de configuração."""
    global _config
    if _config is None:
        _config = Config()
    return _config


def set_config(config: Config) -> None:
    """Define a instância global de configuração."""
    global _config
    _config = config
