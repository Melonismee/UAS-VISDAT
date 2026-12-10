def angka(nilai, desimal=1):
    return f"{nilai:,.{desimal}f}".translate(str.maketrans(",.", ".,"))


def periode(baris):
    return f"semester {baris.Semester} {baris.TahunAjaran}"


def mean_median(tren, inti):
    if tren.empty:
        return None
    merdeka_smt2 = tren.loc[tren["Kurikulum"].eq("Merdeka") & tren["Semester"].eq("2")]
    pembanding = merdeka_smt2 if not merdeka_smt2.empty else tren
    fokus = pembanding.loc[pembanding["Minimum"].idxmin()]
    temuan = (
        f"Ujung bawah garis pada {periode(fokus)} ({fokus.Kurikulum}) mencapai "
        f"{angka(fokus.Minimum, 2)}."
    )
    if len(merdeka_smt2) > 1:
        lain = merdeka_smt2.drop(fokus.name).nsmallest(1, "Minimum").iloc[0]
        temuan += f" Pada {periode(lain)} ({lain.Kurikulum}), ujung bawah juga mencapai {angka(lain.Minimum, 2)}."

    rapor = inti.loc[
        inti["TahunAjaran"].eq(fokus.TahunAjaran)
        & inti["Semester"].eq(fokus.Semester)
        & inti["Kurikulum"].eq(fokus.Kurikulum)
    ]
    rendah = rapor.loc[rapor["Nilai"].lt(80)]
    per_tingkat = rendah["Tingkat"].value_counts()
    alasan = f"Angka itu merupakan nilai minimum dari {angka(len(rapor), 0)} rapor pada semester tersebut."
    tindakan = "Periksa nilai terendah dan lihat apakah nilai serupa muncul di kelas atau semester lain."
    if not per_tingkat.empty:
        tingkat = per_tingkat.idxmax()
        alasan = (
            f"Kelas {tingkat} menyumbang {angka(per_tingkat.iloc[0], 0)} dari {angka(len(rendah), 0)} "
            "rapor dengan rata-rata di bawah 80."
        )
        kelas_minimum = rapor.loc[rapor["Nilai"].eq(fokus.Minimum), "Tingkat"].dropna().unique()
        if len(kelas_minimum) == 1:
            alasan = f"Nilai minimum tercatat di kelas {kelas_minimum[0]}. {alasan}"
        tindakan = f"Mulai dari kelas {tingkat} untuk mencari mapel yang berulang kali mendapat nilai rendah."
    return (
        temuan,
        alasan,
        f"Nilai minimum terpaut {angka(fokus.Median - fokus.Minimum, 2)} poin dari median {angka(fokus.Median, 2)}, "
        "sehingga ujung bawah perlu dibaca bersama nilai tengahnya.",
        tindakan,
    )


