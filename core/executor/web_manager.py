# ─────────────────────────────────────────────
# hey-gemma / core/executor/web_manager.py
# URL ve arama komutlarını çalıştırır
# ─────────────────────────────────────────────

import shutil
import subprocess
import logging
from rapidfuzz import process, fuzz

from core.nlu.intent_models import Intent, ExecutorResult, IntentType
from core.executor.base import ExecutorBase
from utils.config_manager import ConfigManager
from utils.helpers import url_encode

logger = logging.getLogger(__name__)

class WebManager(ExecutorBase):
    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        
        settings = self.config.get_settings().get("browser", {})
        self.default_browser = settings.get("default", "google-chrome")
        self.fallback_browser = settings.get("fallback", "xdg-open")
        
    def _get_browser(self) -> str:
        if shutil.which(self.default_browser):
            return self.default_browser
        return self.fallback_browser

    def open_url(self, url: str) -> ExecutorResult:
        browser = self._get_browser()
        try:
            subprocess.Popen([browser, url], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return ExecutorResult(
                success=True,
                message="✓ Tarayıcıda açıldı",
                error=None,
                intent=None
            )
        except Exception as e:
            logger.error(f"Error opening URL {url}: {e}")
            return ExecutorResult(
                success=False,
                message="✗ Tarayıcı başlatılamadı",
                error=str(e),
                intent=None
            )

    def search(self, site: str, query: str) -> ExecutorResult:
        sites = self.config.get_sites()
        
        # Site adını fuzzy ara
        template = None
        if sites:
            choices = list(sites.keys())
            result = process.extractOne(site, choices, scorer=fuzz.token_sort_ratio)
            if result:
                best_match, score, _ = result
                if score >= 80:
                    template = sites[best_match]
                    
        # Site bulunamazsa google fallback
        if not template:
            logger.warning(f"Site '{site}' not found in sites.json. Falling back to google.")
            template = sites.get("google", "https://www.google.com/search?q={query}")
            
        url = template.format(query=url_encode(query))
        return self.open_url(url)

    def execute(self, intent: Intent) -> ExecutorResult:
        result = None
        if intent.type == IntentType.WEB_SEARCH:
            site = intent.slots.get("site", "google")
            query = intent.slots.get("query", "")
            if query:
                result = self.search(site, query)
            else:
                result = ExecutorResult(success=False, message="Arama terimi bulunamadı", error=None, intent=intent)
        elif intent.type == IntentType.OPEN_URL:
            url = intent.slots.get("url", "")
            if url:
                result = self.open_url(url)
            else:
                result = ExecutorResult(success=False, message="URL bulunamadı", error=None, intent=intent)
        else:
            result = ExecutorResult(success=False, message="Geçersiz intent tipi", error=None, intent=intent)
            
        if result:
            result.intent = intent
        return result
