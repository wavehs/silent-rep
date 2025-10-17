# test_main.py
# Mock tests for the Audio Learning Assistant.

import unittest
from unittest.mock import patch, MagicMock
import os
import sys

# Add the parent directory to the path to allow importing 'main'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Mock the necessary modules before they are imported by main
# This is crucial for preventing them from actually running
mock_pynput = MagicMock()
mock_pystray = MagicMock()
mock_pyautogui = MagicMock()
mock_pyttsx3 = MagicMock()
mock_genai = MagicMock()

sys.modules['pynput'] = mock_pynput
sys.modules['pystray'] = mock_pystray
sys.modules['pyautogui'] = mock_pyautogui
sys.modules['pyttsx3'] = mock_pyttsx3
sys.modules['google.generativeai'] = mock_genai

# Now, import the main script
import audio_learning_assistant.main as main

class TestAudioLearningAssistant(unittest.TestCase):
    """Test suite for the Audio Learning Assistant."""

    def setUp(self):
        """Set up for tests."""
        # Reset mocks before each test
        mock_pynput.reset_mock()
        mock_pystray.reset_mock()
        mock_pyautogui.reset_mock()
        mock_pyttsx3.reset_mock()
        mock_genai.reset_mock()

        # Mock the TTS engine instance
        self.mock_engine = MagicMock()
        mock_pyttsx3.init.return_value = self.mock_engine
        main.engine = self.mock_engine

        # Mock the Gemini model
        self.mock_model = MagicMock()
        mock_genai.GenerativeModel.return_value = self.mock_model
        main.model = self.mock_model

        # Mock the screenshot functionality
        self.mock_screenshot = MagicMock()
        mock_pyautogui.screenshot.return_value = self.mock_screenshot

    @patch('audio_learning_assistant.main.speak')
    @patch('audio_learning_assistant.main.get_answer_from_image')
    def test_capture_and_process(self, mock_get_answer, mock_speak):
        """Test the main capture_and_process workflow."""
        print("\nRunning test: test_capture_and_process")

        # Configure mock return values
        mock_get_answer.return_value = "B"

        # Call the function
        main.capture_and_process()

        # Verify that a screenshot was taken and saved
        mock_pyautogui.screenshot.assert_called_once()
        self.mock_screenshot.save.assert_called_once_with("temp_screenshot.png")

        # Verify that the image was processed
        mock_get_answer.assert_called_once_with("temp_screenshot.png")

        # Verify that the result was spoken
        mock_speak.assert_called_once_with("B")
        print("Test passed.")

    def test_speak_function(self):
        """Test the speak function to ensure it calls the TTS engine."""
        print("\nRunning test: test_speak_function")
        main.speak("Test phrase")
        self.mock_engine.say.assert_called_once_with("Test phrase")
        self.mock_engine.runAndWait.assert_called_once()
        print("Test passed.")

    @patch('PIL.Image.open')
    @patch('os.path.exists')
    @patch('os.remove')
    def test_get_answer_from_image(self, mock_os_remove, mock_os_path_exists, mock_image_open):
        """Test the API call function."""
        print("\nRunning test: test_get_answer_from_image")

        # Mock os.path.exists to return True so os.remove is called
        mock_os_path_exists.return_value = True

        # Mock the API response
        mock_response = MagicMock()
        mock_response.text = " C "
        self.mock_model.generate_content.return_value = mock_response

        # Define a dummy image path
        dummy_path = "dummy_screenshot.png"

        # Call the function
        result = main.get_answer_from_image(dummy_path)

        # Verify that the image was opened
        mock_image_open.assert_called_once_with(dummy_path)

        # Verify the API was called with the correct prompt and image
        self.mock_model.generate_content.assert_called_once()

        # Verify the result is cleaned up (stripped of whitespace)
        self.assertEqual(result, "C")

        # Verify that the temporary file is removed
        mock_os_remove.assert_called_once_with(dummy_path)
        print("Test passed.")

    @patch('threading.Thread')
    @patch('audio_learning_assistant.main.setup_tray')
    def test_main_execution_flow(self, mock_setup_tray, mock_thread):
        """Test that the main execution block starts the threads correctly."""
        print("\nRunning test: test_main_execution_flow")

        # Call the new start_app function
        main.start_app()

        # Verify that the hotkey listener thread was created and started
        mock_thread.assert_called_with(target=main.start_hotkey_listener, daemon=True)
        mock_thread.return_value.start.assert_called_once()

        # Verify that the system tray setup was called
        mock_setup_tray.assert_called_once()
        print("Test passed.")

if __name__ == '__main__':
    unittest.main(argv=['first-arg-is-ignored'], exit=False)