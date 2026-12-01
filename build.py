#!/usr/bin/env python3
"""Build the site into _site/ from content/*.yml, templates/ and photos/.

The owner edits content/ and photos/ through Pages CMS (see .pages.yml).
GitHub Actions runs this on every push to main and deploys _site/ to Pages.
"""
import datetime
import hashlib
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup, escape
from PIL import Image, ImageOps

from sep import sep

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "_site"
CACHE = ROOT / ".imgcache"
PAGES = ["index.html", "estimate.html", "storm-damage.html", "privacy.html", "404.html"]
SIZES = {"hero": "(min-width: 960px) 560px, 100vw",
         "card": "(min-width: 1100px) 340px, (min-width: 640px) 45vw, 100vw",
         "half": "(min-width: 960px) 520px, 100vw"}
MAX_W = 1600  # phone uploads are often 4000 px wide; nothing on the page needs more than this
STATES = {"KS": "Kansas"}
ARROW = Markup('<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true" focusable="false"><path d="M7 4l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
WARN = []


def load(name):
    return yaml.safe_load((ROOT / name).read_text(encoding="utf-8")) or {}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-") or "item"


def digits(phone):
    d = re.sub(r"\D", "", str(phone))
    if len(d) == 10:
        d = "1" + d
    if len(d) != 11:
        sys.exit(f"Phone number '{phone}' needs 10 digits, like (316) 555-0176")
    return d


# ---------- photos ----------
_done = {}


def photo_path(value):
    if not value:
        sys.exit("A photo field is empty. Every photo needs a picture.")
    p = (ROOT / str(value).lstrip("/")).resolve()
    if ROOT / "photos" not in p.parents or not p.is_file():
        sys.exit(f"Photo '{value}' was not found in the photos folder")
    return p


def variants(value):
    """Make AVIF and WebP sizes once per source file. Names carry a content hash so a swapped photo never shows a stale cached copy."""
    src = photo_path(value)
    if src in _done:
        return _done[src]
    digest = hashlib.sha256(src.read_bytes()).hexdigest()[:8]
    stem = f"{slug(src.stem)}-{digest}"
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    if im.width > MAX_W:
        im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
    w0, h0 = im.size
    ws = [640, 960, w0] if w0 >= 1280 else [480, 800, w0]
    ws = sorted({w for w in ws if w <= w0})
    CACHE.mkdir(exist_ok=True)
    (OUT / "img").mkdir(parents=True, exist_ok=True)
    for w in ws:
        r = im.resize((w, round(h0 * w / w0)), Image.LANCZOS) if w != w0 else im
        for ext, kw in (("avif", {"quality": 58, "speed": 4}), ("webp", {"quality": 80, "method": 6})):
            name = f"{stem}-{w}.{ext}"
            cached = CACHE / name
            if not cached.exists():
                r.save(cached, **kw)
            shutil.copy(cached, OUT / "img" / name)
    _done[src] = (stem, ws, (w0, h0))
    return _done[src]


def srcset(stem, ws, ext):
    return ", ".join(f"img/{stem}-{w}.{ext} {w}w" for w in ws)


def img(value, kind, alt):
    stem, ws, (w, h) = variants(value)
    if not alt:
        WARN.append(f"photo {value} has no description; screen readers will skip it")
    att = 'fetchpriority="high"' if kind == "hero" else 'loading="lazy" decoding="async"'
    mid = ws[min(1, len(ws) - 1)]
    a = escape(alt or "")
    return Markup(f'<picture><source type="image/avif" srcset="{srcset(stem, ws, "avif")}" sizes="{SIZES[kind]}">'
                  f'<source type="image/webp" srcset="{srcset(stem, ws, "webp")}" sizes="{SIZES[kind]}">'
                  f'<img src="img/{stem}-{mid}.webp" alt="{a}" width="{w}" height="{h}" {att}></picture>')


# ---------- text ----------
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def inline(s):
    """Escape owner text, then allow [link text](page.html) links."""
    out, last = [], 0
    for m in LINK.finditer(s):
        out.append(escape(s[last:m.start()]))
        url = m.group(2)
        if not re.match(r"^(https?:|mailto:|tel:|[\w./#-]+$)", url):
            url = "#"
        out.append(Markup('<a href="{}">{}</a>').format(url, m.group(1)))
        last = m.end()
    out.append(escape(s[last:]))
    return Markup("").join(out)


def para(s):
    parts = [p.strip() for p in re.split(r"\n\s*\n", str(s or "")) if p.strip()]
    return Markup("").join(Markup("<p>{}</p>").format(inline(" ".join(p.split()))) for p in parts)


def unquote(s):
    return str(s or "").strip().strip('"“”').strip()


# ---------- hours for search engines ----------
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def day_index(tok):
    t = tok.strip().lower()[:3]
    for i, d in enumerate(DAYS):
        if d.lower().startswith(t) and len(t) >= 2:
            return i
    return None


def parse_days(text):
    out = []
    for chunk in re.split(r"[,&/]|\band\b", text):
        ends = [x for x in re.split(r"\s*(?:–|—|-|to|through|thru)\s*", chunk.strip()) if x]
        idx = [day_index(x) for x in ends]
        if not idx or None in idx or len(idx) > 2:
            return None
        a, b = idx[0], idx[-1]
        out += [DAYS[i % 7] for i in range(a, (b if b >= a else b + 7) + 1)]
    return out


def parse_time(t):
    t = t.strip().lower().replace(".", "")
    if t == "noon":
        return "12:00"
    if t == "midnight":
        return "24:00"
    m = re.fullmatch(r"(\d{1,2})(?::(\d\d))?\s*(am|pm)", t)
    if not m:
        return None
    h = int(m.group(1)) % 12 + (12 if m.group(3) == "pm" else 0)
    return f"{h:02d}:{m.group(2) or '00'}"


def opening_hours(rows):
    specs = []
    for r in rows or []:
        days, time = str(r.get("days", "")), str(r.get("time", ""))
        if time.strip().lower() == "closed":
            continue
        d = parse_days(days)
        span = re.split(r"\s*(?:–|—|-|to)\s*", time.strip())
        oc = [parse_time(x) for x in span] if len(span) == 2 else [None]
        if not d or None in oc:
            WARN.append(f"hours row '{days}: {time}' kept on the page but left out of the Google data (format not recognised)")
            continue
        specs.append({"@type": "OpeningHoursSpecification", "dayOfWeek": d if len(d) > 1 else d[0], "opens": oc[0], "closes": oc[1]})
    return specs


def main():
    biz, home, site = load("content/business.yml"), load("content/home.yml"), load("site.yml")
    d = digits(biz["phone"])
    services = []
    for s in home["services"]["items"]:
        s = dict(s)
        s["id"] = s.get("anchor") or slug(s["title"])
        s["page"] = "storm-damage.html" if s["id"] == "storm" else ""
        services.append(s)
    hail = next((s for s in services if s["id"] == "storm"), services[0])
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    hp = home["hero"]
    hero_html = img(hp["photo"], "hero", hp.get("photo_description"))
    stem, ws, _ = variants(hp["photo"])
    a = biz["address"]
    ld = {"@context": "https://schema.org", "@type": "RoofingContractor", "name": biz["name"],
          "description": "Fictional roofing company used as a website demo." if site.get("demo") else home["search"]["description"],
          "url": site["url"], "telephone": f"+{d[0]}-{d[1:4]}-{d[4:7]}-{d[7:]}",
          "address": {"@type": "PostalAddress", "streetAddress": a["street"], "addressLocality": a["city"],
                      "addressRegion": a["state"], "postalCode": str(a["zip"]), "addressCountry": "US"},
          "openingHoursSpecification": opening_hours(biz.get("hours"))}
    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True, undefined=StrictUndefined)
    env.filters.update(para=para, unquote=unquote)
    ctx = dict(biz=biz, home=home, site=site, services=services, hail=hail, img=img, arrow=ARROW,
               tel=f"tel:+{d}", state_name=STATES.get(a["state"], a["state"]), year=datetime.date.today().year,
               hero=dict(html=hero_html, avif=srcset(stem, ws, "avif"), sizes=SIZES["hero"], og=f"img/{stem}-{ws[-1]}.webp"),
               ld_json=Markup(json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")))
    tmp = ROOT / ".tmp"
    tmp.mkdir(exist_ok=True)
    for page in PAGES:
        h = env.get_template(page).render(page=page, B="" if page == "index.html" else "./", **ctx)
        assert "{{" not in h and "{%" not in h, page
        (tmp / page).write_text(h, encoding="utf-8")
        subprocess.run(["npx", "--no-install", "html-minifier-terser", "--collapse-whitespace", "--conservative-collapse",
                        "--remove-comments", "--minify-css", "true", "--minify-js", "true",
                        "-o", str(OUT / page), str(tmp / page)], check=True, cwd=ROOT)
        (OUT / page).write_text(sep((OUT / page).read_text(encoding="utf-8")), encoding="utf-8")
    for f in (ROOT / "static").iterdir():
        shutil.copy(f, OUT / f.name)
    (OUT / ".nojekyll").write_text("")
    for w in WARN:
        print("warning:", w)
    print("built", len(PAGES), "pages,", len(list((OUT / "img").iterdir())), "images ->", OUT)


if __name__ == "__main__":
    main()
