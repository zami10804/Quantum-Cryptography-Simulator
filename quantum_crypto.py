"""
Simulasi Protokol Kriptografi Kuantum
======================================
BB84  — Bennett & Brassard (1984)
E91   — Ekert (1991)

Model simulasi
--------------
* BB84 : foton dilacak sebagai (basis, bit). Eve melakukan serangan
         intercept-resend pada sebagian foton; noise saluran = bit-flip acak.
         Sebagian bit tersaring (acak) dibuka untuk estimasi QBER.
* E91  : pasangan singlet, korelasi E(a,b) = -cos(a-b). Nilai CHSH S dihitung
         dari data pengukuran: S = E(0,45) - E(0,135) + E(90,45) + E(90,135),
         idealnya |S| = 2*sqrt(2). Kunci dari pasangan 45/45 dan 90/90
         (bit Bob dibalik karena antikorelasi).

Keputusan aman/tidak aman hanya memakai data yang diketahui Alice & Bob.
Informasi yang hanya diketahui simulator dicetak terpisah.

Menjalankan:
    python quantum_crypto.py
    python quantum_crypto.py --bits 64 --pairs 900 --eve 0.5 --noise 0.02 --seed 42
"""

from __future__ import annotations

import argparse
import math
import random
import sys

# ──────────────────────────────────────────────
#  KONSTANTA
# ──────────────────────────────────────────────

QBER_THRESHOLD = 0.11          # ambang keamanan BB84 yang umum dipakai
SAMPLE_FRACTION = 0.5          # porsi bit tersaring yang dibuka untuk uji
TSIRELSON = 2 * math.sqrt(2)   # nilai |S| maksimum kuantum

BASES = ("+", "×")
POLARIZATIONS = {
    "+": {0: "↕", 1: "↔"},   # basis rektilinear
    "×": {0: "↗", 1: "↘"},   # basis diagonal
}

ALICE_ANGLES = (0, 45, 90)
BOB_ANGLES = (45, 90, 135)
CHSH_TERMS = ((0, 45, +1), (0, 135, -1), (90, 45, +1), (90, 135, +1))


# ──────────────────────────────────────────────
#  UTILITAS
# ──────────────────────────────────────────────

def separator(title: str, width: int = 64) -> None:
    print(f"\n{'═' * width}")
    print(f"  {title}")
    print(f"{'═' * width}")


def subsection(title: str) -> None:
    print(f"\n  ── {title} ──")


def bits_to_str(bits: list[int]) -> str:
    return "".join(str(b) for b in bits)


def diff_marker(a: list[int], b: list[int]) -> str:
    """Baris penanda posisi bit yang berbeda."""
    return "".join("^" if x != y else " " for x, y in zip(a, b))


KEY_WRAP = 64                 # bit per baris saat mencetak kunci
KEY_INDENT = " " * 22         # sejajar dengan kolom nilai "  Label             : "


def print_key(label: str, bits: list[int]) -> None:
    """Cetak kunci, dipecah per KEY_WRAP bit agar tidak terpotong terminal."""
    s = bits_to_str(bits) or "(kosong)"
    chunks = [s[i:i + KEY_WRAP] for i in range(0, len(s), KEY_WRAP)]
    print(f"  {label:<18}: {chunks[0]}")
    for chunk in chunks[1:]:
        print(f"{KEY_INDENT}{chunk}")


def print_key_comparison(a_key: list[int], b_key: list[int]) -> None:
    """Cetak kunci Alice & Bob berdampingan per blok, dengan penanda bit berbeda."""
    if len(a_key) <= KEY_WRAP:
        print_key("Kunci Alice", a_key)
        print_key("Kunci Bob", b_key)
        if a_key != b_key:
            print(f"{KEY_INDENT}{diff_marker(a_key, b_key)}")
        return
    for start in range(0, len(a_key), KEY_WRAP):
        stop = min(start + KEY_WRAP, len(a_key))
        a, b = a_key[start:stop], b_key[start:stop]
        print(f"  {f'Alice bit {start + 1}–{stop}':<18}: {bits_to_str(a)}")
        print(f"  {'Bob':<18}: {bits_to_str(b)}")
        if a != b:
            print(f"{KEY_INDENT}{diff_marker(a, b)}")


# ──────────────────────────────────────────────
#  PROTOKOL BB84
# ──────────────────────────────────────────────

