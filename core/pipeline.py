# ─────────────────────────────────────────────
# hey-gemma / core/pipeline.py
# Tüm bileşenleri orkestre eden ana mantık
# ─────────────────────────────────────────────

import json
import logging
import time
import numpy as np
import sounddevice as sd
from pathlib import Path
from typing import Callable, Optional

from utils.config_manager import ConfigManager
from utils.helpers import timestamp_now
from core.listener import WakeWordListener
from core.transcriber import Transcriber
from core.notifier import Notifier
from core.nlu.router import NLURouter
from core.nlu.intent_models import Intent, IntentType, ExecutorResult

from core.executor.app_manager import AppManager
from core.executor.web_manager import WebManager
from core.executor.file_manager import FileManager
from core.executor.system_manager import SystemManager

logger = logging.getLogger(__name__)

class Pipeline:
    RECORDING_DURATION = 5.0  # saniye
    RECORDING_SAMPLE_RATE = 16000

    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        
        self.listener = WakeWordListener(self.config, on_wake_detected=self._on_wake)
        self.transcriber = Transcriber(self.config)
        self.router = NLURouter(self.config)
        self.notifier = Notifier(self.config)
        
        self.app_manager = AppManager(self.config)
        self.web_manager = WebManager(self.config)
        self.file_manager = FileManager()
        self.system_manager = SystemManager()
        
        self.on_wake: Optional[Callable[[], None]] = None
        self.on_transcript: Optional[Callable[[str], None]] = None
        self.on_intent: Optional[Callable[[Intent], None]] = None
        self.on_result: Optional[Callable[[ExecutorResult], None]] = None
        self.on_error: Optional[Callable[[str], None]] = None
        
        self._history_file = Path("logs/history.jsonl")
        self._history_file.parent.mkdir(parents=True, exist_ok=True)

    def start(self) -> None:
        self.listener.start()
        logger.info("Pipeline başlatıldı. Dinleniyor...")

    def stop(self) -> None:
        self.listener.stop()

    def _on_wake(self) -> None:
        """Wake word algılandığında çağrılır — bu metod listener'ın thread'inde çalışır."""
        start_time = time.time()
        logger.debug("_on_wake tetiklendi")
        
        if self.on_wake:
            self.on_wake()
            
        self.notifier.notify_listening()
        
        # 1. Ses kaydet
        logger.debug("Ses kaydediliyor...")
        audio = self._record_audio(self.RECORDING_DURATION)
        
        # 2. STT
        logger.debug("Transkripsiyon yapılıyor...")
        raw_text = self.transcriber.transcribe(audio, sample_rate=self.RECORDING_SAMPLE_RATE)
        
        if not raw_text or not raw_text.strip():
            self.notifier.notify("❓ Ses algılanamadı", urgency="low")
            return
            
        if self.on_transcript:
            self.on_transcript(raw_text)
            
        # 3. NLU
        logger.debug(f"NLU route ediliyor: '{raw_text}'")
        intent = self.router.route(raw_text)
        if self.on_intent:
            self.on_intent(intent)
            
        # 4. Execute
        logger.debug(f"Çalıştırılıyor: {intent.type.value}")
        result = self._execute(intent)
        if self.on_result:
            self.on_result(result)
            
        # 5. Notify & Log
        self.notifier.notify_result(result)
        
        duration_ms = int((time.time() - start_time) * 1000)
        self._log_to_history(raw_text, intent, result, duration_ms)

    def _record_audio(self, duration: float) -> np.ndarray:
        frames = int(duration * self.RECORDING_SAMPLE_RATE)
        recording = sd.rec(
            frames,
            samplerate=self.RECORDING_SAMPLE_RATE,
            channels=1,
            dtype='float32'
        )
        sd.wait()  # Bekle
        return recording.flatten()

    def _execute(self, intent: Intent) -> ExecutorResult:
        if intent.type == IntentType.UNKNOWN:
            self.notifier.notify_unknown()
            return ExecutorResult(success=False, message="Komut anlaşılamadı", error=None, intent=intent)
            
        executor_map = {
            IntentType.OPEN_APP: self.app_manager,
            IntentType.CLOSE_APP: self.app_manager,
            IntentType.WEB_SEARCH: self.web_manager,
            IntentType.OPEN_URL: self.web_manager,
            IntentType.OPEN_FOLDER: self.file_manager,
            IntentType.SYSTEM_VOLUME: self.system_manager,
            IntentType.SYSTEM_BRIGHTNESS: self.system_manager,
            IntentType.LOCK_SCREEN: self.system_manager,
        }
        
        executor = executor_map.get(intent.type)
        if not executor:
            return ExecutorResult(success=False, message="Bu komut desteklenmiyor", error=None, intent=intent)
            
        try:
            return executor.execute(intent)
        except Exception as e:
            logger.error(f"Executor hatası: {e}")
            return ExecutorResult(success=False, message="Çalıştırma hatası", error=str(e), intent=intent)

    def _log_to_history(self, raw_text: str, intent: Intent, result: ExecutorResult, duration_ms: int) -> None:
        try:
            log_entry = {
                "timestamp": timestamp_now(),
                "raw_text": raw_text,
                "intent": {
                    "type": intent.type.value,
                    "slots": intent.slots,
                    "engine": intent.engine,
                    "confidence": intent.confidence
                },
                "result": {
                    "success": result.success,
                    "message": result.message,
                    "error": result.error
                },
                "duration_ms": duration_ms
            }
            with open(self._history_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
        except Exception as e:
            logger.error(f"Failed to write history log: {e}")
