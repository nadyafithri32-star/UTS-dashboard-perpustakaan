# Dashboard Perpustakaan (UTS Web Application Development - Soal A)

Mini dashboard full-stack untuk manajemen koleksi buku perpustakaan menggunakan Vue 3 (Composition API) dan FastAPI.

## Cara Menjalankan Backend (FastAPI)
1. Masuk ke folder backend: `cd backend`
2. Aktifkan virtual environment: `.\venv\Scripts\Activate.ps1`
3. Install dependensi: `pip install -r requirements.txt`
4. Jalankan server: `uvicorn main:app --reload`
   Backend berjalan di `http://127.0.0.1:8000` (API Docs: `http://127.0.0.1:8000/docs`).

## Cara Menjalankan Frontend (Vue 3)
1. Masuk ke folder frontend: `cd frontend`
2. Install dependensi: `npm install`
3. Jalankan server: `npm run dev`
   Buka `http://localhost:5173` di browser.

## Ambang Batas (Threshold) Status Stok
- **Stok Habis**: `stok == 0`
- **Menipis**: `1 <= stok <= 5`
- **Tersedia**: `stok >= 6`
