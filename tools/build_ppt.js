// Membuat PPT UAS 10 slide dari output/metrics.json (angka sama dengan INSIGHT_REGISTER.md)
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
let applyTheme = null; try { ({ applyTheme } = require("/mnt/skills/public/pptx/scripts/apply_theme.js")); } catch (e) { /* opsional, hanya ada di Claude cloud */ }

const ROOT = path.resolve(__dirname, "..");
const M = JSON.parse(fs.readFileSync(path.join(ROOT, "output/metrics.json"), "utf8"));
const { kpi: k, i1, i2, i3, i4, i5 } = M;
const R = (x, n = 1) => Number(x).toLocaleString("de-DE", { minimumFractionDigits: n, maximumFractionDigits: n });
const F = (x) => Math.round(x).toLocaleString("de-DE");
const CH = (f) => path.join(ROOT, "output/charts", f);

const THEME = {
  name: "Galon AZ-39",
  headFontFace: "Arial",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2A37", lt1: "FFFFFF", dk2: "0B3D6B", lt2: "F5F8FC",
    accent1: "1F6AA5", accent2: "E8742C", accent3: "1BA39C", accent4: "7A5AC8",
    accent5: "2E9CDB", accent6: "B8C2CC", hlink: "1F6AA5", folHlink: "7A5AC8",
  },
};
const HX = { navy: "0B3D6B", az: "1F6AA5", vit: "1BA39C", cleo: "7A5AC8", air: "2E9CDB", oranye: "E8742C",
  abu: "B8C2CC", teks: "1F2A37", teks2: "6B7785", grid: "E5E9EF", latar: "F5F8FC", oranyeMuda: "FFF4EC" };

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.author = "Muhammad Azriel Akbar";
pres.title = "Perputaran Galon Pelanggan Depo Air Isi Ulang AZ-39";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "GELAP",
  background: { color: HX.navy },
  objects: [],
  slideNumber: { x: 12.6, y: 7.0, w: 0.5, h: 0.3, color: "9CC9EC", fontSize: 10 },
});
pres.defineSlideMaster({
  title: "ISI",
  background: { color: HX.latar },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.8, fontSize: 30, bold: true,
      color: HX.navy, fontFace: "Arial", valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: "Perputaran Galon Depo AZ-39  |  UAS Visualisasi Data", options: { x: 0.6, y: 7.0, w: 8, h: 0.3,
      fontSize: 10, color: HX.teks2, margin: 0 } } },
  ],
  slideNumber: { x: 12.6, y: 7.0, w: 0.5, h: 0.3, color: HX.teks2, fontSize: 10 },
});

const kartu = (s, x, y, w, h, opt = {}) =>
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: opt.fill || "FFFFFF" },
    line: { color: opt.line || HX.grid, width: opt.lw || 1 }, objectName: opt.name });
const teks = (s, t, o) => s.addText(t, Object.assign({ isTextBox: true, margin: 0, fontFace: "Calibri", color: HX.teks, valign: "top" }, o));

// ================= 1. Judul =================
pres.addSection({ title: "Pembuka" });
let s = pres.addSlide({ masterName: "GELAP", sectionTitle: "Pembuka" });
teks(s, "UAS Visualisasi Data 2026", { x: 0.7, y: 0.6, w: 8, h: 0.4, fontSize: 16, color: "9CC9EC", bold: true });
teks(s, "Perputaran Galon Pelanggan Depo Air Isi Ulang AZ-39", { x: 0.7, y: 1.2, w: 7.4, h: 2.2, fontSize: 40, bold: true,
  color: "FFFFFF", fontFace: "Arial" });
teks(s, "Ke mana galon depo pergi, dan kapan galon itu tidak kembali?", { x: 0.7, y: 3.5, w: 7.2, h: 0.5, fontSize: 18,
  color: "D6E7F5", italic: true });
teks(s, [
  { text: "Muhammad Azriel Akbar", options: { bold: true, color: "FFFFFF", fontSize: 20, breakLine: true } },
  { text: "NIM 2410817110011", options: { color: "D6E7F5", fontSize: 16, breakLine: true } },
  { text: "Teknologi Informasi, Fakultas Teknik", options: { color: "D6E7F5", fontSize: 16 } },
], { x: 0.7, y: 5.3, w: 7, h: 1.2 });
teks(s, F(k.galon_belum_kembali), { x: 8.6, y: 1.5, w: 4.2, h: 1.6, fontSize: 96, bold: true, color: HX.oranye, fontFace: "Arial", align: "right" });
teks(s, "galon belum kembali ke depo", { x: 8.6, y: 3.1, w: 4.2, h: 0.4, fontSize: 18, color: "FFFFFF", align: "right" });
teks(s, `dari ${F(k.total_galon)} galon terjual dalam ${F(k.total_pesanan)} transaksi, 20 Februari sampai 3 April 2025`,
  { x: 8.6, y: 3.6, w: 4.2, h: 0.8, fontSize: 14, color: "9CC9EC", align: "right" });
