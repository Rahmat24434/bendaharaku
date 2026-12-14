// Pengendali halaman Bendaharaku.
import { bacaUang, rupiah, terbilangRupiah } from './angka.js?v=e39c6fe309';
import { JENIS, namaJenis, hitungBelanja, hitungHonor, persen, TARIF_EFEKTIF_PPN, PPN, KAP } from './pajak.js?v=d8827d98e4';

const cfg = JSON.parse(document.getElementById('cfg').textContent);
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const simpan = (k, v) => { try { localStorage.setItem('bendaharaku:' + k, JSON.stringify(v)); } catch (e) { /* penyimpanan tidak tersedia */ } };
const ambil = (k, d) => { try { const v = JSON.parse(localStorage.getItem('bendaharaku:' + k)); return v == null ? d : v; } catch (e) { return d; } };
const rp = (n) => rupiah(n);
const SURATKU = 'https://rahmat24434.github.io/suratku/';
const NAMA_PAJAK = { ppn: 'PPN', pph21: 'PPh 21', pph22: 'PPh 22', pph23: 'PPh 23', final: 'PPh final' };

function tampilDukung() { const d = $('.dukung'); if (d) d.hidden = false; }
async function salin(teks, tombol, asli) {
  try { await navigator.clipboard.writeText(teks); tombol.textContent = 'Tersalin'; } catch (e) { tombol.textContent = 'Gagal menyalin'; }
  setTimeout(() => { tombol.textContent = asli; }, 1800);
}
function konfirmasiDua(tombol, asli, aksi) { // tanpa dialog peramban: klik kedua dalam 3 detik
  if (tombol.dataset.yakin) { delete tombol.dataset.yakin; tombol.textContent = asli; aksi(); return; }
  tombol.dataset.yakin = '1'; tombol.textContent = 'Klik lagi untuk memastikan';
  setTimeout(() => { delete tombol.dataset.yakin; tombol.textContent = asli; }, 3000);
}

if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register(cfg.sw).catch(() => {});

// ---------------------------------------------------------------- rekap
const rekapEl = $('[data-rekap]');
function renderRekap() {
  if (!rekapEl) return;
  const data = ambil('rekap', []);
  rekapEl.hidden = !data.length;
  if (!data.length) return;
  const tb = $('tbody', rekapEl), tf = $('tfoot', rekapEl);
  const jml = { tagihan: 0, ppn: 0, pph: 0, dibayar: 0 }, per = {};
  tb.innerHTML = data.map((r, i) => {
    jml.tagihan += r.tagihan; jml.ppn += r.ppn; jml.pph += r.pph; jml.dibayar += r.dibayar;
    (r.setor || []).forEach(([k, v]) => { per[k] = (per[k] || 0) + v; });
    return `<tr><td>${i + 1}</td><td>${esc(r.uraian || namaJenis(r.jenis))}</td><td class="angka">${rp(r.tagihan)}</td><td class="angka">${rp(r.ppn)}</td><td class="angka">${rp(r.pph)}</td><td>${esc(r.jenisPPh || '-')}</td><td class="angka">${rp(r.dibayar)}</td><td><button type="button" class="hapus" data-i="${i}" aria-label="Hapus baris ${i + 1}">×</button></td></tr>`;
  }).join('');
  tf.innerHTML = `<tr><td colspan="2">Jumlah</td><td class="angka">${rp(jml.tagihan)}</td><td class="angka">${rp(jml.ppn)}</td><td class="angka">${rp(jml.pph)}</td><td></td><td class="angka">${rp(jml.dibayar)}</td><td></td></tr>`;
  $('.rekap-setor', rekapEl).innerHTML = Object.entries(per).filter(([, v]) => v > 0).map(([k, v]) => `<span>${NAMA_PAJAK[k]} (KAP ${KAP[k]}): <b>${rp(v)}</b></span>`).join('') +
    `<span>Total disetor: <b>${rp(Object.values(per).reduce((a, b) => a + b, 0))}</b></span>`;
}
if (rekapEl) {
  rekapEl.addEventListener('click', (e) => {
    const h = e.target.closest('.hapus');
    if (h) { const d = ambil('rekap', []); d.splice(+h.dataset.i, 1); simpan('rekap', d); renderRekap(); return; }
    if (e.target.closest('.kosongkan-rekap')) konfirmasiDua(e.target, 'Kosongkan', () => { simpan('rekap', []); renderRekap(); });
    if (e.target.closest('.cetak-rekap')) { document.body.classList.add('cetak-rekap'); window.print(); setTimeout(() => document.body.classList.remove('cetak-rekap'), 500); }
  });
  renderRekap();
}

