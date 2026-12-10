from base64 import b64encode
from importlib import reload
from pathlib import Path

import streamlit as st

import rapor_charts as grafik
import rapor_data as rapor

st.set_page_config(page_title="Pola Nilai Rapor", layout="wide")


@st.cache_resource(show_spinner=False)
def muat_ulang_modul(versi_pembaca, versi_grafik):
    reload(rapor)
    reload(grafik)


versi_pembaca = Path(rapor.__file__).stat().st_mtime_ns
muat_ulang_modul(versi_pembaca, Path(grafik.__file__).stat().st_mtime_ns)

PROYEK = Path(__file__).resolve().parent
ASET = PROYEK / "assets"
DATA_DASHBOARD = PROYEK / "DATA" / "dashboard"
MAPEL_INTI = ["Agama", "PPKn", "B.Indo", "Mat", "Seni", "PJOK", "BTA"]
KURIKULUM_TREN = ["K13", "Merdeka"]
NAMA_MAPEL = {
    "B.Indo": "Bahasa Indonesia",
    "Mat": "Matematika",
    "B.Inggris": "Bahasa Inggris",
    "Mulok": "Muatan Lokal",
}
FILTER = {
    "Tahun": "Tahun ajaran",
    "Semester": "Semester",
    "Kurikulum": "Kurikulum",
    "Tingkat": "Tingkat kelas",
    "Rombel": "Rombongan belajar",
    "Mapel": "Mata pelajaran",
}

@st.cache_data(show_spinner="Membaca data rapor.")
def muat_data(path, mapel, versi_berkas, versi_pembaca):
    return rapor.baca_rapor(path, mapel)


def format_tahun(tahun):
    return tahun.replace("-", "/")


def angka(nilai, desimal=1):
    return f"{nilai:,.{desimal}f}".translate(str.maketrans(",.", ".,"))


def reset_filter():
    for kolom in FILTER:
        st.session_state.pop(f"filter_{kolom}", None)


def saring_rapor(data, pilihan, daftar_mapel):
    dimensi = {kolom: isi for kolom, isi in pilihan.items() if kolom != "Mapel"}
    mapel = pilihan.get("Mapel") or daftar_mapel
    return rapor.pilih(data, dimensi).dropna(how="all", subset=mapel)


def opsi_filter(data, kolom, daftar_mapel):
    if kolom == "Mapel":
        ada_nilai = data[daftar_mapel].notna().any()
        return ada_nilai.index[ada_nilai].tolist()
    return sorted(data[kolom].dropna().unique())


def selaraskan_filter(data, pilihan, daftar_mapel):
    pilihan["Mapel"] = [mapel for mapel in pilihan["Mapel"] if mapel in daftar_mapel]
    aktif = saring_rapor(data, pilihan, daftar_mapel)
    hasil = {}
    if aktif.empty:
        aktif = saring_rapor(data, {}, daftar_mapel)
        for kolom, isi in pilihan.items():
            tersedia = opsi_filter(aktif, kolom, daftar_mapel)
            hasil[kolom] = [nilai for nilai in isi if nilai in tersedia]
            aktif = saring_rapor(aktif, {kolom: hasil[kolom]}, daftar_mapel)
        return hasil
    for kolom, isi in pilihan.items():
        tersedia = opsi_filter(aktif, kolom, daftar_mapel)
        hasil[kolom] = [nilai for nilai in isi if nilai in tersedia]
    return hasil


def kartu(kolom, kunci, judul, chart, pesan_kosong=None, lebar_tetap=False):
    with kolom.container(border=True, key=f"kartu-{kunci}"):
        st.subheader(judul)
        if chart is None:
            st.info(pesan_kosong or "Belum ada rapor dengan nilai lengkap pada mata pelajaran yang digunakan.")
        else:
            st.altair_chart(chart.properties(background="transparent"), use_container_width=not lebar_tetap)


aurora = b64encode((ASET / "aurora.svg").read_bytes()).decode("ascii")
tema = (ASET / "tema_aurora.html").read_text(encoding="utf-8")
st.html(tema.replace("__AURORA__", f"data:image/svg+xml;base64,{aurora}"))
st.html(
    '<div class="judul-rapor"><h1>Pola nilai <em>rapor.</em></h1>'
    '<p>SD Negeri Kuripan 2 Banjarmasin</p></div>'
)

berkas = DATA_DASHBOARD / "rapor_disetarakan.xlsx"
daftar_mapel = rapor.MAPEL_DISETARAKAN
if not berkas.is_file():
    st.info(f"Simpan berkas rapor lokal di `{berkas.relative_to(PROYEK).as_posix()}` untuk menampilkan dashboard.")
    st.stop()