s.addNotes("Perkenalan diri, judul project. Buka dengan angka 674: dari 2.285 galon yang terjual, 674 belum kembali ke depo. Presentasi ini menjelaskan dari mana kebocoran itu berasal dan apa yang bisa dilakukan.");

// ================= 2. Background, Problem, Urgensi =================
pres.addSection({ title: "Latar belakang" });
s = pres.addSlide({ masterName: "ISI", sectionTitle: "Latar belakang" });
s.addText("Background, Problem & Urgensi", { placeholder: "title" });
const alur2 = [
  ["Problem", "Depo mencatat pesanan di buku manual. Galon pinjaman ke pelanggan tidak punya catatan saldo, jadi pemilik tidak tahu siapa memegang galon depo dan berapa banyak.", HX.navy],
  ["Impact", `Aset galon hilang tanpa terdeteksi. Pada data ini, ${F(k.galon_belum_kembali)} dari ${F(k.total_galon)} galon (${R(k.pct_belum_kembali)}%) belum kembali, dan ${F(k.galon_dipinjamkan)} galon keluar sebagai pinjaman.`, HX.oranye],
  ["Kebutuhan Analisis", "Perlu tahu dari transaksi apa, hari apa, pelanggan siapa, dan saat dilayani siapa galon paling sering tidak kembali, agar tindakan depo tepat sasaran.", HX.az],
];
alur2.forEach(([judul, isi, warna], i) => {
  const x = 0.6 + i * 4.15;
  kartu(s, x, 1.6, 3.75, 4.6, { name: `kartu_${judul}` });
  s.addShape(pres.shapes.OVAL, { x: x + 0.35, y: 1.95, w: 0.75, h: 0.75, fill: { color: warna }, line: { color: warna } });
  teks(s, String(i + 1), { x: x + 0.35, y: 1.95, w: 0.75, h: 0.75, fontSize: 24, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
  teks(s, judul, { x: x + 0.35, y: 2.9, w: 3.1, h: 0.5, fontSize: 22, bold: true, color: warna, fontFace: "Arial" });
  teks(s, isi, { x: x + 0.35, y: 3.5, w: 3.1, h: 2.5, fontSize: 16, color: HX.teks, lineSpacingMultiple: 1.1 });
  if (i < 2) teks(s, "›", { x: x + 3.75, y: 3.6, w: 0.4, h: 0.6, fontSize: 32, color: HX.abu, align: "center", bold: true });
});
s.addNotes("Gunakan alur Problem, Impact, Kebutuhan Analisis. Tekankan bahwa masalahnya bukan penjualan, tetapi aset galon yang tidak terpantau.");

// ================= 3. Tujuan & Pertanyaan Analitik =================
s = pres.addSlide({ masterName: "ISI", sectionTitle: "Latar belakang" });
s.addText("Tujuan & Pertanyaan Analitik", { placeholder: "title" });
kartu(s, 0.6, 1.5, 4.2, 5.2, { fill: HX.navy, line: HX.navy, name: "tujuan" });
teks(s, "Tujuan", { x: 0.95, y: 1.8, w: 3.5, h: 0.5, fontSize: 22, bold: true, color: "FFFFFF", fontFace: "Arial" });
teks(s, "Memetakan perputaran galon depo dari 1.000 transaksi agar pemilik tahu di mana galon bocor dan tindakan apa yang paling berdampak.",
  { x: 0.95, y: 2.4, w: 3.5, h: 2.2, fontSize: 17, color: "D6E7F5" });
teks(s, "Setiap pertanyaan dijawab oleh satu insight di dashboard, laporan, dan poster.", { x: 0.95, y: 5.4, w: 3.5, h: 1.0, fontSize: 14, color: "9CC9EC", italic: true });
const tanya = [
  ["Q1", "Jenis transaksi apa yang paling banyak menyumbang galon belum kembali?", "Insight 1"],
  ["Q2", "Bagaimana tren volume galon dan omzet, serta komposisi AZ, VIT, CLEO dari waktu ke waktu?", "Insight 2"],
  ["Q3", "Apakah ada hari tertentu dengan tingkat galon belum kembali yang tidak wajar?", "Insight 3"],
  ["Q4", "Seberapa terkonsentrasi pembelian dan galon belum kembali pada pelanggan tertentu?", "Insight 4"],
  ["Q5", "Apakah tingkat galon belum kembali berbeda menurut karyawan yang melayani?", "Insight 5"],
];
tanya.forEach(([q, isi, ins], i) => {
  const y = 1.5 + i * 1.06;
  kartu(s, 5.1, y, 7.6, 0.9, { name: `pertanyaan_${q}` });
  teks(s, q, { x: 5.35, y, w: 0.7, h: 0.9, fontSize: 20, bold: true, color: HX.oranye, valign: "middle", fontFace: "Arial" });
  teks(s, isi, { x: 6.05, y, w: 5.2, h: 0.9, fontSize: 15, valign: "middle" });
  teks(s, ins, { x: 11.3, y, w: 1.25, h: 0.9, fontSize: 13, color: HX.az, bold: true, valign: "middle", align: "right" });
});
s.addNotes("Lima pertanyaan analitik ini adalah lanjutan tujuan di laporan UTS (tren, distribusi, pola peminjaman, frekuensi pelanggan), dipertajam menjadi pertanyaan yang bisa dijawab dengan angka.");

// ================= 4. Dataset =================
pres.addSection({ title: "Data" });
s = pres.addSlide({ masterName: "ISI", sectionTitle: "Data" });
s.addText("Dataset", { placeholder: "title" });
const fakta = [["Sumber", "Buku transaksi manual depo, dicatat pegawai dan pemilik"], ["Jumlah", `${F(k.total_pesanan)} record, 9 variabel`],
  ["Periode", `20 Feb sampai 3 Apr 2025 (${k.jumlah_hari} hari)`], ["Pelanggan", `${k.pelanggan_terdaftar} pelanggan terdaftar + ${k.transaksi_nn} transaksi pembeli sekali (NN)`],
  ["Kondisi data", "Tanpa sel kosong dan duplikat, identitas pelanggan dan karyawan sudah dianonimkan"]];
fakta.forEach(([a, b], i) => {
  const y = 1.5 + i * 1.04;
  teks(s, a, { x: 0.6, y, w: 4.3, h: 0.35, fontSize: 13, color: HX.teks2, bold: true });
  teks(s, b, { x: 0.6, y: y + 0.33, w: 4.3, h: 0.65, fontSize: 16, color: HX.teks });
});
const hdr = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: HX.navy }, fontSize: 13 } });
const atribut = [
  ["id_pesanan", "Nomor unik transaksi (teks 4 digit)"], ["tanggal_pesanan", "Tanggal transaksi"],
  ["kode_pelanggan", "Kode anonim pelanggan (C001 dst., NN = pembeli sekali)"], ["jenis_galon", "AZ, VIT, atau CLEO"],
  ["jumlah_galon_dipesan", "Galon terisi yang dibeli"], ["galon_dipakai", "Galon pinjaman depo ke pelanggan"],
  ["galon_kembali", "Galon kosong yang dikembalikan"], ["total_harga", "Nilai transaksi (Rp)"],
  ["kode_karyawan", "Kode anonim karyawan (K01, K02, K03)"],
];
s.addTable([[hdr("Atribut"), hdr("Keterangan")], ...atribut.map(([a, b], i) => [
  { text: a, options: { fontFace: "Calibri", bold: true, color: HX.navy, fill: { color: i % 2 ? HX.latar : "FFFFFF" } } },
  { text: b, options: { color: HX.teks, fill: { color: i % 2 ? HX.latar : "FFFFFF" } } }])],
  { x: 5.3, y: 1.5, w: 7.4, colW: [2.5, 4.9], fontSize: 13, fontFace: "Calibri", border: { type: "solid", color: HX.grid, pt: 0.75 }, rowH: 0.47, valign: "middle" });
