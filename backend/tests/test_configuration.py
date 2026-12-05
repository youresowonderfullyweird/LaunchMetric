from pathlib import Path
from app.config import Settings
from app.ai import provider
from pydantic import SecretStr

def test_template_matches_settings():
    path = Path(__file__).resolve().parents[1] / '.env.example'
    keys = {line.split('=', 1)[0] for line in path.read_text().splitlines() if '=' in line and not line.startswith('#')}
    assert keys == {name.upper() for name in Settings.model_fields}
    assert 'GEMINI_API_KEY=\n' in path.read_text()
    assert 'TAVILY_API_KEY=\n' in path.read_text()

def test_provider_selection(monkeypatch):
    settings = Settings(_env_file=None, gemini_api_key=SecretStr(' test '))
    monkeypatch.setattr(provider, 'get_settings', lambda: settings)
    assert isinstance(provider.get_provider(), provider.GeminiProvider)
    assert provider.get_provider().key == 'test'
    settings.gemini_api_key = SecretStr('   ')
    assert provider.get_provider() is None
