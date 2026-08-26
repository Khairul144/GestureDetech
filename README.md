# ✋💡 GestureDetech

Deteksi jumlah jari lewat webcam, terus nyalain LED di Arduino sesuai jumlah jarinya. Kalau ngepal (0 jari) cukup lama, muncul video "surprise".

> **Disclaimer:** ini project **iseng & gabut**, dibuat pas lagi bosen. Gak ada tujuan mulia, gak ada roadmap serius, sekadar eksperimen "kira-kira bisa gak ya jari nyala-nyalain lampu". Jangan expect kode production-grade ya, wkwk.

---

## Cara Kerja

1. Webcam nangkep tangan → diproses pakai **MediaPipe Hand Landmarker** buat nemuin titik-titik (landmark) tangan.
2. Dari posisi landmark itu, script Python nentuin jari mana aja yang lagi berdiri (thumb, index, middle, ring, pinky) → dihitung totalnya (0–5).
3. Angka jumlah jari dikirim ke Arduino lewat **Serial USB**.
4. Arduino nyalain LED sejumlah angka yang diterima (misal 3 jari → 3 LED nyala).
5. Kalau tangan **ngepal (0 jari) minimal 8 frame berturut-turut**, dianggap gesture "fist" beneran (bukan salah deteksi) → Python muter video `HidupJokowi.mp4` di window terpisah. 🎬

Ada juga sedikit "smoothing" (ambil modus dari 7 frame terakhir) biar angka jarinya gak lompat-lompat/kedip-kedip gara-gara deteksi yang goyang.

## Struktur Repo

| File | Fungsi |
|---|---|
| `py gesture_detection.py` | Script utama Python: baca webcam, deteksi jari via MediaPipe, kirim data ke Arduino, muter video pas ngepal |
| `gesture.ino` | Kode Arduino: terima angka dari Serial, nyalain LED sesuai jumlah jari |
| `hand_landmarker.task` | Model MediaPipe buat deteksi landmark tangan (auto-download kalau belum ada) |
| `HidupJokowi.mp4` | Video "easter egg" yang muter kalau gesture ngepal kedetect |
| `coba2.py` | File kosong sisa coba-coba, gak dipakai — cuma ketinggalan aja 😅 |

## Rangkaian Hardware

Diagram wiring sesuai pin di `gesture.ino` (pin digital 2–6 → 5 LED):

![Wiring Diagram](wiring-diagram.svg)

- Arduino UNO (atau board compatible)
- 5x LED
- 5x resistor 220Ω (buat batasin arus ke LED)
- Kabel jumper
- Breadboard
- Kabel USB ke laptop/PC

Tiap pin digital (2, 3, 4, 5, 6) disambung ke satu LED lewat resistor, semua katoda LED digabung ke GND Arduino yang sama.

## Yang Dibutuhkan

**Hardware:**
- Arduino UNO + kabel USB
- Webcam (bisa webcam bawaan laptop)
- 5 LED + 5 resistor 220Ω + breadboard + jumper

**Software / dependency Python:**
```bash
pip install opencv-python mediapipe pyserial
```

## Cara Jalanin

1. **Upload `gesture.ino`** ke Arduino pakai Arduino IDE.
2. Rakit rangkaian LED sesuai [diagram di atas](#rangkaian-hardware).
3. Cek port serial Arduino di Device Manager (Windows), terus sesuaikan baris ini di `gesture_detection.py`:
   ```python
   arduino = serial.Serial('COM7', 9600, timeout=1)
   ```
   ganti `'COM7'` sesuai port kamu (di Linux/Mac biasanya `/dev/ttyUSB0` atau `/dev/ttyACM0`).
4. Sesuaikan juga path video di baris ini kalau mau ganti video easter egg-nya:
   ```python
   video_path = r"C:\Users\khair\Documents\Ngodih\GestureDetech\HidupJokowi.mp4"
   ```
5. Jalanin scriptnya:
   ```bash
   python "py gesture_detection.py"
   ```
6. Angkat tangan di depan webcam, angka jari bakal muncul di window `Gesture Control`, dan LED di Arduino ikut nyala sesuai jumlah jari. Kepalin tangan agak lama buat trigger video.
7. Tekan `q` buat keluar.

## Catatan Jujur / Known Issues

- Path video & port serial masih **hardcoded** (belum dibikin config/env), jadi wajib diedit manual sesuai device masing-masing.
- Deteksi jari cuma buat **1 tangan** (`num_hands=1`).
- Kalau Arduino gak konek, script tetap jalan (mode deteksi doang, tanpa kontrol LED) — ada fallback try/except.
- `coba2.py` itu sampah, boleh diabaikan/dihapus kapan aja.

## Lisensi

Bebas dipakai, dimodif, atau ditertawain. Cuma project gabut kok. 🙃
