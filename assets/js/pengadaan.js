// Harga perkiraan sendiri (HPS) dan saran metode pemilihan penyedia.
// Dasar: Perpres 16/2018 sebagaimana diubah terakhir dengan Perpres 46/2025 (Pasal 20, 26, 28, 38, 41, 50, 65).
import { bacaUang, rupiah, terbilangRupiah, tanggal, isoHariIni } from './angka.js?v=e39c6fe309';
import { PPN, TARIF_EFEKTIF_PPN } from './pajak.js?v=d8827d98e4';

export const JENIS_PBJ = [
  { id: 'barang', nama: 'Barang', pl: 200e6, spk: 200e6 },
  { id: 'konstruksi', nama: 'Pekerjaan konstruksi', pl: 400e6, spk: 400e6 },
  { id: 'konsultansi', nama: 'Jasa konsultansi', pl: 100e6, spk: 100e6 },
  { id: 'lainnya', nama: 'Jasa lainnya', pl: 200e6, spk: 200e6 },
];
export const BATAS = { bukti: 10e6, kuitansi: 50e6, elektronik: 50e6, tanpaHPS: 10e6, epTanpaHPS: 100e6, umk: 15e9 };
const jenisDari = (id) => JENIS_PBJ.find((j) => j.id === id) || JENIS_PBJ[0];

// Bentuk kontrak menurut nilai (Pasal 28).
export function bentukKontrak(jenis, nilai, katalog) {
  if (katalog) return 'Surat pesanan';
  const j = jenisDari(jenis);
  if (jenis === 'barang' || jenis === 'lainnya') {
    if (nilai <= BATAS.bukti) return 'Bukti pembelian/pembayaran';
    if (nilai <= BATAS.kuitansi) return 'Kuitansi';
  }
  return nilai <= j.spk ? 'Surat perintah kerja (SPK)' : 'Surat perjanjian';
}

// Saran metode pemilihan. o: {jenis, nilai, katalog, tertentu, cepat}
export function saranMetode(o) {
  const j = jenisDari(o.jenis), nilai = Math.max(0, Number(o.nilai) || 0), konsul = j.id === 'konsultansi';
  const catatan = [];
  let metode, alasan, pelaksana, elektronik;
  if (o.katalog) {
    metode = 'E-purchasing';
    alasan = 'Barang/jasa sudah tersedia di katalog elektronik, sehingga e-purchasing wajib dipakai kecuali kebutuhan tidak terpenuhi dari segi volume, spesifikasi, waktu, lokasi, atau layanan, atau ada metode lain yang lebih efisien atau efektif menurut kajian PPK.';
    pelaksana = 'PPK atau Pejabat Pengadaan';
    elektronik = 'Melalui katalog elektronik';
    if (nilai <= BATAS.epTanpaHPS) catatan.push('HPS tidak diwajibkan untuk e-purchasing sampai Rp100 juta.');
  } else if (o.tertentu) {
    metode = 'Penunjukan Langsung';
    alasan = 'Hanya untuk keadaan tertentu yang kriterianya diatur dalam Perpres. Dokumentasikan dasar keadaan tertentu tersebut.';
    pelaksana = 'Pokja Pemilihan pada UKPBJ';
    elektronik = 'Wajib memakai aplikasi sistem pengadaan elektronik yang memiliki fitur transaksi';
  } else if (nilai <= j.pl) {
    metode = 'Pengadaan Langsung';
    alasan = `Nilai ${j.nama.toLowerCase()} paling banyak ${rupiah(j.pl)}.`;
    pelaksana = 'Pejabat Pengadaan';
    elektronik = konsul || nilai > BATAS.elektronik ? 'Wajib memakai aplikasi sistem pengadaan elektronik yang memiliki fitur transaksi' : 'Aplikasi sistem pengadaan elektronik tidak diwajibkan untuk nilai sampai Rp50 juta';
  } else if (konsul) {
    metode = 'Seleksi';
    alasan = `Nilai jasa konsultansi di atas ${rupiah(j.pl)}.`;
    pelaksana = 'Pokja Pemilihan pada UKPBJ';
    elektronik = 'Wajib memakai aplikasi sistem pengadaan elektronik';
  } else if (o.cepat) {
    metode = 'Tender cepat';
    alasan = `Nilai di atas batas pengadaan langsung (${rupiah(j.pl)}), spesifikasi dan volume sudah rinci, dan pelaku usaha sudah terkualifikasi dalam sistem informasi kinerja penyedia.`;
    pelaksana = 'Pokja Pemilihan pada UKPBJ';
    elektronik = 'Wajib memakai aplikasi sistem pengadaan elektronik';
  } else {
    metode = 'Tender';
    alasan = `Nilai di atas batas pengadaan langsung ${j.nama.toLowerCase()} (${rupiah(j.pl)}).`;
    pelaksana = 'Pokja Pemilihan pada UKPBJ';
    elektronik = 'Wajib memakai aplikasi sistem pengadaan elektronik';
    catatan.push('Tender cepat dapat dipakai bila spesifikasi dan volume pekerjaan sudah rinci dan pelaku usaha sudah terkualifikasi dalam sistem informasi kinerja penyedia.');
  }
  if (!o.katalog && nilai <= BATAS.tanpaHPS) catatan.push('HPS tidak diwajibkan untuk pengadaan sampai Rp10 juta, tetapi tetap berguna sebagai pembanding harga.');
  if (nilai > 0 && nilai <= BATAS.umk && j.id !== 'konsultansi') catatan.push('Paket sampai Rp15 miliar dicadangkan untuk usaha mikro, usaha kecil, dan koperasi, kecuali bila menuntut kemampuan teknis yang tidak dapat dipenuhi mereka.');
  if (metode === 'Pengadaan Langsung' || metode === 'E-purchasing') catatan.push('Dilarang memecah pengadaan menjadi beberapa paket dengan maksud menghindari tender atau seleksi.');
  return { metode, alasan, pelaksana, elektronik, kontrak: bentukKontrak(j.id, nilai, o.katalog), catatan, jenis: j };
}

