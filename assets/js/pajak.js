// Tarif dan rumus pajak atas belanja instansi pemerintah. Setiap tarif disertai dasar hukumnya.

export const BATAS_BENDAHARA = 2000000; // PPN dan PPh 22 tidak dipungut bila pembayaran paling banyak Rp2 juta tidak termasuk PPN dan tidak dipecah (PMK 59/2022 s.t.d.t.d. PMK 11/2025)
export const PPN = { tarif: 0.12, nilaiLain: 11 / 12 }; // UU HPP dan PMK 131/2024: tarif 12% x DPP nilai lain 11/12 untuk barang/jasa tidak mewah
export const TARIF_EFEKTIF_PPN = PPN.tarif * PPN.nilaiLain; // 11%
export const PPH22 = 0.015;
export const PPH23 = 0.02;
export const SEWA_TANAH_BANGUNAN = 0.10; // PPh 4(2) final
export const UMKM = 0.005; // PPh final PP 55/2022 s.t.d.d. PP 20/2026
export const PASAL17 = [[60e6, 0.05], [250e6, 0.15], [500e6, 0.25], [5e9, 0.30], [Infinity, 0.35]]; // UU HPP
// PPh final jasa konstruksi, PP 9/2022
export const KONSTRUKSI = [
  { id: 'kecil', nama: 'Pekerjaan konstruksi, SBU kualifikasi kecil atau SKK perseorangan', tarif: 0.0175 },
  { id: 'menengah', nama: 'Pekerjaan konstruksi, SBU kualifikasi menengah, besar, atau spesialis', tarif: 0.0265 },
  { id: 'tanpa', nama: 'Pekerjaan konstruksi, tanpa SBU atau SKK', tarif: 0.04 },
  { id: 'terintegrasi', nama: 'Pekerjaan konstruksi terintegrasi, ber-SBU', tarif: 0.0265 },
  { id: 'terintegrasi-tanpa', nama: 'Pekerjaan konstruksi terintegrasi, tanpa SBU', tarif: 0.04 },
  { id: 'konsultansi', nama: 'Konsultansi konstruksi, ber-SBU atau SKK perseorangan', tarif: 0.035 },
  { id: 'konsultansi-tanpa', nama: 'Konsultansi konstruksi, tanpa SBU atau SKK', tarif: 0.06 },
];
// PPh 21 final honorarium dari APBN/APBD bagi PNS, TNI/Polri, pejabat negara, dan pensiunannya (PP 80/2010 Pasal 4)
export const HONOR_FINAL = { I: 0, II: 0, III: 0.05, IV: 0.15, pejabat: 0.15 };

// KAP Coretax
export const KAP = { ppn: '411211', pph21: '411121', pph22: '411122', pph23: '411124', final: '411128' };

export const JENIS = [
  { id: 'barang', nama: 'Pembelian barang', contoh: 'ATK, bahan habis pakai, peralatan, suku cadang' },
  { id: 'jasa', nama: 'Jasa', contoh: 'servis, pemeliharaan, kebersihan, desain, konsultan non-konstruksi' },
  { id: 'sewa-alat', nama: 'Sewa kendaraan atau alat', contoh: 'sewa mobil, bus, tenda, sound system, genset' },
  { id: 'sewa-bangunan', nama: 'Sewa tanah atau bangunan', contoh: 'sewa gedung, aula, ruang pertemuan, kantor' },
  { id: 'makan-resto', nama: 'Makan minum dari rumah makan', contoh: 'nasi kotak atau hidangan yang dibeli di restoran, warung, kafe' },
  { id: 'katering', nama: 'Jasa katering', contoh: 'penyedia jasa boga yang mengolah dan menyajikan sesuai pesanan' },
  { id: 'konstruksi', nama: 'Jasa konstruksi', contoh: 'pembangunan, rehabilitasi, perencanaan dan pengawasan konstruksi' },
];
export const namaJenis = (id) => (JENIS.find((j) => j.id === id) || {}).nama || '';

export function pasal17(dpp) {
  let sisa = Math.max(0, dpp), bawah = 0, pajak = 0;
  for (const [atas, t] of PASAL17) {
    const lapis = Math.min(sisa, atas - bawah);
    if (lapis <= 0) break;
    pajak += lapis * t; sisa -= lapis; bawah = atas;
  }
  return pajak;
}

const turun = (x) => Math.floor(x + 1e-6);

