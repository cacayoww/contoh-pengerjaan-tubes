"""
BFS Benchmark - Iteratif vs Rekursif
Aplikasi desktop sederhana untuk membandingkan running time BFS iteratif dan
BFS rekursif (per level) pada graf berbagai ukuran.

Kebutuhan : Python 3.8+ dan matplotlib  ->  pip install matplotlib
            (Tkinter sudah termasuk pada Python dari python.org; di Linux:
             sudo apt install python3-tk)
Menjalankan: python bfs_app.py
Opsional  : letakkan Food_Delivery_Route_Efficiency_Dataset.csv di folder yang
            sama (atau pilih lewat tombol "Pilih CSV...") agar waktu pengiriman
            pada graf acak diambil dari dataset.
"""
import csv
import os
import queue
import random
import statistics
import sys
import threading
import time
from collections import deque

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import matplotlib

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

# =====================================================================
#  INTI ALGORITMA (tanpa GUI)
# =====================================================================
INF = -1
NAMA_CSV = "Food_Delivery_Route_Efficiency_Dataset.csv"
KOLOM_WAKTU = "delivery_time_min"

JENIS_GRAF = {
    "Graf acak (berbasis dataset)": "acak",
    "Graf rantai (kasus terburuk rekursi)": "rantai",
}
MAKS_V = {"acak": 500_000, "rantai": 10_000}


