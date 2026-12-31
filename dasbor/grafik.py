"""Grafik Plotly. Fungsi pembuat grafik hanya mengembalikan figur; tampilkan() yang menaruhnya di halaman."""
from functools import partial
from textwrap import wrap

import plotly.graph_objects as go
import streamlit as st

from dasbor.angka import fmt
from dasbor.data import BATAS
from dasbor.pilihan import pilih_dari_grafik
from dasbor.tema import AKSEN, EMAS, GARIS, KERTAS, REDUP, TINTA, TOSKA, TOSKA_MUDA

PERTAMA = 10  # daerah yang tampil sebelum daftarnya dibuka semua
TETAP_PEKAT = dict(selected_marker_opacity=1, unselected_marker_opacity=1)


def tampilkan(fig, nama):
    kunci = f"{nama}_{st.session_state.putaran}"
    st.plotly_chart(
        fig, key=kunci, theme=None, selection_mode="points", on_select=partial(pilih_dari_grafik, kunci),
        config={"displayModeBar": False},
    )


def _rapikan(fig, tinggi, kanan=12, bawah=8, atas=8):
    fig.update_layout(
        height=tinggi, margin=dict(l=8, r=kanan, t=atas, b=bawah), showlegend=False, dragmode=False,
        separators=",.", hovermode="closest", plot_bgcolor="white", paper_bgcolor="white", barmode="overlay",
        bargap=0.3, font=dict(color=TINTA, size=15, family="Source Sans, sans-serif"),
        hoverlabel=dict(bgcolor="white", font_color=TINTA),
    )
    fig.update_xaxes(fixedrange=True, zeroline=False)
    fig.update_yaxes(automargin=True, fixedrange=True, zeroline=False)
    return fig


def _tebalkan(label, daerah, terpilih):
    return [f"<b>{teks}</b>" if nama == terpilih else teks for nama, teks in zip(daerah, label)]


def peringkat(tabel, nilai, tulisan, terpilih, batas=None):
    """Batang mendatar yang dapat diklik. Jalur pucat di belakangnya membuat seluruh baris bisa diklik."""
    daerah = tabel["daerah"].tolist()
    label = [f"{urutan + 1}. {nama}" for urutan, nama in tabel["daerah"].items()]
    banyak, terpanjang = len(daerah), max(nilai) * 1.04
    posisi = list(range(banyak))

    # Nama panjang dipecah dua baris dan dikecilkan supaya tidak terpotong di ponsel
    ada_panjang = any(len(teks) > 20 for teks in label)
    label = [f"<span style='font-size:12px'>{'<br>'.join(wrap(t, 20))}</span>" if len(t) > 20 else t for t in label]
    tinggi_baris = min(56, max(300 / banyak, 31 if ada_panjang else 27))
    batas_di_atas = banyak > PERTAMA + 1  # daftar panjang digulir, jadi tulisan batas harus terlihat dari awal

    fig = go.Figure()
    isian = [AKSEN if nama == terpilih else TOSKA_MUDA for nama in daerah]
    for panjang, warna, tepi in (([terpanjang] * banyak, KERTAS, 0), (nilai, isian, 1)):
        fig.add_bar(
            x=panjang, y=posisi, orientation="h", customdata=daerah, textposition="none",
            marker=dict(
                color=warna, cornerradius=3,
                line=dict(width=tepi, color=[AKSEN if nama == terpilih else TOSKA for nama in daerah]),
            ),
            text=[f"<b>{nama}</b><br>{teks}" for nama, teks in zip(daerah, tulisan)],
            hovertemplate="%{text}<extra></extra>", **TETAP_PEKAT,
        )
    for y, teks in enumerate(_tebalkan(tulisan, daerah, terpilih)):
        fig.add_annotation(x=1, xref="paper", xanchor="left", xshift=6, y=y, showarrow=False, text=teks)
    if batas:
        fig.add_vline(x=batas, line=dict(color=TINTA, width=2))
        fig.add_annotation(
            x=batas, y=-0.55 if batas_di_atas else banyak - 0.45, yanchor="bottom" if batas_di_atas else "top",
            showarrow=False, text=f"batas {batas}%", font_color=REDUP,
        )
    fig.update_xaxes(range=[0, terpanjang], visible=False)
    fig.update_yaxes(
        range=[banyak - 0.4, -0.6], showgrid=False, ticks="outside", ticklen=6, tickcolor="white", tickfont_size=14,
        tickvals=posisi, ticktext=_tebalkan(label, daerah, terpilih),
    )
    return _rapikan(
        fig, int(tinggi_baris * banyak) + (40 if batas else 16), kanan=20 + 7 * max(map(len, tulisan)),
        bawah=32 if batas and not batas_di_atas else 8, atas=32 if batas and batas_di_atas else 8,
    )


