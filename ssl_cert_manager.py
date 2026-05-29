"""
SSL Certificate Manager
PAIOS | Frontier_Company Portfolio Tool
Built from SecureITNet SSL automation project
"""

import ssl
import socket
import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path


THRESHOLDS = {
    "CRITICAL": 7,
    "WARNING":  30,
    "INFO":     60,
}

REPORT_DIR = Path(__file__).parent / "ssl_reports"

DOMAINS = [
    "google.com",
    "github.com",
    "cloudflare.com",
    "python.org",
    "anthropic.com",
]


# ---------------------------------------------------------------------------
# Core check
# ---------------------------------------------------------------------------

def get_cert_expiry(domain: str, port: int = 443, timeout: int = 10) -> datetime | None:
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((domain, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
                expiry_str = cert["notAfter"]
                return datetime.strptime(expiry_str, "%b %d %H:%M:%S %Y %Z").replace(
                    tzinfo=timezone.utc
                )
    except (ssl.SSLError, socket.gaierror, socket.timeout, ConnectionRefusedError, OSError):
        return None


def check_domain(domain: str, port: int = 443) -> dict:
    now = datetime.now(timezone.utc)
    expiry = get_cert_expiry(domain, port)

    if expiry is None:
        return {
            "domain": domain,
            "status": "ERROR",
            "days_left": None,
            "expiry": None,
            "message": f"ERROR: {domain} — could not retrieve certificate",
        }

    days_left = (expiry - now).days

    if days_left < 0:
        status = "EXPIRED"
    elif days_left < THRESHOLDS["CRITICAL"]:
        status = "CRITICAL"
    elif days_left < THRESHOLDS["WARNING"]:
        status = "WARNING"
    elif days_left < THRESHOLDS["INFO"]:
        status = "INFO"
    else:
        status = "OK"

    labels = {
        "EXPIRED":  "EXPIRED  — renew immediately",
        "CRITICAL": "CRITICAL — renew within 7 days",
        "WARNING":  "WARNING  — renew within 30 days",
        "INFO":     "INFO     — renewal approaching",
        "OK":       "OK       — certificate valid",
    }

    return {
        "domain":   domain,
        "status":   status,
        "days_left": days_left,
        "expiry":   expiry.strftime("%Y-%m-%d"),
        "message":  f"{labels[status]} | {domain} | {days_left}d left | expires {expiry.strftime('%Y-%m-%d')}",
    }


# ---------------------------------------------------------------------------
# Input loaders
# ---------------------------------------------------------------------------

def load_from_csv(path: str) -> list[str]:
    domains = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            domain = row.get("domain") or row.get("Domain") or list(row.values())[0]
            domain = domain.strip()
            if domain:
                domains.append(domain)
    return domains


def load_from_json(path: str) -> list[str]:
    with open(path) as f:
        data = json.load(f)
    if isinstance(data, list):
        return [d.strip() for d in data if isinstance(d, str)]
    if isinstance(data, dict) and "domains" in data:
        return [d.strip() for d in data["domains"]]
    raise ValueError("JSON must be a list of domains or {\"domains\": [...]}")


# ---------------------------------------------------------------------------
# Report output
# ---------------------------------------------------------------------------

STATUS_ICON = {
    "EXPIRED":  "💀",
    "CRITICAL": "🚨",
    "WARNING":  "⚠️ ",
    "INFO":     "ℹ️ ",
    "OK":       "✅",
    "ERROR":    "❌",
}


def print_report(results: list[dict], elapsed: float) -> None:
    width = 72
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print("=" * width)
    print("  SSL CERTIFICATE STATUS REPORT")
    print(f"  Generated: {now_str}  |  Domains checked: {len(results)}")
    print("=" * width)

    order = ["EXPIRED", "CRITICAL", "WARNING", "INFO", "OK", "ERROR"]
    grouped = {s: [] for s in order}
    for r in results:
        grouped[r["status"]].append(r)

    for status in order:
        if not grouped[status]:
            continue
        print(f"\n  {STATUS_ICON[status]}  {status}")
        print(f"  {'─' * 66}")
        for r in grouped[status]:
            days = f"{r['days_left']}d" if r["days_left"] is not None else "—"
            expiry = r["expiry"] or "unknown"
            print(f"  {r['domain']:<38} {days:>6}  expires {expiry}")

    print("\n" + "=" * width)
    counts = {s: len(v) for s, v in grouped.items() if v}
    summary = "  " + "  |  ".join(f"{s}: {c}" for s, c in counts.items())
    print(summary)
    print(f"  Scan completed in {elapsed:.2f}s")
    print("=" * width + "\n")


def save_report(results: list[dict], fmt: str = "txt") -> Path:
    REPORT_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = REPORT_DIR / f"ssl_report_{timestamp}.{fmt}"

    if fmt == "csv":
        with open(path, "w", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=["domain", "status", "days_left", "expiry", "message"]
            )
            writer.writeheader()
            writer.writerows(results)

    elif fmt == "json":
        with open(path, "w") as f:
            json.dump(
                {"generated": datetime.now().isoformat(), "results": results},
                f, indent=2
            )

    else:
        lines = [
            "SSL CERTIFICATE STATUS REPORT",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "=" * 72,
        ]
        for r in results:
            icon = STATUS_ICON.get(r["status"], "?")
            lines.append(f"{icon}  {r['message']}")
        path.write_text("\n".join(lines), encoding="utf-8")

    return path


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def run(
    domains: list[str] | None = None,
    input_file: str | None = None,
    export_fmt: str = "txt",
    quiet: bool = False,
) -> list[dict]:
    if input_file:
        ext = Path(input_file).suffix.lower()
        if ext == ".csv":
            domains = load_from_csv(input_file)
        elif ext == ".json":
            domains = load_from_json(input_file)
        else:
            raise ValueError(f"Unsupported input format: {ext}")
    elif not domains:
        domains = DOMAINS

    if not quiet:
        print(f"\nScanning {len(domains)} domain(s)...\n")

    start = datetime.now()
    results = []
    for domain in domains:
        result = check_domain(domain)
        results.append(result)
        if not quiet:
            icon = STATUS_ICON.get(result["status"], "?")
            days = f"{result['days_left']}d" if result["days_left"] is not None else "—"
            print(f"  {icon}  {domain:<40} {days}")

    elapsed = (datetime.now() - start).total_seconds()

    if not quiet:
        print()
        print_report(results, elapsed)

    report_path = save_report(results, fmt=export_fmt)
    if not quiet:
        print(f"  Report saved → {report_path}\n")

    return results


# ---------------------------------------------------------------------------
# Entry
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="PAIOS SSL Certificate Manager")
    parser.add_argument("--file",   help="Path to CSV or JSON domain list")
    parser.add_argument("--fmt",    default="txt", choices=["txt", "csv", "json"], help="Export format")
    parser.add_argument("--quiet",  action="store_true", help="Suppress console output")
    parser.add_argument("domains",  nargs="*", help="Domains to check (overrides built-in list)")
    args = parser.parse_args()

    run(
        domains=args.domains or None,
        input_file=args.file,
        export_fmt=args.fmt,
        quiet=args.quiet,
    )
