"use client";

import { FormEvent, useEffect, useMemo, useRef, useState } from "react";
import { motion } from "framer-motion";

type AssistantState = "idle" | "waiting" | "listening" | "thinking" | "speaking";

type ServerEvent = {
  event: string;
  timestamp: string;
  payload: Record<string, unknown>;
};

const WS_URL =
  process.env.NEXT_PUBLIC_WS_URL?.trim() || "ws://localhost:8001/ws/realtime";

const STATUS_LABEL: Record<AssistantState, string> = {
  idle: "Idle",
  waiting: "Waiting for Wakeword",
  listening: "Listening",
  thinking: "Thinking",
  speaking: "Speaking"
};

export default function HomePage() {
  const socketRef = useRef<WebSocket | null>(null);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const audioPlayerRef = useRef<HTMLAudioElement | null>(null);
  const mediaStreamRef = useRef<MediaStream | null>(null);
  const audioSeqRef = useRef(0);
  const [connected, setConnected] = useState(false);
  const [assistantState, setAssistantState] = useState<AssistantState>("idle");
  const [transcript, setTranscript] = useState("");
  const [assistantText, setAssistantText] = useState("");
  const [inputText, setInputText] = useState("");
  const [lastError, setLastError] = useState("");
  const micActiveRef = useRef(false);
  const [micActive, _setMicActive] = useState(false);
  
  const setMicActive = (val: boolean) => {
    micActiveRef.current = val;
    _setMicActive(val);
  };
  const [micSupported, setMicSupported] = useState(true);
  const [micChunksSent, setMicChunksSent] = useState(0);
  const [micChunksReceived, setMicChunksReceived] = useState(0);
  const [micBufferedBytes, setMicBufferedBytes] = useState(0);
  const [micInfo, setMicInfo] = useState("Microphone idle");
  const [micVolume, setMicVolume] = useState(0);

  useEffect(() => {
    if (
      typeof window === "undefined" ||
      !navigator.mediaDevices ||
      !window.MediaRecorder
    ) {
      setMicSupported(false);
    }

    const ws = new WebSocket(WS_URL);
    socketRef.current = ws;

    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);
    ws.onmessage = (raw) => {
      const message = JSON.parse(raw.data) as ServerEvent;
      handleServerEvent(message);
    };

    return () => {
      stopMic();
      ws.close();
      socketRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const orbAnimation = useMemo(() => {
    if (assistantState === "waiting") {
      return { scale: [1, 1.05, 1], opacity: [0.3, 0.5, 0.3] };
    }
    if (assistantState === "listening") {
      return { scale: [1, 1.1, 1], opacity: [0.7, 1, 0.75] };
    }
    if (assistantState === "thinking") {
      return { scale: [1, 1.05, 1], opacity: [0.6, 0.85, 0.6] };
    }
    if (assistantState === "speaking") {
      return { scale: [1, 1.18, 1], opacity: [0.75, 1, 0.75] };
    }
    return { scale: [1, 1.03, 1], opacity: [0.45, 0.6, 0.45] };
  }, [assistantState]);

  const sendEvent = (event: string, payload: Record<string, unknown> = {}) => {
    const ws = socketRef.current;
    if (!ws || ws.readyState !== WebSocket.OPEN) {
      return;
    }
    ws.send(JSON.stringify({ event, payload }));
  };

  const startMic = async () => {
    if (!micSupported || micActive) {
      return;
    }
    try {
      // Diagnostic: List all devices to console
      const devices = await navigator.mediaDevices.enumerateDevices();
      const audioDevices = devices.filter(d => d.kind === 'audioinput');
      console.log("[DEBUG] Available audio devices:", audioDevices);

      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
        } 
      });
      mediaStreamRef.current = stream;
      audioSeqRef.current = 0;
      setMicChunksSent(0);
      setMicChunksReceived(0);
      setMicBufferedBytes(0);
      setLastError("");

      const audioContext = new (window.AudioContext || (window as any).webkitAudioContext)({ sampleRate: 16000 });
      if (audioContext.state === "suspended") {
        await audioContext.resume();
      }
      
      const source = audioContext.createMediaStreamSource(stream);
      
      // Reset GainNode to 1.0 to avoid clipping and distortion for wakeword engine
      const gainNode = audioContext.createGain();
      gainNode.gain.value = 1.0; 
      
      const processor = audioContext.createScriptProcessor(4096, 1, 1);

      source.connect(gainNode);
      gainNode.connect(processor);
      processor.connect(audioContext.destination);

      const mimeType = "audio/l16;rate=16000";
      sendEvent("audio_stream_start", { mime_type: mimeType, chunk_ms: 250 });
      setMicInfo(`Mic streaming (PCM 16kHz + 2x Gain)`);

      processor.onaudioprocess = (e) => {
        const inputData = e.inputBuffer.getChannelData(0);
        
        // Diagnostic: Check if we have any signal
        let max = 0;
        let sum = 0;
        for (let i = 0; i < inputData.length; i++) {
          const val = Math.abs(inputData[i]);
          if (val > max) max = val;
          sum += val * val;
        }
        const rms = Math.sqrt(sum / inputData.length);
        setMicVolume(rms);

        if (audioSeqRef.current % 40 === 0) {
          console.log(`[DEBUG] Mic signal peak: ${max.toFixed(4)}, RMS: ${rms.toFixed(4)}`);
        }

        // Convert float32 to int16
        const pcmData = new Int16Array(inputData.length);
        for (let i = 0; i < inputData.length; i++) {
          const s = Math.max(-1, Math.min(1, inputData[i]));
          pcmData[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
        }

        // Safer base64 encoding for large buffers
        const bytes = new Uint8Array(pcmData.buffer);
        let binary = "";
        for (let i = 0; i < bytes.byteLength; i++) {
          binary += String.fromCharCode(bytes[i]);
        }
        const base64Chunk = btoa(binary);

        audioSeqRef.current += 1;
        sendEvent("audio_chunk", {
          chunk: base64Chunk,
          seq: audioSeqRef.current,
          mime_type: mimeType
        });
        setMicChunksSent((prev) => prev + 1);
      };

      (window as any).audioContext = audioContext;
      (window as any).processor = processor;

      setMicActive(true);
      setAssistantState("waiting");
    } catch (err) {
      console.error("[DEBUG] Mic error:", err);
      setLastError("Microphone permission denied or unavailable.");
      setMicInfo("Microphone access failed");
    }
  };

  const stopMic = () => {
    if ((window as any).processor) {
      (window as any).processor.disconnect();
      (window as any).processor.onaudioprocess = null;
      (window as any).processor = null;
    }
    if ((window as any).audioContext) {
      (window as any).audioContext.close();
      (window as any).audioContext = null;
    }

    const stream = mediaStreamRef.current;
    if (stream) {
      stream.getTracks().forEach((track) => track.stop());
    }
    mediaStreamRef.current = null;
    sendEvent("audio_stream_stop", {});
    setMicActive(false);
    setMicInfo("Microphone idle");
    setMicVolume(0);
    setAssistantState((prev) => (prev === "listening" || prev === "waiting" ? "idle" : prev));
  };

  const playAudio = (base64Data: string, mimeType: string) => {
    console.log(`[DEBUG] playAudio called with ${base64Data.length} bytes of base64 data`);
    try {
      interruptAudio();
      const binaryString = window.atob(base64Data);
      const bytes = new Uint8Array(binaryString.length);
      for (let i = 0; i < binaryString.length; i++) {
        bytes[i] = binaryString.charCodeAt(i);
      }
      const blob = new Blob([bytes], { type: mimeType });
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      audioPlayerRef.current = audio;
      audio.onended = () => {
        console.log("[DEBUG] Audio playback finished naturally");
        URL.revokeObjectURL(url);
        audioPlayerRef.current = null;
      };
      console.log("[DEBUG] Attempting to play audio...");
      audio.play().then(() => {
        console.log("[DEBUG] Audio playing successfully");
      }).catch((err) => {
        console.error("[DEBUG] Audio playback failed:", err);
        setLastError("Playback failed. Interaction required?");
      });
    } catch (err) {
      console.error("[DEBUG] Failed to process TTS audio:", err);
    }
  };

  const interruptAudio = () => {
    if (audioPlayerRef.current) {
      console.log("[DEBUG] Interrupting ongoing audio playback");
      audioPlayerRef.current.pause();
      if (audioPlayerRef.current.src) {
        URL.revokeObjectURL(audioPlayerRef.current.src);
      }
      audioPlayerRef.current = null;
    }
  };

  const handleServerEvent = (message: ServerEvent) => {
    const payloadText = String(message.payload?.text ?? message.payload?.message ?? "");
    if (message.event !== "audio_chunk_received") {
      console.log(`[DEBUG] Server event: ${message.event}`, message.payload);
    }
    switch (message.event) {
      case "wakeword_detected":
      case "listening_started":
        setAssistantState("listening");
        interruptAudio();
        break;
      case "partial_transcript":
      case "transcript_final":
        setTranscript(payloadText);
        setAssistantText("");
        setAssistantState("thinking");
        interruptAudio();
        break;
      case "thinking_started":
        setAssistantState("thinking");
        break;
      case "llm_response_chunk":
        setAssistantText((prev) => prev + payloadText);
        setAssistantState("thinking");
        break;
      case "tts_started":
        setAssistantState("speaking");
        break;
      case "tts_audio":
        if (typeof message.payload?.audio === "string") {
          playAudio(message.payload.audio, String(message.payload.mime_type || "audio/wav"));
        }
        break;
      case "tts_finished":
      case "assistant_idle":
        setAssistantState(micActiveRef.current ? "waiting" : "idle");
        break;
      case "error":
        setLastError(payloadText || "Unknown error");
        setAssistantState("idle");
        interruptAudio();
        break;
      case "audio_stream_started":
        setMicInfo("Audio stream started");
        break;
      case "audio_chunk_received":
        setMicChunksReceived(Number(message.payload?.chunk_count ?? 0));
        setMicBufferedBytes(Number(message.payload?.buffered_bytes ?? 0));
        break;
      case "audio_stream_stopped":
        setMicInfo("Audio stream stopped");
        setMicBufferedBytes(Number(message.payload?.buffered_bytes ?? 0));
        break;
      default:
        break;
    }
  };

  const onSubmitUtterance = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const trimmed = inputText.trim();
    if (!trimmed) {
      return;
    }
    sendEvent("user_utterance", { text: trimmed });
    setLastError("");
    setInputText("");
  };

  return (
    <main className="min-h-screen bg-bg text-text">
      <div className="mx-auto flex min-h-screen w-full max-w-3xl flex-col px-6 py-10">
        <header className="mb-12 flex items-center justify-between">
          <h1 className="text-2xl font-semibold tracking-wide">HERMES</h1>
          <p className="text-sm text-muted">
            {connected ? "WebSocket Connected" : "Disconnected"}
          </p>
        </header>

        <section className="flex flex-1 flex-col items-center justify-center gap-8">
          <motion.div
            className="h-40 w-40 rounded-full bg-gradient-to-b from-accent to-accentSoft shadow-orb"
            animate={orbAnimation}
            transition={{ duration: 1.8, repeat: Infinity, ease: "easeInOut" }}
          />

          <div className="rounded-xl border border-white/10 bg-panel/70 px-5 py-4 text-center">
            <p className="text-xs uppercase tracking-[0.24em] text-muted">
              Assistant State
            </p>
            <p className="mt-2 text-xl font-medium">
              {STATUS_LABEL[assistantState]}
            </p>
          </div>

          <div className="w-full rounded-2xl border border-white/10 bg-panel/70 p-5">
            <p className="text-xs uppercase tracking-[0.24em] text-muted">
              Transcript
            </p>
            <p className="mt-2 min-h-12 text-base text-text/95">
              {transcript || "No transcript yet"}
            </p>
            <p className="mt-4 text-xs uppercase tracking-[0.24em] text-muted">
              Assistant
            </p>
            <p className="mt-2 min-h-16 text-base text-text/95">
              {assistantText || "Waiting response"}
            </p>
            <p className="mt-4 min-h-6 text-sm text-red-300">
              {lastError ? `Error: ${lastError}` : ""}
            </p>
          </div>
        </section>

        <section className="mt-10 space-y-3">
          <div className="flex gap-3">
            <button
              className="rounded-lg border border-accent/50 px-4 py-2 text-sm text-accent transition hover:bg-accent/10"
              onClick={() => {
                sendEvent("simulate_wakeword");
                interruptAudio();
              }}
              type="button"
            >
              Activate (Wakeword)
            </button>
            <button
              className="rounded-lg border border-white/15 px-4 py-2 text-sm text-muted transition hover:bg-white/5"
              onClick={() => {
                sendEvent("interrupt");
                interruptAudio();
              }}
              type="button"
            >
              Interrupt
            </button>
            <button
              className="rounded-lg border border-accent/50 px-4 py-2 text-sm text-accent transition hover:bg-accent/10 disabled:cursor-not-allowed disabled:opacity-40"
              disabled={!micSupported || micActive}
              onClick={startMic}
              type="button"
            >
              Start Mic
            </button>
            <button
              className="rounded-lg border border-white/15 px-4 py-2 text-sm text-muted transition hover:bg-white/5 disabled:cursor-not-allowed disabled:opacity-40"
              disabled={!micSupported || !micActive}
              onClick={stopMic}
              type="button"
            >
              Stop Mic
            </button>
          </div>

          <div className="rounded-lg border border-white/10 bg-panel/60 px-4 py-3 text-sm text-muted">
            <div className="mb-2 flex items-center gap-2">
              <span className="w-20">Mic Level:</span>
              <div className="h-2 flex-1 overflow-hidden rounded-full bg-white/10">
                <motion.div 
                  className="h-full bg-accent"
                  animate={{ width: `${Math.min(100, micVolume * 100)}%` }}
                  transition={{ type: "spring", stiffness: 300, damping: 30 }}
                />
              </div>
              <span className="w-12 text-right">{(micVolume * 100).toFixed(1)}%</span>
            </div>
            <p>{micSupported ? micInfo : "MediaRecorder is not supported on this browser."}</p>
            <p className="mt-1">
              Audio transport: sent {micChunksSent} chunk(s), buffered {micChunksReceived} chunk(s),
              {` ${micBufferedBytes}`} bytes on backend
            </p>
          </div>

          <form className="flex gap-3" onSubmit={onSubmitUtterance}>
            <input
              className="w-full rounded-lg border border-white/15 bg-transparent px-4 py-2 text-sm text-text outline-none transition focus:border-accent/60"
              onChange={(event) => setInputText(event.target.value)}
              placeholder="Type utterance (Phase 1 baseline input)"
              value={inputText}
            />
            <button
              className="rounded-lg bg-accent px-5 py-2 text-sm font-semibold text-bg transition hover:opacity-90"
              type="submit"
            >
              Send
            </button>
          </form>
        </section>
      </div>
    </main>
  );
}
