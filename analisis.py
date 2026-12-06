# ============================================================
# analisis.py  -  TAHAP ANALISIS DATA (Global Stream)
# ============================================================
# TUJUAN (apa yang mau ditampilkan di dashboard):
#   1. Kartu angka KPI  : jumlah pengguna, total & rata-rata menit streaming,
#                         rata-rata lagu disukai, lagu disukai per 100 menit
#   2. Grafik batang    : perbandingan total & rata-rata per kategori
#                         (negara, platform, genre, langganan, waktu dengar, usia)
#   3. Grafik tren      : pola per periode (bulan/tahun jika ada kolom tanggal,
#                         jika tidak ada: pola per waktu dengar dalam sehari)
#   4. Top peringkat    : artis, negara, dan porsi tiap kategori
#
# Input  : data_hasil/04_data_bersih.csv  (hasil tahap cleaning)
# Output : semua tabel .csv disimpan di folder hasil_analisis/
# ============================================================
import os
import re
import pandas as pd

# ------------------------------------------------------------
# 1. PERSIAPAN DATA
# ------------------------------------------------------------
FILE_DATA = "data_hasil/04_data_bersih.csv"
FOLDER_OUTPUT = "hasil_analisis"
os.makedirs(FOLDER_OUTPUT, exist_ok=True)

df = pd.read_csv(FILE_DATA, sep=",")
print("Ukuran data:", df.shape)
print(df.dtypes)


def simpan(tabel, nama_file):
    """Simpan tabel ke folder hasil_analisis (index=False)."""
    tabel.to_csv(os.path.join(FOLDER_OUTPUT, nama_file), index=False)
    print("Tersimpan:", nama_file)


def slug(teks):
    """Ubah nama kolom jadi nama file aman: 'Top Genre' -> 'top_genre'."""
    return re.sub(r"[^a-z0-9]+", "_", teks.lower()).strip("_")


# ------------------------------------------------------------
# 2. PEMETAAN KOLOM (Waktu / Angka / Kategori / Identitas)
#    >>> Sesuaikan nama kolom di bagian ini dengan data kalian <<<
# ------------------------------------------------------------
KOLOM_ID = "User ID"              # Identitas (data unik)
KOLOM_TANGGAL = None              # Waktu (tanggal). Isi nama kolom jika ada, contoh "Date"
KOLOM_WAKTU_HARI = "Listening Time (Morning/Afternoon/Night)"  # Waktu (bagian hari)
KOLOM_MENIT = "Minutes Streamed Per Day"   # Angka
KOLOM_LAGU = "Number of Songs Liked"       # Angka
KOLOM_USIA = "Age"                         # Angka
KOLOM_ARTIS = "Most Played Artist"         # Kategori (banyak nilai -> dipakai untuk peringkat)
KOLOM_KATEGORI = [                         # Kategori untuk grouping
    "Country",
    "Streaming Platform",
    "Top Genre",
    "Subscription Type",
    KOLOM_WAKTU_HARI,
]

# Jika kolom ID tidak ada di data, buat ID dari nomor baris
if KOLOM_ID not in df.columns:
    print(f"Peringatan: kolom '{KOLOM_ID}' tidak ditemukan, dibuat ID dari nomor baris.")
    KOLOM_ID = "ID Baris"
    df[KOLOM_ID] = range(1, len(df) + 1)

# Susun tabel pemetaan lalu simpan
peran = {KOLOM_ID: "Identitas", KOLOM_MENIT: "Angka", KOLOM_LAGU: "Angka",
         KOLOM_USIA: "Angka", KOLOM_ARTIS: "Kategori", KOLOM_WAKTU_HARI: "Waktu (bagian hari)"}
for k in KOLOM_KATEGORI:
    peran.setdefault(k, "Kategori")
if KOLOM_TANGGAL:
    peran[KOLOM_TANGGAL] = "Waktu"
pemetaan = pd.DataFrame({
    "kolom": df.columns,
    "peran": [peran.get(c, "Angka" if pd.api.types.is_numeric_dtype(df[c]) else "Kategori")
              for c in df.columns],
})
print("\nPemetaan kolom:")
print(pemetaan)
simpan(pemetaan, "01_pemetaan_kolom.csv")

# ------------------------------------------------------------
# 3. KOLOM TURUNAN
# ------------------------------------------------------------
if KOLOM_TANGGAL:
    # Ada kolom tanggal -> turunkan Tahun, Bulan, Kuartal
    df[KOLOM_TANGGAL] = pd.to_datetime(df[KOLOM_TANGGAL])
    tgl = df[KOLOM_TANGGAL]
    df["Tahun"] = tgl.dt.year
    df["Bulan"] = tgl.dt.to_period("M").dt.to_timestamp()  # tanggal 1 tiap bulan
    df["Kuartal"] = tgl.dt.quarter
else:
    print("\nCatatan: data tidak punya kolom tanggal, kolom Tahun/Bulan/Kuartal dilewati.")

# Kolom turunan dari usia: kelompok usia (dipakai untuk grouping)
df["Kelompok Usia"] = pd.cut(
    df[KOLOM_USIA],
    bins=[0, 17, 24, 34, 44, 54, 200],
    labels=["Di bawah 18", "18-24", "25-34", "35-44", "45-54", "55 ke atas"],
).astype(str)
KOLOM_KATEGORI.append("Kelompok Usia")

