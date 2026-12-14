#!/usr/bin/env python3
"""Membangun situs statis Bendaharaku (GitHub Pages: rahmat24434.github.io/bendaharaku/).
Jalankan dari akar repo:  python3 _src/build.py
"""
import hashlib, html, json, os, re, datetime

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITUS = "https://rahmat24434.github.io/bendaharaku/"
SAWERIA = "https://saweria.co/raditsalju"
HARI_INI = datetime.date.today().isoformat()
SAUDARA = [
    ("https://rahmat24434.github.io/suratku/", "Suratku", "Kuitansi, nota dinas, daftar hadir"),
    ("https://rahmat24434.github.io/pangkatku/", "Pangkatku", "Angka kredit, KGB, dan pensiun PNS"),
    ("https://rahmat24434.github.io/hitungku/", "Hitungku", "Kalkulator gaji, PPh 21, dan THR"),
    ("https://rahmat24434.github.io/alatku/", "Alatku", "Kompres PDF dan foto, ubah ukuran gambar"),
    ("https://rahmat24434.github.io/siapcpns/", "SiapCPNS", "Latihan soal dan simulasi CAT"),
    ("https://rahmat24434.github.io/pasfotoku/", "PasFotoku", "Ganti latar pas foto merah atau biru"),
    ("https://rahmat24434.github.io/cvku/", "CVku", "Buat CV ATS dan surat lamaran"),
    ("https://rahmat24434.github.io/psikotesku/", "Psikotesku", "Latihan psikotes Kraepelin dan Pauli"),
    ("https://rahmat24434.github.io/tanahku/", "Tanahku", "Hitung luas tanah dan satuan daerah"),
]
SUMBER = {
    "pmk131": ("DJP: PMK 131/2024, tarif PPN 12% dengan DPP nilai lain 11/12", "https://www.pajak.go.id/id/artikel/pmk-1312024-tarif-ppn-sebelas-dua-belas"),
    "ppn2026": ("DDTCNews: tarif PPN 2026 tidak berubah", "https://news.ddtc.co.id/berita/nasional/1812992/tak-berubah-tarif-ppn-12-tetap-berlaku-untuk-barang-mewah-di-2026"),
    "pmk59": ("PMK 59/2022 tentang pemotongan dan pemungutan pajak oleh instansi pemerintah", "https://jdih.kemenkeu.go.id/download/cdc8cd2f-3008-4680-9a52-953ff0097747/59_PMK.03_2022%20.pdf"),
    "batas": ("DDTCNews: transaksi sampai Rp2 juta, PPN tidak dipungut instansi pemerintah", "https://news.ddtc.co.id/berita/nasional/1819173/transaksi-di-bawah-rp2-juta-ppn-tak-dipungut-instansi-pemerintah"),
    "pph22": ("DDTCNews: PPh 22 tidak dipungut instansi pemerintah", "https://news.ddtc.co.id/berita/nasional/1795085/penyebab-pph-pasal-22-tidak-dipotong-oleh-instansi-pemerintah"),
    "pp9": ("PP 9/2022 tentang tarif PPh final jasa konstruksi", "https://peraturan.bpk.go.id/Home/Details/199710/pp-no-9-tahun-2022"),
    "pp80": ("PP 80/2010 tentang tarif PPh 21 atas honorarium dari APBN/APBD", "https://luk.tsipil.ugm.ac.id/atur/PP80-2010PPh21.pdf"),
    "pppk": ("DDTCNews: honorarium PPPK tidak dipotong PPh 21 final", "https://news.ddtc.co.id/berita/nasional/1803058/honorarium-untuk-pns-dipotong-pph-21-final-bagaimana-dengan-pppk"),
    "pmk168": ("PMK 168/2023 tentang pemotongan PPh 21", "https://pajak.go.id/id/peraturan/petunjuk-pelaksanaan-pemotongan-pajak-atas-penghasilan-sehubungan-dengan-pekerjaan-jasa-1"),
    "makmin": ("DJP: mengklasifikasikan belanja makan minum bendahara pemerintah", "https://www.pajak.go.id/id/artikel/mengklasifikasikan-belanja-makan-minum-bendahara-pemerintah"),
    "pp20": ("DJP: PP 20/2026, PPh final 0,5% bagi UMKM", "https://www.pajak.go.id/id/node/119950"),
    "ringkas": ("KKP: ringkasan kewajiban perpajakan instansi pemerintah 2025", "https://ukpbj.kkp.go.id/media/uploads/material/ringkasan-kewajiban-perpajakan-instansi-pemerintah-2025.pdf"),
}


def baca(p, mode="r"):
    with open(os.path.join(AKAR, p), mode) as f:
        return f.read()


def tulis(p, isi):
    full = os.path.join(AKAR, p)
    os.makedirs(os.path.dirname(full) or AKAR, exist_ok=True)
    with open(full, "wb" if isinstance(isi, bytes) else "w", encoding=None if isinstance(isi, bytes) else "utf-8") as f:
        f.write(isi)


def sidik(b):
    return hashlib.sha1(b if isinstance(b, bytes) else b.encode()).hexdigest()[:10]