def tren_semester(tren, inti, basis="tujuh mapel inti"):
    if tren.empty:
        return None
    tren = tren.sort_values(["TahunAjaran", "Semester"]).reset_index(drop=True)
    if len(tren) == 1:
        fokus = tren.iloc[0]
        return (
            f"Rata-rata pada {periode(fokus)} adalah {angka(fokus.Rerata, 2)}.",
            f"Pilihan ini berisi {angka(fokus.Jumlah, 0)} rapor dari satu semester.",
            "Satu semester memberi gambaran nilai pada saat itu.",
            "Pilih periode lain di filter untuk melihat perubahan.",
        )

    tujuan = tren["TahunAjaran"].eq("2024/2025") & tren["Semester"].eq("1")
    acuan = tren["TahunAjaran"].shift().eq("2023/2024") & tren["Semester"].shift().eq("2")
    transisi = tren.index[tujuan & acuan]
    akhir = transisi[0] if len(transisi) else tren["Rerata"].diff().abs().idxmax()
    awal, akhir = tren.iloc[akhir - 1], tren.iloc[akhir]
    selisih = akhir.Rerata - awal.Rerata
    arah = "naik" if selisih > 0 else "turun"
    temuan = (
        f"Rata-rata {arah} {angka(abs(selisih), 2)} poin, dari {angka(awal.Rerata, 2)} pada "
        f"{periode(awal)} menjadi {angka(akhir.Rerata, 2)} pada {periode(akhir)}."
    )
    if round(selisih, 2) == 0:
        temuan = f"Rata-rata pada {periode(awal)} dan {periode(akhir)} tetap sekitar {angka(akhir.Rerata, 2)}."

    kelompok = (
        inti.groupby(["TahunAjaran", "Semester", "Tingkat"])["Nilai"]
        .agg(Rerata="mean", Jumlah="size")
    )
    kelas_awal = kelompok.loc[(awal.TahunAjaran, awal.Semester)] if (awal.TahunAjaran, awal.Semester) in kelompok.index else None
    kelas_akhir = kelompok.loc[(akhir.TahunAjaran, akhir.Semester)] if (akhir.TahunAjaran, akhir.Semester) in kelompok.index else None
    bersama = kelas_awal.join(kelas_akhir, how="inner", lsuffix="_awal", rsuffix="_akhir") if (
        kelas_awal is not None and kelas_akhir is not None
    ) else None
    alasan = f"Kedua periode mencakup {angka(awal.Jumlah, 0)} dan {angka(akhir.Jumlah, 0)} rapor."
    if bersama is None or bersama.empty:
        return (
            temuan, alasan,
            "Perbandingan ini menggambarkan dua kelompok rapor. Tingkat kelas yang sama perlu tersedia untuk melihat perubahan di dalam satu tingkat.",
            "Perluas filter, lalu bandingkan semester yang sama untuk tiap tingkat kelas.",
        )

    tingkat = bersama["Jumlah_awal"].idxmax()
    fokus = bersama.loc[tingkat]
    porsi_awal = 100 * fokus.Jumlah_awal / awal.Jumlah
    porsi_akhir = 100 * fokus.Jumlah_akhir / akhir.Jumlah
    if round(porsi_awal, 1) != round(porsi_akhir, 1):
        alasan = (
            f"Porsi rapor kelas {tingkat} berubah dari {angka(porsi_awal)}% menjadi {angka(porsi_akhir)}%, "
            "sehingga kontribusi kelas tersebut terhadap rata-rata gabungan ikut berubah."
        )
    return (
        temuan, alasan,
        f"Di kelas {tingkat}, yang tercatat di kedua periode, rata-ratanya berubah dari {angka(fokus.Rerata_awal, 2)} "
        f"menjadi {angka(fokus.Rerata_akhir, 2)}.",
        f"Bandingkan hasil penilaian {basis} di kelas {tingkat} dan cek mapel yang paling banyak berubah.",
    )


def peringkat_mapel(ranking, lingkup, nama_mapel):
    lokal = "PLH" if "PLH" in lingkup.columns else "Mulok"
    inggris = "B.Inggris"
    if {lokal, inggris}.issubset(ranking["Mapel"]):
        pasangan = lingkup.dropna(subset=[lokal, inggris])
        if not pasangan.empty:
            beda = pasangan[lokal] - pasangan[inggris]
            nama_lokal = nama_mapel.get(lokal, lokal)
            rerata = pasangan[[lokal, inggris]].mean()
            unggul, rendah = rerata.sort_values(ascending=False).index
            lebih_tinggi = pasangan[unggul].gt(pasangan[rendah]).sum()
            beda_tingkat = beda.groupby(pasangan["Tingkat"]).mean()
            alasan = "Kedua mapel dapat memiliki bentuk soal dan cara penilaian yang berbeda."
            if len(beda_tingkat) > 1:
                kelas = beda_tingkat.abs().idxmax()
                alasan = f"Selisih terbesar ada di kelas {kelas}, yaitu {angka(abs(beda_tingkat[kelas]), 2)} poin."
            return (
                f"Pada {angka(len(pasangan), 0)} rapor yang memuat keduanya, {nama_lokal} rata-rata "
                f"{angka(rerata[lokal], 2)} dan Bahasa Inggris {angka(rerata[inggris], 2)}, terpaut {angka(abs(beda.mean()), 2)} poin.",
                alasan,
                f"Nilai {nama_mapel.get(unggul, unggul)} lebih tinggi pada {angka(lebih_tinggi, 0)} rapor "
                f"({angka(100 * lebih_tinggi / len(pasangan))}%), yang menunjukkan seberapa sering selisih itu muncul.",
                f"Lihat kelas dengan selisih terbesar, lalu bandingkan tugas dan cara penilaian {nama_mapel.get(rendah, rendah)}.",
            )
    atas, bawah = ranking.iloc[0], ranking.iloc[-1]
    if len(ranking) == 1:
        return (
            f"{atas.Nama} mencatat rata-rata {angka(atas.Rerata, 2)} dari {angka(atas.Jumlah, 0)} nilai.",
            "Filter saat ini memakai satu mata pelajaran.",
            "Rata-rata merangkum nilai mapel itu di semua kelas yang sedang ditampilkan.",
            "Lihat peta per tingkat untuk mengetahui kelas mana yang perlu diperiksa lebih dulu.",
        )
    return (
        f"Selisih rata-rata {atas.Nama} ({angka(atas.Rerata, 2)}) dan {bawah.Nama} ({angka(bawah.Rerata, 2)}) "
        f"mencapai {angka(atas.Rerata - bawah.Rerata, 2)} poin.",
        f"Jumlah nilai yang tersedia masing-masing {angka(atas.Jumlah, 0)} dan {angka(bawah.Jumlah, 0)}.",
        "Perbedaan jumlah dan kelompok rapor yang tercakup bisa memengaruhi perbandingan.",
        "Bandingkan kedua mapel pada rapor yang sama, di tingkat dan semester yang sama.",
    )


