# ─────────────────────────────────────────────
# hey-gemma / core/app_scanner.py
# Sistemdeki yüklü uygulamaları tarar
# ─────────────────────────────────────────────

import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class AppScanner:
    SCAN_DIRS = [
        "/usr/bin",
        "/usr/local/bin",
        "/usr/games",
        str(Path.home() / ".local/bin"),
        "/opt"
    ]
    
    def scan_system(self) -> dict[str, str]:
        apps = {}
        for d in self.SCAN_DIRS:
            dir_path = Path(d)
            if not dir_path.exists() or not dir_path.is_dir():
                continue
                
            try:
                for entry in dir_path.iterdir():
                    try:
                        # is_file() also resolves symlinks
                        if entry.is_file() and os.access(entry, os.X_OK):
                            apps[entry.name] = str(entry.resolve())
                    except (PermissionError, OSError):
                        pass
            except (PermissionError, OSError):
                pass
                
        return apps

    def scan_desktop_files(self) -> dict[str, str]:
        apps = {}
        desktop_dirs = [
            Path.home() / ".local/share/applications",
            Path("/usr/share/applications")
        ]
        
        for d in desktop_dirs:
            if not d.exists() or not d.is_dir():
                continue
                
            try:
                for file_path in d.glob("**/*.desktop"):
                    try:
                        name = None
                        exec_path = None
                        with open(file_path, "r", encoding="utf-8") as f:
                            for line in f:
                                line = line.strip()
                                if line.startswith("Name=") and not name:
                                    name = line.split("=", 1)[1].strip()
                                elif line.startswith("Exec=") and not exec_path:
                                    exec_cmd = line.split("=", 1)[1].strip()
                                    # Parametreleri temizle (%U, %F vb.)
                                    exec_path = exec_cmd.split()[0].strip()
                                    
                                if name and exec_path:
                                    break
                                    
                        if name and exec_path:
                            apps[name.lower()] = exec_path
                    except Exception:
                        pass
            except (PermissionError, OSError):
                pass
                
        return apps

    def scan_all(self) -> dict[str, str]:
        system_apps = self.scan_system()
        desktop_apps = self.scan_desktop_files()
        
        # System apps as base
        merged = system_apps.copy()
        # Desktop apps override system apps
        merged.update(desktop_apps)
        
        return merged
