
import sys
from PySide6.QtWidgets import (
    QWidget, QApplication, QPushButton, QVBoxLayout, QHBoxLayout, QFrame,
    QLabel, QCheckBox
)
from PySide6.QtGui import QPixmap, QPainter, QColor, QPen, QGuiApplication
from PySide6.QtCore import Qt, QRectF, Signal
from mss import mss
import ocr
import reminders
import os

class ScreenshotOverlay(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Take screenshot
        with mss() as sct:
            sct_monitor = sct.monitors[1]  # Main monitor
            self.screenshot_path = sct.shot(mon=1, output="screenshot.png")
        
        self.pixmap = QPixmap(self.screenshot_path)
        self.setGeometry(
            sct_monitor["left"], sct_monitor["top"],
            sct_monitor["width"], sct_monitor["height"]
        )

        # OCR
        self.recognized_texts = ocr.recognize_text_from_image(self.screenshot_path)
        self.text_items = []
        self.selected_texts = set()

        self._init_ui()
        self._create_text_items()

    def _init_ui(self):
        self.background_label = QLabel(self)
        darkened_pixmap = self.pixmap.copy()
        painter = QPainter(darkened_pixmap)
        painter.fillRect(darkened_pixmap.rect(), QColor(0, 0, 0, 150))
        painter.end()
        self.background_label.setPixmap(darkened_pixmap)
        self.background_label.setGeometry(self.rect())

        # Toolbar
        self.toolbar = QFrame(self)
        self.toolbar.setStyleSheet("background-color: rgba(40, 40, 40, 200); border-radius: 10px;")
        toolbar_layout = QHBoxLayout(self.toolbar)

        self.confirm_button = QPushButton("✓")
        self.confirm_button.setStyleSheet("font-size: 24px; color: white; background-color: green;")
        self.confirm_button.clicked.connect(self.on_confirm)
        toolbar_layout.addWidget(self.confirm_button)

        self.cancel_button = QPushButton("✕")
        self.cancel_button.setStyleSheet("font-size: 24px; color: white; background-color: red;")
        self.cancel_button.clicked.connect(self.close)
        toolbar_layout.addWidget(self.cancel_button)

        self.toolbar.setLayout(toolbar_layout)
        self.toolbar.setFixedSize(self.toolbar.sizeHint())
        self.toolbar.move(
            (self.width() - self.toolbar.width()) // 2,
            20
        )

    def _create_text_items(self):
        for text, (nx, ny, nw, nh) in self.recognized_texts:
            abs_x = self.width() * nx
            abs_y = self.height() * ny
            abs_w = self.width() * nw
            abs_h = self.height() * nh

            checkbox = QCheckBox(self)
            checkbox.setGeometry(abs_x, abs_y, abs_w, abs_h)
            checkbox.setStyleSheet("QCheckBox { background-color: rgba(255, 255, 0, 100); }")
            checkbox.stateChanged.connect(lambda state, t=text: self.toggle_text_selection(state, t))
            self.text_items.append(checkbox)
            checkbox.show()

    def toggle_text_selection(self, state, text):
        if state == Qt.Checked:
            self.selected_texts.add(text)
        else:
            self.selected_texts.discard(text)

    def on_confirm(self):
        if not self.selected_texts:
            self.close()
            return

        combined_text = "\n".join(sorted(list(self.selected_texts)))
        reminders.create_reminder_with_attachment(combined_text, self.screenshot_path)
        self.close()

    def closeEvent(self, event):
        # Clean up the screenshot file
        if os.path.exists(self.screenshot_path):
            os.remove(self.screenshot_path)
        super().closeEvent(event)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    # This is for testing the overlay directly
    # You'd need a 'test.png' to exist
    with open("test.png", "w") as f: # Create a dummy file
        f.write("")
    
    # Mock the OCR result for testing
    ocr.recognize_text_from_image = lambda img_path: [
        ("Hello World", (0.1, 0.2, 0.3, 0.1)),
        ("PySide6 Demo", (0.4, 0.5, 0.2, 0.05))
    ]
    
    overlay = ScreenshotOverlay()
    overlay.screenshot_path = "test.png" # Override path for test
    overlay.showFullScreen()
    sys.exit(app.exec())
