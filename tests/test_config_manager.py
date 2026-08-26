# ─────────────────────────────────────────────
# hey-gemma / tests/test_config_manager.py
# ConfigManager sınıfı testleri
# ─────────────────────────────────────────────

import json
from pathlib import Path
from utils.config_manager import ConfigManager

def test_get_apps(config_manager):
    apps = config_manager.get_apps()
    assert isinstance(apps, dict)
    assert "chrome" in apps

def test_save_and_reload_apps(temp_config_dir):
    manager = ConfigManager(temp_config_dir)
    apps = manager.get_apps()
    apps["yeni_app"] = "/yol/app"
    
    manager.save_apps(apps)
    
    new_manager = ConfigManager(temp_config_dir)
    new_apps = new_manager.get_apps()
    assert "yeni_app" in new_apps
    assert new_apps["yeni_app"] == "/yol/app"

def test_broken_json(temp_config_dir):
    with open(temp_config_dir / "apps.json", "w") as f:
        f.write("{broken json:")
        
    manager = ConfigManager(temp_config_dir)
    apps = manager.get_apps()
    assert isinstance(apps, dict)

def test_reload(temp_config_dir, config_manager):
    assert "test_reload_app" not in config_manager.get_apps()
    
    apps = config_manager.get_apps()
    apps["test_reload_app"] = "/test"
    with open(temp_config_dir / "apps.json", "w") as f:
        json.dump(apps, f)
        
    config_manager.reload()
    assert "test_reload_app" in config_manager.get_apps()