def garis_naik(tabel, tahun, terpilih):
    """Satu baris per daerah. Garis digambar dari perubahan sejak tahun pertama, supaya kemiringannya sebanding."""
    awal, akhir = tahun[0], tahun[-1]
    daerah = list(tabel.index)
    banyak, naik_terbesar = len(daerah), (tabel[akhir] - tabel[awal]).max()

    fig = go.Figure()
    # Bidang baris membuat seluruh baris bisa diklik; hoverinfo "skip" akan mematikan kliknya
    fig.add_bar(
        x=[2.8] * banyak, base=-0.42, y=list(range(banyak)), orientation="h", width=0.92, customdata=daerah,
        hoverinfo="none", **TETAP_PEKAT,
        marker=dict(color=[AKSEN if n == terpilih else KERTAS for n in daerah], line_width=0, cornerradius=4),
    )
    for i, (nama, baris) in enumerate(tabel.iterrows()):
        warna, warna_tulisan = ("white", "white") if nama == terpilih else (TOSKA, TINTA)
        fig.add_scatter(
            x=[0, 1, 2], y=[i + 0.33 - 0.4 * (baris[t] - baris[awal]) / naik_terbesar for t in tahun],
            mode="lines+markers+text", line=dict(color=warna, width=3), marker=dict(size=9, color=warna),
            customdata=[nama] * 3, text=[f"{fmt(baris[t])}%" for t in tahun], textposition="top center",
            textfont=dict(size=14, color=warna_tulisan), hovertext=[f"<b>{nama}</b>, {t}" for t in tahun],
            hovertemplate="%{hovertext}: %{text}<extra></extra>", **TETAP_PEKAT,
        )
        fig.add_annotation(
            x=1, xref="paper", xanchor="left", xshift=8, y=i, showarrow=False, text=f"<b>+{fmt(baris['naik'])}</b>",
        )

    label = []
    for nama in daerah:
        jenis, sisanya = nama.split(" ", 1)
        label.append("<br>".join([jenis, *wrap(sisanya, 16)]))
    fig.update_xaxes(
        range=[-0.42, 2.38], tickvals=[0, 1, 2], ticktext=[str(t) for t in tahun], showgrid=False,
        tickfont=dict(color=REDUP, size=14),
    )
    fig.update_yaxes(
        range=[banyak - 0.5, -0.5], showgrid=False, tickvals=list(range(banyak)), tickfont_size=14, ticks="outside",
        ticklen=6, tickcolor="white", ticktext=_tebalkan(label, daerah, terpilih),
    )
    return _rapikan(fig, int(min(100, 310 / banyak)) * banyak + 36, kanan=50, bawah=28)


def riwayat(porsi, porsi_provinsi, daerah, provinsi, tahun):
    fig = go.Figure()
    for deret, nama, warna, tebal in (
        (porsi_provinsi, f"Nilai tengah {provinsi}", EMAS, 3),
        (porsi, daerah, AKSEN, 3.5),
    ):
        deret = deret.reindex(tahun)  # tahun tanpa data memutus garis
        fig.add_scatter(
            x=deret.index, y=deret.values, mode="lines+markers", line=dict(color=warna, width=tebal),
            marker=dict(size=9, color=warna), customdata=[daerah] * len(deret),
            text=[f"<b>{nama}</b>, {t}<br>{fmt(nilai)}%" for t, nilai in deret.items()],
            hovertemplate="%{text}<extra></extra>",
        )
    fig.add_hline(y=BATAS, line=dict(color=TINTA, width=1.5, dash="dash"))
    bawah = min(porsi.min(), porsi_provinsi.min(), BATAS)
    atas = max(porsi.max(), porsi_provinsi.max(), BATAS)
    fig.update_xaxes(
        tickvals=tahun, showgrid=False, range=[tahun[0] - 0.25, tahun[-1] + 0.25], tickangle=0, tickfont_size=14,
    )
    fig.update_yaxes(
        range=[bawah - 4, atas + 4], ticksuffix="%", nticks=5, gridcolor=GARIS, tickfont=dict(color=REDUP, size=14),
    )
    return _rapikan(fig, 330, bawah=28)
