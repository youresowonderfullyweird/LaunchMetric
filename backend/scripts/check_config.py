"""Check local configuration without printing credentials or making paid requests."""
from app.config import get_settings
from app.ai.provider import get_provider, GeminiProvider

def main():
    settings = get_settings()
    gemini = isinstance(get_provider(), GeminiProvider)
    tavily = bool(settings.tavily_api_key.get_secret_value().strip())
    print('Gemini:', 'configured' if gemini else 'missing')
    print('Tavily:', 'configured' if tavily else 'missing')
    print('Model:', settings.gemini_model)
    print('Mode:', 'live research configured (credentials not verified)' if gemini and tavily else 'fallback / incomplete research configuration')
    return 0 if gemini and tavily else 1

if __name__ == '__main__':
    raise SystemExit(main())
