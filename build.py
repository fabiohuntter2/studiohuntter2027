"""
Build da landing page Studio Fabio Huntter.

- Converte as fotos originais de assets/src/ em AVIF + WebP responsivos (assets/img/).
- Gera index.html a partir de src/index.template.html, trocando os tokens
  {{IMG nome sizes="..." class="..." eager}} por <picture> otimizados, com
  width/height explícitos (evita layout shift) e lazy loading abaixo da dobra.
- Gera os favicons PNG a partir do desenho do símbolo.

Uso:  python build.py
"""
from __future__ import annotations

import re
import shlex
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).parent
SRC = ROOT / "assets" / "src"
OUT = ROOT / "assets" / "img"
BRAND = ROOT / "assets" / "brand"
TEMPLATE = ROOT / "src" / "index.template.html"
TARGET = ROOT / "index.html"

WIDTHS = [480, 800, 1200, 1600]

# nome -> (proporção para placeholder, texto alternativo)
IMAGES: dict[str, tuple[str, str]] = {
    "fabio-hero": ("3/4", "Fabio Huntter de braços cruzados no Studio de Gravação, com mesa de som e iluminação azul e violeta"),
    "fabio-mixing": ("3/2", "Fabio Huntter trabalhando na mixagem de uma música diante da mesa de produção musical"),
    "fabio-coaching": ("3/2", "Fabio Huntter orientando um artista durante uma sessão de gravação"),
    "fabio-standing": ("3/4", "Fabio Huntter em pé dentro do estúdio, com equipamentos de áudio ao fundo"),
    "fabio-side": ("3/2", "Fabio Huntter, de perfil, acompanhando uma sessão de gravação pelo monitor de áudio"),
    "fabio-institutional": ("3/4", "Retrato institucional de Fabio Huntter em meio corpo, com iluminação azul e roxa"),
    "studio-control-room": ("16/9", "Sala de controle do estúdio com mesa de mixagem, monitores de referência e iluminação neon"),
    "studio-wide": ("16/9", "Visão ampla da estrutura do estúdio, com sala técnica e cabine de gravação"),
    "mic-booth": ("3/4", "Microfone condensador profissional com pop filter dentro da cabine acústica"),
    "equipment-closeup": ("1/1", "Close-up de faders, botões e medidores de equipamentos de produção musical"),
    "acoustic-room": ("3/4", "Sala de gravação com tratamento acústico completo, pedestal de microfone e fones"),
    "artist-recording-headphones": ("3/4", "Artista gravando a voz com fones de ouvido diante de um microfone condensador"),
    "artist-singing-mic": ("3/4", "Cantor interpretando uma música diante do microfone do estúdio"),
    "artist-listening": ("3/2", "Artista ouvindo o resultado final da produção com fones de estúdio"),
    "composer-guitar": ("3/4", "Compositor gravando violão no estúdio com microfone posicionado"),
    "musician-keys": ("3/2", "Músico tocando teclado sintetizador durante uma sessão no estúdio"),
}


def find_source(name: str) -> Path | None:
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        p = SRC / f"{name}{ext}"
        if p.exists():
            return p
    return None


def process_images() -> dict[str, dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, dict] = {}
    for name in IMAGES:
        src = find_source(name)
        if not src:
            print(f"  [faltando] {name}")
            continue
        im = Image.open(src).convert("RGB")
        w0, h0 = im.size
        widths = sorted({w for w in WIDTHS if w < w0} | {w0})
        widths = [w for w in widths if w >= 480 or w == w0]
        for w in widths:
            h = round(h0 * w / w0)
            avif, webp = OUT / f"{name}-{w}.avif", OUT / f"{name}-{w}.webp"
            if avif.exists() and webp.exists() and avif.stat().st_mtime > src.stat().st_mtime:
                continue
            r = im.resize((w, h), Image.LANCZOS) if w != w0 else im
            r.save(webp, "WEBP", quality=76, method=6)
            r.save(avif, "AVIF", quality=52, speed=4)
        manifest[name] = {"w": w0, "h": h0, "widths": widths}
        print(f"  [ok] {name} {w0}x{h0} -> {widths}")
    return manifest


