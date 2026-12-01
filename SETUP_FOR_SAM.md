# Pages CMS setup guide

Last updated 2026-11-30.

How the owner editor fits Martial Web Studios, using the Thornbury Roofing Co. demo (`martialsystems/roofing-company-demo`) as the working example. This one is for you, not for clients; send clients `docs/owner-guide.pdf` instead.

## 1. Summary

- Each client site lives in your GitHub account (martialsystems). You connect Pages CMS to each repository once.
- Clients get an email invitation and sign in with an emailed code or Google. They don't need a GitHub account.
- Every client save is a commit to your repository, and the site rebuilds and publishes itself in about a minute.
- Cost: $0. The free Pages CMS plan covers everything this setup uses.

## 2. How it fits the business

**Monthly maintenance plan.** You keep ownership of the repository, the hosting and the history; the client only gets the editor. If they stop paying, you remove them from Collaborators and the site is still yours to keep up or take down.

**Handing a site over completely.** Transfer the repository to the client's own GitHub account (on GitHub: the repository's Settings, General, Danger Zone, Transfer). They would need a GitHub account then, and they connect Pages CMS to it themselves, as in step 1 of the activation below. Their existing content and photos come along unchanged.

**Hosting.** Either works, and the editor behaves the same on both, because it only writes to the repository:

- GitHub Pages: what the demo uses now. `.github/workflows/deploy.yml` builds and publishes on every push to `main`. GitHub Pages and Actions are free for public repositories.
- Cloudflare Pages: connect it to the same repository with build command `pip install -r requirements.txt && npm ci && python build.py` and output folder `_site`. Then the GitHub workflow isn't needed.

## 3. Turn it on for the roofing demo (2 steps)

1. Sign in at app.pagescms.org with the martialsystems GitHub account. Install the Pages CMS GitHub App on that account and choose **Only select repositories**, then `roofing-company-demo`. For later clients, add each repository to the same installation.
2. Open the project, go to **Collaborators**, then **Invite collaborator**, and enter an email. Invite a second address of your own first so you see exactly what a client sees.

## 4. New client checklist (summary)

Full version: `docs/NEW_CLIENT_CHECKLIST.md`.

1. Copy this repository's layout into a new repo: the client's text in `content/`, their photos in `photos/`, and `url` plus `demo: false` in `site.yml`.
2. In the repo's Settings, Pages, set Source to **GitHub Actions** (or connect Cloudflare Pages instead).
3. Push to `main` and check that the build goes green and the site loads.
4. Add the repo to the Pages CMS GitHub App installation, open it, and check that **Business info** and **Home page** show the current values.
5. Make one test edit, confirm it reaches the live site, and change it back.
6. Invite the client by email and send them `docs/owner-guide.pdf`.

## 5. Costs

| Item | Cost |
| --- | --- |
| Pages CMS hosted app (open source, MIT) | Free: editing, photo uploads, email collaborators |
| Pages CMS Pro (optional, per site) | US$29 a month or US$288 a year; adds roles, cloud storage and a bigger API quota, none needed here |
| GitHub Pages and Actions | Free for public repositories |

If the hosted Pages CMS app ever goes away, it can be self-hosted with the same `.pages.yml`, and the content stays in the repository either way.

## 6. When a client reports a problem

- Check the repository's **Actions** tab. A failed build prints a plain message for client mistakes, such as a missing photo or a phone number without 10 digits.
- Every client save is a commit named "Website edit: ... (via Pages CMS)". Revert it on GitHub to undo.