URUT = ["angka", "pajak", "app"]
V = {}
for n in URUT:
    p = f"assets/js/{n}.js"
    s = re.sub(r"from '\./([\w-]+)\.js(\?v=[0-9a-f]+)?'", lambda m: f"from './{m.group(1)}.js?v={V[m.group(1)]}'", baca(p))
    tulis(p, s)
    V[n] = sidik(s)
V["css"] = sidik(baca("assets/css/style.css"))
VERSI = sidik(json.dumps(V, sort_keys=True))

LOGO = ('<svg viewBox="0 0 36 36" aria-hidden="true"><path d="M7 4h22v26l-3.7-2.4-3.6 2.4-3.7-2.4-3.6 2.4-3.7-2.4L7 30z" fill="#fff" stroke="#1D5948" stroke-width="2.2" stroke-linejoin="round"/>'
        '<path d="M11.5 11h13M11.5 16h13" stroke="#1D5948" stroke-width="2"/><path d="M11.5 21.5h8" stroke="#B4382B" stroke-width="2.4"/></svg>')
NAV = [("", "Pajak belanja"), ("honorarium/", "Honorarium"), ("pajak-makan-minum/", "Makan minum"), ("tarif-pajak-bendahara/", "Tarif")]
JENIS = [("barang", "Pembelian barang"), ("jasa", "Jasa"), ("sewa-alat", "Sewa kendaraan atau alat"), ("sewa-bangunan", "Sewa tanah atau bangunan"),
         ("makan-resto", "Makan minum dari rumah makan"), ("katering", "Jasa katering"), ("konstruksi", "Jasa konstruksi")]
KONSTRUKSI = [("kecil", "Pekerjaan konstruksi, SBU kualifikasi kecil atau SKK perseorangan", "1,75%"), ("menengah", "Pekerjaan konstruksi, SBU kualifikasi menengah, besar, atau spesialis", "2,65%"),
              ("tanpa", "Pekerjaan konstruksi, tanpa SBU atau SKK", "4%"), ("terintegrasi", "Pekerjaan konstruksi terintegrasi, ber-SBU", "2,65%"),
              ("terintegrasi-tanpa", "Pekerjaan konstruksi terintegrasi, tanpa SBU", "4%"), ("konsultansi", "Konsultansi konstruksi, ber-SBU atau SKK perseorangan", "3,5%"),
              ("konsultansi-tanpa", "Konsultansi konstruksi, tanpa SBU atau SKK", "6%")]


def saudara_html():
    return '<div class="saudara">' + "".join(f'<a href="{u}" target="_blank" rel="noopener"><strong>{n}</strong><span>{d}</span></a>' for u, n, d in SAUDARA) + "</div>"


def faq(d):
    return '<dl class="faq">' + "".join(f"<dt>{q}</dt><dd>{a}</dd>" for q, a in d) + "</dl>"


def sumber(*kunci):
    return '<p class="sumber">Dasar hukum dan sumber: ' + "; ".join(f'<a href="{SUMBER[k][1]}" target="_blank" rel="noopener">{SUMBER[k][0]}</a>' for k in kunci) + ".</p>"


def kepala_artikel(h1, lede):
    return f'<section class="isi kepala-artikel"><h1 id="judul">{h1}</h1><p class="lede">{lede}</p></section>'


DUKUNG = f'<aside class="dukung" hidden><p>Membantu menyiapkan SPJ? Bendaharaku gratis dan tanpa iklan. <a href="{SAWERIA}" target="_blank" rel="noopener">Dukung lewat Saweria</a> agar tarifnya tetap diperbarui saat aturan berubah.</p></aside>'


def kalkulator(h1, lede, jenis="barang"):
    ubin = "".join(f'<label><input type="radio" name="jenis" value="{i}"{" checked" if i == jenis else ""}><span>{n}</span></label>' for i, n in JENIS)
    kual = "".join(f'<option value="{i}">{n} ({t})</option>' for i, n, t in KONSTRUKSI)
    return f"""
<section class="alat alat-belanja" data-alat="belanja" data-jenis="{jenis}" aria-labelledby="judul">
  <div class="alat-kepala"><h1 id="judul">{h1}</h1><p class="lede">{lede}</p></div>
  <form class="isian" autocomplete="off" onsubmit="return false">
    <fieldset class="medan"><legend>Jenis belanja</legend><div class="pilihan-jenis">{ubin}</div><p class="bantu contoh-jenis"></p></fieldset>
    <div class="medan" data-konstruksi hidden><label for="b-kual">Jenis pekerjaan dan kualifikasi</label><select id="b-kual">{kual}</select></div>
    <div class="medan"><label for="b-nilai">Nilai transaksi</label><input id="b-nilai" type="text" inputmode="decimal" placeholder="Contoh: 5.000.000">
      <label class="centang" data-termasuk><input type="checkbox" id="b-termasuk"> Nilai ini sudah termasuk PPN</label></div>
    <fieldset class="medan"><legend>Penyedia</legend>
      <div class="segmen"><label><input type="radio" name="bentuk" value="badan" checked><span>Badan usaha</span></label><label><input type="radio" name="bentuk" value="op"><span>Orang pribadi</span></label></div>
      <label class="centang"><input type="checkbox" id="b-pkp" checked> Pengusaha Kena Pajak (PKP)</label>
      <label class="centang"><input type="checkbox" id="b-npwp" checked> Punya NPWP atau NIK yang sudah terdaftar</label>
      <label class="centang" data-umkm><input type="checkbox" id="b-umkm"> Menyerahkan surat keterangan PPh final UMKM 0,5%</label>
    </fieldset>
    <div class="medan"><label for="b-uraian">Uraian (untuk rekap)</label><input id="b-uraian" type="text" placeholder="Contoh: Belanja ATK Januari"></div>
  </form>
  <div class="struk-wadah">
    <div class="struk-baki"><div class="struk-bayang"><div class="struk" aria-live="polite"></div></div></div>
    <div class="tombol-baris"><button type="button" class="tombol tombol-utama ke-rekap">Masukkan ke rekap</button><button type="button" class="tombol salin-rincian">Salin rincian</button><a class="tombol ke-kuitansi" href="https://rahmat24434.github.io/suratku/kuitansi/" target="_blank" rel="noopener">Buat kuitansi</a></div>
  </div>
</section>
<section class="rekap" data-rekap hidden aria-labelledby="judul-rekap">
  <div class="rekap-kepala"><h2 id="judul-rekap">Rekap pajak</h2><div class="tombol-baris"><button type="button" class="tombol cetak-rekap">Cetak rekap</button><button type="button" class="tombol tombol-teks kosongkan-rekap">Kosongkan</button></div></div>
  <div class="tabel-wadah"><table class="tabel-rekap"><thead><tr><th>No</th><th>Uraian</th><th class="angka">Tagihan</th><th class="angka">PPN dipungut</th><th class="angka">PPh</th><th>Jenis PPh</th><th class="angka">Dibayar</th><th><span class="sr">Hapus</span></th></tr></thead><tbody></tbody><tfoot></tfoot></table></div>
  <div class="rekap-setor"></div>
</section>"""


