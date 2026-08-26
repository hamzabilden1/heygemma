# ─────────────────────────────────────────────
# hey-gemma / core/executor/app_manager.py
# Uygulama açma/kapatma işlemlerini yönetir
# ─────────────────────────────────────────────

import os
import shutil
import subprocess
import logging
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from rapidfuzz import process, fuzz

from core.nlu.intent_models import Intent, ExecutorResult, IntentType
from core.executor.base import ExecutorBase
from utils.config_manager import ConfigManager

logger = logging.getLogger(__name__)

class AppManager(ExecutorBase):
    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        
    def find_app(self, name: str) -> str | None:
        """Uygulama yolunu bulmaya çalışır."""
        # 1. apps.json kontrolü
        apps = self.config.get_apps()
        if apps:
            choices = list(apps.keys())
            result = process.extractOne(name, choices, scorer=fuzz.token_sort_ratio)
            if result:
                best_match, score, _ = result
                if score >= 80:
                    return apps[best_match]
                    
        # 2. shutil.which ile sistem path'inde ara
        sys_path = shutil.which(name)
        if sys_path:
            return sys_path
            
        # 3. Belirli dizinlerde ara
        search_dirs = ["/usr/bin", "/usr/local/bin", "/opt", str(Path.home() / ".local/bin")]
        for d in search_dirs:
            p = Path(d) / name
            if p.exists() and os.access(p, os.X_OK):
                return str(p)
                
        # Bulunamadı
        return None

    def open_app(self, app_name: str) -> ExecutorResult:
        """Tek bir uygulama açar."""
        path = self.find_app(app_name)
        if not path:
            return ExecutorResult(
                success=False,
                message=f"✗ '{app_name}' bulunamadı",
                error=f"App executable not found: {app_name}",
                intent=None
            )
            
        try:
            # Arka planda çalışması için Popen kullanıyoruz
            subprocess.Popen([path], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return ExecutorResult(
                success=True,
                message=f"✓ {app_name} açıldı",
                error=None,
                intent=None
            )
        except Exception as e:
            logger.error(f"Error opening app {app_name} via {path}: {e}")
            return ExecutorResult(
                success=False,
                message=f"✗ {app_name} başlatılamadı",
                error=str(e),
                intent=None
            )

    def open_multiple(self, app_names: list[str]) -> ExecutorResult:
        """Birden fazla uygulamayı eş zamanlı açar."""
        if not app_names:
            return ExecutorResult(success=False, message="Açılacak uygulama belirtilmedi", error=None, intent=None)
            
        successes = []
        failures = []
        
        with ThreadPoolExecutor(max_workers=len(app_names)) as executor:
            future_to_app = {executor.submit(self.open_app, name): name for name in app_names}
            for future in as_completed(future_to_app):
                app_name = future_to_app[future]
                res = future.result()
                if res.success:
                    successes.append(app_name)
                else:
                    failures.append(app_name)
                    
        if not failures:
            msg = f"✓ {', '.join(successes)} açıldı"
            success = True
        elif not successes:
            msg = f"✗ Hiçbir uygulama açılamadı ({', '.join(failures)})"
            success = False
        else:
            msg = f"✓ {', '.join(successes)} açıldı, fakat ✗ {', '.join(failures)} bulunamadı"
            success = True
            
        return ExecutorResult(success=success, message=msg, error=None, intent=None)

    def close_app(self, app_name: str) -> ExecutorResult:
        """pkill ile uygulama kapatır."""
        success, output = self._run_command(["pkill", "-f", app_name])
        if success:
            return ExecutorResult(success=True, message=f"✓ {app_name} kapatıldı", error=None, intent=None)
        else:
            return ExecutorResult(
                success=False,
                message=f"✗ {app_name} kapatılamadı",
                error=output,
                intent=None
            )

    def execute(self, intent: Intent) -> ExecutorResult:
        result = None
        if intent.type == IntentType.OPEN_APP:
            apps = intent.slots.get("apps", [])
            result = self.open_multiple(apps)
        elif intent.type == IntentType.CLOSE_APP:
            apps = intent.slots.get("apps", [])
            if apps:
                result = self.close_app(apps[0])
            else:
                result = ExecutorResult(success=False, message="Kapatılacak uygulama yok", error=None, intent=intent)
        else:
            result = ExecutorResult(success=False, message="Geçersiz intent tipi", error=None, intent=intent)
            
        if result:
            result.intent = intent
        return result
