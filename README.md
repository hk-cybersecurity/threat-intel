# HK Cyber Threat Intelligence Observatory
# 香港網絡安全威脅情報觀測站

A low-cost, independently implemented, bilingual public-source cybersecurity incident observatory. Target: `https://hk-cybersecurity.github.io/threat-intel/`.

**Release status:** functional MVP / deployment candidate, not a production-certified service. Initial data contains 10 source-backed records (8 HK-related, 2 international), with source-report dates from March to December 2026. It is not a comprehensive historical archive. Live feeds and hosted deployment have not been tested. The vulnerability dataset is empty until a successful KEV collection. No simulated incidents are included in the production dataset. The initial Chinese translations are AI-assisted and require human editorial review.

## Quick start

Prerequisites: Python 3.11+ and Node.js for syntax checking (no npm packages). The application has no runtime Python packages, API keys, backend, or paid APIs.

```sh
python -m pipeline.main --offline
python -m unittest discover -s tests -p 'test_*.py' -v
python -m pipeline.build
node --check site/assets/app.js
python -m http.server 8080 --directory dist
```

Open http://localhost:8080/ in a normal browser. For the exact project-path test, see `tests/browser_smoke.py`. To preview without an HTTP server, open `offline-preview.html` in your browser. Regenerate it with `python -m pipeline.preview`; it embeds the same data and uses hash-based CSP. The standalone preview is not the hosted build and local-file language preference persistence may vary by browser.

## Publish to the existing repository

The repository had an existing `index.html` when inspected. Preserve its history; do not force-push or overwrite unrelated files without review.

1. Install Git and authenticate using GitHub CLI, SSH, or a credential manager; never put a token in the source tree. Clone the repository: `git clone https://github.com/hk-cybersecurity/threat-intel.git`.
2. Extract the delivered archive into a separate folder. Copy its contents (including hidden `.github/` and `.gitignore`) into your cloned repository, **not** the outer archive directory. Do not copy any `.git` folder. `site/index.html` is the new entry point; the original root `index.html` is not included in the deployment artifact.
3. Review `git status`, `git diff`, `config/sources.json`, `site/data/incidents.json`, and `docs/IMPLEMENTATION.md`. Verify source terms and the initial records/translations. Review the pinned GitHub Action revisions; they were selected from documented public examples, not subjected to an independent supply-chain audit.
4. Run the local checks above. Commit and push to `main` through your normal approved review process:

```sh
git add .
git diff --cached --stat
git commit -m "Add HK CTI Observatory MVP"
git push origin main
```

5. In repository **Settings → Pages → Build and deployment → Source**, select **GitHub Actions**. In Settings → Actions → General verify Actions are permitted; the `collect` job needs `contents: write` to persist data. Configure the `github-pages` environment to allow deployment from the default branch. If branch protection disallows bot writes, adjust the workflow to submit data changes through a reviewed PR or use a separate data branch; do not disable protection simply to make the workflow pass.
6. Open **Actions → Collect intelligence and deploy → Run workflow**, select `main`, and optionally select `offline: true` for a first dry deployment using seed data. Run again with `offline: false` to try the configured feeds. A successful deployment is not evidence that collection succeeded: inspect source-level status and the logs. A source failure preserves earlier datasets and does not block the remaining sources. Confirm the workflow can commit updates under your repository policy.
7. Visit `https://hk-cybersecurity.github.io/threat-intel/` and verify both language settings, filters, downloads, map links, detail refresh, the source registry, HTTPS and collection timestamps. Test one scheduled run after the first manual run. Monitor failures and delays.

The schedule is `17 * * * *` UTC (hourly, minute 17 in HKT too). GitHub can delay or skip scheduled work and disables scheduled workflows in public repos after 60 days without repository activity. Public standard GitHub-hosted runners and GitHub Pages can be free subject to current service limits, terms and account usage. No paid service is needed by this implementation. See `docs/OPERATIONS.md` for limits and troubleshooting.

## Editorial workflow

`config/candidates.json` is the discovery queue, not the published incident dataset. It contains public-source metadata only; the repository is public, so treat it as public too. Never enter private evidence, leaked records, personal identifiers or unverified victim allegations there. Only `site/` is deployed. Review candidates against the original public source; distinguish incidents, advisories, allegations and vulnerabilities. Add approved incident objects to `config/review.json` following `schemas/incident-v1.json`; assign a stable ID and never regenerate it on update. Subsequent versions must preserve `first_collected` and the existing history prefix and append a revision. `config/corrections.json` records removals (ID, action `remove`, reason). Do not put sensitive details in correction reasons. Run offline processing, inspect the diff, and submit changes for review. Detailed instructions in `docs/OPERATIONS.md`.

## Structure

```
site/                 Static production frontend, assets and public JSON
  assets/             Original CSS/JS, public-domain world base map
  data/               Incidents, KEV, statistics, source registry and status
pipeline/             Python collector, processor, build and preview generator
config/               Source inventory, candidate queue, reviews, corrections
schemas/              Versioned JSON Schema
.github/workflows/    Hourly collection + Pages deployment; validation
.github/dependabot.yml
tests/               Unit tests and optional browser smoke tests
docs/                Research, design, acceptance and operating documentation
offline-preview.html Standalone preview snapshot (not deployed)
```

## Documentation

- [Research and source inventory](docs/RESEARCH.md)
- [Design, classification and acceptance](docs/IMPLEMENTATION.md)
- [Operational maintenance and historical backfill](docs/OPERATIONS.md)
- [Security and responsible disclosure](SECURITY.md)

Project code proposed under MIT; third-party source rights and terms remain separate. Natural Earth low-resolution base map is public domain. Government source data requires attribution to the HKSAR Government, Information Services Department and DATA.GOV.HK. CISA KEV is CC0. Other sources are linked with original summaries only; no wholesale article republication. Independent platform, not affiliated with any government, regulator or commercial entity. Not legal advice or a complete measure of cyber risk.
