# SSL Certificate Monitor

**Production Python SSL certificate monitoring system with live TLS inspection, 6-tier alerting, and automated report export.**

Built by Carlton J. Burney — Frontier Company IP

---

## The Problem

SSL certificates expire. When they do, websites go down, browsers throw security warnings, and clients get emergency calls. For MSPs managing dozens or hundreds of client domains, manual certificate tracking is a $71,000/year labor problem.

This tool solves it.

---

## What It Does

| Feature | Detail |
|---------|--------|
| Live TLS inspection | Connects via socket — no third-party APIs, no rate limits |
| 6-tier alert system | EXPIRED / CRITICAL / WARNING / INFO / OK / ERROR |
| Batch domain scanning | Built-in list, CSV file, or JSON file input |
| Report export | `.txt`, `.csv`, `.json` — auto-timestamped filenames |
| CLI interface | Fully argparse-driven, scriptable, cron-ready |
| Quiet mode | Suppresses output for scheduled jobs |
| Module import | Use as a library inside other Python projects |

---

## Alert Tiers

| Status | Condition | Action |
|--------|-----------|--------|
| 🔴 EXPIRED | Certificate past expiry date | Emergency — renew immediately |
| 🔴 CRITICAL | 0–7 days remaining | Urgent — renew this week |
| 🟡 WARNING | 8–30 days remaining | Schedule renewal |
| 🔵 INFO | 31–60 days remaining | Monitor |
| ✅ OK | 60+ days remaining | No action needed |
| ⚠️ ERROR | Could not reach host | Investigate connectivity |

---

## Quick Start

```bash
# Clone the repo
git clone https://github.com/CarltonBunrey/ssl-certificate-monitor.git
cd ssl-certificate-monitor

# No dependencies required — uses Python standard library only
python ssl_cert_manager.py
```

---

## Usage

### Check built-in domain list
```bash
python ssl_cert_manager.py
```

### Check specific domains
```bash
python ssl_cert_manager.py google.com github.com yoursite.com
```

### Load from CSV
```bash
python ssl_cert_manager.py --file domains.csv
```
CSV format:
```
domain
yoursite.com
clientsite1.com
api.yourcompany.com
```

### Load from JSON
```bash
python ssl_cert_manager.py --file domains.json
```
JSON format:
```json
{ "domains": ["yoursite.com", "clientsite1.com"] }
```

### Export formats
```bash
python ssl_cert_manager.py --fmt csv
python ssl_cert_manager.py --fmt json
python ssl_cert_manager.py --fmt txt   # default
```

### Quiet mode for scheduling
```bash
python ssl_cert_manager.py --quiet --fmt csv
```

---

## Sample Output

```
Scanning 5 domain(s)...

  ✅  google.com                               87d
  ✅  github.com                              102d
  ✅  cloudflare.com                          201d
  🟡  python.org                               25d
  🔴  expired-site.com                          0d  EXPIRED

========================================================================
  SSL CERTIFICATE STATUS REPORT
  Generated: 2026-05-29 09:15:42  |  Domains checked: 5
========================================================================

  🔴  EXPIRED
  ──────────────────────────────────────────────────────────────────────
  expired-site.com                            0d  expired 2026-05-15

  🟡  WARNING
  ──────────────────────────────────────────────────────────────────────
  python.org                                 25d  expires 2026-06-23

  ✅  OK
  ──────────────────────────────────────────────────────────────────────
  google.com                                 87d  expires 2026-08-24
  github.com                                102d  expires 2026-09-08
  cloudflare.com                            201d  expires 2026-12-16

========================================================================
  EXPIRED: 1  WARNING: 1  OK: 3
  Scan completed in 2.81s
========================================================================

  Report saved → ssl_reports/ssl_report_20260529_091542.txt
```

---

## Use as a Python Module

```python
from ssl_cert_manager import run, check_domain

# Check a single domain
result = check_domain("yoursite.com")
print(result["status"])     # "OK", "WARNING", "CRITICAL", "EXPIRED", "ERROR"
print(result["days_left"])  # integer days remaining

# Run a full scan, get results back
results = run(
    domains=["site1.com", "site2.com"],
    export_fmt="json",
    quiet=True
)

for r in results:
    if r["status"] in ("CRITICAL", "EXPIRED"):
        send_alert(r)   # your alert hook
```

---

## Requirements

- Python 3.7+
- Standard library only (`ssl`, `socket`, `datetime`, `argparse`, `json`, `csv`)
- No pip installs required

---

## Roadmap

- [ ] Email alert integration (SMTP)
- [ ] Slack / Teams webhook notifications
- [ ] Windows Task Scheduler / cron automation guide
- [ ] Dashboard UI (Streamlit)
- [ ] Historical tracking (SQLite)
- [ ] ConnectWise PSA integration
- [ ] Multi-port support (non-443 services)
- [ ] Client-facing PDF report export

---

## Business Value

| Metric | Value |
|--------|-------|
| Original MSP ROI estimate | $71,000/year in labor savings |
| Emergency cert incidents prevented | Measured per deployment |
| Billable as standalone MSP product | $500–$2,000/client/year |
| Dependencies | None — pure Python standard library |

---

## About This Project

Built by Carlton J. Burney during an MSP engagement where SSL certificate expiration was causing preventable client outages. The original scope included ConnectWise integration and a Copilot Studio dashboard — the core monitoring engine is complete and in production use.

All IP belongs to Carlton J. Burney / Frontier Company.

---

## Related Projects

- [AI-Neural-Governance-v1](https://github.com/CarltonBunrey/AI-Neural-Governance-v1) — Governance framework this tool integrates with
- [PAIOS](https://github.com/CarltonBunrey/PAIOS) — AI orchestration platform
- [power-platform-automation-framework](https://github.com/CarltonBunrey/power-platform-automation-framework) — Power Platform layer that wraps this tool

---

*Carlton J. Burney · Frontier Company · SSL Certificate Monitor*
