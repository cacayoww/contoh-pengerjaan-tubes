# BFS Benchmark: Iteratif vs Rekursif

Aplikasi untuk membandingkan *running time* algoritma **Breadth-First Search (BFS) Iteratif** (menggunakan antrean/`deque`) dan **BFS Rekursif** (per *level* dengan *frontier* sebagai argumen) pada graf dengan berbagai ukuran input (`V`).

Proyek ini menyediakan dua versi antarmuka:
- **Desktop GUI (Tkinter)**: `bfs_app.py`
- **Web App (Streamlit)**: `bfs_streamlit.py`

## Struktur Proyek

```text
.
├── bfs_app.py                                 # Aplikasi desktop (Tkinter + Matplotlib)
├── bfs_streamlit.py                           # Aplikasi web (Streamlit + Pandas + Matplotlib)
├── Food_Delivery_Route_Efficiency_Dataset.csv # Dataset waktu pengiriman (kolom delivery_time_min)
├── requirements.txt                           # Daftar dependensi Python
├── .gitignore
└── README.md
```

## Fitur Utama

- **Perbandingan Algoritma**: Menjalankan BFS iteratif, BFS rekursif, atau keduanya sekaligus (disertai pengecekan otomatis bahwa hasil jarak keduanya identik).
- **Dua Jenis Graf Uji**:
  - **Graf acak (berbasis dataset)**: Setiap simpul membangkitkan hingga 6 kandidat sisi; sisi dipertahankan jika sampel waktu pengiriman (`delivery_time_min`) dari dataset bernilai `<= 45.0` menit (meniru SLA).
    - Batas maksimum `V`: `500.000` (desktop) / `300.000` (Streamlit).
  - **Graf rantai (kasus terburuk rekursi)**: Graf linear `0 -> 1 -> ... -> V-1` untuk menguji kedalaman rekursi.
    - Batas maksimum `V`: `10.000`.
- **Pengukuran Akurat**: Menggunakan `time.perf_counter()` dan mengambil **median** waktu eksekusi (dalam ms) dari `1`–`20` pengulangan.
- **Visualisasi & Tabel**: Menampilkan tabel (`V`, `E`, `V + E`, `Level`, `Iteratif (ms)`, `Rekursif (ms)`, `Rasio rek/iter`) serta grafik garis dengan opsi **skala logaritmik**.
- **Ekspor Hasil**: Mendukung ekspor/unduh tabel hasil benchmark ke berkas CSV (`hasil_running_time.csv`).
- **Dataset Fleksibel**: Otomatis membaca `Food_Delivery_Route_Efficiency_Dataset.csv` di direktori proyek, mendukung pemilihan/unggahan CSV lain yang memiliki kolom `delivery_time_min`, atau memakai distribusi acak cadangan (`2.0`–`110.0` menit) jika dataset tidak tersedia.

## Prasyarat

- **Python 3.8+**
- **Tkinter** (khusus untuk `bfs_app.py`):
  - Pada Windows/macOS dari `python.org`, Tkinter umumnya sudah terpasang otomatis.
  - Pada Linux (Debian/Ubuntu), pasang dengan:
    ```bash
    sudo apt install python3-tk
    ```

## Instalasi

1. Kloning repositori ini dan masuk ke direktori proyek:
   ```bash
   git clone <URL_REPOSITORI_GITHUB>
   cd <NAMA_FOLDER_REPO>
   ```

2. Buat dan aktifkan *virtual environment* (disarankan):

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **Linux / macOS:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Pasang dependensi:
   ```bash
   pip install -r requirements.txt
   ```

## Cara Menjalankan

### Versi Web (Streamlit)

```bash
streamlit run bfs_streamlit.py
```

### Versi Desktop (Tkinter)

```bash
python bfs_app.py
```
