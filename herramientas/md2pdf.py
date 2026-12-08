#!/usr/bin/env python3
"""Convierte las guias .md a PDF.

Basado en md2pdf.py (markdown -> HTML con CSS de impresion -> WeasyPrint), con:
  - formulas LaTeX ($...$ en linea y $$...$$ en bloque) renderizadas a SVG con ziamath
  - portada/encabezado del proyecto, numeracion de paginas y enlaces .md -> .pdf

Uso (sin instalar nada a mano, con uv):
  uv run --no-project --with markdown --with weasyprint --with ziamath \
      python herramientas/md2pdf.py <carpeta_md> <carpeta_pdf> [archivo1.md archivo2.md ...]
"""
import base64
import datetime
import html
import pathlib
import re
import sys

import markdown
import ziamath as zm
from weasyprint import HTML

PROYECTO = "PCB de potencia de 4 capas · Inversor en puente H"
REVISION = "Electrónica de Potencia · Universidad de Antioquia"

CSS = """
@page {
  size: A4; margin: 20mm 17mm 20mm 17mm;
  @top-left   { font-family: "DejaVu Sans", sans-serif; content: "%(proy)s"; font-size: 7.5pt; color: #7a8696; }
  @top-right  { font-family: "DejaVu Sans", sans-serif; content: "%(rev)s";  font-size: 7.5pt; color: #7a8696; }
  @bottom-right { font-family: "DejaVu Sans", sans-serif; content: "Página " counter(page) " de " counter(pages);
                  font-size: 7.5pt; color: #7a8696; }
  @bottom-left  { font-family: "DejaVu Sans", sans-serif; content: "%(fecha)s"; font-size: 7.5pt; color: #7a8696; }
}
* { box-sizing: border-box; }
body { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
       font-size: 10pt; line-height: 1.55; color: #16191d; margin: 0; }
.banda { background: #0f2a4a; color: #fff; padding: 9pt 12pt 8pt; margin: 0 0 14pt;
         border-radius: 3pt; }
.banda .p { font-size: 8pt; letter-spacing: .4pt; text-transform: uppercase; opacity: .8; }
.banda .r { font-size: 8pt; opacity: .8; margin-top: 2pt; }
h1 { font-size: 20pt; line-height: 1.2; margin: 0 0 10pt; color: #0f2a4a;
     border-bottom: 2.5pt solid #e0a526; padding-bottom: 6pt; }
h2 { font-size: 13.5pt; margin: 20pt 0 6pt; color: #0f2a4a;
     border-bottom: 0.6pt solid #c9d1da; padding-bottom: 3pt; page-break-after: avoid; }
h3 { font-size: 11pt; margin: 14pt 0 4pt; color: #24303f; page-break-after: avoid; }
h4 { font-size: 10pt; margin: 11pt 0 3pt; color: #3b4757; page-break-after: avoid; }
p, li { orphans: 3; widows: 3; }
ul, ol { padding-left: 18pt; }
li { margin: 2pt 0; }
a { color: #14508c; text-decoration: none; }
strong { color: #0b1f36; }
th strong { color: #fff; }
img.fig { display: block; margin: 10pt auto 2pt; max-width: 92%%; max-height: 125mm; }
p.cap { text-align: center; font-size: 8.5pt; color: #5b6676; margin: 0 0 12pt; }
p.cap em { font-style: italic; }
code { font-family: "DejaVu Sans Mono", "Liberation Mono", monospace;
       font-size: 8.6pt; background: #f0f2f5; padding: 1pt 3pt; border-radius: 2pt; }
pre { background: #f6f8fa; border: 0.6pt solid #d6dde5; border-left: 2.5pt solid #4b6584;
      border-radius: 3pt; padding: 7pt 9pt; page-break-inside: avoid;
      white-space: pre; font-size: 8pt; line-height: 1.25; }
pre code { background: none; padding: 0; font-size: 8pt; }
table { border-collapse: collapse; width: 100%%; margin: 8pt 0 10pt; font-size: 8.8pt;
        page-break-inside: avoid; }
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th { background: #0f2a4a; color: #fff; text-align: left; padding: 4pt 6pt; font-weight: 600; }
td { border: 0.5pt solid #d6dde5; padding: 4pt 6pt; vertical-align: middle; }
tr:nth-child(even) td { background: #f5f8fb; }
blockquote { margin: 8pt 0; padding: 5pt 10pt; border-left: 2.5pt solid #e0a526;
             background: #fdf8ec; }
blockquote p { margin: 2pt 0; }
hr { border: none; border-top: 0.6pt solid #d6dde5; margin: 14pt 0; }
/* formulas */
.eq { text-align: center; margin: 9pt 0 11pt; padding: 7pt 6pt; background: #f7f9fc;
      border: 0.5pt solid #e1e7ef; border-radius: 3pt; page-break-inside: avoid; }
.eq img { max-width: 100%%; }
img.im { vertical-align: baseline; }
"""

