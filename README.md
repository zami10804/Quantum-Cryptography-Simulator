# Simulator Kriptografi Kuantum (BB84 & E91)

Simulator pendidikan untuk dua protokol distribusi kunci kuantum (*Quantum Key Distribution*, QKD):

- **BB84** (Bennett & Brassard, 1984): kunci dibentuk dari foton terpolarisasi dengan basis acak.
- **E91** (Ekert, 1991): kunci dibentuk dari pasangan partikel terjalin (*entangled*), dan keamanannya diuji dengan ketidaksetaraan Bell (CHSH).

Kamu bisa mengatur jumlah foton atau pasangan, porsi yang disadap penyadap (Eve), dan noise saluran. Simulator lalu menunjukkan apakah penyadapan terdeteksi dan apakah kunci layak dipakai.

**Coba aplikasinya:** [quantum-cryptography-simulator.streamlit.app](https://quantum-cryptography-simulator.streamlit.app/)

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://quantum-cryptography-simulator.streamlit.app/)

## Fitur

- **Aplikasi web (Streamlit)** dengan tiga halaman: BB84, E91, dan Perbandingan.
- **Ringkasan hasil:** jumlah foton atau pasangan, QBER, nilai |S|, dan panjang kunci.
- **Keputusan keamanan** yang hanya memakai data yang diketahui Alice dan Bob, lengkap dengan gauge zona aman dan bahaya.
- **Tabel transmisi foton BB84** berisi basis, polarisasi, dan status setiap bit (kunci, sampel uji, atau dibuang).
- **Tabel korelasi CHSH dan daftar pasangan E91** yang bisa diurutkan.
- **Info simulator:** bagian terpisah yang menampilkan hal yang dalam praktik tidak diketahui Alice dan Bob, misalnya error tersembunyi di kunci dan jumlah foton yang disadap.
- **Seed opsional** agar hasil bisa diulang persis.
- **Unduh** kunci (.txt) dan data simulasi (.csv).
- **Versi terminal (CLI)** dengan opsi baris perintah.

## Struktur proyek

```
.
├── app.py                 # Tampilan aplikasi Streamlit
├── quantum_crypto.py      # Logika simulasi BB84 & E91 (juga bisa dijalankan sebagai CLI)
├── requirements.txt       # Dependensi Python
└── .streamlit/
    └── config.toml        # Tema warna aplikasi
```

## Menjalankan aplikasi

Butuh Python 3.10 atau lebih baru.

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

Aplikasi akan terbuka di http://localhost:8501. Untuk menghentikannya, tekan **Ctrl + C** di terminal.

Cara memakai:

1. Pilih halaman **BB84** atau **E91** di sidebar.
2. Atur jumlah foton atau pasangan, porsi penyadapan Eve, dan noise saluran.
3. Klik **Jalankan simulasi**.

Untuk E91, gunakan sekitar 900 pasangan atau lebih agar uji CHSH cukup akurat.

## Versi terminal (CLI)

```bash
python quantum_crypto.py
python quantum_crypto.py --bits 64 --pairs 900 --eve 0.5 --noise 0.02 --seed 42
python quantum_crypto.py --help
```

| Opsi | Arti | Default |
|---|---|---|
| `--bits` | Jumlah foton BB84 | 64 |
| `--pairs` | Jumlah pasangan E91 | 900 |
| `--eve` | Porsi yang disadap pada skenario "dengan Eve" (0–1) | 1.0 |
| `--noise` | Peluang bit-flip saluran (0–1) | 0.0 |
| `--seed` | Benih acak agar hasil bisa diulang | acak |

## Model simulasi

### BB84
- Alice mengirim bit acak dengan basis acak: **+** (rektilinear) atau **×** (diagonal).
- Bob mengukur dengan basis acak. Jika basisnya berbeda dari Alice, hasil ukurnya acak 50/50.
- **Sifting:** hanya bit dengan basis yang sama yang disimpan.
- **50% bit tersaring dipilih acak** sebagai sampel uji untuk menghitung QBER. Sisanya menjadi kunci.
- Kunci **dibuang** jika QBER sampel lebih dari **11%**.
- Eve melakukan serangan *intercept-resend*. Jika Eve menyadap semua foton, QBER naik ke sekitar 25%.

### E91
- Pasangan dalam keadaan singlet memiliki korelasi **E(a, b) = −cos(a − b)**.
- Sudut ukur Alice adalah 0°, 45°, dan 90°. Sudut ukur Bob adalah 45°, 90°, dan 135°.
- **Kunci** diambil dari pasangan dengan sudut sama (45°/45° dan 90°/90°). Bob membalik bitnya karena hasil keduanya berantikorelasi.
- **Uji CHSH:** S = E(0°,45°) − E(0°,135°) + E(90°,45°) + E(90°,135°).
  - Entanglement utuh memberi |S| ≈ 2√2 ≈ 2,83.
  - Batas klasik adalah |S| ≤ 2.
  - Jika Eve menyadap semua pasangan, |S| turun ke sekitar √2 ≈ 1,41.
- Kunci **diterima** hanya jika |S| > 2 + 2σ (σ = ketidakpastian statistik) dan QBER yang diperkirakan dari S ≤ 11%.

### Batasan
- Noise dimodelkan sebagai bit-flip acak.
- Tahap *error correction* dan *privacy amplification* tidak disimulasikan.
- Simulasi ini untuk tujuan pendidikan, bukan implementasi kriptografi yang aman.

## Deploy ke Streamlit Community Cloud

1. Unggah proyek ini ke repository GitHub.
2. Buka [share.streamlit.io](https://share.streamlit.io) dan masuk dengan akun GitHub.
3. Klik **Create app**, pilih repository, branch `main`, dan file `app.py`, lalu klik **Deploy**.

Setiap `git push` ke branch `main` akan memperbarui aplikasi online secara otomatis.

## Referensi

- C. H. Bennett & G. Brassard, "Quantum cryptography: Public key distribution and coin tossing", *Proceedings of IEEE International Conference on Computers, Systems and Signal Processing*, 1984.
- A. K. Ekert, "Quantum cryptography based on Bell's theorem", *Physical Review Letters* 67, 661 (1991).
- J. F. Clauser, M. A. Horne, A. Shimony & R. A. Holt, "Proposed experiment to test local hidden-variable theories", *Physical Review Letters* 23, 880 (1969).
