"""Enam kartu dasbor. Nomor panel mengikuti nomor P1 sampai P6 di wireframe."""
import streamlit as st

from dasbor import gambar, grafik
from dasbor.angka import fmt, perubahan, rupiah
from dasbor.data import BATAS, daerah_seukuran, daftar_tahun, naik_dua_kali
from dasbor.grafik import PERTAMA
from dasbor.tema import AKSEN, EMAS, TINTA


def _tanpa_data(p):
    st.info(f"{p.kab} tidak punya data {p.tahun}. Ini bukan berarti nol.")


def peringkat(p):
    with st.container(key="panel1"):
        st.subheader("Daerah mana yang belanja pegawainya paling besar?", anchor=False)
        if p.seprovinsi.empty:
            st.info(f"Tidak ada data {p.tahun} untuk {p.prov}.")
            return

        with st.container(horizontal=True, key="atur"):
            satuan = st.radio(
                "Tampilkan dalam", ["Persen", "Rupiah"], horizontal=True, label_visibility="collapsed", key="satuan",
            )
            persen = satuan == "Persen"
            urut = p.seprovinsi.sort_values("porsi" if persen else "pegawai", ascending=False).reset_index(drop=True)
            juara = urut.iloc[0]
            lengkap = len(urut) <= PERTAMA or st.toggle(f"Tampilkan semua {len(urut)} daerah", key="semua")
        jumlah = f"{fmt(juara['porsi'])}% dari total belanjanya." if persen else f"{rupiah(juara['pegawai'])}."
        st.markdown(f"**{juara['daerah']}**, {jumlah}")

        tampil = urut if lengkap else urut[(urut.index < PERTAMA) | (urut["daerah"] == p.kab)]
        if persen:
            st.caption("Klik satu batang untuk melihat rinciannya.")
        else:
            st.caption(
                "Angka dalam miliar rupiah. Daerah besar wajar punya angka besar, "
                "jadi untuk membandingkan pakai persen. Klik satu batang untuk melihat rinciannya."
            )
        nilai = (tampil["porsi"] if persen else tampil["pegawai"] / 1e9).tolist()
        tulisan = [f"{fmt(v)}%" if persen else fmt(v) for v in nilai]
        with st.container(key="gulir" if len(tampil) > PERTAMA + 1 else "ringkas"):
            grafik.tampilkan(grafik.peringkat(tampil, nilai, tulisan, p.kab, BATAS if persen else None), "p1")


def terus_naik(p):
    tahun = daftar_tahun(p.semua)[-3:]
    awal, tengah, akhir = tahun
    with st.container(key="panel2"):
        st.subheader("Daerah mana yang terus naik?", anchor=False)
        naik, jumlah_daerah = naik_dua_kali(p.semua, p.prov, tahun)
        if naik.empty:
            st.info(f"Tidak ada daerah di {p.prov} yang naik dua tahun berturut-turut.")
            return

        teratas = naik.iloc[0]
        angka = ", ".join(f"{fmt(teratas[t])}% ({t})" for t in tahun)
        st.markdown(f"Kenaikan terbesar: **{naik.index[0]}**, {angka}.")
        grafik.tampilkan(grafik.garis_naik(naik.head(5), tahun, p.kab), "p2")
        st.caption(
            f"Angka di kanan = kenaikan {awal} ke {akhir}, dalam poin persen. "
            f"{len(naik)} dari {jumlah_daerah} daerah naik dua tahun berturut-turut"
            + ("; ini lima terbesar." if len(naik) > 5 else ".")
        )


def seukuran(p):
    with st.container(key="panel3"):
        st.subheader("Lebih tinggi daripada daerah seukurannya?", anchor=False)
        baris = p.baris
        if baris is None:
            _tanpa_data(p)
            return

        mirip, terdekat = daerah_seukuran(p.setahun, baris)
        if mirip.empty:
            st.info(
                f"Tidak ada daerah lain yang total belanjanya mirip dengan {p.kab}, "
                "jadi tidak ada pembanding yang seimbang."
            )
            st.html(gambar.daftar_terdekat(terdekat.head(6)))
            st.caption(
                f"Total belanja {p.kab} {rupiah(baris['belanja'])}. Mirip = selisih paling banyak 10%. "
                "Angka di kanan adalah porsi belanja pegawai."
            )
            return

        tengah = mirip["porsi"].median()
        beda = round(baris["porsi"], 1) - round(tengah, 1)  # dari angka yang tampil, supaya cocok saat dihitung pembaca
        if abs(beda) < 0.05:
            st.markdown("**Hampir sama.**")
        else:
            st.markdown(f"**{'Ya, lebih tinggi' if beda > 0 else 'Tidak, lebih rendah'} {fmt(abs(beda))} poin.**")
        st.html(gambar.garis_bilangan(
            terpilih=(p.kab, baris["porsi"]),
            seukuran=(f"{len(mirip)} daerah seukurannya", tengah),
            provinsi=(p.prov, p.seprovinsi["porsi"].median()),
        ))
        st.html(gambar.daftar_terdekat(terdekat.head(3)))
        st.caption(
            "Seukuran = daerah lain di Indonesia yang total belanjanya mirip (selisih paling banyak 10%). "
            f"Angka daerah seukurannya dan {p.prov} adalah nilai tengahnya."
        )


