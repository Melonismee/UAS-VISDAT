import altair as alt


def sumbu_semester(data, kolom):
    return alt.X(
        f"{kolom}:N", title=None, sort=data[kolom].tolist(),
        axis=alt.Axis(
            labelAngle=0,
            labelExpr="[replace(split(datum.label, '  ')[0], 'Smt ', 'S'), substring(split(datum.label, '  ')[1], 2)]",
            labelFontSize=10, labelLineHeight=12, labelPadding=8, labelSeparation=1,
            labelFlush=False, labelOverlap="greedy",
        ),
    )


def boxplot_kurikulum(data, judul_sumbu="Rata-rata tujuh mapel inti per rapor"):
    batas = min(60, int(data["Minimum"].min() // 5) * 5)
    skala = alt.Scale(domain=[batas, 100], nice=False)
    dasar = alt.Chart(data).encode(
        x=sumbu_semester(data, "Baris"),
        tooltip=[
            alt.Tooltip("TahunAjaran:O", title="Tahun ajaran"),
            alt.Tooltip("Semester:N", title="Semester"),
            alt.Tooltip("Kurikulum:N", title="Kurikulum"),
            alt.Tooltip("Minimum:Q", title="Nilai terendah", format=".2f"),
            alt.Tooltip("Q1:Q", title="Kuartil bawah", format=".2f"),
            alt.Tooltip("Mean:Q", title="Rata-rata (mean)", format=".2f"),
            alt.Tooltip("Median:Q", title="Median", format=".2f"),
            alt.Tooltip("Q3:Q", title="Kuartil atas", format=".2f"),
            alt.Tooltip("Maksimum:Q", title="Nilai tertinggi", format=".2f"),
            alt.Tooltip("Jumlah:Q", title="Rapor dengan nilai lengkap"),
        ],
    )
    garis = dasar.mark_rule(color="#A6A0BB", strokeWidth=1.5).encode(
        y=alt.Y("Minimum:Q", title=judul_sumbu, scale=skala),
        y2=alt.Y2("Maksimum:Q"),
    )
    kurikulum = ["K13", "Merdeka"]
    lebar_kotak = min(44, 264 / len(data))
    badan = dasar.mark_bar(size=lebar_kotak, cornerRadius=3, strokeWidth=1.6).encode(
        y=alt.Y("Q1:Q", title=judul_sumbu, scale=skala),
        y2=alt.Y2("Q3:Q"),
        fill=alt.Fill(
            "Kurikulum:N", scale=alt.Scale(domain=kurikulum, range=["#513B79", "#245A56"]),
            legend=alt.Legend(
                title=None, orient="top", direction="horizontal", offset=6,
                symbolType="square", symbolSize=90, symbolStrokeColor="#eae4f966", symbolStrokeWidth=1,
            ),
        ),
        stroke=alt.Stroke(
            "Kurikulum:N", scale=alt.Scale(domain=kurikulum, range=["#B49AF8", "#61D5C0"]),
            legend=None,
        ),
    )
    median = dasar.mark_tick(orient="horizontal", color="#F2EAF8", size=lebar_kotak, thickness=2).encode(
        y=alt.Y("Median:Q", title=judul_sumbu, scale=skala),
    )
    mean = dasar.mark_point(
        shape="diamond", filled=True, size=76, color="#F5C475", opacity=1,
        stroke="#292332", strokeWidth=1,
    ).encode(
        y=alt.Y("Mean:Q", title=judul_sumbu, scale=skala),
    )
    return (garis + badan + median + mean).properties(height=270)


def tren_nilai_semester(data):
    dasar = alt.Chart(data).encode(
        x=sumbu_semester(data, "Periode"),
        y=alt.Y(
            "Rerata:Q", title="Rata-rata", scale=alt.Scale(zero=False),
            axis=alt.Axis(tickMinStep=1),
        ),
    )
    garis = dasar.mark_line(color="#B3A0F5", point=True, strokeWidth=2.5)
    area_hover = dasar.mark_circle(fill="transparent", size=784).encode(
        tooltip=[
            alt.Tooltip("TahunAjaran:O", title="Tahun ajaran"),
            alt.Tooltip("Semester:N", title="Semester"),
            alt.Tooltip("Rerata:Q", title="Rata-rata", format=".2f"),
            alt.Tooltip("Jumlah:Q", title="Rapor dengan nilai lengkap"),
        ],
    )
    return (garis + area_hover).properties(height=270)


def peringkat_mapel(data):
    return (
        alt.Chart(data)
        .mark_bar(color="#B3A0F5", cornerRadiusEnd=3)
        .encode(
            x=alt.X("Rerata:Q", title="Rata-rata", scale=alt.Scale(domain=[0, 100]), stack=None),
            y=alt.Y("Nama:N", title=None, sort="-x", axis=alt.Axis(labelLimit=115, labelOverlap=False)),
            tooltip=[
                alt.Tooltip("Nama:N", title="Mata pelajaran"),
                alt.Tooltip("Rerata:Q", title="Rata-rata", format=".2f"),
                alt.Tooltip("Jumlah:Q", title="Jumlah nilai"),
            ],
        )
        .properties(height=240)
    )


def sebaran_rapor(data):
    return (
        alt.Chart(data)
        .mark_bar(color="#9BAECF", cornerRadiusEnd=3)
        .encode(
            x=alt.X("Nilai:Q", bin=alt.Bin(maxbins=13), title="Rata-rata per rapor"),
            y=alt.Y("count():Q", title="Catatan rapor"),
            tooltip=[
                alt.Tooltip("Nilai:Q", bin=alt.Bin(maxbins=13), title="Rentang nilai"),
                alt.Tooltip("count():Q", title="Catatan rapor"),
            ],
        )
        .properties(height=240)
    )


def scatter_seluruh_rapor(data, judul_sumbu="Rata-rata tujuh mapel inti"):
    batas = min(55, float(data["Rerata"].min()))
    palet = {
        "1": "#B5A0F0", "2": "#83BADB", "3": "#ACCA81", "4": "#F2C47D",
        "5": "#E69BA8", "6": "#77C6B9", "Belum tercatat": "#B8B8C4",
    }
    tingkat_tersedia = set(data["Tingkat"])
    kelas = [tingkat for tingkat in palet if tingkat in tingkat_tersedia]
    return (
        alt.Chart(data)
        .mark_circle(size=35, opacity=0.55)
        .encode(
            x=alt.X(
                "Rerata:Q", title=judul_sumbu,
                scale=alt.Scale(domain=[batas, 100]),
            ),
            y=alt.Y("Rentang:Q", title="Rentang nilai (poin)", scale=alt.Scale(zero=True)),
            color=alt.Color(
                "Tingkat:N", title="Kelas",
                scale=alt.Scale(domain=kelas, range=[palet[tingkat] for tingkat in kelas]),
                legend=alt.Legend(orient="top", columns=3),
            ),
            tooltip=[
                alt.Tooltip("Tahun:N", title="Tahun ajaran"),
                alt.Tooltip("Semester:N", title="Semester"),
                alt.Tooltip("Tingkat:N", title="Kelas"),
                alt.Tooltip("Rerata:Q", title="Rata-rata", format=".1f"),
                alt.Tooltip("Rentang:Q", title="Selisih nilai tertinggi dan terendah", format=".1f"),
            ],
        )
        .properties(height=260)
    )


def komposisi_mapel(data, rentang, urutan_mapel):
    jarak_baris = max(19, min(24, 240 // max(1, len(urutan_mapel))))
    return (
        alt.Chart(data)
        .mark_bar(size=13)
        .encode(
            x=alt.X(
                "Proporsi:Q", title="Persentase nilai", stack="zero",
                scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(
                    format=".0%", values=[0, 0.25, 0.5, 0.75, 1],
                    labelPadding=7, titlePadding=10, domain=False, ticks=False,
                ),
            ),
            y=alt.Y(
                "Nama:N", title=None, sort=urutan_mapel,
                axis=alt.Axis(
                    labelLimit=125, labelOverlap=False, labelPadding=9,
                    labelBaseline="middle", domain=False, ticks=False,
                ),
            ),
            color=alt.Color(
                "Rentang:N", title="Rentang nilai",
                scale=alt.Scale(domain=rentang, range=["#7761A9", "#B5A0F0", "#9CBCD4", "#C8DB9A"]),
                legend=alt.Legend(
                    orient="top", direction="horizontal", columns=len(rentang),
                    titleOrient="left", titlePadding=10, columnPadding=10, offset=12,
                ),
            ),
            order=alt.Order("Urutan:Q", sort="ascending"),
            tooltip=[
                alt.Tooltip("Nama:N", title="Mata pelajaran"),
                alt.Tooltip("Rentang:N", title="Rentang nilai"),
                alt.Tooltip("Jumlah:Q", title="Jumlah nilai pada rentang ini"),
                alt.Tooltip("Total:Q", title="Total nilai mapel"),
                alt.Tooltip("Proporsi:Q", title="Persentase", format=".1%"),
            ],
        )
        .properties(height=alt.Step(jarak_baris))
    )


def legenda_peta_nilai(data, sorot, tinggi, batas, palet):
    skala_y = alt.Scale(domain=[batas[0], batas[-1]], range=[tinggi - 5, 5], nice=False)
    judul = "Rata-rata nilai" if tinggi >= 100 else "Nilai"
    sumbu = alt.Axis(
        orient="right", values=[batas[0], 80, batas[-1]], format=".0f", grid=False,
        domain=False, ticks=False, labelPadding=4, titlePadding=5,
    )
    gradasi = alt.Gradient(
        gradient="linear", x1=0, x2=0, y1=1, y2=0,
        stops=[
            alt.GradientStop(offset=(nilai - batas[0]) / (batas[-1] - batas[0]), color=warna)
            for nilai, warna in zip(batas, palet)
        ],
    )
    jalur = alt.Chart(alt.Data(values=[{"Awal": batas[0], "Akhir": batas[-1]}])).mark_rect(
        color=gradasi, cornerRadius=4, x=29, x2=39,
    ).encode(
        y=alt.Y("Awal:Q", title=judul, scale=skala_y, axis=sumbu),
        y2="Akhir:Q",
    )
    aktif = alt.Chart(data).transform_filter(sorot).transform_filter("isValid(datum.Rerata)").encode(
        y=alt.Y("Rerata:Q", title=judul, scale=skala_y, axis=sumbu),
    )
    penanda = aktif.mark_point(
        x=34, size=53, filled=True, color="#21172F", stroke="#F4EEFF", strokeWidth=2, opacity=1,
    )
    angka = aktif.transform_calculate(
        NilaiAktif="replace(format(datum.Rerata, '.1f'), '.', ',')",
    ).mark_text(x=24, align="right", fontSize=11, fontWeight=600, color="#F4EEFF").encode(text="NilaiAktif:N")
    return (jalur + penanda + angka).properties(width=39, height=tinggi)


def peta_nilai_kelas(data, tingkat, mapel):
    tinggi_sel = 50
    lebar_sel = min(50, 435 // len(mapel))
    ada_nilai = "isValid(datum.Rerata)"
    skala_kategori = alt.Scale(paddingInner=0, paddingOuter=0)
    dasar = alt.Chart(data).transform_calculate(
        Angka=f"{ada_nilai} ? replace(format(datum.Rerata, '.1f'), '.', ',') : '-'",
        NilaiTooltip=f"{ada_nilai} ? replace(format(datum.Rerata, '.2f'), '.', ',') : 'Tidak ada nilai'",
    ).encode(
        x=alt.X(
            "Mapel:N", sort=mapel, title="Mata pelajaran", scale=skala_kategori,
            axis=alt.Axis(
                labelAngle=0, labelAlign="center", labelFlush=False, labelPadding=8,
                labelExpr="datum.label === 'B.Inggris' ? 'B. Ing' : datum.label",
                labelOverlap=False, labelLimit=lebar_sel - 1, titlePadding=8, domain=False, ticks=False,
            ),
        ),
        y=alt.Y(
            "Tingkat:N", sort=tingkat, title=None, scale=skala_kategori,
            axis=alt.Axis(labelExpr="'Kelas ' + datum.label", labelPadding=10,
                          domain=False, ticks=False),
        ),
        tooltip=[
            alt.Tooltip("Tingkat:N", title="Kelas"),
            alt.Tooltip("Mapel:N", title="Mata pelajaran"),
            alt.Tooltip("NilaiTooltip:N", title="Rata-rata"),
            alt.Tooltip("Jumlah:Q", title="Jumlah nilai"),
        ],
    )
    batas = [min(60, float(data["Rerata"].min())), 72, 82, 91, 100]
    palet = ["#2F2247", "#513878", "#7656AB", "#B49AF0", "#E9E1FF"]
    skala_nilai = alt.Color("Rerata:Q", scale=alt.Scale(domain=batas, range=palet), legend=None)
    warna = dasar.transform_filter(ada_nilai).mark_rect().encode(color=skala_nilai)
    sel_kosong = dasar.transform_filter(f"!{ada_nilai}").mark_rect(color="#21172F")
    label = dasar.mark_text(fontSize=13, fontWeight=500).encode(
        text="Angka:N",
        color=alt.condition(f"!{ada_nilai} || datum.Rerata < 84.2", alt.value("#FFFFFF"), alt.value("#05030B")),
    )
    sorot = alt.selection_point(
        name="sel_peta_aktif", fields=["Tingkat", "Mapel"],
        on="mouseover", clear="mouseout", empty=False, toggle=False,
    )
    interaksi = dasar.mark_rect(fill="transparent").properties(name="sel_peta_hover").add_params(sorot)
    peta = (warna + sel_kosong + label + interaksi).properties(
        width=alt.Step(lebar_sel), height=alt.Step(tinggi_sel),
    )
    legenda = legenda_peta_nilai(data, sorot, tinggi_sel * len(tingkat), batas, palet)
    return alt.hconcat(peta, legenda, spacing=8).resolve_scale(y="independent").configure_view(stroke=None)
