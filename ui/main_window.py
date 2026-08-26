# ─────────────────────────────────────────────
# hey-gemma / ui/main_window.py
# Ana pencere ve sekme yönetimi
# ─────────────────────────────────────────────

import sys
from pathlib import Path
from PyQt6.QtWidgets import QMainWindow, QTabWidget, QApplication
from PyQt6.QtCore import QThread, pyqtSignal, Qt

from utils.config_manager import ConfigManager
from core.pipeline import Pipeline
from core.nlu.intent_models import Intent, ExecutorResult

from ui.widgets.status_widget import StatusWidget
from ui.widgets.app_editor_widget import AppEditorWidget
from ui.widgets.command_editor_widget import CommandEditorWidget
from ui.widgets.log_viewer_widget import LogViewerWidget
from ui.widgets.settings_widget import SettingsWidget
from ui.widgets.overlay_widget import OverlayWidget


class PipelineWorker(QThread):
    wake_signal = pyqtSignal()
    transcript_signal = pyqtSignal(str)
    intent_signal = pyqtSignal(str)
    result_signal = pyqtSignal(str)
    error_signal = pyqtSignal(str)
    
    def __init__(self, config_manager: ConfigManager):
        super().__init__()
        self.config = config_manager
        self.pipeline = None
        self._is_running = False

    def run(self):
        self.pipeline = Pipeline(self.config)
        self.pipeline.on_wake = lambda: self.wake_signal.emit()
        self.pipeline.on_transcript = lambda t: self.transcript_signal.emit(t)
        self.pipeline.on_intent = lambda i: self.intent_signal.emit(i.type.value)
        self.pipeline.on_result = lambda r: self.result_signal.emit("Başarılı" if r.success else "Hata")
        self.pipeline.on_error = lambda e: self.error_signal.emit(str(e))
        
        self.pipeline.start()
        self._is_running = True
        
        # Thread loop
        self.exec()

    def stop_pipeline(self):
        if self.pipeline:
            self.pipeline.stop()
        self._is_running = False
        self.quit()
        self.wait()

class MainWindow(QMainWindow):
    def __init__(self, config_manager: ConfigManager):
        super().__init__()
        self.config = config_manager
        self.worker = None
        
        self.setWindowTitle("Hey Gemma — Sesli Masaüstü Asistan")
        self.setMinimumSize(900, 600)
        
        self.overlay = OverlayWidget()
        self.overlay.show()
        
        self._load_stylesheet()
        self._init_ui()

    def _load_stylesheet(self):
        qss_path = Path(__file__).parent / "styles" / "dark_theme.qss"
        if qss_path.exists():
            self.setStyleSheet(qss_path.read_text(encoding="utf-8"))

    def _init_ui(self):
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        
        self.status_widget = StatusWidget()
        self.app_editor = AppEditorWidget(self.config)
        self.cmd_editor = CommandEditorWidget(self.config)
        self.log_viewer = LogViewerWidget()
        self.settings_widget = SettingsWidget(self.config)
        
        self.tabs.addTab(self.status_widget, "Durum")
        self.tabs.addTab(self.app_editor, "Uygulamalar")
        self.tabs.addTab(self.cmd_editor, "Komutlar")
        self.tabs.addTab(self.log_viewer, "Geçmiş")
        self.tabs.addTab(self.settings_widget, "Ayarlar")
        
        self.status_widget.start_clicked.connect(self.start_pipeline)
        self.status_widget.stop_clicked.connect(self.stop_pipeline)

    def start_pipeline(self):
        if self.worker is None or not self.worker.isRunning():
            self.worker = PipelineWorker(self.config)
            
            # Ana pencere ve HUD (Overlay) güncellemeleri
            self.worker.wake_signal.connect(lambda: self.status_widget.update_status("Dinliyor..."))
            self.worker.wake_signal.connect(lambda: self.overlay.update_state("Dinleniyor..."))
            
            self.worker.transcript_signal.connect(lambda t: self.status_widget.update_status("İşleniyor", transcript=t))
            self.worker.transcript_signal.connect(lambda t: self.overlay.update_state("İşleniyor...", f"Dediğiniz: '{t}'"))
            
            self.worker.intent_signal.connect(lambda i: self.status_widget.update_status("İşleniyor", intent_type=i))
            
            def on_result(msg):
                self.status_widget.update_status("Dinliyor")
                self.overlay.update_state("Sonuç", msg)
                self.log_viewer.load_logs()
                
                # 4 saniye sonra overlay'i "Hazır" durumuna döndür
                from PyQt6.QtCore import QTimer
                QTimer.singleShot(4000, lambda: self.overlay.update_state("Hazır") if self.overlay.status_label.text() == "Sonuç" else None)
                
            self.worker.result_signal.connect(on_result)
            self.worker.error_signal.connect(lambda e: self.overlay.update_state("Sonuç", f"Hata: {e}"))
            self.worker.start()

    def stop_pipeline(self):
        if self.worker:
            self.worker.stop_pipeline()
            self.worker = None
        self.overlay.update_state("Hazır", "Asistan Durduruldu")

    def closeEvent(self, event):
        self.stop_pipeline()
        self.overlay.close()
        event.accept()
