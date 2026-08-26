# ─────────────────────────────────────────────
# hey-gemma / core/notifier.py
# Masaüstü bildirim sistemi
# ─────────────────────────────────────────────

import subprocess
import logging

from utils.config_manager import ConfigManager
from core.nlu.intent_models import ExecutorResult

logger = logging.getLogger(__name__)

class Notifier:
    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        settings = self.config.get_settings().get("notifications", {})
        self.enabled = settings.get("enabled", True)
        self.timeout = settings.get("timeout_ms", 3000)
        self.urgency = settings.get("urgency", "normal")

    def notify(self, message: str, urgency: str = "normal", timeout_ms: int | None = None) -> None:
        if not self.enabled:
            return
            
        t = str(timeout_ms or self.timeout)
        try:
            cmd = ["notify-send", "--urgency", urgency, "--expire-time", t, "Hey Gemma", message]
            result = subprocess.run(cmd, check=False, capture_output=True)
            if result.returncode != 0:
                raise Exception(f"notify-send failed: {result.stderr.decode('utf-8', 'ignore')}")
        except Exception as e:
            logger.debug(f"notify-send error, falling back to plyer: {e}")
            try:
                from plyer import notification
                notification.notify(
                    title="Hey Gemma",
                    message=message,
                    timeout=max(1, int(t) // 1000)
                )
            except Exception as plyer_e:
                logger.error(f"Both notify-send and plyer failed: {plyer_e}")

    def notify_result(self, result: ExecutorResult) -> None:
        if result.success:
            self.notify(result.message, urgency="normal")
        else:
            self.notify(result.message, urgency="critical")

    def notify_listening(self) -> None:
        self.notify("🎤 Dinliyorum...", urgency="low", timeout_ms=1500)

    def notify_unknown(self) -> None:
        self.notify("❓ Komutu anlayamadım", urgency="low")
