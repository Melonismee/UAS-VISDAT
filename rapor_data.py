import pandas as pd
from openpyxl import load_workbook

MAPEL = ["Agama", "PPKn", "B.Indo", "Mat", "IPA", "IPS", "IPAS", "Seni",
         "PJOK", "BTA", "B.Inggris", "B.Banjar", "PLH"]
MAPEL_DISETARAKAN = ["Agama", "PPKn", "B.Indo", "Mat", "IPAS", "Seni",
                     "PJOK", "BTA", "B.Inggris", "Mulok"]
DIMENSI = ["Tahun", "Semester", "Kelas", "Kurikulum"]
WARNA_NILAI_DIKECUALIKAN = {"FFF2CC", "FF0000"}
RENTANG_NILAI = ["<80", "80-<85", "85-<90", "≥90"]


def baca_rapor(path, mapel=MAPEL):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = iter(book["Sheet1"].rows)
        columns = {cell.value: i for i, cell in enumerate(next(rows)) if cell.value}
        records = []
        kolom_nilai = [subject for subject in mapel if subject in columns]
        for row in rows:
            def value(key):
                return row[columns[key]].value

            if not any(key in columns and value(key) is not None for key in ("ID", "Nama")):
                continue
            record = {key: str(value(key) or "Belum tercatat").strip() for key in DIMENSI}
            tingkat = str(value("Tingkat") or "").strip()
            record["Tingkat"] = tingkat if tingkat in {"1", "2", "3", "4", "5", "6"} else None
            record["Rombel"] = record["Kelas"].upper() if record["Kelas"] not in ("", "Belum tercatat") else None
            record["Kelas"] = f"{tingkat}{value('Kelas') or ''}".strip() or "Belum tercatat"
            for subject in kolom_nilai:
                cell = row[columns[subject]]
                fill = getattr(cell, "fill", None)
                marked = (
                    fill and fill.patternType == "solid" and fill.fgColor.type == "rgb"
                    and fill.fgColor.rgb[-6:] in WARNA_NILAI_DIKECUALIKAN
                )
                if type(cell.value) in (int, float) and 0 <= cell.value <= 100 and not marked:
                    record[subject] = cell.value
            records.append(record)
        return pd.DataFrame(records).reindex(columns=[*DIMENSI, "Tingkat", "Rombel", *mapel])
    finally:
        book.close()


def pilih(data, filters):
    for key, values in filters.items():
        if values:
            data = data[data[key].isin(values)]
    return data


def komposisi_nilai_per_mapel(data):
    rentang = pd.cut(
        data["Nilai"], bins=[0, 80, 85, 90, float("inf")],
        labels=RENTANG_NILAI, right=False,
    )
    komposisi = (
        data.assign(Rentang=rentang)
        .groupby(["Mapel", "Rentang"], observed=False)
        .size().rename("Jumlah").reset_index()
    )
    total = komposisi.groupby("Mapel")["Jumlah"].transform("sum")
    return komposisi.assign(
        Total=total,
        Proporsi=komposisi["Jumlah"] / total,
        Urutan=komposisi["Rentang"].cat.codes,
    )


def ringkas_peta_tingkat(data, mapel=MAPEL, mapel_tetap_tampil=()):
    """Rata-rata dihitung langsung dari seluruh nilai di tingkat yang sama."""
    nilai = data.melt(id_vars="Tingkat", value_vars=mapel, var_name="Mapel", value_name="Nilai")
    ringkasan = (
        nilai.groupby(["Tingkat", "Mapel"], as_index=False)["Nilai"]
        .agg(Rerata="mean", Jumlah="count")
    )
    berisi_nilai = ringkasan["Jumlah"].gt(0)
    jumlah_tingkat = ringkasan.loc[berisi_nilai, "Tingkat"].nunique()
    cakupan = ringkasan.groupby("Mapel")["Rerata"].transform("count")
    lengkap = berisi_nilai & cakupan.eq(jumlah_tingkat)
    return ringkasan.loc[lengkap | ringkasan["Mapel"].isin(mapel_tetap_tampil)]


def ringkas_semester(nilai, kelompok):
    """Bandingkan hanya kelompok yang punya nilai pada semester 1 dan 2."""
    kolom = pd.MultiIndex.from_product([["Rerata", "Jumlah"], ["1", "2"]])
    statistik = (
        nilai.groupby(kelompok + ["Semester"])["Nilai"]
        .agg(Rerata="mean", Jumlah="size")
        .unstack("Semester")
        .reindex(columns=kolom)
    )
    statistik.columns = ["S1", "S2", "N1", "N2"]
    bersama = statistik.dropna().reset_index().astype({"N1": int, "N2": int})
    return bersama.assign(Selisih=bersama["S2"] - bersama["S1"])


def pergeseran_persentil(nilai):
    persentil = [0.10, 0.25, 0.50, 0.75, 0.90]
    tabel = (
        nilai.groupby("Semester")["Nilai"].quantile(persentil).unstack("Semester")
        .reindex(columns=["1", "2"])
        .dropna()
        .rename(columns={"1": "S1", "2": "S2"})
    )
    return tabel.assign(
        Persentil=(tabel.index * 100).astype(int),
        Selisih=tabel["S2"] - tabel["S1"],
    ).reset_index(drop=True)