TPL = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>{title}</title><style>{css}</style></head><body>
<div class="banda"><div class="p">{proy}</div><div class="r">{rev}</div></div>
{body}
</body></html>"""

INLINE_PX = 14.0   # ~10.5 pt, igual al texto
BLOCK_PX = 16.5


def latex_img(tex: str, block: bool) -> str:
    tex = tex.strip()
    try:
        m = zm.Latex(tex, size=BLOCK_PX if block else INLINE_PX, inline=not block)
        svg = m.svg()
    except Exception as e:  # que una formula mala no tumbe el documento
        print(f"  ! formula no renderizada: {tex[:60]} ({e})", file=sys.stderr)
        return f"<code>{html.escape(tex)}</code>"
    w = float(re.search(r'width="([\d.]+)"', svg).group(1))
    h = float(re.search(r'height="([\d.]+)"', svg).group(1))
    vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
    depth = vb[1] + vb[3]          # parte bajo la linea base
    uri = "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
    if block:
        return f'<div class="eq"><img src="{uri}" style="width:{w:.2f}px;height:{h:.2f}px"></div>'
    return (f'<img class="im" src="{uri}" '
            f'style="width:{w:.2f}px;height:{h:.2f}px;vertical-align:{-depth:.2f}px">')


def protect_math(text: str):
    """Saca las formulas antes de markdown (para que no toque _ ni \\) y deja marcadores."""
    store = []

    def keep(s):
        store.append(s)
        return f"ZQMATH{len(store) - 1}QZ"

    # no tocar bloques de codigo
    parts = re.split(r"(```.*?```)", text, flags=re.S)
    out = []
    for i, part in enumerate(parts):
        if i % 2:
            out.append(part)
            continue
        part = re.sub(r"\$\$(.+?)\$\$",
                      lambda m: "\n\n" + keep(latex_img(m.group(1), True)) + "\n\n", part, flags=re.S)
        part = re.sub(r"(?<![\\$\w])\$(?!\s)([^$\n]+?)(?<!\s)\$(?![\w$])",
                      lambda m: keep(latex_img(m.group(1), False)), part)
        out.append(part)
    return "".join(out), store


def enlaces_relativos(document, pdf):
    """Deja los enlaces entre guias como nombre de archivo, sin la ruta local del computador."""
    for obj in pdf.objects:
        accion = getattr(obj, "get", lambda *_: None)("A")
        uri = getattr(accion, "get", lambda *_: None)("URI")
        texto = getattr(uri, "string", "")
        if texto.startswith("file://"):
            uri.string = texto.rsplit("/", 1)[-1]


def convert(md_path: pathlib.Path, out_dir: pathlib.Path) -> pathlib.Path:
    text = md_path.read_text(encoding="utf-8")
    title = next((ln.lstrip("# ").strip() for ln in text.splitlines() if ln.startswith("# ")),
                 md_path.stem)
    text, store = protect_math(text)
    # Python-Markdown exige 4 espacios en sublistas (GitHub acepta 2-3)
    text = re.sub(r"(?m)^ {2,3}(?=(?:[-*+]|\d+\.) )", "    ", text)
    body = markdown.markdown(text, extensions=["extra", "tables", "fenced_code", "sane_lists"])
    body = re.sub(r"ZQMATH(\d+)QZ", lambda m: store[int(m.group(1))], body)
    body = re.sub(r"<p>\s*(<div class=\"eq\">.*?</div>)\s*</p>", r"\1", body, flags=re.S)
    body = re.sub(r'href="([^"#:]+)\.md(#[^"]*)?"', r'href="\1.pdf\2"', body)   # enlaces entre docs
    body = re.sub(r"\[ \] ", "☐ ", body)                                        # listas de chequeo
    body = body.replace('href="None"', "")
    body = re.sub(r'<img alt="([^"]*)" src="([^"]+\.(?:svg|png))"', r'<img class="fig" alt="\1" src="\2"', body)
    body = body.replace("<p><em>Figura", '<p class="cap"><em>Figura')
    fecha = datetime.date.today().isoformat()
    css = CSS % {"proy": PROYECTO.replace('"', "'"), "rev": REVISION, "fecha": fecha}
    page = TPL.format(title=html.escape(title), css=css, body=body,
                      proy=html.escape(PROYECTO), rev=html.escape(REVISION + " · " + fecha))
    pdf = out_dir / (md_path.stem + ".pdf")
    HTML(string=page, base_url=str(md_path.parent)).write_pdf(pdf, finisher=enlaces_relativos)
    return pdf


def main() -> int:
    src = pathlib.Path(sys.argv[1]).resolve()
    out = pathlib.Path(sys.argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    mds = [src / n for n in sys.argv[3:]] if len(sys.argv) > 3 else sorted(src.glob("*.md"))
    if not mds:
        print(f"no hay .md en {src}")
        return 1
    for md in mds:
        pdf = convert(md, out)
        print(f"{md.name} -> {pdf.name} ({pdf.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