def picture(name: str, attrs: dict, manifest: dict) -> str:
    ratio, alt = IMAGES[name]
    cls = attrs.get("class", "")
    sizes = attrs.get("sizes", "100vw")
    eager = "eager" in attrs
    if name not in manifest:
        return (f'<div class="img-ph {cls}" role="img" aria-label="{alt}" style="aspect-ratio:{ratio}">'
                f'<span class="img-ph__wave" aria-hidden="true"></span></div>')
    m = manifest[name]
    srcset = lambda ext: ", ".join(f"assets/img/{name}-{w}.{ext} {w}w" for w in m["widths"])
    fallback = m["widths"][min(1, len(m["widths"]) - 1)]
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return (
        f'<picture class="{cls}">'
        f'<source type="image/avif" srcset="{srcset("avif")}" sizes="{sizes}">'
        f'<source type="image/webp" srcset="{srcset("webp")}" sizes="{sizes}">'
        f'<img src="assets/img/{name}-{fallback}.webp" width="{m["w"]}" height="{m["h"]}" '
        f'alt="{alt}" {load} decoding="async">'
        f"</picture>"
    )


def preload(name: str, attrs: dict, manifest: dict) -> str:
    if name not in manifest:
        return ""
    m = manifest[name]
    srcset = ", ".join(f"assets/img/{name}-{w}.avif {w}w" for w in m["widths"])
    return (f'<link rel="preload" as="image" type="image/avif" imagesrcset="{srcset}" '
            f'imagesizes="{attrs.get("sizes", "100vw")}" fetchpriority="high">')


def parse_attrs(raw: str) -> dict:
    out: dict = {}
    for tok in shlex.split(raw):
        if "=" in tok:
            k, v = tok.split("=", 1)
            out[k] = v
        else:
            out[tok] = True
    return out


def render_html(manifest: dict) -> None:
    html = TEMPLATE.read_text(encoding="utf-8")

    def repl(mt: re.Match) -> str:
        kind, name, raw = mt.group(1), mt.group(2), mt.group(3) or ""
        attrs = parse_attrs(raw)
        return picture(name, attrs, manifest) if kind == "IMG" else preload(name, attrs, manifest)

    html = re.sub(r"\{\{(IMG|PRELOAD) ([\w-]+)(.*?)\}\}", repl, html, flags=re.S)
    TARGET.write_text(html, encoding="utf-8")
    print(f"  index.html gerado ({len(html)//1024} KB)")


# ---------- favicon (mesmo desenho do logo-symbol.svg) ----------
def _grad(size: int, stops: list[tuple[float, tuple[int, int, int]]]) -> Image.Image:
    g = Image.new("RGB", (size, size))
    px = g.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * (size - 1))
            for i in range(len(stops) - 1):
                (t0, c0), (t1, c1) = stops[i], stops[i + 1]
                if t0 <= t <= t1:
                    k = (t - t0) / (t1 - t0)
                    px[x, y] = tuple(round(c0[j] + (c1[j] - c0[j]) * k) for j in range(3))
                    break
    return g