def sebaran(inti):
    if inti.empty:
        return None
    tengah = inti["Nilai"].between(85, 95, inclusive="left").sum()
    rendah = inti.loc[inti["Nilai"].lt(80)]
    temuan = f"Ada {angka(tengah, 0)} rapor ({angka(100 * tengah / len(inti))}%) dengan rata-rata 85 sampai di bawah 95."
    if rendah.empty:
        return (
            temuan, "Semua rapor pada pilihan ini memiliki rata-rata 80 atau lebih.",
            "Di cakupan ini, sebaran mulai dari rata-rata 80 ke atas.",
            "Lihat bagian terbawah grafik untuk menentukan nilai yang perlu ditinjau.",
        )
    utama = rendah["Tingkat"].value_counts().head(2).sort_index()
    if utama.empty:
        return (
            temuan, f"Ada {angka(len(rendah), 0)} rapor di bawah 80 yang tingkat kelasnya belum tercatat.",
            "Kelompok ini masih terlihat dalam sebaran nilai.",
            "Periksa data tingkat kelas sebelum menelusuri mapel yang nilainya rendah.",
        )
    kelas = " dan ".join(utama.index)
    porsi_rendah = 100 * utama.sum() / len(rendah)
    porsi_total = 100 * inti["Tingkat"].isin(utama.index).mean()
    return (
        temuan,
        f"Dari {angka(len(rendah), 0)} rapor dengan rata-rata di bawah 80, {angka(utama.sum(), 0)} rapor "
        f"({angka(porsi_rendah)}%) berasal dari kelas {kelas}.",
        f"Sebagai pembanding, porsi kelas tersebut dalam seluruh rapor adalah {angka(porsi_total)}%.",
        f"Karena itu, pemeriksaan mapel dengan nilai rendah bisa dimulai dari kelas {kelas}.",
    )


def peta_tingkat(peta, lingkup, nama_mapel):
    valid = peta.dropna(subset=["Rerata"])
    if valid.empty:
        return None
    rendah = valid.loc[valid["Rerata"].idxmin()]
    nama = nama_mapel.get(rendah.Mapel, rendah.Mapel)
    temuan = f"{nama} kelas {rendah.Tingkat} memiliki rata-rata {angka(rendah.Rerata, 2)}, terendah pada peta ini."
    nilai_kelas = lingkup.loc[lingkup["Tingkat"].eq(rendah.Tingkat)].dropna(subset=[rendah.Mapel])
    per_tahun = nilai_kelas.groupby("Tahun")[rendah.Mapel].mean()
    alasan = f"Sel tersebut dihitung dari {angka(rendah.Jumlah, 0)} nilai yang tercatat."
    makna = "Warna sel menunjukkan rata-rata dari nilai yang tersedia pada tingkat itu."
    tindakan = "Bandingkan tingkat dan semester dengan data yang cukup sebelum menilai perbedaan."
    if len(per_tahun) > 1:
        tahun = per_tahun.idxmin()
        per_semester = nilai_kelas.groupby(["Tahun", "Semester"])[rendah.Mapel].mean()
        hasil = " dan ".join(f"{angka(nilai, 2)} pada semester {semester}" for semester, nilai in per_semester.loc[tahun].items())
        alasan = f"Skor terendah per tahun tercatat pada {tahun.replace('-', '/')}, yaitu {hasil}."
        sesudah = per_semester.loc[per_semester.index.get_level_values("Tahun") > tahun]
        if not sesudah.empty:
            tahun_akhir, semester_akhir = sesudah.index[-1]
            nilai_akhir = sesudah.iloc[-1]
            if nilai_akhir > per_tahun[tahun]:
                makna = (
                    f"Rata-ratanya naik menjadi {angka(nilai_akhir, 2)} pada semester {semester_akhir} "
                    f"{tahun_akhir.replace('-', '/')}, sehingga rata-rata gabungan menutupi kenaikan pada semester tersebut."
                )
        tindakan = f"Bandingkan materi dan hasil penilaian {nama} kelas {rendah.Tingkat} antarsemester."

    kosong_ipas = peta.loc[peta["Mapel"].eq("IPAS") & peta["Rerata"].isna(), "Tingkat"].tolist()
    if kosong_ipas:
        kelas = " dan ".join(kosong_ipas) if len(kosong_ipas) <= 2 else ", ".join(kosong_ipas)
        makna += f" Sel IPAS kelas {kelas} kosong karena sumber ini tidak memuat nilai IPAS untuk kelas tersebut."
        tindakan += " Cek cakupan data IPAS sebelum membandingkan antarkelas."
    return temuan, alasan, makna, tindakan