s.addNotes("Dataset sama dengan laporan UTS, diperluas dari 482 menjadi 1.000 record. Sebut K01 dan K02 bergantian sampai 24 Maret, mulai 25 Maret K03 bekerja sendiri.");

// ================= 5. Data Processing & KPI =================
s = pres.addSlide({ masterName: "ISI", sectionTitle: "Data" });
s.addText("Data Processing & KPI", { placeholder: "title" });
const tahap = [
  ["Raw", "dataset_raw.csv\n1.000 baris, 9 kolom"],
  ["Cleaning", "Cek kosong, duplikat, 12 aturan data, rename kode_karyawan, id 4 digit, datetime"],
  ["Processing", "11 kolom turunan: minggu, hari, paruh, status pelanggan, pinjam galon, selisih galon"],
  ["KPI", "5 KPI + angka insight otomatis ke INSIGHT_REGISTER.md"],
  ["Visualization", "Dashboard Streamlit + Plotly, grafik laporan, PPT, poster"],
];
tahap.forEach(([j, isi], i) => {
  const x = 0.6 + i * 2.5;
  kartu(s, x, 1.45, 2.25, 2.35, { fill: i === 3 ? HX.navy : "FFFFFF", line: i === 3 ? HX.navy : HX.grid, name: `tahap_${j}` });
  teks(s, j, { x: x + 0.2, y: 1.6, w: 1.9, h: 0.45, fontSize: 18, bold: true, color: i === 3 ? "FFFFFF" : HX.navy, fontFace: "Arial" });
  teks(s, isi, { x: x + 0.2, y: 2.1, w: 1.9, h: 1.6, fontSize: 13, color: i === 3 ? "D6E7F5" : HX.teks });
  if (i < 4) teks(s, "›", { x: x + 2.25, y: 2.2, w: 0.25, h: 0.6, fontSize: 30, color: HX.abu, align: "center", bold: true });
});
const kpis = [
  [F(k.total_pesanan), "Total Pesanan", "transaksi"], [F(k.total_galon), "Total Galon Terjual", "galon"],
  [R(k.rata_galon_per_transaksi, 2), "Rata-rata Galon per Transaksi", "galon"],
  [`${R(k.pct_belum_kembali)}%`, "Persentase Galon Belum Kembali", `${F(k.galon_belum_kembali)} galon`],
  [F(k.galon_dipinjamkan), "Galon Dipinjamkan Depo", "galon"],
];
kpis.forEach(([v, l, sat], i) => {
  const x = 0.6 + i * 2.5, alert = i === 3;
  kartu(s, x, 4.15, 2.25, 1.75, { fill: alert ? HX.oranyeMuda : "FFFFFF", line: alert ? HX.oranye : HX.grid, name: `kpi_${i + 1}` });
  teks(s, v, { x: x + 0.15, y: 4.3, w: 1.95, h: 0.7, fontSize: 32, bold: true, color: alert ? HX.oranye : HX.navy, fontFace: "Arial" });
  teks(s, l, { x: x + 0.15, y: 5.0, w: 1.95, h: 0.55, fontSize: 13, bold: true, color: HX.teks });
  teks(s, sat, { x: x + 0.15, y: 5.5, w: 1.95, h: 0.3, fontSize: 11, color: HX.teks2 });
});
teks(s, "Galon belum kembali per transaksi = max(jumlah_galon_dipesan minus galon_kembali, 0). Kelebihan galon kembali dihitung 0 dan tidak dinetting.",
  { x: 0.6, y: 6.15, w: 12.1, h: 0.5, fontSize: 12, color: HX.teks2, italic: true });
