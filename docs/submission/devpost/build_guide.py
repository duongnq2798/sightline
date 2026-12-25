"""Build the judge guide PDF for Devpost from the repository's documents.

Usage: python docs/submission/devpost/build_guide.py <out folder>
Needs `pip install markdown playwright` with its Chromium, and `npm install` in web/ for the fonts.
"""
import base64
import html
import re
import sys
from pathlib import Path

import markdown

R = Path(__file__).resolve().parents[3]
S = Path(sys.argv[1]).resolve()
GH = "https://github.com/duongnq2798/sightline/blob/main/"
RAW = "https://raw.githubusercontent.com/duongnq2798/sightline/main/docs/diagrams/png/"
PARTS = [("The project", "docs/submission/devpost/story.md"), ("User guide", "docs/USER_GUIDE.md"), ("Architecture", "docs/ARCHITECTURE.md"),
         ("The statistics", "docs/judging/ANALYTICAL_METHODOLOGY.md"), ("The data", "docs/judging/DATA_METHODOLOGY.md"),
         ("Known limitations", "docs/judging/KNOWN_LIMITATIONS.md"), ("HTTP API", "docs/API.md")]
def img(name): return "data:image/svg+xml;base64," + base64.b64encode((R / "docs/diagrams" / (name + ".svg")).read_bytes()).decode()
seen = set()
def conv(path):
    p = R / path; t = p.read_text(encoding="utf-8")
    t = re.sub(r"^# .+\n", "", t, count=1)
    if path.endswith("story.md"): t = t.replace("🎬 ", "").replace("💻 ", "").replace("▶️ ", "").replace("📘 ", "").replace("🧭 ", "").replace("📐 ", "").replace("🤖 ", "")
    t = re.sub(r"!\[([^\]]*)\]\(" + re.escape(RAW) + r"([\w-]+)\.png\)", lambda m: f'<img src="diagrams/{m[2]}.svg" alt="{html.escape(m[1])}">', t)
    def im(m):
        n = m[1]
        if n in seen or n == "hero": return '<p class="ref">(Diagram shown earlier in this guide.)</p>' if n != "hero" else ""
        seen.add(n); return f'<img src="{img(n)}">'
    h = markdown.markdown(t, extensions=["tables", "fenced_code", "sane_lists"])
    h = re.sub(r'<img [^>]*?src="diagrams/([\w-]+)\.svg"[^>]*>', im, h)
    def ln(m):
        u = m[1]
        if re.match(r"https?:", u): return m[0]
        if u.startswith("#"): return "href=\"" + GH + path + u + '"'
        f, _, a = u.partition("#"); q = (p.parent / f).resolve().relative_to(R.resolve()).as_posix()
        return f'href="{GH}{q}{"#" + a if a else ""}"'
    return re.sub(r'href="([^"]+)"', ln, h)
CSS = """@page{size:A4;margin:17mm 16mm 18mm}*{box-sizing:border-box}body{font:10.3pt/1.5 'Inter Variable',Inter,'Segoe UI',sans-serif;color:#17171a;margin:0}
h1{font:600 25pt/1.1 'Barlow Condensed','Arial Narrow',sans-serif;margin:0 0 12pt;border-top:3px solid #17171a;padding-top:9pt}h2{font:600 16pt/1.2 'Barlow Condensed','Arial Narrow',sans-serif;margin:17pt 0 5pt;break-after:avoid}
h3{font-size:11.2pt;margin:12pt 0 3pt;break-after:avoid}p,ul,ol{margin:5pt 0}li{margin:2pt 0}img{width:100%;margin:7pt 0;break-inside:avoid;display:block}
table{border-collapse:collapse;width:100%;font-size:8.9pt;margin:7pt 0}td,th{border-bottom:1px solid #d5d5cf;padding:3.5pt 6pt 3.5pt 0;text-align:left;vertical-align:top}tr{break-inside:avoid}th{border-bottom:1.5px solid #17171a}
code{font:8.7pt 'JetBrains Mono',Consolas,monospace;background:#f1f1ec;padding:.5pt 2.5pt;border-radius:3px;overflow-wrap:anywhere}pre{background:#f1f1ec;padding:7pt 9pt;border-radius:6px;white-space:pre-wrap;break-inside:avoid}pre code{padding:0;background:none}
a{color:#12666e;text-decoration:none}section{break-before:page}.cover img{margin:0 0 14pt}p:has(+ p > img),p:has(+ p > strong){break-after:avoid}.ref{color:#6e6e76;font-size:9pt}ol.toc{columns:2;padding-left:16pt}"""
cover = f"""<div class="cover"><img src="{img('hero')}"><p><b>Judge guide.</b> Cloud9 × JetBrains Sky's The Limit Hackathon 2026, Category 1 (VALORANT). Everything needed to judge Sightline in one file; the same documents are in the repository.</p>
<h2>Links</h2><table><tr><td>Demo video (2:55)</td><td><a href="https://youtu.be/QQXRTPBlXHw">youtu.be/QQXRTPBlXHw</a></td></tr><tr><td>Source code (MIT)</td><td><a href="https://github.com/duongnq2798/sightline">github.com/duongnq2798/sightline</a></td></tr>
<tr><td>Install steps</td><td><a href="https://github.com/duongnq2798/sightline#run-it-locally">github.com/duongnq2798/sightline#run-it-locally</a></td></tr><tr><td>AI workflow story (bonus)</td><td><a href="{GH}AI_SHOWCASE.md">AI_SHOWCASE.md</a></td></tr>
<tr><td>JetBrains session log</td><td><a href="{GH}docs/JETBRAINS.md">docs/JETBRAINS.md</a></td></tr><tr><td>Devpost page</td><td><a href="https://devpost.com/software/sightline-qmj4f5">devpost.com/software/sightline-qmj4f5</a></td></tr></table>
<h2>Contents</h2><ol class="toc">{''.join(f'<li><a href="#p{i}">{t}</a></li>' for i,(t,_) in enumerate(PARTS,1))}</ol></div>"""
body = cover + "".join(f'<section id="p{i}"><h1>{i}. {t}</h1>{conv(p)}</section>' for i, (t, p) in enumerate(PARTS, 1))
F = R / "web/node_modules/"
ff = "".join(f"@font-face{{font-family:'{n}';src:url(data:font/woff2;base64,{base64.b64encode((F/p).read_bytes()).decode()});font-weight:{w}}}" for n,p,w in [
 ("Inter","@fontsource-variable/inter/files/inter-latin-wght-normal.woff2","100 900"),("Barlow Condensed","@fontsource/barlow-condensed/files/barlow-condensed-latin-600-normal.woff2","600"),("JetBrains Mono","@fontsource-variable/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2","100 800")])
(S/"guide.html").write_text(f"<!doctype html><html lang=en><meta charset=utf-8><title>Sightline: judge guide</title><style>{ff}{CSS}</style><body>{body}", encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); g = b.new_page(); g.goto((S/"guide.html").as_uri()); g.evaluate("document.fonts.ready")
    g.pdf(path=str(S/"Sightline-judge-guide.pdf"), prefer_css_page_size=True, print_background=True, display_header_footer=True, header_template="<span></span>",
          footer_template="<div style='font-size:7.5pt;width:100%;padding:0 16mm;color:#777;display:flex;justify-content:space-between'><span>Sightline judge guide</span><span class='pageNumber'></span></div>"); print("pdf ok", flush=True); b.close()
