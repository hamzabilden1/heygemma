# ─────────────────────────────────────────────
# hey-gemma / core/transcriber.py
# Ses dosyalarını metne çeviren STT motoru
# ─────────────────────────────────────────────

import logging
from pathlib import Path
import numpy as np
import soundfile as sf

from utils.config_manager import ConfigManager

logger = logging.getLogger(__name__)

class Transcriber:
    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        settings = self.config.get_settings().get("stt", {})
        self.model_size = settings.get("model_size", "medium")
        self.language = settings.get("language", "auto")
        self.device = settings.get("device", "cpu")
        self.compute_type = settings.get("compute_type", "int8")
        
        self._model = None

    def _load_model(self) -> None:
        logger.info(f"Loading faster-whisper model '{self.model_size}' on {self.device}...")
        try:
            from faster_whisper import WhisperModel
            self._model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type
            )
            logger.info("faster-whisper model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load faster-whisper model: {e}")
            raise

    def transcribe(self, audio_data: np.ndarray, sample_rate: int = 16000) -> str:
        if self._model is None:
            self._load_model()
            
        try:
            lang = None if self.language == "auto" else self.language
            
            segments, info = self._model.transcribe(audio_data, language=lang)
            text = " ".join(s.text for s in segments).strip()
            
            if not text or text.isspace():
                return ""
            return text
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return ""

    def transcribe_file(self, audio_path: Path) -> str:
        try:
            audio_data, sr = sf.read(str(audio_path), dtype="float32")
            if sr != 16000:
                logger.warning(f"Audio sample rate is {sr}, expected 16000.")
                
            return self.transcribe(audio_data, sample_rate=sr)
        except Exception as e:
            logger.error(f"Failed to read audio file {audio_path}: {e}")
            return ""