s.addNotes(`Jelaskan alur dari data mentah sampai visualisasi. Definisi KPI 4: kelebihan galon kembali (${k.transaksi_lebih_kembali} transaksi, ${k.galon_lebih_kembali} galon) tidak dipakai untuk menutup kekurangan transaksi lain, supaya tidak menyembunyikan kebocoran.`);

// ================= 6. Rancangan Visualisasi =================
pres.addSection({ title: "Visualisasi" });
s = pres.addSlide({ masterName: "ISI", sectionTitle: "Visualisasi" });
s.addText("Rancangan Visualisasi", { placeholder: "title" });
const rancang = [
  ["Stacked bar 100%", "Kontribusi pinjam galon", "membandingkan porsi transaksi dengan porsi galon belum kembali"],
  ["Line chart", "Tren harian", "melihat naik turun per hari, Sabtu ditandai lingkaran"],
  ["Stacked bar 100%", "Jenis galon per minggu", "pergeseran komposisi AZ, VIT, CLEO terlihat jelas"],
  ["Bar chart", "% per hari dan per karyawan", "perbandingan antarkategori, satu batang disorot oranye"],
  ["Treemap", "Peta pelanggan", "visualisasi tidak biasa: luas = frekuensi, warna = galon belum kembali"],
  ["Bar horizontal", "10 pelanggan teratas", "pelengkap treemap, urut terbesar"],
  ["Histogram", "Jumlah galon per transaksi", "melihat sebaran ukuran pesanan"],
];
s.addTable([[hdr("Chart"), hdr("Untuk"), hdr("Alasan")], ...rancang.map((r, i) => r.map((t, j) => ({ text: t,
  options: { bold: j === 0, color: j === 0 ? HX.navy : HX.teks, fill: { color: i % 2 ? HX.latar : "FFFFFF" } } })))],
  { x: 0.6, y: 1.45, w: 6.6, colW: [1.7, 1.9, 3.0], fontSize: 12, fontFace: "Calibri", border: { type: "solid", color: HX.grid, pt: 0.75 }, rowH: 0.56, valign: "middle" });
