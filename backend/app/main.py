from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import asyncio
from .brain_engine import BrainEngine
from .tts import TTS

import os

app = FastAPI(title="Jarvis Backend")

# Ensure static dir exists for audio
os.makedirs("static", exist_ok=True)

# Mount static for audio files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Core Modules
brain = BrainEngine()
tts = TTS()

@app.get("/")
async def read_root():
    return {"status": "online", "message": "Jarvis is ready."}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            # Expecting JSON {type: "text", content: "..."}
            data = await websocket.receive_json()
            
            if data.get("type") == "text":
                user_text = data.get("content")
                print(f"User: {user_text}")
                
                # 1. Process via Brain
                response_text = await brain.process(user_text)
                
                # 2. Generate Audio
                audio_path = await tts.speak(response_text)
                
                # 3. Send back
                # audio_path is local "static/speech.mp3", client needs URL
                audio_url = "http://localhost:8000/" + audio_path
                
                await websocket.send_json({
                    "type": "response",
                    "text": response_text,
                    "audio": audio_url
                })
            
    except WebSocketDisconnect:
        print("Frontend disconnected")
    except Exception as e:
        print(f"Error: {e}")
        await websocket.close()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
