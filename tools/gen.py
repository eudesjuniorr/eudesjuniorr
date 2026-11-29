"""Gera os SVGs do README (cabeçalho + cartão estilo neofetch), temas claro e escuro,
com a JetBrains Mono embutida (subset, woff2 em base64)."""
import base64, io, sys
from html import escape
from fontTools import subset
from fontTools.ttLib import TTFont

import os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)            # raiz do repositório
FONTS = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "fonts")     # .ttf da JetBrains Mono

THEMES = {
    "light": dict(text="#1f2328", muted="#57606a", line="#d0d7de", dots="#afb8c1",
                  accent="#4a74b9", box="#f6f8fa"),
    "dark":  dict(text="#e6edf3", muted="#8b949e", line="#30363d", dots="#484f58",
                  accent="#7ba0d4", box="#161b22"),
}

# ---------- conteúdo ----------
TAG = "EUDES JR — LAB"
NAME = "Eudes Jr"
SUB = "Pharmacist learning electronics, automation, and programming with AI."

W = 64  # largura do cartão, em caracteres
CARD = [
    ("title", "eudes@lab"),
    ("kv", "Education", "Pharmacy"),
    ("kv", "Mode", "Self-taught"),
    ("kv", "Focus", "Electronics, automation, programming with AI"),
    ("kv", "Status", "Documenting my learning in public"),
    ("blank",),
    ("kv", "Workbench", "Arduino Uno, OLED SSD1306, DHT11, DS18B20"),
    ("kv", "Languages", "C++, Python"),
    ("kv", "Interests.Hardware", "Electronics"),
    ("kv", "Interests.AI", "AI Engineering"),
    ("kv", "Interests.Software", "Software Architecture"),
    ("blank",),
    ("kv", "Hobbies.Science", "Science fiction, space, astronomy"),
    ("kv", "Hobbies.Leisure", "Books, soccer, video games"),
    ("blank",),
    ("section", "Contact"),
    ("kv", "Website", "under construction"),
    ("kv", "Email", "eudes.jr@icloud.com"),
]

# ---------- fonte ----------
all_text = TAG + NAME + SUB + "".join("".join(r[1:]) for r in CARD) + ".:-─@ "
chars = set(all_text) | set(map(chr, range(32, 127)))

def font_b64(fname):
    f = TTFont(f"{FONTS}/{fname}", recalcTimestamp=False)  # saída determinística
    opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["kern"]
    s = subset.Subsetter(opts); s.populate(text="".join(chars)); s.subset(f)
    buf = io.BytesIO(); f.flavor = "woff2"; f.save(buf)
    return base64.b64encode(buf.getvalue()).decode()

FONT_CSS = "".join(
    f"@font-face{{font-family:'JBM';font-weight:{w};src:url(data:font/woff2;base64,{font_b64(fn)}) format('woff2');}}"
    for w, fn in [(400, "JetBrainsMono-Regular.ttf"), (700, "JetBrainsMono-Bold.ttf")]
)
FAMILY = "'JBM', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# ---------- cabeçalho ----------
def header(c):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="168" viewBox="0 0 1000 168" role="img" aria-label="Eudes Jr — {escape(SUB)}">
  <style>{FONT_CSS}
    text {{ font-family: {FAMILY}; }}
    .tag  {{ font-size: 12px; font-weight: 400; fill: {c['muted']}; letter-spacing: 3px; }}
    .name {{ font-size: 44px; font-weight: 700; fill: {c['text']}; letter-spacing: -1px; }}
    .sub  {{ font-size: 15px; font-weight: 400; fill: {c['muted']}; }}
    .led  {{ animation: blink 2s steps(1) infinite; }}
    @keyframes blink {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: .15; }} }}
  </style>
  <text class="tag" x="3" y="26">{escape(TAG)}</text>
  <text class="name" x="0" y="78">{escape(NAME)}</text>
  <text class="sub" x="3" y="108">{escape(SUB)}</text>
  <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path d="M6 144 H966" stroke="{c['line']}" stroke-width="1.5"/>
    <path d="M6 144 H100 L114 130 H220 L234 144 H256" stroke="{c['accent']}" stroke-width="2"/>
  </g>
  <circle cx="6" cy="144" r="3" fill="{c['accent']}"/>
  <circle cx="256" cy="144" r="3" fill="{c['accent']}"/>
  <circle cx="977" cy="144" r="6" fill="none" stroke="{c['line']}" stroke-width="1.5"/>
  <circle class="led" cx="977" cy="144" r="3.5" fill="{c['accent']}"/>