s.addImage({ path: CH("wireframe_dashboard.png"), x: 7.5, y: 1.45, w: 5.2, h: 3.81, objectName: "wireframe" });
teks(s, "Layout dashboard: filter di samping, KPI dan insight di atas, chart di tengah, rekomendasi di bawah. Oranye hanya untuk hal yang perlu perhatian.",
  { x: 7.5, y: 5.4, w: 5.2, h: 0.9, fontSize: 13, color: HX.teks2 });
s.addNotes("Pie chart dari rencana UTS diganti bar chart karena perbandingan antarkategori lebih mudah dibaca dengan panjang batang. Treemap tetap dipakai sebagai visualisasi tidak biasa untuk memetakan pelanggan inti, tetap, jarang, dan pembeli sekali, dilengkapi bar chart untuk peringkat. Palet AZ, VIT, CLEO sudah diuji aman untuk buta warna.");

// ================= 7. Dashboard Final =================
s = pres.addSlide({ masterName: "ISI", sectionTitle: "Visualisasi" });
s.addText("Dashboard Final", { placeholder: "title" });
const ssFull = path.join(ROOT, "screenshots/dashboard_full.png");
const ssTop = path.join(ROOT, "screenshots/dashboard_slide.png");
if (fs.existsSync(ssFull)) {
  // kiri: dashboard satu halaman penuh; tengah: bagian atas diperbesar agar terbaca
  kartu(s, 0.6, 1.4, 2.95, 5.3, { name: "dashboard_penuh_bingkai" });
  s.addImage({ path: ssFull, x: 0.65, y: 1.45, w: 2.85, h: 5.2, sizing: { type: "contain", w: 2.85, h: 5.2 }, objectName: "screenshot_dashboard_penuh" });
  if (fs.existsSync(ssTop)) {
    s.addImage({ path: ssTop, x: 3.75, y: 1.4, w: 5.5, h: 3.4, objectName: "screenshot_dashboard_atas" });
  }
  teks(s, "Kiri: dashboard satu halaman penuh berisi KPI, 5 insight, grafik, dan rekomendasi.\nTengah: bagian KPI dan insight card diperbesar.\nDemo langsung menunjukkan filter dan detail WHAT, WHY, SO WHAT, NOW WHAT.",
    { x: 3.75, y: 5.0, w: 5.5, h: 1.6, fontSize: 13, color: HX.teks2 });
} else {
  kartu(s, 0.6, 1.4, 8.6, 5.3, { fill: "FFFFFF", line: HX.oranye, lw: 2, name: "screenshot_dashboard" });
  teks(s, "GANTI DENGAN SCREENSHOT DASHBOARD\n(streamlit run dashboard/app.py, lalu screenshot satu layar penuh)",
    { x: 0.9, y: 3.4, w: 8.0, h: 1.2, fontSize: 18, color: HX.oranye, bold: true, align: "center", valign: "middle" });
}
const komp = [["5 KPI card", "angka berubah sesuai filter"], ["5 insight card", "ringkas + detail WHAT sampai NOW WHAT"],
  ["7 chart interaktif", "hover, zoom, toggle galon/omzet"], ["5 filter", "tanggal, jenis, karyawan, transaksi, status"],
  ["Callout dinamis", "teks insight ikut filter"], ["Rekomendasi + data", "5 aksi, tabel, unduh CSV"]];