def _measure_photon(photon: tuple[str, int], basis: str, rng: random.Random) -> int:
    """Ukur foton (basis, bit). Basis berbeda → hasil acak 50/50."""
    p_basis, p_bit = photon
    return p_bit if p_basis == basis else rng.randint(0, 1)


def bb84(n_bits: int = 64, eve_fraction: float = 0.0, noise: float = 0.0,
         rng: random.Random | None = None) -> dict:
    """
    Simulasi protokol BB84.

    Parameter
    ---------
    n_bits        : jumlah foton yang dikirim Alice
    eve_fraction  : porsi foton yang disadap Eve (0..1)
    noise         : peluang bit-flip pada saluran (0..1)
    rng           : generator acak (untuk hasil yang bisa diulang)
    """
    rng = rng or random.Random()

    alice_bits = [rng.randint(0, 1) for _ in range(n_bits)]
    alice_bases = [rng.choice(BASES) for _ in range(n_bits)]
    eve_bases: list[str | None] = []
    bob_bases = [rng.choice(BASES) for _ in range(n_bits)]
    bob_bits: list[int] = []

    for i in range(n_bits):
        photon = (alice_bases[i], alice_bits[i])

        # Eve: intercept-resend — ukur dengan basis acak, kirim ulang foton baru
        if rng.random() < eve_fraction:
            eb = rng.choice(BASES)
            photon = (eb, _measure_photon(photon, eb, rng))
            eve_bases.append(eb)
        else:
            eve_bases.append(None)

        # Noise saluran
        if rng.random() < noise:
            photon = (photon[0], photon[1] ^ 1)

        bob_bits.append(_measure_photon(photon, bob_bases[i], rng))

    # Sifting (publik): simpan indeks dengan basis sama
    sifted_idx = [i for i in range(n_bits) if alice_bases[i] == bob_bases[i]]

    # Sampel uji dipilih ACAK dari bit tersaring
    sample_size = round(len(sifted_idx) * SAMPLE_FRACTION)
    sample_idx = sorted(rng.sample(sifted_idx, sample_size))
    sample_set = set(sample_idx)
    errors = sum(1 for i in sample_idx if alice_bits[i] != bob_bits[i])
    qber = errors / sample_size if sample_size else None

    # Kunci: sisa bit tersaring. TIDAK difilter dengan membandingkan bit —
    # Alice & Bob tidak bisa melakukannya tanpa membocorkan kunci.
    key_idx = [i for i in sifted_idx if i not in sample_set]
    alice_key = [alice_bits[i] for i in key_idx]
    bob_key = [bob_bits[i] for i in key_idx]

    if qber is None:
        accepted = False
    else:
        accepted = qber <= QBER_THRESHOLD

    return {
        "alice_bits": alice_bits,
        "alice_bases": alice_bases,
        "eve_bases": eve_bases,
        "bob_bases": bob_bases,
        "bob_bits": bob_bits,
        "sifted_idx": sifted_idx,
        "sample_idx": sample_idx,
        "sample_errors": errors,
        "qber": qber,
        "accepted": accepted,
        "alice_key": alice_key,
        "bob_key": bob_key,
        "eve_fraction": eve_fraction,
        "noise": noise,
    }


def bb84_theory_qber(eve_fraction: float, noise: float) -> float:
    """QBER teoretis BB84 untuk intercept-resend sebagian ditambah noise bit-flip."""
    return 0.25 * eve_fraction + noise * (1 - 0.5 * eve_fraction)


def bb84_pass_probability(sample_size: int, eve_fraction: float, noise: float) -> float:
    """
    Peluang kunci DITERIMA, yaitu QBER sampel ≤ QBER_THRESHOLD.

    Jumlah error di sampel berdistribusi binomial(sample_size, QBER teoretis).
    Aturan `k / n <= QBER_THRESHOLD` sama persis dengan keputusan di bb84().
    Dihitung di ruang logaritma agar tidak overflow untuk sampel besar.
    """
    n = sample_size
    if n <= 0:
        return 0.0                      # tanpa sampel, bb84() tidak menerima kunci
    q = bb84_theory_qber(eve_fraction, noise)
    if q <= 0.0:
        return 1.0                      # tidak ada error sama sekali
    if q >= 1.0:
        return 0.0                      # semua bit sampel error
    log_q, log_1q, lg_n = math.log(q), math.log1p(-q), math.lgamma(n + 1)
    total = 0.0
    for k in range(n + 1):
        if k / n > QBER_THRESHOLD:      # k / n naik terus, jadi sisanya pasti ditolak
            break
        total += math.exp(lg_n - math.lgamma(k + 1) - math.lgamma(n - k + 1)
                          + k * log_q + (n - k) * log_1q)
    return min(total, 1.0)


