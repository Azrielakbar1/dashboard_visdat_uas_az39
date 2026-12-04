"""
Dashboard Perputaran Galon Pelanggan Depo Air Isi Ulang AZ-39
Muhammad Azriel Akbar (2410817110011) - UAS Visualisasi Data

Jalankan dari folder utama project:
    pip install -r requirements.txt
    streamlit run dashboard/app.py

Tampilan diatur lewat .streamlit/config.toml (tema, font, skala tipe).
Semua angka insight dibaca dari output/metrics.json dan INSIGHT_REGISTER.md.
"""
import datetime as dt

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import data_utils as du

W = du.WARNA
F, R = du.fmt_ribu, du.fmt_des
FONT = "Geist, sans-serif"
PARUH = {"Paruh 1": (dt.date(2025, 2, 20), dt.date(2025, 3, 12)),
         "Paruh 2": (dt.date(2025, 3, 13), dt.date(2025, 4, 3))}

st.set_page_config(page_title="Galon Depo AZ-39", page_icon=":material/water_drop:",
                   layout="wide", initial_sidebar_state="collapsed")

# CSS kecil: kartu putih di atas latar abu kebiruan, angka KPI memakai font judul, anchor judul disembunyikan.
st.markdown("""
<style>
  .block-container {max-width: none; padding: 2.6rem 4rem 3rem;}
  [data-testid="stHeaderActionElements"] {display: none;}
  [class*="st-key-kartu"], .st-key-baris_kpi [data-testid="stMetric"] {background: #FFFFFF;
      box-shadow: 0 1px 2px rgba(16, 24, 40, 0.05), 0 1px 3px rgba(16, 24, 40, 0.04);}
  [data-testid="stMetricValue"] {font-family: "Bricolage Grotesque", sans-serif;
                                 font-variant-numeric: tabular-nums; letter-spacing: -0.01em;}
  [data-testid="stMetricLabel"] p {font-weight: 500;}
  .stCaption, [data-testid="stCaptionContainer"] {font-variant-numeric: tabular-nums; color: #4B5563 !important;}
  .judul-kartu {font-family: "Bricolage Grotesque", sans-serif; font-size: 15px; font-weight: 600;
                color: #1F2A37; margin: 0;}
  .ringkas {font-size: 14px; line-height: 1.5; color: #1F2A37; margin: 0 0 2px;}
  .catatan {background: #EAF1F8; border-radius: 8px; padding: 9px 12px; margin: 2px 0 6px;
            font-size: 13.5px; line-height: 1.5; color: #1F2A37; font-variant-numeric: tabular-nums;}
  .catatan b {color: #0B3D6B;}
  .aksi {font-size: 14px; line-height: 1.5; color: #1F2A37; margin: 0; padding-top: 8px;
         border-top: 1px solid #EEF1F5;}
  .aksi b {color: #1F6AA5;}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------ helper tampilan
def tampil(fig, tinggi=250, legend=True):
    """Gaya grafik yang sama untuk semua chart: latar transparan, grid tipis, font halaman."""
    fig.update_layout(
        height=tinggi, margin=dict(l=4, r=8, t=8, b=4),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color=W["teks2"]),
        hoverlabel=dict(bgcolor="white", font=dict(family=FONT, size=12, color=W["teks"]), bordercolor=W["grid"]),
        showlegend=legend, barcornerradius=4,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, title=None, font=dict(color=W["teks"])),
    )
    fig.update_xaxes(showgrid=False, linecolor=W["grid"], ticks="", title_font=dict(size=12))
    fig.update_yaxes(gridcolor="#EEF1F5", zeroline=False, ticks="", title_font=dict(size=12))
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False, "displayModeBar": False})


def kartu(nama):
    """Kartu putih berbingkai. height='stretch' membuat kartu dalam satu baris sama tinggi."""
    return st.container(border=True, height="stretch", key=f"kartu_{nama}")


def seksi(judul, keterangan=None, bantuan=None):
    """Judul bagian di kiri, keterangan kecil di kanan (seperti referensi)."""
    with st.container(horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
        st.header(judul, anchor=False, help=bantuan, width="content")
        if keterangan:
            st.badge(keterangan, color="gray")


def judul_kartu(judul, sub=None):
    st.markdown(f'<p class="judul-kartu">{judul}</p>', unsafe_allow_html=True)
    if sub:
        st.caption(sub)


def angka_insight(no, jenis, nilai, ikon):
    st.metric(f"Insight {no} · {jenis}", nilai, icon=ikon, width="stretch")


def tombol_detail(no, jenis):
    with st.popover("Detail", icon=":material/notes:", type="tertiary"):
        st.markdown(f"**Insight {no} · {jenis}**")
        for unsur, isi in DETAIL.get(no, {}).items():
            st.markdown(f"**{unsur}.** {isi}")


def kalimat(teks):
    st.markdown(f'<p class="ringkas">{teks}</p>', unsafe_allow_html=True)


def aksi(teks):
    st.markdown(f'<p class="aksi"><b>Aksi:</b> {teks}</p>', unsafe_allow_html=True)


def catatan_filter(teks):
    """Angka yang ikut filter: kotak biru muda supaya terbaca jelas (oranye khusus untuk masalah)."""
    st.markdown(f'<div class="catatan"><b>Pada filter ini:</b> {teks}</div>', unsafe_allow_html=True)


@st.cache_data
def ambil():
    return du.load_data(), du.load_metrics(), du.load_detail_insight()


df_all, M, DETAIL = ambil()
i1, i2, i3, i4, i5 = M["i1"], M["i2"], M["i3"], M["i4"], M["i5"]
tmin, tmax = df_all["tanggal_pesanan"].min().date(), df_all["tanggal_pesanan"].max().date()

# ------------------------------------------------------------------ header + bar kontrol
st.title(":material/water_drop: Perputaran Galon Depo AZ-39", anchor=False)
st.caption("Depo Air Isi Ulang AZ-39 · 1.000 transaksi · 20 Februari sampai 3 April 2025")

with st.container(horizontal=True, vertical_alignment="center", gap="small"):
    periode = st.segmented_control("Periode", ["Semua", "Paruh 1", "Paruh 2", "Khusus"], default="Semua",
                                   required=True, label_visibility="collapsed", key="periode")
    filter_box = st.popover("Filter", icon=":material/tune:")
    anotasi = st.toggle("Anotasi", value=True, help="Tampilkan periode Ramadan dan pergantian karyawan di grafik tren.")

with filter_box:
    if periode == "Khusus":
        rentang = st.date_input("Rentang tanggal", value=(tmin, tmax), min_value=tmin, max_value=tmax)
    else:
        rentang = PARUH.get(periode, (tmin, tmax))
        st.caption(f"Periode: {rentang[0]:%d %b %Y} sampai {rentang[1]:%d %b %Y}. Pilih **Khusus** untuk rentang lain.")
    jenis = st.multiselect("Jenis galon", du.JENIS, default=du.JENIS)
    karyawan = st.multiselect("Karyawan", ["K01", "K02", "K03"], default=["K01", "K02", "K03"])
    transaksi = st.multiselect("Jenis transaksi", ["Tukar galon", "Pinjam galon depo"],
                               default=["Tukar galon", "Pinjam galon depo"])
    status = st.multiselect("Status pelanggan", ["Lama", "Baru"], default=["Lama", "Baru"])
    st.caption("Status Baru berarti transaksi pertama pelanggan pada data atau pembeli sekali berkode NN. "
               "Pinjam galon depo berarti transaksi yang memakai galon pinjaman.")

if isinstance(rentang, (list, tuple)) and len(rentang) == 2:
    t_awal, t_akhir = rentang
else:
    t_awal = rentang[0] if isinstance(rentang, (list, tuple)) and rentang else tmin
    t_akhir = tmax

df = du.filter_data(df_all, t_awal, t_akhir, jenis, karyawan, transaksi, status)
if df.empty:
    st.warning("Tidak ada transaksi untuk kombinasi filter ini. Longgarkan filter.", icon=":material/search_off:")
    st.stop()

# ------------------------------------------------------------------ 1. Ringkasan (KPI)
seksi("Ringkasan", f"{F(len(df))} transaksi · {t_awal:%d %b} sampai {t_akhir:%d %b %Y}",
      "Lima KPI final. Angka mengikuti filter, dan delta membandingkan paruh akhir dengan paruh awal periode terpilih.")
k = du.kpi(df)
h = du.kpi_harian(df)
awal, akhir = du.bagi_dua_periode(df)
ka, kb = (du.kpi(awal), du.kpi(akhir)) if awal is not None and len(awal) and len(akhir) else (None, None)


def ubah(kunci, poin=False):
    if ka is None or not ka[kunci]:
        return None
    if poin:
        return f"{kb[kunci] - ka[kunci]:+.1f} poin".replace(".", ",")
    return f"{(kb[kunci] - ka[kunci]) / ka[kunci] * 100:+.1f}%".replace(".", ",")


banding = "vs paruh awal"
with st.container(horizontal=True, gap="small", key="baris_kpi"):
    st.metric("Total pesanan", F(k["total_pesanan"]), ubah("total_pesanan"), delta_description=banding,
              icon=":material/receipt_long:", border=True, chart_data=h["transaksi"].tolist(), chart_type="bar")
    st.metric("Total galon terjual", F(k["total_galon"]), ubah("total_galon"), delta_description=banding,
              icon=":material/water_full:", border=True, chart_data=h["galon"].tolist(), chart_type="area")
    st.metric("Rata-rata galon per transaksi", R(k["rata"], 2), ubah("rata"), delta_description=banding,
              icon=":material/functions:", border=True, chart_data=h["rata"].round(2).tolist(), chart_type="line")
    st.metric("Galon belum kembali", f"{R(k['pct_blm'])}%", ubah("pct_blm", poin=True), delta_color="inverse",
              delta_description=f"{F(k['galon_blm'])} dari {F(k['total_galon'])} galon",
              icon=":material/assignment_late:", border=True, chart_data=h["pct_belum"].round(1).tolist(), chart_type="area",
              help="Dihitung per transaksi sebagai galon dipesan dikurangi galon kembali, minimal 0. Kelebihan galon kembali tidak dipakai untuk menutup kekurangan transaksi lain.")
    st.metric("Galon dipinjamkan depo", F(k["dipinjamkan"]), ubah("dipinjamkan"), delta_color="off",
              delta_description=banding, icon=":material/swap_horiz:", border=True,
              chart_data=h["dipinjam"].tolist(), chart_type="bar")

# ------------------------------------------------------------------ 2. Lima insight
seksi("Lima insight utama", "Angka besar dari seluruh 1.000 transaksi",
      "Angka besar di setiap kartu sama dengan laporan, PPT, dan poster. Grafik dan kotak 'Pada filter ini' "
      "mengikuti filter. Tombol Detail berisi WHAT, WHY, SO WHAT, dan NOW WHAT.")

c1, c2 = st.columns([1, 1.25], gap="medium")
with c1, kartu("insight1"):
    with st.container(horizontal=True, vertical_alignment="top", wrap=False):
        angka_insight(1, "Kontribusi", f"{i1['blm_pinjam']} + {i1['blm_tukar']} galon", ":material/call_split:")
        tombol_detail(1, "Kontribusi")
    kalimat("Galon belum kembali berasal dari <b>dua masalah berbeda</b>, yaitu galon pinjaman dan galon kurang saat tukar.")
    kt = du.kontribusi_transaksi(df)
    if len(kt):
        fig = go.Figure()
        for nama, warna in [("Pinjam galon depo", W["bocor"]), ("Tukar galon", W["abu"])]:
            baris = kt[kt["jenis_transaksi"] == nama]
            if baris.empty:
                continue
            x = [baris["% transaksi"].iloc[0], baris["% galon belum kembali"].iloc[0]]
            fig.add_trace(go.Bar(y=["Porsi transaksi", "Porsi galon belum kembali"], x=x, name=nama, orientation="h",
                                 marker=dict(color=warna, line=dict(color="white", width=2)),
                                 text=[f"{R(v)}%" for v in x], textposition="inside", insidetextanchor="middle",
                                 textfont=dict(color="white" if warna == W["bocor"] else W["teks"]),
                                 hovertemplate="%{y}<br>" + nama + ": %{x:.1f}%<extra></extra>"))
        fig.update_layout(barmode="stack", bargap=0.45)
        fig.update_xaxes(range=[0, 100], ticksuffix="%", showticklabels=False)
        fig.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)")
        tampil(fig, 230)
        pj = kt.set_index("jenis_transaksi")
        if "Pinjam galon depo" in pj.index:
            catatan_filter(f"transaksi pinjam hanya {R(pj.loc['Pinjam galon depo', '% transaksi'])}% transaksi, tetapi "
                           f"menyumbang {R(pj.loc['Pinjam galon depo', '% galon belum kembali'])}% galon belum kembali. "
                           f"Sebanyak {R(du.pct_pinjam_lama(df))}% galon pinjaman dipinjam pelanggan lama.")
    aksi("buat buku saldo pinjaman, dan pinjamkan galon lagi hanya jika pinjaman lama sudah kembali.")

with c2, kartu("insight2"):
    with st.container(horizontal=True, vertical_alignment="top", wrap=False):
        angka_insight(2, "Tren", f"+{R(i2['chg_galon'])}% galon, {R(i2['chg_omzet'])}% omzet", ":material/trending_down:")
        ukuran = st.segmented_control("Ukuran", ["Jumlah galon", "Omzet"], default="Jumlah galon", required=True,
                                      label_visibility="collapsed", key="ukuran", width="content")
        tombol_detail(2, "Tren")
    kalimat(f"Paruh kedua lebih ramai, tetapi omzet turun karena porsi VIT+CLEO menyusut dari "
            f"{R(i2['premium_p1'])}% ke {R(i2['premium_p2'])}%.")
    kom = du.komposisi_minggu(df, "jumlah_galon_dipesan" if ukuran == "Jumlah galon" else "total_harga")
    if len(kom):
        fig = go.Figure()
        for j in kom.columns:
            fig.add_trace(go.Bar(x=kom.index, y=kom[j], name=j, marker=dict(color=W[j], line=dict(color="white", width=2)),
                                 text=kom[j].map(lambda v: f"{R(v, 0)}%" if v >= 8 else ""), textposition="inside",
                                 textfont=dict(color="white", size=11),
                                 hovertemplate="%{x} · " + j + ": %{y:.1f}%<extra></extra>"))
        fig.update_layout(barmode="stack", bargap=0.35)
        fig.update_yaxes(range=[0, 100], ticksuffix="%", title=f"Porsi {ukuran.lower()}")
        fig.update_xaxes(title="Minggu ke-")
        tampil(fig, 230)
        st.caption("Minggu ke-7 tidak ditampilkan karena hanya berisi 1 hari.")
        prem = kom.reindex(columns=["VIT", "CLEO"]).fillna(0).sum(axis=1)
        if len(prem) >= 2:
            catatan_filter(f"porsi VIT+CLEO menurut {ukuran.lower()} berubah dari {R(prem.iloc[0])}% di {prem.index[0]} "
                           f"menjadi {R(prem.iloc[-1])}% di {prem.index[-1]}.")
    aksi("pantau omzet AZ, VIT, CLEO tiap minggu, bukan hanya jumlah galon.")

c3, c4, c5 = st.columns([1, 1.5, 1], gap="medium")
with c3, kartu("insight3"):
    with st.container(horizontal=True, vertical_alignment="top", wrap=False):
        angka_insight(3, "Anomali", f"Sabtu {R(i3['pct_sabtu'])}%", ":material/event_busy:")
        tombol_detail(3, "Anomali")
    kalimat(f"Galon belum kembali hari Sabtu hampir 2 kali hari lain, dan terjadi di "
            f"{i3['sabtu_di_atas']} dari {i3['jumlah_sabtu']} Sabtu.")
    ph = du.per_hari(df)
    if len(ph):
        fig = go.Figure(go.Bar(x=[x[:3] for x in ph["nama_hari"]], y=ph["pct_belum"],
                               marker_color=[W["bocor"] if x == "Sabtu" else W["abu"] for x in ph["nama_hari"]],
                               text=ph["pct_belum"].map(lambda v: f"{R(v)}%"), textposition="outside",
                               textfont=dict(color=W["teks"], size=11), customdata=ph[["nama_hari", "belum", "galon"]],
                               hovertemplate="%{customdata[0]}: %{y:.1f}%<br>%{customdata[1]} dari %{customdata[2]} galon<extra></extra>"))
        fig.add_hline(y=k["pct_blm"], line_dash="dot", line_color=W["teks2"], line_width=1)
        fig.update_yaxes(ticksuffix="%", range=[0, max(ph["pct_belum"].max() * 1.22, 10)])
        fig.update_layout(bargap=0.3)
        tampil(fig, 270, legend=False)
        st.caption(f"Garis titik menunjukkan rata-rata semua hari, yaitu {R(k['pct_blm'])}%.")
    aksi("catat Sabtu, tagih Senin, dan minta pembeli sekali membayar jaminan galon.")

with c4, kartu("insight4"):
    with st.container(horizontal=True, vertical_alignment="top", wrap=False):
        angka_insight(4, "Konsentrasi", f"{R(i4['pct_blm_top10'])}%", ":material/groups:")
        tampilan = st.segmented_control("Tampilan", ["Peta pelanggan", "Peringkat"], default="Peta pelanggan",
                                        required=True, label_visibility="collapsed", key="tampilan_pelanggan",
                                        width="content")
        tombol_detail(4, "Konsentrasi")
    kalimat(f"Hampir separuh galon belum kembali ditahan <b>10 pelanggan</b>. "
            f"{i4['top1_kode']} sendiri menahan {i4['top1_blm']} galon.")
    if tampilan == "Peta pelanggan":
        sp = du.segmen_pelanggan(df)
        if len(sp):
            def warna_belum(v, vmax):
                # skala oranye satu hue: muda (sedikit) ke tua (banyak galon belum kembali)
                stop = [(0.0, (252, 233, 220)), (0.5, (232, 116, 44)), (1.0, (156, 63, 15))]
                t = 0 if vmax == 0 else min(v / vmax, 1)
                for (t0, c0), (t1, c1) in zip(stop, stop[1:]):
                    if t <= t1:
                        f = (t - t0) / (t1 - t0)
                        rgb = [round(a0 + (a1 - a0) * f) for a0, a1 in zip(c0, c1)]
                        return "#%02X%02X%02X" % tuple(rgb), ("white" if t > 0.45 else W["teks"])
            vmax = sp.loc[sp["segmen"] != "Pembeli sekali", "belum"].max()
            seg = sp.groupby("segmen", sort=False).agg(transaksi=("transaksi", "sum"), belum=("belum", "sum"),
                                                       n=("kode_pelanggan", "size"))
            seg = seg.reindex([x for x in du.SEGMEN if x in seg.index])
            ids, labels, parents, values, colors, fonts, custom = [], [], [], [], [], [], []
            for nama, r in seg.iterrows():
                ids.append(nama); labels.append(f"{nama} · {r['n']}" if nama != "Pembeli sekali" else nama)
                parents.append(""); values.append(int(r["transaksi"])); colors.append("#FFFFFF"); fonts.append(W["teks"])
                custom.append([int(r["transaksi"]), int(r["belum"])])
            for _, r in sp.iterrows():
                # kotak NN adalah gabungan banyak pembeli sekali: abu-abu, bukan skala per pelanggan
                c, f = (W["abu"], W["teks"]) if r["segmen"] == "Pembeli sekali" else warna_belum(r["belum"], vmax)
                ids.append(r["kode_pelanggan"]); labels.append(r["kode_pelanggan"]); parents.append(r["segmen"])
                values.append(int(r["transaksi"])); colors.append(c); fonts.append(f)
                custom.append([int(r["transaksi"]), int(r["belum"])])
            fig = go.Figure(go.Treemap(
                ids=ids, labels=labels, parents=parents, values=values, branchvalues="total", sort=True,
                marker=dict(colors=colors, line=dict(color="white", width=1.5)),
                textfont=dict(color=fonts, size=11, family=FONT), texttemplate="<b>%{label}</b><br>%{value} trx",
                customdata=custom, tiling=dict(pad=2), pathbar=dict(visible=False),
                hovertemplate="<b>%{label}</b><br>%{customdata[0]} transaksi<br>%{customdata[1]} galon belum kembali"
                              "<extra></extra>"))
            fig.update_layout(margin=dict(l=0, r=0, t=4, b=0))
            tampil(fig, 270, legend=False)
            inti = seg.loc["Pelanggan inti"] if "Pelanggan inti" in seg.index else None
            st.caption("Luas kotak menunjukkan jumlah transaksi. Makin tua warnanya, makin banyak galon belum kembali. "
                       "Kotak abu-abu adalah gabungan pembeli sekali.")
            if inti is not None and seg["transaksi"].sum() and k["galon_blm"]:
                catatan_filter(f"10 pelanggan inti melakukan {R(inti['transaksi'] / seg['transaksi'].sum() * 100)}% "
                               f"transaksi dan menahan {R(inti['belum'] / k['galon_blm'] * 100)}% galon belum kembali.")
    else:
        tp = du.top_pelanggan(df)
        if len(tp):
            tp = tp.iloc[::-1]
            fig = go.Figure(go.Bar(x=tp["belum"], y=tp["kode_pelanggan"], orientation="h",
                                   marker_color=[W["navy"]] * (len(tp) - 1) + [W["bocor"]],
                                   text=tp["belum"], textposition="outside", textfont=dict(color=W["teks"], size=11),
                                   customdata=tp[["galon", "transaksi"]],
                                   hovertemplate="%{y}: %{x} galon belum kembali<br>Total beli %{customdata[0]} galon, "
                                                 "%{customdata[1]} transaksi<extra></extra>"))
            fig.update_xaxes(range=[0, tp["belum"].max() * 1.2], showticklabels=False)
            fig.update_yaxes(gridcolor="rgba(0,0,0,0)")
            fig.update_layout(bargap=0.3)
            tampil(fig, 270, legend=False)
            catatan_filter(f"{len(tp)} pelanggan ini menahan "
                           f"{R(tp['belum'].sum() / k['galon_blm'] * 100 if k['galon_blm'] else 0)}% galon belum kembali.")
    aksi("rekonsiliasi saldo galon pelanggan inti tiap minggu.")

with c5, kartu("insight5"):
    with st.container(horizontal=True, vertical_alignment="top", wrap=False):
        angka_insight(5, "Gap SOP", f"K02 {R(i5['k02'])}%", ":material/badge:")
        tombol_detail(5, "Gap SOP")
    kalimat(f"Pada tukar biasa, K02 lebih tinggi {R(i5['gap_pp'])} poin dari K01, sedangkan K03 yang bekerja "
            f"sendiri tetap rendah.")
    pk = du.per_karyawan_tukar(df)
    if len(pk):
        mx = pk["pct_belum"].max()
        fig = go.Figure(go.Bar(x=pk["kode_karyawan"], y=pk["pct_belum"],
                               marker_color=[W["bocor"] if v == mx and len(pk) > 1 else W["abu"] for v in pk["pct_belum"]],
                               text=pk["pct_belum"].map(lambda v: f"{R(v)}%"), textposition="outside",
                               textfont=dict(color=W["teks"], size=11), customdata=pk[["belum", "galon"]],
                               hovertemplate="%{x}: %{y:.1f}%<br>%{customdata[0]} dari %{customdata[1]} galon<extra></extra>"))
        fig.update_yaxes(ticksuffix="%", range=[0, max(mx * 1.3, 5)])
        fig.update_layout(bargap=0.45)
        tampil(fig, 270, legend=False)
        st.caption("Persentase galon belum kembali pada transaksi tukar biasa, per karyawan.")
    else:
        st.info("Tidak ada transaksi tukar galon pada filter ini.")
    aksi("hitung galon kosong tiap ganti shift atau saat tutup depo.")

# ------------------------------------------------------------------ 3. Konteks
seksi("Konteks", "Mengikuti filter", "Grafik pendukung untuk membaca kelima insight.")
c6, c7 = st.columns([1.9, 1], gap="medium")
with c6, kartu("tren"):
    judul_kartu("Tren harian", "Galon terjual dan galon belum kembali per hari. Lingkaran menandai hari Sabtu.")
    hh = du.harian(df)
    fig = go.Figure()
    t0, t1 = hh["tanggal_pesanan"].min(), hh["tanggal_pesanan"].max()
    if anotasi:
        r0, r1 = max(pd.Timestamp("2025-03-01"), t0), min(pd.Timestamp("2025-03-30"), t1)
        if r0 < r1:
            fig.add_vrect(x0=r0, x1=r1, fillcolor="#F1F4F8", opacity=1, layer="below", line_width=0,
                          annotation_text="Ramadan 2025", annotation_position="top left",
                          annotation_font=dict(size=11, color=W["teks2"]))
        k03 = pd.Timestamp("2025-03-25")
        if t0 <= k03 <= t1:
            fig.add_vline(x=k03.timestamp() * 1000, line_dash="dot", line_color=W["teks2"], line_width=1)
            fig.add_annotation(x=k03, y=1, yref="paper", text="K03 mulai sendiri", showarrow=False, xanchor="left",
                               font=dict(size=11, color=W["teks2"]))
    fig.add_trace(go.Scatter(x=hh["tanggal_pesanan"], y=hh["galon"], name="Galon terjual", mode="lines",
                             line=dict(color=W["AZ"], width=2),
                             hovertemplate="%{x|%a, %d %b}<br>Galon terjual: %{y}<extra></extra>"))
    fig.add_trace(go.Scatter(x=hh["tanggal_pesanan"], y=hh["belum"], name="Galon belum kembali", mode="lines",
                             line=dict(color=W["bocor"], width=2),
                             hovertemplate="%{x|%a, %d %b}<br>Belum kembali: %{y}<extra></extra>"))
    sab = hh[hh["tanggal_pesanan"].dt.day_of_week == 5]
    fig.add_trace(go.Scatter(x=sab["tanggal_pesanan"], y=sab["belum"], name="Hari Sabtu", mode="markers",
                             marker=dict(size=9, color="white", line=dict(color=W["bocor"], width=2)),
                             hovertemplate="Sabtu %{x|%d %b}<br>Belum kembali: %{y}<extra></extra>"))
    fig.update_yaxes(title="Galon per hari")
    fig.update_xaxes(tickformat="%d %b")
    fig.update_layout(hovermode="x unified")
    tampil(fig, 290)

with c7, kartu("ukuran"):
    judul_kartu("Ukuran pesanan", "Jumlah galon dalam satu transaksi.")
    dj = du.distribusi_jumlah(df)
    fig = go.Figure(go.Bar(x=dj["jumlah"].astype(str), y=dj["transaksi"], marker_color=W["navy"],
                           text=dj["transaksi"], textposition="outside", textfont=dict(color=W["teks"], size=11),
                           hovertemplate="%{x} galon: %{y} transaksi<extra></extra>"))
    fig.update_xaxes(title="Galon per transaksi", type="category")
    fig.update_yaxes(title="Transaksi", range=[0, dj["transaksi"].max() * 1.2])
    fig.update_layout(bargap=0.3)
    tampil(fig, 290, legend=False)
    pct13 = dj.loc[dj["jumlah"] <= 3, "transaksi"].sum() / dj["transaksi"].sum() * 100
    st.caption(f"{R(pct13)}% transaksi berisi 1 sampai 3 galon.")

# ------------------------------------------------------------------ 4. Rekomendasi
seksi("Impact & Recommendation", "Satu langkah untuk setiap insight",
      "Lima langkah sederhana tanpa aplikasi baru.")
rek = [
    ("Buku saldo pinjaman",
     f"Catat pinjaman per pelanggan beserta tenggatnya, dan pinjamkan lagi hanya jika yang lama kembali. "
     f"Langkah ini menyentuh {R(i1['pct_blm_dari_pinjam'])}% galon belum kembali."),
    ("Catat Sabtu, tagih Senin",
     f"Fokus di hari paling bocor, karena Sabtu menyumbang {R(i3['pct_blm_dari_sabtu'])}% galon belum kembali. "
     f"Pembeli sekali membayar jaminan galon yang dikembalikan saat galon kembali."),
    ("Rekonsiliasi pelanggan inti",
     f"Cukup 10 pelanggan untuk menangani {R(i4['pct_blm_top10'])}% galon belum kembali."),
    ("Hitung galon kosong per shift",
     f"Jika semua setara K01, sekitar {i5['potensi_galon']} galon tambahan kembali dalam periode yang sama."),
    ("Pantau omzet AZ, VIT, CLEO",
     f"VIT+CLEO hanya {R(i2['pct_galon_premium'])}% galon tetapi {R(i2['pct_omzet_premium'])}% omzet, "
     f"jadi jaga stok dan pembelinya."),
]
for no, (kol, (judul, isi)) in enumerate(zip(st.columns(5, gap="small"), rek), start=1):
    with kol, kartu(f"rek{no}"):
        st.markdown(f'<p class="judul-kartu">{no}. {judul}</p>', unsafe_allow_html=True)
        st.caption(isi)

# ------------------------------------------------------------------ 5. Data
with st.expander("Data transaksi sesuai filter"):
    kolom = ["id_pesanan", "tanggal_pesanan", "nama_hari", "kode_pelanggan", "status_pelanggan", "jenis_galon",
             "jumlah_galon_dipesan", "galon_dipakai", "galon_kembali", "galon_belum_kembali",
             "total_harga", "kode_karyawan", "jenis_transaksi"]
    tabel = df[kolom].copy()
    tabel["tanggal_pesanan"] = tabel["tanggal_pesanan"].dt.strftime("%Y-%m-%d")
    st.dataframe(tabel, hide_index=True)
    st.download_button("Unduh CSV", tabel.to_csv(index=False).encode("utf-8"), file_name="galon_az39_filter.csv",
                       mime="text/csv", icon=":material/download:")

st.caption("Galon belum kembali dihitung per transaksi sebagai galon dipesan dikurangi galon kembali, minimal 0. "
           "Kelebihan galon kembali tidak dipakai untuk menutup kekurangan transaksi lain.")
