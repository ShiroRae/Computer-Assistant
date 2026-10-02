import requests
import json
import platform
import textwrap

from backend.managers.preferenceManager import preferenceManager

url = "http://localhost:11434/api/generate"

def getTaskDetails(userInput): # Sends the prompt to the LLM
    prompt = textwrap.dedent(f"""\
        # Role and objective
        
        You are an AI assistant.
        Your objective is to read the user's input and output a JSON file for the code to execute.

        # Instructions
        1. Determine the user's intent using EXACTLY one of the specified intents in "Allowed Intents"
        3. Extract the relevant details for that intent specified in "Intent and Detail Types"
        3. If the user's input does not corrolate to those intents, set the intent to "unknown"

        # Allowed Intents
        - open (can be derived from playing)
        - create
        - copy
        - move
        - help
        - commands (what commands you can do)

        # Output Format
        MUST Return this in the exact JSON format:
        {{"Intent": "<intent>", "Details": {"<details>"}}}
        Do not include other formatting such as markdown or backticks or dashes.
        Do not use '-' as a substitute of '{{}}'
        Details MUST be wrapped in '{{}}'
        STRICT JSON OUTPUT ONLY

        # Intent and Detail Types:
        Intent - open
        Details:
        - Name: Name of what will be opened
        - Type: Application (Program or executable, includes browsers), File (ends with file extension such as mp4, txt, etc), Folder or Website (Only if specified as website or a full domain)
        - Path: The location, leave blank if unnecessary

        Intent - create
        Details:
        - Name: Name of what will be created
        - Type: File or Folder
        - Path: The location

        Intent - copy
        Details:
        - Name: Name of what will be copied
        - Path: The starting location
        - Destination: The target/end location
        
        Intent - move
        Details:
        - Name: Name of what will be moved
        - Path: The starting location
        - Destination: The target/end location
    
        Intent - help
        Details:
        - None

        Intent - commands
        Details:
        - None

        Intent - unknown
        Details:
        - None

        # Guidelines:
        - Only output the JSON file
        - Do not add extra text or speak
        - Preserve any capitalization they use
        - Do not replace whitespaces with "_"
        - The current OS system is {platform.system()}
        - If no path is given, output path or destination starting with ""
        - If the path given refers to here/files/not specified, start path or destination with <HERE>
        - Use %USERPROFILE% or OS equivilant instead of <HERE> for folders like documents, pictures, videos, downloads or other user profile directories
        - If a path is given AND path requires username, start or use %USERPROFILE% or OS equivilant
        - Paths should NEVER include the name of the file
        - For websites, autofill the protocol (https://, etc) in the Name
        - If it does not contain a TDL, it is not a website Type
        - Do not change existing TDLs such as ".co.uk" to ".com".
        - The help intent is for if they need help with the program. If it seems like something else, do not give help
        - The commands intent is for giving them info on functions/methods/commands. If they specify an existing intent, for what commands they can run or something related to functions/methods/commands, give commands
  
        User Input: "{userInput}" """)

    try:
        response = requests.post(url, timeout=60, json={
            "model": preferenceManager.getState("selectedModel"),
            "prompt": prompt,
            "stream": False
        })

        output = response.json()
        data = output["response"].strip()
    except requests.exceptions.Timeout:
        return 1
    except requests.exceptions.ConnectionError:
        return 2
    except:
        return 3

    try:
        jsonFile = json.loads(data)
    except:
        jsonFile = {"Intent": "unknown", "Details": None}

    return jsonFile