komp.forEach(([a, b], i) => {
  const y = 1.45 + i * 0.88;
  teks(s, a, { x: 9.55, y, w: 3.2, h: 0.4, fontSize: 16, bold: true, color: HX.navy });
  teks(s, b, { x: 9.55, y: y + 0.37, w: 3.2, h: 0.4, fontSize: 13, color: HX.teks2 });
});
s.addNotes("DEMO LANGSUNG di slide ini. Urutan demo: 1. tunjukkan KPI dan 5 insight card, 2. filter jenis transaksi = Tukar galon, lihat persentase belum kembali turun ke sekitar 15,7%, 3. pilih karyawan K02 saja lalu K01 saja, 4. toggle komposisi ke Omzet, 5. arahkan kursor ke Sabtu di chart per hari.");

// ================= 8. Key Insights =================
pres.addSection({ title: "Insight" });
s = pres.addSlide({ masterName: "ISI", sectionTitle: "Insight" });
s.addText("Key Insights", { placeholder: "title" });
kartu(s, 0.6, 1.4, 4.6, 5.3, { name: "insight1" });
teks(s, "Insight 1  |  Kontribusi", { x: 0.85, y: 1.55, w: 4.1, h: 0.35, fontSize: 13, bold: true, color: HX.oranye });
teks(s, [
  { text: `${i1.blm_pinjam}`, options: { color: HX.oranye } }, { text: " + ", options: { color: HX.teks2 } },
  { text: `${i1.blm_tukar}`, options: { color: "D9824A" } },
], { x: 0.85, y: 1.9, w: 4.1, h: 0.95, fontSize: 54, bold: true, fontFace: "Arial", valign: "middle" });
teks(s, `galon: ${R(k.pct_belum_kembali)}% galon belum kembali berasal dari dua masalah, yaitu galon pinjaman dan galon kurang saat tukar. ${R(i1.pct_pinjam_lama)}% galon pinjaman dipinjam pelanggan lama, ${i1.top_peminjam} sampai ${i1.top_peminjam_kali} kali.`,
  { x: 0.85, y: 2.9, w: 4.1, h: 1.1, fontSize: 14 });
const nb = i1.blm_pinjam - i1.pinjam_lama;
s.addChart(pres.charts.BAR, [
  { name: "Galon pinjaman / pelanggan lama", labels: ["Belum kembali (674)", "Galon pinjaman (373)"], values: [i1.pct_blm_dari_pinjam, i1.pct_pinjam_lama] },
  { name: "Kurang saat tukar / pelanggan baru", labels: ["Belum kembali (674)", "Galon pinjaman (373)"], values: [i1.pct_blm_dari_tukar, Math.round((100 - i1.pct_pinjam_lama) * 10) / 10] },
], { x: 0.75, y: 4.05, w: 4.3, h: 2.55, barDir: "bar", barGrouping: "percentStacked", chartColors: [HX.oranye, "F6B48A"],
  showValue: true, dataLabelPosition: "ctr", dataLabelFormatCode: '0"%"', dataLabelColor: HX.teks, dataLabelFontSize: 12, dataLabelFontBold: true,
  dataLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", valAxisHidden: true, catAxisLabelColor: HX.teks, catAxisLabelFontSize: 11,
  valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: true, legendPos: "b", legendFontSize: 10, legendFontFace: "+mn-lt",
  barGapWidthPct: 55, catAxisOrientation: "maxMin" });