# ---------------------------------------------------------------- halaman
def h_beranda(akar):
    alat = kalkulator("Hitung pajak belanja bendahara", "Pilih jenis belanja, isi nilainya, dan tandai status penyedia. Kami hitung PPN dan PPh yang dipungut, jumlah yang disetor, dan yang dibayarkan ke penyedia.")
    isi = f"""
{DUKUNG}
<section><h2>Pajak yang dipotong atau dipungut bendahara</h2>
<div class="tabel-wadah"><table><thead><tr><th>Jenis belanja</th><th>PPh</th><th>PPN (penyedia PKP)</th></tr></thead><tbody>
<tr><td>Pembelian barang</td><td>PPh 22 1,5% bila di atas Rp2 juta</td><td>12% x 11/12 dari harga, bila di atas Rp2 juta</td></tr>
<tr><td>Jasa dari badan usaha</td><td>PPh 23 2%</td><td>Ya</td></tr>
<tr><td>Jasa dari orang pribadi</td><td>PPh 21: tarif Pasal 17 x 50% bruto</td><td>Ya, bila PKP</td></tr>
<tr><td>Sewa kendaraan atau alat</td><td>PPh 23 2%</td><td>Ya</td></tr>
<tr><td>Sewa tanah atau bangunan</td><td>PPh 4(2) final 10%</td><td>Ya</td></tr>
<tr><td>Makan minum dari rumah makan</td><td>PPh 22 1,5% bila di atas Rp2 juta</td><td>Tidak, objek pajak daerah</td></tr>
<tr><td>Jasa katering</td><td>PPh 23 2% (badan) atau PPh 21 (orang pribadi)</td><td>Tidak, objek pajak daerah</td></tr>
<tr><td>Jasa konstruksi</td><td>PPh 4(2) final 1,75% sampai 6%</td><td>Ya</td></tr>
</tbody></table></div>
<p>Penyedia tanpa NPWP dikenai tarif PPh 22 dan PPh 23 100% lebih tinggi, serta PPh 21 20% lebih tinggi. Penyedia yang menyerahkan surat keterangan PPh final UMKM dipotong 0,5% sebagai pengganti PPh 22, 23, atau 21. Rincian lengkap ada di <a href="{akar}tarif-pajak-bendahara/">daftar tarif pajak bendahara</a>.</p></section>
<section><h2>Contoh perhitungan</h2>
<p>Belanja barang Rp10.000.000 (belum termasuk PPN) dari CV yang PKP dan ber-NPWP:</p>
<ul><li>PPN: 12% x 11/12 x Rp10.000.000 = Rp1.100.000</li><li>Tagihan: Rp11.100.000</li><li>PPh 22: 1,5% x Rp10.000.000 = Rp150.000</li>
<li>Disetor ke kas negara: Rp1.250.000</li><li>Dibayarkan ke penyedia: Rp9.850.000</li></ul></section>
<section><h2>Pertanyaan umum</h2>{faq([
        ("Kenapa PPN 12% tetapi hasilnya 11%?", "Sejak 1 Januari 2025 tarif PPN 12%, tetapi untuk barang dan jasa yang tidak tergolong mewah dasar pengenaannya memakai nilai lain 11/12 dari harga. Hasilnya sama dengan 11% dari harga. Ketentuan ini tetap berlaku pada 2026."),
        ("Apakah transaksi di bawah Rp2 juta bebas pajak?", "Tidak. Batas Rp2 juta hanya menentukan siapa yang memungut. Untuk pembayaran paling banyak Rp2 juta (tidak termasuk PPN) yang tidak dipecah, bendahara tidak memungut PPN dan PPh 22; PPN tetap ditagih dan disetor sendiri oleh penyedia PKP. PPh 23, PPh 21, dan PPh final tetap dipotong berapa pun nilainya."),
        ("Bagaimana dengan pembelian lewat marketplace pengadaan?", "Untuk transaksi melalui pihak lain yang ditunjuk sebagai pemungut, PPN dan PPh dapat dipungut oleh pihak tersebut, bukan oleh bendahara. Periksa bukti pungut dari platform sebelum menghitung ulang."),
        ("Bagaimana cara menyetor?", "Sejak Coretax, bendahara membuat bukti potong atau bukti pungut di Coretax. Kode billing PPh unifikasi terbit otomatis setelah SPT masa dibuat. Kode akun pajak yang dipakai: PPN 411211, PPh 21 411121, PPh 22 411122, PPh 23 411124, dan PPh final 411128.")])}
{sumber("pmk131", "ppn2026", "pmk59", "batas", "pph22", "pmk168", "pp9", "pp20")}</section>"""
    return {"slug": "", "judul": "Bendaharaku: Kalkulator Pajak Bendahara (PPN, PPh 22, PPh 23, PPh 21)",
            "desk": "Hitung PPN dan PPh yang dipungut bendahara instansi pemerintah atas belanja barang, jasa, sewa, makan minum, katering, dan konstruksi, lengkap dengan jumlah yang dibayarkan ke penyedia.",
            "jenis": "alat", "alat": alat, "isi": isi}


