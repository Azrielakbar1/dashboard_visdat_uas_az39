"""
04_poster.py
Membuat poster A3 (data story) dari angka di output/metrics.json.
Layout 5 bagian berurutan: 1 Hook, 2 Masalah, 3 Visual Utama, 4 Key Insights, 5 Impact & Recommendation
(sesuai poster/wireframe/Layout_Poster_A3_berlabel.pdf dan ketentuan UAS).

Output: poster/poster_A3.html  (sumber desain, bisa dibuka di browser)
        poster/charts/*.svg    (grafik khusus poster, huruf lebih besar)
        poster/Poster_A3_GalonAZ39.pdf dan .png (300 dpi), dirender dengan Microsoft Edge/Chrome headless
        (atau Playwright jika terpasang)

Jalankan dari folder utama project:  python scripts/04_poster.py
"""
from pathlib import Path
import shutil
import subprocess
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "dashboard"))
import data_utils as du  # noqa: E402

POSTER = ROOT / "poster"
PCH = POSTER / "charts"
PCH.mkdir(parents=True, exist_ok=True)
W = du.WARNA
R, F = du.fmt_des, du.fmt_ribu
df = du.load_data()
M = du.load_metrics()
k, i1, i2, i3, i4, i5 = M["kpi"], M["i1"], M["i2"], M["i3"], M["i4"], M["i5"]

tersedia = {f.name for f in font_manager.fontManager.ttflist}
FONT = next((f for f in ["Inter", "Segoe UI", "DejaVu Sans"] if f in tersedia), "DejaVu Sans")
plt.rcParams.update({
    "font.family": FONT, "font.size": 15, "axes.edgecolor": W["grid"],
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "xtick.color": W["teks"], "ytick.color": W["teks2"], "svg.fonttype": "path",
})
UK = (4.6, 2.5)  # ukuran grafik kartu insight (layout 2 x 2)


def simpan(fig, nama):
    fig.savefig(PCH / f"{nama}.svg", bbox_inches="tight", transparent=True)
    plt.close(fig)


# --- grafik insight 2: galon vs omzet (indeks Paruh 1 = 100)
fig, ax = plt.subplots(figsize=UK)
for xi, (lbl, c) in enumerate([("Galon terjual", i2["chg_galon"]), ("Omzet", i2["chg_omzet"])]):
    warna = W["AZ"] if c > 0 else W["bocor"]
    ax.bar(xi - 0.21, 100, 0.38, color=W["abu"])
    ax.bar(xi + 0.21, 100 + c, 0.38, color=warna)
    ax.text(xi - 0.21, 101.5, "P1", ha="center", fontsize=13, color=W["teks2"])
    ax.text(xi + 0.27, 100 + c + 1.5, f"{'+' if c > 0 else ''}{R(c)}%", ha="center", fontsize=18,
            color=warna, fontweight="bold")
ax.set_xticks([0, 1], ["Galon terjual", "Omzet"], fontsize=16)
ax.set_ylim(75, 121); ax.set_yticks([])
ax.tick_params(bottom=False)
simpan(fig, "p2_galon_omzet")

# --- grafik insight 3: per hari
ph = du.per_hari(df)
fig, ax = plt.subplots(figsize=UK)
singkat = {"Senin": "Sen", "Selasa": "Sel", "Rabu": "Rab", "Kamis": "Kam", "Jumat": "Jum",
           "Sabtu": "Sab", "Minggu": "Min"}
ax.bar([singkat[h] for h in ph["nama_hari"]], ph["pct_belum"], width=0.66,
       color=[W["bocor"] if h == "Sabtu" else W["abu"] for h in ph["nama_hari"]])
for xi, (h, v) in enumerate(zip(ph["nama_hari"], ph["pct_belum"])):
    if h == "Sabtu":
        ax.text(xi, v + 1.5, f"{R(v)}%", ha="center", fontsize=20, fontweight="bold", color=W["bocor"])
    else:
        ax.text(xi, v + 1.5, f"{R(v, 0)}", ha="center", fontsize=13, color=W["teks2"])
ax.set_ylim(0, 56); ax.set_yticks([]); ax.tick_params(bottom=False, labelsize=14)
simpan(fig, "p3_per_hari")

# --- grafik insight 4: top 10 pelanggan
tp = du.top_pelanggan(df).iloc[::-1]
fig, ax = plt.subplots(figsize=(3.9, 3.0))
ax.barh(tp["kode_pelanggan"], tp["belum"], height=0.7,
        color=[W["navy"]] * (len(tp) - 1) + [W["bocor"]])
