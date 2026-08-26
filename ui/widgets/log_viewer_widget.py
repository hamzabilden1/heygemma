# ─────────────────────────────────────────────
# hey-gemma / ui/widgets/log_viewer_widget.py
# logs/history.jsonl okuma ve görüntüleme arayüzü
# ─────────────────────────────────────────────

import json
from pathlib import Path
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QHeaderView, QLineEdit, QMessageBox)
from PyQt6.QtGui import QColor

class LogViewerWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.log_file = Path("logs/history.jsonl")
        self._init_ui()
        self.load_logs()
        
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # Search / Filter
        filter_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Loglarda ara...")
        self.search_input.textChanged.connect(self._filter_table)
        filter_layout.addWidget(self.search_input)
        
        # Table
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Zaman", "Transkript", "Intent", "Durum", "Süre(ms)"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setAlternatingRowColors(True)
        
        # Bottom Buttons
        btn_layout = QHBoxLayout()
        self.btn_refresh = QPushButton("Yenile")
        self.btn_clear = QPushButton("Logları Temizle")
        
        self.btn_refresh.clicked.connect(self.load_logs)
        self.btn_clear.clicked.connect(self._clear_logs)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_refresh)
        btn_layout.addWidget(self.btn_clear)
        
        layout.addLayout(filter_layout)
        layout.addWidget(self.table)
        layout.addLayout(btn_layout)

    def load_logs(self):
        self.table.setRowCount(0)
        if not self.log_file.exists():
            return
            
        logs = []
        try:
            with open(self.log_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        logs.append(json.loads(line))
        except Exception:
            pass
            
        # Son 500 kaydı sondan başa göster
        logs = logs[-500:]
        logs.reverse()
        
        self.table.setRowCount(len(logs))
        for row, entry in enumerate(logs):
            time_str = entry.get("timestamp", "").split("T")[1][:8] if "T" in entry.get("timestamp", "") else ""
            t_item = QTableWidgetItem(time_str)
            raw_item = QTableWidgetItem(entry.get("raw_text", ""))
            
            intent_dict = entry.get("intent", {})
            intent_str = f"{intent_dict.get('type', '')} ({intent_dict.get('engine', '')})"
            i_item = QTableWidgetItem(intent_str)
            
            res_dict = entry.get("result", {})
            success = res_dict.get("success", False)
            msg = res_dict.get("message", "")
            err = res_dict.get("error", "")
            status_text = msg if success else f"{msg} - {err}"
            s_item = QTableWidgetItem(status_text)
            
            if success:
                s_item.setForeground(QColor("#a6e3a1"))
            else:
                s_item.setForeground(QColor("#f38ba8"))
                
            dur_item = QTableWidgetItem(str(entry.get("duration_ms", 0)))
            
            self.table.setItem(row, 0, t_item)
            self.table.setItem(row, 1, raw_item)
            self.table.setItem(row, 2, i_item)
            self.table.setItem(row, 3, s_item)
            self.table.setItem(row, 4, dur_item)

    def _filter_table(self, text):
        text = text.lower()
        for row in range(self.table.rowCount()):
            match = False
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item and text in item.text().lower():
                    match = True
                    break
            self.table.setRowHidden(row, not match)

    def _clear_logs(self):
        reply = QMessageBox.question(self, "Onay", "Tüm log geçmişini silmek istediğinize emin misiniz?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            if self.log_file.exists():
                self.log_file.write_text("")
            self.load_logs()