def h_honor(akar):
    alat = """
<section class="alat alat-tunggal" data-alat="honor" aria-labelledby="judul">
  <div class="alat-kepala"><h1 id="judul">PPh 21 honorarium</h1>
  <p class="lede">Hitung potongan PPh 21 untuk narasumber, moderator, panitia, dan peserta kegiatan, lalu cetak daftar penerimaannya.</p></div>
  <form class="isian isian-baris" autocomplete="off" onsubmit="return false">
    <div class="medan lebar"><label for="h-kegiatan">Nama kegiatan</label><input id="h-kegiatan" type="text" placeholder="Contoh: Rapat koordinasi keamanan informasi"></div>
  </form>
  <div class="honor-daftar" role="list"></div>
  <div class="tombol-baris"><button type="button" class="tombol tambah-penerima">Tambah penerima</button><button type="button" class="tombol tombol-utama cetak-honor">Cetak daftar penerimaan</button></div>
  <div class="hasil-honor" aria-live="polite"></div>
  <div class="lembar-cetak" aria-hidden="true"></div>
</section>"""
    isi = f"""
{DUKUNG}
<section><h2>Tarif PPh 21 honorarium</h2>
<div class="tabel-wadah"><table><thead><tr><th>Penerima</th><th>PPh 21</th></tr></thead><tbody>
<tr><td>PNS golongan I dan II, TNI/Polri tamtama dan bintara, dan pensiunannya</td><td>0% final</td></tr>
<tr><td>PNS golongan III, TNI/Polri perwira pertama, dan pensiunannya</td><td>5% final dari bruto</td></tr>
<tr><td>PNS golongan IV, pejabat negara, TNI/Polri perwira menengah dan tinggi, dan pensiunannya</td><td>15% final dari bruto</td></tr>
<tr><td>PPPK</td><td>Tidak final. Honor digabung dengan penghasilan teratur bulan itu dan dipotong dengan tarif efektif bulanan</td></tr>
<tr><td>Bukan pegawai: narasumber, tenaga ahli, moderator non-ASN</td><td>Tarif Pasal 17 x 50% bruto</td></tr>
<tr><td>Peserta kegiatan non-ASN</td><td>Tarif Pasal 17 x bruto</td></tr>
</tbody></table></div>
<p>Tarif Pasal 17 berlapis: 5% sampai Rp60 juta, 15% sampai Rp250 juta, 25% sampai Rp500 juta, 30% sampai Rp5 miliar, dan 35% di atasnya. Untuk honor Rp1.000.000 kepada narasumber non-ASN, PPh 21-nya 5% x Rp500.000 = Rp25.000. Penerima tanpa NPWP dikenai tarif 20% lebih tinggi; NIK yang sudah terdaftar berfungsi sebagai NPWP.</p>
<p>Untuk SPJ honorarium, <a href="https://rahmat24434.github.io/suratku/daftar-hadir/" target="_blank" rel="noopener">daftar hadir</a> sebagai bukti kehadiran dan <a href="https://rahmat24434.github.io/suratku/kuitansi/" target="_blank" rel="noopener">kuitansi</a> bisa dibuat di Suratku.</p></section>
<section><h2>Pertanyaan umum</h2>{faq([
        ("Apakah honor PNS golongan II perlu bukti potong?", "Tarifnya 0%, sehingga tidak ada pajak yang disetor. Tetap catat dalam daftar penerimaan sebagai dokumen SPJ."),
        ("Bagaimana honor untuk PPPK?", "PP 80/2010 hanya mengatur PPh 21 final untuk PNS, TNI/Polri, pejabat negara, dan pensiunannya. Honor PPPK dipotong PPh 21 tidak final: digabung dengan gaji bulan yang sama lalu dihitung dengan tarif efektif bulanan. Koordinasikan dengan bendahara gaji."),
        ("Apakah honor narasumber dihitung kumulatif?", "Untuk bukan pegawai, PPh 21 dihitung dari 50% jumlah bruto pada setiap pembayaran dengan tarif Pasal 17, tanpa menjumlahkan penghasilan masa sebelumnya.")])}
{sumber("pp80", "pppk", "pmk168", "ringkas")}</section>"""
    return {"slug": "honorarium/", "judul": "Kalkulator PPh 21 Honorarium Narasumber, Panitia, dan PNS 2026 | Bendaharaku",
            "desk": "Hitung PPh 21 honorarium untuk PNS golongan I sampai IV, PPPK, narasumber non-ASN, dan peserta kegiatan, lalu cetak daftar penerimaan honorarium.",
            "jenis": "alat", "alat": alat, "isi": isi}


