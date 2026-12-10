# Pola Nilai Rapor

Dashboard Streamlit untuk meninjau rata-rata dan sebaran nilai rapor menurut semester, mata pelajaran, dan tingkat kelas. Tampilan dapat disaring berdasarkan tahun ajaran, semester, kurikulum, tingkat kelas, dan rombongan belajar.

## Menjalankan secara lokal

Dari folder proyek, instal dependensi dan jalankan Streamlit.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Letakkan berkas rapor disetarakan di `DATA/dashboard/rapor_disetarakan.xlsx`. Berkas ini disimpan secara lokal dan dikecualikan oleh `.gitignore`. Dashboard menampilkan petunjuk penempatan berkas jika data belum tersedia.

## Struktur proyek

| Berkas atau folder | Isi |
| --- | --- |
| `app.py` | Halaman Streamlit dan filter dashboard |
| `rapor_data.py` | Pembacaan dan pengolahan nilai rapor |
| `rapor_charts.py` | Spesifikasi visualisasi Altair |
| `assets/` | Latar aurora dan gaya tampilan |
| `.streamlit/config.toml` | Pengaturan tema Streamlit |
| `requirements.txt` | Dependensi Python |
