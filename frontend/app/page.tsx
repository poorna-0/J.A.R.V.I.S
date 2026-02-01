"use client";

import { useState, useEffect, useRef } from "react";
import { Mic, MicOff, Send, Cpu, Volume2 } from "lucide-react";

export default function Home() {
  const [status, setStatus] = useState("Offline");
  const [messages, setMessages] = useState<{ role: string; text: string }[]>([]);
  const [input, setInput] = useState("");
  const [isListening, setIsListening] = useState(false);
  const ws = useRef<WebSocket | null>(null);
  const recognitionRef = useRef<any>(null);

  useEffect(() => {
    // Connect to WebSocket
    ws.current = new WebSocket("ws://localhost:8000/ws");
    
    ws.current.onopen = () => setStatus("Connected");
    ws.current.onclose = () => setStatus("Disconnected");
    
    ws.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === "response") {
        setMessages((prev) => [...prev, { role: "jarvis", text: data.text }]);
        // Play audio
        if (data.audio) {
            new Audio(data.audio).play();
        }
      }
    };

    // Setup Speech Recognition
    if ("webkitSpeechRecognition" in window || "SpeechRecognition" in window) {
        // @ts-ignore
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        const recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
        recognition.lang = "en-US";

        recognition.onresult = (event: any) => {
            const transcript = event.results[0][0].transcript;
            console.log("Heard:", transcript);
            sendMessage(transcript);
        };

        recognition.onend = () => setIsListening(false);
        recognitionRef.current = recognition;
    }

    return () => {
      ws.current?.close();
    };
  }, []);

  const sendMessage = (text: string) => {
    if (!text.trim()) return;
    setMessages((prev) => [...prev, { role: "user", text }]);
    ws.current?.send(JSON.stringify({ type: "text", content: text }));
    setInput("");
  };

  const toggleListening = () => {
    if (isListening) {
        recognitionRef.current?.stop();
    } else {
        recognitionRef.current?.start();
        setIsListening(true);
    }
  };

  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-24 bg-black text-white selection:bg-cyan-500 selection:text-black">
      <div className="z-10 w-full max-w-5xl items-center justify-between font-mono text-sm lg:flex">
        <div className="fixed left-0 top-0 flex w-full justify-center border-b border-gray-800 bg-black/50 backdrop-blur-md pb-6 pt-8 lg:static lg:w-auto lg:rounded-xl lg:border lg:bg-gray-900/50 lg:p-4">
          <p className="flex items-center gap-2">
            <Cpu className={`h-5 w-5 ${status === 'Connected' ? 'text-green-500 animate-pulse' : 'text-red-500'}`} />
            System Status: <span className="font-bold">{status}</span>
          </p>
        </div>
      </div>

      <div className="relative flex place-items-center my-10">
        <div className={`relative flex h-[200px] w-[200px] items-center justify-center rounded-full bg-gradient-to-tr from-cyan-500 to-blue-500 transition-all duration-500 ${isListening ? "scale-110 shadow-[0_0_80px_rgba(6,182,212,0.6)]" : "opacity-80"}`}>
            <button onClick={toggleListening} className="z-10 rounded-full bg-black p-8 hover:bg-gray-900 transition-colors">
                {isListening ? <Mic className="h-12 w-12 text-cyan-400 animate-pulse" /> : <MicOff className="h-12 w-12 text-gray-500" />}
            </button>
        </div>
      </div>

      <div className="w-full max-w-2xl flex flex-col gap-4 h-[400px] overflow-y-auto p-4 border border-gray-800 rounded-lg glass">
        {messages.length === 0 && <p className="text-gray-500 text-center mt-10">Waiting for command...</p>}
        {messages.map((msg, i) => (
            <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-[80%] rounded-lg p-3 ${msg.role === 'user' ? 'bg-cyan-900/50 text-cyan-100' : 'bg-gray-800 text-gray-100'}`}>
                    {msg.text}
                </div>
            </div>
        ))}
      </div>

      <div className="w-full max-w-2xl mt-4 flex gap-2">
        <input 
            className="flex-1 bg-gray-900 border border-gray-700 rounded-lg p-3 focus:outline-none focus:border-cyan-500 transition-colors"
            placeholder="Type a command..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && sendMessage(input)}
        />
        <button onClick={() => sendMessage(input)} className="bg-cyan-600 hover:bg-cyan-500 text-white p-3 rounded-lg transition-colors">
            <Send className="h-5 w-5" />
        </button>
      </div>
    </main>
  );
}
