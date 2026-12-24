"""Turn CHECKLIST.md into the PDF that goes out to people who comment SNAKE.
Usage: python3 make_checklist.py OUT.html   (then print it to PDF, A4, with a browser)"""
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
font = lambda w: "file://" + os.path.join(ROOT, "assets", "fonts", f"SchibstedGroteskwght{w}.ttf")
logo = open(os.path.join(ROOT, "..", "snaker", "public", "favicon.svg")).read()
body = []
for line in open(os.path.join(ROOT, "CHECKLIST.md")):
    line = line.strip()
    if m := re.match(r"(\d+)\. (.*)", line):
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(m[2], quote=False))
        body.append(f'<div class="i"><i>{m[1]}</i><p>{t}</p><u></u></div>')
    elif line.startswith("## "):
        body.append(("</section>" if body else "") + f"<section><h2>{html.escape(line[3:])}</h2>")
page = f"""<!doctype html><meta charset="utf-8"><title>Snaker: 20 brand checks</title><style>
@font-face{{font-family:S;font-weight:800;src:url({font(800)})}} @font-face{{font-family:S;font-weight:400;src:url({font(600)})}}
@page{{size:A4;margin:0}} *{{box-sizing:border-box;margin:0}} body{{font:400 10.6pt/1.36 S;color:#101216;background:#fff;-webkit-print-color-adjust:exact}}
header{{background:#101216;color:#F6EFDF;padding:13mm 16mm 11mm;display:flex;gap:9mm;align-items:center}} header svg{{width:27mm;height:27mm;flex:none;border-radius:6mm;outline:.5mm solid #52c98f}}
h1{{font:800 25pt/1.08 S;letter-spacing:-.01em}} header p{{color:#52c98f;margin-top:2.4mm;font-size:11pt}}
main{{padding:6mm 16mm 0}} section{{margin-bottom:4.6mm}} h2{{font:800 13.5pt/1.2 S;border-bottom:.5mm solid #52c98f;padding-bottom:1.2mm;margin-bottom:1.6mm}}
.i{{display:flex;gap:4mm;align-items:baseline;padding:.95mm 0;break-inside:avoid}} i{{font:800 10.6pt/1.36 S;width:7mm;flex:none;text-align:right;color:#1c7a52}} .i p{{flex:1}} b{{font-weight:800}}
u{{width:4.2mm;height:4.2mm;border:.4mm solid #101216;border-radius:1mm;flex:none;align-self:center}}
</style><header>{logo}<div><h1>20 checks so your brand<br>doesn’t look cheap</h1><p>Snaker, design and video</p></div></header><main>{"".join(body)}</section></main>"""
open(sys.argv[1], "w").write(page)
