"""Gerenciador de LLMs usando LangChain."""

from typing import Optional, List, Dict, Any

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from src.core.config import get_config
from src.core.logger import LoggerMixin


class LLMManager(LoggerMixin):
    """Gerenciador de LLMs usando LangChain."""

    def __init__(self):
        """Inicializa o gerenciador."""
        self.config = get_config()
        self._llm_cache: Dict[str, Any] = {}

    def get_llm(self, provider: Optional[str] = None, model: Optional[str] = None):
        """
        Retorna uma instância de LLM configurada.

        Args:
            provider: Provider (openai/anthropic) ou None para usar padrão
            model: Modelo específico ou None para usar padrão

        Returns:
            Instância de LLM do LangChain
        """
        provider = provider or self.config.llm.default_provider
        model = model or self.config.llm.default_model

        cache_key = f"{provider}:{model}"

        if cache_key in self._llm_cache:
            return self._llm_cache[cache_key]

        if provider == "openai":
            if not self.config.llm.openai_api_key:
                raise ValueError("OpenAI API key not configured")

            llm = ChatOpenAI(
                api_key=self.config.llm.openai_api_key,
                model=model,
                temperature=self.config.llm.temperature,
                max_tokens=self.config.llm.max_tokens,
                timeout=self.config.llm.timeout,
            )

        elif provider == "anthropic":
            if not self.config.llm.anthropic_api_key:
                raise ValueError("Anthropic API key not configured")

            llm = ChatAnthropic(
                api_key=self.config.llm.anthropic_api_key,
                model=model,
                temperature=self.config.llm.temperature,
                max_tokens=self.config.llm.max_tokens,
                timeout=self.config.llm.timeout,
            )

        else:
            raise ValueError(f"Unknown provider: {provider}")

        self._llm_cache[cache_key] = llm
        self.logger.info("LLM instance created", provider=provider, model=model)

        return llm

    async def generate(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        provider: Optional[str] = None,
        model: Optional[str] = None,
    ) -> str:
        """
        Gera uma resposta usando o LLM.

        Args:
            prompt: Prompt do usuário
            system_message: Mensagem de sistema (opcional)
            provider: Provider a usar
            model: Modelo a usar

        Returns:
            Resposta gerada
        """
        llm = self.get_llm(provider, model)

        messages = []
        if system_message:
            messages.append(SystemMessage(content=system_message))
        messages.append(HumanMessage(content=prompt))

        self.logger.info("Generating response", provider=provider or "default", model=model or "default")

        response = await llm.ainvoke(messages)

        self.logger.info("Response generated", length=len(response.content))

        return response.content

    async def generate_stream(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        provider: Optional[str] = None,
        model: Optional[str] = None,
    ):
        """
        Gera uma resposta em streaming.

        Args:
            prompt: Prompt do usuário
            system_message: Mensagem de sistema (opcional)
            provider: Provider a usar
            model: Modelo a usar

        Yields:
            Chunks da resposta
        """
        llm = self.get_llm(provider, model)

        messages = []
        if system_message:
            messages.append(SystemMessage(content=system_message))
        messages.append(HumanMessage(content=prompt))

        self.logger.info("Generating streaming response", provider=provider or "default")

        async for chunk in llm.astream(messages):
            if hasattr(chunk, 'content'):
                yield chunk.content

    def create_chain(self, template: str, provider: Optional[str] = None, model: Optional[str] = None):
        """
        Cria uma chain do LangChain com um template.

        Args:
            template: Template do prompt
            provider: Provider a usar
            model: Modelo a usar

        Returns:
            Chain configurada
        """
        llm = self.get_llm(provider, model)
        prompt = ChatPromptTemplate.from_template(template)

        chain = prompt | llm

        return chain


# Instância global
_llm_manager: Optional[LLMManager] = None


def get_llm_manager() -> LLMManager:
    """Retorna a instância global do gerenciador."""
    global _llm_manager
    if _llm_manager is None:
        _llm_manager = LLMManager()
    return _llm_manager
