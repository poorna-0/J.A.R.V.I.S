import edge_tts
import os

class TTS:
    def __init__(self, voice="en-US-ChristopherNeural"):
        self.voice = voice
        self.output_file = "static/speech.mp3"
        # Ensure static dir exists
        os.makedirs("static", exist_ok=True)

    async def speak(self, text: str) -> str:
        """
        Generates audio file from text and returns the path.
        """
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(self.output_file)
        return self.output_file