// ---------------------------------------------------------------- hitungan HPS
export const METODE_ACUAN = [['rata', 'Rata-rata'], ['median', 'Nilai tengah (median)'], ['terendah', 'Terendah'], ['tertinggi', 'Tertinggi']];
export const PILIHAN_PPN = [['efektif', 'PPN 12% x DPP 11/12 (efektif 11%)'], ['penuh', 'PPN 12% penuh (barang mewah)'], ['tanpa', 'Tanpa PPN']];
export const PEMBULATAN = [['ribu', 'Dibulatkan ke bawah ke ribuan'], ['ratus', 'Dibulatkan ke bawah ke ratusan'], ['tanpa', 'Tanpa pembulatan']];
const tarifPPN = (m) => (m === 'penuh' ? PPN.tarif : m === 'tanpa' ? 0 : TARIF_EFEKTIF_PPN);

function acuan(harga, metode) {
  const h = harga.filter((x) => x > 0).sort((a, b) => a - b);
  if (!h.length) return null;
  if (metode === 'terendah') return h[0];
  if (metode === 'tertinggi') return h[h.length - 1];
  if (metode === 'median') return h.length % 2 ? h[(h.length - 1) / 2] : (h[h.length / 2 - 1] + h[h.length / 2]) / 2;
  return h.reduce((a, b) => a + b, 0) / h.length;
}
const sen = (x) => Math.round(x * 100) / 100;

// st: {item:[{u, v, s, h:[...]}], metode, termasukPPN, ppn, untung, bulat}
export function hitungHPS(st) {
  const tarif = tarifPPN(st.ppn), untung = Math.max(0, Number(String(st.untung).replace(',', '.')) || 0) / 100;
  const item = st.item.map((it) => {
    const harga = (it.h || []).map((x) => bacaUang(x) || 0);
    const vol = Math.max(0, Number(String(it.v || '').replace(',', '.')) || 0);
    let a = acuan(harga, st.metode);
    if (a != null && st.termasukPPN && tarif > 0) a = a / (1 + tarif);
    const isi = harga.filter((x) => x > 0);
    const sebar = isi.length > 1 ? Math.max(...isi) / Math.min(...isi) - 1 : 0;
    const aR = a == null ? null : sen(a);
    return { harga, vol, acuan: aR, jumlah: aR == null ? 0 : sen(aR * vol), sebar, jumlahSumber: isi.length };
  });
  const dasar = sen(item.reduce((s, x) => s + x.jumlah, 0));
  const nilaiUntung = sen(dasar * untung);
  const sebelumPPN = sen(dasar + nilaiUntung);
  const ppn = sen(sebelumPPN * tarif);
  const total = sen(sebelumPPN + ppn);
  const kelipatan = st.bulat === 'ribu' ? 1000 : st.bulat === 'ratus' ? 100 : 0;
  const hps = kelipatan ? Math.floor(total / kelipatan + 1e-9) * kelipatan : Math.round(total);
  return { item, dasar, untung, nilaiUntung, sebelumPPN, tarif, ppn, total, hps, selisihBulat: sen(total - hps) };
}

