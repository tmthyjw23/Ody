# Laporan Analisis Bug & Risiko Proyek Ody (Mei 2026)

Laporan ini merangkum hasil audit kode pada backend dan frontend proyek Ody, mencakup bug aktif yang ditemukan serta risiko stabilitas sistem di masa depan.

## 1. Bug Kritis (Segera Perbaiki)

### A. Shadowing Method `_handle_audio_chunk` [FIXED]
- **Lokasi:** `backend/realtime/session.py`
- **Status:** **FIXED**. Definisi ganda telah dihapus. Logic sekarang terpusat pada satu method yang menangani Wakeword, VAD, dan STT secara sekuensial.

### B. Inkonsistensi Format Audio (MIME Type) [FIXED]
- **Lokasi:** `frontend/app/page.tsx` vs `backend/stt/engine.py`
- **Status:** **FIXED**. Frontend sekarang mengirim `audio/l16` (PCM 16-bit). Backend (`session.py` dan `stt/engine.py`) secara eksplisit mendeteksi format ini dan memprosesnya langsung dari memory tanpa file temporary.

### C. Kegagalan Konversi Tipe Data Audio [FIXED]
- **Status:** **FIXED**. `session.py` melakukan normalisasi ke `float32` dan penskalaan `x32768.0` yang dibutuhkan oleh `openWakeWord`. `STTEngine` juga melakukan konversi yang benar untuk data PCM.

---

## 2. Risiko Stabilitas & Performa

### A. Blocking Task pada Event Loop [FIXED]
- **Status:** **FIXED**. Seluruh pemrosesan berat (VAD, Wakeword, STT, TTS) telah dipindahkan ke thread terpisah menggunakan `asyncio.to_thread`. WebSocket loop sekarang tetap responsif.

### B. Interupsi Audio Terlalu Agresif [PARTIAL]
- **Analisis:** Frontend masih memanggil `interruptAudio()` pada `partial_transcript`.
- **Status:** **PARTIAL**. Ini adalah fitur interupsi suara (talk-over). Jika dirasa terlalu sensitif terhadap noise, ambang batas VAD atau STT perlu diperketat.

### C. Ketergantungan Espeak-NG pada Windows [FIXED]
- **Status:** **FIXED**. Monkeypatch untuk `EspeakWrapper` telah diimplementasikan di `main.py` dan `tts/engine.py` untuk mencegah crash pada versi phonemizer terbaru. Instruksi instalasi juga telah diperjelas di `guide.md`.

---

## 3. Rencana Perbaikan yang Direkomendasikan

| Langkah | Deskripsi | Prioritas |
| :--- | :--- | :--- |
| **Refactor Session** | Gabungkan kedua method `_handle_audio_chunk` dan pastikan konversi `float32` dilakukan dengan benar. | **Tinggi** |
| **MIME Sync** | Pastikan backend secara eksplisit menangani `audio/l16` dan melakukan transkripsi dari buffer memori (bukan file temp). | **Tinggi** |
| **Thread Offloading** | Pindahkan pemrosesan VAD/Wakeword ke thread terpisah menggunakan `asyncio.to_thread`. | Sedang |
| **Frontend Logic** | Perbaiki logika interupsi di React agar tidak mematikan audio pada setiap *partial transcript*. | Sedang |

---
*Laporan ini dibuat secara otomatis oleh Gemini CLI untuk membantu navigasi pengembangan fase 1D.*
