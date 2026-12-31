"""Pilihan pengguna (tahun, provinsi, daerah) yang dipakai bersama oleh kotak pilihan dan klik pada grafik."""
from dataclasses import dataclass

import pandas as pd
import streamlit as st

from dasbor.data import daerah_tertinggi, daftar_tahun, muat_apbd, provinsi_tiap_daerah

PROVINSI_AWAL = "Jawa Timur"  # wilayah kerja pengguna sasaran


@dataclass(frozen=True)
class Pilihan:
    tahun: int
    prov: str
    kab: str
    semua: pd.DataFrame

    @property
    def tahun_lalu(self):
        return self.tahun - 1

    @property
    def setahun(self):
        return self.semua[self.semua["tahun"] == self.tahun]

    @property
    def seprovinsi(self):
        return self.setahun[self.setahun["provinsi"] == self.prov]

    @property
    def baris(self):
        """Data daerah yang dipilih pada tahun itu, atau None jika portal tidak punya datanya."""
        baris = self.setahun[self.setahun["daerah"] == self.kab]
        return None if baris.empty else baris.iloc[0]

    @property
    def riwayat(self):
        return self.semua[self.semua["daerah"] == self.kab].sort_values("tahun").set_index("tahun")


def siapkan():
    if "tahun" in st.session_state:
        return
    st.session_state.tahun = daftar_tahun(muat_apbd())[-1]
    st.session_state.prov = PROVINSI_AWAL
    st.session_state.putaran = 0  # bagian dari kunci grafik, lihat pilih_dari_grafik
    ikuti_provinsi()


def pilihan_aktif():
    s = st.session_state
    return Pilihan(s.tahun, s.prov, s.kab, muat_apbd())


def ikuti_provinsi():
    s = st.session_state
    s.kab = daerah_tertinggi(muat_apbd(), s.tahun, s.prov)


def ikuti_daerah():
    s = st.session_state
    s.prov = provinsi_tiap_daerah(muat_apbd())[s.kab]


def pilih_dari_grafik(kunci):
    """Pilih daerah yang diklik. Kunci grafik diganti supaya pilihan lama tidak menempel."""
    s = st.session_state
    titik = s[kunci].selection.points
    if not titik:
        return
    daerah = titik[0]["customdata"]
    s.kab = daerah[0] if isinstance(daerah, (list, tuple)) else daerah
    s.putaran += 1
    ikuti_daerah()


def kotak_pilihan(label, opsi, nama, setelah=None, bantuan=None):
    """Nilai bawaan ikut pilihan aktif; tanpa itu Streamlit kembali ke opsi pertama saat daftarnya ditutup."""
    s = st.session_state
    kunci = f"pilih_{nama}_{s[nama]}"

    def simpan():
        s[nama] = s[kunci]
        if setelah:
            setelah()

    st.selectbox(label, opsi, index=opsi.index(s[nama]), key=kunci, on_change=simpan, help=bantuan)
