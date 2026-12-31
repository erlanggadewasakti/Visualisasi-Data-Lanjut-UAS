"""Belanja pegawai APBD kabupaten/kota. Data: DJPK Kemenkeu."""
import streamlit as st

from dasbor import halaman, kartu, pilihan, tema

st.set_page_config(page_title="Belanja pegawai daerah", page_icon=":material/account_balance:", layout="wide")
tema.pasang_gaya()

pilihan.siapkan()
p = pilihan.pilihan_aktif()

halaman.kepala(p)
halaman.kendali(p)

# Urutan ini berlaku di ponsel. Di layar lebar, gaya.css menyusunnya menjadi dua kolom.
with st.container(key="isi"):
    halaman.judul_kolom(f"Semua daerah di {p.prov}", "judul_prov")
    kartu.peringkat(p)
    halaman.judul_kolom(f"Daerah yang dipilih: {p.kab}", "judul_kab")
    kartu.seukuran(p)
    kartu.rincian_belanja(p)
    kartu.riwayat(p)
    kartu.terus_naik(p)
    kartu.kemandirian(p)

halaman.catatan()
tema.pasang_sentuhan()
