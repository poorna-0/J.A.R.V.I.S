import asyncio
import os
import pygame
from app.brain_engine import BrainEngine
from app.stt import STT
from app.tts import TTS

# Initialize Pygame Mixer
pygame.mixer.init()

def play_audio(file_path):
    try:
        if not os.path.exists(file_path):
            print(f"Error: Audio file not found: {file_path}")
            return
            
        pygame.mixer.music.load(file_path)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
            
        # Unload to free file handle
        pygame.mixer.music.unload()
    except Exception as e:
        print(f"Playback Error: {e}")

async def main():
    print("Initializing Jarvis (CLI Mode)...")
    
    # Init Modules
    brain = BrainEngine()
    stt = STT()
    tts = TTS()
    
    print("-----------------------------------------")
    print("Jarvis is ready. Press Ctrl+C to exit.")
    print("Speak now...")
    print("-----------------------------------------")

    while True:
        try:
            # 1. Listen
            user_text = await asyncio.to_thread(stt.listen)
            
            if not user_text:
                continue
                
            print(f"\nUser: {user_text}")
            
            # Simple exit command
            if "exit" in user_text.lower() or "bye" in user_text.lower():
                print("Goodbye!")
                break

            # 2. Think
            response_text = await brain.process(user_text)
            print(f"Jarvis: {response_text}")
            
            # 3. Speak (if response is generated)
            if response_text:
                audio_path = await tts.speak(response_text)
                play_audio(audio_path)
                # Cleanup audio file after playing (optional, keep for debugging)
                # os.remove(audio_path)
                
        except KeyboardInterrupt:
            print("\nStopping...")
            break
        except Exception as e:
            print(f"Error in loop: {e}")

if __name__ == "__main__":
    asyncio.run(main())
