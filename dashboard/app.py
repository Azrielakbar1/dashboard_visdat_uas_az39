"""
Dashboard Perputaran Galon Pelanggan Depo Air Isi Ulang AZ-39
Muhammad Azriel Akbar (2410817110011) - UAS Visualisasi Data

Jalankan dari folder utama project:
    pip install -r requirements.txt
    python scripts/01_cleaning.py
    python scripts/02_processing.py
    streamlit run dashboard/app.py
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import data_utils as du

W = du.WARNA
st.set_page_config(page_title="Dashboard Galon Depo AZ-39", page_icon="💧", layout="wide")

# ------------------------------------------------------------------ gaya
st.markdown(f"""
<style>
  .block-container {{padding-top: 3.4rem; padding-bottom: 2rem; max-width: 1400px;}}
  h1, h2, h3 {{color: {W['navy']};}}
  .judul {{font-size: 2.0rem; font-weight: 800; color: {W['navy']}; margin-bottom: 0;}}
  .subjudul {{color: {W['teks2']}; font-size: 0.98rem; margin-top: 0.1rem; margin-bottom: 0.9rem;}}
  .kpi {{background: white; border: 1px solid {W['grid']}; border-radius: 12px;
         padding: 14px 16px; height: 128px; border-top: 5px solid {W['AZ']};}}
  .kpi.alert {{border-top-color: {W['bocor']};}}
  .kpi .lbl {{font-size: 0.82rem; color: {W['teks2']}; font-weight: 600;}}
  .kpi .val {{font-size: 1.95rem; font-weight: 800; color: {W['teks']}; line-height: 1.25;}}
  .kpi.alert .val {{color: {W['bocor']};}}
  .kpi .ket {{font-size: 0.78rem; color: {W['teks2']};}}
  .ins {{background: white; border: 1px solid {W['grid']}; border-left: 6px solid {W['bocor']};
         border-radius: 10px; padding: 12px 14px; height: 100%;}}
  .ins .no {{font-size: 0.75rem; font-weight: 700; color: {W['bocor']}; letter-spacing: .04em;}}
  .ins .big {{font-size: 1.55rem; font-weight: 800; color: {W['navy']}; line-height: 1.2;}}
  .ins .txt {{font-size: 0.84rem; color: {W['teks']}; margin-top: 4px;}}
  .ins .act {{font-size: 0.80rem; color: {W['teks2']}; margin-top: 6px; border-top: 1px dashed {W['grid']}; padding-top: 6px;}}
  .callout {{background: #FFF4EC; border-left: 4px solid {W['bocor']}; padding: 8px 12px;
             border-radius: 6px; font-size: 0.88rem; color: {W['teks']}; margin-bottom: 4px;}}
  .rek {{background: white; border: 1px solid {W['grid']}; border-radius: 10px; padding: 12px 14px; height: 100%;}}
  .rek b {{color: {W['navy']};}}
