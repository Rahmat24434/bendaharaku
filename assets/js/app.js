// Pengendali halaman Bendaharaku.
import { bacaUang, rupiah, terbilangRupiah, tanggal as tglID, rentangTanggal, isoHariIni } from './angka.js?v=e39c6fe309';
import { JENIS, namaJenis, hitungBelanja, hitungHonor, persen, TARIF_EFEKTIF_PPN, PPN, KAP } from './pajak.js?v=d8827d98e4';
import { PROV, idxProv, namaProv, TINGKAT, REPRESENTASI, KOLOM_HOTEL, tingkatDari, hitungSemua, lamaPerjalanan, uangHarian, batasHotel, tarifTaksi } from './perjadin.js?v=cb9a0f2193';
import { alatHPS, alatMetode } from './pengadaan.js?v=6cbf440535';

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

// ---------------------------------------------------------------- perjalanan dinas
const KEPERLUAN = [['tugas', 'Tugas jabatan (rapat, koordinasi, monitoring)'], ['diklat', 'Mengikuti diklat atau pelatihan tatap muka'], ['fullboard', 'Rapat paket fullboard di luar kantor (instansi pusat)']];
const INAP = [['hotel', 'Menginap di hotel (sesuai bukti)'], ['tanpa', 'Tidak menginap di hotel (30% lumpsum)'], ['tidak', 'Tidak ada biaya penginapan']];
function titipSuratku(templat, nilai) {
  try { localStorage.setItem('suratku:titip:' + templat, JSON.stringify({ nilai, waktu: Date.now(), asal: 'kalkulator perjalanan dinas Bendaharaku' })); } catch (e) { /* abaikan */ }
}
function alatPerjadin(akar) {
  const preset = akar.dataset.prov || '';
  const bawaan = {
    acuan: 'daerah', jenis: 'luar', keperluan: 'tugas', asal: 'dki-jakarta', tujuan: preset || 'jawa-timur', mulai: isoHariIni(7), selesai: isoHariIni(9),
    taksiAsal: true, taksiTujuan: true, lokalRiil: false, lain: '', lainKet: '', ubah: { uh: '', hotel: ['', '', '', ''], taksiAsal: '', taksiTujuan: '' },
    spj: { nomor: '', tglSpd: '', kota: '', maksud: '', bendNama: '', bendNip: '', pejLabel: '', pejNama: '', pejNip: '' },
    orang: [{ nama: '', nip: '', jabatan: '', tingkat: 'e4', rep: '', inap: 'hotel', tarifHotel: '', tiket: '' }],
  };
  const st = { ...bawaan, ...ambil('perjadin', {}) };
  st.ubah = { ...bawaan.ubah, ...(st.ubah || {}) }; st.spj = { ...bawaan.spj, ...(st.spj || {}) };
  if (!Array.isArray(st.orang) || !st.orang.length) st.orang = bawaan.orang;
  if (preset) { st.tujuan = preset; if (st.asal === preset) st.asal = preset === 'dki-jakarta' ? 'jawa-barat' : 'dki-jakarta'; }
  const f = (id) => $('#pd-' + id, akar);
  const daftar = $('.pd-daftar', akar), struk = $('.struk', akar), lembar = $('.lembar-cetak', akar);
  let terakhir = null;

  function opsiTingkat(acuan, pilih) { return TINGKAT[acuan].map((t) => `<option value="${t.id}"${t.id === pilih ? ' selected' : ''}>${t.nama}</option>`).join(''); }
  function opsiRep(pilih) { return '<option value="">Tidak ada</option>' + REPRESENTASI.map((r) => `<option value="${r.id}"${r.id === pilih ? ' selected' : ''}>${r.nama}</option>`).join(''); }
  function renderOrang() {
    daftar.innerHTML = st.orang.map((r, i) => `<div class="pelaksana" role="listitem" data-i="${i}">
      <div class="pel-kepala"><b>Pelaksana ${i + 1}</b>${st.orang.length > 1 ? `<button type="button" class="hapus" aria-label="Hapus pelaksana ${i + 1}">×</button>` : ''}</div>
      <label class="medan">Nama<input data-k="nama" type="text" value="${esc(r.nama)}" placeholder="Nama pelaksana"></label>
      <label class="medan">NIP (opsional)<input data-k="nip" type="text" inputmode="numeric" value="${esc(r.nip)}"></label>
      <label class="medan">Jabatan (opsional)<input data-k="jabatan" type="text" value="${esc(r.jabatan)}"></label>
      <label class="medan">Tingkat<select data-k="tingkat">${opsiTingkat(st.acuan, r.tingkat)}</select></label>
      <label class="medan" data-rep>Uang representasi<select data-k="rep">${opsiRep(r.rep)}</select></label>
      <label class="medan" data-inap>Penginapan<select data-k="inap">${INAP.map(([k, n]) => `<option value="${k}"${k === r.inap ? ' selected' : ''}>${n}</option>`).join('')}</select></label>
      <label class="medan" data-tarif-hotel>Tarif hotel per malam<input data-k="tarifHotel" type="text" inputmode="decimal" value="${esc(r.tarifHotel)}" placeholder="Kosongkan = batas tertinggi"></label>
      <label class="medan" data-tiket>Tiket pergi pulang<input data-k="tiket" type="text" inputmode="decimal" value="${esc(r.tiket)}" placeholder="Sesuai bukti, misalnya 3.200.000"></label>
    </div>`).join('');
    hitung();
  }
  function isiAwal() {
    $(`input[name="pd-acuan"][value="${st.acuan}"]`, akar).checked = true;
    $(`input[name="pd-jenis"][value="${st.jenis}"]`, akar).checked = true;
    f('keperluan').value = st.keperluan; f('asal').value = st.asal; f('tujuan').value = st.tujuan; f('mulai').value = st.mulai; f('selesai').value = st.selesai;
    f('taksi-asal').checked = st.taksiAsal; f('taksi-tujuan').checked = st.taksiTujuan; f('lokal-riil').checked = st.lokalRiil; f('lain').value = st.lain; f('lain-ket').value = st.lainKet;
    f('ubah-uh').value = st.ubah.uh; f('ubah-taksi-asal').value = st.ubah.taksiAsal; f('ubah-taksi-tujuan').value = st.ubah.taksiTujuan;
    $$('[data-ubah-hotel]', akar).forEach((el, k) => { el.value = st.ubah.hotel[k] || ''; });
    for (const k of Object.keys(st.spj)) { const el = $(`[data-spj="${k}"]`, akar); if (el) el.value = st.spj[k]; }
  }
  function bacaForm() {
    const acuanLama = st.acuan;
    st.acuan = $('input[name="pd-acuan"]:checked', akar).value; st.jenis = $('input[name="pd-jenis"]:checked', akar).value;
    st.keperluan = f('keperluan').value; st.asal = f('asal').value; st.tujuan = f('tujuan').value; st.mulai = f('mulai').value; st.selesai = f('selesai').value;
    st.taksiAsal = f('taksi-asal').checked; st.taksiTujuan = f('taksi-tujuan').checked; st.lokalRiil = f('lokal-riil').checked; st.lain = f('lain').value; st.lainKet = f('lain-ket').value.trim();
    st.ubah = { uh: f('ubah-uh').value, taksiAsal: f('ubah-taksi-asal').value, taksiTujuan: f('ubah-taksi-tujuan').value, hotel: $$('[data-ubah-hotel]', akar).map((el) => el.value) };
    for (const k of Object.keys(st.spj)) { const el = $(`[data-spj="${k}"]`, akar); if (el) st.spj[k] = el.value; }
    if (acuanLama !== st.acuan) { st.orang.forEach((r) => { if (!TINGKAT[st.acuan].some((t) => t.id === r.tingkat)) r.tingkat = r.tingkat === 'kd' ? 'pn' : r.tingkat === 'pn' ? 'kd' : r.tingkat === 'pnl' ? 'dprd' : r.tingkat === 'dprd' ? 'pnl' : 'e4'; }); renderOrang(); return false; }
    return true;
  }
  const uang = (v) => { const n = bacaUang(v); return n == null ? null : n; };
  function masukan() {
    const L = lamaPerjalanan(st.mulai, st.selesai);
    return {
      L, o: { acuan: st.acuan, jenis: st.jenis, keperluan: st.acuan === 'daerah' && st.keperluan === 'fullboard' ? 'tugas' : st.keperluan, asal: idxProv(st.asal), tujuan: idxProv(st.tujuan),
        hari: L ? L.hari : 0, malam: L ? L.malam : 0, taksiAsal: st.taksiAsal, taksiTujuan: st.taksiTujuan, lokalRiil: st.lokalRiil, lain: uang(st.lain), lainKet: st.lainKet,
        ubah: { uh: uang(st.ubah.uh), taksiAsal: uang(st.ubah.taksiAsal), taksiTujuan: uang(st.ubah.taksiTujuan), hotel: st.ubah.hotel.map(uang) } },
      daftar: st.orang.map((r) => ({ ...r, tarifHotel: uang(r.tarifHotel), tiket: uang(r.tiket) })),
    };
  }
  const tempatTeks = () => (st.jenis === 'dalam' ? 'dalam kota (' + namaProv(idxProv(st.asal)) + ')' : 'Provinsi ' + namaProv(idxProv(st.tujuan)));
  function hitung() {
    const luar = st.jenis === 'dalam' ? false : true, pusat = st.acuan === 'pusat';
    $('[data-tujuan]', akar).hidden = !luar;
    $('[data-transpor-luar]', akar).hidden = !luar;
    $('[data-lokal]', akar).hidden = !(pusat && luar && st.keperluan === 'tugas');
    $('option[value="fullboard"]', f('keperluan')).disabled = !pusat;
    if (!pusat && st.keperluan === 'fullboard') { st.keperluan = 'tugas'; f('keperluan').value = 'tugas'; }
    $('[data-acuan-bantu]', akar).innerHTML = pusat
      ? 'Tarif SBM tahun anggaran 2027 dari KMK 296/2026 sebagai batas tertinggi bagi kementerian/lembaga.'
      : 'Tarif Standar Harga Satuan Regional (Perpres 72/2025) sebagai batas tertinggi. Perkada di daerah Anda bisa lebih rendah; sesuaikan di bagian <i>Ubah tarif</i>.';
    const { L, o, daftar: dft } = masukan();
    $('[data-lama]', akar).textContent = L ? `${L.hari} hari${luar && L.malam ? ', ' + L.malam + ' malam' : ''}: ${rentangTanggal(st.mulai, st.selesai)}` : 'Tanggal kembali harus sama dengan atau sesudah tanggal berangkat.';
    // label kolom hotel pada bagian ubah tarif
    const iTempat = luar ? o.tujuan : o.asal;
    $$('[data-label-hotel]', akar).forEach((el, k) => { el.textContent = KOLOM_HOTEL[st.acuan][k] + ' (standar ' + rp(batasHotel(st.acuan, iTempat, k)) + ')'; });
    f('ubah-uh').placeholder = 'Standar ' + rp(uangHarian(st.acuan, st.jenis, o.keperluan, iTempat));
    const tA = tarifTaksi(st.acuan, o.asal), tT = tarifTaksi(st.acuan, o.tujuan);
    f('ubah-taksi-asal').placeholder = tA == null ? 'Tidak tercantum, isi sendiri' : 'Standar ' + rp(tA);
    f('ubah-taksi-tujuan').placeholder = tT == null ? 'Tidak tercantum, isi sendiri' : 'Standar ' + rp(tT);
    $$('.pelaksana', daftar).forEach((el) => {
      const r = st.orang[+el.dataset.i];
      $('[data-rep]', el).hidden = o.keperluan !== 'tugas';
      $('[data-inap]', el).hidden = o.keperluan === 'fullboard' || !L || (luar ? L.malam === 0 : false);
      $('[data-tarif-hotel]', el).hidden = $('[data-inap]', el).hidden || r.inap !== 'hotel';
      $('[data-tiket]', el).hidden = !luar;
      const t = tingkatDari(st.acuan, r.tingkat);
      $('[data-tarif-hotel] input', el).placeholder = 'Batas ' + rp(batasHotel(st.acuan, iTempat, t.hotel)) + '; kosongkan = batas';
    });
    simpan('perjadin', st);
    if (!L) { struk.innerHTML = '<h2>Rincian biaya</h2><p class="kosong">Periksa tanggal berangkat dan kembali.</p>'; terakhir = null; return; }
    const H = hitungSemua(o, dft);
    terakhir = { L, o, H };
    const ket = `${luar ? 'Luar kota ke ' + namaProv(o.tujuan) : 'Dalam kota lebih dari 8 jam'}, ${L.hari} hari${luar && L.malam ? ' ' + L.malam + ' malam' : ''}. Acuan ${pusat ? 'SBM 2027' : 'SHSR'}.`;
    const blokOrang = H.per.map(({ p, h }, i) => `<div class="pd-orang"><h3>${esc(p.nama || 'Pelaksana ' + (i + 1))}<small>${esc(h.tingkat.nama)}</small></h3>
      <dl>${h.item.map((x) => `<dt>${esc(x.label)}<span class="rumus-kecil">${esc(x.rumus || x.ket)}${x.cara === 'lumpsum' ? ', lumpsum' : x.cara === 'riil' && x.rumus ? ', sesuai bukti' : ''}</span></dt><dd>${rp(x.nilai)}</dd>`).join('')}
      <dt class="tebal">Jumlah</dt><dd class="tebal">${rp(h.total)}</dd></dl>
      <p class="pd-aksi"><button type="button" class="tombol-kecil ke-kuitansi-pd" data-i="${i}">Buat kuitansi</button></p></div>`).join('<div class="garis"></div>');
    const catatan = [...new Set(H.per.flatMap((x) => x.h.catatan))];
    struk.innerHTML = `<h2>Rincian biaya perjalanan dinas</h2><p class="jenis">${esc(ket)}</p>${blokOrang}
      ${H.per.length > 1 ? `<div class="bayar"><span>Jumlah ${H.per.length} pelaksana</span><b>${rp(H.total)}</b></div>` : `<div class="bayar"><span>Jumlah biaya</span><b>${rp(H.total)}</b></div>`}
      <p class="terbilang">${terbilangRupiah(H.total)}</p>
      ${catatan.length ? '<ul class="catatan">' + catatan.map((c) => `<li>${esc(c)}</li>`).join('') + '</ul>' : ''}`;
  }
  // ---- formulir cetak
  const ttdBlok = (atas, peran, nama, nipv) => `<div><p>${atas}</p><p>${esc(peran)}</p><div class="ruang"></div><p><b>${esc(nama || '(.......................................)')}</b></p><p>NIP. ${esc(nipv || '...................................')}</p></div>`;
  const labelPejabat = () => st.spj.pejLabel || (st.acuan === 'pusat' ? 'Pejabat Pembuat Komitmen' : 'Pejabat Pelaksana Teknis Kegiatan');
  const kotaTgl = () => `${esc(st.spj.kota || '..................')}, ${st.spj.tglSpd ? tglID(st.spj.tglSpd) : '..........................'}`;
  function cetak(kelas, html) {
    lembar.innerHTML = html;
    document.body.classList.add(kelas); window.print(); setTimeout(() => document.body.classList.remove(kelas), 500);
    tampilDukung();
  }
  function cetakRincian() {
    if (!terakhir) return;
    const { H } = terakhir;
    cetak('cetak-perjadin', H.per.map(({ p, h }) => `<section class="lembar">
      <h1>RINCIAN BIAYA PERJALANAN DINAS</h1>
      <table class="kepala-lembar"><tr><td>Lampiran SPD Nomor</td><td>: ${esc(st.spj.nomor || '...............................')}</td></tr><tr><td>Tanggal</td><td>: ${st.spj.tglSpd ? tglID(st.spj.tglSpd) : '...............................'}</td></tr></table>
      <table><thead><tr><th style="width:6%">No</th><th>Perincian biaya</th><th style="width:20%">Jumlah</th><th style="width:30%">Keterangan</th></tr></thead><tbody>
      ${h.item.map((x, i) => `<tr><td style="text-align:center">${i + 1}</td><td>${esc(x.label)}${x.rumus ? '<br><small>' + esc(x.rumus) + '</small>' : ''}</td><td class="angka">${rp(x.nilai)}</td><td>${esc(x.cara === 'lumpsum' ? 'Lumpsum' : x.ket || 'Sesuai bukti')}</td></tr>`).join('')}
      </tbody><tfoot><tr><td colspan="2"><b>JUMLAH</b></td><td class="angka"><b>${rp(h.total)}</b></td><td></td></tr></tfoot></table>
      <p><i>Terbilang: ${terbilangRupiah(h.total)}</i></p>
      <div class="ttd-bawah"><div><p>&nbsp;</p><p>Telah dibayar sejumlah ${rp(h.total)}</p><p>Bendahara Pengeluaran</p><div class="ruang"></div><p><b>${esc(st.spj.bendNama || '(.......................................)')}</b></p><p>NIP. ${esc(st.spj.bendNip || '...................................')}</p></div>
      <div><p>${kotaTgl()}</p><p>Telah menerima jumlah uang sebesar ${rp(h.total)}</p><p>Yang menerima</p><div class="ruang"></div><p><b>${esc(p.nama || '(.......................................)')}</b></p><p>NIP. ${esc(p.nip || '...................................')}</p></div></div>
      <h2>PERHITUNGAN SPD RAMPUNG</h2>
      <table class="kepala-lembar"><tr><td>Ditetapkan sejumlah</td><td>: ${rp(h.total)}</td></tr><tr><td>Yang telah dibayar semula</td><td>: Rp ..................................</td></tr><tr><td>Sisa kurang/lebih</td><td>: Rp ..................................</td></tr></table>
      <div class="ttd-bawah satu">${ttdBlok('&nbsp;', labelPejabat(), st.spj.pejNama, st.spj.pejNip)}</div></section>`).join(''));
  }
  function cetakRiil() {
    if (!terakhir) return;
    const { H, L } = terakhir;
    cetak('cetak-perjadin', H.per.map(({ p, h }) => {
      const riil = h.item.filter((x) => x.cara === 'riil' && x.kode !== 'tiket' && x.kode !== 'hotel');
      return `<section class="lembar"><h1>DAFTAR PENGELUARAN RIIL</h1>
      <p>Yang bertanda tangan di bawah ini:</p>
      <table class="kepala-lembar"><tr><td>Nama</td><td>: ${esc(p.nama || '...............................')}</td></tr><tr><td>NIP</td><td>: ${esc(p.nip || '...............................')}</td></tr><tr><td>Jabatan</td><td>: ${esc(p.jabatan || '...............................')}</td></tr></table>
      <p>berdasarkan Surat Perjalanan Dinas (SPD) Nomor ${esc(st.spj.nomor || '..........................')} tanggal ${st.spj.tglSpd ? tglID(st.spj.tglSpd) : '..........................'}, dengan ini menyatakan dengan sesungguhnya bahwa:</p>
      <ol><li>Biaya transpor dan/atau penginapan di bawah ini yang tidak dapat diperoleh bukti pengeluarannya meliputi:
        <table><thead><tr><th style="width:6%">No</th><th>Uraian</th><th style="width:24%">Jumlah</th></tr></thead><tbody>
        ${riil.length ? riil.map((x, i) => `<tr><td style="text-align:center">${i + 1}</td><td>${esc(x.label)}${x.rumus ? ' (' + esc(x.rumus) + ')' : ''}</td><td class="angka">${rp(x.nilai)}</td></tr>`).join('') : '<tr><td></td><td>Tidak ada</td><td></td></tr>'}
        </tbody><tfoot><tr><td colspan="2"><b>Jumlah</b></td><td class="angka"><b>${rp(riil.reduce((s, x) => s + x.nilai, 0))}</b></td></tr></tfoot></table></li>
      <li>Jumlah uang pada angka 1 benar-benar dikeluarkan untuk pelaksanaan perjalanan dinas dimaksud. Apabila di kemudian hari terdapat kelebihan pembayaran, saya bersedia menyetorkan kelebihan tersebut ke kas ${st.acuan === 'pusat' ? 'negara' : 'daerah'}.</li></ol>
      <p>Demikian pernyataan ini dibuat dengan sebenarnya untuk dipergunakan sebagaimana mestinya.</p>
      <div class="ttd-bawah">${ttdBlok('Mengetahui/Menyetujui,', labelPejabat(), st.spj.pejNama, st.spj.pejNip)}
      <div><p>${kotaTgl()}</p><p>Pelaksana SPD</p><div class="ruang"></div><p><b>${esc(p.nama || '(.......................................)')}</b></p><p>NIP. ${esc(p.nip || '...................................')}</p></div></div></section>`;
    }).join(''));
  }
  const rentang = () => rentangTanggal(st.mulai, st.selesai);
  function keKuitansi(i) {
    if (!terakhir) return;
    const { p, h } = terakhir.H.per[i];
    const maksud = st.spj.maksud.trim();
    titipSuratku('kuitansi', {
      dari: 'Bendahara Pengeluaran', jumlah: String(h.total), penerima: p.nama || '', penerima_jabatan: p.jabatan || '', nomor: '',
      untuk: `Biaya perjalanan dinas ${st.jenis === 'dalam' ? 'dalam kota' : 'ke ' + tempatTeks()}${maksud ? ' dalam rangka ' + maksud : ''} tanggal ${rentang()}${st.spj.nomor ? ', sesuai SPD Nomor ' + st.spj.nomor : ''}`,
    });
    window.open(SURATKU + 'kuitansi/', '_blank', 'noopener');
  }
  const pegawaiSuratku = () => st.orang.map((r) => ({ nama: r.nama || '', nip: r.nip || '', pangkat: '', jabatan: r.jabatan || '' }));
  function keSuratTugas() {
    const maksud = st.spj.maksud.trim();
    titipSuratku('surat-tugas', {
      pegawai: pegawaiSuratku(),
      untuk: `Melaksanakan perjalanan dinas ${st.jenis === 'dalam' ? 'dalam kota' : 'ke ' + tempatTeks()}${maksud ? ' dalam rangka ' + maksud : ''} pada tanggal ${rentang()}.\nMelaporkan hasil pelaksanaan tugas kepada pimpinan.\nMelaksanakan tugas ini dengan penuh tanggung jawab.`,
    });
    window.open(SURATKU + 'surat-tugas/', '_blank', 'noopener');
  }
  function keLaporan() {
    const maksud = st.spj.maksud.trim();
    titipSuratku('laporan-perjalanan-dinas', {
      pelaksana: pegawaiSuratku(), mulai: st.mulai, selesai: st.selesai, tempat: st.jenis === 'dalam' ? '' : namaProv(idxProv(st.tujuan)),
      tentang: `Hasil perjalanan dinas${maksud ? ' ' + maksud : ''}${st.jenis === 'dalam' ? '' : ' di Provinsi ' + namaProv(idxProv(st.tujuan))}`,
    });
    window.open(SURATKU + 'laporan-perjalanan-dinas/', '_blank', 'noopener');
  }
  function salinRincian(tombol) {
    if (!terakhir) return;
    const { H, L } = terakhir;
    const t = [`Biaya perjalanan dinas ${st.jenis === 'dalam' ? 'dalam kota' : 'ke ' + tempatTeks()}, ${L.hari} hari (${rentang()})`];
    H.per.forEach(({ p, h }, i) => {
      t.push('', (p.nama || 'Pelaksana ' + (i + 1)) + ' (' + h.tingkat.nama + ')');
      h.item.forEach((x) => t.push(`- ${x.label}${x.rumus ? ' (' + x.rumus + ')' : ''}: ${rp(x.nilai)}`));
      t.push('Jumlah: ' + rp(h.total));
    });
    if (H.per.length > 1) t.push('', 'Jumlah seluruhnya: ' + rp(H.total));
    salin(t.join('\n'), tombol, 'Salin rincian');
    tampilDukung();
  }

  isiAwal();
  akar.addEventListener('input', (e) => {
    const el = e.target.closest('.pelaksana');
    if (el && e.target.dataset.k) { st.orang[+el.dataset.i][e.target.dataset.k] = e.target.value; hitung(); return; }
    if (bacaForm()) hitung();
  });
  akar.addEventListener('change', (e) => {
    const el = e.target.closest('.pelaksana');
    if (el && e.target.dataset.k) {
      const r = st.orang[+el.dataset.i], k = e.target.dataset.k;
      r[k] = e.target.value;
      if (k === 'tingkat') { r.rep = tingkatDari(st.acuan, r.tingkat).rep; $('[data-k="rep"]', el).value = r.rep; }
      hitung(); return;
    }
    if (bacaForm()) hitung();
  });
  akar.addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.classList.contains('hapus') && b.closest('.pelaksana')) { st.orang.splice(+b.closest('.pelaksana').dataset.i, 1); renderOrang(); }
    else if (b.classList.contains('tambah-pelaksana')) { const a = st.orang[st.orang.length - 1]; st.orang.push({ nama: '', nip: '', jabatan: '', tingkat: a.tingkat, rep: a.rep, inap: a.inap, tarifHotel: a.tarifHotel, tiket: a.tiket }); renderOrang(); }
    else if (b.classList.contains('ke-kuitansi-pd')) keKuitansi(+b.dataset.i);
    else if (b.classList.contains('cetak-rincian')) cetakRincian();
    else if (b.classList.contains('cetak-riil')) cetakRiil();
    else if (b.classList.contains('salin-pd')) salinRincian(b);
    else if (b.classList.contains('ke-surat-tugas')) keSuratTugas();
    else if (b.classList.contains('ke-laporan')) keLaporan();
    else if (b.classList.contains('reset-tarif')) { st.ubah = { ...bawaan.ubah, hotel: ['', '', '', ''] }; isiAwal(); hitung(); }
  });
  renderOrang();
}

const ALAT = { belanja: alatBelanja, honor: alatHonor, ppn: alatPPN, perjadin: alatPerjadin, hps: alatHPS, metode: alatMetode };
$$('[data-alat]').forEach((a) => { const f = ALAT[a.dataset.alat]; if (f) f(a); });

// Statistik kunjungan anonim (GoatCounter, tanpa cookie, tanpa isian). Kodenya: /alatku/assets/stat.js
;(function () { try { if (location.hostname === 'rahmat24434.github.io' && !window.__rStatMuat) { window.__rStatMuat = 1; var s = document.createElement('script'); s.src = '/alatku/assets/stat.js?v=1'; s.async = true; (document.head || document.documentElement).appendChild(s); } } catch (e) { /* abaikan */ } })();
