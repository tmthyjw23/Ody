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
    switch (assistantState) {
      case "waiting":
        return { scale: [1, 1.05, 1], opacity: [0.5, 0.7, 0.5] };
      case "listening":
        return { scale: [1, 1.15, 1], opacity: [0.8, 1, 0.8] };
      case "thinking":
        return { scale: [1.1, 1.05, 1.1], rotate: [0, 360], opacity: 0.9 };
      case "speaking":
        return { scale: [1, 1.25, 1], opacity: 1 };
      default:
        return { scale: 1, opacity: 0.6 };
    }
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
      const gainNode = audioContext.createGain();
      gainNode.gain.value = 1.0; 
      const processor = audioContext.createScriptProcessor(4096, 1, 1);

      source.connect(gainNode);
      gainNode.connect(processor);
      processor.connect(audioContext.destination);

      const mimeType = "audio/l16;rate=16000";
      sendEvent("audio_stream_start", { mime_type: mimeType, chunk_ms: 250 });
      setMicInfo(`Mic streaming (PCM 16kHz)`);

      processor.onaudioprocess = (e) => {
        const inputData = e.inputBuffer.getChannelData(0);
        let sum = 0;
        for (let i = 0; i < inputData.length; i++) {
          const val = inputData[i];
          sum += val * val;
        }
        const rms = Math.sqrt(sum / inputData.length);
        setMicVolume(rms);

        const pcmData = new Int16Array(inputData.length);
        for (let i = 0; i < inputData.length; i++) {
          const s = Math.max(-1, Math.min(1, inputData[i]));
          pcmData[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
        }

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
        URL.revokeObjectURL(url);
        audioPlayerRef.current = null;
      };
      audio.play().catch((err) => {
        console.error("[DEBUG] Audio playback failed:", err);
      });
    } catch (err) {
      console.error("[DEBUG] Failed to process TTS audio:", err);
    }
  };

  const interruptAudio = () => {
    if (audioPlayerRef.current) {
      audioPlayerRef.current.pause();
      if (audioPlayerRef.current.src) {
        URL.revokeObjectURL(audioPlayerRef.current.src);
      }
      audioPlayerRef.current = null;
    }
  };

  const handleServerEvent = (message: ServerEvent) => {
    const payloadText = String(message.payload?.text ?? message.payload?.message ?? "");
    switch (message.event) {
      case "wakeword_detected":
      case "listening_started":
        setAssistantState("listening");
        setAssistantText("");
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
      case "audio_chunk_received":
        setMicChunksReceived(Number(message.payload?.chunk_count ?? 0));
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
    <main className="relative h-screen w-screen overflow-hidden bg-bg text-text selection:bg-accent/20">
      <div className="relative flex h-full w-full flex-col items-center justify-center">
        <motion.div
          className="relative z-10 h-48 w-48 rounded-full bg-gradient-to-tr from-indigo-600 to-purple-600 shadow-[0_0_50px_rgba(99,102,241,0.4)]"
          animate={orbAnimation}
          transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
        />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 40 }}
        animate={{ 
          opacity: (assistantState === "idle" || assistantState === "waiting") ? 0 : 1,
          y: (assistantState === "idle" || assistantState === "waiting") ? 40 : 0
        }}
        className="fixed bottom-12 left-1/2 z-20 w-[90%] max-w-2xl -translate-x-1/2 overflow-hidden rounded-[24px] border border-white/40 bg-white/70 p-6 shadow-2xl backdrop-blur-2xl"
      >
        <p className="text-xs font-semibold uppercase tracking-widest text-muted/60 mb-2">
          {assistantState === "listening" ? "Listening..." : "Conversation"}
        </p>
        <div className="space-y-4">
          {transcript && (
            <p className="text-lg font-medium leading-tight text-text/80">{transcript}</p>
          )}
          {assistantText && (
            <p className="text-xl font-semibold leading-snug text-text">{assistantText}</p>
          )}
        </div>
      </motion.div>
    </main>
  );
}
