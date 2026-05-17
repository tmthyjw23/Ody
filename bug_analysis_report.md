# Laporan Analisis Bug & Risiko Proyek Ody (Mei 2026)

Laporan ini merangkum hasil audit kode pada backend dan frontend proyek Ody, mencakup bug aktif yang ditemukan serta risiko stabilitas sistem di masa depan.

## 1. Bug Kritis (Segera Perbaiki)

### A. Shadowing Method `_handle_audio_chunk`
- **Lokasi:** `backend/realtime/session.py`
- **Masalah:** Method `_handle_audio_chunk` didefinisikan dua kali. Definisi kedua (Baris 144) menimpa definisi pertama (Baris 102).
- **Dampak:** Logika **Wakeword** dan **VAD** sama sekali tidak dijalankan karena definisi yang aktif hanya melakukan buffering dasar. Ody tidak akan merespons panggilan "Hey Jarvis".

### B. Inkonsistensi Format Audio (MIME Type)
- **Lokasi:** `frontend/app/page.tsx` vs `backend/stt/engine.py`
- **Masalah:** Frontend mengirim data dalam format PCM mentah (`audio/l16`), namun backend sering mengasumsikan format default adalah `audio/webm`.
- **Dampak:** Whisper STT gagal mentranskripsi karena mencoba membaca data PCM mentah sebagai file container WebM. Hasilnya bisa berupa teks kosong atau halusinasi AI.

### C. Kegagalan Konversi Tipe Data Audio
- **Masalah:** Pada method `_handle_audio_chunk` yang aktif, data audio tidak dikonversi ke `float32` sebelum diproses oleh engine.
- **Dampak:** Engine Wakeword dan VAD akan error atau tidak akurat karena mengharapkan input array `float32` yang ternormalisasi (range -1.0 hingga 1.0).

---

## 2. Risiko Stabilitas & Performa

### A. Blocking Task pada Event Loop
- **Analisis:** Pemrosesan `VADEngine` dan `WakewordEngine` saat ini berjalan secara sinkron di thread utama WebSocket.
- **Risiko:** Jika beban CPU naik, event loop FastAPI akan terhambat, menyebabkan delay pada pengiriman pesan WebSocket atau diskoneksi akibat timeout.

### B. Interupsi Audio Terlalu Agresif
- **Analisis:** Frontend memanggil `interruptAudio()` pada hampir setiap event server (seperti `partial_transcript`).
- **Risiko:** Pengalaman suara "patah-patah". Jika ada gangguan kecil (noise) yang terdeteksi sebagai transkrip parsial, Ody akan berhenti bicara seketika meskipun kalimatnya belum selesai.

### C. Ketergantungan Espeak-NG pada Windows
- **Analisis:** `TTSEngine` (Kokoro) memerlukan library eksternal `libespeak-ng.dll`.
- **Risiko:** Jika path di `.env` salah atau sistem belum terinstall Espeak-NG, sistem akan crash total saat mencoba menghasilkan suara pertama kali.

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