def h_makmin(akar):
    alat = kalkulator("Pajak belanja makan minum", "Rumah makan dan jasa katering dipajaki berbeda. Pilih yang sesuai, isi nilainya, dan lihat potongan pajaknya.", "makan-resto")
    isi = f"""
{DUKUNG}
<section><h2>Rumah makan atau katering?</h2>
<div class="dua-kolom"><div><h3>Rumah makan, restoran, warung</h3><p>Makanan dan minuman yang dibeli di rumah makan, termasuk yang dibawa pulang, diperlakukan sebagai pembelian biasa: dipungut PPh 22 1,5% bila nilainya di atas Rp2 juta.</p></div>
<div><h3>Jasa katering atau jasa boga</h3><p>Penyedia yang mengolah dan menyajikan makanan sesuai pesanan, sering lengkap dengan peralatan dan pelayan. Penyedia badan dipotong PPh 23 2%; penyedia orang pribadi dipotong PPh 21 bukan pegawai.</p></div></div>
<p>Keduanya bukan objek PPN, karena makanan dan minuman yang diserahkan restoran atau katering menjadi objek pajak daerah, yaitu pajak barang dan jasa tertentu (PBJT) atas makanan dan minuman. PBJT dipungut penjual sesuai peraturan daerah setempat. Sebagian daerah meminta bendahara memastikan PBJT sudah dibayar; periksa ketentuan daerah Anda.</p></section>
<section><h2>Contoh</h2>
<ul><li>Nasi kotak dari rumah makan Rp3.000.000: PPh 22 1,5% = Rp45.000, dibayarkan Rp2.955.000.</li>
<li>Katering rapat dari CV Rp3.000.000: PPh 23 2% = Rp60.000, dibayarkan Rp2.940.000.</li>
<li>Katering rumahan (orang pribadi) Rp3.000.000: PPh 21 = 5% x 50% x Rp3.000.000 = Rp75.000, dibayarkan Rp2.925.000.</li></ul>
<p>Untuk SPJ makan minum, Anda juga bisa membuat <a href="https://rahmat24434.github.io/suratku/daftar-hadir/" target="_blank" rel="noopener">daftar hadir</a> dan <a href="https://rahmat24434.github.io/suratku/kuitansi/" target="_blank" rel="noopener">kuitansi</a> di Suratku.</p>
{sumber("makmin", "pph22", "pmk168")}</section>"""
    return {"slug": "pajak-makan-minum/", "judul": "Pajak Belanja Makan Minum: Rumah Makan vs Katering (PPh 22, PPh 23) | Bendaharaku",
            "desk": "Hitung pajak belanja makan minum bendahara: PPh 22 untuk rumah makan, PPh 23 atau PPh 21 untuk katering, tanpa PPN karena objek pajak daerah.",
            "jenis": "alat", "alat": alat, "isi": isi}


def h_konstruksi(akar):
    alat = kalkulator("Pajak jasa konstruksi", "Hitung PPh final jasa konstruksi sesuai kualifikasi penyedia, beserta PPN yang dipungut bendahara.", "konstruksi")
    baris = "".join(f"<tr><td>{n}</td><td class=\"angka\">{t}</td></tr>" for _, n, t in KONSTRUKSI)
    isi = f"""
{DUKUNG}
<section><h2>Tarif PPh final jasa konstruksi</h2>
<div class="tabel-wadah"><table><thead><tr><th>Jenis pekerjaan dan kualifikasi</th><th class="angka">Tarif</th></tr></thead><tbody>{baris}</tbody></table></div>
<p>Tarif berlaku atas nilai kontrak tidak termasuk PPN dan bersifat final. Bila penyedia PKP, bendahara juga memungut PPN 12% x 11/12 dari nilai kontrak. Contoh: pekerjaan Rp100.000.000 oleh penyedia kualifikasi kecil dikenai PPh final 1,75% = Rp1.750.000 dan PPN Rp11.000.000.</p>
{sumber("pp9", "pmk131")}</section>"""
    return {"slug": "pajak-jasa-konstruksi/", "judul": "Tarif PPh Final Jasa Konstruksi PP 9/2022 dan Kalkulatornya | Bendaharaku",
            "desk": "Hitung PPh final jasa konstruksi 1,75%, 2,65%, 4%, 3,5%, dan 6% sesuai kualifikasi penyedia menurut PP 9/2022, beserta PPN yang dipungut bendahara.",
            "jenis": "alat", "alat": alat, "isi": isi}