</svg>
"""

# ---------- cartão: buraco negro em ASCII + informações ----------
sys.path.insert(0, HERE)
from blackhole import frames as bh_frames

ART = dict(fs=9.5, cols=64, n=30, period=4.5)   # n quadros por loop, period em segundos

def card(c):
    FS, LH, PAD = 14, 22, 36
    CW = FS * 0.6
    width = 1000
    block_h = LH * (len(CARD) - 1) + FS
    height = PAD * 2 + block_h
    info_x = width - PAD - W * CW
    t = lambda cls, s: f'<tspan class="{cls}">{escape(s)}</tspan>'
    lines = []
    for row in CARD:
        kind = row[0]
        if kind == "title":
            txt = t("v", row[1]) + " " + t("d", "─" * (W - len(row[1]) - 1))
        elif kind == "section":
            txt = t("d", "- ") + t("v", row[1]) + " " + t("d", "─" * (W - len(row[1]) - 3))
        elif kind == "blank":
            txt = t("d", ".")
        else:
            _, k, v = row
            n = W - 2 - len(k) - 1 - 2 - len(v)
            assert n >= 3, (k, v)
            txt = t("d", ". ") + t("k", k) + t("d", ":") + " " + t("d", "." * n) + " " + t("v", v)
        lines.append(txt)
    info = "\n".join(
        f'  <text class="i" x="{info_x:.1f}" y="{PAD + FS + i * LH}">{l}</text>' for i, l in enumerate(lines))

    # arte: ocupa a coluna da esquerda, mesma altura do bloco de texto
    afs = ART["fs"]; acw = afs * 0.6
    art_w = info_x - 24 - PAD
    cols = int(art_w // acw)
    alh = afs * 1.08
    rows = int(block_h // alh)
    ax = PAD + (art_w - cols * acw) / 2
    ay = PAD + (block_h - rows * alh) / 2 + afs * 0.8
    fr = bh_frames(cols, rows, acw, alh, n=ART["n"])
    T, N = ART["period"], ART["n"]
    groups = []
    for i, grid in enumerate(fr):
        rows_svg = "".join(
            f'<text x="{ax:.1f}" y="{ay + r * alh:.1f}">{escape(s)}</text>' for r, s in enumerate(grid) if s.strip())
        groups.append(f'  <g class="f" style="animation-delay:{i * T / N:.3f}s">{rows_svg}</g>')
    art = "\n".join(groups)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Spinning ASCII black hole next to information about Eudes Jr">
  <style>{FONT_CSS}
    text {{ font-family: {FAMILY}; white-space: pre; }}
    .i {{ font-size: {FS}px; }}
    .k {{ fill: {c['accent']}; }}
    .v {{ fill: {c['text']}; }}
    .d {{ fill: {c['dots']}; }}
    .f {{ font-size: {afs}px; fill: {c['text']}; opacity: 0; animation: fr {T}s step-end infinite; }}
    @keyframes fr {{ 0% {{ opacity: .9; }} {100 / N:.4f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
  </style>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="{c['box']}" stroke="{c['line']}"/>
{art}
{info}
</svg>
"""

# Nomes com hash do conteúdo: cada versão nova ganha um nome novo,
# então o cache do GitHub/navegador nunca mostra uma versão antiga.
import glob, hashlib, os, re
for f in glob.glob(f"{ROOT}/assets/*.svg"):
    os.remove(f)
readme = open(f"{ROOT}/README.md").read()
for name, c in THEMES.items():
    for kind, svg in (("header", header(c)), ("card", card(c))):
        h = hashlib.sha1(svg.encode()).hexdigest()[:8]
        fname = f"{kind}-{name}-{h}.svg"
        open(f"{ROOT}/assets/{fname}", "w").write(svg)
        readme, n = re.subn(rf'assets/{kind}-{name}(-[0-9a-f]{{8}})?\.svg', f"assets/{fname}", readme)
        assert n == 1, (kind, name, n)
open(f"{ROOT}/README.md", "w").write(readme)
print("ok")
