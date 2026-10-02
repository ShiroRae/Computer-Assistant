import customtkinter
import threading

from backend.backend import processTask
from backend.managers.savedTaskManager import savedTaskManager

class Message(customtkinter.CTkFrame): # The individual message
    def __init__(self, master, value, who, task=None):
        super().__init__(master)

        self.configure(fg_color="transparent")

        self.task = task
        self.hidden = False
        self.hideTimer = None

        self.label = customtkinter.CTkLabel(self, corner_radius=10, text=value, text_color="black", padx=4, pady=6, wraplength=(self.master.winfo_width()-150), justify="left")
        self.label.configure(fg_color="#ADD8E6" if who == "input" else "white")
        self.label.grid(row=0, column=0, padx=10, pady=5, sticky="e" if who == "input" else "w")

        if who == "input":
            self.button = customtkinter.CTkButton(self, text="Copy", width=30)
            self.button.configure(command=self.copy)
            self.button.grid(row=1, column=0, padx=10, pady=5, sticky="e")
            self.label.bind("<Button-1>", self.onClick)
            self.hide()
        elif who == "output" and self.task:
            self.button = customtkinter.CTkButton(self, text="Save", width=30)
            self.button.configure(command=self.save)
            self.button.grid(row=1, column=0, padx=10, pady=5, sticky="w")
            self.label.bind("<Button-1>", self.onClick)
            self.hide()
        
    def copy(self): # Copy the prompt so they can easily retry
        self.clipboard_clear()
        self.clipboard_append(self.label.cget("text"))

    def save(self): # Add a successful task to saved tasks
        maxNameSize = 50

        inputDialog = customtkinter.CTkInputDialog(text="Enter the name for this task:", title="Name Task")

        def center(): # Centers it in the middle of the window
            app = self.master.winfo_toplevel()
            appX = app.winfo_x()
            appY = app.winfo_y()

            popupX = appX + 250 # app width - popup width
            popupY = appY + 225 # app height - popup height

            inputDialog.geometry(f"+{popupX}+{popupY}")

        self.after(0, center)
        name = inputDialog.get_input()

        if name is None:
            return
        
        name = name.strip()
        if not name:
            return
        
        if len(name) > maxNameSize:
            name = name[:maxNameSize]
        
        savedTaskManager.addTask(name, self.task)

    def onClick(self, event=None): # Reveals/hides extra buttons
        if self.hidden:
            self.show()
        else:
            self.hide()

    def hide(self): # Hides the extra buttons
        self.button.grid_remove()
        self.hidden = True

        if self.hideTimer is not None:
            self.after_cancel(self.hideTimer)
            self.hideTimer = None

    def show(self): # Shows the extra buttons
        self.button.grid()
        self.hidden = False
        self.hideTimer = self.after(5000, self.hide)

class MessagesFrame(customtkinter.CTkScrollableFrame): # Where the user can see the messages
    def __init__(self, master):
        super().__init__(master)

        self.configure(fg_color="gray25")

        self.maxMessages = 20
        self.messages = []
        self.columnconfigure(0, weight=1)

        self.addMessage("If you are confused about the program itself, ask for help.\nIf it is instead related to the commands, ask for commands.", "output")

    def addMessage(self, value, who, task=None): # Add a new message
        messageNum = len(self.messages)
        if messageNum == self.maxMessages:
            oldMessage = self.messages.pop(0)
            oldMessage.destroy()

            for i, message in enumerate(self.messages):
                message.grid_configure(row=i)
        
        message = Message(self, value, who, task)
        message.grid(row=messageNum, column=0, sticky="e" if who == "input" else "w")

        self.messages.append(message)
        self.after(3, lambda: self._parent_canvas.yview_moveto(1.0))
        
class InputFrame(customtkinter.CTkFrame): # Where the user types prompts
    def __init__(self, master):
        super().__init__(master)
        
        self.configure(fg_color="gray25")

        self.maxTextSize = 500
        self.locked = False
        self.columnconfigure(0, weight=1)

        self.inputBox = customtkinter.CTkTextbox(self, wrap="word", height=76)
        self.inputBox.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.inputBox.configure(fg_color="grey30", text_color="white")
        self.inputBox.bind("<Return>", self.sendTask)
        self.inputBox.bind("<Key>", lambda e: self.inputBox.edit_modified(True))
        self.inputBox.bind("<<Modified>>", self.beyondMaxTextSize)

        self.submitButton = customtkinter.CTkButton(self, text="Send\nTask", height=76, width=80, fg_color="gray30", hover_color="gray", command=self.sendTask)
        self.submitButton.grid(row=0, column=1, padx=(0, 10), pady=10)

    def beyondMaxTextSize(self, event=None): # Keeps the string within the max i set, which was 500
        self.inputBox.edit_modified(False)
        text = self.inputBox.get("1.0", "end-1c")
        if len(text) > self.maxTextSize:
            self.inputBox.delete(f"1.0 + {self.maxTextSize}c", "end-1c")

    def sendTask(self, event=None): # Add the message and pass on the prompt
        if self.locked == True:
            return "break"
        
        self.beyondMaxTextSize()
        text = self.inputBox.get("1.0", "end-1c")
        if not text.strip():
            return "break"
        self.inputBox.delete("1.0", "end")

        self.locked = True
        self.master.receiveTask(text)
        return "break"
    
class MainPageFrame(customtkinter.CTkFrame): # Setup for entire main page
    def __init__(self, master):
        super().__init__(master)

        self.configure(fg_color="transparent")

        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)
        self.grid_columnconfigure(0, weight=1)

        self.messagesFrame = MessagesFrame(self)
        self.messagesFrame.grid(row=0, column=0, padx=10, pady=(10,0), sticky="nsew")

        self.inputFrame = InputFrame(self)
        self.inputFrame.grid(row=1, column=0, padx=10, pady=10, sticky="ew")

    def receiveTask(self, task): # Receive their task, add their message then pass it on
        self.messagesFrame.addMessage(task, "input")
        self.messagesFrame.after(0, lambda: self.messagesFrame._parent_canvas.yview_moveto(1.0))
        threading.Thread(target=self.sendToBackend, args=(task,), daemon=True).start()

    def sendToBackend(self, task): # Sends to the LLM, then pass on the final output
        success, output, taskDetails = processTask(task)
        self.messagesFrame.after(100, lambda: self.sendOutput(success, output, taskDetails))

    def sendOutput(self, success, output, taskDetails): # Add the output message, with extra buttons based on conditionals
        if success:
            self.messagesFrame.addMessage(output, "output", taskDetails)
        else: 
            self.messagesFrame.addMessage(output, "output")
        self.inputFrame.locked = False
        self.messagesFrame.after(0, lambda: self.messagesFrame._parent_canvas.yview_moveto(1.0))