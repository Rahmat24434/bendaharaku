// Hitungan biaya perjalanan dinas dalam negeri.
// Pusat: PMK 113/PMK.05/2012 jo. PMK 119/2023 dan KMK 296/2026 (SBM TA 2027).
// Daerah: Perpres 72/2025 tentang Standar Harga Satuan Regional (batas tertinggi; Perkada bisa lebih rendah).
import { DATA } from './perjadin-data.js?v=9b62a23dfa';

export const PROV = DATA.prov; // [slug, nama]
export const idxProv = (slug) => Math.max(0, PROV.findIndex((p) => p[0] === slug));
export const namaProv = (i) => (PROV[i] || ['', ''])[1];

// Representasi (KMK 296/2026 angka 25.2; Perpres 72/2025 Tabel 1.3): [luar kota, dalam kota > 8 jam]
export const REPRESENTASI = [
  { id: 'pn', nama: 'Pejabat negara atau pejabat daerah', luar: 250000, dalam: 125000 },
  { id: 'e1', nama: 'Pejabat eselon I', luar: 200000, dalam: 100000 },
  { id: 'e2', nama: 'Pejabat eselon II', luar: 150000, dalam: 75000 },
];
export const FULLBOARD = 130000; // KMK 296/2026 angka 29.2, uang harian kegiatan rapat fullboard (pusat)
export const PERSEN_TANPA_HOTEL = 0.3;
export const PERSEN_LOKAL_RIIL = 0.6;

// Tingkat pelaksana: indeks kolom tarif penginapan dan representasi bawaan.
export const TINGKAT = {
  daerah: [
    { id: 'kd', nama: 'Kepala daerah, wakil kepala daerah, atau pimpinan DPRD', hotel: 0, rep: 'pn' },
    { id: 'e1', nama: 'Pejabat eselon I', hotel: 0, rep: 'e1' },
    { id: 'dprd', nama: 'Anggota DPRD', hotel: 1, rep: '' },
    { id: 'e2', nama: 'Pejabat eselon II', hotel: 1, rep: 'e2' },
    { id: 'e3', nama: 'Pejabat eselon III atau golongan IV', hotel: 2, rep: '' },
    { id: 'e4', nama: 'Pejabat eselon IV atau golongan III, II, I', hotel: 3, rep: '' },
  ],
  pusat: [
    { id: 'pn', nama: 'Pejabat negara atau wakil menteri', hotel: 0, rep: 'pn' },
    { id: 'e1', nama: 'Pejabat eselon I', hotel: 0, rep: 'e1' },
    { id: 'pnl', nama: 'Pejabat negara lainnya', hotel: 1, rep: '' },
    { id: 'e2', nama: 'Pejabat eselon II', hotel: 1, rep: 'e2' },
    { id: 'e3', nama: 'Pejabat eselon III atau golongan IV', hotel: 2, rep: '' },
    { id: 'e4', nama: 'Pejabat eselon IV atau golongan III, II, I', hotel: 3, rep: '' },
  ],
};
export const KOLOM_HOTEL = {
  daerah: ['Kepala daerah, pimpinan DPRD, eselon I', 'Anggota DPRD, eselon II', 'Eselon III, golongan IV', 'Eselon IV, golongan III, II, I'],
  pusat: ['Pejabat negara, wakil menteri, eselon I', 'Pejabat negara lainnya, eselon II', 'Eselon III, golongan IV', 'Eselon IV, golongan III, II, I'],
};
export const tingkatDari = (acuan, id) => TINGKAT[acuan].find((t) => t.id === id) || TINGKAT[acuan][TINGKAT[acuan].length - 1];

export function uangHarian(acuan, jenis, keperluan, iProv) {
  if (keperluan === 'fullboard') return FULLBOARD;
  const r = DATA.uh[iProv];
  if (keperluan === 'diklat') return r[2];
  return jenis === 'dalam' ? r[1] : r[0];
}
export const batasHotel = (acuan, iProv, kolom) => DATA.hotel[acuan][iProv][kolom];
export const tarifTaksi = (acuan, iProv) => DATA.taksi[acuan][iProv]; // null bila tidak tercantum

// Jumlah hari dari tanggal ISO (termasuk hari berangkat dan kembali).
export function lamaPerjalanan(isoA, isoB) {
  if (!isoA || !isoB) return null;
  const a = Date.UTC(...isoA.split('-').map((x, i) => +x - (i === 1 ? 1 : 0)));
  const b = Date.UTC(...isoB.split('-').map((x, i) => +x - (i === 1 ? 1 : 0)));
  if (!(b >= a)) return null;
  const hari = Math.round((b - a) / 864e5) + 1;
  return { hari, malam: hari - 1 };
}

const angka = (v) => (v == null || v === '' || !isFinite(v) ? null : Math.max(0, Math.round(Number(v))));

/* o: { acuan: 'daerah'|'pusat', jenis: 'luar'|'dalam', keperluan: 'tugas'|'diklat'|'fullboard', asal, tujuan (indeks provinsi),
        hari, malam, taksiAsal, taksiTujuan, lokalRiil, lain, lainKet, ubah: { uh, hotel: [4], taksiAsal, taksiTujuan } }
   p: { nama, tingkat, rep, inap: 'hotel'|'tanpa'|'tidak', tarifHotel, tiket } */
