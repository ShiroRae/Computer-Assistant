import os
os.makedirs("data", exist_ok=True)
os.makedirs("files", exist_ok=True)

from frontend.frontend import ComputerAssistantApp

app = ComputerAssistantApp()
app.mainloop()