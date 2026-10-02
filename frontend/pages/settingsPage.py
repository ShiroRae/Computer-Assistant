import customtkinter
import requests

from backend.managers.methodManager import methodManager
from backend.managers.preferenceManager import preferenceManager

class MethodsPage(customtkinter.CTkFrame): # The methods settings
    def __init__(self, master):
        super().__init__(master)

        self.configure(fg_color="transparent")

        self.methods = ["Enable the open method", "Enable the create method", "Enable the copy method", "Enable the move method"]
        self.variables = ["open", "create", "copy", "move"]
        self.switches = []
        self.labels = []

        label = customtkinter.CTkLabel(self, text="Enabling these methods allows the assistant to access and interact with files on this computer.\n" \
        "Please only enable these if you fully understand and consent to this access.\n" \
        "No data will be shared, and any saved details will be stored locally within the data directory.", padx=10, pady=10, corner_radius=5, fg_color="gray30", justify="left")
        label.grid(row=0, column=0, padx=20, pady=20, sticky="w", columnspan=3)
        self.labels.append(label)

        for i, method in enumerate(self.methods):
            label = customtkinter.CTkLabel(self, text=method)
            label.grid(row=i+1, column=0, padx=20, pady=(20,0), sticky="w")

            switch = customtkinter.CTkSwitch(self, text="")
            switch.grid(row=i+1, column=1, padx=20, pady=(20,0))
            self.labels.append(label)
            self.switches.append(switch)

        self.default()

        self.grid_rowconfigure(len(self.methods)+1, weight=1)
        self.grid_columnconfigure(2, weight=1)
        
        self.saveButton = customtkinter.CTkButton(self, text="Save Methods", fg_color="gray30", hover_color="gray40", command=self.updateMethods)
        self.saveButton.grid(row=len(self.methods)+1, column=2, padx=10, pady=10, sticky="se")

    def default(self): # Set to default settings
        for i, switch in enumerate(self.switches):
            if methodManager.isEnabled(self.variables[i]):
                switch.select()
            else:
                switch.deselect()

    def updateMethods(self): # Updates managers
        newSettings = {}
        for i in range(len(self.methods)):
            method = self.variables[i]
            value = bool(self.switches[i].get())
            newSettings[method] = value

        json = {"methods": newSettings}
        methodManager.update(json)

class PreferencesPage(customtkinter.CTkFrame): # The preferences settings
    def __init__(self, master):
        super().__init__(master)

        self.configure(fg_color="transparent")

        self.dropdownText = ["Selected model for tasks", "Max attempts to interpret input"]
        self.dropdownVar = ["selectedModel", "modelAttempts"]
        self.dropdownType = ["string", "int"]
        self.dropdowns = []

        self.switchText = ["Ask before running saved tasks", "Ask before removing saved tasks", "Ask before closing application"]
        self.switchVar = ["askRun", "askRemove", "askExit"]
        self.switches = []
        self.labels = []

        i = 0
        for text in self.dropdownText:
            label = customtkinter.CTkLabel(self, text=text)
            label.grid(row=i, column=0, padx=20, pady=(20,0), sticky="w")

            dropdown = customtkinter.CTkComboBox(self, state="readonly")
            dropdown.grid(row=i, column=1, padx=20, pady=(20,0))

            self.labels.append(label)
            self.dropdowns.append(dropdown)

            i += 1

        self.dropdowns[0].configure(values=self.getModels())
        self.dropdowns[1].configure(values=[str(i) for i in range(1,11)])

        for text in self.switchText:
            label = customtkinter.CTkLabel(self, text=text)
            label.grid(row=i, column=0, padx=20, pady=(20,0), sticky="w")

            switch = customtkinter.CTkSwitch(self, text="")
            switch.grid(row=i, column=1, padx=20, pady=(20,0))

            self.labels.append(label)
            self.switches.append(switch)

            i += 1

        self.default()

        self.grid_rowconfigure(i, weight=1)
        self.grid_columnconfigure(2, weight=1)
        
        self.saveButton = customtkinter.CTkButton(self, text="Save Preferences", fg_color="gray30", hover_color="gray40", command=self.updatePreferences)
        self.saveButton.grid(row=i, column=2, padx=10, pady=10, sticky="se")

    def getModels(self): # Get the models the user has installed
        try:
            response = requests.get("http://localhost:11434/api/tags")
            data = response.json()
            return [model["name"] for model in data.get("models", [])]
        except:
            return ["mistral:7b"]

    def default(self): # Set to default settings
        for i, dropdown in enumerate(self.dropdowns):
            state = preferenceManager.getState(self.dropdownVar[i])
            if state:
                dropdown.set(state)

        for i, switch in enumerate(self.switches):
            if preferenceManager.getState(self.switchVar[i]):
                switch.select()
            else:
                switch.deselect()

    def updatePreferences(self): # Updates managers
        newSettings = {}

        for i in range(len(self.dropdowns)):
            preference = self.dropdownVar[i]
            value = self.dropdowns[i].get()
            if self.dropdownType[i] == "int":
                value = int(value)
            newSettings[preference] = value
            
        for i in range(len(self.switchText)):
            preference = self.switchVar[i]
            value = bool(self.switches[i].get())
            newSettings[preference] = value

        json = {"preferences": newSettings}
        preferenceManager.update(json)

class ContentsFrame(customtkinter.CTkFrame): # The side with the settings
    def __init__(self, master):
        super().__init__(master)

        self.configure(fg_color="gray25")

        self.pages = {}
        self.current = None

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.pages["Methods"] = MethodsPage(self)
        self.pages["Preferences"] = PreferencesPage(self)

        for page in self.pages.values():
            page.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        self.changePage("Methods")

    def changePage(self, page): # Default unsaved changes and change page
        if self.current:
            self.pages[self.current].default()
        self.current = page
        self.pages[page].tkraise()

class SideBarFrame(customtkinter.CTkFrame): # The side to nagivate the settings
    def __init__(self, master, changePage):
        super().__init__(master)

        self.configure(fg_color="gray25")

        self.changePage = changePage
        self.values = ["Methods", "Preferences"]
        self.buttons = []

        for i, value in enumerate(self.values):
            button = customtkinter.CTkButton(self, fg_color="gray30", hover_color="gray40", text=value, command=lambda v=value: self.get(v))
            button.grid(row=i, column=0, padx=11, pady=(11,0))
            self.buttons.append(button)

    def get(self, value): # Get the name of the page being swapped to
        self.changePage(value)

class SettingsPageFrame(customtkinter.CTkFrame): # Setup for entire settings page
    def __init__(self, master):
        super().__init__(master)

        self.configure(fg_color="transparent")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        
        self.contents = ContentsFrame(self)
        self.contents.grid(row=0, column=1, padx=(0,10), pady=10, sticky="nsew")

        self.sideBar = SideBarFrame(self, self.contents.changePage)
        self.sideBar.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")