def bfs_iteratif(adj, s):
    """BFS dengan antrean (queue). Waktu Theta(V+E)."""
    dist = [INF] * len(adj)
    parent = [-1] * len(adj)
    dist[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if dist[v] == INF:
                dist[v] = dist[u] + 1
                parent[v] = u
                q.append(v)
    return dist, parent


def _bfs_rek(adj, frontier, dist, parent, level):
    if not frontier:
        return
    berikut = []
    for u in frontier:
        for v in adj[u]:
            if dist[v] == INF:
                dist[v] = level + 1
                parent[v] = u
                berikut.append(v)
    _bfs_rek(adj, berikut, dist, parent, level + 1)


def bfs_rekursif(adj, s):
    """BFS rekursif per level (frontier dikirim sebagai argumen)."""
    dist = [INF] * len(adj)
    parent = [-1] * len(adj)
    dist[s] = 0
    _bfs_rek(adj, [s], dist, parent, 0)
    return dist, parent


def graf_acak(V, waktu, rng, deg=6, ambang=45.0):
    """Tiap node membangkitkan `deg` kandidat sisi; sisi dipertahankan jika
    waktu pengiriman hasil bootstrap dari dataset <= ambang (meniru SLA)."""
    adj = [[] for _ in range(V)]
    E = 0
    for u in range(V):
        for _ in range(deg):
            v = rng.randrange(V)
            if v != u and rng.choice(waktu) <= ambang:
                adj[u].append(v)
                E += 1
    return adj, E


def graf_rantai(V):
    adj = [[i + 1] if i + 1 < V else [] for i in range(V)]
    return adj, V - 1


def ukur(fungsi, ulang):
    """Median waktu eksekusi (ms) dari `ulang` kali pengulangan."""
    hasil = []
    for _ in range(ulang):
        t = time.perf_counter()
        fungsi()
        hasil.append(time.perf_counter() - t)
    return statistics.median(hasil) * 1000.0


def ukur_satu_ukuran(V, jenis, pakai_iter, pakai_rek, ulang, waktu, rng):
    adj, E = graf_acak(V, waktu, rng) if jenis == "acak" else graf_rantai(V)
    row = {"V": V, "E": E, "VE": V + E, "level": None, "iter": None, "rek": None}

    d_it = d_rek = None
    if pakai_iter:
        d_it, _ = bfs_iteratif(adj, 0)
    if pakai_rek:
        d_rek, _ = bfs_rekursif(adj, 0)
    if d_it is not None and d_rek is not None and d_it != d_rek:
        raise RuntimeError("Hasil iteratif dan rekursif berbeda (seharusnya identik).")
    ref = d_it if d_it is not None else d_rek
    row["level"] = max(ref) + 1

    if pakai_iter:
        row["iter"] = ukur(lambda: bfs_iteratif(adj, 0), ulang)
    if pakai_rek:
        row["rek"] = ukur(lambda: bfs_rekursif(adj, 0), ulang)
    return row


def parse_ukuran(teks, jenis):
    """Ubah teks 'a, b; c' menjadi daftar ukuran V yang valid dan terurut."""
    potongan = teks.replace(";", ",").replace("\n", ",").replace(" ", ",").split(",")
    potongan = [p for p in potongan if p.strip()]
    if not potongan:
        raise ValueError("Isi minimal satu ukuran input (V).")
    hasil = []
    for p in potongan:
        p = p.strip().replace(".", "").replace("_", "")
        if not p.isdigit():
            raise ValueError(f"'{p}' bukan bilangan bulat positif.")
        n = int(p)
        if n < 2:
            raise ValueError("Ukuran input minimal 2.")
        if n > MAKS_V[jenis]:
            raise ValueError(
                f"Ukuran {fmt_int(n)} melebihi batas {fmt_int(MAKS_V[jenis])} untuk jenis graf ini."
            )
        hasil.append(n)
    return sorted(set(hasil))


def muat_waktu(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        if rd.fieldnames is None or KOLOM_WAKTU not in rd.fieldnames:
            raise ValueError(f"Kolom '{KOLOM_WAKTU}' tidak ditemukan pada file CSV.")
        nilai = []
        for r in rd:
            try:
                nilai.append(float(r[KOLOM_WAKTU]))
            except (TypeError, ValueError):
                continue
    if not nilai:
        raise ValueError("Tidak ada data waktu pengiriman yang valid pada file CSV.")
    return nilai


def waktu_cadangan():
    r = random.Random(0)
    return [round(r.uniform(2.0, 110.0), 1) for _ in range(200)]


def fmt_int(n):
    return f"{n:,}".replace(",", ".")


def fmt_ms(x):
    if x is None:
        return "-"
    return (f"{x:.3f}" if x < 10 else f"{x:.2f}").replace(".", ",")


# =====================================================================
#  ANTAR MUKA
# =====================================================================
class App:
    KOLOM = ("V", "E", "VE", "level", "iter", "rek", "rasio")
    JUDUL = {
        "V": "V (node)", "E": "E (sisi)", "VE": "V + E", "level": "Level",
        "iter": "Iteratif (ms)", "rek": "Rekursif (ms)", "rasio": "Rasio rek/iter",
    }

    def __init__(self, root):
        self.root = root
        root.title("BFS Benchmark - Iteratif vs Rekursif")
        root.geometry("1180x720")
        root.minsize(1000, 640)

        self.q = queue.Queue()
        self.stop = threading.Event()
        self.thread = None
        self.rows = []
        self.waktu = None
        self.sumber_data = ""

        self.var_iter = tk.BooleanVar(value=True)
        self.var_rek = tk.BooleanVar(value=True)
        self.var_jenis = tk.StringVar(value=list(JENIS_GRAF)[0])
        self.var_ukuran = tk.StringVar(value="1000, 2000, 5000, 10000, 20000, 50000")
        self.var_ulang = tk.StringVar(value="5")
        self.var_log = tk.BooleanVar(value=False)
        self.var_status = tk.StringVar(value="Siap. Atur pengaturan lalu klik Jalankan.")
        self.var_data = tk.StringVar()

        self._bangun_ui()
        self._muat_dataset_awal()
        self._gambar_grafik()
        root.protocol("WM_DELETE_WINDOW", self._tutup)
        root.after(100, self._poll)

    # ---------------------------------------------------------------- UI
    def _bangun_ui(self):
        root = self.root
        root.columnconfigure(1, weight=1)
        root.rowconfigure(0, weight=1)

        kiri = ttk.LabelFrame(root, text=" Pengaturan ", padding=12)
        kiri.grid(row=0, column=0, sticky="ns", padx=(10, 5), pady=10)

        ttk.Label(kiri, text="Algoritma", font=("TkDefaultFont", 10, "bold")).pack(anchor="w")
        ttk.Checkbutton(kiri, text="BFS Iteratif", variable=self.var_iter).pack(anchor="w")
        ttk.Checkbutton(kiri, text="BFS Rekursif", variable=self.var_rek).pack(anchor="w")

        ttk.Label(kiri, text="Jenis graf", font=("TkDefaultFont", 10, "bold")).pack(anchor="w", pady=(12, 0))
        cb = ttk.Combobox(kiri, textvariable=self.var_jenis, values=list(JENIS_GRAF),
                          state="readonly", width=34)
        cb.pack(anchor="w")

        ttk.Label(kiri, text="Ukuran input (V)", font=("TkDefaultFont", 10, "bold")).pack(anchor="w", pady=(12, 0))
        ttk.Entry(kiri, textvariable=self.var_ukuran, width=36).pack(anchor="w")
        ttk.Label(
            kiri, wraplength=270, foreground="#555555",
            text=("Satu atau beberapa nilai, pisahkan dengan koma.\n"
                  "Batas: 500.000 (graf acak), 10.000 (graf rantai)."),
        ).pack(anchor="w")

        ttk.Label(kiri, text="Jumlah pengulangan", font=("TkDefaultFont", 10, "bold")).pack(anchor="w", pady=(12, 0))
        ttk.Spinbox(kiri, from_=1, to=20, textvariable=self.var_ulang, width=6).pack(anchor="w")
        ttk.Label(kiri, text="Waktu yang dilaporkan adalah median.", foreground="#555555").pack(anchor="w")

        ttk.Label(kiri, text="Dataset waktu pengiriman", font=("TkDefaultFont", 10, "bold")).pack(anchor="w", pady=(12, 0))
        ttk.Label(kiri, textvariable=self.var_data, wraplength=270, foreground="#555555").pack(anchor="w")
        ttk.Button(kiri, text="Pilih CSV...", command=self._pilih_csv).pack(anchor="w", pady=(4, 0))

        ttk.Separator(kiri).pack(fill="x", pady=12)
        self.btn_run = ttk.Button(kiri, text="Jalankan", command=self._jalankan)
        self.btn_run.pack(fill="x")
        self.btn_stop = ttk.Button(kiri, text="Hentikan", command=self._hentikan, state="disabled")
        self.btn_stop.pack(fill="x", pady=(4, 0))
        ttk.Button(kiri, text="Reset hasil", command=self._reset).pack(fill="x", pady=(4, 0))
        ttk.Button(kiri, text="Ekspor tabel ke CSV...", command=self._ekspor).pack(fill="x", pady=(4, 0))

        self.progress = ttk.Progressbar(kiri, mode="determinate")
        self.progress.pack(fill="x", pady=(12, 0))
        ttk.Label(kiri, textvariable=self.var_status, wraplength=270).pack(anchor="w", pady=(4, 0))

        kanan = ttk.Frame(root)
        kanan.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        kanan.columnconfigure(0, weight=1)
        kanan.rowconfigure(1, weight=1)

        tbl = ttk.LabelFrame(kanan, text=" Tabel perbandingan running time ", padding=6)
        tbl.grid(row=0, column=0, sticky="ew")
        tbl.columnconfigure(0, weight=1)
        self.tree = ttk.Treeview(tbl, columns=self.KOLOM, show="headings", height=7)
        for k in self.KOLOM:
            self.tree.heading(k, text=self.JUDUL[k])
            self.tree.column(k, width=110, anchor="e" if k != "level" else "center")
        sb = ttk.Scrollbar(tbl, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.grid(row=0, column=0, sticky="ew")
        sb.grid(row=0, column=1, sticky="ns")

        grf = ttk.LabelFrame(kanan, text=" Grafik running time ", padding=6)
        grf.grid(row=1, column=0, sticky="nsew", pady=(8, 0))
        ttk.Checkbutton(grf, text="Skala logaritmik", variable=self.var_log,
                        command=self._gambar_grafik).pack(anchor="w")
        self.fig = Figure(figsize=(6, 3.6), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=grf)
        toolbar = NavigationToolbar2Tk(self.canvas, grf)
        toolbar.update()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    # ------------------------------------------------------------ dataset
    def _muat_dataset_awal(self):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), NAMA_CSV)
        if os.path.exists(path):
            try:
                self.waktu = muat_waktu(path)
                self.var_data.set(f"{NAMA_CSV} ({len(self.waktu)} baris)")
                return
            except ValueError:
                pass
        self.waktu = waktu_cadangan()
        self.var_data.set("Dataset tidak ditemukan; memakai distribusi acak 2-110 menit.")

    def _pilih_csv(self):
        path = filedialog.askopenfilename(title="Pilih dataset CSV",
                                          filetypes=[("CSV", "*.csv"), ("Semua file", "*.*")])
        if not path:
            return
        try:
            self.waktu = muat_waktu(path)
        except (OSError, ValueError) as e:
            messagebox.showerror("Gagal memuat CSV", str(e))
            return
        self.var_data.set(f"{os.path.basename(path)} ({len(self.waktu)} baris)")

    # -------------------------------------------------------------- aksi
    def _sedang_jalan(self):
        return self.thread is not None and self.thread.is_alive()

    def _jalankan(self):
        if self._sedang_jalan():
            return
        p_it, p_rek = self.var_iter.get(), self.var_rek.get()
        if not (p_it or p_rek):
            messagebox.showwarning("Pilih algoritma", "Pilih minimal satu algoritma (iteratif/rekursif).")
            return
        jenis = JENIS_GRAF[self.var_jenis.get()]
        try:
            ukuran = parse_ukuran(self.var_ukuran.get(), jenis)
        except ValueError as e:
            messagebox.showerror("Input tidak valid", str(e))
            return
        try:
            ulang = int(self.var_ulang.get())
            if not 1 <= ulang <= 20:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input tidak valid", "Jumlah pengulangan harus bilangan bulat 1-20.")
            return

        self._reset()
        self.stop.clear()
        self.progress.configure(maximum=len(ukuran), value=0)
        self.btn_run.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.var_status.set("Memulai...")
        try:
            threading.stack_size(128 * 1024 * 1024)  # ruang untuk rekursi dalam
        except (ValueError, RuntimeError):
            pass
        self.thread = threading.Thread(
            target=self._worker,
            args=(ukuran, jenis, p_it, p_rek, ulang, list(self.waktu)),
            daemon=True,
        )
        self.thread.start()

    def _worker(self, ukuran, jenis, p_it, p_rek, ulang, waktu):
        rng = random.Random(42)
        try:
            for V in ukuran:
                if self.stop.is_set():
                    break
                self.q.put(("status", f"Memproses V = {fmt_int(V)} ..."))
                sys.setrecursionlimit(max(10_000, V + 1_000))
                self.q.put(("row", ukur_satu_ukuran(V, jenis, p_it, p_rek, ulang, waktu, rng)))
            self.q.put(("done", self.stop.is_set()))
        except Exception as e:  # noqa: BLE001 - tampilkan apa pun kesalahannya ke pengguna
            self.q.put(("error", f"{type(e).__name__}: {e}"))

    def _hentikan(self):
        self.stop.set()
        self.var_status.set("Menghentikan setelah ukuran saat ini selesai...")

    def _reset(self):
        if self._sedang_jalan():
            return
        self.rows.clear()
        self.tree.delete(*self.tree.get_children())
        self.progress.configure(value=0)
        self._gambar_grafik()

    def _ekspor(self):
        if not self.rows:
            messagebox.showinfo("Ekspor", "Belum ada hasil untuk diekspor.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")],
                                            initialfile="hasil_running_time.csv")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["V", "E", "V+E", "level", "iteratif_ms", "rekursif_ms"])
                for r in self.rows:
                    w.writerow([r["V"], r["E"], r["VE"], r["level"],
                                "" if r["iter"] is None else round(r["iter"], 4),
                                "" if r["rek"] is None else round(r["rek"], 4)])
        except OSError as e:
            messagebox.showerror("Gagal menyimpan", str(e))
            return
        self.var_status.set(f"Tabel disimpan: {os.path.basename(path)}")

    # ------------------------------------------------------ pembaruan UI
    def _poll(self):
        try:
            while True:
                jenis, data = self.q.get_nowait()
                if jenis == "status":
                    self.var_status.set(data)
                elif jenis == "row":
                    self._tambah_baris(data)
                elif jenis == "done":
                    self._selesai("Dihentikan." if data else "Selesai.")
                elif jenis == "error":
                    self._selesai("Terjadi kesalahan.")
                    messagebox.showerror("Kesalahan saat menjalankan", data)
        except queue.Empty:
            pass
        self.root.after(100, self._poll)

    def _selesai(self, pesan):
        self.btn_run.configure(state="normal")
        self.btn_stop.configure(state="disabled")
        self.var_status.set(pesan)

    def _tambah_baris(self, r):
        self.rows.append(r)
        rasio = "-"
        if r["iter"] and r["rek"]:
            rasio = f"{r['rek'] / r['iter']:.2f}".replace(".", ",") + "x"
        self.tree.insert("", "end", values=(
            fmt_int(r["V"]), fmt_int(r["E"]), fmt_int(r["VE"]), r["level"],
            fmt_ms(r["iter"]), fmt_ms(r["rek"]), rasio))
        self.tree.yview_moveto(1.0)
        self.progress.configure(value=len(self.rows))
        self._gambar_grafik()

    def _gambar_grafik(self):
        ax = self.ax
        ax.clear()
        ada = False
        for kunci, label, gaya, warna in (("iter", "BFS iteratif", "o-", "#1f5fa8"),
                                          ("rek", "BFS rekursif", "s--", "#d9622b")):
            xs = [r["V"] for r in self.rows if r[kunci] is not None]
            ys = [r[kunci] for r in self.rows if r[kunci] is not None]
            if xs:
                ax.plot(xs, ys, gaya, label=label, color=warna)
                ada = True
        ax.set_title("Running time BFS vs ukuran input")
        ax.set_xlabel("Ukuran input V (jumlah node)")
        ax.set_ylabel("Waktu eksekusi (ms)")
        ax.grid(alpha=0.3)
        if self.var_log.get() and ada:
            ax.set_xscale("log")
            ax.set_yscale("log")
        if ada:
            ax.legend()
        else:
            ax.text(0.5, 0.5, "Belum ada hasil.\nKlik 'Jalankan'.", ha="center", va="center",
                    transform=ax.transAxes, color="#888888")
        self.fig.tight_layout()
        self.canvas.draw_idle()

    def _tutup(self):
        self.stop.set()
        self.root.destroy()


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
