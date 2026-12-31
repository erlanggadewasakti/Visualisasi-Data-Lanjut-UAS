"""Warna dan gaya halaman. Warna di sini juga dipakai gaya.css sebagai variabel, misalnya var(--aksen)."""
from pathlib import Path

import streamlit as st
from streamlit.components.v1 import html as sisipkan_html

ASET = Path(__file__).parent / "aset"

TINTA, REDUP, GARIS, KERTAS = "#1a1d1c", "#525a57", "#dfe3df", "#f8f9f7"
TOSKA, TOSKA_MUDA, SOROT, PITA = "#1c8a7e", "#a3d5c9", "#e1f0ec", "#083f39"
ABU, ABU_MUDA = "#8a918e", "#c3c7c4"
AKSEN = "#0d5c54"  # daerah yang dipilih
EMAS = "#c9850f"  # pembandingnya
TERAKOTA, BIRU = "#d4683f", "#5b93c4"  # hanya untuk jenis belanja
WARNA_BELANJA = [AKSEN, TOSKA_MUDA, TERAKOTA, BIRU, GARIS]

VARIABEL_CSS = {
    "tinta": TINTA, "redup": REDUP, "garis": GARIS, "kertas": KERTAS, "toska": TOSKA, "toska-muda": TOSKA_MUDA,
    "sorot": SOROT, "pita": PITA, "abu": ABU, "abu-muda": ABU_MUDA, "aksen": AKSEN,
}


def pasang_gaya():
    st.html("<style>:root{" + "".join(f"--{nama}:{warna};" for nama, warna in VARIABEL_CSS.items()) + "}</style>")
    st.html(ASET / "gaya.css")


def pasang_sentuhan():
    """Plotly menahan touchstart: di ponsel halaman macet saat digulir dari atas grafik dan ketukan pertama hilang."""
    with st.container(key="sentuh"):
        sisipkan_html((ASET / "sentuhan.html").read_text(encoding="utf-8"), height=0)
