"""tutorpicasso/helpers.py"""
from __future__ import annotations

from packaging.version import Version, InvalidVersion

# Thresholds we care about for feature gates
PALM_LATEST = Version("16.1.8")
QUINCE = Version("17.0.0")


def parse_version_or_none(raw: str | None) -> Version | None:
    """
    Try to parse a PEP 440 version.
    Returns a Version object when possible, otherwise None (e.g., for 'main').
    Accepts:
      - plain semver: '20.0.2'
      - with leading 'v': 'v20.0.2'
      - with local label: '20.0.2+main'
    Also tries to salvage a numeric prefix from strings like '20.0.2-main'.
    """
    if not raw:
        return None
    s = raw.strip()
    if s.lower().startswith("v"):
        s = s[1:]
    try:
        return Version(s)
    except InvalidVersion:
        # salvage a numeric prefix like "20.0.2" out of "20.0.2-main"
        buf = []
        seen_digit = False
        for ch in s:
            if ch.isdigit():
                buf.append(ch)
                seen_digit = True
            elif ch == "." and seen_digit:
                buf.append(ch)
            else:
                break
        if not buf:
            return None
        try:
            return Version("".join(buf))
        except InvalidVersion:
            return None


def has_mounts(tutor_version_str: str | None) -> bool:
    """
    True if Tutor is strictly newer than the last Palm point release,
    or if the version is unknown/unparseable (e.g., building from 'main'),
    in which case we assume "new enough" to have mounts.
    """
    v = parse_version_or_none(tutor_version_str)

    return v is None or v > PALM_LATEST


def is_pre_quince(tutor_version_str: str | None) -> bool:
    """
    True only when we can confidently say Tutor < 17.0.0 (Quince).
    Unknown/unparseable versions are treated as NOT pre-Quince.
    """
    v = parse_version_or_none(tutor_version_str)

    return v is not None and v < QUINCE
