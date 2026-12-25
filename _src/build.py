#!/usr/bin/env python3
"""Membangun situs statis Bendaharaku (GitHub Pages: urusanku.id/bendaharaku/).
Jalankan dari akar repo:  python3 _src/build.py
"""
import hashlib, html, json, os, re, datetime

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITUS = "https://urusanku.id/bendaharaku/"
SAWERIA = "https://saweria.co/raditsalju"
HARI_INI = datetime.date.today().isoformat()
SAUDARA = [
    ("https://urusanku.id/suratku/", "Suratku", "Kuitansi, daftar hadir, KAK, dan RAB"),
    ("https://urusanku.id/pangkatku/", "Pangkatku", "Angka kredit, SKP, dan latihan uji kompetensi"),
    ("https://urusanku.id/hitungku/", "Hitungku", "Kalkulator gaji, PPh 21, dan THR"),
    ("https://urusanku.id/alatku/", "Alatku", "Kompres PDF dan foto, ubah ukuran gambar"),
    ("https://urusanku.id/siapcpns/", "SiapCPNS", "Latihan soal dan simulasi CAT"),
    ("https://urusanku.id/pasfotoku/", "PasFotoku", "Ganti latar pas foto merah atau biru"),
    ("https://urusanku.id/cvku/", "CVku", "Buat CV ATS dan surat lamaran"),
    ("https://urusanku.id/psikotesku/", "Psikotesku", "Latihan psikotes Kraepelin dan Pauli"),
    ("https://urusanku.id/tanahku/", "Tanahku", "Hitung luas tanah dan satuan daerah"),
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
    "pmk54": ("PMK 54/2026 tentang Standar Biaya Masukan", "https://jdih.kemenkeu.go.id/dok/pmk-54-tahun-2026"),
    "kmk296": ("KMK 296/2026 tentang Rincian Besaran Standar Biaya Masukan TA 2027", "https://perencanaan.uin-malang.ac.id/wp-content/uploads/2026/09/KMK-296-Tahun-2026-tentang-Rincian-Besaran-Biaya-Masukan-TA-2027.pdf"),
    "shsr": ("Perpres 72/2025 tentang Standar Harga Satuan Regional", "https://peraturan.bpk.go.id/Details/321610/perpres-no-72-tahun-2025"),
    "shsrlamp": ("Lampiran I dan II Perpres 72/2025 (DJPK Kemenkeu)", "https://djpk.kemenkeu.go.id/?p=65565"),
    "pmk113": ("PMK 113/PMK.05/2012 tentang perjalanan dinas dalam negeri", "https://jdih.kemenkeu.go.id/dok/113-pmk-05-2012"),
    "djpperdin": ("DJP: PPh 21 honorarium PNS final, tidak termasuk biaya perjalanan dinas", "https://www.pajak.go.id/en/node/118189"),
    "pmk119": ("PMK 119/2023 tentang perubahan PMK 113/PMK.05/2012", "https://jdih.kemenkeu.go.id/download/e515828e-dc32-4470-aa11-249fac18b91a/2023pmkeuangan119.pdf"),
    "perpres46": ("Perpres 46/2025 tentang Perubahan Kedua atas Perpres 16/2018 tentang Pengadaan Barang/Jasa Pemerintah", "https://peraturan.bpk.go.id/Details/318647/perpres-no-46-tahun-2025"),
    "perpres46teks": ("Salinan teks Perpres 46/2025", "https://bkd.jabarprov.go.id/ppid/storage/files/shares/Peraturan/PERPRES_NO_46_2025.pdf"),
    "perpres16": ("Perpres 16/2018 tentang Pengadaan Barang/Jasa Pemerintah", "https://jdih.esdm.go.id/storage/document/Peraturan%20Presiden%20Nomor%2016%20Tahun%202018.pdf"),
    "djpbpl": ("DJPb: perbandingan pengadaan langsung dalam Perpres 12/2021 dan Perpres 46/2025", "https://djpb.kemenkeu.go.id/kppn/gunungsitoli/id/data-publikasi/artikel/2982-perbandingan-pengadaan-langsung-dalam-perpres-12-tahun-2021-dan-perpres-46-tahun-2025-perubahan-batas-nilai,-definisi,-dan-penguatan-digitalisasi.html"),
    "pupr8": ("Permen PUPR 8/2023 tentang Pedoman Penyusunan Perkiraan Biaya Pekerjaan Konstruksi", "https://peraturan.go.id/files/permen-pupr-no-8-tahun-2023.pdf"),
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


# tarif perjalanan dinas: _src/data/perjadin.json adalah sumber tunggal; modul JS dibangkitkan darinya
PJ = json.loads(open(os.path.join(AKAR, "_src/data/perjadin.json"), encoding="utf-8").read())
tulis("assets/js/perjadin-data.js",
      "// Tarif perjalanan dinas dalam negeri. Dibangkitkan dari _src/data/perjadin.json oleh _src/build.py; jangan disunting langsung.\n"
      "// Uang harian: KMK 296/2026 Lampiran I angka 25.1 (sama dengan Tabel 1.2 Perpres 72/2025).\n"
      "// Penginapan: pusat KMK 296/2026 angka 27; daerah Perpres 72/2025 Tabel 1.4. Taksi: pusat KMK 296/2026 Lampiran II angka 5; daerah Perpres 72/2025 Tabel 2.3.\n"
      "export const DATA = " + json.dumps(PJ, ensure_ascii=False, separators=(",", ":")) + ";\n")
URUT = ["angka", "pajak", "perjadin-data", "perjadin", "pengadaan", "app"]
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
NAV = [("", "Pajak belanja"), ("honorarium/", "Honorarium"), ("perjalanan-dinas/", "Perjalanan dinas"), ("kalkulator-hps/", "HPS"), ("pajak-makan-minum/", "Makan minum"), ("tarif-pajak-bendahara/", "Tarif")]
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
    <div class="tombol-baris"><button type="button" class="tombol tombol-utama ke-rekap">Masukkan ke rekap</button><button type="button" class="tombol salin-rincian">Salin rincian</button><a class="tombol ke-kuitansi" href="https://urusanku.id/suratku/kuitansi/" target="_blank" rel="noopener">Buat kuitansi</a></div>
  </div>
</section>
<section class="rekap" data-rekap hidden aria-labelledby="judul-rekap">
  <div class="rekap-kepala"><h2 id="judul-rekap">Rekap pajak</h2><div class="tombol-baris"><button type="button" class="tombol cetak-rekap">Cetak rekap</button><button type="button" class="tombol tombol-teks kosongkan-rekap">Kosongkan</button></div></div>
  <div class="tabel-wadah"><table class="tabel-rekap"><thead><tr><th>No</th><th>Uraian</th><th class="angka">Tagihan</th><th class="angka">PPN dipungut</th><th class="angka">PPh</th><th>Jenis PPh</th><th class="angka">Dibayar</th><th><span class="sr">Hapus</span></th></tr></thead><tbody></tbody><tfoot></tfoot></table></div>
  <div class="rekap-setor"></div>
</section>"""


# ---------------------------------------------------------------- perjalanan dinas
PROV = PJ["prov"]
NPROV = len(PROV)
KOLOM_HOTEL = {"daerah": ["Kepala daerah, pimpinan DPRD, eselon I", "Anggota DPRD, eselon II", "Eselon III, golongan IV", "Eselon IV, golongan III, II, I"],
               "pusat": ["Pejabat negara, wakil menteri, eselon I", "Pejabat negara lainnya, eselon II", "Eselon III, golongan IV", "Eselon IV, golongan III, II, I"]}


def rp(n):
    if n is None:
        return "Tidak tercantum"
    return "Rp" + f"{int(round(n)):,}".replace(",", ".")


def opsi_prov(pilih=""):
    return "".join(f'<option value="{sl}"{" selected" if sl == pilih else ""}>{nm}</option>' for sl, nm in PROV)


def alat_perjadin(h1, lede, preset=""):
    keperluan = "".join(f'<option value="{k}">{n}</option>' for k, n in [("tugas", "Tugas jabatan (rapat, koordinasi, monitoring)"), ("diklat", "Mengikuti diklat atau pelatihan tatap muka"), ("fullboard", "Rapat paket fullboard di luar kantor (khusus instansi pusat)")])
    ubah_hotel = "".join(f'<label class="medan"><span data-label-hotel>Batas penginapan kolom {k + 1}</span><input data-ubah-hotel type="text" inputmode="decimal"></label>' for k in range(4))
    return f"""
<section class="alat alat-perjadin" data-alat="perjadin" data-prov="{preset}" aria-labelledby="judul">
  <div class="alat-kepala"><h1 id="judul">{h1}</h1><p class="lede">{lede}</p></div>
  <form class="isian" autocomplete="off" onsubmit="return false">
    <fieldset class="medan"><legend>Acuan tarif</legend>
      <div class="segmen"><label><input type="radio" name="pd-acuan" value="daerah" checked><span>Pemerintah daerah</span></label><label><input type="radio" name="pd-acuan" value="pusat"><span>Kementerian/lembaga</span></label></div>
      <p class="bantu" data-acuan-bantu></p></fieldset>
    <fieldset class="medan"><legend>Jenis perjalanan</legend>
      <div class="segmen"><label><input type="radio" name="pd-jenis" value="luar" checked><span>Luar kota</span></label><label><input type="radio" name="pd-jenis" value="dalam"><span>Dalam kota lebih dari 8 jam</span></label></div></fieldset>
    <div class="medan"><label for="pd-keperluan">Keperluan</label><select id="pd-keperluan">{keperluan}</select></div>
    <div class="dua-medan">
      <div class="medan"><label for="pd-asal">Provinsi tempat kedudukan</label><select id="pd-asal">{opsi_prov("dki-jakarta")}</select></div>
      <div class="medan" data-tujuan><label for="pd-tujuan">Provinsi tujuan</label><select id="pd-tujuan">{opsi_prov(preset or "jawa-timur")}</select></div>
    </div>
    <div class="dua-medan">
      <div class="medan"><label for="pd-mulai">Tanggal berangkat</label><input id="pd-mulai" type="date"></div>
      <div class="medan"><label for="pd-selesai">Tanggal kembali</label><input id="pd-selesai" type="date"></div>
    </div>
    <p class="bantu lama" data-lama></p>
    <fieldset class="medan"><legend>Pelaksana</legend><div class="pd-daftar" role="list"></div>
      <div><button type="button" class="tombol tambah-pelaksana">Tambah pelaksana</button></div></fieldset>
    <fieldset class="medan"><legend>Transpor</legend>
      <div class="medan-grup" data-transpor-luar>
        <label class="centang"><input type="checkbox" id="pd-taksi-asal" checked> Taksi di kota asal, ke dan dari bandara, terminal, stasiun, atau pelabuhan (2 kali)</label>
        <label class="centang"><input type="checkbox" id="pd-taksi-tujuan" checked> Taksi di kota tujuan (2 kali)</label>
      </div>
      <label class="centang" data-lokal><input type="checkbox" id="pd-lokal-riil"> Transpor lokal dibayar sesuai bukti karena ada lebih dari satu lokasi tujuan di kabupaten/kota yang sama (uang harian menjadi 60%)</label>
      <div class="dua-medan">
        <div class="medan"><label for="pd-lain">Transpor lain per orang (opsional)</label><input id="pd-lain" type="text" inputmode="decimal" placeholder="Contoh: 150.000"></div>
        <div class="medan"><label for="pd-lain-ket">Keterangan</label><input id="pd-lain-ket" type="text" placeholder="Contoh: travel Banjarbaru ke Tanjung"></div>
      </div>
    </fieldset>
    <details class="lipat"><summary>Ubah tarif sesuai Perkada atau ketentuan instansi</summary>
      <p class="bantu">Kosongkan untuk memakai tarif standar. Angka yang Anda isi berlaku untuk semua pelaksana.</p>
      <div class="dua-medan">
        <div class="medan"><label for="pd-ubah-uh">Uang harian per hari</label><input id="pd-ubah-uh" type="text" inputmode="decimal"></div>
        <div class="medan"><label for="pd-ubah-taksi-asal">Taksi kota asal, sekali jalan</label><input id="pd-ubah-taksi-asal" type="text" inputmode="decimal"></div>
        <div class="medan"><label for="pd-ubah-taksi-tujuan">Taksi kota tujuan, sekali jalan</label><input id="pd-ubah-taksi-tujuan" type="text" inputmode="decimal"></div>
      </div>
      <div class="dua-medan">{ubah_hotel}</div>
      <button type="button" class="tombol tombol-teks reset-tarif">Kembalikan ke tarif standar</button>
    </details>
    <details class="lipat"><summary>Data untuk formulir SPJ (opsional)</summary>
      <div class="dua-medan">
        <div class="medan"><label for="pd-nomor">Nomor SPD</label><input id="pd-nomor" data-spj="nomor" type="text"></div>
        <div class="medan"><label for="pd-tgl-spd">Tanggal SPD</label><input id="pd-tgl-spd" data-spj="tglSpd" type="date"></div>
        <div class="medan"><label for="pd-kota">Kota tempat pembayaran</label><input id="pd-kota" data-spj="kota" type="text" placeholder="Contoh: Tanjung"></div>
        <div class="medan"><label for="pd-maksud">Maksud perjalanan</label><input id="pd-maksud" data-spj="maksud" type="text" placeholder="Contoh: mengikuti rapat koordinasi keamanan informasi"></div>
        <div class="medan"><label for="pd-bend-nama">Nama bendahara pengeluaran</label><input id="pd-bend-nama" data-spj="bendNama" type="text"></div>
        <div class="medan"><label for="pd-bend-nip">NIP bendahara</label><input id="pd-bend-nip" data-spj="bendNip" type="text" inputmode="numeric"></div>
        <div class="medan"><label for="pd-pej-label">Jabatan yang mengesahkan</label><input id="pd-pej-label" data-spj="pejLabel" type="text" placeholder="Pejabat Pembuat Komitmen atau PPTK"></div>
        <div class="medan"><label for="pd-pej-nama">Nama pejabat</label><input id="pd-pej-nama" data-spj="pejNama" type="text"></div>
        <div class="medan"><label for="pd-pej-nip">NIP pejabat</label><input id="pd-pej-nip" data-spj="pejNip" type="text" inputmode="numeric"></div>
      </div>
    </details>
  </form>
  <div class="struk-wadah">
    <div class="struk-baki"><div class="struk-bayang"><div class="struk" aria-live="polite"></div></div></div>
    <div class="tombol-baris"><button type="button" class="tombol tombol-utama cetak-rincian">Cetak rincian biaya</button><button type="button" class="tombol cetak-riil">Cetak daftar pengeluaran riil</button><button type="button" class="tombol salin-pd">Salin rincian</button></div>
    <div class="tombol-baris"><button type="button" class="tombol ke-surat-tugas">Buat surat tugas</button><button type="button" class="tombol ke-laporan">Buat laporan perjalanan</button></div>
  </div>
  <div class="lembar-cetak" aria-hidden="true"></div>
</section>"""


ATURAN_PERJADIN = """<ul>
<li><b>Uang harian</b> dan <b>uang representasi</b> dibayar <i>lumpsum</i> per hari sesuai jumlah hari dalam surat perjalanan dinas, termasuk hari berangkat dan hari kembali.</li>
<li><b>Penginapan</b> dibayar sesuai bukti (<i>at cost</i>) paling banyak sebesar batas tertinggi untuk jumlah malam menginap. Bila pelaksana tidak menginap di hotel atau tempat penginapan lain, diberikan biaya penginapan <i>lumpsum</i> sebesar 30% dari tarif penginapan di kota tujuan.</li>
<li><b>Tiket</b>, <b>taksi</b>, dan transpor lain dibayar sesuai bukti. Tarif taksi dalam tabel adalah satuan biaya per sekali jalan dari atau ke bandara, terminal, stasiun, atau pelabuhan.</li>
<li><b>Uang representasi</b> hanya untuk pejabat negara atau pejabat daerah, pejabat eselon I, dan pejabat eselon II yang melakukan perjalanan dinas jabatan sesuai tugas yang melekat pada jabatannya.</li>
<li><b>Uang harian diklat</b> untuk pegawai yang ditugaskan mengikuti pendidikan dan pelatihan tatap muka di luar kota atau di dalam kota lebih dari 8 jam.</li>
<li>Bagi instansi pusat, bila transpor lokal dibayar sesuai bukti karena ada lebih dari satu lokasi tujuan di kabupaten/kota yang sama, uang harian yang diberikan 60% dari satuan biayanya. Rapat paket <i>fullboard</i> di luar kantor memakai uang harian kegiatan rapat Rp130.000 per orang per hari.</li>
<li>Bagi pemerintah daerah, perjalanan dinas dalam kota sampai 8 jam hanya diberi uang transpor yang besarnya ditetapkan kepala daerah. Tarif SHSR adalah batas tertinggi; peraturan kepala daerah boleh menetapkan angka yang lebih rendah.</li>
</ul>"""


def contoh_prov(i):
    """Contoh hitungan 3 hari 2 malam golongan III ke provinsi i, tanpa tiket dan taksi."""
    uh = PJ["uh"][i][0]
    d, p = PJ["hotel"]["daerah"][i][3], PJ["hotel"]["pusat"][i][3]
    return uh, d, p, 3 * uh + 2 * d, 3 * uh + 2 * p


def tabel_prov(i):
    nm = PROV[i][1]
    uh = PJ["uh"][i]
    hd, hp = PJ["hotel"]["daerah"][i], PJ["hotel"]["pusat"][i]
    td, tp = PJ["taksi"]["daerah"][i], PJ["taksi"]["pusat"][i]
    baris_hotel = "".join(f'<tr><td>{KOLOM_HOTEL["daerah"][k]}<br><small>Pusat: {KOLOM_HOTEL["pusat"][k]}</small></td><td class="angka">{rp(hd[k])}</td><td class="angka">{rp(hp[k])}</td></tr>' for k in range(4))
    return f"""<div class="tabel-wadah"><table><caption class="sr">Tarif perjalanan dinas {nm}</caption><thead><tr><th>Komponen (per orang)</th><th class="angka">Pemerintah daerah (SHSR)</th><th class="angka">Kementerian/lembaga (SBM 2027)</th></tr></thead><tbody>
<tr><td>Uang harian luar kota, per hari</td><td class="angka">{rp(uh[0])}</td><td class="angka">{rp(uh[0])}</td></tr>
<tr><td>Uang harian dalam kota lebih dari 8 jam, per hari</td><td class="angka">{rp(uh[1])}</td><td class="angka">{rp(uh[1])}</td></tr>
<tr><td>Uang harian diklat, per hari</td><td class="angka">{rp(uh[2])}</td><td class="angka">{rp(uh[2])}</td></tr>
<tr class="sub"><td colspan="3">Batas penginapan per malam</td></tr>
{baris_hotel}
<tr><td>Taksi ke atau dari bandara/terminal, sekali jalan</td><td class="angka">{rp(td)}</td><td class="angka">{rp(tp)}</td></tr>
</tbody></table></div>"""


def daftar_prov(akar, kecuali=None):
    return '<ul class="daftar-prov">' + "".join(f'<li><a href="{akar}perjalanan-dinas/{sl}/">{nm}</a></li>' for j, (sl, nm) in enumerate(PROV) if j != kecuali) + "</ul>"


def h_perjadin(akar):
    alat = alat_perjadin("Kalkulator biaya perjalanan dinas 2027", "Hitung uang harian, penginapan, representasi, dan taksi untuk perjalanan dinas dalam negeri, lalu cetak rincian biaya dan daftar pengeluaran riil untuk SPJ.")
    isi = f"""
{DUKUNG}
<section><h2>Aturan yang dipakai</h2>
<p>Kalkulator ini memakai dua acuan. Pemerintah daerah memakai Standar Harga Satuan Regional dalam Perpres 72/2025, yang menggantikan Perpres 33/2020. Kementerian dan lembaga memakai Standar Biaya Masukan tahun anggaran 2027: mulai tahun ini besarannya tidak lagi tercantum dalam PMK, tetapi dalam KMK 296/2026 yang melaksanakan PMK 54/2026.</p>
{ATURAN_PERJADIN}
<p>Tarif per provinsi bisa dilihat di <a href="{akar}uang-harian-perjalanan-dinas/">tabel uang harian</a>, <a href="{akar}biaya-penginapan-perjalanan-dinas/">tabel biaya penginapan</a>, dan <a href="{akar}taksi-perjalanan-dinas/">tabel taksi</a>.</p></section>
<section><h2>Contoh perhitungan</h2>
<p>Pegawai golongan III pemerintah kabupaten di Kalimantan Selatan berangkat ke Jakarta selama 3 hari 2 malam, menginap di hotel seharga Rp700.000 per malam, dengan tiket pesawat pergi pulang Rp3.205.000:</p>
<ul><li>Uang harian DKI Jakarta: 3 x Rp530.000 = Rp1.590.000</li><li>Penginapan: 2 x Rp700.000 = Rp1.400.000 (batas SHSR Rp730.000)</li><li>Tiket: Rp3.205.000</li>
<li>Taksi di kota asal: 2 x Rp180.000 = Rp360.000; di Jakarta: 2 x Rp256.000 = Rp512.000</li><li>Jumlah: Rp7.067.000</li></ul>
<p>Tiket, penginapan, dan taksi dibayar sesuai bukti. Bila bukti taksi tidak ada, buat daftar pengeluaran riil.</p>
<p>Menyusun anggaran kegiatan yang memuat perjalanan dinas? Masukkan hasil hitungan ini ke <a href="https://urusanku.id/suratku/rencana-anggaran-biaya/" target="_blank" rel="noopener">rencana anggaran biaya (RAB)</a> dan <a href="https://urusanku.id/suratku/kerangka-acuan-kerja/" target="_blank" rel="noopener">KAK</a> di Suratku.</p></section>
<section><h2>Pertanyaan umum</h2>{faq([
        ("Bagaimana menghitung jumlah hari?", "Jumlah hari dihitung dari tanggal berangkat sampai tanggal kembali, keduanya ikut dihitung. Perjalanan 11 sampai 13 Januari berarti 3 hari dan 2 malam menginap."),
        ("Apakah uang harian luar kota dan dalam kota bisa dibayar bersamaan?", "Tidak untuk hari yang sama. Pilih jenis perjalanan sesuai surat tugas: luar kota untuk perjalanan yang melewati batas kota, dalam kota untuk perjalanan di dalam kota yang lebih dari 8 jam."),
        ("Saya pegawai pemerintah daerah, kenapa tarif di Perbup saya berbeda?", "SHSR dalam Perpres 72/2025 adalah batas tertinggi. Kepala daerah menetapkan standar harga satuan sendiri yang tidak boleh melebihinya, jadi angkanya bisa lebih rendah. Isi angka Perkada Anda di bagian Ubah tarif."),
        ("Bagaimana dengan PPPK atau pegawai non-ASN?", "Tingkat biaya perjalanan dinas mereka mengikuti penyetaraan yang ditetapkan instansi. Pilih tingkat yang setara di kolom Tingkat."),
        ("Apakah biaya perjalanan dinas dipotong pajak?", "Ketentuan PPh 21 atas honorarium dan imbalan lain yang dibebankan pada APBN atau APBD menyebutkan bahwa pemotongan finalnya tidak termasuk biaya perjalanan dinas. Karena itu bendahara tidak memotong PPh 21 dari uang harian dan penggantian biaya perjalanan dinas ASN.")])}
{sumber("shsr", "shsrlamp", "pmk54", "kmk296", "pmk113", "pmk119", "djpperdin")}</section>
<section><h2>Biaya perjalanan dinas per provinsi</h2>{daftar_prov(akar)}</section>"""
    return {"slug": "perjalanan-dinas/", "judul": "Kalkulator Biaya Perjalanan Dinas 2027: Uang Harian, Penginapan, Taksi | Bendaharaku",
            "desk": "Hitung biaya perjalanan dinas dalam negeri 2027 menurut SHSR Perpres 72/2025 untuk pemda dan SBM 2027 (KMK 296/2026) untuk kementerian/lembaga, lalu cetak rincian biaya dan daftar pengeluaran riil.",
            "jenis": "alat", "alat": alat, "isi": isi}


def h_uang_harian(akar):
    baris = "".join(f'<tr><td><a href="{akar}perjalanan-dinas/{sl}/">{nm}</a></td><td class="angka">{rp(PJ["uh"][i][0])}</td><td class="angka">{rp(PJ["uh"][i][1])}</td><td class="angka">{rp(PJ["uh"][i][2])}</td></tr>' for i, (sl, nm) in enumerate(PROV))
    isi = f"""
<section><h2>Uang harian per provinsi</h2>
<p>Satuan orang per hari. Angka untuk pemerintah daerah (Perpres 72/2025 Tabel 1.2) dan untuk kementerian/lembaga tahun anggaran 2027 (KMK 296/2026 Lampiran I angka 25.1) sama.</p>
<div class="tabel-wadah"><table><thead><tr><th>Provinsi</th><th class="angka">Luar kota</th><th class="angka">Dalam kota lebih dari 8 jam</th><th class="angka">Diklat</th></tr></thead><tbody>{baris}</tbody></table></div></section>
<section><h2>Uang representasi</h2>
<div class="tabel-wadah"><table><thead><tr><th>Pejabat</th><th class="angka">Luar kota</th><th class="angka">Dalam kota lebih dari 8 jam</th></tr></thead><tbody>
<tr><td>Pejabat negara, pejabat daerah, wakil menteri</td><td class="angka">Rp250.000</td><td class="angka">Rp125.000</td></tr>
<tr><td>Pejabat eselon I</td><td class="angka">Rp200.000</td><td class="angka">Rp100.000</td></tr>
<tr><td>Pejabat eselon II</td><td class="angka">Rp150.000</td><td class="angka">Rp75.000</td></tr></tbody></table></div>
<p>Hitung totalnya bersama penginapan dan taksi di <a href="{akar}perjalanan-dinas/">kalkulator perjalanan dinas</a>.</p></section>
<section><h2>Ketentuan</h2>{ATURAN_PERJADIN}{sumber("shsr", "shsrlamp", "kmk296", "pmk54", "pmk113")}</section>"""
    return {"slug": "uang-harian-perjalanan-dinas/", "judul": "Uang Harian Perjalanan Dinas 2027 per Provinsi (SBM dan SHSR) | Bendaharaku",
            "desk": "Tabel uang harian perjalanan dinas dalam negeri 2027 untuk 38 provinsi: luar kota, dalam kota lebih dari 8 jam, dan diklat, beserta uang representasi pejabat.",
            "jenis": "artikel", "alat": kepala_artikel("Uang harian perjalanan dinas 2027", "Satuan biaya uang harian untuk 38 provinsi, berlaku bagi pemerintah daerah dan kementerian/lembaga."), "isi": isi}


def h_penginapan(akar):
    def tabel(acuan):
        kep = "".join(f'<th class="angka">{k}</th>' for k in KOLOM_HOTEL[acuan])
        baris = "".join(f'<tr><td><a href="{akar}perjalanan-dinas/{sl}/">{nm}</a></td>' + "".join(f'<td class="angka">{rp(v)}</td>' for v in PJ["hotel"][acuan][i]) + "</tr>" for i, (sl, nm) in enumerate(PROV))
        return f'<div class="tabel-wadah"><table class="tabel-lebar"><thead><tr><th>Provinsi</th>{kep}</tr></thead><tbody>{baris}</tbody></table></div>'
    isi = f"""
<section><h2>Pemerintah daerah: SHSR Perpres 72/2025</h2>
<p>Satuan orang per malam, sebagai batas tertinggi dalam perencanaan dan pelaksanaan APBD (Lampiran I Tabel 1.4).</p>{tabel("daerah")}</section>
<section><h2>Kementerian/lembaga: SBM tahun anggaran 2027</h2>
<p>Satuan orang per malam, sebagai batas tertinggi (KMK 296/2026 Lampiran I angka 27).</p>{tabel("pusat")}</section>
<section><h2>Ketentuan</h2>
<ul><li>Penginapan dibayar sesuai bukti (<i>at cost</i>) paling banyak sebesar batas di atas.</li>
<li>Bila tidak menginap di hotel atau tempat penginapan lain, diberikan biaya penginapan <i>lumpsum</i> 30% dari tarif penginapan di kota tujuan sesuai tingkat pelaksana. Contoh: pegawai golongan III pemda ke Kalimantan Selatan selama 2 malam tanpa hotel mendapat 2 x 30% x Rp697.000 = Rp418.200.</li>
<li>Jumlah malam biasanya jumlah hari perjalanan dikurangi satu.</li></ul>
<p>Hitung di <a href="{akar}perjalanan-dinas/">kalkulator perjalanan dinas</a>.</p>{sumber("shsr", "shsrlamp", "kmk296", "pmk113", "pmk119")}</section>"""
    return {"slug": "biaya-penginapan-perjalanan-dinas/", "judul": "Biaya Penginapan Perjalanan Dinas 2027 per Provinsi dan Golongan | Bendaharaku",
            "desk": "Batas biaya penginapan perjalanan dinas 2027 untuk 38 provinsi menurut SHSR Perpres 72/2025 (pemda) dan SBM 2027 KMK 296/2026 (pusat), per eselon dan golongan, serta aturan 30% tanpa hotel.",
            "jenis": "artikel", "alat": kepala_artikel("Biaya penginapan perjalanan dinas 2027", "Batas tarif hotel per malam menurut tingkat pelaksana, untuk pemerintah daerah dan kementerian/lembaga."), "isi": isi}


def h_taksi(akar):
    baris = "".join(f'<tr><td><a href="{akar}perjalanan-dinas/{sl}/">{nm}</a></td><td class="angka">{rp(PJ["taksi"]["daerah"][i])}</td><td class="angka">{rp(PJ["taksi"]["pusat"][i])}</td></tr>' for i, (sl, nm) in enumerate(PROV))
    isi = f"""
<section><h2>Taksi perjalanan dinas per provinsi</h2>
<p>Satuan orang per kali, untuk perjalanan dari atau ke bandara, terminal bus, stasiun, atau pelabuhan.</p>
<div class="tabel-wadah"><table><thead><tr><th>Provinsi</th><th class="angka">Pemerintah daerah (SHSR)</th><th class="angka">Kementerian/lembaga (SBM 2027)</th></tr></thead><tbody>{baris}</tbody></table></div>
<p>KMK 296/2026 belum mencantumkan tarif untuk Papua Barat Daya, Papua Tengah, Papua Selatan, dan Papua Pegunungan; gunakan biaya riil sesuai bukti.</p></section>
<section><h2>Ketentuan</h2>
<ul><li>Biaya taksi dibayar sesuai bukti. Bagi pemerintah daerah, tarif ini termasuk Lampiran II Perpres 72/2025 yang bersifat estimasi, sehingga boleh dilampaui bila didukung bukti pengeluaran riil. Bagi kementerian/lembaga, tarif ini termasuk SBM yang dapat dilampaui.</li>
<li>Satu perjalanan dengan pesawat biasanya memakai empat kali taksi: dari kantor ke bandara asal, dari bandara tujuan ke tempat tujuan, lalu sebaliknya saat pulang. Dua kali memakai tarif provinsi asal dan dua kali tarif provinsi tujuan.</li>
<li>Bila bukti tidak dapat diperoleh, pengeluaran dicantumkan dalam daftar pengeluaran riil.</li></ul>
<p>Hitung di <a href="{akar}perjalanan-dinas/">kalkulator perjalanan dinas</a>.</p>{sumber("shsr", "shsrlamp", "kmk296", "pmk54")}</section>"""
    return {"slug": "taksi-perjalanan-dinas/", "judul": "Biaya Taksi Perjalanan Dinas 2027 per Provinsi | Bendaharaku",
            "desk": "Satuan biaya taksi perjalanan dinas dari dan ke bandara, terminal, stasiun, atau pelabuhan untuk 38 provinsi menurut SHSR Perpres 72/2025 dan SBM 2027.",
            "jenis": "artikel", "alat": kepala_artikel("Biaya taksi perjalanan dinas 2027", "Tarif taksi sekali jalan per provinsi untuk pemerintah daerah dan kementerian/lembaga."), "isi": isi}


def buat_h_prov(i):
    sl, nm = PROV[i]

    def h(akar):
        uh, d, p, td, tp = contoh_prov(i)
        alat = alat_perjadin(f"Biaya perjalanan dinas ke {nm} 2027", f"Tarif uang harian, penginapan, dan taksi tujuan {nm} untuk pemerintah daerah dan kementerian/lembaga, langsung dengan kalkulatornya.", sl)
        isi = f"""
{DUKUNG}
<section><h2>Tarif perjalanan dinas {nm}</h2>{tabel_prov(i)}
<p>Tarif pemerintah daerah dari Perpres 72/2025 tentang Standar Harga Satuan Regional; tarif kementerian/lembaga dari KMK 296/2026 untuk tahun anggaran 2027. Untuk pemerintah daerah, angka ini batas tertinggi dan peraturan kepala daerah bisa menetapkan lebih rendah.</p></section>
<section><h2>Contoh: 3 hari 2 malam ke {nm}</h2>
<p>Pegawai golongan III yang menginap di hotel seharga batas tertinggi, belum termasuk tiket dan taksi:</p>
<ul><li>Uang harian: 3 x {rp(uh)} = {rp(3 * uh)}</li>
<li>Penginapan pemerintah daerah: 2 x {rp(d)} = {rp(2 * d)}, jumlah {rp(td)}</li>
<li>Penginapan kementerian/lembaga: 2 x {rp(p)} = {rp(2 * p)}, jumlah {rp(tp)}</li></ul></section>
<section><h2>Ketentuan singkat</h2>{ATURAN_PERJADIN}{sumber("shsr", "shsrlamp", "kmk296", "pmk113")}</section>
<section><h2>Provinsi lain</h2>{daftar_prov(akar, i)}</section>"""
        return {"slug": f"perjalanan-dinas/{sl}/", "judul": f"Biaya Perjalanan Dinas ke {nm} 2027: Uang Harian dan Hotel | Bendaharaku",
                "desk": f"Uang harian perjalanan dinas {nm} 2027 {rp(uh)} per hari (luar kota), batas hotel per golongan untuk pemda dan pusat, tarif taksi, dan kalkulator biayanya.",
                "jenis": "alat", "alat": alat, "isi": isi}
    return h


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
<section><h2>Sebelum belanja: HPS dan metode pengadaan</h2>
<p>Menyusun harga perkiraan sendiri? <a href="{akar}kalkulator-hps/">Kalkulator HPS</a> menghitung harga acuan dari beberapa sumber harga, keuntungan, dan PPN, lalu menyarankan metode pemilihan dan bentuk kontrak menurut Perpres 46/2025. Batas nilainya ada di <a href="{akar}metode-pengadaan/">halaman metode pengadaan</a>.</p></section>
<section><h2>Biaya perjalanan dinas</h2>
<p>Menyiapkan SPJ perjalanan dinas? <a href="{akar}perjalanan-dinas/">Kalkulator perjalanan dinas</a> menghitung uang harian, penginapan, representasi, dan taksi menurut SHSR untuk pemerintah daerah dan SBM 2027 untuk kementerian/lembaga, lalu mencetak rincian biaya dan daftar pengeluaran riil.</p></section>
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
<p>Untuk SPJ honorarium, <a href="https://urusanku.id/suratku/daftar-hadir/" target="_blank" rel="noopener">daftar hadir</a> sebagai bukti kehadiran dan <a href="https://urusanku.id/suratku/kuitansi/" target="_blank" rel="noopener">kuitansi</a> bisa dibuat di Suratku.</p></section>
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
<p>Untuk SPJ makan minum, Anda juga bisa membuat <a href="https://urusanku.id/suratku/daftar-hadir/" target="_blank" rel="noopener">daftar hadir</a> dan <a href="https://urusanku.id/suratku/kuitansi/" target="_blank" rel="noopener">kuitansi</a> di Suratku.</p>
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


def pilihan_pbj(nama, pilih="barang"):
    return "".join(f'<label><input type="radio" name="{nama}" value="{i}"{" checked" if i == pilih else ""}><span>{n}</span></label>' for i, n in [("barang", "Barang"), ("konstruksi", "Pekerjaan konstruksi"), ("konsultansi", "Jasa konsultansi"), ("lainnya", "Jasa lainnya")])


TABEL_BATAS = """<div class="tabel-wadah"><table><thead><tr><th>Jenis pengadaan</th><th class="angka">Pengadaan langsung</th><th>Di atasnya</th></tr></thead><tbody>
<tr><td>Barang</td><td class="angka">sampai Rp200.000.000</td><td>Tender atau tender cepat</td></tr>
<tr><td>Jasa lainnya</td><td class="angka">sampai Rp200.000.000</td><td>Tender atau tender cepat</td></tr>
<tr><td>Pekerjaan konstruksi</td><td class="angka">sampai Rp400.000.000</td><td>Tender atau tender cepat</td></tr>
<tr><td>Jasa konsultansi</td><td class="angka">sampai Rp100.000.000</td><td>Seleksi</td></tr></tbody></table></div>"""
TABEL_KONTRAK = """<div class="tabel-wadah"><table><thead><tr><th>Bentuk kontrak</th><th>Dipakai untuk</th></tr></thead><tbody>
<tr><td>Bukti pembelian/pembayaran</td><td>Barang dan jasa lainnya sampai Rp10 juta</td></tr>
<tr><td>Kuitansi</td><td>Barang dan jasa lainnya sampai Rp50 juta</td></tr>
<tr><td>Surat perintah kerja (SPK)</td><td>Barang dan jasa lainnya di atas Rp50 juta sampai Rp200 juta; pekerjaan konstruksi sampai Rp400 juta; jasa konsultansi sampai Rp100 juta</td></tr>
<tr><td>Surat perjanjian</td><td>Barang dan jasa lainnya di atas Rp200 juta; pekerjaan konstruksi di atas Rp400 juta; jasa konsultansi di atas Rp100 juta</td></tr>
<tr><td>Surat pesanan</td><td>Pembelian melalui e-purchasing</td></tr></tbody></table></div>"""


def h_hps(akar):
    opsi = lambda daftar, pilih: "".join(f'<option value="{v}"{" selected" if v == pilih else ""}>{n}</option>' for v, n in daftar)
    metode = opsi([("rata", "Rata-rata"), ("median", "Nilai tengah (median)"), ("terendah", "Terendah"), ("tertinggi", "Tertinggi")], "rata")
    ppn = opsi([("efektif", "PPN 12% x DPP 11/12 (efektif 11%)"), ("penuh", "PPN 12% penuh (barang mewah)"), ("tanpa", "Tanpa PPN")], "efektif")
    bulat = opsi([("ribu", "Ke bawah, ke ribuan"), ("ratus", "Ke bawah, ke ratusan"), ("tanpa", "Tanpa pembulatan")], "ribu")
    alat = f"""
<section class="alat alat-hps" data-alat="hps" aria-labelledby="judul">
  <div class="alat-kepala"><h1 id="judul">Kalkulator HPS pengadaan barang/jasa</h1><p class="lede">Masukkan harga dari beberapa sumber untuk tiap item. Kami hitung harga acuan, keuntungan, PPN, dan total HPS, lalu sarankan metode pemilihan dan bentuk kontrak menurut Perpres 46/2025.</p></div>
  <form class="isian" autocomplete="off" onsubmit="return false">
    <div class="dua-medan">
      <div class="medan"><label for="h-paket">Nama paket</label><input id="h-paket" type="text" maxlength="160" placeholder="Contoh: Belanja alat tulis kantor"></div>
      <div class="medan"><label for="h-tahun">Tahun anggaran</label><input id="h-tahun" type="text" inputmode="numeric" maxlength="4"></div>
    </div>
    <fieldset class="medan"><legend>Jenis pengadaan</legend><div class="pilihan-jenis">{pilihan_pbj("h-jenis")}</div></fieldset>
    <div class="dua-medan">
      <div class="medan"><label for="h-pagu">Pagu anggaran (opsional)</label><input id="h-pagu" type="text" inputmode="decimal" placeholder="Contoh: 25.000.000"></div>
      <div class="medan"><label for="h-metode">Harga acuan tiap item</label><select id="h-metode">{metode}</select></div>
    </div>
    <label class="centang"><input type="checkbox" id="h-katalog"> Barang/jasa ini sudah tersedia di katalog elektronik</label>
    <fieldset class="medan"><legend>Harga dari sumber</legend><div class="segmen"><label><input type="radio" name="h-termasuk" value="ya" checked><span>Sudah termasuk PPN</span></label><label><input type="radio" name="h-termasuk" value="tidak"><span>Belum termasuk PPN</span></label></div>
      <p class="bantu">Harga toko dan toko daring umumnya sudah termasuk PPN. Kami keluarkan PPN-nya dulu, lalu PPN dihitung sekali di akhir.</p></fieldset>
    <div class="dua-medan">
      <div class="medan"><label for="h-untung">Keuntungan dan biaya tidak langsung (%)</label><input id="h-untung" type="text" inputmode="decimal" value="0" aria-describedby="h-untung-b"><p class="bantu" id="h-untung-b">Isi bila harga sumber belum memuatnya, misalnya harga pabrik atau analisa harga satuan.</p></div>
      <div class="medan"><label for="h-ppn">PPN</label><select id="h-ppn">{ppn}</select></div>
      <div class="medan"><label for="h-bulat">Pembulatan HPS</label><select id="h-bulat">{bulat}</select></div>
    </div>
    <details class="lipat"><summary>Ubah nama sumber harga</summary><div class="dua-medan">
      <div class="medan"><label for="h-l0">Sumber 1</label><input id="h-l0" data-label="0" type="text" maxlength="40"></div>
      <div class="medan"><label for="h-l1">Sumber 2</label><input id="h-l1" data-label="1" type="text" maxlength="40"></div>
      <div class="medan"><label for="h-l2">Sumber 3</label><input id="h-l2" data-label="2" type="text" maxlength="40"></div></div></details>
    <fieldset class="medan"><legend>Item</legend><div class="hps-daftar"></div>
      <div class="tombol-baris"><button type="button" class="tombol hps-tambah">Tambah item</button><button type="button" class="tombol tombol-teks hps-contoh">Isi contoh</button><button type="button" class="tombol tombol-teks hps-kosong">Kosongkan semua item</button></div></fieldset>
    <details class="lipat"><summary>Data penetapan untuk dicetak (opsional)</summary><div class="dua-medan">
      <div class="medan"><label for="h-kota">Kota</label><input id="h-kota" data-ttd="kota" type="text" placeholder="Contoh: Tanjung"></div>
      <div class="medan"><label for="h-tgl">Tanggal</label><input id="h-tgl" data-ttd="tgl" type="date"></div>
      <div class="medan"><label for="h-ppk">Nama PPK</label><input id="h-ppk" data-ttd="ppk" type="text"></div>
      <div class="medan"><label for="h-nip">NIP PPK</label><input id="h-nip" data-ttd="nip" type="text" inputmode="numeric"></div></div></details>
  </form>
  <div class="struk-wadah">
    <div class="struk-baki"><div class="struk-bayang"><div class="struk" aria-live="polite"></div></div></div>
    <div class="tombol-baris"><button type="button" class="tombol tombol-utama hps-cetak">Cetak rincian HPS</button><button type="button" class="tombol hps-csv">Unduh CSV</button><button type="button" class="tombol hps-salin">Salin rincian</button></div>
    <p class="bantu">Rincian tersimpan di peramban perangkat ini saja. Setelah kontrak dibayar, <a href="{akar}">hitung pajaknya di kalkulator pajak belanja</a>.</p>
  </div>
  <div class="lembar-cetak" aria-hidden="true"></div>
</section>"""
    isi = f"""
{DUKUNG}
<section><h2>Apa itu HPS</h2>
<p>Harga perkiraan sendiri (HPS) adalah perkiraan harga barang/jasa yang ditetapkan Pejabat Pembuat Komitmen (PPK), sudah memperhitungkan biaya tidak langsung, keuntungan, dan PPN. HPS dihitung secara keahlian dengan data yang dapat dipertanggungjawabkan.</p>
<ul><li>Nilai total HPS tidak rahasia, tetapi rinciannya bersifat rahasia.</li>
<li>HPS dipakai untuk menilai kewajaran harga penawaran, sebagai batas tertinggi penawaran yang sah, dan untuk menetapkan besaran jaminan.</li>
<li>HPS bukan dasar perhitungan kerugian negara.</li>
<li>HPS tidak diwajibkan untuk pengadaan sampai Rp10 juta dan e-purchasing sampai Rp100 juta.</li></ul></section>
<section><h2>Cara kalkulator menghitung</h2>
<ol><li>Harga acuan tiap item diambil dari harga sumber: rata-rata, nilai tengah, terendah, atau tertinggi sesuai pilihan.</li>
<li>Bila harga sumber sudah termasuk PPN, PPN-nya dikeluarkan dulu (dibagi 1,11 untuk PPN efektif 11%).</li>
<li>Harga acuan dikali volume menjadi harga dasar, lalu ditambah keuntungan dan biaya tidak langsung bila diisi.</li>
<li>PPN dihitung sekali dari jumlah sebelum PPN. Hasilnya dibulatkan ke bawah sesuai pilihan.</li></ol>
<p>Data harga bisa diambil dari survei harga pasar setempat, katalog elektronik atau toko daring, kontrak sejenis sebelumnya yang disesuaikan, standar harga satuan pemerintah daerah, atau informasi dari pabrikan dan distributor. Simpan bukti setiap sumber harga bersama rincian HPS.</p></section>
<section><h2>Contoh perhitungan</h2>
<p>Kertas HVS A4 sebanyak 50 rim dengan harga tiga toko Rp62.000, Rp64.500, dan Rp59.900 (sudah termasuk PPN):</p>
<ul><li>Rata-rata: Rp62.133,33. Tanpa PPN: Rp62.133,33 / 1,11 = Rp55.975,98</li><li>Harga dasar: 50 x Rp55.975,98 = Rp2.798.799</li>
<li>PPN 12% x 11/12: Rp307.867,89</li><li>Jumlah: Rp3.106.666,89, dibulatkan ke bawah menjadi HPS Rp3.106.000</li></ul></section>
<section><h2>Batas nilai metode pemilihan</h2>{TABEL_BATAS}
<p>Bila barang/jasa sudah tersedia di katalog elektronik, e-purchasing wajib dipakai. Rincian metode dan bentuk kontrak ada di <a href="{akar}metode-pengadaan/">halaman metode pengadaan</a>.</p></section>
<section><h2>Pertanyaan umum</h2>{faq([
        ("Apakah PPh dimasukkan ke dalam HPS?", "Tidak. HPS memuat PPN, sedangkan PPh dipotong atau dipungut bendahara saat pembayaran dari nilai kontrak. Hitung PPh-nya di kalkulator pajak belanja."),
        ("Berapa keuntungan yang wajar?", "Perpres tidak menetapkan angka tunggal. Harga toko umumnya sudah memuat keuntungan penjual, jadi kolom keuntungan biasanya dibiarkan 0%. Untuk pekerjaan konstruksi, harga satuan disusun dengan analisa harga satuan pekerjaan menurut pedoman Kementerian PU."),
        ("Bagaimana bila HPS melebihi pagu?", "Kontrak tidak dapat melebihi pagu anggaran. Kurangi volume atau sesuaikan spesifikasi, atau tinjau kembali anggarannya sebelum pemilihan penyedia."),
        ("Bolehkah memakai satu sumber harga saja?", "Boleh bila memang hanya ada satu sumber, tetapi pembanding dari beberapa sumber membuat HPS lebih mudah dipertanggungjawabkan. Kalkulator menandai item dengan selisih harga antarsumber lebih dari 30%.")])}
{sumber("perpres46", "perpres46teks", "perpres16", "pmk131", "pupr8")}</section>"""
    return {"slug": "kalkulator-hps/", "judul": "Kalkulator HPS Pengadaan Barang/Jasa 2026: Harga Acuan, PPN, Metode | Bendaharaku",
            "desk": "Hitung harga perkiraan sendiri (HPS) dari beberapa sumber harga, keuntungan, dan PPN 12% x 11/12, lalu lihat metode pemilihan dan bentuk kontraknya menurut Perpres 46/2025. Cetak rinciannya.",
            "jenis": "alat", "alat": alat, "isi": isi}


def h_metode(akar):
    alat = f"""
<section class="alat alat-metode" data-alat="metode" aria-labelledby="judul">
  <div class="alat-kepala"><h1 id="judul">Batas pengadaan langsung dan metode pemilihan</h1><p class="lede">Pilih jenis pengadaan dan isi nilai paketnya. Kami sarankan metode pemilihan, bentuk kontrak, dan pelaksananya menurut Perpres 16/2018 sebagaimana diubah terakhir dengan Perpres 46/2025.</p></div>
  <form class="isian" autocomplete="off" onsubmit="return false">
    <fieldset class="medan"><legend>Jenis pengadaan</legend><div class="pilihan-jenis">{pilihan_pbj("m-jenis")}</div></fieldset>
    <div class="medan"><label for="m-nilai">Nilai paket (HPS atau pagu, termasuk PPN)</label><input id="m-nilai" type="text" inputmode="decimal" placeholder="Contoh: 150.000.000"></div>
    <label class="centang"><input type="checkbox" id="m-katalog"> Sudah tersedia di katalog elektronik</label>
    <label class="centang"><input type="checkbox" id="m-tertentu"> Termasuk keadaan tertentu yang membolehkan penunjukan langsung</label>
    <label class="centang" data-cepat><input type="checkbox" id="m-cepat"> Spesifikasi dan volume sudah rinci, dan pelaku usaha sudah terkualifikasi di sistem informasi kinerja penyedia</label>
  </form>
  <div class="struk-wadah">
    <div class="struk-baki"><div class="struk-bayang"><div class="struk" aria-live="polite"></div></div></div>
    <div class="tombol-baris"><a class="tombol tombol-utama" href="{akar}kalkulator-hps/">Susun HPS-nya</a></div>
  </div>
</section>"""
    isi = f"""
{DUKUNG}
<section><h2>Batas nilai pengadaan langsung</h2>{TABEL_BATAS}
<p>Perpres 46/2025 menaikkan batas pengadaan langsung pekerjaan konstruksi menjadi Rp400 juta. Batas untuk barang dan jasa lainnya tetap Rp200 juta, dan jasa konsultansi tetap Rp100 juta.</p>
<p>Pengadaan langsung di atas Rp50 juta, penunjukan langsung, tender cepat, dan tender wajib memakai aplikasi sistem pengadaan elektronik yang memiliki fitur transaksi. Untuk jasa konsultansi, pengadaan langsung, penunjukan langsung, dan seleksi juga wajib memakai aplikasi tersebut.</p></section>
<section><h2>Metode pemilihan penyedia</h2>
<ul><li><b>E-purchasing</b> untuk barang/jasa yang sudah tercantum di katalog elektronik. Wajib dipakai bila kebutuhan tersedia di katalog, kecuali tidak terpenuhi dari segi volume, spesifikasi, waktu, lokasi, atau layanan, atau ada metode lain yang lebih efisien atau efektif menurut kajian PPK.</li>
<li><b>Pengadaan langsung</b> untuk nilai sampai batas di atas.</li>
<li><b>Penunjukan langsung</b> hanya dalam keadaan tertentu, termasuk pelaksanaan program prioritas pemerintah, bantuan pemerintah, dan/atau bantuan Presiden berdasarkan arahan Presiden.</li>
<li><b>Tender cepat</b> bila spesifikasi dan volume sudah rinci dan pelaku usaha sudah terkualifikasi di sistem informasi kinerja penyedia.</li>
<li><b>Tender</b> bila metode lain tidak dapat dipakai. Untuk jasa konsultansi, metode di atas batas pengadaan langsung adalah <b>seleksi</b>.</li></ul>
<p>Pengadaan langsung dilaksanakan Pejabat Pengadaan, sedangkan tender, seleksi, dan penunjukan langsung dilaksanakan Pokja Pemilihan pada UKPBJ. E-purchasing dilakukan oleh PPK atau Pejabat Pengadaan.</p></section>
<section><h2>Bentuk kontrak</h2>{TABEL_KONTRAK}</section>
<section><h2>Yang perlu diingat</h2>
<ul><li>Dilarang memecah pengadaan menjadi beberapa paket dengan maksud menghindari tender atau seleksi.</li>
<li>Paket barang, pekerjaan konstruksi, dan jasa lainnya dengan pagu sampai Rp15 miliar dicadangkan untuk usaha mikro, usaha kecil, dan koperasi, kecuali menuntut kemampuan teknis yang tidak dapat mereka penuhi.</li>
<li>Nilai total HPS tidak rahasia, sedangkan rinciannya rahasia. Susun dengan <a href="{akar}kalkulator-hps/">kalkulator HPS</a>.</li></ul></section>
<section><h2>Pertanyaan umum</h2>{faq([
        ("Nilai yang dibandingkan dengan batas itu termasuk PPN?", "Pakai nilai paket yang sama dengan HPS atau pagu, yaitu sudah termasuk PPN. Bila ragu, ikuti petunjuk UKPBJ di instansi Anda."),
        ("Apakah aturan ini berlaku untuk pemerintah daerah?", "Ya. Perpres pengadaan berlaku untuk kementerian, lembaga, dan perangkat daerah yang memakai APBN atau APBD. Kepala daerah dapat menerbitkan ketentuan teknis yang tidak bertentangan."),
        ("Bagaimana dengan swakelola?", "Swakelola adalah cara pengadaan yang dikerjakan sendiri oleh instansi, instansi lain, organisasi kemasyarakatan, atau kelompok masyarakat. Kalkulator ini hanya membahas pengadaan melalui penyedia."),
        ("Apakah halaman ini resmi?", "Tidak. Ini ringkasan untuk membantu perencanaan. Keputusan metode tetap menjadi kewenangan PA/KPA, PPK, dan UKPBJ sesuai ketentuan yang berlaku.")])}
{sumber("perpres46", "perpres46teks", "djpbpl", "perpres16")}</section>"""
    return {"slug": "metode-pengadaan/", "judul": "Batas Pengadaan Langsung 2026 dan Metode Pemilihan Penyedia (Perpres 46/2025) | Bendaharaku",
            "desk": "Batas nilai pengadaan langsung barang, jasa lainnya, konstruksi, dan konsultansi menurut Perpres 46/2025, bentuk kontrak per nilai, dan pengecek metode pemilihan penyedia.",
            "jenis": "alat", "alat": alat, "isi": isi}


def h_tentang(akar):
    isi = f"""<section><p>Bendaharaku membantu bendahara pengeluaran, PPTK, dan penyedia menghitung PPN dan PPh atas belanja instansi pemerintah, PPh 21 honorarium, dan biaya perjalanan dinas, lalu menyusun rekap dan formulirnya untuk SPJ. Untuk tahap persiapan pengadaan, tersedia kalkulator HPS dan ringkasan metode pemilihan penyedia.</p>
<p>Tarif mengikuti peraturan yang dicantumkan di setiap halaman dan diperbarui bila aturan berubah. Hasilnya alat bantu hitung; perlakuan pajak transaksi tertentu bisa berbeda, jadi tetap ikuti ketentuan dan arahan kantor pajak setempat.</p>
<p>Bendaharaku bukan situs resmi Direktorat Jenderal Pajak atau instansi pemerintah mana pun. Gratis dan tanpa iklan. Bila bermanfaat, Anda bisa <a href="{SAWERIA}" target="_blank" rel="noopener">mendukung lewat Saweria</a>. Huruf Red Hat dipakai dengan lisensi SIL Open Font License.</p></section>"""
    return {"slug": "tentang/", "judul": "Tentang Bendaharaku", "desk": "Bendaharaku adalah kalkulator pajak bendahara instansi pemerintah yang gratis.",
            "jenis": "artikel", "alat": kepala_artikel("Tentang Bendaharaku", "Kalkulator pajak bendahara yang gratis dan tidak resmi."), "isi": isi}


def h_privasi(akar):
    isi = """<section><ul>
<li>Semua hitungan berjalan di perangkat Anda. Nilai transaksi, nama penerima, rincian HPS, dan rekap tidak dikirim ke server.</li>
<li>Rekap dan daftar penerima disimpan di penyimpanan peramban perangkat Anda agar tidak hilang saat halaman dibuka lagi. Tombol Kosongkan atau penghapusan data situs di peramban akan menghapusnya.</li>
<li>Situs ini dihosting di GitHub Pages, yang dapat mencatat alamat IP pengunjung untuk keamanan layanannya.</li>
<li>Untuk mengetahui jumlah pengunjung dan fitur yang paling sering dipakai, situs ini mencatat statistik anonim lewat GoatCounter tanpa cookie: alamat halaman, situs perujuk, jenis peramban, lebar layar, dan perkiraan negara (alamat IP tidak disimpan). Isian, berkas, dan hasil tidak ikut dikirim. Bila halaman gagal berjalan, pesan galat teknisnya dicatat tanpa isianmu. Kalau kamu menekan tombol suka atau mengirim masukan, pilihan dan tulisanmu disimpan bersama alamat halaman dan jenis perangkat di Google Sheets milik pembuat situs. Nama atau kontak hanya ada bila kamu menulisnya.</li>
</ul></section>"""
    return {"slug": "privasi/", "judul": "Privasi | Bendaharaku", "desk": "Hitungan Bendaharaku berjalan di perangkat Anda dan tidak dikirim ke server.",
            "jenis": "artikel", "alat": kepala_artikel("Privasi", "Ringkas: data Anda tetap di perangkat Anda."), "isi": isi}


HALAMAN = [h_beranda, h_honor, h_perjadin, h_uang_harian, h_penginapan, h_taksi, h_hps, h_metode, h_makmin, h_konstruksi, h_ppn, h_tarif, h_tentang, h_privasi] + [buat_h_prov(i) for i in range(NPROV)]


def kaki(akar):
    alat = "".join(f'<li><a href="{akar}{s}">{n}</a></li>' for s, n in [("", "Kalkulator pajak belanja"), ("honorarium/", "PPh 21 honorarium"), ("pajak-makan-minum/", "Pajak makan minum"),
                                                                        ("pajak-jasa-konstruksi/", "Pajak jasa konstruksi"), ("ppn-bendahara/", "Hitung PPN 12% DPP 11/12"), ("tarif-pajak-bendahara/", "Daftar tarif pajak bendahara"),
                                                                        ("perjalanan-dinas/", "Biaya perjalanan dinas"), ("kalkulator-hps/", "Kalkulator HPS pengadaan"), ("metode-pengadaan/", "Batas pengadaan langsung dan metode pemilihan"), ("uang-harian-perjalanan-dinas/", "Uang harian perjalanan dinas"), ("biaya-penginapan-perjalanan-dinas/", "Penginapan perjalanan dinas"), ("taksi-perjalanan-dinas/", "Taksi perjalanan dinas")])
    info = "".join(f'<li><a href="{akar}{s}">{n}</a></li>' for s, n in [("tentang/", "Tentang"), ("privasi/", "Privasi")])
    sdr = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}: {d[0].lower() + d[1:]}</a></li>' for u, n, d in SAUDARA)
    return f"""
<footer class="kaki"><div class="kaki-dalam">
<div><h2>Bendaharaku</h2><ul>{alat}</ul></div>
<div><h2>Alat lain</h2><ul>{sdr}</ul></div>
<div><h2>Info</h2><ul>{info}</ul><p>Gratis, tanpa iklan, dan bukan situs resmi pemerintah.</p><p><a href="{SAWERIA}" target="_blank" rel="noopener">Dukung di Saweria</a></p></div>
</div><p class="pembuat" style="margin:0;padding:6px 20px 26px;text-align:center;font-size:.92em">Bagian dari <a href="https://urusanku.id/">Urusanku</a>. <span style="white-space:nowrap">Created by <b>Rahmat Ridhatullah</b></span></p></footer>"""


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
        "description": "Hitung PPN, PPh 22, PPh 23, PPh 21 honorarium, PPh final, dan biaya perjalanan dinas instansi pemerintah.", "start_url": "./", "scope": "./", "display": "standalone",
        "background_color": "#FFFFFF", "theme_color": "#1D5948",
        "icons": [{"src": "assets/img/ikon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "assets/img/ikon-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "assets/img/ikon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, ensure_ascii=False, indent=2))
    inti = ["./", f"assets/css/style.css?v={V['css']}", "assets/img/favicon.svg", "manifest.webmanifest"] + [f"assets/js/{n}.js?v={V[n]}" for n in URUT] + \
        [f"assets/fonts/{f}" for f in sorted(os.listdir(os.path.join(AKAR, "assets/fonts")))]
    tulis("sw.js", baca("_src/sw.template.js").replace("__VERSI__", VERSI).replace("__INTI__", json.dumps(inti)))
    print(f"{len(slugs)} halaman, versi {VERSI}")


if __name__ == "__main__":
    bangun()
