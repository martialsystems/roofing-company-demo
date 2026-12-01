#!/usr/bin/env python3
"""Render OWNER_GUIDE.md to docs/owner-guide.pdf (HTML printed by headless Chrome).

Needs: pip install markdown, and google-chrome or chromium on PATH.
"""
import base64
import pathlib
import re
import shutil
import subprocess
import tempfile

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
md = (ROOT / "OWNER_GUIDE.md").read_text(encoding="utf-8")
title = re.match(r"# (.+)", md).group(1)
sub = re.search(r"^For the owner of (.+?) Last updated (\S+)\.$", md, re.M)
body = md.split("\n", 1)[1].replace(sub.group(0), "", 1)
html_body = markdown.markdown(body, extensions=["sane_lists"])
shot = base64.b64encode((ROOT / "docs/pagescms-sign-in.png").read_bytes()).decode()
fig = (f'<figure><img src="data:image/png;base64,{shot}" alt="Pages CMS sign-in screen with Sign in with GitHub, '
       f'Sign in with Google, and an email box with Continue with email"><figcaption>Figure 1. The sign-in screen at '
       f'app.pagescms.org.</figcaption></figure>')
html_body = html_body.replace("<h2>1. Sign in</h2>", "<h2>1. Sign in</h2>" + fig, 1)
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}: {sub.group(1)}</title>
<style>
@page {{ size: Letter; margin: 0.5in 0.7in; }}
body {{ font: 9.8pt/1.36 "DejaVu Serif", Georgia, serif; color: #111; }}
.tb {{ border-bottom: 1.5px solid #222; padding-bottom: 8px; margin-bottom: 12px; }}
h1 {{ font: 700 21pt/1.2 "DejaVu Sans", Arial, sans-serif; margin: 0 0 4px; }}
.meta {{ font: 9.5pt "DejaVu Sans", Arial, sans-serif; color: #444; }}
h2 {{ clear: none; font: 700 12pt "DejaVu Sans", Arial, sans-serif; margin: 11px 0 3px; break-after: avoid; }}
h2 + * {{ break-before: avoid; }}
p, li {{ margin: 3px 0; }} ol, ul {{ margin: 3px 0 6px; padding-left: 22px; }} li {{ break-inside: avoid; }}
code {{ font: 9.5pt "DejaVu Sans Mono", monospace; background: #f1f1f1; padding: 0 3px; }}
figure {{ float: right; width: 2.0in; margin: 0 0 6px 14px; text-align: center; break-inside: avoid; }}
figure img {{ width: 100%; border: 1px solid #bbb; }}
figcaption {{ font: 8.5pt "DejaVu Sans", Arial, sans-serif; color: #444; margin-top: 3px; }}
</style></head><body>
<div class="tb"><h1>{title}</h1><div class="meta">Project: {sub.group(1)} website · Date: {sub.group(2)} · Status: owner guide, draft for Sam's review · Martial Web Studios</div></div>
{html_body}
</body></html>"""
chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
with tempfile.TemporaryDirectory() as t:
    src = pathlib.Path(t) / "guide.html"
    src.write_text(page, encoding="utf-8")
    out = ROOT / "docs" / "owner-guide.pdf"
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", src.as_uri()], check=True, capture_output=True)
print("wrote", out)
