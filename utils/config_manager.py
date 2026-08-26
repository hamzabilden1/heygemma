# ─────────────────────────────────────────────
# hey-gemma / utils/config_manager.py
# JSON tabanlı konfigürasyon dosyalarının okunması ve yazılması
# ─────────────────────────────────────────────

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class ConfigManager:
    """
    Config dosyalarını (settings, apps, sites, commands) okuyan ve cache'leyen,
    gerekirse kaydeden yönetici sınıf.
    """
    def __init__(self, config_dir: Path):
        self.config_dir = config_dir
        self._cache: dict[str, dict] = {}

    def _load_json(self, filename: str) -> dict:
        if filename in self._cache:
            return self._cache[filename]
        
        filepath = self.config_dir / filename
        if not filepath.exists():
            logger.error(f"Config file not found: {filepath}")
            return {}
            
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                self._cache[filename] = data
                return data
        except json.JSONDecodeError as e:
            logger.error(f"Config file is corrupted or invalid JSON: {filepath} - {e}")
            return {}
        except Exception as e:
            logger.error(f"Error reading config file {filepath}: {e}")
            return {}

    def _save_json(self, filename: str, data: dict) -> None:
        filepath = self.config_dir / filename
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            self._cache[filename] = data
            logger.info(f"Saved config file: {filename}")
        except Exception as e:
            logger.error(f"Error saving config file {filepath}: {e}")

    def get_settings(self) -> dict:
        """settings.json okur ve döndürür."""
        return self._load_json("settings.json")

    def get_apps(self) -> dict[str, str]:
        """apps.json okur ve döndürür."""
        return self._load_json("apps.json")

    def get_sites(self) -> dict[str, str]:
        """sites.json okur ve döndürür."""
        return self._load_json("sites.json")

    def get_commands(self) -> dict:
        """commands.json okur ve döndürür."""
        return self._load_json("commands.json")

    def save_apps(self, apps: dict[str, str]) -> None:
        """apps.json dosyasına yazar ve cache'i günceller."""
        self._save_json("apps.json", apps)

    def save_commands(self, commands: dict) -> None:
        """commands.json dosyasına yazar ve cache'i günceller."""
        self._save_json("commands.json", commands)

    def reload(self) -> None:
        """Tüm cache'leri temizler, sonraki çağrılarda diskten tekrar okunur."""
        self._cache.clear()
        logger.info("Config cache reloaded.")
