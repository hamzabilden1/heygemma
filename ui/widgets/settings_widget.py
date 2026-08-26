# ─────────────────────────────────────────────
# hey-gemma / ui/widgets/settings_widget.py
# settings.json ayar formu
# ─────────────────────────────────────────────

import json
from pathlib import Path
from PyQt6.QtWidgets import (QWidget, QFormLayout, QComboBox, QDoubleSpinBox, 
                             QLineEdit, QSpinBox, QCheckBox, QPushButton, QHBoxLayout, QMessageBox, QVBoxLayout)
from utils.config_manager import ConfigManager

class SettingsWidget(QWidget):
    def __init__(self, config_manager: ConfigManager):
        super().__init__()
        self.config = config_manager
        self._init_ui()
        self.load_data()
        
    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        
        self.cb_model_size = QComboBox()
        self.cb_model_size.addItems(["tiny", "base", "small", "medium", "large-v3"])
        
        self.sb_wake_threshold = QDoubleSpinBox()
        self.sb_wake_threshold.setRange(0.1, 1.0)
        self.sb_wake_threshold.setSingleStep(0.05)
        
        self.sb_nlu_threshold = QDoubleSpinBox()
        self.sb_nlu_threshold.setRange(0.4, 1.0)
        self.sb_nlu_threshold.setSingleStep(0.05)
        
        self.le_llm_model = QLineEdit()
        
        self.sb_timeout = QSpinBox()
        self.sb_timeout.setRange(1000, 10000)
        self.sb_timeout.setSingleStep(500)
        
        self.chk_dark_theme = QCheckBox("Karanlık Tema Aktif")
        
        form_layout.addRow("STT Model Boyutu:", self.cb_model_size)
        form_layout.addRow("Wake Word Threshold:", self.sb_wake_threshold)
        form_layout.addRow("NLU Rule Threshold:", self.sb_nlu_threshold)
        form_layout.addRow("LLM Modeli:", self.le_llm_model)
        form_layout.addRow("Bildirim Süresi (ms):", self.sb_timeout)
        form_layout.addRow("", self.chk_dark_theme)
        
        btn_layout = QHBoxLayout()
        self.btn_reset = QPushButton("Varsayılana Sıfırla")
        self.btn_save = QPushButton("Kaydet")
        self.btn_save.setObjectName("primaryButton")
        
        self.btn_reset.clicked.connect(self._reset_defaults)
        self.btn_save.clicked.connect(self._save_data)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_reset)
        btn_layout.addWidget(self.btn_save)
        
        main_layout.addLayout(form_layout)
        main_layout.addStretch()
        main_layout.addLayout(btn_layout)

    def load_data(self):
        settings = self.config.get_settings()
        
        self.cb_model_size.setCurrentText(settings.get("stt", {}).get("model_size", "medium"))
        self.sb_wake_threshold.setValue(settings.get("wake_word", {}).get("threshold", 0.5))
        self.sb_nlu_threshold.setValue(settings.get("nlu", {}).get("rule_confidence_threshold", 0.70))
        self.le_llm_model.setText(settings.get("nlu", {}).get("llm_model", "gemma4:e2b"))
        self.sb_timeout.setValue(settings.get("notifications", {}).get("timeout_ms", 3000))
        self.chk_dark_theme.setChecked(settings.get("ui", {}).get("theme", "dark") == "dark")

    def _save_data(self):
        settings = self.config.get_settings()
        
        if "stt" not in settings: settings["stt"] = {}
        settings["stt"]["model_size"] = self.cb_model_size.currentText()
        
        if "wake_word" not in settings: settings["wake_word"] = {}
        settings["wake_word"]["threshold"] = self.sb_wake_threshold.value()
        
        if "nlu" not in settings: settings["nlu"] = {}
        settings["nlu"]["rule_confidence_threshold"] = self.sb_nlu_threshold.value()
        settings["nlu"]["llm_model"] = self.le_llm_model.text()
        
        if "notifications" not in settings: settings["notifications"] = {}
        settings["notifications"]["timeout_ms"] = self.sb_timeout.value()
        
        if "ui" not in settings: settings["ui"] = {}
        settings["ui"]["theme"] = "dark" if self.chk_dark_theme.isChecked() else "light"
        
        filepath = self.config.config_dir / "settings.json"
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)
        self.config.reload()
        
        QMessageBox.information(self, "Başarılı", "Ayarlar kaydedildi.")

    def _reset_defaults(self):
        self.cb_model_size.setCurrentText("medium")
        self.sb_wake_threshold.setValue(0.5)
        self.sb_nlu_threshold.setValue(0.70)
        self.le_llm_model.setText("gemma4:e2b")
        self.sb_timeout.setValue(3000)
        self.chk_dark_theme.setChecked(True)
