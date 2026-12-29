"""Laver plakaterne (PDF) og 3D-blokkene (ZIP med STL) ud fra tallene i index.html.
Kør: python3 vaerktoej/lav-materialer.py   (fra repoets rod)
Kræver: node, google-chrome og pip install trimesh scipy manifold3d shapely fonttools brotli matplotlib mapbox_earcut
"""
import base64, html, io, json, os, re, subprocess, tempfile, zipfile
import trimesh
from fontTools.ttLib import TTFont
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity

SRC = open('index.html', encoding='utf-8').read()
UD = 'laerer'
os.makedirs(UD, exist_ok=True)

# ---- tallene hentes fra spillet
def block(start, end):
    i = SRC.index(start)
    return SRC[i:SRC.index(end, i) + len(end)]
js = '\n'.join([block('const ELEMENTS = {', '\n};'), block('const TYPES = {', '\n};'), block('const TYPE_ORDER', ';'),
                block('const FP_ELS', ';'), block('const FP_TEXT = {', '\n};'),
                'console.log(JSON.stringify({E:Object.fromEntries(FP_ELS.map(e=>[e,ELEMENTS[e].name])),T:TYPE_ORDER.map(t=>({id:t,name:TYPES[t].name,text:FP_TEXT[t],v:FP_ELS.map(e=>TYPES[t].comp[e]||0)}))}))'])
D = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)
ELS, TYPES = list(D['E']), D['T']
FACES = [f for f in re.findall(r'@font-face\s*\{.*?\}', SRC, re.S)]

# ---- plakater
def chart(v, big):
    W, H = 640, 400 if big else 250
    foot = 62 if big else 34
    base, gap = H - foot, 12
    bw = (W - gap * (len(v) - 1)) / len(v)
    s = f'<svg viewBox="0 0 {W} {H}"><line x1="0" x2="{W}" y1="{base}" y2="{base}" stroke="#8a8078" stroke-width="1.5"/>'
    for i, (e, x) in enumerate(zip(ELS, v)):
        h, X = max(3, x * (base - 6)), i * (bw + gap)
        s += f'<rect x="{X:.1f}" y="{base-h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="3" fill="#3b78b8"/>'
        s += f'<text x="{X+bw/2:.1f}" y="{base+27}" text-anchor="middle" class="sym">{e}</text>'
        if big: s += f'<text x="{X+bw/2:.1f}" y="{base+47}" text-anchor="middle" class="nm">{D["E"][e]}</text>'
    return s + '</svg>'
