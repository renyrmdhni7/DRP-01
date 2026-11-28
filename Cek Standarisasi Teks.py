import pandas as pd

df = pd.read_csv("data_hasil/01_tanpa_duplikat.csv")

kolom_teks = df.select_dtypes(include=["object", "string"]).columns
for k in kolom_teks:
    df[k] = df[k].str.strip()
    if k != "Country":
        df[k] = df[k].str.title()

output_path = "data_hasil/02_teks_standar.csv"
df.to_csv(output_path, index=False)

print("Berhasil disimpan ke:", output_path)
print("Ukuran data:", df.shape)
print("Contoh Country:", df["Country"].unique())