def rincian_belanja(p):
    with st.container(key="panel4"):
        st.subheader("Uangnya dipakai untuk apa?", anchor=False)
        baris = p.baris
        if baris is None:
            _tanpa_data(p)
            return

        total = baris["belanja"]
        html, kotak_pegawai = gambar.kotak_belanja([
            ("Pegawai", baris["pegawai"]),
            ("Tunjangan guru dari pusat", baris["tunjangan_guru"]),
            ("Barang dan jasa", baris["barang_jasa"]),
            ("Bangunan, jalan, dan alat", baris["modal"]),
            ("Lainnya, termasuk dana desa", total - baris[["pegawai", "tunjangan_guru", "barang_jasa", "modal"]].sum()),
        ], total)
        st.markdown(f"Dari setiap Rp100 belanja, **Rp{kotak_pegawai} untuk pegawai**. Satu kotak = Rp1.")
        st.html(html)
        lebih = baris["pegawai"] - BATAS / 100 * total
        if lebih > 0:
            st.markdown(
                f"Agar menjadi {BATAS}%, belanja pegawai harus turun **{rupiah(lebih)}** jika total belanjanya tetap."
            )
        else:
            st.markdown(f"Belanja pegawainya masih **{rupiah(-lebih)}** di bawah batas {BATAS}%.")


def riwayat(p):
    with st.container(key="panel5"):
        st.subheader("Naik atau turun dari tahun ke tahun?", anchor=False)
        porsi = p.riwayat["porsi"]
        if len(porsi) < 2:
            st.info(f"Data {p.kab} belum cukup untuk melihat perubahan.")
            return

        pertama, terakhir = porsi.iloc[0], porsi.iloc[-1]
        if abs(terakhir - pertama) < 0.05:
            arah = "Hampir tetap"
        else:
            arah = "Naik" if terakhir > pertama else "Turun"
        st.markdown(
            f"**{arah}**, dari {fmt(pertama)}% pada {porsi.index[0]} menjadi {fmt(terakhir)}% pada {porsi.index[-1]}."
        )
        porsi_provinsi = p.semua[p.semua["provinsi"] == p.prov].groupby("tahun")["porsi"].median()
        st.html(gambar.keterangan_garis([
            (p.kab, AKSEN, False), (f"Nilai tengah {p.prov}", EMAS, False), (f"Batas {BATAS}%", TINTA, True),
        ]))
        grafik.tampilkan(grafik.riwayat(porsi, porsi_provinsi, p.kab, p.prov, daftar_tahun(p.semua)), "p5")

        banding = ""
        if p.baris is not None and p.tahun_lalu in p.riwayat.index:
            lalu = p.riwayat.loc[p.tahun_lalu]
            banding = (
                f"Dibanding {p.tahun_lalu}, belanja pegawainya {perubahan(p.baris['pegawai'], lalu['pegawai'])} "
                f"dan total belanjanya {perubahan(p.baris['belanja'], lalu['belanja'])}."
            )
        untuk_pembaca_layar = "; ".join(f"{t} {fmt(nilai)}%" for t, nilai in porsi.items())
        st.caption(f"{banding}<span class='baca'> {untuk_pembaca_layar}.</span>", unsafe_allow_html=True)


def kemandirian(p):
    with st.container(key="panel6"):
        st.subheader("Apakah daerah yang lebih mandiri belanja pegawainya lebih kecil?", anchor=False)
        daerah = p.seprovinsi[p.seprovinsi["pendapatan"].gt(0) & p.seprovinsi["pad"].notna()]
        if len(daerah) < 4:
            st.info(f"{p.prov} punya kurang dari 4 daerah, terlalu sedikit untuk dibandingkan.")
            return

        daerah = daerah.set_index("daerah").sort_values("mandiri", ascending=False)
        lebih_mandiri = daerah["mandiri"] > daerah["mandiri"].median()
        mandiri, kurang = daerah.loc[lebih_mandiri, "porsi"], daerah.loc[~lebih_mandiri, "porsi"]
        porsi_mandiri, porsi_kurang = mandiri.median(), kurang.median()
        if abs(porsi_kurang - porsi_mandiri) < 0.05:
            st.markdown("**Hampir sama.**")
        elif porsi_mandiri < porsi_kurang:
            st.markdown(f"**Ya, di {p.prov} lebih kecil.**")
        else:
            st.markdown(f"**Tidak, di {p.prov} lebih besar.**")
        st.markdown(
            "Daerah disebut lebih mandiri jika lebih banyak pendapatannya berasal dari pajak dan usaha daerah sendiri."
        )
        st.html(
            gambar.koin_kelompok(f"{len(mandiri)} daerah yang lebih mandiri", mandiri, mandiri.index, p.kab)
            + gambar.koin_kelompok(f"{len(kurang)} daerah yang kurang mandiri", kurang, kurang.index[::-1], p.kab)
        )
        st.caption(
            "Satu koin = 1% belanja. Koin berwarna = untuk pegawai. Angkanya nilai tengah tiap kelompok, "
            f"tepatnya {fmt(porsi_mandiri)}% dan {fmt(porsi_kurang)}%. Belum tentu yang satu menyebabkan yang lain."
        )