def h_ppn(akar):
    alat = """
<section class="alat alat-tunggal" data-alat="ppn" aria-labelledby="judul">
  <div class="alat-kepala"><h1 id="judul">Hitung PPN 12% dengan DPP 11/12</h1>
  <p class="lede">Hitung harga sebelum PPN, DPP nilai lain, dan PPN dari nilai yang sudah atau belum termasuk PPN.</p></div>
  <form class="isian isian-baris" autocomplete="off" onsubmit="return false">
    <div class="medan"><label for="v-nilai">Nilai</label><input id="v-nilai" type="text" inputmode="decimal" value="11.100.000"></div>
    <fieldset class="medan"><legend>Nilai tersebut</legend><div class="segmen"><label><input type="radio" name="v-cara" value="termasuk" checked><span>Sudah termasuk PPN</span></label><label><input type="radio" name="v-cara" value="belum"><span>Belum termasuk PPN</span></label></div></fieldset>
  </form>
  <div class="hasil hasil-ppn" aria-live="polite"></div>
</section>"""
    isi = f"""
{DUKUNG}
<section><h2>Rumus PPN 2026</h2>
<p class="rumus">PPN = 12% x (11/12 x harga) = 11% x harga</p>
<p>Tarif PPN dalam undang-undang naik menjadi 12% mulai 1 Januari 2025. Untuk barang dan jasa yang tidak tergolong mewah, PMK 131/2024 menetapkan dasar pengenaan pajak berupa nilai lain sebesar 11/12 dari harga, sehingga beban PPN tetap 11%. Tarif 12% penuh hanya untuk barang mewah yang juga dikenai PPnBM. Pemerintah menyatakan ketentuan ini tidak berubah pada 2026.</p>
<p>Bila tagihan sudah termasuk PPN, harga sebelum PPN = tagihan x 100/111. Contoh: tagihan Rp11.100.000 berarti harga Rp10.000.000 dan PPN Rp1.100.000.</p></section>
<section><h2>Kapan bendahara memungut PPN?</h2>
<p>Instansi pemerintah ditunjuk sebagai pemungut PPN atas pembelian dari PKP rekanan. PPN tidak dipungut bendahara antara lain untuk pembayaran paling banyak Rp2.000.000 (tidak termasuk PPN) yang tidak dipecah, pembayaran jasa angkutan udara oleh perusahaan penerbangan, dan penyerahan yang mendapat fasilitas PPN tidak dipungut atau dibebaskan. Dalam hal itu PPN tetap ada dan dipungut serta disetor sendiri oleh penyedia.</p>
<p>Hitung PPN bersama PPh-nya di <a href="{akar}">kalkulator pajak belanja</a>.</p>
{sumber("pmk131", "ppn2026", "pmk59", "batas")}</section>"""
    return {"slug": "ppn-bendahara/", "judul": "Cara Hitung PPN 12% dengan DPP Nilai Lain 11/12 untuk Bendahara | Bendaharaku",
            "desk": "Hitung PPN 12% dengan DPP nilai lain 11/12 dari nilai yang sudah atau belum termasuk PPN, dan kapan bendahara instansi pemerintah memungut PPN.",
            "jenis": "alat", "alat": alat, "isi": isi}


def h_tarif(akar):
    isi = f"""
<section><h2>PPN</h2><ul>
<li>Tarif 12% dengan DPP nilai lain 11/12 dari harga untuk barang dan jasa tidak mewah, setara 11% dari harga.</li>
<li>Tidak dipungut bendahara bila pembayaran paling banyak Rp2.000.000 (tidak termasuk PPN) dan tidak dipecah; penyedia PKP memungut sendiri.</li>
<li>Makanan dan minuman dari restoran atau katering bukan objek PPN.</li></ul></section>
<section><h2>PPh 22</h2><ul>
<li>1,5% dari harga beli tidak termasuk PPN, untuk pembelian barang oleh bendahara.</li>
<li>Tidak dipungut bila pembayaran paling banyak Rp2.000.000 dan tidak dipecah.</li>
<li>100% lebih tinggi (3%) bila penyedia tidak memiliki NPWP.</li></ul></section>
<section><h2>PPh 23</h2><ul>
<li>2% dari jumlah bruto tidak termasuk PPN, untuk jasa dari badan usaha (termasuk katering) dan sewa harta selain tanah dan bangunan.</li>
<li>100% lebih tinggi (4%) bila penerima tidak memiliki NPWP.</li></ul></section>
<section><h2>PPh 21</h2><ul>
<li>Honorarium PNS dari APBN/APBD: final 0% (golongan I dan II), 5% (golongan III), 15% (golongan IV dan pejabat negara).</li>
<li>Bukan pegawai, termasuk jasa dari orang pribadi: tarif Pasal 17 x 50% bruto.</li>
<li>Peserta kegiatan: tarif Pasal 17 x bruto.</li>
<li>20% lebih tinggi bila penerima tidak memiliki NPWP. Hitung di <a href="{akar}honorarium/">kalkulator honorarium</a>.</li></ul></section>
<section><h2>PPh final</h2><ul>
<li>Sewa tanah dan bangunan: 10% dari jumlah bruto.</li>
<li>Jasa konstruksi: 1,75%, 2,65%, 3,5%, 4%, atau 6% sesuai jenis pekerjaan dan kualifikasi. Lihat <a href="{akar}pajak-jasa-konstruksi/">tarif jasa konstruksi</a>.</li>
<li>UMKM dengan surat keterangan: 0,5% dari jumlah bruto, menggantikan PPh 22, PPh 23, atau PPh 21. Sejak PP 20/2026, fasilitas ini untuk orang pribadi, perseroan perorangan, dan koperasi dengan peredaran bruto sampai Rp4,8 miliar setahun.</li></ul></section>
<section><h2>Kode akun pajak</h2>
<div class="tabel-wadah"><table><thead><tr><th>Jenis pajak</th><th>KAP</th></tr></thead><tbody>
<tr><td>PPh Pasal 21</td><td>411121</td></tr><tr><td>PPh Pasal 22</td><td>411122</td></tr><tr><td>PPh Pasal 23</td><td>411124</td></tr><tr><td>PPh final Pasal 4 ayat (2)</td><td>411128</td></tr><tr><td>PPN dalam negeri</td><td>411211</td></tr>
</tbody></table></div>
<p>Di Coretax, kode billing PPh unifikasi terbit otomatis setelah bukti potong dibuat dan SPT masa dikirim. Kode jenis setoran mengikuti pilihan yang tersedia di Coretax.</p>
{sumber("pmk131", "pmk59", "batas", "pph22", "pp80", "pmk168", "pp9", "pp20", "makmin", "ringkas")}</section>"""
    return {"slug": "tarif-pajak-bendahara/", "judul": "Daftar Tarif Pajak Bendahara 2026: PPN, PPh 21, 22, 23, dan Final | Bendaharaku",
            "desk": "Ringkasan tarif pajak yang dipotong dan dipungut bendahara instansi pemerintah pada 2026: PPN 12% x 11/12, PPh 22, PPh 23, PPh 21 honorarium, PPh final, dan KAP.",
            "jenis": "artikel", "alat": kepala_artikel("Daftar tarif pajak bendahara", "Ringkasan tarif yang berlaku pada 2026, dengan batas, pengecualian, dan kode akun pajaknya."), "isi": isi}


