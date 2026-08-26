# ─────────────────────────────────────────────
# hey-gemma / tests/test_rule_engine.py
# Kural motoru (Regex/Fuzzy) testleri
# ─────────────────────────────────────────────

import pytest
from core.nlu.rule_engine import RuleEngine
from core.nlu.intent_models import IntentType

@pytest.fixture
def engine(config_manager):
    return RuleEngine(config_manager)

def test_open_app_chrome(engine):
    intent = engine.match("Chrome'u aç")
    assert intent.type == IntentType.OPEN_APP
    assert "chrome" in intent.slots.get("apps", [])
    assert intent.confidence >= 0.8

def test_open_app_multiple(engine):
    intent = engine.match("Terminal ve Dosya Yöneticisi'ni aç")
    assert intent.type == IntentType.OPEN_APP
    apps = intent.slots.get("apps", [])
    assert "terminal" in apps
    assert "dosya yöneticisi" in apps

def test_open_app_english(engine):
    intent = engine.match("open chrome")
    assert intent.type == IntentType.OPEN_APP
    assert "chrome" in intent.slots.get("apps", [])

def test_open_app_vscode(engine):
    intent = engine.match("VS Code'u aç")
    assert intent.type == IntentType.OPEN_APP
    apps = intent.slots.get("apps", [])
    assert "vs code" in apps or "code" in apps

def test_web_search_google(engine):
    intent = engine.match("Google'dan python aramasını yap")
    assert intent.type == IntentType.WEB_SEARCH
    assert intent.slots.get("site") == "google"
    assert intent.slots.get("query") == "python"

def test_web_search_youtube(engine):
    intent = engine.match("YouTube'dan lofi aramasını yap")
    assert intent.type == IntentType.WEB_SEARCH
    assert intent.slots.get("site") == "youtube"
    assert intent.slots.get("query") == "lofi"

def test_web_search_english(engine):
    intent = engine.match("search python on google")
    assert intent.type == IntentType.WEB_SEARCH
    assert intent.slots.get("query") == "python"
    assert intent.slots.get("site") == "google"

def test_system_volume_mute(engine):
    intent = engine.match("sesi kapat")
    assert intent.type == IntentType.SYSTEM_VOLUME
    assert intent.slots.get("action") == "mute"

def test_system_volume_unmute(engine):
    intent = engine.match("sesi aç")
    assert intent.type == IntentType.SYSTEM_VOLUME
    assert intent.slots.get("action") == "unmute"

def test_system_volume_up(engine):
    intent = engine.match("sesi artır")
    assert intent.type == IntentType.SYSTEM_VOLUME
    assert intent.slots.get("action") == "up"

def test_system_volume_up_english(engine):
    intent = engine.match("volume up")
    assert intent.type == IntentType.SYSTEM_VOLUME
    assert intent.slots.get("action") == "up"

def test_open_folder_downloads(engine):
    intent = engine.match("İndirilenler klasörünü aç")
    assert intent.type == IntentType.OPEN_FOLDER
    folder = intent.slots.get("folder", "").lower()
    path = intent.slots.get("path", "").lower()
    assert "indirilenler" in folder or "indirilenler" in path

def test_open_folder_documents(engine):
    intent = engine.match("Belgeler klasörünü aç")
    assert intent.type == IntentType.OPEN_FOLDER
    folder = intent.slots.get("folder", "").lower()
    path = intent.slots.get("path", "").lower()
    assert "belgeler" in folder or "belgeler" in path

def test_unknown(engine):
    intent = engine.match("xyzabc gibberish")
    assert intent.type == IntentType.UNKNOWN
    assert intent.confidence < 0.40
