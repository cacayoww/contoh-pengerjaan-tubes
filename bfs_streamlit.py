"""
BFS Benchmark (versi web, Streamlit) - Iteratif vs Rekursif

Menjalankan:
    pip install -r requirements.txt
    streamlit run bfs_streamlit.py

Opsional: letakkan Food_Delivery_Route_Efficiency_Dataset.csv di folder yang sama
atau unggah lewat sidebar agar waktu pengiriman graf acak diambil dari dataset.
"""
import csv
import io
import os
import random
import statistics
import sys
import threading
import time
from collections import deque

import pandas as pd
import streamlit as st
from matplotlib.figure import Figure

# =====================================================================
#  INTI ALGORITMA (sama dengan versi desktop)
# =====================================================================
INF = -1
NAMA_CSV = "Food_Delivery_Route_Efficiency_Dataset.csv"
KOLOM_WAKTU = "delivery_time_min"

JENIS_GRAF = {
    "Graf acak (berbasis dataset)": "acak",
    "Graf rantai (kasus terburuk rekursi)": "rantai",
}
MAKS_V = {"acak": 300_000, "rantai": 10_000}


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
    hasil = []
    for _ in range(ulang):
        t = time.perf_counter()
        fungsi()
        hasil.append(time.perf_counter() - t)
    return statistics.median(hasil) * 1000.0


def ukur_satu_ukuran(V, jenis, pakai_iter, pakai_rek, ulang, waktu, rng):
    sys.setrecursionlimit(max(10_000, V + 1_000))
    adj, E = graf_acak(V, waktu, rng) if jenis == "acak" else graf_rantai(V)
    row = {"V": V, "E": E, "V + E": V + E, "Level": None,
           "Iteratif (ms)": None, "Rekursif (ms)": None, "Rasio rek/iter": None}

    d_it = d_rek = None
    if pakai_iter:
        d_it, _ = bfs_iteratif(adj, 0)
    if pakai_rek:
        d_rek, _ = bfs_rekursif(adj, 0)
    if d_it is not None and d_rek is not None and d_it != d_rek:
        raise RuntimeError("Hasil iteratif dan rekursif berbeda (seharusnya identik).")
    row["Level"] = max(d_it if d_it is not None else d_rek) + 1

    if pakai_iter:
        row["Iteratif (ms)"] = ukur(lambda: bfs_iteratif(adj, 0), ulang)
    if pakai_rek:
        row["Rekursif (ms)"] = ukur(lambda: bfs_rekursif(adj, 0), ulang)
    if pakai_iter and pakai_rek and row["Iteratif (ms)"]:
        row["Rasio rek/iter"] = row["Rekursif (ms)"] / row["Iteratif (ms)"]
    return row


def jalankan_di_thread(fungsi, *args):
    """Jalankan di thread dengan stack besar agar rekursi dalam aman."""
    hasil = {}

    def target():
        try:
            hasil["nilai"] = fungsi(*args)
        except Exception as e:  # noqa: BLE001
            hasil["error"] = e

    try:
        threading.stack_size(128 * 1024 * 1024)
    except (ValueError, RuntimeError):
        pass
    th = threading.Thread(target=target)
    th.start()
    th.join()
    try:
        threading.stack_size(0)
    except (ValueError, RuntimeError):
        pass
    if "error" in hasil:
        raise hasil["error"]
    return hasil["nilai"]


def parse_ukuran(teks, jenis):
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


def muat_waktu(file_teks):
    rd = csv.DictReader(file_teks)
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


def buat_grafik(df, skala_log):
    fig = Figure(figsize=(8, 4.2), dpi=110)
    ax = fig.add_subplot(111)
    ada = False
    for kolom, label, gaya, warna in (("Iteratif (ms)", "BFS iteratif", "o-", "#1f5fa8"),
                                      ("Rekursif (ms)", "BFS rekursif", "s--", "#d9622b")):
        if kolom in df and df[kolom].notna().any():
            d = df[df[kolom].notna()]
            ax.plot(d["V"], d[kolom], gaya, label=label, color=warna)
            ada = True
    ax.set_title("Running time BFS vs ukuran input")
    ax.set_xlabel("Ukuran input V (jumlah node)")
    ax.set_ylabel("Waktu eksekusi (ms)")
    ax.grid(alpha=0.3)
    if ada:
        if skala_log:
            ax.set_xscale("log")
            ax.set_yscale("log")
        ax.legend()
    fig.tight_layout()
    return fig