// Hitung pajak satu transaksi belanja.
// o: {jenis, bentuk: 'badan'|'op', pkp, npwp, umkm, kualifikasi, nilai, termasukPPN}
export function hitungBelanja(o) {
  const nilai = Math.max(0, Number(o.nilai) || 0);
  const tanpaPPN = o.jenis === 'makan-resto' || o.jenis === 'katering';
  const ppnBerlaku = !!o.pkp && !tanpaPPN;
  let harga, ppn;
  if (ppnBerlaku && o.termasukPPN) { harga = Math.round(nilai / (1 + TARIF_EFEKTIF_PPN)); ppn = nilai - harga; }
  else { harga = nilai; ppn = ppnBerlaku ? turun(harga * TARIF_EFEKTIF_PPN) : 0; }
  const tagihan = harga + ppn;
  const dibawahBatas = harga <= BATAS_BENDAHARA;
  const ppnDipungut = ppnBerlaku && !dibawahBatas ? ppn : 0;
  const catatan = [];
  const pph = []; // {jenis, label, tarif, dasar, nilai, kap, final}
  const umkmBoleh = o.umkm && !['konstruksi', 'sewa-bangunan'].includes(o.jenis);
  if (umkmBoleh) {
    pph.push({ jenis: 'final', label: 'PPh final UMKM 0,5%', tarif: UMKM, dasar: harga, nilai: turun(harga * UMKM), kap: KAP.final, final: true });
    catatan.push('Penyedia menyerahkan surat keterangan PPh final UMKM, sehingga dipotong PPh final 0,5% sebagai pengganti PPh 22, PPh 23, atau PPh 21.');
  } else if (o.jenis === 'barang' || o.jenis === 'makan-resto') {
    if (dibawahBatas) catatan.push('PPh 22 tidak dipungut karena nilai pembelian paling banyak Rp2.000.000 (tidak termasuk PPN) dan bukan pembayaran yang dipecah.');
    else {
      const t = PPH22 * (o.npwp ? 1 : 2);
      pph.push({ jenis: 'pph22', label: 'PPh 22 ' + persen(t), tarif: t, dasar: harga, nilai: turun(harga * t), kap: KAP.pph22 });
      if (!o.npwp) catatan.push('Tarif PPh 22 100% lebih tinggi karena penyedia tidak memiliki NPWP.');
    }
  } else if (o.jenis === 'jasa' || o.jenis === 'katering') {
    if (o.bentuk === 'op') {
      const dpp = harga * 0.5, k = o.npwp ? 1 : 1.2, nilaiPajak = turun(pasal17(dpp) * k);
      pph.push({ jenis: 'pph21', label: 'PPh 21 bukan pegawai', tarif: nilaiPajak / (harga || 1), dasar: dpp, nilai: nilaiPajak, kap: KAP.pph21, rumus: '50% x bruto x tarif Pasal 17' + (o.npwp ? '' : ' x 120%') });
      catatan.push('Penyedia orang pribadi dipotong PPh 21 bukan pegawai: tarif Pasal 17 dikalikan 50% dari jumlah bruto.');
    } else {
      const t = PPH23 * (o.npwp ? 1 : 2);
      pph.push({ jenis: 'pph23', label: 'PPh 23 ' + persen(t), tarif: t, dasar: harga, nilai: turun(harga * t), kap: KAP.pph23 });
      if (!o.npwp) catatan.push('Tarif PPh 23 100% lebih tinggi karena penyedia tidak memiliki NPWP.');
    }
  } else if (o.jenis === 'sewa-alat') {
    const t = PPH23 * (o.npwp ? 1 : 2);
    pph.push({ jenis: 'pph23', label: 'PPh 23 ' + persen(t), tarif: t, dasar: harga, nilai: turun(harga * t), kap: KAP.pph23 });
  } else if (o.jenis === 'sewa-bangunan') {
    pph.push({ jenis: 'final', label: 'PPh 4(2) final 10%', tarif: SEWA_TANAH_BANGUNAN, dasar: harga, nilai: turun(harga * SEWA_TANAH_BANGUNAN), kap: KAP.final, final: true });
  } else if (o.jenis === 'konstruksi') {
    const k = KONSTRUKSI.find((x) => x.id === o.kualifikasi) || KONSTRUKSI[0];
    pph.push({ jenis: 'final', label: 'PPh 4(2) final ' + persen(k.tarif), tarif: k.tarif, dasar: harga, nilai: turun(harga * k.tarif), kap: KAP.final, final: true });
  }
  if (tanpaPPN) catatan.push('Makanan dan minuman dari restoran atau jasa katering bukan objek PPN. Atasnya berlaku pajak daerah (PBJT makanan dan minuman) yang dipungut penjual sesuai peraturan daerah.');
  else if (!o.pkp) catatan.push('Penyedia bukan PKP, sehingga tidak ada PPN.');
  else if (dibawahBatas) catatan.push('PPN tidak dipungut bendahara karena nilainya paling banyak Rp2.000.000. PPN tetap dibayar dalam tagihan, lalu dipungut dan disetor sendiri oleh penyedia PKP.');
  const totalPPh = pph.reduce((a, x) => a + x.nilai, 0);
  const dibayar = tagihan - ppnDipungut - totalPPh;
  return { harga, ppn, ppnBerlaku, ppnDipungut, tagihan, pph, totalPPh, setor: ppnDipungut + totalPPh, dibayar, dibawahBatas, catatan, dppNilaiLain: Math.round(harga * PPN.nilaiLain) };
}

export function persen(t) {
  return (Math.round(t * 10000) / 100).toString().replace('.', ',') + '%';
}

// PPh 21 honorarium. kategori: 'pns' | 'pejabat' | 'pppk' | 'bukan-pegawai' | 'peserta'
export function hitungHonor({ kategori, golongan, bruto, npwp = true }) {
  bruto = Math.max(0, Number(bruto) || 0);
  if (kategori === 'pns') { const t = HONOR_FINAL[golongan] ?? 0; return { pph: turun(bruto * t), tarif: t, ket: 'PPh 21 final ' + persen(t), final: true }; }
  if (kategori === 'pejabat') return { pph: turun(bruto * HONOR_FINAL.pejabat), tarif: HONOR_FINAL.pejabat, ket: 'PPh 21 final 15%', final: true };
  if (kategori === 'pppk') return { pph: null, tarif: null, ket: 'Tidak final, digabung dengan gaji bulan itu', final: false };
  const k = npwp ? 1 : 1.2;
  if (kategori === 'peserta') { const p = turun(pasal17(bruto) * k); return { pph: p, tarif: p / (bruto || 1), ket: 'Tarif Pasal 17 x bruto' + (npwp ? '' : ' x 120%'), final: false }; }
  const p = turun(pasal17(bruto * 0.5) * k);
  return { pph: p, tarif: p / (bruto || 1), ket: 'Tarif Pasal 17 x 50% bruto' + (npwp ? '' : ' x 120%'), final: false };
}
