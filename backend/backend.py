from backend.processor import getTaskDetails
from backend.methods import executeTask
from backend.managers.preferenceManager import preferenceManager

def processTask(task): # Sends the prompt to the LLM, and returns to the UI
    for _ in range(preferenceManager.getState("modelAttempts")):
        response = getTaskDetails(task)
        if response == 1:
            return False, "Your prompt has timed out, please try again or checking the installed LLM.", None
        if response == 2:
            return False, "Ollama may be offline, please try opening it.\nIf it is running, try setting the port to the default 11434.", None
        if response == 3:
            return False, "Something has gone wrong, please check your prompt and/or program and try again.", None
        if response.get("Intent", "").lower() != "unknown":
            break

    success, output = executeTask(response)
    return success, output, response