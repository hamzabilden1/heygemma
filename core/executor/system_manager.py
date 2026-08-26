# ─────────────────────────────────────────────
# hey-gemma / core/executor/system_manager.py
# Sistem ayarlarını (ses, parlaklık, ekran kilidi) yönetir
# ─────────────────────────────────────────────

import shutil
import logging

from core.nlu.intent_models import Intent, ExecutorResult, IntentType
from core.executor.base import ExecutorBase

logger = logging.getLogger(__name__)

class SystemManager(ExecutorBase):
    
    def set_volume(self, action: str, value: int | None) -> ExecutorResult:
        cmd = []
        if shutil.which("pactl"):
            if action == "mute":
                cmd = ["pactl", "set-sink-mute", "@DEFAULT_SINK@", "1"]
            elif action == "unmute":
                cmd = ["pactl", "set-sink-mute", "@DEFAULT_SINK@", "0"]
            elif action == "up":
                cmd = ["pactl", "set-sink-volume", "@DEFAULT_SINK@", "+10%"]
            elif action == "down":
                cmd = ["pactl", "set-sink-volume", "@DEFAULT_SINK@", "-10%"]
            elif action == "set" and value is not None:
                cmd = ["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{value}%"]
        elif shutil.which("amixer"):
            # Fallback to amixer
            if action == "mute":
                cmd = ["amixer", "-D", "pulse", "sset", "Master", "mute"]
            elif action == "unmute":
                cmd = ["amixer", "-D", "pulse", "sset", "Master", "unmute"]
            elif action == "up":
                cmd = ["amixer", "-D", "pulse", "sset", "Master", "10%+"]
            elif action == "down":
                cmd = ["amixer", "-D", "pulse", "sset", "Master", "10%-"]
            elif action == "set" and value is not None:
                cmd = ["amixer", "-D", "pulse", "sset", "Master", f"{value}%"]
                
        if not cmd:
            return ExecutorResult(success=False, message="✗ Ses kontrol komutu (pactl/amixer) bulunamadı", error="No audio control backend", intent=None)
            
        success, output = self._run_command(cmd)
        if success:
            return ExecutorResult(success=True, message="✓ Ses ayarlandı", error=None, intent=None)
        else:
            return ExecutorResult(success=False, message="✗ Ses ayarlanamadı", error=output, intent=None)

    def set_brightness(self, action: str, value: int | None) -> ExecutorResult:
        cmd = []
        if shutil.which("brightnessctl"):
            if action == "up":
                cmd = ["brightnessctl", "s", "+10%"]
            elif action == "down":
                cmd = ["brightnessctl", "s", "10%-"]
            elif action == "set" and value is not None:
                cmd = ["brightnessctl", "s", f"{value}%"]
        else:
            logger.warning("brightnessctl not found, cannot adjust brightness.")
            return ExecutorResult(success=False, message="✗ brightnessctl kurulu değil", error="brightnessctl missing", intent=None)
            
        if not cmd:
            return ExecutorResult(success=False, message="✗ Parlaklık kontrol aracı bulunamadı", error="No brightness backend", intent=None)
            
        success, output = self._run_command(cmd)
        if success:
            return ExecutorResult(success=True, message="✓ Parlaklık ayarlandı", error=None, intent=None)
        else:
            return ExecutorResult(success=False, message="✗ Parlaklık ayarlanamadı", error=output, intent=None)

    def lock_screen(self) -> ExecutorResult:
        cmd = []
        if shutil.which("xdg-screensaver"):
            cmd = ["xdg-screensaver", "lock"]
        elif shutil.which("loginctl"):
            cmd = ["loginctl", "lock-session"]
            
        if not cmd:
            return ExecutorResult(success=False, message="✗ Ekran kilidi komutu bulunamadı", error="No locker backend", intent=None)
            
        success, output = self._run_command(cmd)
        if success:
            return ExecutorResult(success=True, message="✓ Ekran kilitlendi", error=None, intent=None)
        else:
            return ExecutorResult(success=False, message="✗ Ekran kilitlenemedi", error=output, intent=None)

    def execute(self, intent: Intent) -> ExecutorResult:
        res = None
        if intent.type == IntentType.SYSTEM_VOLUME:
            res = self.set_volume(intent.slots.get("action", "unknown"), intent.slots.get("value"))
        elif intent.type == IntentType.SYSTEM_BRIGHTNESS:
            res = self.set_brightness(intent.slots.get("action", "unknown"), intent.slots.get("value"))
        elif intent.type == IntentType.LOCK_SCREEN:
            res = self.lock_screen()
        else:
            res = ExecutorResult(success=False, message="Geçersiz intent tipi", error=None, intent=intent)
            
        if res:
            res.intent = intent
        return res