// ---------------------------------------------------------------- pajak belanja
function alatBelanja(akar) {
  const kunci = 'belanja:' + akar.dataset.jenis;
  const st = ambil(kunci, { jenis: akar.dataset.jenis, nilai: '5.000.000', termasuk: false, bentuk: 'badan', pkp: true, npwp: true, umkm: false, kual: 'kecil', uraian: '' });
  const iNilai = $('#b-nilai', akar), cTermasuk = $('#b-termasuk', akar), cPkp = $('#b-pkp', akar), cNpwp = $('#b-npwp', akar), cUmkm = $('#b-umkm', akar), sKual = $('#b-kual', akar), iUraian = $('#b-uraian', akar);
  const struk = $('.struk', akar);
  $(`input[name="jenis"][value="${st.jenis}"]`, akar).checked = true;
  $(`input[name="bentuk"][value="${st.bentuk}"]`, akar).checked = true;
  iNilai.value = st.nilai; cTermasuk.checked = st.termasuk; cPkp.checked = st.pkp; cNpwp.checked = st.npwp; cUmkm.checked = st.umkm; sKual.value = st.kual; iUraian.value = st.uraian;
  let terakhir = null;

  function baca() {
    return { jenis: $('input[name="jenis"]:checked', akar).value, bentuk: $('input[name="bentuk"]:checked', akar).value, pkp: cPkp.checked, npwp: cNpwp.checked, umkm: cUmkm.checked,
      kualifikasi: sKual.value, nilai: bacaUang(iNilai.value), termasukPPN: cTermasuk.checked };
  }
  function hitung() {
    const o = baca();
    simpan(kunci, { jenis: o.jenis, nilai: iNilai.value, termasuk: o.termasukPPN, bentuk: o.bentuk, pkp: o.pkp, npwp: o.npwp, umkm: o.umkm, kual: o.kualifikasi, uraian: iUraian.value });
    const j = JENIS.find((x) => x.id === o.jenis);
    $('.contoh-jenis', akar).textContent = 'Contoh: ' + j.contoh + '.';
    $('[data-konstruksi]', akar).hidden = o.jenis !== 'konstruksi';
    const tanpaPPN = o.jenis === 'makan-resto' || o.jenis === 'katering';
    $('[data-termasuk]', akar).hidden = !o.pkp || tanpaPPN;
    $('[data-umkm]', akar).hidden = o.jenis === 'konstruksi' || o.jenis === 'sewa-bangunan';
    if (o.nilai == null || o.nilai <= 0) {
      struk.innerHTML = '<h2>Rincian pembayaran</h2><p class="kosong">Isi nilai transaksi untuk melihat rinciannya.</p>';
      terakhir = null; return;
    }
    const h = hitungBelanja(o);
    terakhir = { o, h };
    const baris = [];
    const brs = (a, b, kelas = '') => baris.push(`<dt class="${kelas}">${a}</dt><dd class="${kelas}">${b}</dd>`);
    brs(o.jenis === 'barang' || o.jenis === 'makan-resto' ? 'Harga sebelum pajak' : 'Nilai sebelum pajak', rp(h.harga));
    if (h.ppnBerlaku) brs(`PPN 12% x 11/12<span class="rumus-kecil">DPP nilai lain ${rp(h.dppNilaiLain)}</span>`, rp(h.ppn));
    brs('Jumlah tagihan', rp(h.tagihan), 'tebal');
    baris.push('<div class="garis"></div>');
    const pot = [];
    if (h.ppnDipungut) pot.push(['PPN dipungut', h.ppnDipungut]);
    h.pph.forEach((p) => pot.push([p.label + (p.rumus ? `<span class="rumus-kecil">${p.rumus}</span>` : ''), p.nilai]));
    if (!pot.length) baris.push('<dt>Tidak ada pajak yang dipotong</dt><dd>Rp0</dd>');
    pot.forEach(([a, b]) => baris.push(`<dt class="potong">${a}</dt><dd class="potong">-${rp(b)}</dd>`));
    const setor = [];
    if (h.ppnDipungut) setor.push(`PPN ${rp(h.ppnDipungut)} (KAP ${KAP.ppn})`);
    h.pph.forEach((p) => { if (p.nilai) setor.push(`${NAMA_PAJAK[p.jenis]} ${rp(p.nilai)} (KAP ${p.kap})`); });
    struk.innerHTML = `<h2>Rincian pembayaran</h2><p class="jenis">${esc(j.nama)}${o.jenis === 'konstruksi' ? ', tarif ' + persen(h.pph[0].tarif) : ''}</p>
      <dl>${baris.join('')}<div class="bayar"><span>Dibayar ke penyedia</span><b>${rp(h.dibayar)}</b></div>
      <dt>Disetor ke kas negara</dt><dd>${rp(h.setor)}</dd></dl>
      <p class="terbilang">${terbilangRupiah(h.dibayar)}</p>
      ${setor.length ? `<p class="catatan" style="padding:0">Setoran: ${setor.join('; ')}.</p>` : ''}
      ${h.catatan.length ? '<ul class="catatan">' + h.catatan.map((c) => `<li>${c}</li>`).join('') + '</ul>' : ''}`;
    const q = new URLSearchParams({ jumlah: String(h.tagihan) });
    if (iUraian.value.trim()) q.set('untuk', iUraian.value.trim());
    $('.ke-kuitansi', akar).href = SURATKU + 'kuitansi/?' + q.toString();
  }
  akar.addEventListener('input', hitung);
  akar.addEventListener('change', hitung);
  $('.ke-rekap', akar).addEventListener('click', (e) => {
    if (!terakhir) return;
    const { o, h } = terakhir;
    const d = ambil('rekap', []);
    const setor = [];
    if (h.ppnDipungut) setor.push(['ppn', h.ppnDipungut]);
    h.pph.forEach((p) => setor.push([p.jenis, p.nilai]));
    d.push({ uraian: iUraian.value.trim() || namaJenis(o.jenis), jenis: o.jenis, tagihan: h.tagihan, ppn: h.ppnDipungut, pph: h.totalPPh, jenisPPh: h.pph.map((p) => p.label).join(', '), dibayar: h.dibayar, setor });
    simpan('rekap', d); renderRekap();
    e.target.textContent = 'Masuk ke rekap'; setTimeout(() => { e.target.textContent = 'Masukkan ke rekap'; }, 1600);
    tampilDukung();
  });
  $('.salin-rincian', akar).addEventListener('click', (e) => {
    if (!terakhir) return;
    const { o, h } = terakhir;
    const t = [namaJenis(o.jenis) + (iUraian.value.trim() ? ': ' + iUraian.value.trim() : ''), 'Nilai sebelum pajak: ' + rp(h.harga)];
    if (h.ppnBerlaku) t.push('PPN 12% x 11/12: ' + rp(h.ppn));
    t.push('Jumlah tagihan: ' + rp(h.tagihan));
    if (h.ppnDipungut) t.push('PPN dipungut: -' + rp(h.ppnDipungut));
    h.pph.forEach((p) => t.push(p.label + ': -' + rp(p.nilai)));
    t.push('Dibayar ke penyedia: ' + rp(h.dibayar), 'Disetor ke kas negara: ' + rp(h.setor), '(' + terbilangRupiah(h.dibayar) + ')');
    salin(t.join('\n'), e.target, 'Salin rincian');
    tampilDukung();
  });
  hitung();
}

