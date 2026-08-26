# ─────────────────────────────────────────────
# hey-gemma / core/nlu/llm_engine.py
# Ollama tabanlı yerel LLM komut yorumlama motoru
# ─────────────────────────────────────────────

import json
import logging
from typing import Optional

import ollama

from core.nlu.intent_models import Intent, IntentType
from utils.config_manager import ConfigManager

logger = logging.getLogger(__name__)

class LLMEngine:
    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        settings = self.config.get_settings().get("nlu", {})
        self.llm_model = settings.get("llm_model", "gemma4:e2b")
        self.timeout = settings.get("llm_timeout_seconds", 10)

    def match(self, text: str, hint: Optional[Intent] = None) -> Intent:
        system_prompt = """Sen bir Linux masaüstü komut yorumlayıcısısın.
Kullanıcının sesli komutunu analiz et ve SADECE aşağıdaki JSON formatında yanıt ver.
Açıklama, markdown veya ek metin ekleme.

Format:
{"intent_type": "<tip>", "slots": {<slot_dict>}, "confidence": <0.0-1.0>}

Geçerli intent tipleri ve slot yapıları:
- open_app: {"apps": ["uygulama1", "uygulama2"]}
- close_app: {"apps": ["uygulama1"]}
- web_search: {"site": "google|youtube|github|wikipedia", "query": "arama terimi"}
- open_url: {"url": "tam url adresi"}
- open_folder: {"path": "klasör yolu veya adı"}
- system_volume: {"action": "mute|unmute|up|down|set", "value": null veya 0-100}
- system_brightness: {"action": "up|down|set", "value": null veya 0-100}
- lock_screen: {}
- unknown: {}
"""

        user_content = text
        if hint:
            user_content = f"Önceki analiz: {hint.type.value} - Doğrula veya düzelt: {text}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]

        content = ""
        try:
            client = ollama.Client(timeout=self.timeout)
            response = client.chat(
                model=self.llm_model,
                messages=messages,
                options={"temperature": 0.0}
            )
            
            content = response.get("message", {}).get("content", "").strip()
            
            # Markdown JSON bloğunu temizle (varsa)
            if content.startswith("```json"):
                content = content[7:]
            elif content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            
            data = json.loads(content)
            intent_type_str = data.get("intent_type", "unknown")
            
            try:
                intent_type = IntentType(intent_type_str)
            except ValueError:
                logger.warning(f"Invalid intent_type from LLM: {intent_type_str}")
                return self._unknown_intent(text)
                
            return Intent(
                type=intent_type,
                slots=data.get("slots", {}),
                confidence=float(data.get("confidence", 0.0)),
                engine="llm",
                raw_text=text
            )
            
        except json.JSONDecodeError as e:
            logger.error(f"LLM returned invalid JSON: {content} - {e}")
            return self._unknown_intent(text)
        except (ConnectionError, Exception) as e:
            # ConnectError dahil bağlantı hatalarını sessizce (error log ile) yakala
            if "connect" in str(e).lower() or isinstance(e, ConnectionError):
                logger.error(f"Ollama connection error: {e}")
            else:
                logger.error(f"Error during LLM match: {e}")
            return self._unknown_intent(text)

    def _unknown_intent(self, text: str) -> Intent:
        return Intent(
            type=IntentType.UNKNOWN,
            slots={},
            confidence=0.0,
            engine="llm",
            raw_text=text
        )
