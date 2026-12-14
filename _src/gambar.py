#!/usr/bin/env python3
"""Ikon dan og.png Bendaharaku. Jalankan dari akar repo: python3 _src/gambar.py"""
import base64, pathlib
from playwright.sync_api import sync_playwright
AKAR = pathlib.Path(__file__).resolve().parent.parent
IMG = AKAR / "assets" / "img"; IMG.mkdir(parents=True, exist_ok=True)
def b64(p): return "data:font/woff2;base64," + base64.b64encode((AKAR / p).read_bytes()).decode()
JD = b64("assets/fonts/red-hat-display-latin-800-normal.woff2"); TX = b64("assets/fonts/red-hat-text-latin-400-normal.woff2"); MO = b64("assets/fonts/red-hat-mono-latin-500-normal.woff2")
LOGO = ('<svg viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg"><path d="M7 4h22v26l-3.7-2.4-3.6 2.4-3.7-2.4-3.6 2.4-3.7-2.4L7 30z" fill="#fff" stroke="#1D5948" stroke-width="2.2" stroke-linejoin="round"/>'
        '<path d="M11.5 11h13M11.5 16h13" stroke="#1D5948" stroke-width="2"/><path d="M11.5 21.5h8" stroke="#B4382B" stroke-width="2.4"/></svg>')
(IMG / "favicon.svg").write_text(LOGO, encoding="utf-8")
IKON = """<!doctype html><html><head><style>html,body{margin:0;width:%(s)dpx;height:%(s)dpx;background:%(bg)s;display:grid;place-items:center}svg{width:%(w)dpx;height:auto}</style></head><body>%(logo)s</body></html>"""
OG = """<!doctype html><html><head><style>
@font-face{font-family:D;src:url(%(jd)s) format('woff2');font-weight:800}@font-face{font-family:T;src:url(%(tx)s) format('woff2')}@font-face{font-family:M;src:url(%(mo)s) format('woff2')}
html,body{margin:0;width:1200px;height:630px;background:#fff;font-family:T;color:#17211D;overflow:hidden}
.w{display:grid;grid-template-columns:640px 1fr;height:100%%}.k{padding:0 0 0 64px;align-self:center}
.m{display:flex;gap:12px;align-items:center;font:800 44px D;margin-bottom:24px;color:#123A2F;letter-spacing:-1px}.m svg{width:52px;height:52px}
h1{font:800 70px/1.02 D;margin:0 0 22px;letter-spacing:-2px;color:#123A2F}p{font-size:28px;line-height:1.38;margin:0;color:#55635C}
.p{background:#1D5948;display:grid;place-items:center;background-image:repeating-linear-gradient(0deg,rgba(255,255,255,.07) 0 2px,transparent 2px 34px)}
.s{width:400px;background:#FFFEF9;padding:34px 28px 36px;font-size:22px;
-webkit-mask:radial-gradient(circle 9px at 50%% 0,#0000 98%%,#000) 50%% 0/22px 51%% repeat-x,radial-gradient(circle 9px at 50%% 100%%,#0000 98%%,#000) 50%% 100%%/22px 51%% repeat-x}
.s h2{font:800 22px D;text-align:center;margin:0 0 18px}.r{display:flex;justify-content:space-between;margin:9px 0}.r b{font:500 22px M}.red{color:#B4382B}
.g{border-top:2px dashed #9FB3A9;margin:12px 0}.t{border-top:4px double #1D5948;border-bottom:4px double #1D5948;padding:10px 0;margin-top:12px;display:flex;justify-content:space-between;font-weight:700}.t b{font:500 28px M;color:#123A2F}
</style></head><body><div class="w"><div class="k"><div class="m">%(logo)s<span>Bendaharaku</span></div>
<h1>Kalkulator pajak bendahara</h1><p>PPN 12%% x 11/12, PPh 22, PPh 23, PPh 21 honorarium, dan PPh final.</p></div>
<div class="p"><div class="s"><h2>Rincian pembayaran</h2>
<div class="r"><span>Harga</span><b>Rp10.000.000</b></div><div class="r"><span>PPN</span><b>Rp1.100.000</b></div><div class="r"><span>Tagihan</span><b>Rp11.100.000</b></div>
<div class="g"></div><div class="r red"><span>PPN dipungut</span><b>-Rp1.100.000</b></div><div class="r red"><span>PPh 22 1,5%%</span><b>-Rp150.000</b></div>
<div class="t"><span>Dibayar</span><b>Rp9.850.000</b></div></div></div></div></body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for n, s, w, bg in [("ikon-32.png", 32, 30, "#fff"), ("ikon-180.png", 180, 130, "#E4F0EA"), ("ikon-192.png", 192, 140, "#E4F0EA"), ("ikon-512.png", 512, 370, "#E4F0EA"), ("ikon-maskable-512.png", 512, 280, "#E4F0EA")]:
        pg = b.new_page(viewport={"width": s, "height": s}); pg.set_content(IKON % {"s": s, "w": w, "logo": LOGO, "bg": bg}); pg.screenshot(path=str(IMG / n)); pg.close()
    pg = b.new_page(viewport={"width": 1200, "height": 630}); pg.set_content(OG % {"jd": JD, "tx": TX, "mo": MO, "logo": LOGO}); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(IMG / "og.png")); b.close()
print("ok")
