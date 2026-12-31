# Belanja pegawai pemerintah daerah

Aplikasi Streamlit untuk melihat daerah mana yang belanja pegawainya paling jauh di atas batas 30%, dan ke mana sisa
uangnya dipakai. Dibuat untuk Final Project Visualisasi Data Lanjut, Magister Informatika, Telkom University.

Aplikasi: https://belanja-pegawai-daerah-visdat.streamlit.app/

## Data

Dua tabel dari Portal Data SIKD, DJPK Kementerian Keuangan, tahun anggaran 2021–2026:

- [APBD per daerah](https://djpk.kemenkeu.go.id/portal/data/apbd), diunduh 29 Desember 2026
- [Transfer ke daerah (TKDD)](https://djpk.kemenkeu.go.id/portal/data/tkdd), untuk tunjangan guru, diunduh 31 Desember 2026

- `unduh_data.py`: mengunduh dua berkas per daerah per tahun dan menggabungkannya (perlu `curl`)
- `data/apbd.csv`: hasilnya, dibaca oleh `app.py`. Kolom `_anggaran` dan `_realisasi` dalam rupiah.

Unduhan Excel 52 berkas Papua dan Papua Barat tahun 2021–2022 rusak di portal (galat 500). Untuk berkas itu skrip
membaca halaman webnya, yang dibulatkan ke Rp10 juta. Ejaan empat daerah yang berubah antartahun disamakan (`NAMA_BAKU`).

Batas 30% di Pasal 146 UU 1/2022 tidak menghitung tunjangan guru dari transfer pusat, tetapi belanja pegawai di tabel
APBD masih memuatnya. Aplikasi memakai `pegawai_anggaran - tunjangan_guru_anggaran`. Yang dikurangkan adalah tunjangan
profesi, tunjangan khusus, dan tambahan penghasilan guru. Dukungan THR dan gaji ke-13 guru, yang hanya ada pada 2025 di
Dana Alokasi Umum, tidak ikut dikurangkan.

Tabel TKDD dibulatkan ke Rp10 juta dan bisa berasal dari waktu yang berbeda dengan tabel APBD, jadi hasilnya perkiraan.
Pakai angkanya untuk mengurutkan daerah, bukan untuk menyatakan pelanggaran.

## Dasar hukum

Batas 30% berasal dari Pasal 146 UU 1/2022. Naskah undang-undang, pasal yang dikutip, dan artinya untuk data ini ada di
[`dokumen/`](dokumen/README.md).

## Susunan kode

- `app.py`: halaman utama, menyusun kartu dan judul
- `dasbor/data.py`: memuat data (dengan cache) dan menyaringnya
- `dasbor/pilihan.py`: tahun, provinsi, dan daerah yang sedang dipilih, termasuk dari klik pada grafik
- `dasbor/kartu.py`: enam kartu, satu fungsi untuk tiap kartu
- `dasbor/grafik.py` dan `dasbor/gambar.py`: grafik Plotly, serta kotak, koin, dan garis bilangan
- `dasbor/halaman.py`: temuan utama, kotak pilihan, dan catatan sumber
- `dasbor/tema.py`, `dasbor/aset/`, `.streamlit/config.toml`: warna dan gaya

## Menjalankan

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

Di Streamlit Community Cloud, pilih `app.py` sebagai berkas utama. Aplikasi tidak memerlukan kunci API atau basis data.

Dengan Docker:

```bash
docker build -t belanja-pegawai .
docker run -p 8501:8501 belanja-pegawai
```

Di Dokploy, pilih Build Type `Dockerfile` dan isi port kontainer 8501 saat menambahkan domain.

Memperbarui data: `.venv/bin/python unduh_data.py` (sekitar 25 menit).
Hapus dulu folder `.unduhan/` supaya semua berkas diambil ulang.
