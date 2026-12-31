"""Memuat dan menyaring data APBD."""
from pathlib import Path

import pandas as pd
import streamlit as st

CSV = Path(__file__).parent.parent / "data" / "apbd.csv"
SUMBER = "https://djpk.kemenkeu.go.id/portal/data/apbd"
SUMBER_TRANSFER = "https://djpk.kemenkeu.go.id/portal/data/tkdd"
BATAS = 30  # Pasal 146 UU 1/2022
SETARA = 0.10


@st.cache_data(show_spinner="Memuat data…")
def _baca(waktu_ubah):
    """waktu_ubah hanya menjadi kunci cache, supaya cache berganti saat berkasnya diperbarui."""
    df = pd.read_csv(CSV)
    df = df[df["daerah"].str.match(r"(Kab\.|Kota) ")]
    df = df.rename(columns=lambda kolom: kolom.replace("_anggaran", ""))
    df = df[df["belanja"].gt(0) & df["pegawai"].gt(0)].copy()
    # Batas di Pasal 146 dihitung di luar tunjangan guru yang disalurkan lewat transfer pusat
    df["pegawai"] -= df["tunjangan_guru"]
    df["porsi"] = 100 * df["pegawai"] / df["belanja"]
    df["mandiri"] = 100 * df["pad"] / df["pendapatan"]
    # Provinsi mengikuti tahun terbaru, supaya daerah di provinsi pemekaran punya satu riwayat
    terbaru = df.sort_values("tahun").drop_duplicates("daerah", keep="last")
    df["provinsi"] = df["daerah"].map(terbaru.set_index("daerah")["provinsi"])
    return df


def muat_apbd():
    return _baca(CSV.stat().st_mtime)


def daftar_tahun(df):
    return sorted(df["tahun"].unique().tolist())


def provinsi_tiap_daerah(df):
    return df.drop_duplicates("daerah").set_index("daerah")["provinsi"].sort_index()


def daerah_tertinggi(df, tahun, provinsi):
    pilihan = df[(df["tahun"] == tahun) & (df["provinsi"] == provinsi)]
    if pilihan.empty:
        semua = provinsi_tiap_daerah(df)
        return semua.index[semua == provinsi][0]
    return pilihan.loc[pilihan["porsi"].idxmax(), "daerah"]


def daerah_seukuran(setahun, baris):
    """Daerah lain yang total belanjanya mirip, dan semua daerah lain dari yang belanjanya paling dekat."""
    lain = setahun[setahun["daerah"] != baris["daerah"]]
    mirip = lain[lain["belanja"].between(baris["belanja"] * (1 - SETARA), baris["belanja"] * (1 + SETARA))]
    terdekat = lain.loc[(lain["belanja"] - baris["belanja"]).abs().sort_values().index]
    return mirip, terdekat


def naik_dua_kali(df, provinsi, tahun):
    """Porsi per daerah untuk tiga tahun, hanya yang naik dua kali berturut-turut, beserta jumlah seluruh daerahnya."""
    awal, tengah, akhir = tahun
    tabel = df[df["provinsi"] == provinsi].pivot(index="daerah", columns="tahun", values="porsi").reindex(columns=tahun)
    naik = tabel[(tabel[awal] < tabel[tengah]) & (tabel[tengah] < tabel[akhir])].copy()
    # Dari angka yang tampil, supaya cocok saat dihitung pembaca
    naik["naik"] = naik[akhir].round(1) - naik[awal].round(1)
    return naik.sort_values("naik", ascending=False), len(tabel)
