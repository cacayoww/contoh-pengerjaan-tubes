# Penelusuran Keterjangkauan Zona Pengiriman & Benchmark BFS (Iteratif vs Rekursif)

Repositori ini berisi implementasi aplikasi benchmark dan laporan tugas **Analisis Kompleksitas Algoritma** mengenai perbandingan algoritma **Breadth-First Search (BFS) Iteratif** dan **BFS Rekursif (per level)** pada studi kasus **Food Delivery Route Efficiency Dataset**.

> 📄 Laporan lengkap dapat dibaca pada berkas [`Laporan_BFS_Food_Delivery.pdf`](Laporan_BFS_Food_Delivery.pdf).

## Tim Penyusun

| Nama | NIM |
| :--- | :--- |
| Harry Styles | 2310512047 |
| Taylor Swift | 2310512083 |

## Ringkasan Studi Kasus & Analisis

Studi kasus memodelkan graf berarah antar 5 zona pengiriman (`Central`, `East`, `North`, `South`, `West`) dari `Food_Delivery_Route_Efficiency_Dataset.csv` (200 catatan pengiriman; sumber dataset: [Kaggle - prince7489](https://www.kaggle.com/datasets/prince7489/food-delivery-route-efficiency-dataset)). Sisi antar zona dibentuk berdasarkan pemenuhan ambang batas waktu layanan (SLA) pada kolom `delivery_time_min`.

- **Kompleksitas Teoretis** (representasi *adjacency list*):
  - **BFS Iteratif** (antrean FIFO / `collections.deque`): Waktu kasus terburuk $\Theta(V + E)$, kasus terbaik $\Theta(V)$, ruang tambahan $\Theta(V)$.
  - **BFS Rekursif** (per *level* dengan argumen *frontier*): Waktu kasus terburuk $\Theta(V + E)$, kasus terbaik $\Theta(V)$, ruang tambahan $\Theta(V)$ (gabungan *frontier* dan *call stack* sedalam $D$).
- **Ringkasan Hasil Pengujian**:
  - **Graf antar zona (5 node, SLA `T = 35–50` menit)**: Kedua algoritma menghasilkan `dist` yang identik; pada `T = 45` menit seluruh zona terjangkau dari `Central` (maksimum 4 hop), sedangkan pada `T = 35` dan `40` menit zona `South` dan `East` tidak terjangkau.
  - **Graf acak berbasis dataset (`V = 1.000`–`200.000`, $E \approx 3V$)**: BFS rekursif konsisten **7%–16% lebih cepat** karena kedalaman graf dangkal (12–19 level) sehingga pemanggilan rekursif sedikit dan bebas overhead operasi antrean per node.
  - **Graf rantai (`V = 500`–`8.000`, kedalaman $D = V$)**: BFS rekursif sekitar **2,8–3,3× lebih lambat** akibat biaya *stack frame* dan berisiko memicu `RecursionError` tanpa penyesuaian `sys.setrecursionlimit`. Oleh karena itu, **BFS iteratif** lebih disarankan untuk implementasi umum.

## Struktur Proyek

```text
.
├── Laporan_BFS_Food_Delivery.pdf              # Laporan lengkap analisis kompleksitas & eksperimen
├── bfs_app.py                                 # Aplikasi benchmark desktop (Tkinter + Matplotlib)
├── bfs_streamlit.py                           # Aplikasi benchmark web (Streamlit + Pandas + Matplotlib)
├── Food_Delivery_Route_Efficiency_Dataset.csv # Dataset waktu pengiriman (200 baris)
├── requirements.txt                           # Daftar dependensi Python
├── .gitignore
└── README.md
```

## Fitur Aplikasi Benchmark

Proyek menyediakan dua antarmuka interaktif (`bfs_app.py` dan `bfs_streamlit.py`) untuk mereplikasi dan menguji *running time* kedua algoritma secara langsung:

- **Perbandingan Algoritma**: Menjalankan BFS iteratif, BFS rekursif, atau keduanya sekaligus dengan verifikasi otomatis bahwa larik `dist` identik.
- **Dua Jenis Graf Sintetis**:
  - **Graf acak (berbasis dataset)**: Tiap node membangkitkan 6 kandidat sisi yang dipertahankan jika sampel *bootstrap* `delivery_time_min <= 45.0` menit. Batas maksimum `V`: `500.000` (desktop) / `300.000` (Streamlit).
  - **Graf rantai (kasus terburuk rekursi)**: Graf linear `0 -> 1 -> ... -> V-1` untuk menguji kedalaman rekursi. Batas maksimum `V`: `10.000`.
- **Pengukuran Akurat**: Menggunakan `time.perf_counter()` dan melaporkan **median** waktu eksekusi (ms) dari `1`–`20` pengulangan.
- **Tabel, Grafik, & Ekspor**: Menampilkan tabel (`V`, `E`, `V + E`, `Level`, `Iteratif (ms)`, `Rekursif (ms)`, `Rasio rek/iter`), grafik garis dengan opsi **skala logaritmik**, serta ekspor hasil ke CSV (`hasil_running_time.csv`).
- **Dataset Fleksibel**: Otomatis membaca `Food_Delivery_Route_Efficiency_Dataset.csv`, mendukung pemilihan/unggahan CSV lain yang memiliki kolom `delivery_time_min`, atau memakai distribusi acak cadangan (`2.0`–`110.0` menit) bila dataset tidak tersedia.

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

## Referensi

1. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to Algorithms* (4th ed.). MIT Press.
2. Levitin, A. (2012). *Introduction to the Design and Analysis of Algorithms* (3rd ed.). Pearson.
3. Moore, E. F. (1959). *The shortest path through a maze*. Proceedings of an International Symposium on the Theory of Switching, Part II (pp. 285–292).
4. prince7489. *Food Delivery Route Efficiency Dataset*. Kaggle. https://www.kaggle.com/datasets/prince7489/food-delivery-route-efficiency-dataset
5. Sedgewick, R., & Wayne, K. (2011). *Algorithms* (4th ed.). Addison-Wesley.
