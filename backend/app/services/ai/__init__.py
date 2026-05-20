from app.config import get_settings
from app.services.ai.base import AIProvider


def get_ai_provider() -> AIProvider:
    settings = get_settings()
    if settings.ai_provider == "openai":
        from app.services.ai.openai_provider import OpenAIProvider
        return OpenAIProvider(api_key=settings.openai_api_key)
    from app.services.ai.ollama_provider import OllamaProvider
    return OllamaProvider(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        text_model=settings.ollama_text_model,
    )