def head(t): return f'<header><b>ChemCam-missionen</b><span>{t}</span></header>'
pages = ''.join(f'''<section>{head('Profil af et kendt materiale')}<h1>{t['name']}</h1><div class="frame">{chart(t['v'], True)}</div>
<p class="txt">{html.escape(t['text'])}</p><footer>Søjlerne viser, hvor meget der er af hvert grundstof. Jo højere søjle, jo mere. Sammenlign med din måling i spillet.</footer></section>''' for t in TYPES)
pages += f'''<section>{head('Oversigt til læreren')}<h2>Alle seks profiler</h2><div class="grid">''' + ''.join(
    f'<div class="cell"><h3>{t["name"]}</h3>{chart(t["v"], False)}<p>{html.escape(t["text"])}</p></div>' for t in TYPES) + '''</div>
<div class="use"><h3>Sådan bruges de</h3><ol><li>Hæng de seks plakater op rundt i lokalet, eller stil 3D-blokkene frem.</li><li>Slå <b>Profiler i lokalet</b> til i spillet: Tryk på <b>?</b> og derefter på <b>Til læreren</b>.</li><li>Eleven måler en sten, finder den profil, der ligner mest, og skriver navnet i spillet.</li></ol></div></section>'''
doc = f'''<!doctype html><html lang="da"><meta charset="utf-8"><title>ChemCam: plakater</title><style>{''.join(FACES)}
@page{{size:A4;margin:0}}*{{box-sizing:border-box;-webkit-print-color-adjust:exact}}body{{margin:0;font:12pt/1.45 "Atkinson Hyperlegible";color:#1d1512}}
section{{width:210mm;height:296.5mm;padding:16mm;display:flex;flex-direction:column;break-after:page;overflow:hidden}}section:last-child{{break-after:auto}}
header{{display:flex;justify-content:space-between;align-items:end;border-bottom:.8mm solid #e3a634;padding-bottom:4mm}}header b{{font:400 17pt/1 "Saira Stencil One";color:#a06408}}header span{{font-size:11pt;color:#6b5a4e}}
h1{{font-size:70pt;line-height:1;margin:16mm 0 12mm}}h2{{font-size:30pt;margin:8mm 0 5mm;line-height:1.1}}h3{{font-size:15pt;margin:0 0 2mm;line-height:1.2}}
.frame{{border:.4mm solid #d9cfc6;border-radius:4mm;padding:9mm 8mm 5mm}}svg{{display:block;width:100%}}.sym{{font:600 22px "Martian Mono"}}.nm{{font:13px "Atkinson Hyperlegible";fill:#5c4d42}}
.txt{{font-size:23pt;line-height:1.3;font-weight:700;margin:12mm 0 0;padding:7mm 8mm;background:#fbf1e6;border-radius:4mm}}footer{{margin-top:auto;font-size:11pt;color:#5c4d42}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:4mm}}.cell,.use{{border:.4mm solid #d9cfc6;border-radius:3mm;padding:4mm 5mm}}.cell svg{{width:78%}}.cell p{{margin:1mm 0 0;font-size:10.5pt;line-height:1.3}}.use{{margin-top:4mm;background:#fbf1e6;border:0}}.use ol{{margin:0;padding-left:6mm}}</style>{pages}</html>'''
with tempfile.TemporaryDirectory() as tmp:
    open(f'{tmp}/p.html', 'w', encoding='utf-8').write(doc)
    subprocess.run(['google-chrome', '--headless', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer', '--virtual-time-budget=4000',
                    f'--print-to-pdf={os.path.abspath(UD)}/chemcam-plakater.pdf', f'file://{tmp}/p.html'], check=True, capture_output=True, timeout=90)

    # ---- 3D-blokke, mål i mm
    face = next(f for f in FACES if 'Atkinson' in f and re.search(r'font-weight:\s*700', f) and 'italic' not in f)
    font = TTFont(io.BytesIO(base64.b64decode(re.search(r'base64,([A-Za-z0-9+/=]+)', face)[1])))
    font.flavor = None
    font.save(f'{tmp}/b.ttf')
    FP = FontProperties(fname=f'{tmp}/b.ttf')
    def text(s, size, cx, cy, maxw=99):
        out = Polygon()
        for q in TextPath((0, 0), s, size=size, prop=FP).to_polygons():
            if len(q) > 3: out = out.symmetric_difference(Polygon(q).buffer(0))
        a, b, c, d = out.bounds
        if c - a > maxw: out = affinity.scale(out, maxw / (c - a), maxw / (c - a)); a, b, c, d = out.bounds
        return affinity.translate(out, cx - (a + c) / 2, cy - (0 + size * .7) / 2 if b < 0 else cy - (b + d) / 2)
    def solid(shape, z0, z1):
        ps = list(shape.geoms) if hasattr(shape, 'geoms') else [shape]
        ms = [trimesh.creation.extrude_polygon(p, z1 - z0) for p in ps if p.area > .02]
        for m in ms: m.apply_translation([0, 0, z0])
        return ms
    PITCH, BW, W, DEP, PL = 10.6, 8.4, 100, 36, 4
    files = {}
    for t in TYPES:
        parts = solid(box(3, 3, W - 3, DEP - 3).buffer(3), 0, PL)
        for i, (e, v) in enumerate(zip(ELS, t['v'])):
            cx = W / 2 + (i - (len(ELS) - 1) / 2) * PITCH
            parts += solid(box(cx - BW / 2, 23.5, cx + BW / 2, 33.5), PL - .5, PL + max(.8, 36 * v))
            parts += solid(text(e, 6.2, cx, 18.6), PL - .5, PL + 1.2)
        parts += solid(text(t['name'], 10.5, W / 2, 8, 90), PL - .5, PL + 1.2)
        m = trimesh.boolean.union(parts, engine='manifold')
        assert m.is_watertight and m.body_count == 1, t['name']
        files[f"{t['name'].lower()}.stl"] = m.export(file_type='stl')
        print(t['name'], m.extents.round(1), round(m.volume / 1000, 1), 'cm3')
    files['LAES-MIG.txt'] = ('ChemCam: 3D-blokke\r\n\r\nSeks blokke, en for hvert materiale. Mål i mm: 100 x 36, højst 40 høj.\r\n'
        'Print dem fladt på pladen uden support.\r\nTip: Skift farve ved 4 mm, så søjler og tekst får en anden farve end pladen.\r\n').encode('utf-8-sig')
    with zipfile.ZipFile(f'{UD}/chemcam-3d-blokke.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for n, b in files.items(): z.writestr(n, b)
