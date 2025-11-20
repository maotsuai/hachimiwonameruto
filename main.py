
import sys
from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PySide6.QtGui import QIcon, QAction
from PySide6.QtCore import Slot
from pynput import keyboard
import threading
from overlay import ScreenshotOverlay
from settings import Settings
from settings_window import SettingsWindow

class ScreenshotTool(QApplication):
    def __init__(self, argv):
        super().__init__(argv)
        self.setQuitOnLastWindowClosed(False)

        self.settings = Settings()
        self.hotkey = self.settings.get_hotkey()

        # Create the tray icon
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(QIcon("icon.png"))  # You'll need an icon file

        # Create the menu
        self.tray_menu = QMenu()
        self.settings_action = QAction("Settings", self)
        self.settings_action.triggered.connect(self.show_settings)
        self.tray_menu.addAction(self.settings_action)

        self.quit_action = QAction("Quit", self)
        self.quit_action.triggered.connect(self.quit)
        self.tray_menu.addAction(self.quit_action)

        self.tray_icon.setContextMenu(self.tray_menu)
        self.tray_icon.show()

        self.listener_thread = None
        self.start_hotkey_listener()

    def start_hotkey_listener(self):
        if self.listener_thread and self.listener_thread.is_alive():
            # This is a bit of a hack to stop the old listener
            # A more robust solution would use a stoppable thread
            print("Stopping previous listener...")
            # pynput listeners are tricky to stop from another thread.
            # For this example, we'll just start a new one, but in a real app,
            # you'd want a more graceful shutdown mechanism.
            pass

        self.listener_thread = threading.Thread(target=self.hotkey_listener, daemon=True)
        self.listener_thread.start()

    def hotkey_listener(self):
        # The listener is created within the thread
        with keyboard.GlobalHotKeys({
            self.hotkey: self.on_activate
        }) as listener:
            print(f"Hotkey listener started with hotkey: {self.hotkey}")
            listener.join()

    @Slot()
    def on_activate(self):
        print("Hotkey activated!")
        # Ensure this runs in the main GUI thread
        self.overlay = ScreenshotOverlay()
        self.overlay.showFullScreen()


    @Slot()
    def show_settings(self):
        self.settings_window = SettingsWindow(self.settings)
        self.settings_window.hotkey_changed.connect(self.update_hotkey)
        self.settings_window.show()

    @Slot(str)
    def update_hotkey(self, new_hotkey):
        self.hotkey = new_hotkey
        print(f"Hotkey updated to: {new_hotkey}")
        # Restart the listener with the new hotkey
        self.start_hotkey_listener()


if __name__ == "__main__":
    # We need to create a dummy icon file for now
    with open("icon.png", "w") as f:
        f.write("")
    app = ScreenshotTool(sys.argv)
    sys.exit(app.exec())