for yi, v in enumerate(tp["belum"]):
    ax.text(v + 1, yi, str(v), va="center", fontsize=15,
            color=W["bocor"] if yi == len(tp) - 1 else W["teks"], fontweight="bold" if yi == len(tp) - 1 else "normal")
ax.set_xlim(0, tp["belum"].max() * 1.15); ax.set_xticks([])
ax.tick_params(left=False, labelsize=15)
ax.spines["bottom"].set_visible(False)
simpan(fig, "p4_top10")

# --- grafik insight 5: karyawan
pk = du.per_karyawan_tukar(df)
fig, ax = plt.subplots(figsize=UK)
mx = pk["pct_belum"].max()
ax.bar(pk["kode_karyawan"], pk["pct_belum"], width=0.55,
       color=[W["bocor"] if v == mx else W["abu"] for v in pk["pct_belum"]])
for xi, v in enumerate(pk["pct_belum"]):
    ax.text(xi, v + 0.6, f"{R(v)}%", ha="center", fontsize=20 if v == mx else 15,
            fontweight="bold" if v == mx else "normal", color=W["bocor"] if v == mx else W["teks"])
ax.set_ylim(0, 23); ax.set_yticks([]); ax.tick_params(bottom=False, labelsize=16)
simpan(fig, "p5_karyawan")

# --- unit chart: 100 galon (largest remainder agar total tepat 100)
tot = k["total_galon"]
parts = {"kembali": tot - k["galon_belum_kembali"], "pinjam": i1["blm_pinjam"], "tukar": i1["blm_tukar"]}
raw = {a: v / tot * 100 for a, v in parts.items()}
unit = {a: int(v) for a, v in raw.items()}
for a in sorted(raw, key=lambda a: raw[a] - unit[a], reverse=True)[: 100 - sum(unit.values())]:
    unit[a] += 1
urut = ["pinjam"] * unit["pinjam"] + ["tukar"] * unit["tukar"] + ["kembali"] * unit["kembali"]
kelas = {"pinjam": "g-pinjam", "tukar": "g-tukar", "kembali": "g-kembali"}
ikon = "".join(f'<svg class="g {kelas[u]}" viewBox="0 0 24 34"><use href="#galon"/></svg>' for u in urut)
per_ikon = R(tot / 100, 0)

svg = {n: (PCH / f"{n}.svg").read_text(encoding="utf-8") for n in
       ["p2_galon_omzet", "p3_per_hari", "p4_top10", "p5_karyawan"]}
for n in svg:  # buang deklarasi XML agar bisa disisipkan inline
    s = svg[n]
    svg[n] = s[s.find("<svg"):]

TUKAR_MUDA = "#F6B48A"
KEMBALI_MUDA = "#A9CDEB"

