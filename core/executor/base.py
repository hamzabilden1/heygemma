# ─────────────────────────────────────────────
# hey-gemma / core/executor/base.py
# Executor'lar için temel abstract sınıf
# ─────────────────────────────────────────────

import subprocess
import logging
from abc import ABC, abstractmethod
from typing import Tuple
from core.nlu.intent_models import Intent, ExecutorResult

logger = logging.getLogger(__name__)

class ExecutorBase(ABC):
    
    @abstractmethod
    def execute(self, intent: Intent) -> ExecutorResult:
        """Her executor bu metodu implemente etmelidir."""
        pass
        
    def _run_command(self, cmd: list[str], timeout: int = 10) -> Tuple[bool, str]:
        """
        Verilen terminal komutunu çalıştırır ve çıktısını döndürür.
        """
        try:
            # check=False: returncode kontrolünü biz yapıyoruz
            # capture_output=True: stdout ve stderr'yi yakalar
            result = subprocess.run(
                cmd,
                shell=False,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            if result.returncode == 0:
                return True, result.stdout.strip()
            else:
                return False, result.stderr.strip() or result.stdout.strip()
                
        except FileNotFoundError as e:
            logger.error(f"Command not found: {cmd[0]}")
            return False, str(e)
        except subprocess.TimeoutExpired:
            logger.error(f"Command timed out: {cmd}")
            return False, "Timeout expired"
        except Exception as e:
            logger.error(f"Error executing command {cmd}: {e}")
            return False, str(e)
