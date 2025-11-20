
import json
import os

class Settings:
    def __init__(self, filename="settings.json"):
        self.filepath = filename
        self.defaults = {
            "hotkey": "<cmd>+<shift>+1"
        }
        self.settings = self._load()

    def _load(self):
        if not os.path.exists(self.filepath):
            return self.defaults.copy()
        try:
            with open(self.filepath, "r") as f:
                settings = json.load(f)
                # Ensure all keys from defaults are present
                for key, value in self.defaults.items():
                    if key not in settings:
                        settings[key] = value
                return settings
        except (json.JSONDecodeError, IOError):
            return self.defaults.copy()

    def _save(self):
        try:
            with open(self.filepath, "w") as f:
                json.dump(self.settings, f, indent=4)
        except IOError as e:
            print(f"Error saving settings: {e}")

    def get(self, key):
        return self.settings.get(key, self.defaults.get(key))

    def set(self, key, value):
        self.settings[key] = value
        self._save()

    def get_hotkey(self):
        return self.get("hotkey")

    def set_hotkey(self, hotkey_str):
        self.set("hotkey", hotkey_str)

if __name__ == '__main__':
    # Test the settings functionality
    settings = Settings("test_settings.json")
    
    print(f"Initial hotkey: {settings.get_hotkey()}")
    
    # Change and save a new hotkey
    new_key = "<cmd>+<shift>+2"
    settings.set_hotkey(new_key)
    print(f"Set new hotkey: {settings.get_hotkey()}")
    
    # Verify it's saved by reloading
    reloaded_settings = Settings("test_settings.json")
    print(f"Reloaded hotkey: {reloaded_settings.get_hotkey()}")
    assert reloaded_settings.get_hotkey() == new_key
    
    # Clean up the test file
    os.remove("test_settings.json")
    print("Settings test finished.")
