"""Penulisan angka dengan format Indonesia."""


def fmt(nilai, desimal=1):
    return f"{nilai:,.{desimal}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def rupiah(nilai):
    return f"Rp{fmt(nilai / 1e9)} miliar"


def perubahan(baru, lama):
    persen = 100 * (baru / lama - 1)
    if abs(persen) < 0.05:
        return "hampir tetap"
    return f"{'naik' if persen > 0 else 'turun'} {fmt(abs(persen))}%"


def bagi_seratus(porsi):
    """Bulatkan ke 100 kotak: sisa pembulatan diberikan ke pecahan terbesar."""
    porsi = [max(p, 0) for p in porsi]
    porsi = [100 * p / sum(porsi) for p in porsi]
    kotak = [int(p) for p in porsi]
    urutan = sorted(range(len(porsi)), key=lambda i: kotak[i] - porsi[i])
    for i in urutan[:100 - sum(kotak)]:
        kotak[i] += 1
    return kotak