data = muat_data(berkas, daftar_mapel, berkas.stat().st_mtime_ns, versi_pembaca)
if "Rombel" not in data.columns:
    # Data dari pembaca lama menyimpan tingkat dan rombel dalam satu label, misalnya 3D.
    rombel = [
        kelas.removeprefix(tingkat).strip().upper() or None
        if tingkat and kelas.startswith(tingkat) else None
        for kelas, tingkat in zip(data["Kelas"].fillna(""), data["Tingkat"].fillna(""))
    ]
    data = data.assign(Rombel=rombel)

st.sidebar.header("Filter")
st.sidebar.caption("Opsi menyesuaikan filter lain. Kosongkan suatu filter untuk memperluas pilihan.")
pilihan = {
    kolom: st.session_state.get(f"filter_{kolom}", []) for kolom in FILTER
}
pilihan = selaraskan_filter(data, pilihan, daftar_mapel)
format_opsi = {"Tahun": format_tahun, "Mapel": lambda mapel: NAMA_MAPEL.get(mapel, mapel)}
for kolom, label in FILTER.items():
    filter_lain = {nama: isi for nama, isi in pilihan.items() if nama != kolom}
    tersedia = opsi_filter(saring_rapor(data, filter_lain, daftar_mapel), kolom, daftar_mapel)
    kunci = f"filter_{kolom}"
    st.session_state[kunci] = pilihan[kolom]
    st.sidebar.multiselect(
        label, tersedia, key=kunci, format_func=format_opsi.get(kolom, str),
        placeholder="Semua" if tersedia else "Tidak ada pilihan", disabled=not tersedia,
    )
st.sidebar.button("Reset filter", on_click=reset_filter, use_container_width=True)

mapel_dipilih = pilihan["Mapel"]
mapel_tampil = mapel_dipilih or daftar_mapel
mapel_rerata = mapel_dipilih or MAPEL_INTI
basis_rerata = "mapel terpilih" if mapel_dipilih else "tujuh mapel inti"
judul_rerata = f"Rata-rata {basis_rerata}"
if len(mapel_dipilih) == 1:
    basis_rerata = NAMA_MAPEL.get(mapel_dipilih[0], mapel_dipilih[0])
    judul_rerata = f"Nilai {basis_rerata}"

lingkup = saring_rapor(data, pilihan, daftar_mapel)
if lingkup.empty:
    st.info("Tidak ada catatan rapor dengan nilai untuk kombinasi filter ini.")
    st.stop()

nilai = lingkup.melt(value_vars=mapel_tampil, var_name="Mapel", value_name="Nilai").dropna(subset=["Nilai"])
inti = lingkup.dropna(subset=mapel_rerata).copy()
inti["Nilai"] = inti[mapel_rerata].mean(axis=1)
inti["TahunAjaran"] = inti["Tahun"].map(format_tahun)
tahun_ringkas = inti["TahunAjaran"].str.replace(r"^(\d{4}/)\d{2}(\d{2})$", r"\1\2", regex=True)
inti["Periode"] = "Smt " + inti["Semester"] + "  " + tahun_ringkas
kelompok_semester = ["TahunAjaran", "Semester", "Periode"]
ranking = nilai.groupby("Mapel", as_index=False)["Nilai"].agg(Rerata="mean", Jumlah="size")
ranking["Nama"] = ranking["Mapel"].replace(NAMA_MAPEL)
ranking = ranking.sort_values("Rerata", ascending=False)
kelompok_kurikulum = (
    inti.loc[inti["Kurikulum"].isin(KURIKULUM_TREN)]
    .groupby([*kelompok_semester, "Kurikulum"])["Nilai"]
)

indikator = st.columns(4)
indikator[0].metric("Catatan rapor", angka(len(lingkup), 0))
indikator[1].metric("Tahun ajaran", lingkup["Tahun"].nunique())
indikator[2].metric("Mata pelajaran", len(ranking))
indikator[3].metric(
    "Rata-rata mapel terpilih" if mapel_dipilih else "Rata-rata semua mapel",
    angka(lingkup[mapel_tampil].mean(axis=1).mean()),
    help="Nilai mapel dalam cakupan pilihan dirata-ratakan per rapor. Setiap rapor berbobot sama.",
)
baris_waktu = st.columns(2)
tren = kelompok_kurikulum.agg(
    Mean="mean", Median="median",
    Q1=lambda nilai: nilai.quantile(0.25), Q3=lambda nilai: nilai.quantile(0.75),
    Minimum="min", Maksimum="max", Jumlah="size",
).reset_index()
if not tren.empty:
    tren["Baris"] = tren["Periode"] + "  " + tren["Kurikulum"]
kartu(
    baris_waktu[0], "tren", "Mean dan median nilai per semester",
    grafik.boxplot_kurikulum(tren, f"{judul_rerata} per rapor") if not tren.empty else None,
    pesan_kosong=f"Belum ada rapor K13 atau Merdeka dengan nilai lengkap pada {basis_rerata}.",
)

