# ─────────────────────────────────────────────
# hey-gemma / ui/widgets/command_editor_widget.py
# commands.json yönetim arayüzü
# ─────────────────────────────────────────────

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QHeaderView, QMessageBox)
from utils.config_manager import ConfigManager

class CommandEditorWidget(QWidget):
    def __init__(self, config_manager: ConfigManager):
        super().__init__()
        self.config = config_manager
        self._init_ui()
        self.load_data()
        
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Tetikleyici Metin (Regex)", "Intent Tipi", "Parametreler (JSON)"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("Satır Ekle")
        self.btn_remove = QPushButton("Seçiliyi Sil")
        self.btn_test = QPushButton("Test Et")
        self.btn_save = QPushButton("Kaydet")
        self.btn_save.setObjectName("primaryButton")
        
        self.btn_add.clicked.connect(self._add_row)
        self.btn_remove.clicked.connect(self._remove_row)
        self.btn_save.clicked.connect(self._save_data)
        
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_remove)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_test)
        btn_layout.addWidget(self.btn_save)
        
        layout.addWidget(self.table)
        layout.addLayout(btn_layout)

    def load_data(self):
        import json
        commands = self.config.get_commands()
        self.table.setRowCount(len(commands))
        row = 0
        for pattern, data in commands.items():
            self.table.setItem(row, 0, QTableWidgetItem(pattern))
            self.table.setItem(row, 1, QTableWidgetItem(data.get("intent", "")))
            self.table.setItem(row, 2, QTableWidgetItem(json.dumps(data.get("slots", {}), ensure_ascii=False)))
            row += 1
            
    def _add_row(self):
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem("yeni_regex"))
        self.table.setItem(row, 1, QTableWidgetItem("open_app"))
        self.table.setItem(row, 2, QTableWidgetItem("{}"))
        
    def _remove_row(self):
        for item in self.table.selectedItems():
            self.table.removeRow(item.row())

    def _save_data(self):
        import json
        commands = {}
        for row in range(self.table.rowCount()):
            pattern_item = self.table.item(row, 0)
            intent_item = self.table.item(row, 1)
            slots_item = self.table.item(row, 2)
            
            if pattern_item and intent_item:
                pattern = pattern_item.text().strip()
                intent = intent_item.text().strip()
                slots_str = slots_item.text().strip() if slots_item else "{}"
                
                if pattern and intent:
                    try:
                        slots = json.loads(slots_str)
                    except:
                        slots = {}
                    commands[pattern] = {"intent": intent, "slots": slots}
                    
        self.config.save_commands(commands)
        QMessageBox.information(self, "Başarılı", "Komutlar kaydedildi.")
