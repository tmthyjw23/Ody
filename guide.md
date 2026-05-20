# Ody Operator's Guide

This guide is designed for developers and users to quickly run, test, and troubleshoot the Ody Realtime AI Companion.

## 1. Setup & Requirements

### System Prerequisites
- **OS:** Windows (preferred for current build)
- **Python:** 3.10 or 3.11
- **Node.js:** 18+ (for Frontend)
- **Library:** [eSpeak-NG](https://github.com/espeak-ng/espeak-ng/releases) installed at `C:\Program Files\eSpeak NG\libespeak-ng.dll` (Required for TTS).

### API Keys
Create a `.env` file in the project root based on `.env.example`. You need:
- `GROQ_API_KEY` (Get it from Groq Console) OR `OPENROUTER_API_KEY`.

---

## 2. Running the Project

### Step 1: Start the Backend
1. Open a PowerShell terminal in the project root.
2. Run: `.\start-backend.ps1`
3. Wait until you see: `INFO: Application startup complete`.
4. **Note:** Backend runs on port `8001`.

### Step 2: Start the Frontend
1. Open a second terminal in the `frontend` folder.
2. Run: `npm install` (first time only).
3. Run: `npm run dev`.
4. Open [http://localhost:3000](http://localhost:3000) in your browser (Chrome/Edge recommended).

---

## 3. How to Use (Hands-Free Loop)

1. **Start Mic:** Hover your mouse near the very bottom edge of the screen to reveal the hidden technical controls. Click the "Start Mic" button. Allow microphone permissions.
2. **Wake Ody:** Say clearly: **"Alexa"** or **"Hey Jarvis"**.
3. **Immediate Response:** Ody will instantly reply **"Yes, Sir"** (without waiting for the internet).
4. **Orb Color:** The orb will glow brighter and status will change to **"Listening"**.
4. **Speak:** Talk to Ody naturally in Indonesian or English.
5. **Auto-Stop:** Stop talking for about 2-3 seconds. Ody will automatically detect you're done.
6. **Respond:** Ody will process (Thinking) and then speak back (Speaking).
7. **Interrupt:** If Ody is talking too much, just speak over him or click "Interrupt".

---

## 4. Troubleshooting

| Issue | Check This |
| :--- | :--- |
| **Wakeword not triggering** | Check "Mic Level" in the app. If it's too low, move closer. Say "Alexa" slowly. |
| **"Waiting for response" forever** | Check if your API key is valid. Check backend terminal for LLM errors. |
| **Ody doesn't stop listening** | Ensure your room is quiet. High background noise can trick the auto-stop sensor. |
| **No Sound** | Ensure eSpeak-NG is installed at the correct path specified in `.env`. |

---

## 5. Current Version Status (Phase 1D)

- **Wakeword:** Works with "Alexa" and "Hey Jarvis".
- **STT:** Uses Faster-Whisper Base model (Optimized for Indonesian).
- **TTS:** Uses Kokoro (High quality, local).
- **Hands-free:** Fully integrated.

*Happy Vibecoding!*