// ---------------------------------------------------------------- antarmuka
const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const simpan = (k, v) => { try { localStorage.setItem('bendaharaku:' + k, JSON.stringify(v)); } catch (e) { /* penyimpanan tidak tersedia */ } };
const ambil = (k, d) => { try { const v = JSON.parse(localStorage.getItem('bendaharaku:' + k)); return v == null ? d : v; } catch (e) { return d; } };
const persen = (x) => (Math.round(x * 1000) / 10).toString().replace('.', ',') + '%';
const angkaID = (x) => (Math.round(x * 100) / 100).toLocaleString('id-ID', { maximumFractionDigits: 2 });
function tampilDukung() { const d = $('.dukung'); if (d) d.hidden = false; }
function salin(teks, tombol) {
  const asli = tombol.textContent, beres = (t) => { tombol.textContent = t; setTimeout(() => { tombol.textContent = asli; }, 2000); };
  const cadangan = () => {
    const ta = document.createElement('textarea'); ta.value = teks; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); beres('Tersalin'); } catch (e) { beres('Gagal menyalin'); }
    ta.remove();
  };
  if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(teks).then(() => beres('Tersalin'), cadangan); else cadangan();
}
function unduh(nama, isi, jenis) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([isi], { type: jenis }));
  a.download = nama; document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}
function cetakDengan(kelas) {
  document.body.classList.add(kelas);
  window.print();
  setTimeout(() => document.body.classList.remove(kelas), 600);
}
function kartuMetode(s) {
  return `<dl class="metode-dl"><dt>Metode pemilihan</dt><dd class="huruf">${esc(s.metode)}</dd><dt>Bentuk kontrak</dt><dd class="huruf">${esc(s.kontrak)}</dd>
    <dt>Pelaksana</dt><dd class="huruf">${esc(s.pelaksana)}</dd></dl>
    <p class="metode-alasan">${esc(s.alasan)}</p><ul class="catatan"><li>${esc(s.elektronik)}.</li>${s.catatan.map((c) => `<li>${esc(c)}</li>`).join('')}</ul>`;
}

// ---- halaman cek metode
export function alatMetode(akar) {
  const st = Object.assign({ jenis: 'barang', nilai: '', katalog: false, tertentu: false, cepat: false }, ambil('metode', {}));
  const iNilai = $('#m-nilai', akar), out = $('.struk', akar);
  $$('input[name="m-jenis"]', akar).forEach((r) => { r.checked = r.value === st.jenis; });
  iNilai.value = st.nilai; $('#m-katalog', akar).checked = !!st.katalog; $('#m-tertentu', akar).checked = !!st.tertentu; $('#m-cepat', akar).checked = !!st.cepat;
  function render() {
    st.jenis = ($('input[name="m-jenis"]:checked', akar) || {}).value || 'barang';
    st.nilai = iNilai.value; st.katalog = $('#m-katalog', akar).checked; st.tertentu = $('#m-tertentu', akar).checked; st.cepat = $('#m-cepat', akar).checked;
    simpan('metode', st);
    $('[data-cepat]', akar).hidden = st.jenis === 'konsultansi';
    const nilai = bacaUang(st.nilai);
    if (!nilai) { out.innerHTML = '<h2>Metode pemilihan</h2><p class="kosong">Isi nilai paket (HPS atau pagu) untuk melihat sarannya.</p>'; return; }
    const s = saranMetode({ jenis: st.jenis, nilai, katalog: st.katalog, tertentu: st.tertentu, cepat: st.cepat });
    out.innerHTML = `<h2>Metode pemilihan</h2><p class="jenis">${esc(s.jenis.nama)}, ${rupiah(nilai)}</p>
      <div class="bayar"><span>Disarankan</span><b class="huruf-besar">${esc(s.metode)}</b></div>${kartuMetode(s)}`;
    tampilDukung();
  }
  akar.addEventListener('input', render); akar.addEventListener('change', render);
  render();
}

