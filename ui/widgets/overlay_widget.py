# ─────────────────────────────────────────────
# hey-gemma / ui/widgets/overlay_widget.py
# Her zaman üstte duran, anlık durumu gösteren floating widget
# ─────────────────────────────────────────────

from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt, QPoint

class OverlayWidget(QWidget):
    def __init__(self):
        super().__init__()
        # Çerçevesiz, her zaman üstte ve görev çubuğunda gözükmeyen pencere
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint | 
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self._drag_pos = QPoint()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Ana kutu (Yarı saydam arka plan)
        self.container = QWidget()
        self.container.setObjectName("overlayContainer")
        self.container.setStyleSheet("""
            #overlayContainer {
                background-color: rgba(30, 30, 46, 210);
                border-radius: 12px;
                border: 2px solid #45475a;
            }
        """)
        container_layout = QVBoxLayout(self.container)
        
        # Durum Başlığı
        self.status_label = QLabel("Hey Gemma Hazır")
        self.status_label.setStyleSheet("color: #89b4fa; font-size: 14px; font-weight: bold;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Dinlenen/Anlaşılan Metin
        self.text_label = QLabel("Uyandırma kelimesi bekleniyor...")
        self.text_label.setStyleSheet("color: #cdd6f4; font-size: 13px;")
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.text_label.setWordWrap(True)
        
        container_layout.addWidget(self.status_label)
        container_layout.addWidget(self.text_label)
        
        layout.addWidget(self.container)
        self.resize(250, 100)

    def update_state(self, state: str, text: str = ""):
        self.status_label.setText(state)
        if text:
            self.text_label.setText(text)
        elif state == "Dinleniyor...":
            self.text_label.setText("Sizi dinliyorum...")
        elif state == "İşleniyor...":
            self.text_label.setText("Sesi metne çeviriyorum...")
        elif state == "Hazır":
            self.text_label.setText("Uyandırma kelimesi bekleniyor...")
        
        # Duruma göre kenarlık rengi değişimi
        if state == "Dinleniyor...":
            self._set_border_color("#f38ba8")  # Kırmızımsı (Kayıt)
        elif state == "İşleniyor...":
            self._set_border_color("#f9e2af")  # Sarımsı
        elif state == "Sonuç":
            self._set_border_color("#a6e3a1")  # Yeşil
        else:
            self._set_border_color("#45475a")  # Gri (Hazır)

    def _set_border_color(self, color: str):
        self.container.setStyleSheet(f"""
            #overlayContainer {{
                background-color: rgba(30, 30, 46, 210);
                border-radius: 12px;
                border: 2px solid {color};
            }}
        """)

    # --- Sürükle Bırak İşlemleri ---
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
