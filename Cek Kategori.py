import pandas as pd

# 1. Baca hasil tahap sebelumnya
df = pd.read_csv("data_hasil/02_teks_standar.csv")

# 2. Daftar kolom kategori yang akan dicek
kolom_kategori = [
    "Country",
    "Streaming Platform",
    "Top Genre",
    "Subscription Type",
    "Listening Time (Morning/Afternoon/Night)",]

# 3. Tampilkan jumlah tiap nilai (cari penulisan ganda / typo)
for col in kolom_kategori:
    print(f"\n{col}")
    print(df[col].value_counts())

# 4. Cek kolom artis
print("\nJumlah artis unik:", df["Most Played Artist"].nunique())
print(df["Most Played Artist"].value_counts())

# 5. Simpan hasil tahap 3
df.to_csv("data_hasil/03_kategori_dicek.csv", index=False)
print("\nTersimpan: data_hasil/03_kategori_dicek.csv")