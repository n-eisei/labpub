# deck/ (index.html + style.css + assets/) -> ../index.html single file (CDN reveal.js, inline CSS, base64 images)
import base64, io, re, pathlib
from PIL import Image

D = pathlib.Path(__file__).parent
CDN = "https://cdn.jsdelivr.net/npm/reveal.js@5.2.1/dist"
MAX = 1400  # px, long edge; slides are 1280x720


def data_uri(path):
    p = D / path
    if p.suffix in (".gif", ".svg"):  # keep animation as-is
        mime = "svg+xml" if p.suffix == ".svg" else "gif"
        return f"data:image/{mime};base64," + base64.b64encode(p.read_bytes()).decode()
    im = Image.open(p)
    im.thumbnail((MAX, MAX))
    buf = io.BytesIO()
    if im.mode in ("RGBA", "LA", "P") and "A" in im.convert("RGBA").getbands() and im.convert("RGBA").getextrema()[3][0] < 255:
        im.save(buf, "PNG", optimize=True); mime = "png"
    else:
        im.convert("RGB").save(buf, "JPEG", quality=82, optimize=True); mime = "jpeg"
    return f"data:image/{mime};base64," + base64.b64encode(buf.getvalue()).decode()


html = (D / "index.html").read_text(encoding="utf-8")
css = (D / "style.css").read_text(encoding="utf-8")
html = html.replace('<link rel="stylesheet" href="style.css">', f"<style>\n{css}</style>")
html = html.replace('href="lib/reveal/dist/', f'href="{CDN}/').replace('src="lib/reveal/dist/', f'src="{CDN}/')
cache = {}
html = re.sub(r'src="(assets/[^"]+)"', lambda m: 'src="%s"' % cache.setdefault(m[1], data_uri(m[1])), html)
assert "assets/" not in html and "lib/" not in html and "style.css" not in html
out = D.parent / "index.html"
out.write_text(html, encoding="utf-8")
print(out, f"{out.stat().st_size / 1e6:.1f} MB")