def h_tentang(akar):
    isi = f"""<section><p>Bendaharaku membantu bendahara pengeluaran, PPTK, dan penyedia menghitung PPN dan PPh atas belanja instansi pemerintah serta PPh 21 honorarium, lalu menyusun rekapnya untuk SPJ.</p>
<p>Tarif mengikuti peraturan yang dicantumkan di setiap halaman dan diperbarui bila aturan berubah. Hasilnya alat bantu hitung; perlakuan pajak transaksi tertentu bisa berbeda, jadi tetap ikuti ketentuan dan arahan kantor pajak setempat.</p>
<p>Bendaharaku bukan situs resmi Direktorat Jenderal Pajak atau instansi pemerintah mana pun. Gratis dan tanpa iklan. Bila bermanfaat, Anda bisa <a href="{SAWERIA}" target="_blank" rel="noopener">mendukung lewat Saweria</a>. Huruf Red Hat dipakai dengan lisensi SIL Open Font License.</p></section>"""
    return {"slug": "tentang/", "judul": "Tentang Bendaharaku", "desk": "Bendaharaku adalah kalkulator pajak bendahara instansi pemerintah yang gratis.",
            "jenis": "artikel", "alat": kepala_artikel("Tentang Bendaharaku", "Kalkulator pajak bendahara yang gratis dan tidak resmi."), "isi": isi}


def h_privasi(akar):
    isi = """<section><ul>
<li>Semua hitungan berjalan di perangkat Anda. Nilai transaksi, nama penerima, dan rekap tidak dikirim ke server.</li>
<li>Rekap dan daftar penerima disimpan di penyimpanan peramban perangkat Anda agar tidak hilang saat halaman dibuka lagi. Tombol Kosongkan atau penghapusan data situs di peramban akan menghapusnya.</li>
<li>Situs ini dihosting di GitHub Pages, yang dapat mencatat alamat IP pengunjung untuk keamanan layanannya.</li>
</ul></section>"""
    return {"slug": "privasi/", "judul": "Privasi | Bendaharaku", "desk": "Hitungan Bendaharaku berjalan di perangkat Anda dan tidak dikirim ke server.",
            "jenis": "artikel", "alat": kepala_artikel("Privasi", "Ringkas: data Anda tetap di perangkat Anda."), "isi": isi}


HALAMAN = [h_beranda, h_honor, h_makmin, h_konstruksi, h_ppn, h_tarif, h_tentang, h_privasi]


def kaki(akar):
    alat = "".join(f'<li><a href="{akar}{s}">{n}</a></li>' for s, n in [("", "Kalkulator pajak belanja"), ("honorarium/", "PPh 21 honorarium"), ("pajak-makan-minum/", "Pajak makan minum"),
                                                                        ("pajak-jasa-konstruksi/", "Pajak jasa konstruksi"), ("ppn-bendahara/", "Hitung PPN 12% DPP 11/12"), ("tarif-pajak-bendahara/", "Daftar tarif pajak bendahara")])
    info = "".join(f'<li><a href="{akar}{s}">{n}</a></li>' for s, n in [("tentang/", "Tentang"), ("privasi/", "Privasi")])
    sdr = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}: {d[0].lower() + d[1:]}</a></li>' for u, n, d in SAUDARA)
    return f"""
<footer class="kaki"><div class="kaki-dalam">
<div><h2>Bendaharaku</h2><ul>{alat}</ul></div>
<div><h2>Alat lain</h2><ul>{sdr}</ul></div>
<div><h2>Info</h2><ul>{info}</ul><p>Gratis, tanpa iklan, dan bukan situs resmi pemerintah.</p><p><a href="{SAWERIA}" target="_blank" rel="noopener">Dukung di Saweria</a></p></div>
</div></footer>"""


