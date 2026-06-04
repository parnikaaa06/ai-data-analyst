"use client";
import { useState, useRef, useEffect } from "react";
import { Send, Mic } from "lucide-react";
import { AnalysisCard } from "./AnalysisCard";

type ChartPayload = {
  type: string;
  labels: string[];
  datasets: Array<{ label: string; data: number[] | Array<{ x: number | string; y: number }>; backgroundColor?: string; borderColor?: string; fill?: boolean }>;
};

type Insight = {
  title: string;
  detail: string;
  confidence?: number;
};

type ChatMessage = {
  id: string;
  role: "user" | "ai";
  text: string;
  chart?: ChartPayload;
  insights?: Insight[];
  recommendation?: string;
  confidence?: number;
};

type ChatWindowProps = {
  messages: ChatMessage[];
  query: string;
  onQueryChange: (value: string) => void;
  onSend: () => void;
  isLoading: boolean;
  activeDatasetName?: string;
};

export function ChatWindow({ messages, query, onQueryChange, onSend, isLoading, activeDatasetName }: ChatWindowProps) {
  const [isListening, setIsListening] = useState(false);
  const [micSupported, setMicSupported] = useState(true);
  const recognitionRef = useRef<any>(null);

  useEffect(() => {
    // Initialize SpeechRecognition API
    const SpeechRecognition = typeof window !== "undefined" ? (window.SpeechRecognition || (window as any).webkitSpeechRecognition) : null;

    if (!SpeechRecognition) {
      setMicSupported(false);
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = "en-US";

    recognition.onstart = () => {
      setIsListening(true);
    };

    recognition.onend = () => {
      setIsListening(false);
    };

    recognition.onresult = (event: any) => {
      let transcript = "";
      for (let i = event.resultIndex; i < event.results.length; i++) {
        if (event.results[i].isFinal) {
          transcript += event.results[i][0].transcript + " ";
        }
      }
      if (transcript.trim()) {
        onQueryChange(transcript.trim());
      }
    };

    recognition.onerror = (event: any) => {
      console.error("Speech recognition error:", event.error);
      setIsListening(false);
      if (event.error === "not-allowed") {
        alert("Microphone permission denied. Please enable microphone access in your browser settings.");
      }
    };

    recognitionRef.current = recognition;

    return () => {
      recognition.abort();
    };
  }, [onQueryChange]);

  const handleMicClick = () => {
    if (!recognitionRef.current) return;

    if (isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    } else {
      try {
        recognitionRef.current.start();
      } catch (error) {
        console.error("Error starting speech recognition:", error);
      }
    }
  };

  return (
    <div className="flex h-full min-h-[calc(100vh-4rem)] flex-col rounded-[2rem] border border-slate-200 bg-slate-50 shadow-sm">
      <header className="border-b border-slate-200 bg-white px-6 py-5">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm font-semibold text-slate-500">Active dataset</p>
            <h1 className="text-2xl font-semibold text-slate-900">{activeDatasetName || "No dataset selected"}</h1>
          </div>
          <span className="rounded-full border border-slate-200 bg-slate-100 px-4 py-2 text-sm text-slate-600">
            {isLoading ? "Processing…" : "Ready for questions"}
          </span>
        </div>
      </header>

      <section className="flex-1 overflow-hidden px-6 py-5">
        <div className="flex h-full min-h-[420px] flex-col gap-5 overflow-y-auto pr-2">
          {messages.length === 0 ? (
            <div className="mt-10 rounded-[2rem] border border-dashed border-slate-200 bg-white p-10 text-center text-slate-500 shadow-sm">
              <p className="text-lg font-semibold text-slate-900">Ask a question about your dataset</p>
              <p className="mt-3 text-sm leading-6">Start the conversation by selecting a dataset and typing a question below.</p>
            </div>
          ) : (
            messages.map((message) => (
              <div key={message.id} className={message.role === "user" ? "flex justify-end" : "flex justify-start"}>
                <div className={message.role === "user" ? "max-w-[85%] rounded-3xl bg-slate-900 px-5 py-4 text-slate-100 shadow-sm" : "max-w-[85%] rounded-3xl bg-white px-5 py-4 shadow-sm border border-slate-200"}>
                  {message.role === "user" ? (
                    <p className="text-sm leading-6">{message.text}</p>
                  ) : (
                    <AnalysisCard message={message} />
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      </section>

      <footer className="border-t border-slate-200 bg-white px-6 py-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div className="relative flex-1">
            <textarea
              value={query}
              onChange={(event) => onQueryChange(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  onSend();
                }
              }}
              rows={2}
              placeholder={isListening ? "Listening..." : "Type your question and press Enter"}
              className="min-h-[94px] w-full rounded-3xl border border-slate-200 bg-slate-50 px-4 py-3 pr-14 text-sm text-slate-900 outline-none focus:border-slate-400"
              disabled={isLoading}
            />
            {micSupported && (
              <button
                type="button"
                onClick={handleMicClick}
                disabled={isLoading}
                title={isListening ? "Stop listening" : "Speak your query"}
                className={`absolute bottom-3 right-4 inline-flex h-8 w-8 items-center justify-center rounded-full transition ${
                  isListening
                    ? "bg-red-500 text-white animate-pulse hover:bg-red-600"
                    : "bg-slate-200 text-slate-600 hover:bg-slate-300"
                }`}
              >
                <Mic className="h-4 w-4" />
              </button>
            )}
          </div>

          <button
            type="button"
            onClick={onSend}
            disabled={isLoading}
            className="inline-flex items-center justify-center rounded-3xl bg-slate-900 px-6 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <Send className="mr-2 h-4 w-4" />
            Send
          </button>
        </div>
      </footer>
    </div>
  );
}
