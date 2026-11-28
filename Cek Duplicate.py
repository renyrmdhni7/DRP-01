import os
import pandas as pd

os.makedirs("data_hasil", exist_ok=True)  # [TAMBAHAN] buat folder output

df = pd.read_csv("data_mentah/Global_Stream.csv", sep=",")

print("Ukuran awal:", df.shape)
print(df.head())

# Cek missing value & duplikat
print(df.isna().sum())
print("Jumlah data duplicate:", df.duplicated().sum())
df = df.drop_duplicates()

df.to_csv("data_hasil/01_tanpa_duplikat.csv", index=False)