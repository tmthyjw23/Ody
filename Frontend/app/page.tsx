"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { motion } from "framer-motion";

type AssistantState = "idle" | "waiting" | "listening" | "thinking" | "speaking";

type ServerEvent = {
  event: string;
  timestamp: string;
  payload: Record<string, unknown>;
};

const WS_URL =
  process.env.NEXT_PUBLIC_WS_URL?.trim() || "ws://localhost:8001/ws/realtime";

// SVG helper for circular waveform
const getCircularPath = (data: Uint8Array, radius: number, centerX: number, centerY: number) => {
  const points = [];
  const numPoints = data.length;
  for (let i = 0; i < numPoints; i++) {
    const angle = (i / numPoints) * Math.PI * 2;
    const amplitude = (data[i] / 255) * 30; // Max vibration 30px
    const x = centerX + (radius + amplitude) * Math.cos(angle);
    const y = centerY + (radius + amplitude) * Math.sin(angle);
    points.push(`${i === 0 ? "M" : "L"} ${x} ${y}`);
  }
  return points.join(" ") + " Z";
};

export default function HomePage() {
  const socketRef = useRef<WebSocket | null>(null);
  const audioContextRef = useRef<AudioContext | null>(null);
  const activeTtsSourceRef = useRef<AudioBufferSourceNode | null>(null);
  const mediaStreamRef = useRef<MediaStream | null>(null);
  const audioSeqRef = useRef(0);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const [audioLevel, setAudioLevel] = useState(0);
  const [isConnectionUnstable, setIsConnectionUnstable] = useState(false);
  const lastPongRef = useRef(Date.now());
  const isInitialResponseRef = useRef(false); // New
  const ttsQueueRef = useRef<string[]>([]);
  const isPlayingTtsRef = useRef<boolean>(false);
  const ttsStreamFinishedRef = useRef<boolean>(true);
  const [assistantState, setAssistantState] = useState<AssistantState>("idle");
  const [transcript, setTranscript] = useState("");
  const [assistantText, setAssistantText] = useState("");
  const micActiveRef = useRef(false);
  const [micActive, _setMicActive] = useState(false);
  
  const setMicActive = (val: boolean) => {
    micActiveRef.current = val;
    _setMicActive(val);
  };
  const [micSupported, setMicSupported] = useState(true);

  const orbColors = {
    idle: "from-gray-400 to-gray-500",
    waiting: "from-cyan-500 to-blue-500",
    listening: "from-emerald-400 to-cyan-500",
    thinking: "from-indigo-500 to-purple-600",
    speaking: "from-rose-400 to-orange-500",
  };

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

    ws.onopen = () => {};
    ws.onclose = () => {};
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

  useEffect(() => {
    const interval = setInterval(() => {
      sendEvent("ping");
      if (Date.now() - lastPongRef.current > 15000) {
        setIsConnectionUnstable(true);
      }
    }, 10000);
    return () => clearInterval(interval);
  }, []);

  // Animation Loop for Visualizer
  useEffect(() => {
    let rafId: number;
    const update = () => {
      if (analyserRef.current) {
        const dataArray = new Uint8Array(analyserRef.current.frequencyBinCount);
        analyserRef.current.getByteFrequencyData(dataArray);
        
        const path = getCircularPath(dataArray, 100, 150, 150);
        const pathEl = document.getElementById("halo-path");
        if (pathEl) pathEl.setAttribute("d", path);

        // Calculate RMS for Orb scaling
        let sum = 0;
        for (let i = 0; i < dataArray.length; i++) {
          sum += dataArray[i] * dataArray[i];
        }
        const rms = Math.sqrt(sum / dataArray.length) / 255;
        
        // Simple smoothing (LERP)
        setAudioLevel(prev => prev * 0.7 + rms * 0.3);
      }
      rafId = requestAnimationFrame(update);
    };
    update();
    return () => cancelAnimationFrame(rafId);
  }, []);

  const orbScale = useMemo(() => {
    const baseScale = assistantState === "idle" ? 1 : 1.05;
    return baseScale + (audioLevel * 0.3); // Pulse up to 1.3
  }, [assistantState, audioLevel]);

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

      const audioContext = new (window.AudioContext || (window as any).webkitAudioContext)({ sampleRate: 16000 });
      audioContextRef.current = audioContext;

      const analyser = audioContext.createAnalyser();
      analyser.fftSize = 256;
      analyserRef.current = analyser;

      const source = audioContext.createMediaStreamSource(stream);
      const processor = audioContext.createScriptProcessor(4096, 1, 1);

      // Route 1: Mic to Visualizer (Dead end)
      source.connect(analyser);

      // Route 2: Mic to Backend
      source.connect(processor);
      processor.connect(audioContext.destination); // Required for processor to fire

      const mimeType = "audio/l16;rate=16000";
      sendEvent("audio_stream_start", { mime_type: mimeType, chunk_ms: 250 });

      processor.onaudioprocess = (e) => {
        const inputData = e.inputBuffer.getChannelData(0);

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
      };

      (window as any).audioContext = audioContext;
      (window as any).processor = processor;

      setMicActive(true);
      setAssistantState("waiting");
    } catch (err) {
      console.error("[DEBUG] Mic error:", err);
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
    setAssistantState((prev) => (prev === "listening" || prev === "waiting" ? "idle" : prev));
  };

  const playAudio = async (base64Data: string) => {
    try {
      interruptAudio();
      
      const ctx = audioContextRef.current;
      if (!ctx) return;
      if (ctx.state === "suspended") await ctx.resume();

      const binaryString = window.atob(base64Data);
      const bytes = new Uint8Array(binaryString.length);
      for (let i = 0; i < binaryString.length; i++) {
        bytes[i] = binaryString.charCodeAt(i);
      }
      
      // Decode audio data for exact sync
      const audioBuffer = await ctx.decodeAudioData(bytes.buffer);
      const sourceNode = ctx.createBufferSource();
      sourceNode.buffer = audioBuffer;
      activeTtsSourceRef.current = sourceNode;

      // Route TTS to Speakers AND Visualizer
      sourceNode.connect(ctx.destination);
      if (analyserRef.current) {
        sourceNode.connect(analyserRef.current);
      }

      sourceNode.onended = () => {
        const nextState = isInitialResponseRef.current ? "listening" : (micActiveRef.current ? "waiting" : "idle");
        setAssistantState(nextState);
        activeTtsSourceRef.current = null;
        isInitialResponseRef.current = false;
        sendEvent("tts_finished");
      };

      sourceNode.start();
      setAssistantState("speaking");
    } catch (err) {
      console.error("[DEBUG] TTS playback failed:", err);
    }
  };

  const interruptAudio = () => {
    if (activeTtsSourceRef.current) {
      try {
        activeTtsSourceRef.current.stop();
      } catch (e) {
        // Already stopped or not started
      }
      activeTtsSourceRef.current.disconnect();
      activeTtsSourceRef.current = null;
    }
  };

  const resetVisualizer = async () => {
    const audioContext = (window as any).audioContext;
    if (audioContext && audioContext.state === "suspended") {
      await audioContext.resume();
    }
    // This is a safety call to ensure the AnalyserNode is healthy
    // and requestAnimationFrame didn't get stuck.
  };

  const handleServerEvent = (message: ServerEvent) => {
    const payloadText = String(message.payload?.text ?? message.payload?.message ?? "");
    switch (message.event) {
      case "pong":
        lastPongRef.current = Date.now();
        setIsConnectionUnstable(false);
        break;
      case "wakeword_detected":
      case "listening_started":
        isInitialResponseRef.current = !!message.payload?.initial;
        setAssistantState("listening");
        setAssistantText("");
        setTranscript("");
        interruptAudio();
        resetVisualizer();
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
        // Removed setAssistantState("speaking") to sync with actual playback in playAudio
        resetVisualizer();
        break;
      case "tts_audio":
        if (typeof message.payload?.audio === "string") {
          playAudio(message.payload.audio);
        }
        break;
      case "tts_finished":
      case "assistant_idle":
        setAssistantState(micActiveRef.current ? "waiting" : "idle");
        break;
      case "error":
        setAssistantState("idle");
        interruptAudio();
        break;
      case "audio_chunk_received":
        break;
      default:
        break;
    }
  };

  return (
    <main className="relative h-screen w-screen overflow-hidden bg-bg text-text selection:bg-accent/20">
      <div className="relative flex h-full w-full flex-col items-center justify-center">
        {/* SVG Halo Visualizer */}
        <svg className="absolute h-[320px] w-[320px] pointer-events-none z-0" viewBox="0 0 300 300">
          <motion.path
            id="halo-path"
            fill="none"
            stroke="var(--accent)"
            strokeWidth="1.5"
            strokeLinecap="round"
            initial={{ opacity: 0 }}
            animate={{ opacity: (assistantState === "listening" || assistantState === "speaking") ? 0.5 : 0 }}
            className="transition-opacity duration-500"
            style={{ filter: "drop-shadow(0 0 8px var(--accent))" }}
          />
        </svg>

        <motion.p
          key={assistantState}
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8 text-xs font-bold uppercase tracking-[0.3em] text-muted/80"
        >
          {assistantState.replace("_", " ")}
        </motion.p>
        <motion.div
          className={`relative z-10 h-48 w-48 rounded-full bg-gradient-to-tr ${isConnectionUnstable ? "from-amber-400 to-amber-600" : orbColors[assistantState]} shadow-[0_0_50px_rgba(99,102,241,0.4)]`}
          animate={{ 
            ...orbAnimation,
            scale: orbScale 
          }}
          transition={{ duration: 0.1, ease: "linear" }}
        />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 40 }}
        animate={{ 
          opacity: (assistantState === "listening" || assistantState === "thinking" || assistantState === "speaking") ? 1 : 0,
          y: (assistantState === "listening" || assistantState === "thinking" || assistantState === "speaking") ? 0 : 40
        }}
        className="fixed bottom-12 left-1/2 z-20 w-[90%] max-w-2xl -translate-x-1/2 overflow-hidden rounded-[24px] border border-white/40 bg-white/70 p-6 shadow-2xl backdrop-blur-2xl"
      >
        <p className="text-xs font-semibold uppercase tracking-widest text-muted/60 mb-2">
          {assistantState === "listening" ? "Listening..." : "Conversation"}
        </p>
        <div className="space-y-4">
          <p className="text-lg font-medium leading-tight text-text/80">
            {transcript || (assistantState === "listening" ? "Say something..." : "")}
          </p>
          {assistantText && (
            <p className="text-xl font-semibold leading-snug text-text">{assistantText}</p>
          )}
        </div>
      </motion.div>

      <div className="fixed bottom-4 left-0 right-0 flex justify-center gap-4 opacity-0 transition-opacity hover:opacity-100 z-50">
        <button onClick={() => { sendEvent("simulate_wakeword"); interruptAudio(); }} className="rounded-lg bg-black/10 px-3 py-1 text-xs text-muted hover:bg-black/20">Activate</button>
        <button onClick={() => { sendEvent("interrupt"); interruptAudio(); }} className="rounded-lg bg-black/10 px-3 py-1 text-xs text-muted hover:bg-black/20">Interrupt</button>
        <button onClick={startMic} disabled={!micSupported || micActive} className="rounded-lg bg-black/10 px-3 py-1 text-xs text-muted hover:bg-black/20 disabled:opacity-50">Start Mic</button>
        <button onClick={stopMic} disabled={!micSupported || !micActive} className="rounded-lg bg-black/10 px-3 py-1 text-xs text-muted hover:bg-black/20 disabled:opacity-50">Stop Mic</button>
      </div>
    </main>
  );
}
