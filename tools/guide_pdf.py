#!/usr/bin/env python3
"""Render the two guides to PDF (styled HTML printed by headless Chrome).

  OWNER_GUIDE.md   -> docs/owner-guide.pdf          (client-facing, sendable)
  SETUP_FOR_SAM.md -> docs/setup-guide-for-sam.pdf  (internal)

The HTML used for each PDF is kept next to it in .tmp/ for the layout check:
  python /workspace/site-qa/tools/pdf_layout_check.py docs/owner-guide.pdf=.tmp/owner-guide.html
Needs: pip install markdown, and google-chrome or chromium on PATH.
"""
import base64
import pathlib
import re
import shutil
import subprocess

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
GUIDES = [
    ("OWNER_GUIDE.md", "owner-guide", "Website editing guide", "for website owners", True),
    ("SETUP_FOR_SAM.md", "setup-guide-for-sam", "Martial Web Studios, internal", "internal only, do not send to clients", False),
]
CSS = """
@page { size: Letter; margin: 0.5in 0.7in; }
body { font: 9.8pt/1.36 "DejaVu Serif", Georgia, serif; color: #111; }
.tb { border-bottom: 1.5px solid #222; padding-bottom: 8px; margin-bottom: 12px; }
h1 { font: 700 21pt/1.2 "DejaVu Sans", Arial, sans-serif; margin: 0 0 4px; }
.meta { font: 9.5pt "DejaVu Sans", Arial, sans-serif; color: #444; }
h2 { font: 700 12pt "DejaVu Sans", Arial, sans-serif; margin: 11px 0 3px; break-after: avoid; }
h2 + * { break-before: avoid; }
p, li { margin: 3px 0; } ol, ul { margin: 3px 0 6px; padding-left: 22px; } li { break-inside: avoid; }
code { font: 9pt "DejaVu Sans Mono", monospace; background: #f1f1f1; padding: 0 3px; }
table { border-collapse: collapse; width: 100%; margin: 4px 0 6px; break-inside: avoid; font-size: 9.3pt; }
th, td { border: 1px solid #bbb; padding: 3px 6px; text-align: left; vertical-align: top; }
th { background: #eee; font-family: "DejaVu Sans", Arial, sans-serif; }
figure { float: right; width: 2.0in; margin: 0 0 6px 14px; text-align: center; break-inside: avoid; }
figure img { width: 100%; border: 1px solid #bbb; }
figcaption { font: 8.5pt "DejaVu Sans", Arial, sans-serif; color: #444; margin-top: 3px; }
"""


def render(md_name, out_stem, project, status, figure):
    md = (ROOT / md_name).read_text(encoding="utf-8")
    title = re.match(r"# (.+)", md).group(1)
    date = re.search(r"^Last updated (\S+)\.$", md, re.M)
    body = md.split("\n", 1)[1].replace(date.group(0), "", 1)
    html_body = markdown.markdown(body, extensions=["sane_lists", "tables"])
    if figure:
        shot = base64.b64encode((ROOT / "docs/pagescms-sign-in.png").read_bytes()).decode()
        fig = (f'<figure><img src="data:image/png;base64,{shot}" alt="Pages CMS sign-in screen with Sign in with GitHub, '
               f'Sign in with Google, and an email box with Continue with email"><figcaption>Figure 1. The sign-in screen at '
               f'app.pagescms.org.</figcaption></figure>')
        html_body = html_body.replace("<h2>1. Sign in</h2>", "<h2>1. Sign in</h2>" + fig, 1)
    page = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>'
            f'<div class="tb"><h1>{title}</h1><div class="meta">{project} · Date: {date.group(1)} · Status: {status}</div></div>'
            f'{html_body}</body></html>')
    tmp = ROOT / ".tmp"
    tmp.mkdir(exist_ok=True)
    src = tmp / f"{out_stem}.html"
    src.write_text(page, encoding="utf-8")
    out = ROOT / "docs" / f"{out_stem}.pdf"
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", src.as_uri()], check=True, capture_output=True)
    print("wrote", out)


if __name__ == "__main__":
    for g in GUIDES:
        render(*g)