def print_bb84(result: dict, columns: int = 24) -> None:
    """Menampilkan hasil simulasi BB84 ke terminal."""
    a_bits = result["alice_bits"]
    a_bases = result["alice_bases"]
    e_bases = result["eve_bases"]
    b_bases = result["bob_bases"]
    b_bits = result["bob_bits"]
    sample = set(result["sample_idx"])
    n = len(a_bits)
    show_eve = result["eve_fraction"] > 0

    def status(i: int) -> str:
        if a_bases[i] != b_bases[i]:
            return "·"
        if i in sample:
            return "✓" if a_bits[i] == b_bits[i] else "✗"
        return "K"

    rows = [
        ("Foton", lambda i: i + 1),
        ("Bit Alice", lambda i: a_bits[i]),
        ("Basis A", lambda i: a_bases[i]),
        ("Polarisasi", lambda i: POLARIZATIONS[a_bases[i]][a_bits[i]]),
    ]
    if show_eve:
        rows.append(("Basis Eve", lambda i: e_bases[i] or "·"))
    rows += [
        ("Basis B", lambda i: b_bases[i]),
        ("Bit Bob", lambda i: b_bits[i]),
        ("Status", status),
    ]

    subsection("Transmisi foton")
    print("  Status: K = bit kunci, ✓/✗ = sampel uji cocok/salah, · = basis beda (dibuang)")
    for start in range(0, n, columns):
        stop = min(start + columns, n)
        print()
        for label, fn in rows:
            cells = "".join(f"{fn(i)!s:^4}" for i in range(start, stop))
            print(f"  {label:<11}{cells}")

    subsection("Hasil (data publik)")
    sifted = len(result["sifted_idx"])
    print(f"  Foton terkirim    : {n}")
    print(f"  Basis cocok       : {sifted}")
    print(f"  Sampel uji        : {len(result['sample_idx'])} bit, "
          f"{result['sample_errors']} error")
    qber = result["qber"]
    print(f"  QBER sampel       : {'-' if qber is None else f'{qber * 100:.1f}%'}"
          f"  (ambang {QBER_THRESHOLD * 100:.0f}%)")

    if qber is None:
        print("\n  ⚠  Data terlalu sedikit untuk estimasi QBER — tambah jumlah foton.")
    elif not result["accepted"]:
        print(f"\n  ⚠  QBER > {QBER_THRESHOLD * 100:.0f}% — kemungkinan ada penyadapan "
              "atau saluran terlalu bising. Kunci DIBUANG.")
    else:
        print(f"  Panjang kunci     : {len(result['alice_key'])} bit")
        print_key("Kunci Alice", result["alice_key"])
        print("\n  ✓  Kunci mentah diterima.", end="")
        if qber > 0:
            print(" Masih ada error → perlu error correction & privacy amplification.", end="")
        if len(result["sample_idx"]) < 20:
            print(f"\n     Catatan: sampel hanya {len(result['sample_idx'])} bit, "
                  "estimasi QBER kurang andal.", end="")
        print()

    # Info yang hanya diketahui simulator
    subsection("Info simulator (tidak diketahui Alice & Bob)")
    a_key, b_key = result["alice_key"], result["bob_key"]
    intercepted = sum(1 for e in e_bases if e is not None)
    key_err = sum(1 for x, y in zip(a_key, b_key) if x != y)
    f, p = result["eve_fraction"], result["noise"]
    print(f"  Foton disadap Eve : {intercepted} dari {n}")
    print_key_comparison(a_key, b_key)
    rate = f" ({key_err / len(a_key) * 100:.1f}%)" if a_key else ""
    print(f"  Error di kunci    : {key_err} dari {len(a_key)} bit{rate}")
    print(f"  QBER teoretis     : {bb84_theory_qber(f, p) * 100:.1f}%")
    if f > 0 and result["sample_idx"]:
        p_miss = bb84_pass_probability(len(result["sample_idx"]), f, p)
        print(f"  Peluang Eve lolos : ≈ {p_miss * 100:.2f}% "
              f"(QBER sampel {len(result['sample_idx'])} bit ≤ {QBER_THRESHOLD * 100:.0f}%)")


