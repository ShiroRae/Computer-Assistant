import customtkinter

class Confirmation(customtkinter.CTkToplevel): # Setups any confirmation window
    def __init__(self, master, givenCommand, title=None, message=None):
        super().__init__(master)

        self.title(title if title is not None else "Confirmation Popup")
        self.geometry("300x150")
        self.center()
        self.resizable(False, False)
        self.attributes("-fullscreen", False)
        self.configure(fg_color="gray20")

        self.grid_columnconfigure((0,1), weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)

        self.givenCommand = givenCommand

        self.label = customtkinter.CTkLabel(self, text=message if message is not None else "Are you sure?", wraplength=260, justify="center")
        self.label.grid(row=0, column=0, columnspan=2, padx=20, pady=20, sticky="nsew")
        self.accept = customtkinter.CTkButton(self, fg_color="gray30", hover_color="gray40", text="Yes", command=self.confirm)
        self.accept.grid(row=1, column=0, padx=20, pady=(0,20), sticky="e")
        self.deny = customtkinter.CTkButton(self, fg_color="gray30", hover_color="gray40", text="No", command=self.destroy)
        self.deny.grid(row=1, column=1, padx=20, pady=(0,20), sticky="w")

        self.grab_set()  # Force focus to this

    def confirm(self): # Executes the given command
        self.destroy()
        self.givenCommand()

    def center(self): # Centers it in the middle of the window
        app = self.master.winfo_toplevel()
        appX = app.winfo_x()
        appY = app.winfo_y()

        popupX = appX + 250 # app width - popup width
        popupY = appY + 225 # app height - popup height

        self.geometry(f"+{popupX}+{popupY}")