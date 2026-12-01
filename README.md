# Thornbury Roofing Co.: website concept

A website concept for a small, family-owned residential roofer. It puts what homeowners look for first at the top: the phone number, a free-estimate button, and plain answers about storm damage and insurance claims.

Thornbury Roofing Co. and Holloway Bend, Kansas are fictional, used as a public portfolio piece. The address, phone numbers, reviews, prices and warranty terms are made up.

**Live demo:** https://martialsystems.github.io/roofing-company-demo/

## What's on the site

- Home: services (replacement, repairs, storm and hail damage, gutters, inspections), why this roofer, a five-step process, sample reviews, service area and FAQ
- Storm and hail damage page: a first-48-hours checklist, signs of hail damage, and how the roofer helps with an insurance claim without taking it over
- Free estimate page: a request form that checks its fields and confirms the request. In the demo it sends nothing.
- Sticky call and estimate bar on small screens, and a demo notice at the top of every page

## Photos

The photos were made with an AI image generator for this demo, checked one by one for artifacts, and show no real people, crew, house or company. They're served as AVIF and WebP at up to 2x the size they're shown.

## Editing without code

The business owner edits the text, hours, phone number, services, reviews, FAQ and photos in [Pages CMS](https://pagescms.org/) (free, open source, MIT), a form-based editor that saves straight to this repository. Owners are invited by email and need no GitHub account. Every save rebuilds and republishes the site through GitHub Actions in about a minute.

- Owner instructions: [OWNER_GUIDE.md](OWNER_GUIDE.md) ([PDF](docs/owner-guide.pdf))
- Setting it up for a new client: [docs/NEW_CLIENT_CHECKLIST.md](docs/NEW_CLIENT_CHECKLIST.md); designer overview: [SETUP_FOR_SAM.md](SETUP_FOR_SAM.md) ([PDF](docs/setup-guide-for-sam.pdf))

## Tech

- Content in `content/*.yml`, photos in `photos/`, templates in `templates/`; `python build.py` writes the static site to `_site/` (see `requirements.txt` and `package.json` for build tools)
- Static HTML with inline CSS and system fonts, no framework and no tracking
- WCAG AA contrast, a skip link, large tap targets, keyboard focus styles, and reduced motion when the visitor asks for it

## License

Copyright (c) 2026 Martial Systems LLC. All rights reserved. See [LICENSE](LICENSE). Concept by Martial Web Studios.