def ld(h, url):
    d = [{"@context": "https://schema.org", "@type": "WebApplication" if h["jenis"] == "alat" else "WebPage", "name": h["judul"].split(" | ")[0].split(": ")[0],
          "url": url, "description": h["desk"], "inLanguage": "id"}]
    if h["jenis"] == "alat":
        d[0].update({"applicationCategory": "FinanceApplication", "operatingSystem": "Web, Android, iOS", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "IDR"}, "isAccessibleForFree": True})
    if h["slug"]:
        d.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Bendaharaku", "item": SITUS},
            {"@type": "ListItem", "position": 2, "name": h["judul"].split(" | ")[0], "item": url}]})
    return json.dumps(d if len(d) > 1 else d[0], ensure_ascii=False)


def halaman(fn):
    akar = "../" * fn("")["slug"].count("/")
    h = fn(akar)
    url = SITUS + h["slug"]
    nav = "".join(f'<a href="{akar}{s}"{" aria-current=\"page\"" if s == h["slug"] else ""}>{n}</a>' for s, n in NAV)
    cfg = json.dumps({"akar": akar, "sw": f"{akar}sw.js"})
    return h["slug"], f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(h["judul"])}</title>
<meta name="description" content="{html.escape(h["desk"])}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#1D5948">
<link rel="icon" href="{akar}assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{akar}assets/img/ikon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{akar}assets/img/ikon-180.png">
<link rel="manifest" href="{akar}manifest.webmanifest">
<link rel="preload" href="{akar}assets/fonts/red-hat-display-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{akar}assets/fonts/red-hat-text-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{akar}assets/css/style.css?v={V['css']}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Bendaharaku">
<meta property="og:locale" content="id_ID">
<meta property="og:title" content="{html.escape(h["judul"].split(" | ")[0])}">
<meta property="og:description" content="{html.escape(h["desk"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITUS}assets/img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld(h, url)}</script>
</head>
<body>
<a class="lewati" href="#isi-utama">Langsung ke isi</a>
<header class="kepala-situs"><a class="merek" href="{akar}">{LOGO}<span>Bendaharaku</span></a><nav class="navigasi" aria-label="Menu utama">{nav}</nav></header>
<main id="isi-utama">
{h["alat"]}
<div class="isi">
{h["isi"]}
<section><h2>Alat gratis lainnya</h2>{saudara_html()}</section>
</div>
</main>
{kaki(akar)}
<script type="application/json" id="cfg">{cfg}</script>
<script type="module" src="{akar}assets/js/app.js?v={V['app']}"></script>
</body>
</html>
"""


def bangun():
    slugs = []
    for fn in HALAMAN:
        slug, isi = halaman(fn)
        tulis(slug + "index.html", isi)
        slugs.append(slug)
    a = "/bendaharaku/"
    tulis("404.html", f"""<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Halaman tidak ditemukan | Bendaharaku</title><meta name="robots" content="noindex"><link rel="icon" href="{a}assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{a}assets/css/style.css?v={V['css']}"></head><body><header class="kepala-situs"><a class="merek" href="{a}">{LOGO}<span>Bendaharaku</span></a></header>
<main class="isi" style="padding-top:56px"><h1>Halaman ini tidak ada</h1><p class="lede">Mungkin tautannya salah ketik atau halamannya sudah dipindah.</p>
<p><a class="tombol tombol-utama" href="{a}">Buka kalkulator pajak belanja</a></p></main></body></html>
""")
    tulis("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          "".join(f"  <url><loc>{SITUS}{s}</loc><lastmod>{HARI_INI}</lastmod></url>\n" for s in slugs) + "</urlset>\n")
    tulis("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITUS}sitemap.xml\n")
    tulis("manifest.webmanifest", json.dumps({
        "name": "Bendaharaku: kalkulator pajak bendahara", "short_name": "Bendaharaku", "lang": "id",
        "description": "Hitung PPN, PPh 22, PPh 23, PPh 21 honorarium, dan PPh final belanja instansi pemerintah.", "start_url": "./", "scope": "./", "display": "standalone",
        "background_color": "#FFFFFF", "theme_color": "#1D5948",
        "icons": [{"src": "assets/img/ikon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "assets/img/ikon-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "assets/img/ikon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, ensure_ascii=False, indent=2))
    inti = ["./", f"assets/css/style.css?v={V['css']}", "assets/img/favicon.svg", "manifest.webmanifest"] + [f"assets/js/{n}.js?v={V[n]}" for n in URUT] + \
        [f"assets/fonts/{f}" for f in sorted(os.listdir(os.path.join(AKAR, "assets/fonts")))]
    tulis("sw.js", baca("_src/sw.template.js").replace("__VERSI__", VERSI).replace("__INTI__", json.dumps(inti)))
    print(f"{len(slugs)} halaman, versi {VERSI}")


if __name__ == "__main__":
    bangun()
