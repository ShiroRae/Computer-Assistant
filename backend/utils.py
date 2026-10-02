import os

def findInStartMenu(targetName): # Checks if the app is in the start menu
    startPaths = [
        os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs"),
        os.path.expandvars(r"%PROGRAMDATA%\Microsoft\Windows\Start Menu\Programs")
    ]

    for base in startPaths:
        for root, _, files in os.walk(base):
            for file in files:
                if targetName in file.lower():
                    return os.path.join(root, file)
                
    return None

def isSafePath(path): # Checks if the path is allowed
    restrictedPaths = [
        r"C:\Windows",
        r"C:\Program Files",
        r"C:\Program Files (x86)",
        r"C:\ProgramData",
        r"C:\Recovery",
        r"C:\$Recycle.Bin",
        r"C:\System Volume Information",
        os.path.expandvars(r"%APPDATA%")
    ]

    restrictedFolders = [
        os.path.expandvars(r"%USERPROFILE%\Documents"),
        os.path.expandvars(r"%USERPROFILE%\Desktop"),
        os.path.expandvars(r"%USERPROFILE%\Downloads"),
        os.path.expandvars(r"%USERPROFILE%\Pictures"),
        os.path.expandvars(r"%USERPROFILE%\Videos"),
        os.path.expandvars(r"%USERPROFILE%\Music"),
    ]

    restrictedFileTypes = [ ".exe", ".dll", ".sys", ".bat", ".msi" ]

    path = os.path.realpath(os.path.expanduser(path)).lower()

    if os.path.dirname(path) == os.path.abspath(os.sep).lower(): # Disables Root
        return False
    
    for restricted in restrictedPaths: # Disables paths like windows folder
        if path.startswith(restricted.lower()):
            return False
        
    for restricted in restrictedFileTypes: # Disables some file tpes
        if path.endswith(restricted.lower()):
            return False
        
    for restricted in restrictedFolders: # Disables folders like documents
        if path == restricted.lower():
            return False
        
    return True

base = os.path.join(os.getcwd(), "files")

def cleanPath(name, path): # Cleans any path given by the LLM to a functional one
    if not path:
        path = base
    else:
        path = path.replace("/", "\\").strip()

        if path.startswith("<HERE>\\files") or path.startswith("<HERE>\\Files"):
            path = base + path[len("<HERE>\\files"):]
        elif path.startswith("<HERE>"):
            path = base + path.replace("<HERE>", "")

        path = os.path.expandvars(path)
        path = os.path.expanduser(path)
        path = os.path.normpath(path)

    if os.path.basename(path).lower() != name.lower():
        path = os.path.join(path, name)
    print(path)

    return os.path.realpath(path)