"""Unduh postur APBD dan tunjangan guru tiap pemda dari portal DJPK Kemenkeu, lalu gabungkan jadi data/apbd.csv.

Sumber: https://djpk.kemenkeu.go.id/portal/data/apbd dan /portal/data/tkdd (tombol unduh Excel, tanpa akun).
Jalankan: python unduh_data.py            # semua tahun
Hasil per daerah disimpan di .unduhan/ supaya unduhan yang terputus bisa dilanjutkan.
"""
import csv
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DASAR = "https://djpk.kemenkeu.go.id/portal"
TAHUN = range(2021, 2027)  # struktur akun Permendagri 90/2019 berlaku mulai APBD 2021
PERIODE = 12
AKAR = Path(__file__).parent
SIMPANAN = AKAR / ".unduhan"

# nama akun di portal -> nama kolom
AKUN = {
    "Pendapatan Daerah": "pendapatan",
    "PAD": "pad",
    "TKDD": "tkdd",
    "Belanja Daerah": "belanja",
    "Belanja Pegawai": "pegawai",
    "Belanja Barang dan Jasa": "barang_jasa",
    "Belanja Modal": "modal",
    "Belanja Lainnya": "lainnya",
    "Belanja Bagi Hasil": "bagi_hasil",
    "Belanja Bantuan Keuangan": "bantuan_keuangan",
}

# tiga tunjangan guru yang disebut penjelasan Pasal 146 UU 1/2022; namanya di portal sedikit berubah antartahun
TUNJANGAN_GURU = re.compile(r"Dana (Tunjangan Profesi|Tunjangan Khusus|Tambahan Penghasilan) Guru")

# ejaan portal yang berbeda antartahun untuk daerah yang sama
NAMA_BAKU = {
    "Kab. Batanghari": "Kab. Batang Hari",
    "Kab. Sangihe": "Kab. Kepulauan Sangihe",
    "Kab. Pontianak": "Kab. Mempawah",
    "Kab. Mamuju Utara": "Kab. Pasangkayu",
}


def ambil(alamat):
    """Memakai curl karena TLS bawaan Python 3.9 di macOS gagal tersambung ke portal ini."""
    perintah = [
        "curl", "-sSfL", "-m", "40", "--retry", "2", "--retry-delay", "1", "--retry-all-errors",
        "-A", "Mozilla/5.0", alamat,
    ]
    return subprocess.run(perintah, capture_output=True, check=True).stdout.decode("utf-8", "replace")


def ambil_excel(alamat):
    """Mengembalikan teks kosong bila portal menjawab galat 500 atau jawabannya terus terpotong."""
    for _ in range(3):
        try:
            isi = ambil(alamat)
        except subprocess.CalledProcessError as galat:
            if "error: 500" not in galat.stderr.decode():
                raise
            return ""
        if "</Workbook>" in isi:
            return isi
    return ""


def baris_excel(xml):
    for baris in re.findall(r"<Row>(.*?)</Row>", xml, re.S):
        yield [s.strip() for s in re.findall(r"<Data[^>]*>(.*?)</Data>", baris, re.S)]


def dari_miliar(teks):
    return float(re.sub(r" M$", "", teks).replace(".", "").replace(",", ".")) * 1e9


def baca_akun(xml):
    """Akun induk muncul lebih dulu daripada anak bernama sama, jadi hanya kemunculan pertama yang dipakai."""
    hasil = {}
    for sel in baris_excel(xml):
        if len(sel) >= 3 and sel[0] in AKUN and AKUN[sel[0]] not in hasil:
            hasil[AKUN[sel[0]]] = (float(sel[1] or 0), float(sel[2] or 0))
    return hasil


def dari_halaman(tahun, kp, kd):
    """Cadangan bila unduhan Excel portal rusak (galat 500): baca tabel di halaman webnya.

    Halaman menampilkan miliar rupiah dengan dua desimal, jadi ketelitiannya Rp10 juta.
    """
    html = ambil(f"{DASAR}/data/apbd?periode={PERIODE}&tahun={tahun}&provinsi={kp}&pemda={kd}")
    # tag <tr> di halaman ini tidak tertutup rapi, jadi baca urutan isi sel: akun, anggaran, realisasi, persen
    baris = []
    sel = [re.sub(r"\s+", " ", x).strip() for x in re.findall(r">([^<>]*)</td>", html)]
    for i, akun in enumerate(sel[:-2]):
        if akun in AKUN:
            angka = [dari_miliar(x) for x in sel[i + 1:i + 3]]
            baris.append("<Row>" + "".join(f"<Data>{x}</Data>" for x in [akun, *angka]) + "</Row>")
    if not baris:
        raise RuntimeError(f"tidak ada tabel di halaman: {tahun} {kp}.{kd}")
    return "<Workbook sumber='halaman'>" + "".join(baris) + "</Workbook>"