// grafik mini: dua seri bertumpuk agar satu batang bisa disorot oranye
const mini = (sl, x, y, w, h, labels, sorot, nilai, opt = {}) => {
  sl.addChart(pres.charts.BAR, [
    { name: "sorot", labels, values: labels.map((l, j) => (l === sorot ? nilai[j] : 0)) },
    { name: "lain", labels, values: labels.map((l, j) => (l === sorot ? 0 : nilai[j])) },
  ], Object.assign({ x, y, w, h, barDir: "col", barGrouping: "stacked", chartColors: [HX.oranye, opt.lain || HX.abu],
    valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
    catAxisLabelColor: HX.teks2, catAxisLabelFontSize: 9, catAxisLabelFontFace: "+mn-lt", catAxisLineShow: false, barGapWidthPct: 40 }, opt.extra || {}));
};
const hariS = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"];
const kecil = [
  ["Insight 2  |  Tren", `+${R(i2.chg_galon)}% vs ${R(i2.chg_omzet)}%`, `Galon naik, omzet turun. Porsi VIT+CLEO turun ${R(i2.premium_p1)}% ke ${R(i2.premium_p2)}%, padahal harganya ±${R(i2.rasio_harga)}x AZ.`,
    (sl, x, y) => sl.addChart(pres.charts.BAR, [
      { name: "Paruh 1", labels: ["Galon", "Omzet"], values: [100, 100] },
      { name: "Paruh 2", labels: ["Galon", "Omzet"], values: [100 + i2.chg_galon, 100 + i2.chg_omzet] },
    ], { x, y, w: 3.1, h: 1.05, barDir: "col", barGrouping: "clustered", chartColors: [HX.abu, HX.az], valAxisHidden: true,
      valAxisMinVal: 70, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: true, legendPos: "r", legendFontSize: 9,
      legendFontFace: "+mn-lt", catAxisLabelColor: HX.teks2, catAxisLabelFontSize: 9, catAxisLabelFontFace: "+mn-lt", barGapWidthPct: 50 })],
  ["Insight 3  |  Anomali", `Sabtu ${R(i3.pct_sabtu)}%`, `galon belum kembali, hampir 2x hari lain yang ${R(i3.pct_hari_lain)}%, di ${i3.sabtu_di_atas} dari ${i3.jumlah_sabtu} Sabtu.`,
    (sl, x, y) => mini(sl, x, y, 3.1, 1.05, hariS, "Sab", Object.values(M.chart.per_hari))],
  ["Insight 4  |  Konsentrasi", `${R(i4.pct_blm_top10)}%`, `galon belum kembali ditahan 10 pelanggan, atau ${R(i4.pct_pelanggan_top10)}% pelanggan. ${i4.top1_kode} menahan ${i4.top1_blm} galon.`,
    (sl, x, y) => mini(sl, x, y, 3.1, 1.05, i4.top10_blm_kode, i4.top1_kode, i4.top10_blm_nilai, { lain: HX.navy, extra: { catAxisLabelFontSize: 7 } })],
  ["Insight 5  |  Gap SOP", `K02 ${R(i5.k02)}%`, `vs K01 ${R(i5.k01)}% galon belum kembali saat tukar. K03 sendiri tetap ${R(i5.k03)}%.`,
    (sl, x, y) => mini(sl, x, y, 3.1, 1.05, ["K01", "K02", "K03"], "K02", [i5.k01, i5.k02, i5.k03])],
];
kecil.forEach(([tag, big, isi, grafik], i) => {
  const x = 5.5 + (i % 2) * 3.65, y = 1.4 + Math.floor(i / 2) * 2.7;
  kartu(s, x, y, 3.45, 2.5, { name: `insight${i + 2}` });
  teks(s, tag, { x: x + 0.2, y: y + 0.1, w: 3.05, h: 0.3, fontSize: 12, bold: true, color: HX.oranye });
  teks(s, big, { x: x + 0.2, y: y + 0.38, w: 3.05, h: 0.45, fontSize: 22, bold: true, color: HX.navy, fontFace: "Arial", valign: "middle" });
  grafik(s, x + 0.15, y + 0.85);
  teks(s, isi, { x: x + 0.2, y: y + 1.92, w: 3.05, h: 0.55, fontSize: 11 });
});
s.addNotes("Bacakan dengan pola WHAT, WHY singkat. Insight 1 jadi pembuka: angka 29,5% sebenarnya dua masalah berbeda, yaitu galon pinjaman yang 85% justru dipinjam pelanggan lama yang meminjam berulang, dan kekurangan galon kosong saat tukar. Karena masalahnya beda, solusinya juga beda. Insight 2: penurunan VIT/CLEO bertepatan dengan Ramadan, ini kemungkinan, bukan kepastian. Insight 5: dibingkai sebagai SOP, bukan menyalahkan karyawan.");

