# ─────────────────────────────────────────────
# hey-gemma / core/executor/file_manager.py
# Dosya ve klasör işlemlerini yönetir
# ─────────────────────────────────────────────

import subprocess
import logging
from pathlib import Path

from core.nlu.intent_models import Intent, ExecutorResult, IntentType
from core.executor.base import ExecutorBase

logger = logging.getLogger(__name__)

class FileManager(ExecutorBase):
    
    ALIAS_MAP = {
        "indirilenler": "~/Downloads",
        "belgeler": "~/Documents",
        "masaüstü": "~/Desktop",
        "resimler": "~/Pictures",
        "müzik": "~/Music",
        "downloads": "~/Downloads",
        "documents": "~/Documents",
        "desktop": "~/Desktop"
    }

    def open_path(self, path_str: str) -> ExecutorResult:
        path_lower = path_str.lower()
        
        # Alias çözümleme
        if path_lower in self.ALIAS_MAP:
            target_str = self.ALIAS_MAP[path_lower]
        else:
            target_str = path_str
            
        target_path = Path(target_str).expanduser().resolve()
        
        if not target_path.exists():
            return ExecutorResult(
                success=False,
                message=f"✗ Klasör bulunamadı: {path_str}",
                error=f"Path does not exist: {target_path}",
                intent=None
            )
            
        try:
            subprocess.Popen(["xdg-open", str(target_path)], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return ExecutorResult(
                success=True,
                message=f"✓ {path_str} açıldı",
                error=None,
                intent=None
            )
        except Exception as e:
            logger.error(f"Error opening path {target_path}: {e}")
            return ExecutorResult(
                success=False,
                message="✗ Dizin açılamadı",
                error=str(e),
                intent=None
            )

    def execute(self, intent: Intent) -> ExecutorResult:
        res = None
        if intent.type == IntentType.OPEN_FOLDER:
            path = intent.slots.get("path") or intent.slots.get("folder")
            if path:
                res = self.open_path(path)
            else:
                res = ExecutorResult(success=False, message="Klasör adı belirtilmedi", error=None, intent=intent)
        else:
            res = ExecutorResult(success=False, message="Geçersiz intent tipi", error=None, intent=intent)
            
        if res:
            res.intent = intent
        return res
