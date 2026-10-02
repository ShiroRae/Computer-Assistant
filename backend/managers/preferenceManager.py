import json

class PreferenceManager: # Manages access to the preference json
    def __init__(self):
        self.path = "data/preferences.json"
        self.preferences = {}
        self.load()
    
    def load(self): # Gets the data, default and creates if nonexistant
        try:
            with open(self.path, "r") as f:
                data = json.load(f)
                self.preferences = data.get("preferences", {})
        except FileNotFoundError:
            self.preferences = {
                "selectedModel": "mistral:7b",
                "modelAttempts": 3,
                "askRun": True,
                "askRemove": True,
                "askExit": True
            }
            with open(self.path, "w") as f:
                json.dump({ "preferences": self.preferences }, f, indent=4)
                
    def update(self, newSettings): # Updates the file with new settings and the manager
        with open(self.path, "w") as f:
            json.dump(newSettings, f, indent=4)
        self.load()

    def getState(self, preference): # Returns if it's enabled
        return self.preferences.get(preference, None)
    
preferenceManager = PreferenceManager() # Allows for it to work between multiple files