# ──────────────────────────────────────────────
#  PROTOKOL E91
# ──────────────────────────────────────────────

def quantum_correlation(theta_a: float, theta_b: float) -> float:
    """Korelasi kuantum pasangan singlet: E(a,b) = -cos(a - b)."""
    return -math.cos(math.radians(theta_a - theta_b))


def measure_entangled(theta_a: float, theta_b: float, intercepted: bool = False,
                      noise: float = 0.0, rng: random.Random | None = None) -> tuple[int, int]:
    """
    Ukur satu pasangan singlet. Bit 0 ↔ spin +1, bit 1 ↔ spin −1.

    Tanpa Eve : P(bit sama) = sin²((a−b)/2), sehingga E(a,b) = −cos(a−b).
    Dengan Eve: Eve mengukur pasangan lalu mengirim keadaan produk (partikel A
                searah λ, partikel B berlawanan arah λ+π, λ acak). Rata-rata
                atas λ menghasilkan E(a,b) = −½·cos(a−b) → |S| ≈ √2 < 2.
    """
    rng = rng or random.Random()
    if intercepted:
        lam = rng.random() * 2 * math.pi
        a = 0 if rng.random() < math.cos((math.radians(theta_a) - lam) / 2) ** 2 else 1
        b = 0 if rng.random() < math.cos((math.radians(theta_b) - lam - math.pi) / 2) ** 2 else 1
    else:
        a = rng.randint(0, 1)
        p_same = math.sin(math.radians(theta_a - theta_b) / 2) ** 2
        b = a if rng.random() < p_same else 1 - a

    if rng.random() < noise:
        b ^= 1
    return a, b


def chsh(pairs: list[dict]) -> dict:
    """
    Hitung S = E(0,45) − E(0,135) + E(90,45) + E(90,135) dari data.

    Mengembalikan S, ketidakpastian statistik (sigma), dan rincian tiap suku.
    S bernilai None jika ada kombinasi sudut dengan sampel < 2 — tidak memakai
    nilai teoretis sebagai pengganti.
    """
    terms = []
    for ta, tb, sign in CHSH_TERMS:
        samples = [(p["a"], p["b"]) for p in pairs
                   if p["theta_a"] == ta and p["theta_b"] == tb]
        n = len(samples)
        e = sum(1 if a == b else -1 for a, b in samples) / n if n else None
        terms.append({"theta_a": ta, "theta_b": tb, "sign": sign, "n": n, "E": e,
                      "theory": quantum_correlation(ta, tb)})

    if any(t["n"] < 2 for t in terms):
        return {"S": None, "sigma": None, "terms": terms}

    s = sum(t["sign"] * t["E"] for t in terms)
    sigma = math.sqrt(sum(max(1 - t["E"] ** 2, 1 / t["n"]) / t["n"] for t in terms))
    return {"S": s, "sigma": sigma, "terms": terms}


def e91(n_pairs: int = 900, eve_fraction: float = 0.0, noise: float = 0.0,
        rng: random.Random | None = None) -> dict:
    """
    Simulasi protokol E91.

    Parameter
    ---------
    n_pairs       : jumlah pasangan foton terjalin
    eve_fraction  : porsi pasangan yang disadap Eve (0..1)
    noise         : peluang bit-flip pada sisi Bob (0..1)
    rng           : generator acak (untuk hasil yang bisa diulang)
    """
    rng = rng or random.Random()
    pairs = []
    for _ in range(n_pairs):
        ta = rng.choice(ALICE_ANGLES)
        tb = rng.choice(BOB_ANGLES)
        intercepted = rng.random() < eve_fraction
        a, b = measure_entangled(ta, tb, intercepted, noise, rng)
        if ta == tb:
            role = "key"
        elif ta in (0, 90) and tb in (45, 135):
            role = "chsh"
        else:
            role = "discard"
        pairs.append({"theta_a": ta, "theta_b": tb, "a": a, "b": b,
                      "role": role, "intercepted": intercepted})

    key_pairs = [p for p in pairs if p["role"] == "key"]
    alice_key = [p["a"] for p in key_pairs]
    bob_key = [1 - p["b"] for p in key_pairs]   # Bob membalik bit (antikorelasi)

    stats = chsh([p for p in pairs if p["role"] == "chsh"])
    s, sigma = stats["S"], stats["sigma"]
    q_est = None if s is None else max(0.0, (1 - abs(s) / TSIRELSON) / 2)

    if s is None:
        verdict = "insufficient"
    elif abs(s) <= 2:
        verdict = "classical"
    elif abs(s) - 2 < 2 * sigma:
        verdict = "inconclusive"
    elif q_est > QBER_THRESHOLD:
        verdict = "high_qber"
    else:
        verdict = "secure"

    return {
        "pairs": pairs,
        "S": s,
        "sigma": sigma,
        "terms": stats["terms"],
        "qber_est": q_est,
        "verdict": verdict,
        "accepted": verdict == "secure",
        "alice_key": alice_key,
        "bob_key": bob_key,
        "eve_fraction": eve_fraction,
        "noise": noise,
    }


