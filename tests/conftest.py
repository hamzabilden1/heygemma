# ─────────────────────────────────────────────
# hey-gemma / tests/conftest.py
# pytest fixture'ları
# ─────────────────────────────────────────────

import json
import pytest
from pathlib import Path
from utils.config_manager import ConfigManager
from core.nlu.intent_models import Intent, IntentType

@pytest.fixture
def temp_config_dir(tmp_path):
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    
    # apps.json
    apps = {"chrome": "/usr/bin/google-chrome", "terminal": "/usr/bin/gnome-terminal"}
    with open(config_dir / "apps.json", "w", encoding="utf-8") as f:
        json.dump(apps, f)
        
    # sites.json
    sites = {"youtube": "https://www.youtube.com/results?search_query={query}", "google": "https://www.google.com/search?q={query}"}
    with open(config_dir / "sites.json", "w", encoding="utf-8") as f:
        json.dump(sites, f)
        
    # commands.json
    commands = {}
    with open(config_dir / "commands.json", "w", encoding="utf-8") as f:
        json.dump(commands, f)
        
    # settings.json
    settings = {"browser": {"default": "test-browser", "fallback": "xdg-open"}}
    with open(config_dir / "settings.json", "w", encoding="utf-8") as f:
        json.dump(settings, f)
        
    return config_dir

@pytest.fixture
def config_manager(temp_config_dir):
    return ConfigManager(temp_config_dir)

@pytest.fixture
def sample_intent():
    return Intent(
        type=IntentType.OPEN_APP,
        slots={"apps": ["chrome"]},
        confidence=0.9,
        engine="rule_engine"
    )
