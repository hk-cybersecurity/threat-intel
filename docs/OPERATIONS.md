# Operations and historical backfill

## Commands
From the repository root:

```
python -m pipeline.main          # attempt configured sources; preserve old data on errors
python -m pipeline.main --offline # reviewed records, statistics only
python -m unittest discover -s tests -p 'test_*.py' -v
python -m pipeline.build
python -m pipeline.preview
```
Optional browser checks (not runtime dependencies): install Playwright and Chromium in an isolated developer environment; use `CHROMIUM_PATH=/path/to/chromium python tests/preview_smoke.py` and `python tests/browser_smoke.py`. Tests reference initial Baptist record; update fixtures as archive evolves. The initial preview smoke test passed. The HTTP test could not navigate local HTTP due to sandbox browser policy; retry on a normal machine. No deployment was executed.

## Add or update incidents
1. Inspect `config/candidates.json` and original public source. Do not store stolen or private evidence, raw article text, leaked personal data or credentials. Candidate metadata lives in a public repository, even though excluded from the Pages artifact. Avoid publishing sensitive metadata; if a private review queue becomes necessary, use a separate private repository/storage and redact public export. A public issue must not contain sensitive information.
2. Determine incident type, organisation, HK relevance, dates, verification and impact from evidence. Search all current IDs, aliases, report dates and source URLs. If existing, copy existing record, preserve ID, first_collected and history, append source only if appropriate, update `last_updated` and add a timestamped history entry. If new, use `cti-` + `uuid.uuid4().hex` once. Maintain both summary languages. Mark translation provenance.
3. Add/update object in `config/review.json`. Use `site/data/incidents.json` as an example and the schema as contract. On completion, run offline processor and tests. Review changes before committing. The review file is idempotent for identical approved data. Keep review files in sync if editing records; avoid manual edits to generated data.
4. For correction, update existing ID with reason in history and `verification: retracted` as appropriate, or add `{ "id": "cti-...", "action": "remove", "reason": "public-safe reason" }` to corrections. Remove withdrawn ID from review if needed; removal takes precedence. Retracted records excluded from overview/analytics but accessible in archive. Removed records not published. Git retains history; if sensitive data is accidentally committed, restrict access immediately where possible, rotate exposed secrets, follow GitHub sensitive data removal instructions and contact support for caches/forks as appropriate. Do not merely delete the latest file: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository

## Historical backfill (manual review; not completed)
Target configurable report-date period: first pass 2025-12-11 through 2026-12-11 HKT (12 months), adjusting start/end as needed. Use DATA.GOV.HK historical RSS download interface at https://data.gov.hk/en-data/dataset/hk-isd-gnmis-gnmis, HKCERT/PCPD announcements and licensed archives; actual historic availability requires verification. Select the period via the portal, download lawful archive files, and process one batch at a time. The supplied `pipeline/import_archive.py` accepts local RSS snapshots, date bounds and a configured RSS source ID, producing deduplicated candidates for review. It does not fetch or extract ZIP archives or publish records. Manually unpack trusted files, avoid archive path traversal, check contents, and review before import. Supplement official feeds with lawful media/source research; record coverage gaps per month. Do not assert full backfill merely because the date range is configured. Use incremental current feeds hourly after historical review. Archive by report year if the JSON exceeds practical client download size; no partitioning implemented yet.

## Monitoring and recovery
`site/data/status.json` tracks last collection attempt and most recent partial/complete success plus per-source errors and HTTP validators. Seed timestamp is separate. A successful 304 counts as a successful check. A failed source preserves previously accepted vulnerability/incident data; others may succeed. Error fields contain only exception type. `minimum_interval_seconds` enforces one attempt per hour, including manual runs; use offline mode for build checks. Do not clear validators merely to bypass rate limits. On HTTP 429/503, retry on a later scheduled run. Redirects are rejected deliberately; review a publisher's new endpoint before editing configuration. CISA feed can be replaced with verified official mirror if needed; no circumvention of restrictions. If data unexpectedly shrinks or integrity check fails, restore prior data through normal Git review. On status failure investigate logs, source policy, response format and connectivity. If bot push is rejected, inspect branch protections and concurrent manual commits; never force-push. If deployment fails, check Pages source/environment and permissions, rebuild and rerun.

GitHub scheduled workflows may be delayed at busy times and can be dropped. Scheduled workflows on public repos are disabled after 60 days of no repository activity. See https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows and https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits. Verify current Pages storage/bandwidth and Actions usage rules before launch; public standard runners are normally free subject to policies. Hourly data/status commits create history growth. Review monthly, partition archive and consider a dedicated data branch if necessary. No SLA is implied.

## Security monitoring
Enable available GitHub secret scanning and CodeQL for JavaScript/Python in repository settings after checking eligibility. Dependabot configuration monitors GitHub Actions. No npm or PyPI runtime dependencies; review runner versions and action pins periodically. Action SHAs selected from public published workflow examples (not audited). Dependabot PRs require review. Restrict workflow permissions, environment deployment rules, protected branches and repository collaborators. GitHub Pages HTTPS and some response headers are platform-managed; HTML CSP is not a substitute for all HTTP security headers (notably frame-ancestors). If strict header control is required, evaluate a free static host with custom headers and retain the Pages URL as redirect only after approval.

Example archive import:

```
python -m pipeline.import_archive --source isd-en --start 2025-12-11 --end 2026-12-11 /path/to/archive/*.xml
```