def print_e91(result: dict, show: int = 10) -> None:
    """Menampilkan hasil simulasi E91 ke terminal."""
    pairs = result["pairs"]
    marker = {"key": "🔑 kunci", "chsh": "S  uji Bell", "discard": "·  dibuang"}

    subsection(f"Pasangan foton terjalin ({min(show, len(pairs))} pertama)")
    print(f"  {'#':<5}{'θ_Alice':>8}{'θ_Bob':>8}{'A':>5}{'B':>5}   Peran")
    print(f"  {'-' * 46}")
    for i, p in enumerate(pairs[:show]):
        print(f"  {i + 1:<5}{p['theta_a']:>7}°{p['theta_b']:>7}°"
              f"{p['a']:>5}{p['b']:>5}   {marker[p['role']]}")
    if len(pairs) > show:
        print(f"  ... ({len(pairs) - show} pasangan lainnya)")

    subsection("Uji Ketidaksetaraan Bell (CHSH)")
    print(f"  {'Suku':<18}{'N':>6}{'E terukur':>12}{'E teori':>10}")
    for t in result["terms"]:
        sign = "+" if t["sign"] > 0 else "−"
        label = f"{sign} E({t['theta_a']:>2}°,{t['theta_b']:>3}°)"
        e_str = "-" if t["E"] is None else f"{t['E']:+.3f}"
        print(f"  {label:<18}{t['n']:>6}{e_str:>12}{t['theory']:>+10.3f}")

    s, sigma = result["S"], result["sigma"]
    print()
    if s is None:
        print("  Nilai S           : - (data tidak lengkap)")
    else:
        print(f"  Nilai S terukur   : {s:+.4f} ± {sigma:.4f}")
    print(f"  |S| kuantum ideal : {TSIRELSON:.4f}  (2√2)")
    print("  Batas klasik      : |S| ≤ 2")
    if s is not None:
        scale = 3.0
        width = 36
        fill = int(min(abs(s), scale) / scale * width)
        bar = list("█" * fill + "░" * (width - fill))
        mark = round(2 / scale * width)
        bar[min(mark, width - 1)] = "│"
        print(f"  [{''.join(bar)}] |S| = {abs(s):.2f}   (│ = batas klasik)")
        print(f"  QBER terduga dari S: {result['qber_est'] * 100:.1f}%")
        if abs(s) > TSIRELSON:
            print("  Catatan: |S| > 2√2 tidak mungkin secara fisika; nilai ini muncul karena\n"
                  "           fluktuasi statistik sampel terbatas (lihat ± σ).")

    v = result["verdict"]
    if v == "insufficient":
        print("\n  ⚠  Data uji CHSH tidak lengkap — tambah jumlah pasangan.")
    elif v == "classical":
        print(f"\n  ⚠  Bell TIDAK terlanggar (|S| = {abs(s):.3f} ≤ 2). "
              "Entanglement kemungkinan rusak oleh penyadap — kunci DIBUANG.")
    elif v == "inconclusive":
        print(f"\n  ⚠  Belum meyakinkan: |S| = {abs(s):.3f} ± {sigma:.3f} masih dalam 2σ "
              "dari batas klasik. Kunci tidak dipakai — tambah jumlah pasangan.")
    elif v == "high_qber":
        print(f"\n  ⚠  Bell terlanggar, tetapi QBER terduga {result['qber_est'] * 100:.1f}% "
              f"> {QBER_THRESHOLD * 100:.0f}% — kunci DIBUANG.")
    else:
        print(f"\n  ✓  Bell terlanggar (|S| = {abs(s):.3f} ± {sigma:.3f} > 2). "
              "Entanglement utuh — kunci diterima.")

    subsection("Kunci")
    a_key, b_key = result["alice_key"], result["bob_key"]
    if result["accepted"]:
        print(f"  Panjang kunci     : {len(a_key)} bit")
        print_key("Kunci Alice", a_key)
    else:
        print("  (kunci dibuang)")

    subsection("Info simulator (tidak diketahui Alice & Bob)")
    intercepted = sum(1 for p in pairs if p["intercepted"])
    key_err = sum(1 for x, y in zip(a_key, b_key) if x != y)
    f, p = result["eve_fraction"], result["noise"]
    print(f"  Pasangan disadap  : {intercepted} dari {len(pairs)}")
    print_key_comparison(a_key, b_key)
    rate = f" ({key_err / len(a_key) * 100:.1f}%)" if a_key else ""
    print(f"  Error di kunci    : {key_err} dari {len(a_key)} bit{rate}")
    print(f"  |S| teoretis      : {TSIRELSON * (1 - f / 2) * (1 - 2 * p):.3f}")