# =====================================================================
#  ANTAR MUKA STREAMLIT
# =====================================================================
def tampilkan(rows, skala_log, tabel_ph, grafik_ph):
    if not rows:
        tabel_ph.info("Belum ada hasil. Atur pengaturan di sidebar lalu klik **Jalankan**.")
        grafik_ph.empty()
        return
    df = pd.DataFrame(rows)
    for kolom in ("Iteratif (ms)", "Rekursif (ms)", "Rasio rek/iter"):
        df[kolom] = pd.to_numeric(df[kolom])  # None -> NaN agar kolom bertipe angka
    with tabel_ph.container():
        st.subheader("Tabel perbandingan running time")
        st.dataframe(
            df,
            hide_index=True,
            column_config={
                "V": st.column_config.NumberColumn("V (node)", format="%d"),
                "E": st.column_config.NumberColumn("E (sisi)", format="%d"),
                "V + E": st.column_config.NumberColumn("V + E", format="%d"),
                "Level": st.column_config.NumberColumn("Level", format="%d"),
                "Iteratif (ms)": st.column_config.NumberColumn("Iteratif (ms)", format="%.3f"),
                "Rekursif (ms)": st.column_config.NumberColumn("Rekursif (ms)", format="%.3f"),
                "Rasio rek/iter": st.column_config.NumberColumn("Rasio rek/iter", format="%.2f"),
            },
        )
    with grafik_ph.container():
        st.subheader("Grafik running time")
        st.pyplot(buat_grafik(df, skala_log))


def main():
    st.set_page_config(page_title="BFS Benchmark", layout="wide")
    st.title("BFS Benchmark: Iteratif vs Rekursif")
    st.caption("Membandingkan running time BFS iteratif dan BFS rekursif (per level) pada graf berbagai ukuran.")

    sb = st.sidebar
    sb.header("Pengaturan")
    sb.markdown("**Algoritma**")
    pakai_iter = sb.checkbox("BFS Iteratif", value=True)
    pakai_rek = sb.checkbox("BFS Rekursif", value=True)
    jenis_label = sb.selectbox("Jenis graf", list(JENIS_GRAF))
    jenis = JENIS_GRAF[jenis_label]
    teks_ukuran = sb.text_input(
        "Ukuran input (V)", value="1000, 2000, 5000, 10000, 20000, 50000",
        help=f"Satu atau beberapa nilai, pisahkan dengan koma. Batas: "
             f"{fmt_int(MAKS_V['acak'])} (graf acak), {fmt_int(MAKS_V['rantai'])} (graf rantai).")
    ulang = int(sb.number_input("Jumlah pengulangan (median)", min_value=1, max_value=20, value=5, step=1))
    unggah = sb.file_uploader("Dataset CSV (opsional)", type="csv",
                              help=f"Harus memiliki kolom '{KOLOM_WAKTU}'.")
    skala_log = sb.checkbox("Skala logaritmik pada grafik", value=False)
    jalan = sb.button("Jalankan", type="primary")

    # --- sumber waktu pengiriman
    waktu, sumber = None, ""
    try:
        if unggah is not None:
            waktu = muat_waktu(io.StringIO(unggah.getvalue().decode("utf-8-sig"), newline=""))
            sumber = f"{unggah.name} ({len(waktu)} baris)"
        else:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), NAMA_CSV)
            if os.path.exists(path):
                with open(path, newline="", encoding="utf-8-sig") as f:
                    waktu = muat_waktu(f)
                sumber = f"{NAMA_CSV} ({len(waktu)} baris)"
    except ValueError as e:
        sb.error(str(e))
        waktu = None
    if waktu is None:
        waktu = waktu_cadangan()
        sumber = "dataset tidak tersedia; memakai distribusi acak 2-110 menit"
    sb.caption(f"Sumber waktu pengiriman: {sumber}")

    tabel_ph, grafik_ph = st.empty(), st.empty()

    if not jalan:
        tampilkan(st.session_state.get("rows", []), skala_log, tabel_ph, grafik_ph)
        return

    # --- validasi
    if not (pakai_iter or pakai_rek):
        st.warning("Pilih minimal satu algoritma (iteratif/rekursif).")
        return
    try:
        ukuran = parse_ukuran(teks_ukuran, jenis)
    except ValueError as e:
        st.error(str(e))
        return

    # --- jalankan
    rng = random.Random(42)
    rows = []
    st.session_state["rows"] = rows
    progress = st.progress(0.0)
    status = st.empty()
    try:
        for i, V in enumerate(ukuran, start=1):
            status.text(f"Memproses V = {fmt_int(V)} ...")
            rows.append(jalankan_di_thread(ukur_satu_ukuran, V, jenis, pakai_iter, pakai_rek,
                                           ulang, waktu, rng))
            progress.progress(i / len(ukuran))
            tampilkan(rows, skala_log, tabel_ph, grafik_ph)
    except Exception as e:  # noqa: BLE001
        st.error(f"Terjadi kesalahan: {type(e).__name__}: {e}")
        return
    status.success("Selesai.")
    st.download_button("Unduh tabel (CSV)", pd.DataFrame(rows).to_csv(index=False).encode("utf-8"),
                       file_name="hasil_running_time.csv", mime="text/csv")


main()
