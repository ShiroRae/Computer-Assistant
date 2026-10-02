import json

class SavedTaskManager: # Manages access to the saved tasks json
    def __init__(self):
        self.path = "data/saved_tasks.json"
        self.tasks = {}
        self.load()
    
    def load(self): # Gets the data, default and creates if nonexistant
        try:
            with open(self.path, "r") as f:
                data = json.load(f)
                self.tasks = data.get("saved_tasks", {})
        except FileNotFoundError:
            self.tasks = {}
            with open(self.path, "w") as f:
                json.dump({ "saved_tasks": {} }, f, indent=4)
    
    def update(self): # Updates the file with new data
        with open(self.path, "w") as f:
            json.dump({ "saved_tasks": self.tasks }, f, indent=4)

    def addTask(self, name, task): # Adds a new saved task
        self.tasks[name] = task
        self.update()

    def renameTask(self, oldName, newName): # Renames an existing task
        if oldName not in self.tasks or newName in self.tasks:
            return False
        
        newTasks = {}
        for key, value in self.tasks.items():
            if key == oldName:
                newTasks[newName] = value
            else:
                newTasks[key] = value

        self.tasks = newTasks
        self.update()
        return True

    def removeTask(self, name): # Removes a saved task
        if name in self.tasks:
            del self.tasks[name]
            self.update()

    def getTask(self, name): # Gets the task's name
        return self.tasks.get(name)
        
    def getAllTasks(self): # Get all the tasks
        return self.tasks

savedTaskManager = SavedTaskManager() # Allows for it to work between multiple files