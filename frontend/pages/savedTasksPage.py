import customtkinter

from frontend.components import Confirmation

from backend.methods import executeTask
from backend.managers.savedTaskManager import savedTaskManager
from backend.managers.preferenceManager import preferenceManager

class TaskFrame(customtkinter.CTkFrame): # Each individual saved task
    def __init__(self, master, name):
        super().__init__(master)

        self.configure(fg_color="gray30")

        self.name = name
        self.buttons = []

        self.grid_columnconfigure(3, weight=1)

        self.taskLabel = customtkinter.CTkLabel(self, text=self.name, wraplength=325, justify="left")
        self.taskLabel.grid(row=0, column=0, padx=15, pady=10, sticky="w", columnspan=4)

        self.buttons.append(customtkinter.CTkButton(self, text="Run", command=self.run))
        self.buttons.append(customtkinter.CTkButton(self, text="Rename", command=self.rename))
        self.buttons.append(customtkinter.CTkButton(self, text="Remove", command=self.remove))

        for i, button in enumerate(self.buttons):
            button.configure(width=100, fg_color="gray40", hover_color="gray50")
            button.grid(row=1, column=i, padx=(15,0), pady=10, sticky="w")

    def run(self): # Runs the saved task, asks if enabled
        def run():
            executeTask(savedTaskManager.getTask(self.name))
        if preferenceManager.getState("askRun"):
            Confirmation(self, run, "Run Task", f"Are you sure you want to run:\n\n{self.name}")
        else:
            run()
            
    def rename(self): # Rename the saved task
        maxNameSize = 50

        inputDialog = customtkinter.CTkInputDialog(text=f"Enter the new name for:\n\n{self.name}", title="Rename Task")

        def center(): # Centers it in the middle of the window
            app = self.master.winfo_toplevel()
            appX = app.winfo_x()
            appY = app.winfo_y()

            popupX = appX + 250 # app width - popup width
            popupY = appY + 225 # app height - popup height

            inputDialog.geometry(f"+{popupX}+{popupY}")
        
        self.after(0, center)
        newName = inputDialog.get_input()
        
        if newName is None:
            return
        
        newName = newName.strip()
        if not newName:
            return
        
        if len(newName) > maxNameSize:
            newName = newName[:maxNameSize]

        if not savedTaskManager.renameTask(self.name, newName):
            return
        
        oldName = self.name
        self.name = newName
        self.taskLabel.configure(text=self.name)
        self.master.tasks[newName] = self.master.tasks.pop(oldName)

    def remove(self): # Remove this saved task
        def remove():
            savedTaskManager.removeTask(self.name)
            self.master.removeFrame(self.name)

        if preferenceManager.getState("askRemove"):
            Confirmation(self, remove, "Remove Task", f"Are you sure you want to remove:\n\n{self.name}")
        else:
            remove()
        
class AllTasksFrame(customtkinter.CTkScrollableFrame): # Contains all the saved tasks
    def __init__(self, master):
        super().__init__(master)

        self.configure(fg_color="gray25")

        self.tasks = {}

        self.grid_columnconfigure((0,1), weight=1)

        self.updateButton = customtkinter.CTkButton(self, text="Update", fg_color="gray30", hover_color="gray40", command=master.update)
        self.updateButton.grid(row=0, column=0, padx=5, pady=5, sticky="w")

        self.reloadFrames()

    def addFrame(self, name): # Add a saved task
        frame = TaskFrame(self, name)
        frame.grid(row=len(self.tasks)//2+1, column=len(self.tasks)%2, padx=10, pady=5, sticky="ew")
        self.tasks[name] = frame

    def removeFrame(self, name): # Remove the saved task
        if name in self.tasks:
            self.tasks[name].destroy()
            del self.tasks[name]
            self.updateFrames()

    def updateFrames(self): # Updates the saved tasks
        for i, frame in enumerate(self.tasks.values()):
            frame.grid(row=i//2+1, column=i%2)

    def reloadFrames(self): # Manual reload for saved tasks
        self.grid_remove()

        for frame in list(self.tasks.values()):
            frame.destroy()
        self.tasks.clear()
        
        for i, name in enumerate(savedTaskManager.getAllTasks().keys()):
            frame = TaskFrame(self, name)
            frame.configure(fg_color="gray30")
            frame.grid(row=i//2+1, column=i%2, padx=5, pady=5, sticky="ew")
            self.tasks[name] = frame

        self.grid()

class SavedTasksPageFrame(customtkinter.CTkFrame): # Setup for entire saved tasks page
    def __init__(self, master):
        super().__init__(master)

        self.configure(fg_color="transparent")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.allTasksFrame = AllTasksFrame(self)
        self.allTasksFrame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew", columnspan=2)

    def update(self): # Cover screen when manual reloading
        self.cover = customtkinter.CTkFrame(self)
        self.cover.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.allTasksFrame.reloadFrames()
        self.after(0, lambda: self.allTasksFrame._parent_canvas.yview_moveto(0.0))
        self.after(500, self.cover.destroy)