def make_favicons() -> None:
    S = 512
    s = S / 64
    P = lambda pts: [(x * s, y * s) for x, y in pts]
    bg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=112, fill=(8, 10, 18, 255))

    mask = Image.new("L", (S, S), 0)
    m = ImageDraw.Draw(mask)
    hexa = P([(32, 4.5), (55.8, 18.25), (55.8, 45.75), (32, 59.5), (8.2, 45.75), (8.2, 18.25), (32, 4.5)])
    m.polygon(hexa[:-1], outline=255, width=int(3.2 * s))
    lines = [
        [(18, 20), (18, 44)], [(18, 20), (29, 20)],
        [(18, 32), (22.5, 32), (24.9, 27.5), (27.7, 36.5), (30.5, 23.5), (33.3, 38.5), (35.9, 29), (39, 32), (47.5, 32)],
        [(39, 20), (39, 44)], [(47.5, 20), (47.5, 44)],
    ]
    w = int(3.6 * s)
    for ln in lines:
        pts = P(ln)
        m.line(pts, fill=255, width=w, joint="curve")
        for x, y in (pts[0], pts[-1]):
            m.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)

    grad = _grad(S, [(0, (53, 217, 255)), (0.45, (22, 139, 255)), (1, (180, 92, 255))]).convert("RGBA")
    glow = Image.new("RGBA", (S, S), (22, 139, 255, 0))
    glow.putalpha(mask.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.55)))
    bg = Image.alpha_composite(bg, glow)
    bg.paste(grad, (0, 0), mask)

    for size, fname in ((32, "favicon-32.png"), (180, "apple-touch-icon.png"), (192, "icon-192.png"), (512, "icon-512.png")):
        bg.resize((size, size), Image.LANCZOS).save(BRAND / fname, optimize=True)
    print("  favicons gerados")


def make_og() -> None:
    """Imagem de compartilhamento 1200x630 (Open Graph)."""
    src = find_source("fabio-hero")
    if not src:
        return
    from PIL import ImageFont
    W, H = 1200, 630
    og = Image.new("RGB", (W, H), (8, 10, 18))
    glow = Image.new("RGB", (W, H), (8, 10, 18))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([620, -120, 1300, 700], fill=(22, 80, 200))
    gd.ellipse([860, 260, 1360, 760], fill=(110, 60, 220))
    og = Image.blend(og, glow.filter(ImageFilter.GaussianBlur(120)), 0.6)
    ph = Image.open(src).convert("RGB")
    ph = ph.resize((470, round(ph.height * 470 / ph.width)), Image.LANCZOS)
    mask = Image.new("L", ph.size, 0)
    mp = mask.load()
    for x in range(ph.width):
        for y in range(ph.height):
            a = min(1, x / 110, (ph.width - x) / 60, (ph.height + 200 - y) / 260)
            mp[x, y] = int(255 * max(0, a))
    og.paste(ph, (W - ph.width - 10, 0), mask)
    d = ImageDraw.Draw(og)

    def font(path: str, size: int, wght: int = 700):
        try:
            f = ImageFont.truetype(path, size)
            try:
                f.set_variation_by_axes([wght])
            except Exception:
                pass
            return f
        except OSError:
            return ImageFont.truetype("arialbd.ttf", size)

    fh = str(ROOT / "assets" / "fonts" / "space-grotesk-latin.woff2")
    fb = str(ROOT / "assets" / "fonts" / "manrope-latin.woff2")
    d.text((70, 90), "PRODUÇÃO MUSICAL · SÃO LUÍS - MA", font=font(fb, 22), fill=(53, 217, 255))
    big = font(fh, 64)
    for i, line in enumerate(["SUA MÚSICA", "MERECE SER OUVIDA", "COM QUALIDADE", "PROFISSIONAL."]):
        d.text((68, 140 + i * 70), line, font=big, fill=(255, 255, 255) if i < 2 else (120, 190, 255))
    d.text((70, 455), "Studio de Gravação Fabio Huntter", font=font(fh, 30), fill=(255, 255, 255))
    d.text((70, 500), "Captação · Gravação · Mixagem · Masterização", font=font(fb, 22), fill=(200, 206, 218))
    d.rounded_rectangle([70, 548, 300, 552], radius=2, fill=(22, 139, 255))
    og.save(BRAND / "og-image.jpg", quality=86, optimize=True, progressive=True)
    print("  og-image gerada")


if __name__ == "__main__":
    print("Imagens:")
    man = process_images()
    print("HTML:")
    render_html(man)
    make_favicons()
    make_og()
