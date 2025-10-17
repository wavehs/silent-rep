# main.py
# Core application logic for the Audio Learning Assistant.

import os
import threading
import pyautogui
import google.generativeai as genai
import pyttsx3
from pynput import keyboard
from pystray import MenuItem, Icon as pystray_Icon
from PIL import Image

# --- CONFIGURATION ---
# Placeholder for the Google Gemini API key.
# IMPORTANT: Replace "YOUR_API_KEY" with your actual Gemini API key.
API_KEY = "AIzaSyBu9GejTpnJT6n1n_imevbpiKZUQG-UsXE"

# The global hotkey to trigger the screenshot and analysis.
HOTKEY = {keyboard.Key.ctrl, keyboard.Key.alt, keyboard.KeyCode.from_char('q')}

# --- INITIALIZATION ---

# Configure the Gemini API
try:
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel('gemini-pro-vision')
except Exception as e:
    print(f"Failed to configure Gemini API: {e}")
    model = None

# Initialize the text-to-speech engine
try:
    engine = pyttsx3.init()
except Exception as e:
    print(f"Failed to initialize text-to-speech engine: {e}")
    engine = None

# A set to keep track of currently pressed keys
current_keys = set()

# --- CORE FUNCTIONS ---

def speak(text):
    """Converts the given text to speech."""
    if not engine:
        print("TTS engine not available.")
        return
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"Error in text-to-speech conversion: {e}")

def get_answer_from_image(image_path):
    """
    Sends an image to the Gemini API and returns the text response.

    Args:
        image_path (str): The path to the screenshot image.

    Returns:
        str: The text response from the API, or an error message.
    """
    if not model:
        return "API model not initialized."
    try:
        img = Image.open(image_path)
        prompt = "Look at this image of a multiple-choice question. Identify which choice is marked as correct. Respond ONLY with the letter/number (e.g., 'B' or '2') and nothing else."

        # Note: The 'gemini-pro-vision' model can handle both text and images in a list.
        response = model.generate_content([prompt, img])

        # Clean up the response to ensure it's just the letter/number
        return response.text.strip()
    except Exception as e:
        print(f"Error analyzing image with Gemini API: {e}")
        return "Error analyzing image."
    finally:
        # Clean up the temporary screenshot file
        if os.path.exists(image_path):
            os.remove(image_path)


def capture_and_process():
    """
    Takes a screenshot, saves it temporarily, and processes it.
    """
    print("Hotkey activated. Capturing screen...")
    try:
        # Take a silent screenshot of the primary monitor
        screenshot = pyautogui.screenshot()

        # Save the screenshot to a temporary file
        temp_image_path = "temp_screenshot.png"
        screenshot.save(temp_image_path)

        # Get the answer from the image and speak it
        answer = get_answer_from_image(temp_image_path)
        print(f"Gemini response: '{answer}'")
        speak(answer)

    except Exception as e:
        print(f"An error occurred during capture and process: {e}")
        speak("I encountered an error.")

# --- HOTKEY LISTENER ---

def on_press(key):
    """Handles key press events."""
    if key in HOTKEY:
        current_keys.add(key)
        if all(k in current_keys for k in HOTKEY):
            capture_and_process()

def on_release(key):
    """Handles key release events."""
    try:
        current_keys.remove(key)
    except KeyError:
        pass

def start_hotkey_listener():
    """Starts the global hotkey listener."""
    print("Starting hotkey listener...")
    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()

# --- SYSTEM TRAY ICON ---

def exit_action(icon, item):
    """Stops the icon and exits the application."""
    icon.stop()
    os._exit(0) # Force exit to stop all threads

def setup_tray():
    """Sets up and runs the system tray icon."""
    # Create a dummy image for the icon (pystray requires an image)
    image = Image.new('RGB', (64, 64), color = 'black')

    # Define the menu
    menu = (MenuItem('Quit', exit_action),)

    # Create the icon
    icon = pystray_Icon("AudioLearningAsst", image, "Audio Learning Assistant", menu)

    print("Application is running in the system tray.")
    icon.run()

# --- MAIN EXECUTION ---

def start_app():
    """Initializes and runs the application components."""
    # Run the hotkey listener in a separate thread
    listener_thread = threading.Thread(target=start_hotkey_listener, daemon=True)
    listener_thread.start()

    # Run the system tray icon in the main thread
    setup_tray()

if __name__ == "__main__":
    start_app()