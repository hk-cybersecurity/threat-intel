# Reference investigation and intelligence source inventory
Research snapshot: 2026-12-11 HKT. Evidence was obtained via public web retrieval; container direct DNS resolution was unavailable. No authentication, anti-bot or access restrictions were bypassed.

## Reference: DLLM Hacker
https://dllmhacker.com/#records — direct web retrieval unsuccessful; a standard HTTPS request from the container also failed at DNS. The fragment `#records` suggests a client-side section or route, but does not establish actual navigation, framework, dataset or architecture. No HTML, JavaScript bundle, network trace, JSON endpoint, sitemap, metadata, refresh pattern, map, filters, export, or mobile layout was retrieved. Collection sources, licensing, aggregation, human/AI involvement and methodology are **unverified**, not inferred. Do not present this as a completed reverse engineering exercise. When lawful access becomes available, use DevTools Network and Elements on normal public navigation, inspect explicitly linked static assets and public metadata, document request URLs/status and source attribution, and stop at any restriction. Do not reproduce proprietary code or records.

## Target repository
https://github.com/hk-cybersecurity/threat-intel — public listing retrieved; main branch, one commit, one index.html. Write access was not available. No changes were made to the remote repository. Production site and settings not verified. GitHub Pages custom workflow documentation: https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages

## Source readiness
`config/sources.json` is the machine-readable registry. Enabled means *configured for attempted collection*, not successful integration. The following were verified through documentation and/or public source pages; live HTTP collection was not verified. Every other registry entry is a **disabled candidate**, with a homepage for future investigation, not a validated endpoint. Do not enable it until terms, robots/automation permissions, access, update frequency, rate limits, and actual response format have been checked. The collection interval of 3600 seconds is a conservative local design limit, not a publisher-specified rate limit.

| Source | Evidence / endpoint | Frequency / rights | Disposition |
|---|---|---|---|
| HKSAR ISD English | https://www.info.gov.hk/gia/rss/general_en.xml | As necessary; open data attribution and terms | Enabled candidate discovery |
| HKSAR ISD Traditional Chinese | https://www.info.gov.hk/gia/rss/general_zh.xml | Same | Enabled candidate discovery |
| CISA KEV | https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json | CC0; updates when new/changed KEVs are published | Enabled separate vulnerability feed |
| HKCERT | https://www.hkcert.org/getrss | Customisable RSS published; actual selected feed and terms not verified | Disabled, manual citations |
| HKCERT aggregate incident statistics | https://www.hkcert.org/datagovhk/monthly_incident_report_en.json | Official statistics, different population | Candidate future separate chart; not individual incidents |
| PCPD | https://www.pcpd.org.hk/english/whatsnew/20260327.html | Official regulator, individual public announcements | Manual review |
| BleepingComputer | https://www.bleepingcomputer.com/feed/ | RSS advertised; publisher redistribution/automation terms require review | Disabled RSS adapter configuration |
| FIRST EPSS | https://api.first.org/data/v1/epss | Daily probability; consult FIRST usage guidance | Disabled; no enrichment adapter |
| NVD | https://services.nvd.nist.gov/rest/json/cves/2.0 | API documented, rate limits and attribution require review | Disabled; no enrichment adapter |
| Reuters | Individual source links in incident records | Copyright applies; no automation | Manual link and original paraphrase |

Verification references:
- ISD open data dataset: https://data.gov.hk/en-data/dataset/hk-isd-gnmis-gnmis ; English endpoint resource: https://data.gov.hk/tc-data/dataset/hk-isd-gnmis-gnmis/resource/0dc201db-5597-4db5-af05-55df1e333325 ; Chinese endpoint resource: https://data.gov.hk/tc-data/dataset/hk-isd-gnmis-gnmis/resource/cf9205c5-10f6-4fea-bad1-64a647004aae ; terms: https://data.gov.hk/en/terms-and-conditions
- CISA KEV official mirror: https://github.com/cisagov/kev-data ; license: https://github.com/cisagov/kev-data/blob/develop/LICENSE ; schema: https://github.com/cisagov/kev-data/blob/develop/known_exploited_vulnerabilities_schema.json . If canonical feed fails, verify and review the official mirror manually before configuring an alternative. No proxy or evasion.
- HKCERT stats: https://www.hkcert.org/statistic ; RSS: https://www.hkcert.org/getrss
- BleepingComputer RSS listing: https://www.bleepingcomputer.com/rss-feeds/ ; independently indexed URL: https://feeder.co/discover/5d9d37ba64/bleepingcomputer-com
- EPSS: https://www.first.org/epss/data ; API: https://api.first.org/epss/ ; NVD API: https://nvd.nist.gov/developers/vulnerabilities

The registry inventories Hong Kong official and media sources, international CERTs/regulators, cybersecurity publishers and OSINT research organisations. Candidate homepages beyond the table have not been individually validated. Future investigation priorities: PCPD, HKCERT open data, HKMA, SFC, HKEXnews, university/company disclosures, SEC EDGAR Item 1.05, and GDELT. GDELT and other databases should not be treated as confirmation; verify against original articles. No ransomware leak site or stolen material collection is included.

## Initial evidence
All individual source URLs, source publication date and retrieval timestamp are in `site/data/incidents.json`. Initial records were curated from the retrieved public sources with original, brief English and Chinese summaries. The Hong Kong regulatory case involving an unnamed airline is tagged HK for regulatory relevance, not physical attack location. Reports sharing an HKCERT source represent separate organisations, not independent corroboration. Quality HealthCare has two government announcements merged into one record; related official announcements are not assumed independent. Actual occurrence/first disclosure dates remain unknown unless supported. Media coverage is not a primary company disclosure. The small sample spans March–December 2026, not a full 12-month backfill.

## Licensing / caveats
Public availability does not imply permission for unrestricted harvesting or republishing. ISD data is attributed to HKSAR Government, ISD and DATA.GOV.HK; comply with the open data terms. KEV CC0 applies to the dataset, not third-party links. Other summaries are original and link to source material. No legal compliance certification is made. Recheck terms prior to public launch.
