# New client setup: Pages CMS editor

For Martial Web Studios. Updated 2026-11-30. This repository is the template: copy its layout for each client site.

## How it fits together

- `content/*.yml`: everything the owner can change (business info, hours, home page text, reviews, FAQ). `site.yml` holds designer-only settings (site URL, demo notice) and is not in the editor.
- `photos/`: original photos. The owner uploads here through the editor.
- `templates/`: the HTML and CSS. Owners never see these.
- `build.py`: reads the content, makes AVIF and WebP sizes of each photo (hashed names, so a swapped photo never shows a cached old one) and writes `_site/`.
- `.pages.yml`: the editor's forms, plain-English labels and help text. Validated against Pages CMS's own schema.
- `.github/workflows/deploy.yml`: every push to `main`, including each editor save, runs the tests, builds and deploys to GitHub Pages.

## Checklist for each new client

1. Create the client repository from this one (or copy these files into it). Put the client's copy in `content/`, their photos in `photos/`, and set `url` and `demo: false` in `site.yml`.
2. In the repository's **Settings, Pages**, set **Source** to **GitHub Actions**.
3. Push to `main` and check that the **Build and publish site** action goes green and the site loads.
4. Sign in at app.pagescms.org with GitHub (the martialsystems account). The first time only, install the **Pages CMS** GitHub App and allow it on the client's repository: **Only select repositories** keeps it off everything else. For later clients, add the repository to the existing installation.
5. Open the project and check that **Business info** and **Home page** show the current values. Make one small test edit, save, and confirm the action runs and the live site changes. Change it back.
6. Go to **Collaborators**, then **Invite collaborator**, and enter the owner's email. Invite a second address of your own first to see exactly what they see.
7. Send the owner `docs/owner-guide.pdf`. It is generic, so it works for any client as is. Your own overview is `docs/setup-guide-for-sam.pdf` (internal, never send).

## Costs and limits

- Pages CMS hosted app: free (MIT-licensed, open source). Editing, photo uploads and email collaborators are in the free plan; Pro (US$29 per month per site) only adds roles, cloud storage and a bigger API quota, none of which this setup uses.
- GitHub Pages and GitHub Actions: free for public repositories. A build takes about a minute.
- If the hosted app ever goes away, Pages CMS can be self-hosted on Cloudflare Workers with the same `.pages.yml`, and the content stays in the repository either way.

## When an owner reports a problem

- Look at the repository's **Actions** tab. A red build prints a plain message for owner mistakes (missing photo, phone number without 10 digits).
- Every save is a commit called "Website edit: ... (via Pages CMS)". Revert it on GitHub to undo.
