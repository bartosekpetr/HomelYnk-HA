"""Which published candidates are missing from the private mirror.

Reads two tag lists and prints the candidate tags that exist in the first and
not the second, oldest first, one per line. Pure: no network, no git, no Home
Assistant, so `tests/test_rc_scripts.py` can exercise every branch and a person
can run it by hand against two `git tag --list` outputs.

**Why this is a script and not CI.** The publisher workflow mirrors a candidate
itself when the repository secret `RC_MIRROR_TOKEN` is set, because `GITHUB_TOKEN`
is scoped to one repository and cannot write to another. The owner declined to
mint that PAT on 2026-12-02 -- their agent's own managed credential already
reaches every repository they own, which was verified rather than assumed (admin
and push on `HomelYnk-HA-rc`). That credential is minted per invocation by a
broker and is never visible to the agent, so it cannot be pasted into an Actions
secret, and it would be the wrong thing to paste there anyway: it is broad-scope
and platform-managed, where the workflow wants one repository and nothing else.
So the mirror leg runs agent-side, after the fact, and this is the decision it
makes. The workflow's own leg is left in place and still wins if the secret ever
appears -- then this answers an empty list, which is the same answer as "nothing
to do".

Two rules are encoded here because both are easier to argue about with a test
than in a routine's prose.

**An empty public list mirrors nothing.** A failed or unauthenticated read of the
releases API is an empty list, not an empty channel, and the mirror is the
owner's complete record: acting on a read that knows no tags is how a backlog of
everything, or a prune of everything, gets proposed. This repository has already
paid for that lesson once, in the device-removal hook that refuses an empty
exported set.

**The mirror is never pruned, so this only ever adds.** Public candidates are
pruned to the newest few and the mirror deliberately keeps every one it was ever
given, so a tag present only in the mirror is the channel working as designed and
must never be read as drift.
"""

from __future__ import annotations

import argparse
import re
import sys

# `v1.2.3-rc.4`, with or without the `v`. A stable tag, a beta and anything else
# is not this channel's and is not mirrored by it.
_CANDIDATE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)-rc\.(\d+)$")


def candidate_order(tag: str) -> tuple[int, int, int, int] | None:
    """Sort key for a candidate tag, or None if `tag` is not one."""
    match = _CANDIDATE.match(tag.strip())
    if match is None:
        return None
    major, minor, patch, counter = match.groups()
    return (int(major), int(minor), int(patch), int(counter))


def candidates(tags: list[str]) -> list[str]:
    """The candidate tags in `tags`, oldest first, duplicates collapsed.

    Normalises away a leading `v` for comparison but returns the tag as given,
    because that is what has to be fetched and created.
    """
    seen: dict[tuple[int, int, int, int], str] = {}
    for tag in tags:
        key = candidate_order(tag)
        if key is not None:
            seen.setdefault(key, tag.strip())
    return [seen[key] for key in sorted(seen)]


def unmirrored(public_tags: list[str], mirror_tags: list[str]) -> list[str]:
    """Candidates published publicly and absent from the mirror, oldest first.

    Oldest first so a caller that walks the list in order leaves the mirror's
    `rc` branch sitting on the newest candidate, which is what that branch is
    for.
    """
    published = candidates(public_tags)
    if not published:
        # See the module docstring: an empty read is not an empty channel.
        return []
    have = {candidate_order(tag) for tag in candidates(mirror_tags)}
    return [tag for tag in published if candidate_order(tag) not in have]


def _read_tags(path: str) -> list[str]:
    if path == "-":
        return sys.stdin.read().splitlines()
    with open(path, encoding="utf-8") as handle:
        return handle.read().splitlines()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "public",
        help="file holding the public repository's tags, one per line, or - for stdin",
    )
    parser.add_argument(
        "mirror",
        help="file holding the mirror's tags, one per line, or - for stdin",
    )
    args = parser.parse_args(argv)

    for tag in unmirrored(_read_tags(args.public), _read_tags(args.mirror)):
        print(tag)
    return 0


if __name__ == "__main__":  # pragma: no cover - exercised by hand and by the routine
    raise SystemExit(main())
