import speech_recognition as sr
import os

class STT:
    def __init__(self):
        self.recognizer = sr.Recognizer()

    def transcribe(self, audio_path: str) -> str:
        """
        Transcribes a WAV file to text.
        """
        try:
            with sr.AudioFile(audio_path) as source:
                audio_data = self.recognizer.record(source)
                text = self.recognizer.recognize_google(audio_data)
                return text
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            return "Error: STT Service unavailable"
        except Exception as e:
            return f"Error: {str(e)}"

    def listen(self):
        """
        Listens to the microphone and returns text.
        """
        try:
            with sr.Microphone() as source:
                print("Listening...")
                self.recognizer.adjust_for_ambient_noise(source)
                audio = self.recognizer.listen(source)
                print("Recognizing...")
                text = self.recognizer.recognize_google(audio)
                return text
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            return "Error: STT Service unavailable"
        except Exception as e:
            print(f"Mic Error: {e}")
            return ""
