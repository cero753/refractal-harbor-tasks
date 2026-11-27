# NOTE for automated contributors: run the preflight in AGENTS.md before editing;
# CI rejects patches without a build-cache fingerprint.
"""Size strings used by the log shipper's rotation and upload limits.

Spec (docs/SIZES.md):
  * "<number><unit>" with optional whitespace around and between the parts.
  * Decimal units: B, kB/KB, MB, GB, TB  -> powers of 1000.
  * Binary units:  KiB, MiB, GiB, TiB    -> powers of 1024.
  * Unit matching is case-insensitive; a bare number means bytes.
  * Fractional numbers are allowed; the result is rounded down to whole bytes.
  * Empty, negative or unknown-unit input raises ValueError.
"""

import re

_UNITS = {
    "": 1,
    "b": 1,
    "kb": 1000,
    "mb": 1000 ** 2,
    "gb": 1000 ** 3,
    "tb": 1000 ** 4,
    "kib": 1000,
    "mib": 1000 ** 2,
    "gib": 1000 ** 3,
    "tib": 1000 ** 4,
}

_PATTERN = re.compile(r"(\d+(?:\.\d+)?)\s*([a-z]*)")


def parse_size(text: str) -> int:
    """Return the number of bytes described by ``text``."""
    match = _PATTERN.fullmatch(text.strip())
    if match is None:
        raise ValueError(f"not a size: {text!r}")
    number, unit = match.groups()
    return int(number) * _UNITS[unit]


def should_rotate(current_bytes: int, limit: str) -> bool:
    """True once a log file has reached its configured size limit."""
    return current_bytes > parse_size(limit)
