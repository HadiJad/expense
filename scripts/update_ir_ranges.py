#!/usr/bin/env python3
"""Refresh data/ir_ip_ranges.txt from RIR delegated statistics.

This script is optional and runs online on demand. The web application never
calls it or any network service: it only reads the bundled text file and
caches the parsed ranges in memory.

Usage:
    python3 scripts/update_ir_ranges.py
    python3 scripts/update_ir_ranges.py --url https://.../delegated-ripencc-latest

The downloaded file is filtered for country IR (IPv4/IPv6) and the target file
is replaced atomically. If the download fails or yields no usable ranges, the
existing file is left untouched.
"""
import argparse
import ipaddress
import os
import sys
import tempfile
import urllib.request
from datetime import date
from pathlib import Path

DEFAULT_URL = "https://ftp.ripe.net/pub/stats/ripencc/delegated-ripencc-latest"
DEFAULT_OUTPUT = Path(__file__).resolve().parent.parent / "data" / "ir_ip_ranges.txt"
ALLOWED_STATUSES = {"allocated", "assigned", "legacy"}


def fetch(url, timeout):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "expense-ir-ranges-updater/1.0"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="replace")


def parse_ranges(text):
    """Return sorted unique CIDR strings for country IR."""
    rows = set()
    for raw in text.splitlines():
        if not raw or raw.startswith("#"):
            continue
        parts = raw.split("|")
        if len(parts) < 7:
            continue
        _rir, country, record_type, start, value, _when, status = parts[:7]
        if country != "IR" or status not in ALLOWED_STATUSES:
            continue
        try:
            if record_type == "ipv4":
                count = int(value)
                if count <= 0 or count & (count - 1):
                    continue
                prefix = 32 - (count.bit_length() - 1)
                network = ipaddress.ip_network(f"{start}/{prefix}", strict=False)
            elif record_type == "ipv6":
                prefix = int(value)
                network = ipaddress.ip_network(f"{start}/{prefix}", strict=False)
            else:
                continue
        except ValueError:
            continue
        rows.add(str(network))

    def sort_key(cidr):
        network = ipaddress.ip_network(cidr)
        return (network.version, int(network.network_address), network.prefixlen)

    return sorted(rows, key=sort_key)


def build_text(ranges):
    header = [
        "# Iran IP ranges (IPv4/IPv6 CIDR, one per line).",
        "# Source: RIPE NCC delegated statistics, filtered by country IR.",
        f"# Generated: {date.today().isoformat()}",
        "# Refresh with: python scripts/update_ir_ranges.py",
        "",
    ]
    return "\n".join(header + ranges) + "\n"


def write_atomic(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        newline="\n",
        dir=str(path.parent),
        prefix=".ir_ip_ranges.",
        suffix=".tmp",
        delete=False,
    )
    temp_name = handle.name
    try:
        with handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except OSError:
            pass
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", default=DEFAULT_URL, help="delegated stats URL")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="target file")
    parser.add_argument("--timeout", type=int, default=30, help="download timeout (seconds)")
    args = parser.parse_args(argv)

    try:
        raw = fetch(args.url, args.timeout)
    except Exception as exc:  # noqa: BLE001 - report and keep the old file
        print(f"[ERROR] Download failed: {exc}", file=sys.stderr)
        return 1

    ranges = parse_ranges(raw)
    if not ranges:
        print("[ERROR] No IR ranges found in the downloaded data; file not changed.", file=sys.stderr)
        return 1

    output = Path(args.output)
    write_atomic(output, build_text(ranges))
    v4 = sum(1 for item in ranges if ":" not in item)
    v6 = len(ranges) - v4
    print(f"[OK] Updated {output} with {len(ranges)} ranges ({v4} IPv4, {v6} IPv6).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