html = f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8">
<title>Poster A3 - Perputaran Galon Depo AZ-39</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Poppins:wght@600;700&display=swap" rel="stylesheet">
<style>
@page {{ size: 297mm 420mm; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1123px; height: 1587px; }}
body {{ font-family: 'Inter', 'Segoe UI', sans-serif; color: {W['teks']}; background: {W['latar']};
        -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.poster {{ width: 1123px; height: 1587px; display: flex; flex-direction: column; overflow: hidden; }}
h1, h2, h3, .num, .big {{ font-family: 'Poppins', 'Inter', 'Segoe UI', sans-serif; }}
.sec {{ padding: 0 52px; }}
.lbl-sec {{ font-size: 15px; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: {W['bocor']}; }}

/* ---------- 1. hook ---------- */
.hero {{ background: {W['navy']}; color: white; padding: 24px 52px 36px; position: relative; }}
.hero::after {{ content: ""; position: absolute; left: 0; right: 0; bottom: -1px; height: 30px;
  background: {W['latar']}; clip-path: path('M0 30 C 180 0, 380 0, 560 16 S 940 36, 1123 6 L1123 30 Z'); }}
.kicker {{ font-size: 16px; color: #9CC9EC; font-weight: 600; }}
.hero-grid {{ display: grid; grid-template-columns: 1fr 410px; gap: 34px; align-items: end; margin-top: 6px; }}
.hero h1 {{ font-size: 120px; line-height: 0.9; font-weight: 700; letter-spacing: -3px; }}
.hero h1 .o {{ color: {W['bocor']}; }}
.hero h1 .s {{ font-size: 64px; letter-spacing: -1px; }}
.hero .h1b {{ font-family: 'Poppins', 'Segoe UI', sans-serif; font-size: 42px; line-height: 1.05; font-weight: 700; margin-top: 12px; max-width: 520px; }}
.hero .lead {{ font-size: 19px; line-height: 1.5; color: #D6E7F5; }}
.hero .lead b {{ color: white; }}

/* ---------- 2. masalah + KPI ---------- */
.problem {{ display: grid; grid-template-columns: 380px 1fr; gap: 26px; align-items: center; margin-top: 6px; }}
.problem h2 {{ font-size: 24px; color: {W['navy']}; margin: 2px 0 4px; }}
.problem p {{ font-size: 16px; line-height: 1.45; }}
.kpis {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }}
.kpi {{ background: white; border: 1px solid {W['grid']}; border-top: 4px solid {W['AZ']}; border-radius: 10px; padding: 8px 12px 9px; }}
.kpi .num {{ font-size: 31px; font-weight: 700; color: {W['navy']}; line-height: 1.1; }}
.kpi.alert {{ border-top-color: {W['bocor']}; }}
.kpi.alert .num {{ color: {W['bocor']}; }}
.kpi .lbl {{ font-size: 15px; color: {W['teks2']}; line-height: 1.3; margin-top: 2px; }}

/* ---------- 3. visual utama ---------- */
.main {{ margin-top: 12px; display: grid; grid-template-columns: 1fr 400px; gap: 26px; align-items: stretch; }}
.main-vis {{ background: white; border: 1px solid {W['grid']}; border-radius: 16px; padding: 14px 22px 12px; }}
.main-vis h2 {{ font-size: 23px; color: {W['navy']}; line-height: 1.2; margin: 2px 0 10px; }}
.units {{ display: grid; grid-template-columns: repeat(25, 1fr); gap: 7px 7px; }}
.g {{ width: 100%; height: auto; display: block; }}
.g-kembali {{ fill: {KEMBALI_MUDA}; }}
.g-pinjam {{ fill: {W['bocor']}; }}
.g-tukar {{ fill: {TUKAR_MUDA}; }}
.leg {{ display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 16px; margin-top: 12px; }}
.leg span::before {{ content: ""; display: inline-block; width: 12px; height: 12px; border-radius: 3px;
                     margin-right: 6px; vertical-align: -1px; background: var(--c); }}
.leg .note {{ color: {W['teks2']}; flex-basis: 100%; font-size: 15px; }}
.leg .note::before {{ display: none; }}
.main-side {{ background: white; border: 1px solid {W['grid']}; border-left: 6px solid {W['bocor']}; border-radius: 16px; padding: 12px 18px; display: flex; flex-direction: column; gap: 7px; }}
.main-side h3 {{ font-size: 22px; color: {W['navy']}; line-height: 1.15; }}
.part {{ display: grid; grid-template-columns: 78px 1fr; gap: 10px; align-items: start; }}
.part .big {{ font-size: 36px; font-weight: 700; line-height: 1; }}
.part .t {{ font-size: 16px; line-height: 1.4; }}
.part .t b {{ color: {W['navy']}; }}
.side-act {{ font-size: 16px; color: {W['navy']}; font-weight: 700; margin-top: auto; border-top: 1px dashed {W['grid']}; padding-top: 8px; }}
.side-act::before, .card .act::before {{ content: "Aksi: "; color: {W['bocor']}; }}

/* ---------- 4. key insights (2 x 2) ---------- */
.ins-title {{ display: flex; justify-content: space-between; align-items: baseline; margin: 16px 0 8px; }}
.ins-title h2 {{ font-size: 25px; color: {W['navy']}; }}
.ins-title span {{ font-size: 15px; color: {W['teks2']}; }}
.ins-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
.card {{ background: white; border-radius: 14px; border: 1px solid {W['grid']}; padding: 10px 16px 10px; }}
.card .head {{ display: flex; align-items: baseline; gap: 12px; border-bottom: 1px solid {W['grid']}; padding-bottom: 6px; }}
.card .tag {{ font-size: 15px; font-weight: 700; color: {W['bocor']}; white-space: nowrap; }}
.card .num {{ font-size: 30px; font-weight: 700; color: {W['navy']}; line-height: 1.05; }}
.card .num small {{ font-size: 17px; color: {W['teks2']}; font-weight: 600; }}
.card .body {{ display: grid; grid-template-columns: 1fr 200px; gap: 12px; align-items: center; margin-top: 8px; }}
.card p {{ font-size: 16px; line-height: 1.32; }}
.card .act {{ font-size: 16px; color: {W['navy']}; margin-top: 6px; font-weight: 700; }}
.card .chart svg {{ width: 100%; height: auto; display: block; }}

/* ---------- 5. impact & recommendation ---------- */
.rec {{ margin: 14px 52px 0; background: white; border-radius: 16px; border: 2px solid {W['navy']}; padding: 12px 20px 14px; }}
.rec-head {{ display: flex; gap: 22px; align-items: baseline; }}
.rec h2 {{ font-size: 24px; color: {W['navy']}; white-space: nowrap; }}
.rec .impact {{ font-size: 16px; }}
.rec .impact b {{ color: {W['bocor']}; font-family: 'Poppins', 'Segoe UI', sans-serif; font-size: 21px; }}
.rec-grid {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; margin-top: 6px; }}
.rec-item h3 {{ font-size: 17px; color: {W['navy']}; line-height: 1.25; margin-bottom: 4px; }}
.rec-item p {{ font-size: 16px; line-height: 1.3; }}
.rec-item .ico {{ font-size: 17px; margin-right: 4px; }}

footer {{ margin-top: auto; padding: 12px 52px 16px; background: {W['navy']}; color: #D6E7F5;
          font-size: 15px; display: flex; justify-content: space-between; align-items: center; }}
footer b {{ color: white; font-size: 16px; }}
</style></head>
<body>
<svg width="0" height="0" style="position:absolute">
  <symbol id="galon" viewBox="0 0 24 34">
    <rect x="8.5" y="0" width="7" height="3.2" rx="1"/>
    <path d="M9.5 3.2h5v2.6c0 .8 4.8 1.3 6.3 3.6 .9 1.3 1.2 2.4 1.2 3.6v17.4c0 2-1.6 3.6-3.6 3.6H4.6C2.6 34 1 32.4 1 30.4V13c0-1.2.3-2.3 1.2-3.6 1.5-2.3 6.3-2.8 6.3-3.6z"/>
  </symbol>
</svg>
<div class="poster">

<!-- 1. HOOK -->
<section class="hero">
  <div class="kicker">Perputaran Galon Pelanggan Depo Air Isi Ulang AZ-39 &nbsp;|&nbsp; {F(k['total_pesanan'])} transaksi, 20 Februari sampai 3 April 2025</div>
  <div class="hero-grid">
    <div>
      <h1><span class="o">{F(k['galon_belum_kembali'])}</span> <span class="s">galon</span></h1>
      <div class="h1b">keluar dari depo dan belum pulang.</div>
    </div>
    <p class="lead">Itu <b>{R(k['pct_belum_kembali'])}%</b> dari {F(k['total_galon'])} galon yang terjual selama {k['jumlah_hari']} hari.
    Data menunjukkan kebocoran ini datang dari <b>dua sumber berbeda</b>, dan sebagian besar bisa ditutup dengan pencatatan sederhana.</p>
  </div>
</section>

<!-- 2. MASALAH -->
<section class="sec problem">
  <div>
    <div class="lbl-sec">Masalah</div>
    <h2>Galon depo tidak tercatat</h2>
    <p>Pesanan dicatat di buku manual. Galon pinjaman keluar tanpa catatan saldo, jadi pemilik tidak tahu siapa memegang galon depo.</p>
  </div>
  <div class="kpis">
    <div class="kpi"><div class="num">{F(k['total_pesanan'])}</div><div class="lbl">total pesanan</div></div>
    <div class="kpi"><div class="num">{F(k['total_galon'])}</div><div class="lbl">galon terjual</div></div>
    <div class="kpi"><div class="num">{R(k['rata_galon_per_transaksi'], 2)}</div><div class="lbl">galon per transaksi</div></div>
    <div class="kpi alert"><div class="num">{R(k['pct_belum_kembali'])}%</div><div class="lbl">galon belum kembali</div></div>
    <div class="kpi"><div class="num">{F(k['galon_dipinjamkan'])}</div><div class="lbl">galon dipinjamkan depo</div></div>
  </div>
</section>

<!-- 3. VISUAL UTAMA -->
<section class="sec main">
  <div class="main-vis">
    <div class="lbl-sec">Visual utama</div>
    <h2>Dari 100 galon yang keluar, {unit['pinjam'] + unit['tukar']} tidak kembali</h2>
    <div class="units">{ikon}</div>
    <div class="leg">
      <span style="--c:{W['bocor']}">Belum kembali, galon pinjaman: {unit['pinjam']}</span>
      <span style="--c:{TUKAR_MUDA}">Belum kembali, kurang saat tukar: {unit['tukar']}</span>
      <span style="--c:{KEMBALI_MUDA}">Kembali: {unit['kembali']}</span>
      <span class="note">Satu ikon mewakili sekitar {per_ikon} galon.</span>
    </div>
  </div>
  <div class="main-side">
    <div class="lbl-sec">Insight 1, kontribusi</div>
    <h3>Dua masalah, bukan satu</h3>
    <div class="part"><div class="big" style="color:{W['bocor']}">{i1['blm_pinjam']}</div>
      <div class="t"><b>galon pinjaman, {R(i1['pct_blm_dari_pinjam'])}%.</b> {R(i1['pct_pinjam_lama'])}% dipinjam pelanggan lama,
      {i1['pelanggan_pinjam_berulang']} pelanggan meminjam berulang, {i1['top_peminjam']} sampai {i1['top_peminjam_kali']} kali.</div></div>
    <div class="part"><div class="big" style="color:#D9824A">{i1['blm_tukar']}</div>
      <div class="t"><b>galon kurang saat tukar, {R(i1['pct_blm_dari_tukar'])}%.</b> Galon kosong tidak selalu dihitung di kasir.</div></div>
    <div class="side-act">buku saldo pinjaman, pinjam lagi hanya jika yang lama kembali.</div>
  </div>
</section>

<!-- 4. KEY INSIGHTS -->
<section class="sec">
  <div class="ins-title"><h2>Empat temuan lain dari data yang sama</h2>
  <span>Angka sama dengan dashboard, laporan, dan PPT</span></div>
  <div class="ins-grid">
    <div class="card">
      <div class="head"><div class="tag">Insight 2, tren</div>
        <div class="num">+{R(i2['chg_galon'])}% <small>galon</small> &nbsp;{R(i2['chg_omzet'])}% <small>omzet</small></div></div>
      <div class="body"><div>
        <p>Paruh kedua lebih ramai, tetapi pendapatan turun. Porsi VIT dan CLEO
        yang harganya ±{R(i2['rasio_harga'])}x AZ turun dari {R(i2['premium_p1'])}% ke {R(i2['premium_p2'])}%, bertepatan dengan Ramadan.</p>
        <div class="act">pantau omzet AZ, VIT, CLEO tiap minggu.</div>
      </div><div class="chart">{svg['p2_galon_omzet']}</div></div>
    </div>

    <div class="card">
      <div class="head"><div class="tag">Insight 3, anomali</div>
        <div class="num">{R(i3['pct_sabtu'])}% <small>bocor tiap Sabtu</small></div></div>
      <div class="body"><div>
        <p>Hampir 2 kali hari lain yang {R(i3['pct_hari_lain'])}%, terjadi di {i3['sabtu_di_atas']} dari {i3['jumlah_sabtu']} Sabtu.
        Sabtu menyumbang {R(i3['pct_blm_dari_sabtu'])}% seluruh galon belum kembali.</p>
        <div class="act">catat Sabtu, tagih Senin, pembeli sekali bayar jaminan galon.</div>
      </div><div class="chart">{svg['p3_per_hari']}</div></div>
    </div>

    <div class="card">
      <div class="head"><div class="tag">Insight 4, konsentrasi</div>
        <div class="num">{R(i4['pct_blm_top10'])}% <small>ditahan 10 pelanggan</small></div></div>
      <div class="body"><div>
        <p>{R(i4['pct_pelanggan_top10'])}% pelanggan memegang hampir separuh galon yang belum kembali.
        {i4['top1_kode']} sendiri menahan {i4['top1_blm']} galon. Mereka juga pembeli terbesar dengan {R(i4['pct_galon_top10'])}% galon.</p>
        <div class="act">rekonsiliasi saldo galon pelanggan inti tiap minggu.</div>
      </div><div class="chart">{svg['p4_top10']}</div></div>
    </div>

    <div class="card">
      <div class="head"><div class="tag">Insight 5, gap SOP</div>
        <div class="num">{R(i5['gap_pp'])} poin <small>gap antar karyawan</small></div></div>
      <div class="body"><div>
        <p>Pada transaksi tukar biasa, K02 {R(i5['k02'])}% sedangkan K01 {R(i5['k01'])}%. K03 yang bekerja sendiri tetap
        rendah di {R(i5['k03'])}%, jadi ini soal kebiasaan, bukan beban kerja.</p>
        <div class="act">hitung galon kosong tiap ganti shift atau tutup depo.</div>
      </div><div class="chart">{svg['p5_karyawan']}</div></div>
    </div>
  </div>
</section>

<!-- 5. IMPACT & RECOMMENDATION -->
<section class="rec">
  <div class="rec-head"><h2>Impact &amp; Recommendation</h2>
  <div class="impact">Lima langkah sederhana untuk memulangkan <b>{F(k['galon_belum_kembali'])}</b> galon depo.</div></div>
  <div class="rec-grid">
    <div class="rec-item"><h3><span class="ico">📒</span>Buku saldo pinjaman</h3><p>Catat pinjaman dan tenggat kembali, pinjam lagi hanya jika yang lama kembali.</p></div>
    <div class="rec-item"><h3><span class="ico">📅</span>Catat Sabtu, tagih Senin</h3><p>Fokus hari dengan kebocoran {R(i3['pct_sabtu'])}%, pembeli sekali bayar jaminan galon.</p></div>
    <div class="rec-item"><h3><span class="ico">🤝</span>Rekonsiliasi pelanggan inti</h3><p>10 pelanggan, {i4['blm_top10']} galon. Kaitkan dengan program loyalitas.</p></div>
    <div class="rec-item"><h3><span class="ico">✅</span>Hitung galon kosong per shift</h3><p>Sekitar {i5['potensi_galon']} galon lagi bisa kembali jika semua setara K01.</p></div>
    <div class="rec-item"><h3><span class="ico">📈</span>Pantau omzet AZ, VIT, CLEO</h3><p>VIT+CLEO hanya {R(i2['pct_galon_premium'])}% galon tetapi {R(i2['pct_omzet_premium'])}% omzet.</p></div>
  </div>
</section>

<footer>
  <div><b>Muhammad Azriel Akbar</b> &nbsp;|&nbsp; NIM 2410817110011 &nbsp;|&nbsp; Teknologi Informasi, Fakultas Teknik</div>
  <div>UAS Visualisasi Data 2026</div>
</footer>
</div>
</body></html>"""

out_html = POSTER / "poster_A3.html"
out_html.write_text(html, encoding="utf-8")
print("HTML:", out_html)

PNG = POSTER / "Poster_A3_GalonAZ39.png"
PDF = POSTER / "Poster_A3_GalonAZ39.pdf"


def render_playwright() -> bool:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return False
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1123, "height": 1587}, device_scale_factor=3508 / 1123)
        pg.goto(out_html.resolve().as_uri())
        pg.wait_for_timeout(1500)
        pg.screenshot(path=str(PNG), full_page=False)
        pg.pdf(path=str(PDF), width="297mm", height="420mm", print_background=True, page_ranges="1")
        b.close()
    return True


def cari_browser():
    kandidat = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    for c in kandidat:
        if Path(c).exists():
            return c
    return shutil.which("msedge") or shutil.which("google-chrome") or shutil.which("chromium")


def render_browser() -> bool:
    exe = cari_browser()
    if not exe:
        return False
    url = out_html.resolve().as_uri()
    umum = [exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=8000"]
    subprocess.run(umum + ["--window-size=1123,1587", f"--force-device-scale-factor={3508 / 1123}",
                           f"--screenshot={PNG}", url], capture_output=True, timeout=120)
    subprocess.run(umum + ["--no-pdf-header-footer", f"--print-to-pdf={PDF}", url], capture_output=True, timeout=120)
    return PNG.exists() and PDF.exists()


try:
    ok = render_playwright() or render_browser()
    print("PDF dan PNG poster tersimpan." if ok else
          "Render otomatis dilewati. Buka poster_A3.html di Chrome lalu Print > Save as PDF (A3, tanpa margin).")
except Exception as e:  # noqa: BLE001
    print("Render otomatis gagal:", e, "\nBuka poster_A3.html di Chrome lalu Print > Save as PDF (A3, tanpa margin).")