export function hitungPelaksana(o, p) {
  const acuan = o.acuan === 'pusat' ? 'pusat' : 'daerah';
  const luar = o.jenis !== 'dalam';
  const iTempat = luar ? o.tujuan : o.asal;
  const t = tingkatDari(acuan, p.tingkat);
  const ubah = o.ubah || {};
  const hari = Math.max(0, o.hari | 0), malam = Math.max(0, o.malam | 0);
  const item = [], catatan = [];
  const tambah = (kode, label, nilai, cara, rumus = '', ket = '') => item.push({ kode, label, nilai: Math.round(nilai), cara, rumus, ket });
  const rp = (n) => 'Rp' + Math.round(n).toLocaleString('id-ID');

  // uang harian (lumpsum)
  let tarifUH = angka(ubah.uh) ?? uangHarian(acuan, o.jenis, o.keperluan, iTempat);
  const pakai60 = acuan === 'pusat' && luar && o.keperluan === 'tugas' && o.lokalRiil;
  const tarifUHdipakai = pakai60 ? Math.round(tarifUH * PERSEN_LOKAL_RIIL) : tarifUH;
  const labelUH = o.keperluan === 'fullboard' ? 'Uang harian rapat fullboard' : o.keperluan === 'diklat' ? 'Uang harian diklat' : luar ? 'Uang harian' : 'Uang harian dalam kota';
  tambah('uh', labelUH, hari * tarifUHdipakai, 'lumpsum', `${hari} hari x ${rp(tarifUHdipakai)}${pakai60 ? ' (60% dari ' + rp(tarifUH) + ')' : ''}`);

  // uang representasi (lumpsum), hanya perjalanan dinas jabatan
  const rep = REPRESENTASI.find((r) => r.id === p.rep);
  if (rep && o.keperluan === 'tugas') {
    const tr = luar ? rep.luar : rep.dalam;
    tambah('rep', 'Uang representasi', hari * tr, 'lumpsum', `${hari} hari x ${rp(tr)}`);
  }

  // penginapan
  const kolom = t.hotel;
  const batas = angka(ubah.hotel && ubah.hotel[kolom]) ?? batasHotel(acuan, iTempat, kolom);
  const inap = o.keperluan === 'fullboard' ? 'tidak' : p.inap;
  if (malam > 0 && inap === 'hotel') {
    const riil = angka(p.tarifHotel);
    const dipakai = riil == null ? batas : Math.min(riil, batas);
    if (riil != null && riil > batas) catatan.push(`Tarif hotel ${p.nama || 'pelaksana'} ${rp(riil)} per malam melebihi batas ${rp(batas)}; yang dapat dibayarkan paling banyak sebesar batas.`);
    tambah('hotel', 'Biaya penginapan', malam * dipakai, 'riil', `${malam} malam x ${rp(dipakai)}`, riil == null ? 'Batas tertinggi; bayar sesuai bukti' : 'Sesuai bukti');
  } else if (malam > 0 && inap === 'tanpa') {
    const per = Math.round(batas * PERSEN_TANPA_HOTEL);
    tambah('hotel30', 'Biaya penginapan tanpa hotel', malam * per, 'lumpsum', `${malam} malam x 30% x ${rp(batas)}`);
  }

  // transpor
  if (luar) {
    const tiket = angka(p.tiket);
    if (tiket) tambah('tiket', 'Tiket pergi pulang', tiket, 'riil', '', 'Sesuai bukti');
    const tAsal = angka(ubah.taksiAsal) ?? tarifTaksi(acuan, o.asal);
    const tTujuan = angka(ubah.taksiTujuan) ?? tarifTaksi(acuan, o.tujuan);
    if (o.taksiAsal) {
      if (tAsal == null) catatan.push(`Tarif taksi ${namaProv(o.asal)} tidak tercantum dalam KMK 296/2026; isi tarifnya di bagian Ubah tarif.`);
      else tambah('taksiAsal', 'Taksi di kota asal', 2 * tAsal, 'riil', `2 x ${rp(tAsal)}`, 'Ke dan dari bandara, terminal, stasiun, atau pelabuhan');
    }
    if (o.taksiTujuan) {
      if (tTujuan == null) catatan.push(`Tarif taksi ${namaProv(o.tujuan)} tidak tercantum dalam KMK 296/2026; isi tarifnya di bagian Ubah tarif.`);
      else tambah('taksiTujuan', 'Taksi di kota tujuan', 2 * tTujuan, 'riil', `2 x ${rp(tTujuan)}`, 'Dari dan ke bandara, terminal, stasiun, atau pelabuhan');
    }
  }
  const lain = angka(o.lain);
  if (lain) tambah('lain', o.lainKet ? 'Transpor: ' + o.lainKet : 'Transpor lainnya', lain, 'riil', '', 'Sesuai bukti');

  const total = item.reduce((s, x) => s + x.nilai, 0);
  return { item, total, catatan, tarifUH, batasHotel: batas, kolom, tingkat: t };
}

export function hitungSemua(o, daftar) {
  const per = daftar.map((p) => ({ p, h: hitungPelaksana(o, p) }));
  return { per, total: per.reduce((s, x) => s + x.h.total, 0) };
}
