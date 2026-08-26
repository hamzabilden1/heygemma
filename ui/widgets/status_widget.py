# ─────────────────────────────────────────────
# hey-gemma / ui/widgets/status_widget.py
# Asistanın anlık durumunu gösteren widget
# ─────────────────────────────────────────────

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal

class StatusWidget(QWidget):
    # Sinyaller UI ve Main Window arası iletişim için
    start_clicked = pyqtSignal()
    stop_clicked = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self._init_ui()
        self.is_running = False
        
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Durum İkonu ve Başlık
        self.status_icon = QLabel("⚪")
        self.status_icon.setStyleSheet("font-size: 72px;")
        self.status_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.status_label = QLabel("Beklemede")
        self.status_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #a6adc8;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Transkript
        self.transcript_label = QLabel("...")
        self.transcript_label.setStyleSheet("font-size: 16px; font-style: italic; color: #bac2de;")
        self.transcript_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.transcript_label.setWordWrap(True)
        
        # Intent Tipi
        self.intent_label = QLabel("")
        self.intent_label.setStyleSheet("font-size: 14px; color: #89b4fa;")
        self.intent_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Butonlar
        btn_layout = QHBoxLayout()
        self.toggle_btn = QPushButton("Başlat")
        self.toggle_btn.setObjectName("primaryButton")
        self.toggle_btn.setFixedSize(120, 40)
        self.toggle_btn.clicked.connect(self._toggle_running)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.toggle_btn)
        btn_layout.addStretch()
        
        layout.addStretch()
        layout.addWidget(self.status_icon)
        layout.addSpacing(10)
        layout.addWidget(self.status_label)
        layout.addSpacing(20)
        layout.addWidget(self.transcript_label)
        layout.addSpacing(10)
        layout.addWidget(self.intent_label)
        layout.addSpacing(40)
        layout.addLayout(btn_layout)
        layout.addStretch()

    def _toggle_running(self):
        if self.is_running:
            self.stop_clicked.emit()
            self.update_status("Durduruldu")
        else:
            self.start_clicked.emit()
            self.update_status("Dinliyor")
            
        self.is_running = not self.is_running
        self.toggle_btn.setText("Durdur" if self.is_running else "Başlat")
        if not self.is_running:
            self.toggle_btn.setStyleSheet("")
        else:
            self.toggle_btn.setStyleSheet("background-color: #f38ba8; color: #1e1e2e;")

    def update_status(self, status: str, transcript: str = "", intent_type: str = ""):
        # 🟢 Dinliyor | 🔵 İşliyor | ⚪ Beklemede | 🔴 Durduruldu
        if status == "Dinliyor":
            self.status_icon.setText("🟢")
            self.status_label.setText("Dinliyor...")
            self.status_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #a6e3a1;")
        elif status == "İşliyor":
            self.status_icon.setText("🔵")
            self.status_label.setText("İşleniyor...")
            self.status_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #89b4fa;")
        elif status == "Beklemede":
            self.status_icon.setText("⚪")
            self.status_label.setText("Beklemede")
            self.status_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #a6adc8;")
        elif status == "Durduruldu":
            self.status_icon.setText("🔴")
            self.status_label.setText("Durduruldu")
            self.status_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #f38ba8;")
            
        if transcript:
            self.transcript_label.setText(f'"{transcript}"')
        if intent_type:
            self.intent_label.setText(f"Intent: {intent_type}")
