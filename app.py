"""
Simulator Kriptografi Kuantum (BB84 & E91) — aplikasi Streamlit.

Jalankan lokal:
    streamlit run app.py

Logika simulasi ada di quantum_crypto.py; file ini hanya tampilan.
"""

from __future__ import annotations

import random

import pandas as pd
import streamlit as st

import quantum_crypto as qc

st.set_page_config(
    page_title="Simulator Kriptografi Kuantum",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

OK, WARN, BAD = "#10b981", "#f59e0b", "#ef4444"
BLOCK = 32   # foton per blok tabel

# Warna memakai rgba agar terbaca di tema terang maupun gelap
st.markdown("""<style>
.block-container{padding-top:2.2rem;padding-bottom:3rem;max-width:100%}
.qc-brand{display:flex;align-items:center;gap:10px;margin:0 0 14px}
.qc-brand-mark{width:36px;height:36px;border-radius:10px;flex:none;display:grid;place-items:center;color:#fff;font-weight:700;font-size:17px;background:linear-gradient(135deg,#2563eb,#7c3aed)}
.qc-brand-title{font-weight:650;font-size:15px;line-height:1.25}
.qc-brand-sub{font-size:12px;opacity:.65}
.qc-kpi-label{font-size:13px;opacity:.75;font-weight:550}
.qc-kpi-value{font-size:28px;font-weight:700;letter-spacing:-.02em;line-height:1.3;font-variant-numeric:tabular-nums}
.qc-kpi-sub{font-size:12px;opacity:.6;min-height:18px}
.qc-badge{display:inline-block;font-size:12px;font-weight:600;padding:2px 10px;border-radius:999px;vertical-align:middle;margin-left:8px;background:rgba(128,128,128,.15)}
.qc-badge.ok{background:rgba(16,185,129,.16);color:#10b981}
.qc-badge.bad{background:rgba(239,68,68,.15);color:#ef4444}
.qc-legend{display:flex;gap:18px;flex-wrap:wrap;font-size:12.5px;opacity:.85;margin:0 0 12px}
.qc-legend span{display:inline-flex;align-items:center;gap:6px}
.qc-sw{width:12px;height:12px;border-radius:3px;display:inline-block;border:1px solid rgba(128,128,128,.45)}
.qc-gauge{margin:34px 0 6px}
.qc-track{position:relative;height:30px;border-radius:8px;background:rgba(128,128,128,.10);border:1px solid rgba(128,128,128,.25)}
.qc-zone{position:absolute;top:0;bottom:0}
.qc-zone.ok{background:rgba(16,185,129,.18);border-radius:7px 0 0 7px}
.qc-zone.bad{background:rgba(239,68,68,.16)}
.qc-zone.bad.first{border-radius:7px 0 0 7px}
.qc-zone.na{background:repeating-linear-gradient(45deg,transparent 0 5px,rgba(128,128,128,.28) 5px 6px);border-radius:0 7px 7px 0}
.qc-zlabel{position:absolute;left:8px;bottom:5px;font-size:10.5px;font-weight:650;opacity:.6;text-transform:uppercase;letter-spacing:.05em;white-space:nowrap}
.qc-mark{position:absolute;top:-4px;bottom:-4px;width:1px;background:currentColor;opacity:.4}
.qc-err{position:absolute;top:11px;height:8px;border-radius:4px;background:rgba(59,130,246,.22);border:1px solid #3b82f6}
.qc-pin{position:absolute;top:-6px;bottom:-6px;width:3px;margin-left:-1.5px;border-radius:2px;background:currentColor}
.qc-pinlabel{position:absolute;bottom:calc(100% + 4px);left:50%;transform:translateX(-50%);font-size:12px;font-weight:700;white-space:nowrap;padding:1px 7px;border-radius:6px;border:1px solid rgba(128,128,128,.45)}
.qc-pinlabel.l{left:0;transform:none}
.qc-pinlabel.r{left:auto;right:0;transform:none}
.qc-axis{position:relative;height:18px;margin-top:6px;font-size:11.5px;opacity:.65}
.qc-axis span{position:absolute;transform:translateX(-50%);white-space:nowrap}
.qc-tables{overflow-x:auto}
table.qc-pt{border-collapse:separate !important;border-spacing:0;table-layout:fixed;width:100%;min-width:900px;font-size:13px;margin:0 0 14px !important;border:none !important}
table.qc-pt th,table.qc-pt td{height:28px;padding:0 !important;text-align:center;border:none !important;font-variant-numeric:tabular-nums;background:transparent}
table.qc-pt thead th{font-size:10.5px;font-weight:500;opacity:.55;height:22px}
table.qc-pt tbody tr+tr td{border-top:1px solid rgba(128,128,128,.18) !important}
table.qc-pt .lbl{width:116px;text-align:left;font-size:12px;opacity:.75;font-weight:500}
table.qc-pt td.k{background:rgba(16,185,129,.16)}
table.qc-pt td.s{background:rgba(245,158,11,.17)}
table.qc-pt td.d{opacity:.4}
table.qc-pt td.herr{color:#ef4444;font-weight:800;text-decoration:underline dotted;text-underline-offset:3px}
table.qc-pt td.eve{color:#ef4444;font-weight:650}
table.qc-pt td.sk,table.qc-pt td.so{color:#10b981;font-weight:750}
table.qc-pt td.se{color:#ef4444;font-weight:800}
.qc-pol{display:inline-block;font-size:15px;line-height:1}
.qc-pol.v{transform:rotate(90deg)}.qc-pol.d{transform:rotate(-45deg)}.qc-pol.a{transform:rotate(45deg)}
.qc-key{font-family:"Source Code Pro",ui-monospace,Consolas,monospace;font-size:14px;line-height:1.9;letter-spacing:.04em;background:rgba(128,128,128,.09);border:1px solid rgba(128,128,128,.2);border-radius:8px;padding:10px 14px;min-height:44px;word-break:break-word}
.qc-key .g{display:inline-block;margin-right:.75em}
.qc-key .e{color:#ef4444;background:rgba(239,68,68,.15);border-radius:3px;font-weight:800}
.qc-key.x{text-decoration:line-through;opacity:.45}
.qc-key.empty{opacity:.6;font-family:inherit;letter-spacing:0}
.qc-kv{display:grid;grid-template-columns:auto 1fr;gap:6px 16px;margin:14px 0 10px;font-size:14px}
.qc-kv dt{opacity:.7;margin:0}
.qc-kv dd{margin:0;text-align:right;font-weight:600;font-variant-numeric:tabular-nums}
.qc-sub{font-size:12.5px;opacity:.7;margin:-6px 0 10px}
</style>""", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════
#  Komponen tampilan
# ═════════════════════════════════════════════════════════

def html(markup: str) -> None:
    st.markdown(markup, unsafe_allow_html=True)


def pct(x: float, d: int = 1) -> str:
    return f"{x * 100:.{d}f}%"


def kpi(col, label: str, value: str, sub: str = "", tone: str | None = None) -> None:
    color = {"ok": OK, "warn": WARN, "bad": BAD}.get(tone or "", "inherit")
    with col.container(border=True):
        html(f'<div class="qc-kpi-label">{label}</div>'
             f'<div class="qc-kpi-value" style="color:{color}">{value}</div>'
             f'<div class="qc-kpi-sub">{sub}</div>')


def verdict(kind: str, title: str, text: str) -> None:
    fn = {"ok": st.success, "warn": st.warning, "bad": st.error}[kind]
    icon = {"ok": ":material/verified_user:", "warn": ":material/warning:", "bad": ":material/gpp_bad:"}[kind]
    fn(f"**{title}**  \n{text}", icon=icon)


def gauge(min_v: float, max_v: float, value: float | None, zones, marks, fmt, axis0: str,
          err: float | None = None) -> None:
    """Gauge horizontal berzona. zones=[(dari, ke, kelas, label)], marks=[(posisi, label)]."""
    def pos(v: float) -> float:
        return (min(max(v, min_v), max_v) - min_v) / (max_v - min_v) * 100

    parts = ['<div class="qc-gauge"><div class="qc-track">']
    for i, (a, b, cls, label) in enumerate(zones):
        first = " first" if i == 0 else ""
        lab = f'<span class="qc-zlabel">{label}</span>' if label else ""
        parts.append(f'<div class="qc-zone {cls}{first}" style="left:{pos(a):.2f}%;width:{pos(b) - pos(a):.2f}%">{lab}</div>')
    for at, _ in marks:
        parts.append(f'<div class="qc-mark" style="left:{pos(at):.2f}%"></div>')
    if value is not None:
        if err:
            a, b = pos(value - err), pos(value + err)
            parts.append(f'<div class="qc-err" style="left:{a:.2f}%;width:{max(b - a, 0.5):.2f}%"></div>')
        p = pos(value)
        edge = " l" if p < 6 else " r" if p > 94 else ""
        parts.append(f'<div class="qc-pin" style="left:{p:.2f}%"><span class="qc-pinlabel{edge}">{fmt(value)}</span></div>')
    parts.append(f'</div><div class="qc-axis"><span style="left:0;transform:none">{axis0}</span>')
    for at, label in marks:
        parts.append(f'<span style="left:{pos(at):.2f}%">{label}</span>')
    parts.append("</div></div>")
    html("".join(parts))


def key_html(bits: list[int], ref: list[int] | None = None, empty: str = "(kosong)",
             discarded: bool = False) -> str:
    """Kunci dikelompokkan per 8 bit; bit yang berbeda dari `ref` ditandai merah."""
    if not bits:
        return f'<div class="qc-key empty">{empty}</div>'
    groups = []
    for g in range(0, len(bits), 8):
        cells = "".join(
            f'<span class="e">{b}</span>' if ref is not None and ref[g + k] != b else str(b)
            for k, b in enumerate(bits[g:g + 8])
        )
        groups.append(f'<span class="g">{cells}</span>')
    return f'<div class="qc-key{" x" if discarded else ""}">{"".join(groups)}</div>'


def grouped(bits: list[int]) -> str:
    s = qc.bits_to_str(bits)
    return " ".join(s[i:i + 8] for i in range(0, len(s), 8))


def kv(items: list[tuple[str, str]]) -> None:
    html('<dl class="qc-kv">' + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in items) + "</dl>")


def key_cards(alice: list[int], bob: list[int], accepted: bool, empty: str,
              info: list[tuple[str, str]], file_stem: str, csv_bytes: bytes) -> None:
    """Kartu kunci akhir + kartu info simulator, berdampingan."""
    left, right = st.columns(2, gap="medium")
    with left.container(border=True):
        badge = (f'<span class="qc-badge ok">{len(alice)} bit · diterima</span>' if accepted
                 else '<span class="qc-badge bad">dibuang</span>')
        html(f"<h4 style='margin:0 0 6px'>Kunci akhir {badge}</h4>")
        html('<div class="qc-sub">Kunci Alice. Gunakan ikon salin di pojok kotak untuk menyalin.</div>')
        if accepted and alice:
            st.code(grouped(alice), language=None, wrap_lines=True)
        else:
            html(key_html(alice, empty=empty, discarded=bool(alice)))
        b1, b2 = st.columns(2)
        b1.download_button("Unduh kunci (.txt)", qc.bits_to_str(alice), f"{file_stem}_kunci.txt",
                           "text/plain", icon=":material/key:", width="stretch",
                           disabled=not (accepted and alice), on_click="ignore")
        b2.download_button("Unduh data (.csv)", csv_bytes, f"{file_stem}_data.csv", "text/csv",
                           icon=":material/table:", width="stretch", on_click="ignore")
    with right.container(border=True):
        html("<h4 style='margin:0 0 6px'>Info simulator "
             "<span class='qc-badge'>tidak diketahui Alice &amp; Bob</span></h4>")
        html('<div class="qc-sub">Kunci Bob: bit yang berbeda dari kunci Alice ditandai merah.</div>')
        html(key_html(bob, ref=alice))
        kv(info)


def params_caption(p: dict, unit: str) -> None:
    seed = f" · seed {p['seed']}" if p["seed"] is not None else " · seed acak"
    st.caption(f"Hasil untuk {p['n']} {unit} · Eve {p['eve']}% · noise {p['noise']}%{seed}")


def sim_form(key: str, n_label: str, n_range: tuple[int, int, int, int], eve_label: str):
    """Form parameter di sidebar. Mengembalikan (dijalankan?, parameter)."""
    lo, hi, default, step = n_range
    keep = {"persist_state": "session"}   # nilai tetap tersimpan saat pindah halaman
    with st.sidebar.form(key, border=False):
        st.markdown("**Parameter simulasi**")
        n = st.slider(n_label, lo, hi, default, step, key=f"{key}_n", **keep)
        eve = st.slider(eve_label, 0, 100, 0, 10, format="%d%%", key=f"{key}_eve", **keep)
        noise = st.slider("Noise saluran", 0, 20, 0, 1, format="%d%%", key=f"{key}_noise",
                          help="Peluang bit-flip acak pada saluran.", **keep)
        seed = st.number_input("Seed (opsional)", min_value=0, value=None, step=1, placeholder="acak",
                               help="Isi angka agar hasil simulasi bisa diulang persis.",
                               key=f"{key}_seed", **keep)
        run = st.form_submit_button("Jalankan simulasi", type="primary",
                                    icon=":material/play_arrow:", width="stretch")
    return run, {"n": n, "eve": eve, "noise": noise, "seed": None if seed is None else int(seed)}


# ═════════════════════════════════════════════════════════
#  Halaman BB84
# ═════════════════════════════════════════════════════════

POL_CLASS = {("+", 0): "v", ("+", 1): "", ("×", 0): "d", ("×", 1): "a"}   # ↕ ↔ ↗ ↘


def bb84_status(r: dict, i: int, sample: set[int]) -> str:
    if r["alice_bases"][i] != r["bob_bases"][i]:
        return "–"
    if i in sample:
        return "✓" if r["alice_bits"][i] == r["bob_bits"][i] else "✗"
    return "K"


def bb84_table_html(r: dict) -> str:
    a_bits, a_bases, e_bases = r["alice_bits"], r["alice_bases"], r["eve_bases"]
    b_bases, b_bits = r["bob_bases"], r["bob_bits"]
    sifted, sample = set(r["sifted_idx"]), set(r["sample_idx"])
    n = len(a_bits)

    rows = [
        ("Bit Alice", lambda i: (a_bits[i], "")),
        ("Basis Alice", lambda i: (a_bases[i], "")),
        ("Foton dikirim", lambda i: (f'<span class="qc-pol {POL_CLASS[(a_bases[i], a_bits[i])]}">↔</span>', "")),
    ]
    if r["eve_fraction"] > 0:
        rows.append(("Basis Eve", lambda i: (e_bases[i] or "·", "eve" if e_bases[i] else "")))
    rows += [
        ("Basis Bob", lambda i: (b_bases[i], "")),
        ("Bit Bob", lambda i: (b_bits[i], "herr" if i in sifted and i not in sample and a_bits[i] != b_bits[i] else "")),
        ("Status", lambda i: (lambda s: (s, {"K": "sk", "✓": "so", "✗": "se"}.get(s, "")))(bb84_status(r, i, sample))),
    ]

    def col_cls(i: int) -> str:
        return "d" if i not in sifted else "s" if i in sample else "k"

    out = ['<div class="qc-tables">']
    for start in range(0, n, BLOCK):
        idx = list(range(start, min(start + BLOCK, n)))
        pad = BLOCK - len(idx)            # sel kosong agar kolom blok terakhir tidak melebar
        head = "".join(f"<th>{i + 1}</th>" for i in idx) + "<th></th>" * pad
        out.append(f'<table class="qc-pt"><thead><tr><th class="lbl">{"Foton" if start == 0 else ""}</th>{head}</tr></thead><tbody>')
        for label, fn in rows:
            cells = []
            for i in idx:
                val, extra = fn(i)
                cells.append(f'<td class="{col_cls(i)} {extra}">{val}</td>')
            out.append(f'<tr><td class="lbl">{label}</td>{"".join(cells)}{"<td></td>" * pad}</tr>')
        out.append("</tbody></table>")
    out.append("</div>")
    return "".join(out)


def bb84_dataframe(r: dict) -> pd.DataFrame:
    sample = set(r["sample_idx"])
    status_text = {"–": "dibuang", "✓": "sampel (cocok)", "✗": "sampel (error)", "K": "kunci"}
    return pd.DataFrame({
        "Foton": range(1, len(r["alice_bits"]) + 1),
        "Bit Alice": r["alice_bits"],
        "Basis Alice": r["alice_bases"],
        "Basis Eve": [e or "" for e in r["eve_bases"]],
        "Basis Bob": r["bob_bases"],
        "Bit Bob": r["bob_bits"],
        "Status": [status_text[bb84_status(r, i, sample)] for i in range(len(r["alice_bits"]))],
    })


def page_bb84() -> None:
    run, params = sim_form("bb84_form", "Jumlah foton", (0, 160, 0, 8), "Foton yang disadap Eve")
    with st.sidebar:
        st.divider()
        st.markdown("**Aturan protokol**")
        st.markdown("- Sampel uji: 50% bit tersaring, dipilih acak\n"
                    "- Ambang QBER: 11%\n"
                    "- Intercept-resend penuh: QBER ≈ 25%")
        with st.expander("Cara kerja BB84"):
            st.markdown(
                "1. Alice memilih **bit** dan **basis** acak (+ rektilinear, × diagonal), lalu mengirim foton terpolarisasi.\n"
                "2. Bob mengukur dengan basis acak. Jika basisnya beda dari Alice, hasilnya acak 50/50.\n"
                "3. Basis diumumkan publik dan hanya bit dengan basis sama yang disimpan (**sifting**).\n"
                "4. Separuh bit tersaring dibuka untuk menghitung **QBER**. Penyadapan menaikkan QBER.\n"
                "5. QBER > 11% berarti protokol dibatalkan. Jika tidak, sisa bit menjadi kunci mentah yang masih perlu "
                "error correction dan privacy amplification."
            )

    st.title("BB84")

    # Awalnya kosong (jumlah foton 0); simulasi baru berjalan setelah tombol ditekan
    if run:
        if params["n"] == 0:
            st.session_state.bb84 = None
            st.warning("Jumlah foton masih 0. Geser slider **Jumlah foton** terlebih dahulu.",
                       icon=":material/warning:")
        else:
            rng = random.Random(params["seed"])
            st.session_state.bb84 = {
                "params": params,
                "r": qc.bb84(params["n"], params["eve"] / 100, params["noise"] / 100, rng),
            }
    if not st.session_state.get("bb84"):
        st.info("Atur **Jumlah foton** dan parameter lain di sidebar, lalu klik **Jalankan simulasi**.",
                icon=":material/tune:")
        return
    p, r = st.session_state.bb84["params"], st.session_state.bb84["r"]

    params_caption(p, "foton")

    n = len(r["alice_bits"])
    sifted, sample_n = len(r["sifted_idx"]), len(r["sample_idx"])
    qber, accepted = r["qber"], r["accepted"]
    alice, bob = r["alice_key"], r["bob_key"]

    # ── KPI ──
    c = st.columns(5, gap="small")
    kpi(c[0], "Foton dikirim", str(n), f"{p['eve']}% disadap · noise {p['noise']}%")
    kpi(c[1], "Basis cocok", str(sifted), f"{pct(sifted / n, 0)} dari foton")
    kpi(c[2], "Sampel uji", str(sample_n), f"{r['sample_errors']} error ditemukan")
    kpi(c[3], "QBER sampel", "–" if qber is None else pct(qber), "ambang 11%",
        None if qber is None else "bad" if qber > qc.QBER_THRESHOLD else "ok")
    kpi(c[4], "Panjang kunci", str(len(alice) if accepted else 0),
        "bit kunci mentah" if accepted else "kunci dibuang")

    # ── Keputusan (hanya data publik) ──
    with st.container(border=True):
        html("<h4 style='margin:0 0 10px'>Hasil uji keamanan</h4>")
        if qber is None or sifted < 2:
            verdict("warn", "Data tidak cukup",
                    "Bit tersaring terlalu sedikit untuk memperkirakan QBER. Tambah jumlah foton.")
        elif not accepted:
            verdict("bad", "Penyadapan terdeteksi: kunci dibuang",
                    f"QBER sampel {pct(qber)} melebihi ambang {pct(qc.QBER_THRESHOLD, 0)}. "
                    "Kemungkinan ada penyadap atau saluran terlalu bising, sehingga protokol harus diulang.")
        else:
            text = f"QBER sampel {pct(qber)} ≤ {pct(qc.QBER_THRESHOLD, 0)}, sehingga kunci mentah diterima."
            if qber > 0:
                text += " Masih ada error, jadi perlu error correction dan privacy amplification."
            if sample_n < 20:
                verdict("warn", "Kunci diterima (sampel kecil)",
                        text + f" Sampel hanya {sample_n} bit, sehingga estimasi QBER kurang andal.")
            else:
                verdict("ok", "Saluran aman: kunci diterima", text)
        gauge(0, 0.35, qber,
              zones=[(0, qc.QBER_THRESHOLD, "ok", "aman"), (qc.QBER_THRESHOLD, 0.35, "bad", "batalkan")],
              marks=[(qc.QBER_THRESHOLD, "ambang 11%"), (0.25, "Eve penuh ≈ 25%")],
              fmt=lambda v: "QBER " + pct(v), axis0="0%")

    # ── Tabel transmisi ──
    with st.container(border=True):
        html("<h4 style='margin:0 0 8px'>Transmisi foton</h4>")
        html('<div class="qc-legend">'
             '<span><i class="qc-sw" style="background:rgba(16,185,129,.25)"></i>Bit kunci (K)</span>'
             '<span><i class="qc-sw" style="background:rgba(245,158,11,.28)"></i>Sampel uji, dibuka publik (✓ / ✗)</span>'
             '<span><i class="qc-sw"></i>Basis beda, dibuang (–)</span>'
             '<span><b style="color:#ef4444;text-decoration:underline dotted">1</b>Error tersembunyi</span>'
             '</div>')
        html(bb84_table_html(r))

    # ── Kunci ──
    key_err = sum(1 for x, y in zip(alice, bob) if x != y)
    f, nz = p["eve"] / 100, p["noise"] / 100
    info = [
        ("Foton disadap Eve", f"{sum(1 for e in r['eve_bases'] if e)} dari {n}"),
        ("Error tersisa di kunci", f"{key_err} dari {len(alice)}" + (f" ({pct(key_err / len(alice))})" if alice else "")),
        ("QBER teoretis", pct(qc.bb84_theory_qber(f, nz))),
    ]
    if f > 0 and sample_n:
        info.append(("Peluang Eve lolos sampel", "≈ " + pct(qc.bb84_pass_probability(sample_n, f, nz), 2)))
    key_cards(alice, bob, accepted, "Kunci kosong. Tambah jumlah foton.", info, "bb84",
              bb84_dataframe(r).to_csv(index=False).encode("utf-8-sig"))


# ═════════════════════════════════════════════════════════
#  Halaman E91
# ═════════════════════════════════════════════════════════

ROLE_TEXT = {"key": "Kunci", "chsh": "Uji CHSH", "discard": "Dibuang"}


def page_e91() -> None:
    run, params = sim_form("e91_form", "Jumlah pasangan", (0, 1800, 0, 90), "Pasangan yang disadap Eve")
    with st.sidebar:
        st.divider()
        st.markdown("**Aturan protokol**")
        st.markdown("- Sudut Alice: 0°, 45°, 90°\n"
                    "- Sudut Bob: 45°, 90°, 135°\n"
                    "- Kunci dari pasangan 45°/45° dan 90°/90°\n"
                    "- Aman jika |S| > 2 + 2σ dan QBER terduga ≤ 11%")
        with st.expander("Cara kerja E91"):
            st.markdown(
                "1. Sumber membuat pasangan partikel terjalin dalam keadaan **singlet**, satu dikirim ke Alice, satu ke Bob.\n"
                "2. Masing-masing mengukur pada sudut acak. Korelasinya **E(a,b) = −cos(a−b)**.\n"
                "3. Pasangan dengan sudut sama berantikorelasi sempurna. Bob membalik bitnya sehingga didapat **kunci** bersama.\n"
                "4. Pasangan a ∈ {0°, 90°}, b ∈ {45°, 135°} dipakai menghitung **S (CHSH)**. Entanglement utuh memberi |S| ≈ 2√2.\n"
                "5. Penyadap memutus entanglement sehingga |S| ≤ 2 (intercept-resend penuh: ≈ √2). Kunci lalu dibuang."
            )

    st.title("E91")

    # Awalnya kosong (jumlah pasangan 0); simulasi baru berjalan setelah tombol ditekan
    if run:
        if params["n"] == 0:
            st.session_state.e91 = None
            st.warning("Jumlah pasangan masih 0. Geser slider **Jumlah pasangan** terlebih dahulu.",
                       icon=":material/warning:")
        else:
            rng = random.Random(params["seed"])
            st.session_state.e91 = {
                "params": params,
                "r": qc.e91(params["n"], params["eve"] / 100, params["noise"] / 100, rng),
            }
    if not st.session_state.get("e91"):
        st.info("Atur **Jumlah pasangan** dan parameter lain di sidebar, lalu klik **Jalankan simulasi**. "
                "Uji CHSH butuh banyak pasangan; disarankan minimal sekitar 900.",
                icon=":material/tune:")
        return
    p, r = st.session_state.e91["params"], st.session_state.e91["r"]

    params_caption(p, "pasangan")

    pairs = r["pairs"]
    S, sigma, q_est, v = r["S"], r["sigma"], r["qber_est"], r["verdict"]
    abs_s = None if S is None else abs(S)
    counts = {k: sum(1 for x in pairs if x["role"] == k) for k in ROLE_TEXT}
    alice, bob, accepted = r["alice_key"], r["bob_key"], r["accepted"]

    # ── KPI ──
    s_tone = None if abs_s is None else "ok" if abs_s - 2 >= 2 * sigma else "bad" if abs_s <= 2 else "warn"
    c = st.columns(5, gap="small")
    kpi(c[0], "Pasangan terjalin", str(len(pairs)), f"{p['eve']}% disadap · noise {p['noise']}%")
    kpi(c[1], "Pasangan uji CHSH", str(counts["chsh"]), f"{counts['key']} kunci · {counts['discard']} dibuang")
    kpi(c[2], "|S| terukur", "–" if abs_s is None else f"{abs_s:.3f}",
        "" if sigma is None else f"± {sigma:.3f} (1σ)", s_tone)
    kpi(c[3], "QBER terduga dari S", "–" if q_est is None else pct(q_est), "ambang 11%",
        None if q_est is None else "bad" if q_est > qc.QBER_THRESHOLD else "ok")
    kpi(c[4], "Panjang kunci", str(len(alice) if accepted else 0),
        "bit kunci mentah" if accepted else "kunci dibuang")

    # ── Keputusan (hanya data publik) ──
    with st.container(border=True):
        html("<h4 style='margin:0 0 10px'>Hasil uji ketidaksetaraan Bell</h4>")
        if v == "insufficient":
            verdict("warn", "Data CHSH tidak lengkap",
                    "Ada kombinasi sudut dengan sampel kurang dari 2. Tambah jumlah pasangan.")
        elif v == "classical":
            verdict("bad", "Bell tidak terlanggar: kunci dibuang",
                    f"|S| = {abs_s:.3f} ≤ 2, sehingga korelasinya bisa dijelaskan secara klasik. "
                    "Entanglement kemungkinan dirusak oleh penyadap.")
        elif v == "inconclusive":
            verdict("warn", "Belum meyakinkan: kunci tidak dipakai",
                    f"|S| = {abs_s:.3f} ± {sigma:.3f} masih dalam 2σ dari batas klasik 2. "
                    "Tambah jumlah pasangan lalu ulangi.")
        elif v == "high_qber":
            verdict("bad", "QBER terlalu tinggi: kunci dibuang",
                    f"Bell terlanggar (|S| = {abs_s:.3f}), tetapi QBER terduga {pct(q_est)} melebihi "
                    f"{pct(qc.QBER_THRESHOLD, 0)}.")
        else:
            text = (f"|S| = {abs_s:.3f} ± {sigma:.3f} > 2, artinya ketidaksetaraan Bell terlanggar "
                    "dan entanglement utuh.")
            if q_est > 0.01:
                text += f" QBER terduga {pct(q_est)}, jadi tetap perlu error correction dan privacy amplification."
            if abs_s > qc.TSIRELSON:
                text += (" Catatan: |S| sedikit di atas 2√2 (mustahil secara fisika) karena fluktuasi "
                         "statistik sampel terbatas.")
            verdict("ok", "Entanglement utuh: kunci diterima", text)
        gauge(0, 3.2, abs_s, err=sigma,
              zones=[(0, 2, "bad", "klasik / disadap"), (2, qc.TSIRELSON, "ok", "kuantum"),
                     (qc.TSIRELSON, 3.2, "na", "")],
              marks=[(2 ** 0.5, "Eve penuh √2"), (2, "batas klasik 2"), (qc.TSIRELSON, "2√2")],
              fmt=lambda x: f"|S| = {x:.2f}", axis0="0")

    # ── CHSH & pasangan ──
    left, right = st.columns(2, gap="medium")
    with left.container(border=True):
        html("<h4 style='margin:0 0 6px'>Korelasi CHSH</h4>")
        html('<div class="qc-sub">S = E(0°,45°) − E(0°,135°) + E(90°,45°) + E(90°,135°)</div>')
        terms = pd.DataFrame([{
            "Suku": f"{'+' if t['sign'] > 0 else '−'} E({t['theta_a']}°, {t['theta_b']}°)",
            "N": t["n"],
            "E terukur": t["E"],
            "E teori": t["theory"],
            "Selisih": None if t["E"] is None else t["E"] - t["theory"],
        } for t in r["terms"]])
        st.dataframe(terms, hide_index=True, width="stretch", column_config={
            "E terukur": st.column_config.NumberColumn(format="%.3f"),
            "E teori": st.column_config.NumberColumn(format="%.3f"),
            "Selisih": st.column_config.NumberColumn(format="%+.3f"),
        })
        if S is not None:
            html(f"<div style='font-size:15px'><b>S = {S:+.3f} ± {sigma:.3f}</b>"
                 f"<span style='opacity:.65'> &nbsp;(teori −2.828)</span></div>")
    pairs_df = pd.DataFrame({
        "#": range(1, len(pairs) + 1),
        "θ Alice": [x["theta_a"] for x in pairs],
        "θ Bob": [x["theta_b"] for x in pairs],
        "Hasil A": [x["a"] for x in pairs],
        "Hasil B": [x["b"] for x in pairs],
        "Peran": [ROLE_TEXT[x["role"]] for x in pairs],
    })
    with right.container(border=True):
        html("<h4 style='margin:0 0 6px'>Pasangan terjalin</h4>")
        html(f'<div class="qc-sub">{len(pairs)} pasangan · klik judul kolom untuk mengurutkan</div>')
        st.dataframe(pairs_df, hide_index=True, width="stretch", height=260, column_config={
            "θ Alice": st.column_config.NumberColumn(format="%d°"),
            "θ Bob": st.column_config.NumberColumn(format="%d°"),
        })

    # ── Kunci ──
    key_err = sum(1 for x, y in zip(alice, bob) if x != y)
    f, nz = p["eve"] / 100, p["noise"] / 100
    info = [
        ("Pasangan disadap Eve", f"{sum(1 for x in pairs if x['intercepted'])} dari {len(pairs)}"),
        ("Error sebenarnya di kunci", f"{key_err} dari {len(alice)}" + (f" ({pct(key_err / len(alice))})" if alice else "")),
        ("|S| teoretis", f"{qc.TSIRELSON * (1 - f / 2) * (1 - 2 * nz):.3f}"),
    ]
    key_cards(alice, bob, accepted, "Tidak ada pasangan kunci. Tambah jumlah pasangan.", info, "e91",
              pairs_df.to_csv(index=False).encode("utf-8-sig"))


# ═════════════════════════════════════════════════════════
#  Halaman Perbandingan
# ═════════════════════════════════════════════════════════

def page_compare() -> None:
    st.title("Perbandingan BB84 dan E91")
    st.table(pd.DataFrame([
        ("Sumber keacakan kunci", "Bit dan basis acak yang dipilih Alice", "Hasil ukur pasangan terjalin (acak secara intrinsik)"),
        ("Deteksi penyadap", "QBER sampel > ~11%", "Uji Bell/CHSH: |S| ≤ 2"),
        ("Dasar keamanan", "Teorema no-cloning dan gangguan akibat pengukuran", "Pelanggaran ketidaksetaraan Bell (monogami entanglement)"),
        ("Saluran kuantum", "Satu arah: Alice → Bob", "Sumber → Alice dan sumber → Bob"),
        ("Efisiensi sifting", "≈ 50% (basis cocok 1/2)", "≈ 22% (sudut cocok 2/9), sebagian dipakai uji Bell"),
        ("Efek intercept-resend penuh", "QBER ≈ 25%", "|S| ≈ √2 ≈ 1.41 dan QBER kunci ≈ 25%"),
        ("Status praktis", "Banyak diterapkan (varian decoy-state)", "Riset dan eksperimen, dasar QKD device-independent"),
    ], columns=["Aspek", "BB84", "E91"]), hide_index=True)
    with st.container(border=True):
        st.markdown(
            "**Model simulasi**\n\n"
            "- **Eve** dimodelkan sebagai serangan *intercept-resend*: mengukur foton/pasangan lalu mengirim ulang.\n"
            "- **Noise saluran** dimodelkan sebagai bit-flip acak.\n"
            "- Keputusan aman/tidak aman hanya memakai data yang diketahui Alice & Bob (QBER sampel atau nilai S). "
            "Bagian *Info simulator* menampilkan hal yang dalam praktik tidak bisa mereka ketahui.\n"
            "- Tahap *error correction* dan *privacy amplification* tidak disimulasikan."
        )


# ═════════════════════════════════════════════════════════
#  Navigasi
# ═════════════════════════════════════════════════════════

with st.sidebar:
    html('<div class="qc-brand"><div class="qc-brand-mark">Q</div><div>'
         '<div class="qc-brand-title">Simulator Kriptografi Kuantum</div>'
         '<div class="qc-brand-sub">BB84 · E91</div></div></div>')
    page = st.segmented_control("Halaman", ["BB84", "E91", "Perbandingan"], default="BB84",
                                required=True, label_visibility="collapsed", width="stretch",
                                key="page")
    st.write("")

{"BB84": page_bb84, "E91": page_e91, "Perbandingan": page_compare}.get(page or "BB84", page_bb84)()

st.caption("Simulasi pendidikan distribusi kunci kuantum: BB84 (Bennett & Brassard, 1984) dan E91 (Ekert, 1991).")