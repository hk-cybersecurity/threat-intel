# Implementation design and acceptance

## Architecture choice
Static HTML/CSS/JavaScript (no runtime dependencies) + Python standard library + JSON + GitHub Actions + Pages. Compared with React/Vite, ECharts, MapLibre, Pandas and Pydantic, this reduces installation, build complexity, transitive dependencies, third-party tile requests and recurring cost. Trade-off: simpler visualisations, hand-maintained localisation and no spatial tile interactivity. No external analytics, backend, database, AI API or API key. GitHub Pages paths are relative; hash routes handle client-side deep links. All seven modules use a common shell. English and Traditional Chinese labels are paired; original source titles and vendor names are intentionally not translated. Chinese summaries in initial data are AI-assisted and need editorial review.

## Design / wireframe
Dark navy `#070B14`, cyan accents, amber status, muted technical metadata, keyboard-focus indicators and responsive sidebar/horizontal mobile nav. The layout is original; no reference assets copied.

```
┌──────────┬────────────────────────────────────┐
│ HKCTI    │ Breadcrumb              EN | 繁中 │
│ Overview │ Heading / coverage + source status │
│ HK       │ KPI cards (4×2 desktop, 2×4 mobile) │
│ Global   │ World map             Categories    │
│ Analytics│ Monthly trends        Sectors       │
│ CVE      │ Latest HK reports     Assessment    │
│ Briefing │                                    │
│ Sources  │ Disclaimer and attribution         │
└──────────┴────────────────────────────────────┘
Tracker: filter controls → filtered timeline → record detail + sources + revision history
Analytics: same filters → report-date chart, category, severity, sector, region, verification
Vulnerability: KEV search → separate table → NVD / CISA links
```
Map: Natural Earth low-resolution geometry (public domain; https://www.naturalearthdata.com/about/terms-of-use/), equirectangular SVG, clickable approximate supported region markers, no attacker trajectories. Region links include other region codes even when a map marker is unavailable. Marker coverage presently HK/AU/KR/US/GB only. No zoom/tiles or heatmaps. Source report date, not occurrence date, drives timelines/briefings; current day is a calendar-day proxy, **not** rolling 24 hours. Incomplete coverage and small n are displayed. Global excludes HK to avoid double counting. A zero means no archive records, not no real incidents. Confidence and severity remain independent.

## Data flow
```
Approved RSS / KEV endpoints
     ↓ conditional GET, size limit, timeouts, retry/backoff
RSS keyword candidates → URL / release-ID dedup → review queue
                                              ↓ human review / stable ID
                  prior records + reviewed upserts + corrections
                                              ↓ validation
KEV JSON → independent parser + validation → public JSON + stats + status
                                              ↓ static build
                                     GitHub Pages artifact
```
The initial pipeline is deliberately conservative: it discovers candidates hourly and automatically updates KEV, not automatically asserting that a named organisation experienced an incident. Human approval is required for incident publication. It has no full-text crawling, generative AI or semantic clustering. `config/review.json` is the mechanism for bilingual human-authored/approved records. The only AI-assisted content is the initial translated summaries and editorial summaries prepared during development. No remote AI receives source data. Stable incident ID is chosen once, source candidates dedup by canonical URL and matched ISD publication identifier. Human reviewers merge related disclosures into the existing ID when evidence supports it. Same organisation and time alone are insufficient. New report IDs should be checked against prior names, dates, categories and sources. No automatic cross-language semantic title similarity or organisation matching beyond government release ID.

## Classification methodology
- Incident: documented event with security or privacy impact; separate actual incident, vulnerability, advisory, general news and allegation. Accidental data exposure is included; not every incident is a malicious attack. Do not publish general advisories as confirmed incidents. Relevance direct = HK organisation or operations; regulatory = Hong Kong regulatory nexus; not_established = no demonstrated HK link.
- Verification: confirmed = primary disclosure supporting event, not necessarily all details; credibly_reported = reputable independent source; unverified = allegation only (normally withheld); disputed = contradictory evidence; retracted = correction withdrawn; under_investigation = unresolved event status. Reported/unknown facts must remain attributed. Multiple reports copying one release are not independent. Confidence high/moderate/low/unknown evaluates evidence, not impact.
- Severity: critical = documented major sustained essential-service or public-safety impact; high = documented substantial disruption or serious sensitive-data/financial impact; medium = documented bounded material disruption or other material impact; low = limited documented impact; unknown = insufficient evidence. No numerical cut-offs are claimed; editorial decisions should be documented in record history. No severity from article popularity. Initial assigned medium for WSD/QHMS reflects bounded service/connection suspension; initial airline low reflects the limited reported exposure; most other records unknown. Further impact evidence can change the assignment.
- `personal_data_exposure=true` means reported exposure or unauthorised access to personal data, not necessarily proven public leakage. Null = unknown. `affected_individuals` stores exact disclosed number only; approximate/lower-bound figures remain qualified in summary. `disclosure_date` is a known public disclosure, not necessarily earliest. `report_date` is the date of the selected evidence and is the chart basis. Never invent dates.
- The versioned schema documents nullable fields. Standard library validator checks core shape, enum values, dates, references, IDs, booleans and counts; full JSON Schema was separately checked against initial records using jsonschema in this environment. Full schema validation is not installed as a production dependency.
- Sources and correction channel displayed publicly; sensitive named claims require reviewer approval before publishing. A public issue is not appropriate for private evidence; use an established private channel with the maintainer instead.

## Acceptance matrix
| Requirement | Result |
|---|---|
| Static build, JS syntax | PASS locally |
| Python core validation, parser, duplicate handling, error preservation | PASS, 13 unit tests |
| Initial dataset full JSON Schema | PASS (local optional jsonschema) |
| Bilingual modules, search, CSV/JSON, details, mobile viewport | PASS in in-memory standalone preview, Chromium |
| Responsive design and keyboard focus | Implemented; mobile width smoke passed; full WCAG 2.2 AA audit pending |
| Production project path, fetch, refresh, persistence | Configured; HTTP browser test blocked by environment (ERR_BLOCKED_BY_ADMINISTRATOR) |
| Actual feed retrieval | NOT VERIFIED: DNS blocked; mocked adapters pass |
| Hourly workflow / live deployment | Configured, not executed in GitHub |
| Comprehensive 12-month historical data | INCOMPLETE: 10 curated source-backed records, March–December 2026 |
| Global automated source coverage | INCOMPLETE: global RSS configured but disabled pending terms; global records curated |
| CVSS/EPSS/patch state | NOT integrated; unknown/null, KEV initially empty |
| Automated incident classification/translation | Keyword candidate screening only; reviewed records mandatory; no automatic factual synthesis |
| Chart depth | Basic monthly, sector, geography, category, severity, verification. No heatmaps, full YoY, detailed exposure trends or drill-down analytics beyond filters and region links |
| Security | CSP, encoding, URL validation, CSV formula protection, bounded input, no external scripts; code audit/pentest/CodeQL/secret-scanning activation pending |
| Legal assessment | NOT performed |

The offline preview uses the production rendering logic with inline hashed script and data; it is not proof of HTTP deployment. Browser test `tests/browser_smoke.py` is supplied for the real project path and should be executed on a normal developer machine. Some tests use synthetic fixtures only in memory; these never enter production files.

## Future work
1. Live validation and source terms review; legal/editorial review before launch. Add verified international and HK source adapters with opt-in, fail-closed configuration.
2. Full historical backfill and evidence review, international source expansion, separate HKCERT aggregate series.
3. Optional FIRST/NVD enrichment, vetted category taxonomy and sector coverage; CVSS and EPSS not substitutes for incident severity.
4. Add automated suggested extraction/dedup and translation as draft-only, with evidence checks and an optional configured AI provider if explicitly approved. Avoid passing source text as instructions.
5. Add public RSS, weekly sector briefings, accessible heatmaps, YoY comparison, archive partitioning, security scanning and optional notifications. Static JSON endpoints already exist under `/threat-intel/data/` after deployment.