def komposisi(nilai_tinggi, distribusi, lingkup):
    proporsi = nilai_tinggi.set_index("Mapel")["Proporsi"]
    pasangan = lingkup[["PPKn", "PJOK"]].dropna()
    if {"PPKn", "PJOK"}.issubset(proporsi.index) and not pasangan.empty:
        ppkn, pjok = proporsi[["PPKn", "PJOK"]]
        selisih = (ppkn - pjok) * 100
        tinggi = pasangan.ge(90)
        ppkn_saja = (tinggi["PPKn"] & ~tinggi["PJOK"]).sum()
        pjok_saja = (~tinggi["PPKn"] & tinggi["PJOK"]).sum()
        fokus = "PJOK" if selisih >= 0 else "PPKn"
        kelompok = distribusi.loc[distribusi["Mapel"].eq(fokus)]
        interval = kelompok.loc[kelompok["Proporsi"].idxmax(), "Urutan"]
        rentang = ["di bawah 80", "80 sampai di bawah 85", "85 sampai di bawah 90", "90 ke atas"][interval]
        return (
            f"Nilai 90 ke atas mencakup {angka(ppkn * 100)}% nilai PPKn dan {angka(pjok * 100)}% nilai PJOK. "
            f"Jarak kedua mapel mencapai {angka(abs(selisih))} poin persentase.",
            f"Pada {angka(ppkn_saja, 0)} rapor, PPKn mencapai 90 ke atas dan PJOK berada di bawah 90. "
            f"Pola sebaliknya muncul pada {angka(pjok_saja, 0)} rapor.",
            f"Karena nilai {fokus} paling sering berada pada rentang {rentang}, kelompok itu memberi titik awal untuk menelusuri kesenjangan.",
            f"Cek komponen penilaian {fokus} pada kelompok tersebut untuk mengetahui bagian yang perlu diperkuat.",
        )
    atas, bawah = nilai_tinggi.iloc[0], nilai_tinggi.iloc[-1]
    temuan = f"Pada {atas.Nama}, {angka(100 * atas.Proporsi)}% nilai mencapai 90 ke atas."
    if len(nilai_tinggi) > 1:
        temuan += f" Pada {bawah.Nama}, porsinya {angka(100 * bawah.Proporsi)}%."
    return (
        temuan,
        f"Persentase {atas.Nama} dihitung dari {angka(atas.Total, 0)} nilai yang tercatat.",
        "Porsi nilai tinggi membantu membaca sebaran yang diringkas oleh rata-rata.",
        "Cek juga bagian nilai di bawah 80 untuk menemukan kelompok yang perlu diperiksa.",
    )


def rentang_rapor(titik, nilai_inti, nama_mapel):
    tengah = titik.loc[titik["Rerata"].between(85, 90, inclusive="left")]
    lebar = tengah.loc[tengah["Rentang"].ge(20)]
    if not tengah.empty:
        temuan = (
            f"Dari {angka(len(tengah), 0)} rapor dengan rata-rata 85 sampai di bawah 90, "
            f"{angka(len(lebar), 0)} punya jarak minimal 20 poin antara nilai tertinggi dan terendah."
        )
        alasan = "Nilai tinggi pada satu mapel dapat mengimbangi nilai rendah pada mapel lain."
        tindakan = "Buka sebaran per mapel untuk melihat bagian yang paling berbeda di tiap kelompok kelas."
        if not lebar.empty:
            nilai = nilai_inti.loc[lebar.index]
            terendah = nilai.eq(nilai.min(axis=1), axis=0).sum()
            mapel = terendah.idxmax()
            nama = nama_mapel.get(mapel, mapel)
            alasan = f"{nama} termasuk mapel dengan nilai terendah pada {angka(terendah[mapel], 0)} dari {angka(len(lebar), 0)} rapor itu."
            tindakan = f"Cek apakah nilai rendah pada {nama} berulang di kelas atau semester tertentu."
        return temuan, alasan, "Rapor dengan rata-rata yang mirip bisa punya kekuatan dan kesulitan pada mapel yang berbeda.", tindakan
    return (
        f"Nilai tengah jarak antara nilai tertinggi dan terendah adalah {angka(titik['Rentang'].median(), 2)} poin.",
        "Jarak ini dihitung dari dua nilai terjauh dalam satu rapor.",
        "Semakin jauh jaraknya, semakin berbeda capaian antarmapel pada rapor tersebut.",
        "Cek mapel dengan nilai terendah pada kelompok rapor yang jaraknya paling lebar.",
    )