simpan(df, "02_data_turunan.csv")

# ------------------------------------------------------------
# 4. PERHITUNGAN KPI
# ------------------------------------------------------------
jumlah_pengguna = df[KOLOM_ID].nunique()
total_menit = df[KOLOM_MENIT].sum()
rata_menit = df[KOLOM_MENIT].mean()
rata_lagu = df[KOLOM_LAGU].mean()
lagu_per_100_menit = df[KOLOM_LAGU].sum() / total_menit * 100

print("\n=== KPI ===")
print(f"Jumlah pengguna           : {jumlah_pengguna:,}")
print(f"Total menit streaming/hari: {total_menit:,.0f}")
print(f"Rata-rata menit/hari      : {rata_menit:,.1f}")
print(f"Rata-rata lagu disukai    : {rata_lagu:,.1f}")
print(f"Lagu disukai per 100 menit: {lagu_per_100_menit:,.2f}")

kpi = pd.DataFrame({
    "kpi": ["Jumlah pengguna", "Total menit streaming per hari",
            "Rata-rata menit streaming per hari", "Rata-rata lagu disukai",
            "Lagu disukai per 100 menit"],
    "nilai": [jumlah_pengguna, total_menit, rata_menit, rata_lagu, lagu_per_100_menit],
}).round(2)
simpan(kpi, "03_kpi_utama.csv")

# ------------------------------------------------------------
# 5. PENGELOMPOKAN (GROUPING) PER KATEGORI
#    Total & rata-rata per kelompok, urut dari terbesar
# ------------------------------------------------------------
for kolom in KOLOM_KATEGORI:
    ringkas = (
        df.groupby(kolom)
        .agg(
            jumlah_pengguna=(KOLOM_ID, "nunique"),
            total_menit=(KOLOM_MENIT, "sum"),
            rata2_menit=(KOLOM_MENIT, "mean"),
            total_lagu_disukai=(KOLOM_LAGU, "sum"),
            rata2_lagu_disukai=(KOLOM_LAGU, "mean"),
        )
        .sort_values("total_menit", ascending=False)
        .round(2)
        .reset_index()
    )
    print(f"\n=== Grouping: {kolom} ===")
    print(ringkas)
    simpan(ringkas, f"04_grup_{slug(kolom)}.csv")

# ------------------------------------------------------------
# 6. ANALISIS TREN & PERINGKAT
# ------------------------------------------------------------
if KOLOM_TANGGAL:
    # --- Tren per bulan ---
    per_bulan = df.groupby("Bulan", as_index=False)[KOLOM_MENIT].sum()
    simpan(per_bulan, "05_tren_per_bulan.csv")

    # --- Pertumbuhan per tahun ---
    per_tahun = df.groupby("Tahun", as_index=False)[KOLOM_MENIT].sum()
    per_tahun["pertumbuhan"] = per_tahun[KOLOM_MENIT].pct_change()
    simpan(per_tahun, "05_pertumbuhan_per_tahun.csv")

    # --- Periode tertinggi ---
    bulan_top = per_bulan.sort_values(KOLOM_MENIT, ascending=False).iloc[0]
    print("\nBulan tertinggi:", bulan_top["Bulan"], "->", bulan_top[KOLOM_MENIT])
else:
    # Tidak ada tanggal: "periode" = waktu dengar dalam sehari
    per_waktu = (
        df.groupby(KOLOM_WAKTU_HARI)
        .agg(jumlah_pengguna=(KOLOM_ID, "nunique"),
             total_menit=(KOLOM_MENIT, "sum"),
             rata2_menit=(KOLOM_MENIT, "mean"))
        .sort_values("total_menit", ascending=False)
    )
    per_waktu["porsi_menit"] = per_waktu["total_menit"] / per_waktu["total_menit"].sum()
    per_waktu = per_waktu.round(4).reset_index()
    simpan(per_waktu, "05_tren_per_waktu_dengar.csv")
    print("\nWaktu dengar tertinggi:", per_waktu.iloc[0][KOLOM_WAKTU_HARI])
    print("Catatan: pertumbuhan per tahun tidak dihitung karena tidak ada kolom tanggal.")

# --- Peringkat: 10 artis terbanyak (jumlah pengguna) ---
top_artis = (
    df.groupby(KOLOM_ARTIS)
    .agg(jumlah_pengguna=(KOLOM_ID, "nunique"), total_menit=(KOLOM_MENIT, "sum"))
    .sort_values("jumlah_pengguna", ascending=False)
    .head(10)
    .reset_index()
)
simpan(top_artis, "06_top10_artis.csv")

# --- Peringkat: 5 negara dengan total menit tertinggi ---
top_negara = df.groupby("Country")[KOLOM_MENIT].sum().nlargest(5).reset_index()
simpan(top_negara, "06_top5_negara.csv")

# --- Porsi tiap kategori (0-1) ---
for kolom in KOLOM_KATEGORI:
    porsi = df[kolom].value_counts(normalize=True).round(4).reset_index()
    porsi.columns = [kolom, "porsi"]
    simpan(porsi, f"07_porsi_{slug(kolom)}.csv")

print("\nSelesai. Semua tabel ada di folder:", FOLDER_OUTPUT)
