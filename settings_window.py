
import sys
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QApplication
)
from PySide6.QtCore import Signal, Qt

class SettingsWindow(QWidget):
    hotkey_changed = Signal(str)

    def __init__(self, settings):
        super().__init__()
        self.settings = settings
        self.setWindowTitle("Settings")
        self.setWindowFlags(Qt.WindowStaysOnTopHint)

        self.layout = QVBoxLayout(self)

        self.label = QLabel("Enter new hotkey combination:", self)
        self.layout.addWidget(self.label)

        self.hotkey_input = QLineEdit(self)
        self.hotkey_input.setText(self.settings.get_hotkey())
        self.layout.addWidget(self.hotkey_input)

        self.save_button = QPushButton("Save and Restart Listener", self)
        self.save_button.clicked.connect(self.save_settings)
        self.layout.addWidget(self.save_button)

        self.setLayout(self.layout)

    def save_settings(self):
        new_hotkey = self.hotkey_input.text()
        if new_hotkey:
            self.settings.set_hotkey(new_hotkey)
            self.hotkey_changed.emit(new_hotkey)
            self.close()

if __name__ == '__main__':
    # This allows testing the settings window independently
    from settings import Settings
    
    app = QApplication(sys.argv)
    
    # Create dummy settings for the test
    test_settings = Settings("test_settings_window.json")
    
    window = SettingsWindow(test_settings)
    
    def on_hotkey_change(key):
        print(f"Hotkey changed signal received: {key}")
        
    window.hotkey_changed.connect(on_hotkey_change)
    window.show()
    
    sys.exit(app.exec())
