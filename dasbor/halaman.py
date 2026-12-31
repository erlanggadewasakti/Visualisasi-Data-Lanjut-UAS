"""Bagian halaman di luar enam kartu: temuan utama, kotak pilihan, dan catatan sumber."""
import streamlit as st

from dasbor.angka import fmt
from dasbor.data import BATAS, SUMBER, SUMBER_TRANSFER, daftar_tahun, provinsi_tiap_daerah
from dasbor.pilihan import PROVINSI_AWAL, ikuti_daerah, ikuti_provinsi, kotak_pilihan

UU_HKPD = "https://peraturan.bpk.go.id/Details/195696/uu-no-1-tahun-2022"
UU_APBN_2027 = "https://peraturan.bpk.go.id/Details/361777/uu-no-26-tahun-2026-anggaran-pendapatan-dan-belanja-negara-tahun-anggaran-2027"

CATATAN = f"""
**Sumber.** Kolom Anggaran di Portal Data SIKD, DJPK Kementerian Keuangan: tabel [APBD]({SUMBER}), diunduh
29 Desember 2026, dan tabel [transfer pusat]({SUMBER_TRANSFER}), diunduh 31 Desember 2026. Isinya anggaran, bukan uang
yang sudah dibelanjakan. Angkanya bisa berasal dari APBD awal atau dari perubahannya.

**Tunjangan guru dikurangkan.** Batas {BATAS}% di undang-undang tidak menghitung tunjangan guru dari pemerintah pusat
([UU 1/2022]({UU_HKPD}), Pasal 146). Di portal, tunjangan itu masih tercampur dalam belanja pegawai. Kami
menguranginya dengan jumlah tunjangan guru tiap daerah dari tabel transfer pusat. Kedua tabel bisa berasal dari waktu
yang berbeda, jadi hasilnya perkiraan. Daerah yang sangat dekat dengan {BATAS}% belum bisa dipastikan.

**Mengapa persen.** Daerah besar pasti punya belanja besar. Persen membuat daerah besar dan kecil bisa dibandingkan
dengan adil, dan undang-undang juga memakai persen terhadap total belanja.

**Belum tentu melanggar.** Daerah diberi waktu lima tahun untuk menyesuaikan, sampai 5 Januari 2027. Untuk APBD 2027
daerah masih boleh melebihi {BATAS}% ([UU 26/2026]({UU_APBN_2027}), Pasal 53). Penilaian resminya ada di evaluasi
gubernur.

**Nilai tengah (median).** Jika semua daerah diurutkan, nilai tengah adalah angka daerah yang ada di tengah. Angka
ini tidak mudah terseret oleh satu daerah yang sangat tinggi atau sangat rendah.

**Data yang tidak ada** ditulis "tidak ada data" dan tidak dianggap nol. Sebanyak 52 berkas Papua dan Papua Barat
2021–2022 rusak di portal, jadi angkanya diambil dari halaman web portal yang dibulatkan ke Rp10 juta.
"""


def _temuan(p):
    porsi = p.seprovinsi["porsi"]
    if porsi.empty:
        return f"<div class='temuan'><div class='utama'>Tidak ada data {p.prov} tahun {p.tahun} di portal</div></div>"

    tertinggi = p.seprovinsi.loc[porsi.idxmax()]
    tahun_lalu = p.semua[p.semua["tahun"] == p.tahun_lalu]

    def pembanding(tabel):
        return f"batas {BATAS}%" if tabel.empty else f"{p.tahun_lalu}: {fmt(tabel['porsi'].median())}%"

    angka = "".join(
        f"<div><span>{nama}</span><b>{fmt(nilai)}%</b><i>{banding}</i></div>"
        for nama, nilai, banding in (
            (f"Tertinggi, {tertinggi['daerah']}", tertinggi["porsi"], f"batas {BATAS}%"),
            (f"Nilai tengah {p.prov}", porsi.median(), pembanding(tahun_lalu[tahun_lalu["provinsi"] == p.prov])),
            ("Nilai tengah Indonesia", p.setahun["porsi"].median(), pembanding(tahun_lalu)),
        )
    )
    return (
        "<div class='temuan'><div><div class='utama'>"
        f"<b>{(porsi > BATAS).sum()} dari {len(porsi)} daerah</b> di {p.prov} memakai lebih dari {BATAS}% belanjanya "
        "untuk pegawai</div>"
        "<div class='arti'>Belanja pegawai terutama dipakai untuk gaji dan tunjangan aparatur daerah. "
        f"Undang-undang membatasinya {BATAS}% dari total belanja. Tunjangan guru dari pusat tidak dihitung, jadi sudah "
        f"kami kurangkan. Daerah masih diberi waktu menyesuaikan, jadi di atas {BATAS}% belum berarti melanggar. "
        f"Data anggaran tahun {p.tahun}.</div></div>"
        f"<div class='angka'>{angka}</div></div>"
    )


def kepala(p):
    with st.container(key="kepala"):
        st.title("Belanja pegawai pemerintah daerah", anchor=False)
        st.html(_temuan(p))


def kendali(p):
    daerah = provinsi_tiap_daerah(p.semua)
    provinsi = [PROVINSI_AWAL, *sorted(set(daerah) - {PROVINSI_AWAL})]
    kolom_tahun, kolom_provinsi, kolom_daerah = st.container(key="kendali").columns([1, 1.6, 1.9])
    with kolom_tahun:
        kotak_pilihan("Tahun", daftar_tahun(p.semua)[::-1], "tahun")
    with kolom_provinsi:
        kotak_pilihan("Provinsi", provinsi, "prov", ikuti_provinsi)
    with kolom_daerah:
        kotak_pilihan("Kabupaten/kota", list(daerah.index), "kab", ikuti_daerah, "Ketik nama daerah untuk mencari.")


def judul_kolom(teks, kunci):
    with st.container(key=kunci):
        st.header(teks, anchor=False)


def catatan():
    with st.expander("Dari mana datanya, dan apa batasannya?"):
        st.markdown(CATATAN)
