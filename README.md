# Bendaharaku

https://rahmat24434.github.io/bendaharaku/

Kalkulator pajak bendahara instansi pemerintah: PPN 12% dengan DPP nilai lain 11/12, PPh 22, PPh 23, PPh 21 bukan pegawai dan honorarium, PPh final sewa tanah dan bangunan, jasa konstruksi, serta UMKM. Ada rekap pajak untuk SPJ dan daftar penerimaan honorarium siap cetak.

Situs statis untuk GitHub Pages, tanpa server dan tanpa iklan. Bukan situs resmi Direktorat Jenderal Pajak. Dukung lewat [Saweria](https://saweria.co/raditsalju).

## Membangun ulang

```
python3 _src/build.py     # halaman, sitemap, manifest, dan service worker
python3 _src/gambar.py    # ikon dan og.png (perlu Playwright)
```

- `assets/js/pajak.js`: tarif dan rumus, beserta dasar hukumnya.

Lisensi huruf ada di folder `LISENSI`.
