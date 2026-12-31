"""Gambar kecil dari HTML untuk bentuk yang tidak tersedia di Streamlit: garis bilangan, kotak, dan koin."""
import re

from dasbor.angka import bagi_seratus, fmt, rupiah
from dasbor.data import BATAS
from dasbor.tema import AKSEN, EMAS, REDUP, TINTA, WARNA_BELANJA


def garis_bilangan(terpilih, seukuran, provinsi):
    """Tiga posisi pada satu garis bilangan. Tiap isian: (nama, nilai)."""
    (nama_kab, kab), (nama_seukuran, sebaya), (nama_prov, prov) = terpilih, seukuran, provinsi
    terendah, tertinggi = min(kab, sebaya, prov, BATAS) - 3, max(kab, sebaya, prov, BATAS) + 3

    def letak(nilai):
        return 100 * (nilai - terendah) / (tertinggi - terendah)

    def tulis(nilai, atas, isi, sisi, warna=TINTA):
        """sisi: 0 mulai di titiknya, 0.5 di tengah, 1 berakhir di titiknya; tidak pernah keluar dari kartu."""
        lebar = f"min(100%,{0.55 * len(re.sub('<.*?>', '', isi)):.1f}rem)"
        rata = {0: "left", 0.5: "center", 1: "right"}[sisi]
        kiri = f"clamp(0px,calc({letak(nilai):.2f}% - {sisi}*{lebar}),calc(100% - {lebar}))"
        return f"<p style='top:{atas}px;text-align:{rata};color:{warna};width:{lebar};left:{kiri}'>{isi}</p>"

    def tiang(nilai, dari, ke, warna):
        gaya = f"left:{letak(nilai):.2f}%;top:{dari}px;height:{ke - dari}px;background:{warna}"
        return f"<div class='tiang' style='{gaya}'></div>"

    def titik(nilai, besar, warna, tepi="#fff"):
        gaya = f"left:{letak(nilai):.2f}%;width:{besar}px;height:{besar}px;background:{warna};border-color:{tepi}"
        return f"<div class='titik' style='{gaya}'></div>"

    arah = 0 if sebaya >= prov else 1  # tulisan menjauhi tiang provinsi
    return "".join([
        "<div class='skala'><div class='garis'></div>",
        tiang(BATAS, 58, 92, TINTA), tiang(kab, 24, 78, AKSEN),
        tiang(prov, 78, 134, EMAS), tiang(sebaya, 78, 104, EMAS),
        tulis(BATAS, 34, f"batas {BATAS}%", 0.5 if letak(BATAS) > 20 else 0, REDUP),
        tulis(kab, 0, f"<b>{nama_kab} {fmt(kab)}%</b>", 0.5, AKSEN),
        tulis(sebaya, 104, f"{nama_seukuran} <b>{fmt(sebaya)}%</b>", arah),
        tulis(prov, 134, f"{nama_prov} <b>{fmt(prov)}%</b>", 1 - arah),
        titik(prov, 20, EMAS), titik(sebaya, 16, "#fff", EMAS), titik(kab, 22, AKSEN), "</div>",
    ])


def daftar_terdekat(tabel):
    isi = "".join(
        f"<div>{d.daerah} <span>({d.provinsi})</span></div><b>{fmt(d.porsi)}%</b>" for d in tabel.itertuples()
    )
    return f"<div class='mirip'><div class='judul'>Yang total belanjanya paling dekat</div>{isi}</div>"


def kotak_belanja(jenis, total):
    """jenis: daftar (nama, rupiah), pegawai di urutan pertama. Mengembalikan HTML dan jumlah kotak pegawai."""
    porsi = [100 * nilai / total for _, nilai in jenis]
    kotak = bagi_seratus(porsi)
    gaya = [f"style='background:{warna}'" for warna in WARNA_BELANJA]
    gaya[1] += " class='guru'"
    gaya[-1] += " class='akhir'"
    petak = "".join(f"<i {g}></i>" * banyak for banyak, g in zip(kotak, gaya))
    rinci = "".join(
        f"<i {g}></i><span>{nama}</span><u><b>{fmt(p)}%</b>, {rupiah(nilai)}</u>"
        for (nama, nilai), p, g in zip(jenis, porsi, gaya)
    )
    html = (
        f"<div class='kotak'><div class='petak' aria-hidden='true'>{petak}</div>"
        f"<div class='rinci'>{rinci}</div></div>"
    )
    return html, kotak[0]


def koin_kelompok(judul, porsi, contoh, terpilih):
    """Porsi nilai tengah satu kelompok daerah sebagai koin: terisi = untuk pegawai."""
    terisi = int(porsi.median() + 0.5)
    ini = f"<span class='ini'>Termasuk {terpilih}</span>" if terpilih in porsi.index else ""
    contoh = ", ".join([nama for nama in contoh if nama != terpilih][:3])
    koin = "<i class=isi></i>" * terisi + "<i></i>" * (100 - terisi)
    return (
        f"<div class='kelompok'><div><b>{judul}</b>{ini}<span class='contoh'>Contoh: {contoh}</span></div>"
        f"<div><div class='koin' aria-hidden='true'>{koin}</div>"
        f"<div class='hasil'><b>{terisi}%</b>dari belanjanya untuk pegawai</div></div></div>"
    )


def keterangan_garis(isi):
    """isi: daftar (nama, warna, putus-putus atau tidak)."""
    baris = ""
    for nama, warna, putus in isi:
        gaya = f"color:{warna}" + (";border-top:2px dashed" if putus else "")
        baris += f"<span><i style='{gaya}'></i>{nama}</span>"
    return f"<div class='tanda'>{baris}</div>"