# ──────────────────────────────────────────────
#  MAIN
# ──────────────────────────────────────────────

def _fraction(value: str) -> float:
    x = float(value)
    if not 0.0 <= x <= 1.0:
        raise argparse.ArgumentTypeError("harus di antara 0 dan 1")
    return x


def main() -> None:
    # Pastikan karakter Unicode (═, ↕, 🔑) bisa dicetak walau output dialihkan
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Simulasi protokol QKD BB84 dan E91.")
    parser.add_argument("--bits", type=int, default=64, help="jumlah foton BB84 (default 64)")
    parser.add_argument("--pairs", type=int, default=900, help="jumlah pasangan E91 (default 900)")
    parser.add_argument("--eve", type=_fraction, default=1.0,
                        help="porsi foton/pasangan yang disadap pada skenario 'dengan Eve' (0..1, default 1)")
    parser.add_argument("--noise", type=_fraction, default=0.0,
                        help="peluang bit-flip saluran (0..1, default 0)")
    parser.add_argument("--seed", type=int, default=None, help="benih acak agar hasil bisa diulang")
    args = parser.parse_args()

    rng = random.Random(args.seed)

    separator("PROTOKOL BB84  (tanpa Eve)")
    print_bb84(bb84(args.bits, 0.0, args.noise, rng))

    separator(f"PROTOKOL BB84  (dengan Eve, {args.eve * 100:.0f}% foton disadap)")
    print_bb84(bb84(args.bits, args.eve, args.noise, rng))

    separator("PROTOKOL E91  (tanpa Eve)")
    print_e91(e91(args.pairs, 0.0, args.noise, rng))

    separator(f"PROTOKOL E91  (dengan Eve, {args.eve * 100:.0f}% pasangan disadap)")
    print_e91(e91(args.pairs, args.eve, args.noise, rng))

    separator("PERBANDINGAN BB84 vs E91")
    tabel = [
        ("Sumber kunci",       "Basis acak Alice",       "Entanglement kuantum"),
        ("Deteksi penyadap",   "QBER sampel > ~11%",     "Uji Bell (|S| ≤ 2)"),
        ("Jaminan keamanan",   "No-cloning theorem",     "Ketidaksetaraan Bell"),
        ("Saluran kuantum",    "1 (Alice → Bob)",        "2 (sumber → A & B)"),
        ("Efisiensi sifting",  "≈ 50%",                  "≈ 22% (2/9)"),
        ("Intercept-resend",   "QBER ≈ 25%",             "|S| ≈ √2, QBER ≈ 25%"),
        ("Status praktis",     "Banyak diterapkan",      "Riset & eksperimen"),
    ]
    print()
    print(f"  {'Aspek':<20} {'BB84':<24} {'E91'}")
    print(f"  {'─' * 66}")
    for row in tabel:
        print(f"  {row[0]:<20} {row[1]:<24} {row[2]}")
    print()


if __name__ == "__main__":
    main()