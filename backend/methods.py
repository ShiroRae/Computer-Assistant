import os
import textwrap
import shutil

from backend.managers.methodManager import methodManager
from backend.utils import findInStartMenu, isSafePath, cleanPath

def openMethod(details): # Opens a file, folder, program or website
    try:
        type_ = details.get("Type")
        name = details.get("Name")

        if name == "":
            return False, f"Missing target name."

        if type_.lower() == "website":
            url = name
            if not url.startswith(("http://", "https://")):
                url = "https://" + url
            os.startfile(url)
            return True, f"{url} opened."
        elif type_.lower() == "application":
            startPath = findInStartMenu(name.lower())
            if startPath:
                os.startfile(startPath)
                return True, f"{name.capitalize()} opened."
            
        try:
            os.startfile(name)
            return True, f"{name.capitalize()} opened."
        except FileNotFoundError:
            name = os.path.basename(name)

            path = cleanPath(name, details.get("Path", ""))

            os.startfile(path)
            return True, f"{name} opened at {path}."
    except Exception as e:
        return False, f"Error: {e}."

def createMethod(details): # Creates a file or folder
    try:
        type_ = details.get("Type")
        name = os.path.basename(details.get("Name"))

        if name == "":
            return False, f"Missing target name."

        path = cleanPath(name, details.get("Path", ""))

        if os.path.isdir(path) or os.path.isfile(path):
            return False, f"{name} already exists."
        if type_.lower() == "folder":
            os.makedirs(path)
            return True, f"{name} created at {path}."
        else:
            file = open(path, "w")
            return True, f"{name} created at {path}."
    except Exception as e:
        return False, f"Error: {e}."
    
def transferMethod(intent, details): # Contains both the copy and move as they are functionally the same
    try:
        name = os.path.basename(details.get("Name"))

        if name == "":
            return False, f"Missing target name."

        path = cleanPath(name, details.get("Path"))

        destination = cleanPath(name, details.get("Destination"))

        if not isSafePath(path) or not isSafePath(destination):
            return False, f"Either {path} or {destination} was dangerous.\nIt has automatically been restricted."

        if os.path.isdir(path) or os.path.isfile(path):
            if os.path.exists(destination): # If already exists, rename
                base, ext = destination, ""
                if os.path.isfile(destination):
                    base, ext = os.path.splitext(destination)
                temp = destination
                count = 1
                while os.path.exists(temp):
                    temp = f"{base} ({count}){ext}"
                    count += 1
                destination = temp

            if intent == "move":
                shutil.move(path, destination)
                return True, f"{name} was moved to {destination}."
            elif intent == "copy":
                if os.path.isfile(path):
                    shutil.copy2(path, destination)
                elif os.path.isdir(path):
                    shutil.copytree(path, destination)
                return True, f"{name} was copied to {destination}."
        else:
            return False, f"{name} was not found in {destination}.\nPlease try again or be more specific."      
    except Exception as e:
        return False, f"Error: {e}."
    
def helpMethod(): # Informs the user about the program
    return None, textwrap.dedent("""\
        Home:
            This is where the majority of your experience will be.
            Type in the task you want the assistant to do.
            If you find the command is restricted, go to settings and enable it.
                                 
            You can click messages and reveal a button depending on the type of message.
            The left side is the outputs, you can save the task for future use.
            The right side is your inputs, you can copy the input incase you need to resend.
                                 
        Saved Tasks:
            Any outputs you saved in home will appear here for repeated and fast use.
            If you are unsure how to save tasks, try clicking a successful task's output.
            Be aware some functions may not perform well, such as move or copy.
                                 
            There are 4 buttons to be found.
            The update button will refresh the tasks, try if you don't see the one you looking for.
            The run button will run the task with a faster speed than running through home.
            The rename button allows you to change the name of the task.
            The remove button will delete it from saved tasks, reducing potential bloat.
                                 
        Settings:
            You can change the settings for this assistant/application.
            In the current build you can enable methods and change preferences.
                                 
            Methods allows you to change which command you have enabled.
            Methods are be disabled by default as they may invade file privacy.
            Enabling such commands mean you consent to the application accessing files.
                                 
            Preferences allows you to change certain aspects of the application.
                                 
            More settings may come in future builds.
                                 
        Others:
            Some basic safety checks have been implemented so important files may not be touched.
            Please be careful nevertheless incase it pries through cracks.
            If you are unsure on some of the commands, ask for the commands that are implemented. """)

def commandsMethod(): # Informs the user of the available methods.
    return None, textwrap.dedent("""\
        General Info:
            For files, if you specify no path, it will assume it is within the local directory files.
            Please try to specify the extension of a file, such as ".txt" or ".docx".
                                 
        List of available commands:
        Open:
            Opens a file, folder, website or application of your choice. Please specify a path if needed.
            Applications within the start menu do not need a path.
            Websites should at the minimum contain ".com" or equivalant.
            Currently, UWP apps are unavailable.
            An example open prompt would be "Can you open the example.txt in documents."
        Create:
            Creates a file or folder. Please specify a path.
            Creation of files requires a valid pathway/folders.
            An example create prompt would be "Can you create an example.txt."
        Copy, Move:
            Copies or moves a file or folder to another location. Please specify a path.
            If it already exists, renames the file/folder with (x) number.
            Some folders have been restricted, such as downloads, or any path using windows.
            An example move prompt would be "Can you move the example.txt from downloads into documents."
        Help:
            Explains components of the application incase you are lost.
            If it is your first time or unsure about something, please check it out.
        Commands:
            List of commands this assistant can perform in this build. """)

def executeTask(task): # Determines which task to execute
    intent = task.get("Intent", "unknown").lower()
    details = task.get("Details", {})

    print(f"Detected Intent: {intent}")
    print(f"Detected Details: {details}")

    if methodManager.isEnabled(intent):
        if intent == "open":
            return openMethod(details)
        elif intent == "create":
            return createMethod(details)
        elif intent == "move" or intent == "copy":
            return transferMethod(intent, details)
        elif intent == "help":
            return helpMethod()
        elif intent == "commands":
            return commandsMethod()
        else:
            return False, "I don't know which function you want to run.\nPlease try again or be more specific."
    else:
        return False, f"This method has been disabled.\nIf you wish to use the '{intent.capitalize()}' method, enable it in settings."