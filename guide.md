# GUIDE PHASE 1C (UNTUK PEMULA TOTAL)

Panduan ini untuk fase saat ini: **Voice Output + Full Voice Loop Closure**.

## 1) Apa yang sudah bisa sekarang?

1. **Voice-to-Voice Loop**: Kamu bicara -> Ody dengar (STT) -> Ody mikir (LLM) -> **Ody bicara balik (TTS)**.
2. **High Quality Voice**: Menggunakan engine `Kokoro` yang suaranya lebih natural dan ringan.
3. **Interruption**: Kamu bisa memotong pembicaraan Ody dengan klik `Interrupt` atau langsung bicara lagi (klik mic).
4. **Auto-Playback**: Suara Ody otomatis terputar di browser tanpa perlu klik tombol play.

## 2) Persiapan SEBELUM Debugging (WAJIB)

Jika ada error atau suara tidak muncul, lakukan langkah-langkah persiapan ini dulu:

### A. Verifikasi Dependency Utama
Buka Terminal dan jalankan perintah ini satu per satu untuk memastikan pondasinya kuat:

1. **Cek espeak-ng (Penting untuk Kokoro):**
   ```powershell
   & 'C:\Program Files\eSpeak NG\espeak-ng.exe' --version
   ```
   *Jika error: Pastikan sudah install espeak-ng dari GitHub Releases.*

2. **Cek Library Python:**
   ```powershell
   cd d:\Ody\backend
   .venv\Scripts\python.exe -c "import kokoro; import soundfile; import faster_whisper; print('✓ Semua library terpasang')"
   ```

### B. Cek File `.env`
Pastikan pengaturan TTS sudah masuk di `d:\Ody\.env`:
```env
JARVIS_TTS_ENABLED=true
JARVIS_TTS_VOICE=af_heart
JARVIS_TTS_SPEED=1.0
# Path ini harus benar jika espeak-ng tidak ada di PATH Windows
JARVIS_ESPEAK_LIB_PATH=C:\Program Files\eSpeak NG\libespeak-ng.dll
```

### C. Siapkan Jendela Monitoring
Jangan hanya melihat browser. Buka dua terminal berdampingan:
1. **Terminal Backend**: Perhatikan teks yang muncul. Cari tulisan `ERROR` atau `Exception`.
2. **Console Browser**: Di Chrome/Edge, tekan `F12` -> tab `Console`. Cek jika ada tulisan merah seperti `Audio playback failed`.

---

## 3) Cara Menjalankan Aplikasi

**Terminal A (Backend):**
```powershell
cd d:\Ody
.venv\Scripts\activate
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal B (Frontend):**
```powershell
cd d:\Ody\Frontend
npm run dev
```

---

## 4) Langkah Testing Phase 1C

1. Buka `http://localhost:3000`.
2. Pastikan status `WebSocket Connected`.
3. Klik `Start Mic`, katakan "Halo Ody, siapa namamu?", lalu klik `Stop Mic`.
4. **Tunggu sejenak**:
   - Area `Transcript` akan muncul suara kamu.
   - Area `Assistant` akan muncul teks jawaban.
   - **Speaker kamu akan mengeluarkan suara Ody.**

---

## 5) Troubleshooting (Panduan Debugging Cepat)

### Masalah: "Ody Menjawab tapi Tidak Ada Suara"
1. **Interaksi User**: Browser (Chrome/Edge) melarang suara otomatis jika kamu belum klik apa pun di halaman. Klik area mana saja di UI dulu.
2. **Cek Log Backend**: Apakah ada error `TTS generation failed`? Jika ya, biasanya karena `espeak-ng` tidak terbaca.
3. **Cek Volume**: Pastikan tab browser tidak di-mute.

### Masalah: "Error: TTS generation failed: ... PHONEMIZER_ESPEAK_LIBRARY"
1. Cek file `d:\Ody\backend\config.py` atau `.env`.
2. Pastikan `JARVIS_ESPEAK_LIB_PATH` mengarah ke file `.dll` yang benar (biasanya di `C:\Program Files\eSpeak NG\libespeak-ng.dll`).

### Masalah: "Ody Bicara Terlalu Cepat/Lambat"
Ubah `JARVIS_TTS_SPEED` di `.env` (misal: `0.8` untuk lebih lambat, `1.2` untuk lebih cepat), lalu restart backend.

---

## 6) Checklist Sukses Phase 1C
- [ ] `espeak-ng --version` jalan di terminal.
- [ ] Backend tidak logout error saat LLM selesai menjawab.
- [ ] Browser memutar suara secara otomatis.
- [ ] Klik `Interrupt` saat Ody bicara berhasil menghentikan suara.
