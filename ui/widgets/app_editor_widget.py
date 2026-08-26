# ─────────────────────────────────────────────
# hey-gemma / ui/widgets/app_editor_widget.py
# apps.json yönetim arayüzü
# ─────────────────────────────────────────────

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QHeaderView, QMessageBox, QDialog, QListWidget, QListWidgetItem)
from PyQt6.QtCore import Qt, QThread, pyqtSignal

from utils.config_manager import ConfigManager
from core.app_scanner import AppScanner

class ScannerThread(QThread):
    finished_scan = pyqtSignal(dict)
    
    def run(self):
        scanner = AppScanner()
        apps = scanner.scan_all()
        self.finished_scan.emit(apps)

class AppEditorWidget(QWidget):
    def __init__(self, config_manager: ConfigManager):
        super().__init__()
        self.config = config_manager
        self._init_ui()
        self.load_data()
        
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["Takma Ad", "Uygulama Yolu"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("Satır Ekle")
        self.btn_remove = QPushButton("Seçiliyi Sil")
        self.btn_scan = QPushButton("Sistemi Tara")
        self.btn_save = QPushButton("Kaydet")
        self.btn_save.setObjectName("primaryButton")
        
        self.btn_add.clicked.connect(self._add_row)
        self.btn_remove.clicked.connect(self._remove_row)
        self.btn_scan.clicked.connect(self._scan_system)
        self.btn_save.clicked.connect(self._save_data)
        
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_remove)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_scan)
        btn_layout.addWidget(self.btn_save)
        
        layout.addWidget(self.table)
        layout.addLayout(btn_layout)

    def load_data(self):
        apps = self.config.get_apps()
        self.table.setRowCount(len(apps))
        for row, (name, path) in enumerate(apps.items()):
            self.table.setItem(row, 0, QTableWidgetItem(name))
            self.table.setItem(row, 1, QTableWidgetItem(path))
            
    def _add_row(self):
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem("yeni_uygulama"))
        self.table.setItem(row, 1, QTableWidgetItem("/yol/..."))
        
    def _remove_row(self):
        for item in self.table.selectedItems():
            self.table.removeRow(item.row())

    def _save_data(self):
        apps = {}
        for row in range(self.table.rowCount()):
            name_item = self.table.item(row, 0)
            path_item = self.table.item(row, 1)
            if name_item and path_item:
                name = name_item.text().strip()
                path = path_item.text().strip()
                if name and path:
                    apps[name] = path
                    
        self.config.save_apps(apps)
        QMessageBox.information(self, "Başarılı", "Uygulama listesi kaydedildi.")

    def _scan_system(self):
        self.btn_scan.setEnabled(False)
        self.btn_scan.setText("Taranıyor...")
        
        self.thread = ScannerThread()
        self.thread.finished_scan.connect(self._on_scan_finished)
        self.thread.start()
        
    def _on_scan_finished(self, apps: dict):
        self.btn_scan.setEnabled(True)
        self.btn_scan.setText("Sistemi Tara")
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Sistemdeki Uygulamalar")
        dialog.resize(600, 400)
        d_layout = QVBoxLayout(dialog)
        
        list_widget = QListWidget()
        list_widget.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        
        for name, path in sorted(apps.items()):
            item = QListWidgetItem(f"{name} ({path})")
            item.setData(Qt.ItemDataRole.UserRole, (name, path))
            list_widget.addItem(item)
            
        d_layout.addWidget(list_widget)
        
        btn_add_selected = QPushButton("Seçilenleri Ekle")
        d_layout.addWidget(btn_add_selected)
        
        def add_selected():
            for item in list_widget.selectedItems():
                name, path = item.data(Qt.ItemDataRole.UserRole)
                row = self.table.rowCount()
                self.table.insertRow(row)
                self.table.setItem(row, 0, QTableWidgetItem(name))
                self.table.setItem(row, 1, QTableWidgetItem(path))
            dialog.accept()
            
        btn_add_selected.clicked.connect(add_selected)
        dialog.exec()