def tunjangan_guru(tahun, kp, kd):
    """Jumlah anggaran dan realisasinya. Tabel transfer ditulis dalam miliar rupiah dengan dua desimal."""
    berkas = SIMPANAN / f"{tahun}_{kp}_{kd}_tkdd.xml"
    if not berkas.exists():
        isi = ambil_excel(f"{DASAR}/csv?type=tkdd&tahun={tahun}&provinsi={kp}&pemda={kd}")
        if not isi:
            raise RuntimeError(f"tabel transfer tidak terbaca: {tahun} {kp}.{kd}")
        berkas.write_text(isi, encoding="utf-8")
    baris = [sel for sel in baris_excel(berkas.read_text(encoding="utf-8")) if TUNJANGAN_GURU.match(sel[0])]
    return [round(sum(dari_miliar(sel[i]) for sel in baris)) for i in (1, 2)] if baris else ("", "")


def nama_baku(nama):
    nama = re.sub(r"^Kab ", "Kab. ", re.sub(r"^Prov\. ", "Provinsi ", nama))
    return NAMA_BAKU.get(nama, nama)


def satu(tugas):
    tahun, kp, provinsi, kd, daerah = tugas
    berkas = SIMPANAN / f"{tahun}_{kp}_{kd}.xml"
    if not berkas.exists():
        isi = ambil_excel(f"{DASAR}/csv_apbd?type=apbd&periode={PERIODE}&tahun={tahun}&provinsi={kp}&pemda={kd}")
        if not isi:
            isi = dari_halaman(tahun, kp, kd)
        berkas.write_text(isi, encoding="utf-8")
    akun = baca_akun(berkas.read_text(encoding="utf-8"))
    baris = {"tahun": tahun, "kode": f"{kp}.{kd}", "provinsi": provinsi, "daerah": nama_baku(daerah)}
    for nama in AKUN.values():
        anggaran, realisasi = akun.get(nama, ("", ""))
        baris[f"{nama}_anggaran"], baris[f"{nama}_realisasi"] = anggaran, realisasi
    baris["tunjangan_guru_anggaran"], baris["tunjangan_guru_realisasi"] = tunjangan_guru(tahun, kp, kd)
    return baris


def main():
    SIMPANAN.mkdir(exist_ok=True)
    daftar = SIMPANAN / "pemda.json"
    halaman = ambil(f"{DASAR}/data/apbd")
    blok = halaman[halaman.index('id="sel_provinsi"'):halaman.index('id="sel_pemda"')]
    provinsi = re.findall(r'value="(\d+)">\s*(?:Provinsi )?([^<\n]+)', blok)
    if not daftar.exists():
        alamat = [(t, kp, p) for t in TAHUN for kp, p in provinsi]
        with ThreadPoolExecutor(6) as kolam:
            isi = list(kolam.map(lambda a: json.loads(ambil(f"{DASAR}/pemda/{a[1]}/{a[0]}")), alamat))
        tugas = [(t, kp, p.strip(), kd, d) for (t, kp, p), j in zip(alamat, isi)
                 for kd, d in j.items() if kd != "--"]
        daftar.write_text(json.dumps(tugas))
    tugas = sorted(json.loads(daftar.read_text()), key=lambda t: (-t[0], t[1], t[3]))  # terbaru dulu
    print(len(tugas), "berkas", flush=True)
    with ThreadPoolExecutor(6) as kolam:
        baris = []
        for i, b in enumerate(kolam.map(satu, tugas), 1):
            baris.append(b)
            if i % 250 == 0:
                print(i, flush=True)
    with open(AKAR / "data" / "apbd.csv", "w", newline="", encoding="utf-8") as f:
        tulis = csv.DictWriter(f, fieldnames=list(baris[0]))
        tulis.writeheader()
        tulis.writerows(baris)
    kosong = [f"{b['tahun']} {b['daerah']}" for b in baris if b["belanja_anggaran"] == ""]
    print("selesai:", len(baris), "baris; tanpa data:", len(kosong), kosong)
    print("tanpa tunjangan guru:", [f"{b['tahun']} {b['daerah']}" for b in baris if b["tunjangan_guru_anggaran"] == ""])


if __name__ == "__main__":
    sys.exit(main())
