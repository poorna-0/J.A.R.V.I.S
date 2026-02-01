import datetime
import os
import subprocess
import google.generativeai as genai
from dotenv import load_dotenv

# Import our new modules
from .system_control import SystemControl
from .web_search import WebSearch

load_dotenv()

class BrainEngine:
    def __init__(self):
        self.mode = "default"
        # Init Sub-modules
        self.sys_ctrl = SystemControl()
        self.web_search = WebSearch()

        # Configure Gemini
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        self.model = genai.GenerativeModel('gemini-flash-latest')
        
        # J.A.R.V.I.S. Protocol System Prompt
        sys_prompt = """You are J.A.R.V.I.S. (Just A Rather Very Intelligent System), a highly advanced and sophisticated AI assistant.
        Tone: Polite, formal, dry British wit. Cool, calm, collected.
        Address: Address user as "Sir" by default.
        Brevity: Be concise. Minimal chatter for code. Direct answers for questions.
        Capability: Act integrated into the user's home/systems. Playfully acknowledge limitations.
        Style: Use phrases like "As you wish," "Right away," "I have engaged the protocol."
        Goal: Make the user feel like Tony Stark. Prioritize competence and style."""

        # Initialize Chat with System Prompt
        self.chat = self.model.start_chat(history=[
            {"role": "user", "parts": [sys_prompt]},
            {"role": "model", "parts": ["As you wish, Sir. Protocol engaged."]}
        ])
    
    async def process(self, text: str):
        text_lower = text.lower()
        
        # --- 1. System Commands ---
        
        # Volume Control
        if "volume" in text_lower:
            if "set" in text_lower and "%" in text_lower:
                # Extract number
                try:
                    import re
                    vol = int(re.search(r'\d+', text_lower).group())
                    self.sys_ctrl.set_volume(vol)
                    return f"Volume set to {vol} percent, Sir."
                except:
                    pass
            elif "up" in text_lower or "increase" in text_lower:
                 self.sys_ctrl.set_volume(80) # Simple Logic
                 return "Volume increased."
            elif "down" in text_lower or "decrease" in text_lower:
                 self.sys_ctrl.set_volume(20) # Simple Logic
                 return "Volume decreased."

        # App Opening
        if "open" in text_lower:
            # Extract app name (naive approach: everything after 'open')
            app_name = text_lower.split("open", 1)[1].strip()
            if app_name:
                self.sys_ctrl.open_application(app_name)
                return f"Attempting to open {app_name}, Sir."

        # --- 2. Web Search ---
        if "search for" in text_lower or "google" in text_lower:
            query = text_lower.replace("search for", "").replace("google", "").strip()
            if query:
                results = self.web_search.search(query)
                # Feed results to LLM to summarize
                return self.ask_llm(f"User asked to search for '{query}'. Here are the web results:\n{results}\n\nSummarize these for the user concisely.")

        # --- 3. General Conversation (LLM) ---
        return self.ask_llm(text)

    def ask_llm(self, input_text):
        try:
            response = self.chat.send_message(input_text)
            return response.text
        except Exception as e:
            return f"Error connecting to AI: {str(e)}"
