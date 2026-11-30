"""Work out the next release-candidate version from this repository's tags.

Reads the tag list on stdin (one per line, i.e. `git tag --list`) and prints a
single `X.Y.Z-rc.N` to stdout. Pure: no network, no git, no Home Assistant, so
`tests/test_rc_scripts.py` can exercise every branch and a person can run it by
hand against a tag list.

Two decisions live here rather than in the workflow, because both are easier to
argue about with a test than with YAML.

**The base `X.Y.Z` is the next *minor* of the highest stable tag, not of the
manifest.** The manifest tracks the last *released* version, so after a stable
cut the two agree and the manifest tells you nothing about what comes next. A
minor bump is chosen because a candidate is never a semver claim: it only has to
sort above every stable release that exists and below the stable release it is a
candidate for. Overridable with `--base` (the workflow passes `RC_BASE_VERSION`
when that repository variable is set), which is the escape hatch for the one case
this guess gets wrong -- the owner cutting a patch release, e.g. 0.9.3, *after*
candidates for 0.10.0 already exist. Semver puts 0.10.0-rc.1 above 0.9.3, so for
anyone on the candidate channel HACS would offer an older tree as newer until the
next candidate is cut.

**N counts tags, not releases.** Candidates are pruned to the newest few and
their tags are deliberately kept, so counting releases would hand the same
version to a second tree -- which the release-candidate standard forbids
outright.
"""

from __future__ import annotations

import argparse
import re
import sys

# `v1.2.3`, with or without the `v`. Anything carrying a pre-release or build
# suffix is not a stable tag and must not raise the base on its own.
_STABLE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")


def _rc_tag(base: str) -> re.Pattern[str]:
    return re.compile(rf"^v?{re.escape(base)}-rc\.(\d+)$")


def highest_stable(tags: list[str]) -> tuple[int, int, int] | None:
    """The greatest `X.Y.Z` among `tags`, or None if there is no stable tag."""
    found = [
        (int(m[1]), int(m[2]), int(m[3]))
        for t in tags
        if (m := _STABLE.match(t.strip()))
    ]
    return max(found) if found else None


def next_base(tags: list[str]) -> str:
    """The `X.Y.Z` candidates are cut towards: the next minor of the highest stable."""
    stable = highest_stable(tags)
    if stable is None:
        # No release has ever been cut. 0.1.0 is the first thing this repo could
        # ship, and guessing 1.0.0 would be a claim nobody made.
        return "0.1.0"
    major, minor, _patch = stable
    return f"{major}.{minor + 1}.0"


def next_counter(tags: list[str], base: str) -> int:
    """One past the highest `N` already tagged for `base`; 1 if there is none."""
    pattern = _rc_tag(base)
    used = [int(m[1]) for t in tags if (m := pattern.match(t.strip()))]
    return max(used) + 1 if used else 1


def next_version(tags: list[str], base: str | None = None) -> str:
    resolved = base or next_base(tags)
    if not re.fullmatch(r"\d+\.\d+\.\d+", resolved):
        raise ValueError(f"{resolved!r} is not an X.Y.Z base version")
    return f"{resolved}-rc.{next_counter(tags, resolved)}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base",
        default=None,
        help="Override the X.Y.Z the candidate is cut towards (e.g. 0.9.3).",
    )
    args = parser.parse_args(argv)
    tags = sys.stdin.read().splitlines()
    print(next_version(tags, args.base or None))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