// ================= 9. Impact & Recommendation =================
s = pres.addSlide({ masterName: "ISI", sectionTitle: "Insight" });
s.addText("Impact & Recommendation", { placeholder: "title" });
const rek = [
  [`${i1.blm_pinjam} galon pinjaman + ${i1.blm_tukar} kurang saat tukar`, `${R(i1.pct_pinjam_lama)}% pinjaman dipegang pelanggan lama, tanpa catatan saldo`, "Buku saldo pinjaman, pinjam lagi hanya jika yang lama kembali"],
  [`Galon +${R(i2.chg_galon)}%, omzet ${R(i2.chg_omzet)}%`, `VIT+CLEO ${R(i2.pct_galon_premium)}% galon tetapi ${R(i2.pct_omzet_premium)}% omzet`, "Pantau omzet AZ, VIT, CLEO tiap minggu, jaga stok VIT/CLEO"],
  [`Sabtu ${R(i3.pct_sabtu)}% vs ${R(i3.pct_hari_lain)}%`, `Sabtu menyumbang ${R(i3.pct_blm_dari_sabtu)}% galon belum kembali`, "Catat Sabtu, tagih Senin, pembeli sekali bayar jaminan galon"],
  [`10 pelanggan = ${R(i4.pct_blm_top10)}%`, `${i4.blm_top10} galon cukup ditangani lewat 10 pelanggan`, "Rekonsiliasi saldo galon mingguan + program loyalitas"],
  [`K02 ${R(i5.k02)}% vs K01 ${R(i5.k01)}%`, `Sekitar ${i5.potensi_galon} galon bisa kembali jika setara K01`, "Hitung galon kosong tiap ganti shift atau tutup depo"],
];
["Insight", "Impact", "Recommendation"].forEach((h, j) => {
  const x = [0.6, 4.75, 8.6][j], w = [3.9, 3.6, 4.1][j];
  teks(s, h, { x, y: 1.35, w, h: 0.4, fontSize: 16, bold: true, color: [HX.navy, HX.oranye, HX.az][j] });
});
rek.forEach((r, i) => {
  const y = 1.85 + i * 0.97;
  kartu(s, 0.6, y, 12.1, 0.85, { name: `rek_${i + 1}` });
  [[0.8, 3.7, true, HX.navy], [4.75, 3.6, false, HX.teks], [8.6, 3.95, true, HX.az]].forEach(([x, w, b, col], j) => {
    teks(s, r[j], { x, y, w, h: 0.85, fontSize: 14, bold: b, color: col, valign: "middle" });
  });
  teks(s, "›", { x: 4.45, y, w: 0.3, h: 0.85, fontSize: 24, color: HX.abu, valign: "middle", align: "center" });
  teks(s, "›", { x: 8.3, y, w: 0.3, h: 0.85, fontSize: 24, color: HX.abu, valign: "middle", align: "center" });
});
s.addNotes("Semua rekomendasi sederhana dan bisa langsung dijalankan tanpa aplikasi baru. Prioritas: buku saldo pinjaman dan cek Sabtu, karena keduanya menyentuh porsi kebocoran terbesar.");

// ================= 10. Poster & Kesimpulan =================
pres.addSection({ title: "Penutup" });
s = pres.addSlide({ masterName: "GELAP", sectionTitle: "Penutup" });
s.addImage({ path: path.join(ROOT, "poster/Poster_A3_GalonAZ39.png"), x: 0.6, y: 0.45, w: 4.67, h: 6.6, objectName: "poster" });
teks(s, "Poster A3 & Kesimpulan", { x: 5.8, y: 0.5, w: 7, h: 0.7, fontSize: 30, bold: true, color: "FFFFFF", fontFace: "Arial" });
const simpul = [
  `Galon belum kembali berasal dari dua masalah, yaitu ${i1.blm_pinjam} galon pinjaman dan ${i1.blm_tukar} galon kurang saat tukar. ${R(i1.pct_pinjam_lama)}% galon pinjaman dipinjam pelanggan lama.`,
  `Kebocoran tidak merata: Sabtu, 10 pelanggan inti, dan cara melayani di kasir adalah titik masuk paling efektif.`,
  `Volume naik tidak selalu berarti omzet naik. Omzet turun ${R(Math.abs(i2.chg_omzet))}%, jadi komposisi jenis galon perlu dipantau.`,
  "Pencatatan sederhana berupa buku saldo pinjaman dan hitung galon kosong tiap ganti shift sudah cukup untuk mulai menutup kebocoran.",
];
teks(s, simpul.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < simpul.length - 1, paraSpaceAfter: 12 } })),
  { x: 5.8, y: 1.45, w: 6.9, h: 3.9, fontSize: 17, color: "FFFFFF" });
kartu(s, 5.8, 5.55, 6.9, 1.2, { fill: "15507F", line: "15507F", name: "info_poster" });
teks(s, "Poster dicetak A3 dan dipajang di mading. Dashboard, kode, dan poster tersedia di GitHub dan LinkedIn.",
  { x: 6.05, y: 5.55, w: 6.4, h: 1.2, fontSize: 14, color: "D6E7F5", valign: "middle" });
s.addNotes("Tutup dengan kesimpulan dan ajakan bertanya. Sebutkan poster sudah dipajang di mading.");

(async () => {
  const out = path.join(ROOT, "presentasi/PPT_UAS_GalonAZ39.pptx");
  await pres.writeFile({ fileName: out });
  if (applyTheme) await applyTheme(out, THEME);
  console.log("OK", out);
})();