// ---------------------------------------------------------------- honorarium
const KATEGORI = [
  ['pns-I', 'PNS golongan I'], ['pns-II', 'PNS golongan II'], ['pns-III', 'PNS golongan III'], ['pns-IV', 'PNS golongan IV'], ['pejabat', 'Pejabat negara'],
  ['pppk', 'PPPK'], ['bukan-pegawai', 'Bukan pegawai (narasumber, tenaga ahli)'], ['peserta', 'Peserta kegiatan non-ASN'],
];
const namaKategori = (k) => (KATEGORI.find((x) => x[0] === k) || [0, ''])[1];
function hitungBaris(r) {
  const bruto = bacaUang(r.bruto) || 0;
  const [kat, gol] = r.kategori.startsWith('pns-') ? ['pns', r.kategori.slice(4)] : [r.kategori, null];
  return { bruto, ...hitungHonor({ kategori: kat, golongan: gol, bruto, npwp: r.npwp !== false }) };
}
function alatHonor(akar) {
  const daftar = $('.honor-daftar', akar), iKeg = $('#h-kegiatan', akar), out = $('.hasil-honor', akar), lembar = $('.lembar-cetak', akar);
  let rows = ambil('honor', [
    { nama: '', kategori: 'bukan-pegawai', bruto: '1.000.000', npwp: true },
    { nama: '', kategori: 'pns-IV', bruto: '700.000', npwp: true },
    { nama: '', kategori: 'pns-III', bruto: '500.000', npwp: true },
  ]);
  iKeg.value = ambil('honor-kegiatan', '');
  function render() {
    daftar.innerHTML = rows.map((r, i) => `<div class="penerima" role="listitem" data-i="${i}">
      <label class="medan">Nama penerima<input data-k="nama" type="text" value="${esc(r.nama)}" placeholder="Nama ${i + 1}"></label>
      <label class="medan">Status<select data-k="kategori">${KATEGORI.map(([k, n]) => `<option value="${k}"${k === r.kategori ? ' selected' : ''}>${n}</option>`).join('')}</select></label>
      <label class="medan">Honor bruto<input data-k="bruto" type="text" inputmode="decimal" value="${esc(r.bruto)}"></label>
      <p class="penerima-hasil"><span>PPh 21</span><b class="pot" data-pph></b><small data-ket></small><span>Diterima</span><b data-terima></b></p>
      <button type="button" class="hapus" aria-label="Hapus penerima ${i + 1}">×</button>
      <label class="centang" data-npwp${['bukan-pegawai', 'peserta'].includes(r.kategori) ? '' : ' hidden'}><input type="checkbox" data-k="npwp"${r.npwp !== false ? ' checked' : ''}> Punya NPWP atau NIK yang sudah terdaftar</label></div>`).join('');
    hitung();
  }
  function hitung() {
    let tb = 0, tp = 0, tt = 0, adaPPPK = false;
    rows.forEach((r, i) => {
      const h = hitungBaris(r), el = $(`.penerima[data-i="${i}"]`, daftar);
      if (h.pph == null) adaPPPK = true;
      const pph = h.pph || 0, terima = h.bruto - pph;
      tb += h.bruto; tp += pph; tt += terima;
      if (el) {
        $('[data-pph]', el).textContent = h.pph == null ? 'Lihat catatan' : '-' + rp(pph);
        $('[data-ket]', el).textContent = h.ket;
        $('[data-terima]', el).textContent = rp(terima);
        $('[data-npwp]', el).hidden = !['bukan-pegawai', 'peserta'].includes(r.kategori);
      }
    });
    out.innerHTML = `<div class="ringkas"><h2>Jumlah ${rows.length} penerima</h2><dl class="rincian"><dt>Honor bruto</dt><dd>${rp(tb)}</dd><dt>PPh 21 dipotong</dt><dd>${rp(tp)}</dd><dt>Diterima</dt><dd>${rp(tt)}</dd></dl>
      ${adaPPPK ? '<p class="bantu" style="margin-top:10px">Honor PPPK tidak dipotong PPh 21 final di sini. Honor itu digabung dengan gaji bulan yang sama dan dipotong dengan tarif efektif bulanan oleh bendahara gaji.</p>' : ''}</div>`;
    simpan('honor', rows); simpan('honor-kegiatan', iKeg.value);
  }
  function ubah(e) {
    const el = e.target.closest('.penerima'); if (!el) return;
    const r = rows[+el.dataset.i], k = e.target.dataset.k;
    if (!k) return;
    r[k] = k === 'npwp' ? e.target.checked : e.target.value;
    hitung();
  }
  daftar.addEventListener('input', ubah);
  daftar.addEventListener('change', ubah);
  daftar.addEventListener('click', (e) => { if (!e.target.closest('.hapus')) return; rows.splice(+e.target.closest('.penerima').dataset.i, 1); render(); });
  iKeg.addEventListener('input', hitung);
  $('.tambah-penerima', akar).addEventListener('click', () => { const a = rows[rows.length - 1]; rows.push({ nama: '', kategori: a ? a.kategori : 'pns-III', bruto: a ? a.bruto : '500.000', npwp: true }); render(); });
  $('.cetak-honor', akar).addEventListener('click', () => {
    let tb = 0, tp = 0, tt = 0, adaPPPK = false;
    const isi = rows.map((r, i) => {
      const h = hitungBaris(r), pph = h.pph || 0;
      tb += h.bruto; tp += pph; tt += h.bruto - pph;
      if (h.pph == null) adaPPPK = true;
      return `<tr><td style="text-align:center">${i + 1}</td><td>${esc(r.nama || '')}</td><td>${esc(namaKategori(r.kategori))}</td><td class="angka">${rp(h.bruto)}</td><td class="angka">${h.pph == null ? '*' : rp(pph)}</td><td class="angka">${rp(h.bruto - pph)}</td>
        <td class="ttd"><span style="${i % 2 ? 'left:50%' : 'left:6px'}">${i + 1}.</span></td></tr>`;
    }).join('');
    lembar.innerHTML = `<h1>DAFTAR PENERIMAAN HONORARIUM</h1><p class="sub">${esc(iKeg.value || '')}</p>
      <table><thead><tr><th>No</th><th>Nama</th><th>Status</th><th>Bruto</th><th>PPh 21</th><th>Diterima</th><th>Tanda tangan</th></tr></thead><tbody>${isi}</tbody>
      <tfoot><tr><td colspan="3"><b>Jumlah</b></td><td class="angka"><b>${rp(tb)}</b></td><td class="angka"><b>${rp(tp)}</b></td><td class="angka"><b>${rp(tt)}</b></td><td></td></tr></tfoot></table>
      <p style="margin-top:8px"><i>Terbilang: ${terbilangRupiah(tt)}</i></p>${adaPPPK ? '<p>* PPh 21 atas honor PPPK dihitung bersama gaji bulan yang sama oleh bendahara gaji.</p>' : ''}
      <div class="ttd-bawah"><div><p>Mengetahui,</p><p>Pejabat Pembuat Komitmen</p><div class="ruang"></div><p>(.......................................)</p><p>NIP. ...................................</p></div>
      <div><p>&nbsp;</p><p>Bendahara Pengeluaran</p><div class="ruang"></div><p>(.......................................)</p><p>NIP. ...................................</p></div></div>`;
    document.body.classList.add('cetak-honor'); window.print(); setTimeout(() => document.body.classList.remove('cetak-honor'), 500);
    tampilDukung();
  });
  render();
}