tren_semester = inti.groupby(kelompok_semester, as_index=False)["Nilai"].agg(Rerata="mean", Jumlah="size")
kartu(
    baris_waktu[1], "rata-rata-semester", "Rata-rata nilai per semester",
    grafik.tren_nilai_semester(tren_semester) if not tren_semester.empty else None,
)

baris_ringkasan = st.columns(2)
kartu(
    baris_ringkasan[0], "mapel", "Rata-rata per mapel", grafik.peringkat_mapel(ranking),
)
kartu(
    baris_ringkasan[1], "sebaran", "Sebaran nilai rapor",
    grafik.sebaran_rapor(inti[["Nilai"]]) if not inti.empty else None,
)

baris_peta = st.columns(2)
snapshot = rapor.ringkas_peta_tingkat(lingkup, mapel_tampil, mapel_dipilih or ("IPAS",))
if snapshot.empty:
    kartu(
        baris_peta[0], "heatmap", "Peta nilai per tingkat", None,
        pesan_kosong="Belum ada mata pelajaran dengan nilai pada semua tingkat yang tercakup.",
    )
else:
    tingkat = sorted(snapshot["Tingkat"].unique())
    mapel_tersedia = set(snapshot["Mapel"])
    mapel_peta = [mapel for mapel in mapel_tampil if mapel in mapel_tersedia]
    kartu(
        baris_peta[0], "heatmap", "Peta nilai per tingkat",
        grafik.peta_nilai_kelas(snapshot, tingkat, mapel_peta),
        lebar_tetap=True,
    )

komposisi = rapor.komposisi_nilai_per_mapel(nilai)
komposisi["Nama"] = komposisi["Mapel"].replace(NAMA_MAPEL)
nilai_tinggi = komposisi.loc[komposisi["Rentang"].eq(rapor.RENTANG_NILAI[-1])]
nilai_tinggi = nilai_tinggi.sort_values(["Proporsi", "Nama"], ascending=[False, True])
diagram_komposisi = grafik.komposisi_mapel(
    komposisi, rapor.RENTANG_NILAI, nilai_tinggi["Nama"].tolist(),
)
kartu(baris_peta[1], "komposisi", "Komposisi nilai per mata pelajaran", diagram_komposisi)

pencar = None
if not inti.empty and len(mapel_rerata) > 1:
    titik_rapor = inti[["Tahun", "Semester", "Tingkat", "Nilai"]].rename(
        columns={"Nilai": "Rerata"},
    )
    nilai_inti = inti[mapel_rerata]
    titik_rapor["Rentang"] = nilai_inti.max(axis=1) - nilai_inti.min(axis=1)
    titik_rapor["Tahun"] = titik_rapor["Tahun"].map(format_tahun)
    titik_rapor["Tingkat"] = titik_rapor["Tingkat"].fillna("Belum tercatat")
    pencar = grafik.scatter_seluruh_rapor(titik_rapor, judul_rerata)
kartu(
    st, "scatter-rapor", "Rata-rata dan rentang nilai rapor", pencar,
    pesan_kosong="Pilih minimal dua mata pelajaran untuk melihat rentang nilai dalam satu rapor."
    if len(mapel_rerata) == 1 else None,
)

with st.expander("Sumber data dan cara baca"):
    st.markdown(
        f"Sumber data **{berkas.name}**. Satu catatan mewakili satu rapor. "
        "Sel kosong, nilai estimasi bertanda kuning muda, dan nilai belum terverifikasi bertanda merah "
        "dikeluarkan dari perhitungan."
    )
    st.markdown(
        "Pada data penyetaraan, IPAS memakai nilai IPAS asli atau rata-rata IPA dan IPS "
        "jika keduanya tersedia. Muatan Lokal mengambil nilai PLH atau Bahasa Banjar yang tersedia. "
        "Pada peta, tanda hubung (-) menandai sel IPAS yang datanya tidak tersedia."
    )
    st.markdown(
        "Kartu rata-rata menggunakan nilai yang tersedia dari mapel dalam cakupan pilihan, "
        "dengan bobot yang sama untuk setiap rapor. "
        f"Grafik per semester, histogram, diagram pencar, dan perbandingan kurikulum memakai rapor "
        f"dengan nilai lengkap pada {basis_rerata}. "
        "Perubahan antarperiode menggambarkan kelompok rapor yang tersedia."
    )
    st.markdown(
        f"Pada diagram pencar, setiap titik mewakili satu rapor dengan nilai lengkap pada {basis_rerata}. "
        "Sumbu mendatar menunjukkan rata-rata. Sumbu tegak menunjukkan selisih antara nilai tertinggi "
        "dan terendah untuk mapel dalam perhitungan. Warna menunjukkan tingkat kelas."
    )
