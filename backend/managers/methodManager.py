import json

class MethodManager: # Manages access to the methods json
    def __init__(self):
        self.path = "data/methods.json"
        self.methods = {}
        self.load()
    
    def load(self): # Gets the data, default and creates if nonexistant
        try:
            with open(self.path, "r") as f:
                data = json.load(f)
                self.methods = data.get("methods", {})
        except FileNotFoundError:
            self.methods = {
                "open": False,
                "create": False,
                "copy": False,
                "move": False
            }
            with open(self.path, "w") as f:
                json.dump({ "methods": self.methods }, f, indent=4)
    
    def update(self, newSettings): # Updates the file with new settings and the manager
        with open(self.path, "w") as f:
            json.dump(newSettings, f, indent=4)
        self.load()

    def isEnabled(self, method): # Returns if it's enabled
        return self.methods.get(method, True)

methodManager = MethodManager() # Allows for it to work between multiple files