// ---------------------------------------------------------------- PPN
function alatPPN(akar) {
  const iN = $('#v-nilai', akar), out = $('.hasil-ppn', akar);
  function hitung() {
    const v = bacaUang(iN.value), termasuk = $('input[name="v-cara"]:checked', akar).value === 'termasuk';
    if (v == null || v <= 0) { out.innerHTML = '<div class="ringkas"><p>Isi nilai lebih dulu.</p></div>'; return; }
    const harga = termasuk ? Math.round(v / (1 + TARIF_EFEKTIF_PPN)) : v;
    const ppn = termasuk ? v - harga : Math.floor(harga * TARIF_EFEKTIF_PPN + 1e-6);
    out.innerHTML = `<div class="ringkas"><h2>PPN</h2><p class="angka-besar">${rp(ppn)}</p><dl class="rincian">
      <dt>Harga sebelum PPN</dt><dd>${rp(harga)}</dd><dt>DPP nilai lain (11/12)</dt><dd>${rp(Math.round(harga * PPN.nilaiLain))}</dd>
      <dt>PPN 12% x DPP nilai lain</dt><dd>${rp(ppn)}</dd><dt>Harga termasuk PPN</dt><dd>${rp(harga + ppn)}</dd></dl>
      <p class="bantu" style="margin-top:10px">${harga <= 2000000 ? 'Nilainya tidak lebih dari Rp2.000.000, sehingga PPN tidak dipungut bendahara dan disetor sendiri oleh penyedia PKP.' : 'Nilainya di atas Rp2.000.000, sehingga PPN dipungut bendahara instansi pemerintah.'}</p></div>`;
    tampilDukung();
  }
  akar.addEventListener('input', hitung); akar.addEventListener('change', hitung);
  hitung();
}

const ALAT = { belanja: alatBelanja, honor: alatHonor, ppn: alatPPN };
$$('[data-alat]').forEach((a) => { const f = ALAT[a.dataset.alat]; if (f) f(a); });