// ---- halaman kalkulator HPS
export function alatHPS(akar) {
  const thn = new Date().getMonth() >= 9 ? new Date().getFullYear() + 1 : new Date().getFullYear();
  const kosong = () => ({ u: '', v: '1', s: '', h: ['', '', ''] });
  const bawaan = { paket: '', tahun: String(thn), jenis: 'barang', pagu: '', katalog: false, metode: 'rata', termasukPPN: true, ppn: 'efektif', untung: '0', bulat: 'ribu',
    label: ['Survei toko A', 'Survei toko B', 'Toko daring'], kota: '', tgl: isoHariIni(), ppk: '', nip: '', item: [kosong()] };
  const st = Object.assign({}, bawaan, ambil('hps', {}));
  st.item = (Array.isArray(st.item) && st.item.length ? st.item : [kosong()]).slice(0, 200).map((x) => ({ u: String(x.u || ''), v: String(x.v ?? '1'), s: String(x.s || ''), h: [0, 1, 2].map((k) => String((x.h || [])[k] || '')) }));
  st.label = [0, 1, 2].map((k) => String((st.label || [])[k] || bawaan.label[k]));
  const daftar = $('.hps-daftar', akar), out = $('.struk', akar), lembar = $('.lembar-cetak', akar);
  const simpanSt = () => simpan('hps', st);

  // isi kontrol global
  $('#h-paket', akar).value = st.paket; $('#h-tahun', akar).value = st.tahun; $('#h-pagu', akar).value = st.pagu; $('#h-katalog', akar).checked = !!st.katalog;
  $('#h-metode', akar).value = st.metode; $('#h-ppn', akar).value = st.ppn; $('#h-untung', akar).value = st.untung; $('#h-bulat', akar).value = st.bulat;
  $$('input[name="h-jenis"]', akar).forEach((r) => { r.checked = r.value === st.jenis; });
  $$('input[name="h-termasuk"]', akar).forEach((r) => { r.checked = r.value === (st.termasukPPN ? 'ya' : 'tidak'); });
  $$('[data-label]', akar).forEach((x) => { x.value = st.label[+x.dataset.label]; });
  $$('[data-ttd]', akar).forEach((x) => { x.value = st[x.dataset.ttd] || ''; });

  function gambarDaftar() {
    daftar.innerHTML = st.item.map((it, i) => `<div class="hps-item" data-i="${i}">
      <div class="pel-kepala"><b>Item ${i + 1}</b><button type="button" class="hapus" aria-label="Hapus item ${i + 1}">×</button></div>
      <label class="medan lebar">Uraian barang atau pekerjaan<input data-k="u" type="text" value="${esc(it.u)}" placeholder="Contoh: Kertas HVS A4 80 gram"></label>
      <label class="medan">Volume<input data-k="v" type="text" inputmode="decimal" value="${esc(it.v)}"></label>
      <label class="medan">Satuan<input data-k="s" type="text" value="${esc(it.s)}" placeholder="rim, unit, paket"></label>
      ${[0, 1, 2].map((k) => `<label class="medan"><span data-label-teks="${k}">${esc(st.label[k])}</span><input data-k="h${k}" type="text" inputmode="decimal" value="${esc(it.h[k])}" placeholder="Harga satuan"></label>`).join('')}
      <p class="hps-acuan lebar" aria-live="polite"></p></div>`).join('');
  }
  function render() {
    const r = hitungHPS(st);
    const metodeNama = (METODE_ACUAN.find((m) => m[0] === st.metode) || METODE_ACUAN[0])[1].toLowerCase();
    $$('.hps-item', daftar).forEach((el, i) => {
      const x = r.item[i], p = $('.hps-acuan', el);
      if (!x || x.acuan == null) { p.innerHTML = '<span class="bantu">Isi paling sedikit satu harga.</span>'; return; }
      p.innerHTML = `Harga acuan ${st.termasukPPN && r.tarif > 0 ? 'tanpa PPN ' : ''}<b>${rupiah(x.acuan)}</b> (${x.jumlahSumber > 1 ? metodeNama + ' ' + x.jumlahSumber + ' sumber' : '1 sumber'}), jumlah <b>${rupiah(x.jumlah)}</b>` +
        (x.jumlahSumber < 2 ? '<span class="hps-peringatan">Sebaiknya bandingkan dengan sumber harga lain.</span>' : '') +
        (x.sebar > 0.3 ? `<span class="hps-peringatan">Selisih harga tertinggi dan terendah ${persen(x.sebar)}. Periksa kewajarannya.</span>` : '');
    });
    const j = jenisDari(st.jenis), pagu = bacaUang(st.pagu);
    if (!r.dasar) { out.innerHTML = '<h2>Harga Perkiraan Sendiri</h2><p class="kosong">Isi uraian, volume, dan harga satuan untuk menghitung HPS.</p>'; return r; }
    const s = saranMetode({ jenis: st.jenis, nilai: r.hps, katalog: st.katalog });
    const baris = [[`Harga dasar (${r.item.filter((x) => x.jumlah > 0).length} item)`, r.dasar]];
    if (r.untung > 0) baris.push([`Keuntungan dan biaya tidak langsung ${persen(r.untung)}`, r.nilaiUntung], ['Jumlah sebelum PPN', r.sebelumPPN]);
    if (r.tarif > 0) baris.push([st.ppn === 'penuh' ? 'PPN 12%' : 'PPN 12% x 11/12', r.ppn], ['Jumlah termasuk PPN', r.total]);
    if (r.selisihBulat) baris.push(['Pembulatan', -r.selisihBulat]);
    let paguTeks = '';
    if (pagu) paguTeks = r.hps > pagu ? `<p class="hps-lewat">HPS melebihi pagu ${rupiah(pagu)} sebesar ${rupiah(r.hps - pagu)}. Kontrak tidak dapat melebihi pagu anggaran; kurangi volume atau spesifikasi, atau tinjau anggarannya.</p>`
      : `<p class="hps-aman">Di bawah pagu ${rupiah(pagu)}, sisa ${rupiah(pagu - r.hps)}.</p>`;
    out.innerHTML = `<h2>Harga Perkiraan Sendiri</h2><p class="jenis">${esc(st.paket || 'Paket pengadaan')}, ${esc(j.nama.toLowerCase())}${st.tahun ? ', TA ' + esc(st.tahun) : ''}</p>
      <dl>${baris.map(([a, b]) => `<dt>${esc(a)}</dt><dd>${rupiah(b)}</dd>`).join('')}</dl>
      <div class="bayar"><span>HPS</span><b>${rupiah(r.hps)}</b></div><p class="terbilang">${esc(terbilangRupiah(r.hps))}</p>${paguTeks}
      <h3>Metode dan kontrak</h3>${kartuMetode(s)}`;
    tampilDukung();
    return r;
  }
  function semua() { render(); simpanSt(); }

  akar.addEventListener('input', (e) => {
    const t = e.target, el = t.closest('.hps-item');
    if (el) {
      const it = st.item[+el.dataset.i], k = t.dataset.k;
      if (!it || !k) return;
      if (k[0] === 'h') it.h[+k.slice(1)] = t.value; else it[k] = t.value;
      semua(); return;
    }
    if (t.dataset.label) { st.label[+t.dataset.label] = t.value.slice(0, 40); $$(`[data-label-teks="${t.dataset.label}"]`, daftar).forEach((x) => { x.textContent = st.label[+t.dataset.label]; }); simpanSt(); return; }
    if (t.dataset.ttd) { st[t.dataset.ttd] = t.value.slice(0, 80); simpanSt(); return; }
    const peta = { 'h-paket': 'paket', 'h-tahun': 'tahun', 'h-pagu': 'pagu', 'h-untung': 'untung' };
    if (peta[t.id]) { st[peta[t.id]] = t.value; semua(); }
  });
  akar.addEventListener('change', (e) => {
    const t = e.target;
    if (t.name === 'h-jenis') st.jenis = t.value;
    else if (t.name === 'h-termasuk') st.termasukPPN = t.value === 'ya';
    else if (t.id === 'h-katalog') st.katalog = t.checked;
    else if (t.id === 'h-metode') st.metode = t.value;
    else if (t.id === 'h-ppn') st.ppn = t.value;
    else if (t.id === 'h-bulat') st.bulat = t.value;
    else return;
    semua();
  });
  daftar.addEventListener('click', (e) => {
    const b = e.target.closest('.hapus'); if (!b) return;
    const i = +b.closest('.hps-item').dataset.i;
    st.item.splice(i, 1); if (!st.item.length) st.item.push(kosong());
    gambarDaftar(); semua();
    const sisa = $$('.hps-item [data-k="u"]', daftar); (sisa[Math.min(i, sisa.length - 1)] || $('.hps-tambah', akar)).focus();
  });
  $('.hps-tambah', akar).addEventListener('click', () => {
    if (st.item.length >= 200) return;
    st.item.push(kosong()); gambarDaftar(); semua();
    const el = $$('.hps-item [data-k="u"]', daftar).pop(); if (el) el.focus();
  });
  const bKosong = $('.hps-kosong', akar);
  bKosong.addEventListener('click', () => {
    if (!bKosong.dataset.yakin) { bKosong.dataset.yakin = '1'; bKosong.textContent = 'Klik lagi untuk mengosongkan'; setTimeout(() => { delete bKosong.dataset.yakin; bKosong.textContent = 'Kosongkan semua item'; }, 3000); return; }
    delete bKosong.dataset.yakin; bKosong.textContent = 'Kosongkan semua item';
    st.item = [kosong()]; gambarDaftar(); semua();
  });
  $('.hps-contoh', akar).addEventListener('click', () => {
    Object.assign(st, { paket: 'Belanja alat tulis kantor', jenis: 'barang', termasukPPN: true, katalog: false, item: [
      { u: 'Kertas HVS A4 80 gram', v: '50', s: 'rim', h: ['62.000', '64.500', '59.900'] },
      { u: 'Tinta printer hitam original', v: '24', s: 'botol', h: ['98.000', '105.000', '95.000'] },
      { u: 'Map snelhecter plastik', v: '200', s: 'buah', h: ['3.500', '4.000', '3.200'] },
      { u: 'Ordner folio', v: '40', s: 'buah', h: ['28.000', '30.000', '26.500'] }] });
    $('#h-paket', akar).value = st.paket; $$('input[name="h-jenis"]', akar).forEach((r) => { r.checked = r.value === 'barang'; });
    $$('input[name="h-termasuk"]', akar).forEach((r) => { r.checked = r.value === 'ya'; }); $('#h-katalog', akar).checked = false;
    gambarDaftar(); semua();
  });

  function teks() {
    const r = hitungHPS(st), j = jenisDari(st.jenis), s = saranMetode({ jenis: st.jenis, nilai: r.hps, katalog: st.katalog });
    const L = [`Rincian HPS: ${st.paket || 'Paket pengadaan'} (${j.nama}${st.tahun ? ', TA ' + st.tahun : ''})`, ''];
    st.item.forEach((it, i) => {
      const x = r.item[i]; if (!x || x.acuan == null) return;
      L.push(`${i + 1}. ${it.u || 'Item ' + (i + 1)}: ${angkaID(x.vol)} ${it.s} x ${rupiah(x.acuan)} = ${rupiah(x.jumlah)}`);
      L.push(`   Harga: ${x.harga.map((h, k) => h ? `${st.label[k]} ${rupiah(h)}` : '').filter(Boolean).join('; ')}`);
    });
    L.push('', `Harga dasar: ${rupiah(r.dasar)}`);
    if (r.untung > 0) L.push(`Keuntungan dan biaya tidak langsung ${persen(r.untung)}: ${rupiah(r.nilaiUntung)}`);
    if (r.tarif > 0) L.push(`PPN: ${rupiah(r.ppn)}`);
    L.push(`HPS: ${rupiah(r.hps)} (${terbilangRupiah(r.hps)})`, '', `Metode: ${s.metode}; kontrak: ${s.kontrak}`, 'Dihitung dengan Bendaharaku (rahmat24434.github.io/bendaharaku), bukan aplikasi resmi.');
    return L.join('\n');
  }
  $('.hps-salin', akar).addEventListener('click', (e) => salin(teks(), e.currentTarget));
  $('.hps-csv', akar).addEventListener('click', () => {
    const r = hitungHPS(st);
    const sel = (v) => { let s = String(v == null ? '' : v); if (/^[=+\-@\t\r]/.test(s)) s = "'" + s; return '"' + s.replace(/"/g, '""') + '"'; };
    const num = (v) => (v == null ? '' : String(Math.round(v * 100) / 100).replace('.', ','));
    const rows = [['No', 'Uraian', 'Volume', 'Satuan', ...st.label, 'Harga acuan tanpa PPN', 'Jumlah']];
    st.item.forEach((it, i) => { const x = r.item[i]; rows.push([i + 1, it.u, num(x.vol), it.s, ...x.harga.map((h) => (h ? num(h) : '')), num(x.acuan), num(x.jumlah)]); });
    rows.push([], ['', 'Harga dasar', '', '', '', '', '', '', num(r.dasar)]);
    if (r.untung > 0) rows.push(['', 'Keuntungan dan biaya tidak langsung', '', '', '', '', '', '', num(r.nilaiUntung)]);
    if (r.tarif > 0) rows.push(['', 'PPN', '', '', '', '', '', '', num(r.ppn)]);
    rows.push(['', 'HPS', '', '', '', '', '', '', num(r.hps)]);
    unduh('rincian-hps.csv', '\ufeff' + rows.map((row) => row.map(sel).join(';')).join('\r\n'), 'text/csv;charset=utf-8');
  });
  $('.hps-cetak', akar).addEventListener('click', () => {
    const r = hitungHPS(st), j = jenisDari(st.jenis);
    const metodeNama = (METODE_ACUAN.find((m) => m[0] === st.metode) || METODE_ACUAN[0])[1];
    lembar.innerHTML = `<h1>RINCIAN HARGA PERKIRAAN SENDIRI (HPS)</h1><p class="sub">${esc(st.paket || 'Paket pengadaan')}</p>
      <table class="kepala-lembar"><tr><td>Jenis pengadaan</td><td>: ${esc(j.nama)}</td></tr>${st.tahun ? `<tr><td>Tahun anggaran</td><td>: ${esc(st.tahun)}</td></tr>` : ''}
      <tr><td>Harga acuan</td><td>: ${esc(metodeNama)} dari sumber harga${st.termasukPPN && r.tarif > 0 ? ', dikurangi PPN yang sudah termasuk dalam harga sumber' : ''}</td></tr></table>
      <table><thead><tr><th>No</th><th>Uraian</th><th>Volume</th><th>Satuan</th>${st.label.map((l) => `<th>${esc(l)}</th>`).join('')}<th>Harga acuan</th><th>Jumlah</th></tr></thead><tbody>
      ${st.item.map((it, i) => { const x = r.item[i]; return `<tr><td>${i + 1}</td><td>${esc(it.u)}</td><td class="angka">${angkaID(x.vol)}</td><td>${esc(it.s)}</td>${x.harga.map((h) => `<td class="angka">${h ? rupiah(h) : '-'}</td>`).join('')}<td class="angka">${x.acuan == null ? '-' : rupiah(x.acuan)}</td><td class="angka">${rupiah(x.jumlah)}</td></tr>`; }).join('')}
      <tr><td colspan="8">Harga dasar</td><td class="angka">${rupiah(r.dasar)}</td></tr>
      ${r.untung > 0 ? `<tr><td colspan="8">Keuntungan dan biaya tidak langsung ${persen(r.untung)}</td><td class="angka">${rupiah(r.nilaiUntung)}</td></tr>` : ''}
      ${r.tarif > 0 ? `<tr><td colspan="8">${st.ppn === 'penuh' ? 'PPN 12%' : 'PPN 12% x 11/12'}</td><td class="angka">${rupiah(r.ppn)}</td></tr>` : ''}
      ${r.selisihBulat ? `<tr><td colspan="8">Pembulatan</td><td class="angka">${rupiah(-r.selisihBulat)}</td></tr>` : ''}
      <tr><th colspan="8">HARGA PERKIRAAN SENDIRI</th><th class="angka">${rupiah(r.hps)}</th></tr></tbody></table>
      <p><i>Terbilang: ${esc(terbilangRupiah(r.hps))}</i></p>
      <div class="ttd-bawah satu"><div><p>${esc(st.kota || '..................')}, ${st.tgl ? tanggal(st.tgl) : '..................'}</p><p>Pejabat Pembuat Komitmen,</p><p class="ruang"></p><p><b>${esc(st.ppk || '(..................................)')}</b></p><p>NIP ${esc(st.nip || '')}</p></div></div>
      <p><small>Nilai total HPS tidak rahasia; rincian HPS bersifat rahasia. Disusun dengan Bendaharaku (rahmat24434.github.io/bendaharaku), bukan aplikasi resmi.</small></p>`;
    cetakDengan('cetak-hps');
  });

  gambarDaftar(); render();
}
