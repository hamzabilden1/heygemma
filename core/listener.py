# ─────────────────────────────────────────────
# hey-gemma / core/listener.py
# openWakeWord tabanlı uyandırma kelimesi dinleyici
# ─────────────────────────────────────────────

import logging
import threading
import numpy as np
import sounddevice as sd
from pathlib import Path
from typing import Callable

from utils.config_manager import ConfigManager

logger = logging.getLogger(__name__)

class WakeWordListener:
    SAMPLE_RATE = 16000
    CHUNK_SIZE = 1280  # ~80ms @ 16kHz
    CHANNELS = 1

    def __init__(self, config_manager: ConfigManager, on_wake_detected: Callable[[], None]):
        self.config = config_manager
        self.on_wake_detected = on_wake_detected
        
        settings = self.config.get_settings().get("wake_word", {})
        self.model_path = settings.get("model_path", "assets/models/hey_gemma.onnx")
        self.threshold = float(settings.get("threshold", 0.5))
        
        self._running = False
        self._oww_model = None
        self._cooldown_frames = 0
        self._listen_thread = None

    def _load_model(self) -> None:
        try:
            from openwakeword.model import Model
            
            model_path = Path(self.model_path)
            if model_path.exists():
                logger.info(f"Loading custom wake word model: {self.model_path}")
                self._oww_model = Model(wakeword_models=[str(model_path)], inference_framework="onnx")
            else:
                logger.warning(f"Wake word model not found: {self.model_path}. Falling back to default 'hey jarvis'")
                self._oww_model = Model(wakeword_models=["hey_jarvis"], inference_framework="onnx")
        except Exception as e:
            logger.error(f"Failed to load openWakeWord model: {e}")
            raise

    def start(self) -> None:
        if self._running:
            return
            
        if self._oww_model is None:
            self._load_model()
            
        self._running = True
        
        def _listen_loop():
            try:
                with sd.InputStream(
                    samplerate=self.SAMPLE_RATE,
                    channels=self.CHANNELS,
                    blocksize=self.CHUNK_SIZE,
                    dtype=np.int16
                ) as stream:
                    logger.info("Wake word listener started.")
                    while self._running:
                        chunk, overflowed = stream.read(self.CHUNK_SIZE)
                        if overflowed:
                            logger.warning("Audio stream overflowed")
                        self._process_chunk(chunk.flatten())
            except Exception as e:
                logger.error(f"Error in audio stream loop: {e}")
                self._running = False
                
        self._listen_thread = threading.Thread(target=_listen_loop, daemon=True)
        self._listen_thread.start()

    def _process_chunk(self, audio_chunk: np.ndarray) -> None:
        if self._cooldown_frames > 0:
            self._cooldown_frames -= 1
            return
            
        predictions = self._oww_model.predict(audio_chunk)
        
        for model_name, score in predictions.items():
            if score >= self.threshold:
                logger.info(f"Wake word detected! Score: {score:.3f} (threshold: {self.threshold})")
                self._cooldown_frames = 6  # 500ms cooldown
                self.on_wake_detected()
                break

    def stop(self) -> None:
        self._running = False
        if self._listen_thread and self._listen_thread.is_alive():
            self._listen_thread.join(timeout=1.0)
        logger.info("Wake word listener stopped.")
