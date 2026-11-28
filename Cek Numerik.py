import pandas as pd

df = pd.read_csv("data_hasil/03_kategori_dicek.csv")  # [TAMBAHAN] baca hasil tahap 3

# Cek ringkasan statistik kolom numerik
print("\nStatistik Numerik")
print(df[["Age", "Minutes Streamed Per Day", "Number of Songs Liked"]].describe())

print("\nUkuran akhir:", df.shape)

df.to_csv("data_hasil/04_data_bersih.csv", index=False)