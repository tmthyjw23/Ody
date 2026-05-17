# GUIDE PHASE 1D (UNTUK PEMULA TOTAL)

Panduan ini untuk fase saat ini: **Hands-Free Experience (Wakeword & VAD)**.

## 1) Apa yang sudah bisa sekarang?

1. **Always Listening**: Cukup klik `Start Mic` satu kali, dan Ody akan menunggu panggilannmu.
2. **Wakeword Detection**: Panggil Ody dengan kata **"Hey Jarvis"**.
3. **Auto-Stop (VAD)**: Kamu tidak perlu klik `Stop Mic`. Ody akan tahu sendiri kapan kamu berhenti bicara dan langsung menjawab.
4. **Full Loop**: Wakeword -> Bicara -> Ody Jawab -> Ody kembali menunggu Wakeword.

## 2) Persiapan SEBELUM Debugging (WAJIB)

Jika ada error atau suara tidak muncul, lakukan langkah-langkah persiapan ini dulu:

### A. Verifikasi Dependency Utama
Buka Terminal dan jalankan perintah ini satu per satu untuk memastikan pondasinya kuat:

1. **Cek Library Python (Tambahan Hands-Free):**
   ```powershell
   cd d:\Ody\backend
   .venv\Scripts\python.exe -c "import openwakeword; import torch; import numpy; print('✓ Wakeword & VAD Ready')"
   ```

2. **Penting: Instalasi eSpeak-NG (Wajib untuk Suara/TTS):**
   Ody membutuhkan `eSpeak-NG` untuk menghasilkan suara.
   *   Download: [eSpeak-NG GitHub](https://github.com/espeak-ng/espeak-ng/releases) (Cari file `.msi` untuk Windows).
   *   Default path: `C:\Program Files\eSpeak NG\libespeak-ng.dll`. Jika Anda menginstal di tempat lain, ubah di file `.env`.

### B. Penting: Izin Audio Browser (Chrome/Edge)
Browser tidak akan memutar suara secara otomatis jika Anda belum berinteraksi dengan halaman.
*   **Tindakan:** Segera setelah membuka `http://localhost:3000`, **klik di mana saja** (misal klik judul "HERMES") agar browser mengizinkan Ody untuk bersuara.

---

## 3) Cara Menjalankan Aplikasi

**Terminal A (Backend):**
```powershell
cd d:\Ody
.venv\Scripts\activate
uvicorn backend.main:app --host 0.0.0.0 --port 8001
```

**Terminal B (Frontend):**
```powershell
cd d:\Ody\frontend
npm run dev
```

---

## 4) Langkah Testing Phase 1D (Hands-Free)

1. Buka `http://localhost:3000`.
2. Klik `Start Mic` sekali. (Status: `Mic streaming (PCM 16kHz)`).
3. **Panggil**: Katakan "Alexa" (atau "Hey Jarvis").
4. **Lihat Orb**: Orb akan berdenyut (Listening) saat Wakeword terdeteksi.
5. **Bicara**: Tanyakan sesuatu, misal "Apa kabar?".
6. **Diam**: Berhenti bicara selama ~1 detik. Ody akan otomatis memproses jawaban.
7. **Dengar**: Ody akan menjawab lewat suara. Setelah selesai, Ody kembali ke mode menunggu panggilan.

---

## 5) Troubleshooting Wakeword

### Masalah: "Ody Tidak Menjawab saat Dipanggil"
1. Pastikan volume mic Anda cukup keras.
2. Cek log backend: Apakah ada tulisan `Wakeword detected`?
3. Coba panggil dengan nada yang jelas dan jeda sedikit setelah kata "Alexa".

### Masalah: "Ody Memotong Pembicaraan Saya Terlalu Cepat"
Ini berkaitan dengan sensitivitas VAD. Pastikan Anda bicara dengan jelas dan tanpa jeda yang terlalu panjang di tengah kalimat.

### Masalah: "Lama Sekali Membalas Saat Pertama Kali Dijalankan"
Saat pertama kali dijalankan setelah update, sistem akan mendownload model STT `base` (~150MB) atau memuat model TTS. Tunggu sampai muncul tulisan `Uvicorn running on http://0.0.0.0:8001` di terminal backend sebelum mulai berbicara.
