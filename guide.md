# GUIDE PHASE 1B (UNTUK PEMULA TOTAL)

Panduan ini untuk fase saat ini: **Realtime STT Foundation**.

## 1) Apa yang sudah bisa sekarang?

1. Mikrofon browser direkam realtime.
2. Audio dikirim ke backend dalam chunk kecil.
3. Backend melakukan STT (speech-to-text) dengan `faster-whisper`.
4. Kamu akan melihat:
   - `partial transcript` saat kamu masih bicara
   - `final transcript` saat klik `Stop Mic`
5. Setelah final transcript didapat, sistem otomatis kirim ke LLM dan AI membalas.

## 2) Apa yang belum ada?

1. Wakeword runtime asli belum aktif.
2. TTS voice playback dari jawaban AI belum aktif.

## 3) Requirement laptop yang perlu kamu siapkan

Minimal:

1. Windows 10/11
2. Python 3.11+
3. Node.js 20+
4. RAM 8 GB (disarankan 16 GB)
5. Browser Chrome/Edge
6. Mikrofon yang berfungsi
7. Internet aktif (untuk download model STT pertama kali)

## 4) Install dependency backend + frontend

Terminal A:

```powershell
cd d:\Ody\backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Terminal B:

```powershell
cd d:\Ody\Frontend
npm install
```

## 5) Konfigurasi `.env` yang wajib

File: `d:\Ody\.env`

Isi minimal untuk STT + LLM Groq:

```env
JARVIS_LLM_PROVIDER=groq
GROQ_API_KEY=isi_api_key_kamu
JARVIS_GROQ_MODEL=llama-3.1-8b-instant

JARVIS_STT_ENABLED=true
JARVIS_STT_MODEL_SIZE=tiny
JARVIS_STT_LANGUAGE=id
JARVIS_STT_DEVICE=cpu
JARVIS_STT_COMPUTE_TYPE=int8
JARVIS_STT_PARTIAL_EVERY_CHUNKS=6
JARVIS_STT_MIN_CHUNKS_FOR_PARTIAL=4
```

Catatan:

1. `tiny` paling ringan untuk laptop pemula.
2. `id` cocok untuk Bahasa Indonesia.

## 6) Jalankan aplikasi

Backend (Terminal A):

```powershell
cd d:\Ody
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Frontend (Terminal B):

```powershell
cd d:\Ody\Frontend
npm run dev
```

Buka browser: `http://localhost:3000`

## 7) Cara tes phase 1B

1. Pastikan UI status: `WebSocket Connected`
2. Klik `Start Mic`
3. Saat browser minta izin mic, klik `Allow`
4. Bicara 5-10 detik
5. Klik `Stop Mic`
6. Cek hasil:
   - Area transcript terisi teks hasil suara kamu
   - AI membalas di area `Assistant`

## 8) Verifikasi cepat konfigurasi backend

```powershell
cd d:\Ody
python -c "from backend.config import settings; print('provider=', settings.llm_provider); print('groq_key_len=', len(settings.groq_api_key)); print('stt_enabled=', settings.stt_enabled); print('stt_model=', settings.stt_model_size)"
```

Target:

1. `groq_key_len` harus lebih dari `0`
2. `stt_enabled=True`

## 9) Troubleshooting paling umum

1. Error `STT dependency missing`:
   - jalankan lagi: `pip install faster-whisper==1.1.1`
2. STT lambat sekali:
   - tetap gunakan `JARVIS_STT_MODEL_SIZE=tiny`
   - tutup aplikasi berat lain
3. Mic tidak jalan:
   - cek permission mic di browser
   - pakai Chrome/Edge terbaru
4. AI tidak membalas:
   - cek `GROQ_API_KEY` valid
   - restart backend setelah ubah `.env`
5. Transcript kosong:
   - bicara lebih dekat ke mic
   - kurangi noise ruangan

## 10) Checklist sukses phase 1B

1. `http://localhost:8000/health` menampilkan `{"status":"ok"}`
2. UI `WebSocket Connected`
3. `Start Mic` dan `Stop Mic` berfungsi
4. Transcript muncul dari suara
5. AI membalas otomatis setelah mic stop