</style>
""", unsafe_allow_html=True)


def tampil(fig):
    """Kompatibel untuk Streamlit versi lama dan baru."""
    try:
        st.plotly_chart(fig, width="stretch", config={"displaylogo": False})
    except Exception:
        st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


def gaya(fig, tinggi=330, legend=True):
    fig.update_layout(
        height=tinggi, margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Inter, Segoe UI, sans-serif", color=W["teks"], size=12),
        hoverlabel=dict(bgcolor="white", font_size=12),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None),
    )
    fig.update_xaxes(showgrid=False, linecolor=W["grid"], tickfont=dict(color=W["teks2"]))
    fig.update_yaxes(gridcolor=W["grid"], zeroline=False, tickfont=dict(color=W["teks2"]))
    return fig


@st.cache_data
def ambil():
    return du.load_data(), du.load_metrics()


df_all, M = ambil()
F, R = du.fmt_ribu, du.fmt_des

# ------------------------------------------------------------------ filter (sidebar)
st.sidebar.header("Filter data")
tmin, tmax = df_all["tanggal_pesanan"].min().date(), df_all["tanggal_pesanan"].max().date()
rentang = st.sidebar.date_input("Rentang tanggal", value=(tmin, tmax), min_value=tmin, max_value=tmax)
if isinstance(rentang, (list, tuple)) and len(rentang) == 2:
    t_awal, t_akhir = rentang
else:
    t_awal = rentang[0] if isinstance(rentang, (list, tuple)) and rentang else tmin
    t_akhir = tmax
jenis = st.sidebar.multiselect("Jenis galon", du.JENIS, default=du.JENIS)
karyawan = st.sidebar.multiselect("Karyawan", ["K01", "K02", "K03"], default=["K01", "K02", "K03"])
transaksi = st.sidebar.multiselect("Jenis transaksi", ["Tukar galon", "Pinjam galon depo"],
                                   default=["Tukar galon", "Pinjam galon depo"])
status = st.sidebar.multiselect("Status pelanggan", ["Lama", "Baru"], default=["Lama", "Baru"])
st.sidebar.caption("Status Baru = transaksi pertama pelanggan pada data atau pembeli sekali (kode NN). "
                   "Pinjam galon depo = transaksi yang memakai galon pinjaman (galon_dipakai lebih dari 0).")
st.sidebar.markdown("---")
st.sidebar.caption("Sumber: catatan pesanan Depo Air Isi Ulang AZ-39, 1.000 transaksi, 20 Feb sampai 3 Apr 2025.")

df = du.filter_data(df_all, t_awal, t_akhir, jenis, karyawan, transaksi, status)
filter_aktif = len(df) != len(df_all)

# ------------------------------------------------------------------ header
st.markdown('<div class="judul">💧 Perputaran Galon Pelanggan Depo Air Isi Ulang AZ-39</div>', unsafe_allow_html=True)
st.markdown(f'<div class="subjudul">Ke mana galon depo pergi, dan kapan galon itu tidak kembali? '
            f'Periode {t_awal:%d %b %Y} sampai {t_akhir:%d %b %Y}'
            f'{" (filter aktif: " + F(len(df)) + " dari 1.000 transaksi)" if filter_aktif else ""}</div>',
            unsafe_allow_html=True)

if df.empty:
    st.warning("Tidak ada transaksi untuk kombinasi filter ini. Silakan longgarkan filter di samping.")
    st.stop()

# ------------------------------------------------------------------ KPI cards
k = du.kpi(df)
kartu = [
    ("Total Pesanan", F(k["total_pesanan"]), "transaksi", ""),
    ("Total Galon Terjual", F(k["total_galon"]), f"galon | omzet Rp{R(k['omzet'] / 1e6, 2)} juta", ""),
    ("Rata-rata Galon per Transaksi", R(k["rata"], 2), "galon per transaksi", ""),
    ("Galon Belum Kembali", f"{R(k['pct_blm'])}%", f"{F(k['galon_blm'])} dari {F(k['total_galon'])} galon", "alert"),
    ("Galon Dipinjamkan Depo", F(k["dipinjamkan"]), "galon pinjaman ke pelanggan", ""),
]
for col, (lbl, val, ket, cls) in zip(st.columns(5), kartu):
    col.markdown(f'<div class="kpi {cls}"><div class="lbl">{lbl}</div>'
                 f'<div class="val">{val}</div><div class="ket">{ket}</div></div>', unsafe_allow_html=True)

# ------------------------------------------------------------------ Key insights (angka dari metrics.json)
st.markdown("### 🔎 5 Key Insights")
st.caption("Angka insight dihitung dari seluruh data (1.000 transaksi) oleh scripts/02_processing.py, "
           "sama dengan laporan, PPT, dan poster. Grafik di bawah ikut berubah sesuai filter.")
i1, i2, i3, i4, i5 = M["i1"], M["i2"], M["i3"], M["i4"], M["i5"]
insight = [
    ("INSIGHT 1 · KONTRIBUSI", f"{i1['blm_pinjam']} + {i1['blm_tukar']} galon",
     f"Galon belum kembali = {i1['blm_pinjam']} galon pinjaman ({R(i1['pct_pinjam_lama'])}% dipinjam pelanggan lama, "
     f"{i1['top_peminjam']} sampai {i1['top_peminjam_kali']} kali) + {i1['blm_tukar']} galon kurang saat tukar.",
     "Buku saldo pinjaman; pinjam lagi hanya jika yang lama kembali."),
    ("INSIGHT 2 · TREN", f"+{R(i2['chg_galon'])}% galon, {R(i2['chg_omzet'])}% omzet",
     f"Porsi VIT+CLEO turun dari {R(i2['premium_p1'])}% ke {R(i2['premium_p2'])}%, padahal harganya ±{R(i2['rasio_harga'])}x AZ.",
     "Pantau omzet AZ, VIT, CLEO tiap minggu."),
    ("INSIGHT 3 · ANOMALI", f"Sabtu {R(i3['pct_sabtu'])}%",
     f"Galon belum kembali hari Sabtu hampir 2x hari lain ({R(i3['pct_hari_lain'])}%), terjadi di {i3['sabtu_di_atas']} dari {i3['jumlah_sabtu']} Sabtu.",
     "Catat Sabtu, tagih Senin."),
    ("INSIGHT 4 · KONSENTRASI", f"10 pelanggan = {R(i4['pct_blm_top10'])}%",
     f"10 pelanggan ({R(i4['pct_pelanggan_top10'])}%) menahan {R(i4['pct_blm_top10'])}% galon belum kembali; {i4['top1_kode']} sendiri {i4['top1_blm']} galon.",
     "Rekonsiliasi saldo galon pelanggan inti tiap minggu."),
    ("INSIGHT 5 · GAP SOP", f"K02 {R(i5['k02'])}% vs K01 {R(i5['k01'])}%",
     f"Pada transaksi tukar biasa, galon belum kembali bergantung pada karyawan yang melayani (gap {R(i5['gap_pp'])} poin).",
     "Hitung galon kosong tiap ganti shift atau tutup depo."),
]
DETAIL = du.load_detail_insight()
for n, (col, (no, big, txt, act)) in enumerate(zip(st.columns(5), insight), start=1):
    col.markdown(f'<div class="ins"><div class="no">{no}</div><div class="big">{big}</div>'
                 f'<div class="txt">{txt}</div><div class="act">➜ {act}</div></div>', unsafe_allow_html=True)
    with col.expander("Detail: what, why, so what, now what"):
        for unsur, isi in DETAIL.get(n, {}).items():
            st.markdown(f"**{unsur}.** {isi}")

st.markdown("")

# ------------------------------------------------------------------ Baris 1: kontribusi + tren harian
c1, c2 = st.columns([1, 1.6])
with c1:
    st.markdown("#### Siapa penyumbang galon belum kembali?")
    kt = du.kontribusi_transaksi(df)
    if len(kt):
        long = kt.melt(id_vars="jenis_transaksi", value_vars=["% transaksi", "% galon belum kembali"],
                       var_name="ukuran", value_name="persen")
        fig = px.bar(long, x="persen", y="ukuran", color="jenis_transaksi", orientation="h",
                     color_discrete_map={"Pinjam galon depo": W["bocor"], "Tukar galon": W["abu"]},
                     text=long["persen"].map(lambda v: f"{R(v)}%"),
                     category_orders={"ukuran": ["% transaksi", "% galon belum kembali"],
                                      "jenis_transaksi": ["Pinjam galon depo", "Tukar galon"]})
        fig.update_traces(textposition="inside", insidetextanchor="middle", marker_line_color="white",
                          marker_line_width=2, hovertemplate="%{y}<br>%{fullData.name}: %{x:.1f}%<extra></extra>")
        fig.update_layout(barmode="stack", bargap=0.35)
        fig.update_xaxes(title="Persen (%)", range=[0, 100], ticksuffix="%")
        fig.update_yaxes(title=None)
        tampil(gaya(fig, 300))
        pj = kt.set_index("jenis_transaksi")
        if "Pinjam galon depo" in pj.index:
            st.markdown(f'<div class="callout"><b>Pada filter ini:</b> transaksi pinjam galon = '
                        f'{R(pj.loc["Pinjam galon depo", "% transaksi"])}% transaksi, tetapi '
                        f'{R(pj.loc["Pinjam galon depo", "% galon belum kembali"])}% galon belum kembali; '
                        f'{R(du.pct_pinjam_lama(df))}% galon pinjaman dipinjam pelanggan lama.</div>',
                        unsafe_allow_html=True)

with c2:
    st.markdown("#### Tren harian: galon terjual vs galon belum kembali")
    h = du.harian(df)
    fig = go.Figure()
    fig.add_vrect(x0="2025-03-01", x1="2025-03-30", fillcolor=W["latar"], opacity=1, layer="below",
                  line_width=0, annotation_text="Ramadan 2025", annotation_position="top left",
                  annotation_font_color=W["teks2"])
    fig.add_trace(go.Scatter(x=h["tanggal_pesanan"], y=h["galon"], name="Galon terjual",
                             mode="lines+markers", line=dict(color=W["AZ"], width=2), marker=dict(size=6),
                             hovertemplate="%{x|%a, %d %b}<br>Galon terjual: %{y}<extra></extra>"))
    fig.add_trace(go.Scatter(x=h["tanggal_pesanan"], y=h["belum"], name="Galon belum kembali",
                             mode="lines+markers", line=dict(color=W["bocor"], width=2), marker=dict(size=6),
                             hovertemplate="%{x|%a, %d %b}<br>Belum kembali: %{y}<extra></extra>"))
    sab = h[h["tanggal_pesanan"].dt.day_of_week == 5]
    fig.add_trace(go.Scatter(x=sab["tanggal_pesanan"], y=sab["belum"], name="Hari Sabtu", mode="markers",
                             marker=dict(size=13, color="rgba(0,0,0,0)", line=dict(color=W["bocor"], width=2)),
                             hovertemplate="Sabtu %{x|%d %b}<br>Belum kembali: %{y}<extra></extra>"))
    if pd.Timestamp("2025-03-25") >= h["tanggal_pesanan"].min() and pd.Timestamp("2025-03-25") <= h["tanggal_pesanan"].max():
        fig.add_vline(x=pd.Timestamp("2025-03-25").timestamp() * 1000, line_dash="dot", line_color=W["teks2"])
        fig.add_annotation(x="2025-03-25", y=1, yref="paper", text="K03 mulai sendiri", showarrow=False,
                           xanchor="left", font=dict(size=11, color=W["teks2"]))
    fig.update_yaxes(title="Galon per hari")
    fig.update_xaxes(title=None, tickformat="%d %b")
    gaya(fig, 360)
    fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.12, x=0), margin=dict(t=28))
    tampil(fig)

# ------------------------------------------------------------------ Baris 2: komposisi + hari
c3, c4 = st.columns(2)
with c3:
    st.markdown("#### Komposisi jenis galon per minggu")
    ukuran = st.radio("Ukuran", ["Jumlah galon", "Omzet"], horizontal=True, label_visibility="collapsed")
    kom = du.komposisi_minggu(df, "jumlah_galon_dipesan" if ukuran == "Jumlah galon" else "total_harga")
    if len(kom):
        fig = go.Figure()
        for j in kom.columns:
            fig.add_trace(go.Bar(x=kom.index, y=kom[j], name=j, marker_color=W[j],
                                 marker_line_color="white", marker_line_width=2,
                                 text=kom[j].map(lambda v: f"{R(v, 0)}%" if v >= 6 else ""),
                                 textposition="inside", textfont=dict(color="white"),
                                 hovertemplate="%{x} · " + j + ": %{y:.1f}%<extra></extra>"))
        fig.update_layout(barmode="stack", bargap=0.3)
        fig.update_yaxes(title=f"Porsi {ukuran.lower()} (%)", range=[0, 100], ticksuffix="%")
        fig.update_xaxes(title="Minggu ke- (M7 hanya 1 hari, tidak ditampilkan)")
        tampil(gaya(fig, 320))
        prem = kom.reindex(columns=["VIT", "CLEO"]).fillna(0).sum(axis=1)
        if len(prem) >= 2:
            st.markdown(f'<div class="callout"><b>Pada filter ini:</b> porsi VIT+CLEO ({ukuran.lower()}) '
                        f'{prem.index[0]} = {R(prem.iloc[0])}%, {prem.index[-1]} = {R(prem.iloc[-1])}%.</div>',
                        unsafe_allow_html=True)

with c4:
    st.markdown("#### Persentase galon belum kembali per hari")
    ph = du.per_hari(df)
    if len(ph):
        warna = [W["bocor"] if x == "Sabtu" else W["abu"] for x in ph["nama_hari"]]
        fig = go.Figure(go.Bar(x=ph["nama_hari"], y=ph["pct_belum"], marker_color=warna,
                               text=ph["pct_belum"].map(lambda v: f"{R(v)}%"), textposition="outside",
                               customdata=ph[["belum", "galon"]],
                               hovertemplate="%{x}: %{y:.1f}%<br>%{customdata[0]} dari %{customdata[1]} galon<extra></extra>"))
        rata = k["pct_blm"]
        fig.add_hline(y=rata, line_dash="dot", line_color=W["teks2"])
        fig.add_annotation(x=1, xref="paper", xanchor="left", y=rata, text=f"rata-rata<br>{R(rata)}%",
                           showarrow=False, align="left", font=dict(size=11, color=W["teks2"]))
        fig.update_yaxes(title="Galon belum kembali (%)", ticksuffix="%",
                         range=[0, max(ph["pct_belum"].max() * 1.2, 10)])
        fig.update_xaxes(title=None)
        gaya(fig, 360, legend=False)
        fig.update_layout(margin=dict(r=70))
        tampil(fig)

# ------------------------------------------------------------------ Baris 3: pelanggan + karyawan + distribusi
c5, c6, c7 = st.columns([1.3, 1, 1])
with c5:
    st.markdown("#### 10 pelanggan dengan galon belum kembali terbanyak")
    tp = du.top_pelanggan(df)
    if len(tp):
        tp = tp.iloc[::-1]
        fig = go.Figure(go.Bar(x=tp["belum"], y=tp["kode_pelanggan"], orientation="h",
                               marker_color=[W["navy"]] * (len(tp) - 1) + [W["bocor"]],
                               text=tp["belum"], textposition="outside",
                               customdata=tp[["galon", "transaksi"]],
                               hovertemplate="%{y}: %{x} galon belum kembali<br>"
                                             "Total beli %{customdata[0]} galon, %{customdata[1]} transaksi<extra></extra>"))
        fig.update_xaxes(title="Galon belum kembali", range=[0, tp["belum"].max() * 1.18])
        fig.update_yaxes(title=None)
        tampil(gaya(fig, 360, legend=False))
        tot_b = k["galon_blm"]
        st.markdown(f'<div class="callout"><b>Pada filter ini:</b> {len(tp)} pelanggan ini menahan '
                    f'{R(tp["belum"].sum() / tot_b * 100 if tot_b else 0)}% galon belum kembali.</div>',
                    unsafe_allow_html=True)

with c6:
    st.markdown("#### Belum kembali per karyawan (tukar biasa)")
    pk = du.per_karyawan_tukar(df)
    if len(pk):
        mx = pk["pct_belum"].max()
        fig = go.Figure(go.Bar(x=pk["kode_karyawan"], y=pk["pct_belum"],
                               marker_color=[W["bocor"] if v == mx and len(pk) > 1 else W["abu"] for v in pk["pct_belum"]],
                               text=pk["pct_belum"].map(lambda v: f"{R(v)}%"), textposition="outside",
                               customdata=pk[["belum", "galon"]],
                               hovertemplate="%{x}: %{y:.1f}%<br>%{customdata[0]} dari %{customdata[1]} galon<extra></extra>"))
        fig.update_yaxes(title="Galon belum kembali (%)", ticksuffix="%", range=[0, max(mx * 1.3, 5)])
        fig.update_xaxes(title=None)
        tampil(gaya(fig, 360, legend=False))
    else:
        st.info("Tidak ada transaksi tukar galon pada filter ini.")

with c7:
    st.markdown("#### Distribusi jumlah galon per transaksi")
    dj = du.distribusi_jumlah(df)
    fig = go.Figure(go.Bar(x=dj["jumlah"].astype(str), y=dj["transaksi"], marker_color=W["AZ"],
                           text=dj["transaksi"], textposition="outside",
                           hovertemplate="%{x} galon: %{y} transaksi<extra></extra>"))
    fig.update_xaxes(title="Jumlah galon dalam satu transaksi", type="category")
    fig.update_yaxes(title="Jumlah transaksi", range=[0, dj["transaksi"].max() * 1.2])
    tampil(gaya(fig, 360, legend=False))
    pct13 = dj.loc[dj["jumlah"] <= 3, "transaksi"].sum() / dj["transaksi"].sum() * 100
    st.caption(f"{R(pct13)}% transaksi berisi 1 sampai 3 galon.")

# ------------------------------------------------------------------ Impact & Recommendation
st.markdown("### 🎯 Impact & Recommendation")
rek = [
    ("1. Buku saldo pinjaman", f"Catat pinjaman per pelanggan dan tenggatnya; pinjam lagi hanya jika yang lama kembali. Menyentuh {R(i1['pct_blm_dari_pinjam'])}% galon belum kembali."),
    ("2. Catat Sabtu, tagih Senin", f"Fokus di hari paling bocor; Sabtu menyumbang {R(i3['pct_blm_dari_sabtu'])}% galon belum kembali."),
    ("3. Rekonsiliasi 10 pelanggan inti", f"Cukup 10 pelanggan untuk menangani {R(i4['pct_blm_top10'])}% galon belum kembali."),
    ("4. Hitung galon kosong tiap ganti shift", f"Jika semua setara K01, sekitar {i5['potensi_galon']} galon tambahan kembali dalam periode yang sama."),
    ("5. Pantau omzet AZ, VIT, CLEO", f"VIT+CLEO = {R(i2['pct_galon_premium'])}% galon tetapi {R(i2['pct_omzet_premium'])}% omzet; jaga stok dan pembelinya."),
]
for col, (t, isi) in zip(st.columns(5), rek):
    col.markdown(f'<div class="rek"><b>{t}</b><br><span style="font-size:0.85rem">{isi}</span></div>',
                 unsafe_allow_html=True)

# ------------------------------------------------------------------ Data
with st.expander("📄 Lihat data transaksi (sesuai filter)"):
    kolom = ["id_pesanan", "tanggal_pesanan", "nama_hari", "kode_pelanggan", "status_pelanggan", "jenis_galon",
             "jumlah_galon_dipesan", "galon_dipakai", "galon_kembali", "galon_belum_kembali",
             "total_harga", "kode_karyawan", "jenis_transaksi"]
    tabel = df[kolom].copy()
    tabel["tanggal_pesanan"] = tabel["tanggal_pesanan"].dt.strftime("%Y-%m-%d")
    st.dataframe(tabel, hide_index=True)
    st.download_button("Unduh CSV", tabel.to_csv(index=False).encode("utf-8"),
                       file_name="galon_az39_filter.csv", mime="text/csv")

st.caption("Definisi galon belum kembali: per transaksi max(jumlah_galon_dipesan - galon_kembali, 0); kelebihan galon "
           "kembali dihitung 0 dan tidak dinetting. Dibuat oleh Muhammad Azriel Akbar (2410817110011) · Python, pandas, Plotly, Streamlit.")
