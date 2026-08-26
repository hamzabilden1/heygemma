# ─────────────────────────────────────────────
# hey-gemma / main.py
# Projenin ana giriş noktası
# ─────────────────────────────────────────────

import sys
import argparse
import time
from pathlib import Path

from utils.logger import setup_logger
from utils.config_manager import ConfigManager
from core.pipeline import Pipeline
from core.nlu.router import NLURouter

def run_gui(config_manager: ConfigManager):
    from PyQt6.QtWidgets import QApplication
    from ui.main_window import MainWindow
    
    app = QApplication(sys.argv)
    
    # QSS yükle
    qss_path = Path(__file__).parent / "ui" / "styles" / "dark_theme.qss"
    if qss_path.exists():
        app.setStyleSheet(qss_path.read_text(encoding="utf-8"))
        
    window = MainWindow(config_manager)
    window.show()
    sys.exit(app.exec())

def run_headless(config_manager: ConfigManager):
    pipeline = Pipeline(config_manager)
    pipeline.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pipeline.stop()
        print("\nHeadless pipeline durduruldu.")

def run_test_command(config_manager: ConfigManager, command_text: str):
    router = NLURouter(config_manager)
    print(f"Test ediliyor: '{command_text}'")
    
    pipeline = Pipeline(config_manager)
    
    intent = router.route(command_text)
    print(f"\n[NLU Sonucu]")
    print(f"Tip: {intent.type.value}")
    print(f"Parametreler: {intent.slots}")
    print(f"Motor: {intent.engine}")
    print(f"Güven Skoru: {intent.confidence:.2f}")
    
    print("\n[Çalıştırılıyor...]")
    result = pipeline._execute(intent)
    print(f"Başarılı mı? : {result.success}")
    print(f"Mesaj       : {result.message}")
    print(f"Hata (varsa): {result.error}")

if __name__ == "__main__":
    setup_logger()
    
    config_dir = Path(__file__).parent / "config"
    config_manager = ConfigManager(config_dir)
    
    parser = argparse.ArgumentParser(description="Hey Gemma - Sesli Masaüstü Asistan")
    parser.add_argument("--no-gui", action="store_true", help="Arayüzü başlatmadan sadece arka plan dinleyicisini çalıştırır.")
    parser.add_argument("--test-command", type=str, help="Sadece metin komutunu test eder ve çıkar.")
    
    args = parser.parse_args()
    
    if args.test_command:
        run_test_command(config_manager, args.test_command)
    elif args.no_gui:
        print("GUI devre dışı, headless moda geçiliyor...")
        run_headless(config_manager)
    else:
        run_gui(config_manager)
