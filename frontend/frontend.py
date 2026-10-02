import customtkinter

from frontend.components import Confirmation
from frontend.pages.mainPage import MainPageFrame
from frontend.pages.settingsPage import SettingsPageFrame
from frontend.pages.savedTasksPage import SavedTasksPageFrame

from backend.managers.preferenceManager import preferenceManager

customtkinter.set_appearance_mode("Dark")
customtkinter.set_default_color_theme("blue")

class MenuBarFrame(customtkinter.CTkFrame): # On the top to change between main pages
    def __init__(self, master):
        super().__init__(master)

        self.configure(fg_color="gray15")

        self.grid_columnconfigure((0,1,2), weight=1)

        self.buttons = {}

        self.buttons["main"] = customtkinter.CTkButton(self, text="Home", command=lambda: master.switch("main"))
        self.buttons["tasks"] = customtkinter.CTkButton(self, text="Saved Tasks", command=lambda: master.switch("tasks"))
        self.buttons["settings"] = customtkinter.CTkButton(self, text="Settings", command=lambda: master.switch("settings"))

        for i, button in enumerate(self.buttons.values()):
            button.configure(width=250, fg_color="gray20", hover_color="gray30")
            button.grid(row=0, column=i, padx=0, pady=10)

class ComputerAssistantApp(customtkinter.CTk): # The entire application setup
    def __init__(self):
        super().__init__()

        self.title("Computer Assistant")
        self.geometry("800x600")
        self.resizable(False, False)
        self.attributes("-fullscreen", False)
        self.configure(fg_color="gray20")
        self.protocol("WM_DELETE_WINDOW", self.onClosing)

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.frames = {}

        self.menuBar = MenuBarFrame(self)
        self.menuBar.configure(corner_radius=0)
        self.menuBar.grid(row=0, column=0, sticky="nsew")

        self.frames["main"] = MainPageFrame(self)
        self.frames["tasks"] = SavedTasksPageFrame(self)
        self.frames["settings"] = SettingsPageFrame(self)

        for frame in self.frames.values():
            frame.configure(corner_radius=0)
            frame.grid(row=1, column=0, sticky="nsew")

        self.switch("main")

    def onClosing(self): # Checks if enabled, asks if they want to close or not
        if preferenceManager.getState("askExit"):
            Confirmation(self, self.destroy, "Close Window", "Are you sure you want to close the application?")
        else:
            self.destroy()

    def switch(self, name): # Switches main page
        self.frames[name].tkraise()
        for key, button in self.menuBar.buttons.items():
            if key == name:
                button.configure(fg_color="transparent", hover_color="gray15", state="disabled")
            elif button.cget("state") == "disabled":
                button.configure(fg_color="gray20", hover_color="gray30", state="normal")