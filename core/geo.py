"""Detect the visitor country from the request IP without network calls.

The list of Iranian networks lives in ``data/ir_ip_ranges.txt`` and is parsed
once per process. Private, loopback and unknown addresses are treated as
local (Persian by default), per TASK.md R-15.
"""
from bisect import bisect_right
from functools import lru_cache
from ipaddress import ip_address, ip_network
from pathlib import Path

from django.conf import settings

IR_RANGES_FILE = Path(settings.BASE_DIR) / "data" / "ir_ip_ranges.txt"


def _merge(intervals):
    """Merge sorted/unsorted (start, end) integer intervals."""
    if not intervals:
        return ()
    intervals.sort()
    merged = [list(intervals[0])]
    for start, end in intervals[1:]:
        if start <= merged[-1][1] + 1:
            if end > merged[-1][1]:
                merged[-1][1] = end
        else:
            merged.append([start, end])
    return tuple((start, end) for start, end in merged)


@lru_cache(maxsize=1)
def _networks():
    """Return (v4 intervals, v4 starts, v6 intervals, v6 starts)."""
    v4, v6 = [], []
    try:
        lines = IR_RANGES_FILE.read_text(encoding="utf-8").splitlines()
    except OSError:
        return (), (), (), ()

    for raw in lines:
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        try:
            network = ip_network(line, strict=False)
        except ValueError:
            continue
        item = (int(network.network_address), int(network.broadcast_address))
        if network.version == 4:
            v4.append(item)
        else:
            v6.append(item)

    v4 = _merge(v4)
    v6 = _merge(v6)
    return v4, tuple(start for start, _ in v4), v6, tuple(start for start, _ in v6)


@lru_cache(maxsize=4096)
def is_iran_ip(value):
    """True when the address belongs to one of the bundled Iranian ranges."""
    try:
        address = ip_address(str(value))
    except (TypeError, ValueError):
        return False
    v4, v4_starts, v6, v6_starts = _networks()
    intervals, starts = (v4, v4_starts) if address.version == 4 else (v6, v6_starts)
    if not intervals:
        return False
    number = int(address)
    index = bisect_right(starts, number) - 1
    return index >= 0 and number <= intervals[index][1]


def client_ip(request):
    """Return the client IP, honouring X-Forwarded-For only when trusted."""
    remote = (request.META.get("REMOTE_ADDR") or "").strip()
    if getattr(settings, "TRUST_PROXY", False):
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        for part in forwarded.split(","):
            candidate = part.strip()
            if not candidate:
                continue
            try:
                ip_address(candidate)
            except ValueError:
                continue
            return candidate
    return remote


def is_local_ip(value):
    """Private/loopback/link-local/unspecified addresses are local visitors."""
    try:
        address = ip_address(str(value))
    except (TypeError, ValueError):
        return True
    return (
        address.is_private
        or address.is_loopback
        or address.is_link_local
        or address.is_multicast
        or address.is_reserved
        or address.is_unspecified
    )


def language_for_request(request):
    """Pick fa/en from the client IP, falling back to the site default."""
    mode = getattr(settings, "GEOIP_MODE", "local")
    if mode in ("off", "disabled", "none"):
        return settings.LANGUAGE_CODE

    value = client_ip(request)
    if not value or is_local_ip(value):
        return settings.LANGUAGE_CODE

    # A missing, empty or unreadable range file must fall back to the site
    # default (Persian) instead of treating every public IP as foreign.
    v4, _, v6, _ = _networks()
    if not v4 and not v6:
        return settings.LANGUAGE_CODE
    return "fa" if is_iran_ip(value) else "en"
