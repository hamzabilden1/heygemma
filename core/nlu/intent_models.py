# ─────────────────────────────────────────────
# hey-gemma / core/nlu/intent_models.py
# NLU katmanında kullanılan Intent ve sonuç veri yapıları
# ─────────────────────────────────────────────

from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional

class IntentType(str, Enum):
    OPEN_APP = "open_app"
    CLOSE_APP = "close_app"
    WEB_SEARCH = "web_search"
    OPEN_URL = "open_url"
    OPEN_FOLDER = "open_folder"
    SYSTEM_VOLUME = "system_volume"
    SYSTEM_BRIGHTNESS = "system_brightness"
    LOCK_SCREEN = "lock_screen"
    UNKNOWN = "unknown"

@dataclass
class Intent:
    type: IntentType
    slots: dict[str, Any]    # Örn: {"apps": ["chrome", "terminal"]}, {"site": "youtube", "query": "lofi"}
    confidence: float        # 0.0 – 1.0
    engine: str              # "rule" veya "llm"
    raw_text: str            # Orijinal transkript

@dataclass
class ExecutorResult:
    success: bool
    message: str             # Kullanıcıya gösterilecek kısa mesaj
    error: Optional[str]     # Teknik detay, sadece log için
    intent: Optional[Intent] # Hangi intent bu sonucu üretti
