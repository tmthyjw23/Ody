# Ody: Realtime Voice AI Companion

Ody (inspired by JARVIS) is a high-performance, low-latency, hands-free voice assistant designed to feel like a calm and intelligent futuristic companion. Unlike traditional chatbots, Ody focuses on a seamless voice-to-voice experience with a minimalist "Zero UI" approach.

![Phase](https://img.shields.io/badge/Phase-1D--Verified-brightgreen)
![Tech Stack](https://img.shields.io/badge/Stack-FastAPI%20%7C%20Next.js%20%7C%20Python-blue)

## ✨ Features

*   **Hands-Free Interaction:** Just say "Hey Jarvis" or "Alexa" to start talking.
*   **Ultra-Low Latency:** Optimized pipeline for sub-2-second voice-to-voice responses.
*   **Local-First Voice Stack:**
    *   **STT:** Faster-Whisper (optimized for Indonesian & English).
    *   **TTS:** Kokoro (high-quality, natural-sounding local synthesis).
    *   **VAD:** Silero Voice Activity Detection for smart auto-stop.
    *   **Wakeword:** OpenWakeWord for reliable hands-free triggering.
*   **"Zero UI" Orb:** A beautiful, pulsing visual essence that reacts to your voice and Ody's responses in real-time.
*   **Smart Interruption:** Ody stops talking immediately if you speak over him.
*   **Short-term Memory:** Maintains context during a conversation for follow-up questions.

## 🛠️ Tech Stack

### Backend
- **Core:** Python, FastAPI, WebSockets, Asyncio.
- **AI Models:** Faster-Whisper, Kokoro TTS, Silero VAD, OpenWakeWord.
- **Inference:** Groq API (Primary) / OpenRouter (Fallback).

### Frontend
- **Framework:** Next.js (TypeScript), Tailwind CSS.
- **Animation:** Framer Motion.
- **Audio Processing:** Web Audio API (Realtime Frequency Analysis).

## 🚀 Getting Started

### Prerequisites
- **OS:** Windows (preferred), macOS, or Linux.
- **Python:** 3.10 or 3.11.
- **Node.js:** 18+.
- **System Library:** [eSpeak-NG](https://github.com/espeak-ng/espeak-ng/releases) (Required for Kokoro TTS). Ensure `libespeak-ng.dll` is available.

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-repo/ody.git
    cd ody
    ```

2.  **Setup Backend:**
    ```bash
    cd backend
    python -m venv .venv
    # Windows
    .venv\Scripts\activate
    # Linux/macOS
    source .venv/bin/activate
    pip install -r requirements.txt
    ```

3.  **Setup Frontend:**
    ```bash
    cd ../frontend
    npm install
    ```

4.  **Environment Variables:**
    Create a `.env` file in the root directory based on `.env.example`:
    ```env
    GROQ_API_KEY=your_groq_api_key_here
    # Path to eSpeak-NG library if not in system path
    # ESPEAK_LIB_PATH=C:\Program Files\eSpeak NG\libespeak-ng.dll
    ```

### Running Ody

*   **Start Backend:** Run the provided script `.\start-backend.ps1` (Windows) or `python -m backend.main`.
*   **Start Frontend:** In the `frontend` folder, run `npm run dev`.
*   **Access:** Open `http://localhost:3000` in your browser.

## 🗣️ Interaction Flow

1.  **Idle:** The Orb breathes calmly.
2.  **Wake:** Say "Alexa" or "Hey Jarvis". Ody replies instantly with "Yes, Sir".
3.  **Speak:** Ask a question. The Orb visualizes your voice frequency.
4.  **Listen:** Ody transcribes and processes your request.
5.  **Respond:** Ody speaks back, and the Orb pulses in sync with his voice.
6.  **Interrupt:** Speak anytime while Ody is talking to cut him off.

## 🗺️ Roadmap

- [x] Phase 1D: Hands-free loop stabilization.
- [ ] Phase 1E: Custom "Hey Ody" wakeword training.
- [ ] Phase 2: Obsidian RAG (Knowledge retrieval from your vault).
- [ ] Phase 3: Persistent memory and personality fine-tuning.

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
