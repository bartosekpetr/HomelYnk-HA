"""Refuse to publish a release artefact that carries anything of an installation.

🔴 Why this exists, and why it is a gate rather than a note. This repository is
**public**, so a release asset here is world-readable permanently and deleting it
does not unpublish it -- the objects stay fetchable. The owner settled on
2026-11-30 that public products publish their candidates on their own public
repo, with the consequence that a candidate may contain the product and *nothing
of the house*: no controller address, no MAC, no group address, no credential, no
diagnostics download. The sibling products that publish to private repos never
needed this check, which is exactly why copying a workflow across can lose it.

The substantive protection is structural and lives in the workflow, not here: the
artefact is built with `git archive`, so only committed files can ever be in it
and an untracked dump or a `__pycache__` cannot be swept in. This script is the
second line -- it checks the *content* of what that produced, because
`AGENTS.md` §5 records the way this family of repositories actually leaks:
a `.gitignore` entry is a filename gate, and a filename gate cannot see a secret
pasted into a file the repo does commit.

So the checks here are deliberately few and precise rather than broad. A gate
that cries wolf on a version string gets ignored, and an ignored gate is worse
than no gate: `validate.yml` already carries that lesson in its `ignore: topics`
comment. Everything below is at zero findings against the tree as committed, and
each pattern is one the measured history of this project says is a real shape:

* an IPv4 literal -- the 2026-11-24 sweep found the owner's real controller
  address in two tests and two tools, and replaced it with a placeholder;
* a MAC, including the bare 12-hex form behind this hardware's own three OUIs,
  because `flashsys/Network/Interfaces` hands the unit's MAC out on a plain read;
* a KNX group address, which is what a *house* looks like in this data (the
  project's own scratch objects were `32/7/*`, and the owner's are not);
* a credential-shaped literal, matched against the controller's own password
  rule (>= 8 with an upper-case letter, a lower-case letter and a digit) so that
  the UI labels `"password": "Password"` this repo legitimately ships do not trip
  it while a real backup password cannot slip past;
* a long opaque token, which is the shape of the push callback `secret`
  (`secrets.token_urlsafe(32)`), a signing key the controller keeps in clear;
* a file that is not code -- a diagnostics download, a dump, a backup ZIP. This
  is where entity ids and room names would actually live. There is no useful
  line-level check for an entity id in a tree whose own modules are called
  `sensor.py` and `cover.py`, so the file gate is the one that earns its keep.

Pure: standard library only, no Home Assistant, no network. Run it by hand with

    py -3 scripts/check_no_house_data.py custom_components
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Iterator
from pathlib import Path

# Only these may be in the published artefact. Anything else is either data or
# something nobody has thought about, and both are reasons to stop.
ALLOWED_SUFFIXES = frozenset({".py", ".json", ".yaml", ".yml", ".svg", ".png"})

# Names that must never be packaged. The first five are this repo's own
# never-commit list from AGENTS.md §2; the rest are the artefacts a person
# downloads out of Home Assistant or the controller and leaves lying about.
FORBIDDEN_NAMES = (
    re.compile(r"^wiser_dump_.*\.json$", re.I),
    re.compile(r"^wiser_backup_.*\.bin$", re.I),
    re.compile(r"^wiser_mgmt_probe.*\.json$", re.I),
    re.compile(r"^touch_backup.*\.json$", re.I),
    re.compile(r"^live_.*\.json$", re.I),
    re.compile(r".*diagnostics.*\.json$", re.I),
    # Home Assistant names a diagnostics download `config_entry-<domain>-<id>.json`
    # (`DiagnosticsType.CONFIG_ENTRY`), with no "diagnostics" in it. SMA-334.
    re.compile(r"^(config_entry|device)-.*\.json$", re.I),
    re.compile(r"^ha_binding\.json$", re.I),
    re.compile(r".*\.(zip|bin|pem|crt|key|p12|pfx|sqlite|db)$", re.I),
)

# The only JSON the product ships. Allowlisted rather than merely suffix-allowed,
# because a *redacted* diagnostics download carries none of the shapes the content
# scan looks for and all of the house's labels. `translations/*.json` is allowed by
# directory so a new language does not need a code change here.
ALLOWED_JSON_NAMES = frozenset({"manifest.json", "strings.json", "hacs.json"})
ALLOWED_JSON_DIRS = frozenset({"translations"})

# A data file listing many entity ids is an export of an instance. The shipped
# strings legitimately mention a handful of domains, so the bar is a count.
ENTITY_ID_LIMIT = 10
_ENTITY_ID = re.compile(
    r"\b(?:light|switch|sensor|binary_sensor|cover|climate|lock|select|number|button|"
    r"scene|fan|update|device_tracker)\.[a-z0-9_]*[a-z0-9]\b"
)
_DATA_SUFFIXES = frozenset({".json", ".yaml", ".yml"})

# Content scanning is skipped for these: they are not text, and the file and
# name gates above already cover them.
BINARY_SUFFIXES = frozenset({".png"})

_IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
# Loopback and the any-address are configuration vocabulary rather than somebody's
# LAN. Every other literal has to be a placeholder, and a placeholder belongs in a
# doc or a test, not in the shipped integration.
ALLOWED_IPV4 = frozenset({"127.0.0.1", "0.0.0.0", "255.255.255.255"})

_MAC_SEPARATED = re.compile(r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b")
# The three OUIs in `manifest.json`'s own dhcp matchers. The matchers are six hex
# digits and a `*`; six hex digits followed by six more is a whole unit address.
_MAC_BARE = re.compile(r"\b(?:000CC6|000054|E04F43)[0-9A-Fa-f]{6}\b", re.I)

# `main/middle/group`, KNX's three-level address. Bounded on both sides so a
# date, a fraction or a path cannot match.
_GROUP_ADDRESS = re.compile(r"(?<![\w./])\d{1,2}/\d{1,2}/\d{1,3}(?![\w./])")

_CREDENTIAL = re.compile(
    r"(?i)(?:password|passwd|secret|token|api[_-]?key|credential)[\"']?\s*[:=]\s*[\"']([^\"']+)[\"']"
)
_OPAQUE_TOKEN = re.compile(r"[\"'`]([A-Za-z0-9_\-]{32,})[\"'`]")


def _looks_like_a_controller_password(value: str) -> bool:
    """The controller's own rule: >= 8 chars with upper, lower and a digit.

    Matching the rule rather than guessing at entropy is what keeps the UI labels
    this repo ships (`"password": "Password"`, `"backup_password"`) out of the
    findings while making a real backup password impossible to commit: the
    controller will not accept one that does not match.

    The two further conditions are what the first run of this gate taught, and
    they are the reason it is usable: `strings.json` legitimately ships the
    sentence *"The backup password must have at least 8 characters, with an
    uppercase letter, a lowercase letter and a digit"* under a key ending in
    `password`, and that sentence satisfies the rule it describes. A credential
    literal is short and has no whitespace in it; the message explaining the
    credential rule is long and is prose. Without this, the gate fails on every
    run, and a gate that fails on every run is one nobody reads.
    """
    return (
        8 <= len(value) <= 64
        and not any(c.isspace() for c in value)
        and any(c.isupper() for c in value)
        and any(c.islower() for c in value)
        and any(c.isdigit() for c in value)
    )


def _looks_like_a_signing_key(value: str) -> bool:
    """A long opaque run with no word in it -- the shape of `token_urlsafe(32)`.

    A 32-character literal that is a readable identifier (`CONCENTRATION_...`,
    `async_setup_plan_entities`) is code; one that mixes cases and digits with no
    separator is a key.
    """
    return (
        len(value) >= 32
        and any(c.isdigit() for c in value)
        and any(c.isupper() for c in value)
        and any(c.islower() for c in value)
        and "_" not in value
    )


def scan_text(text: str, where: str) -> list[str]:
    """Every finding in one file's text, as human-readable lines."""
    findings: list[str] = []
    for number, line in enumerate(text.splitlines(), start=1):
        at = f"{where}:{number}"
        for match in _IPV4.finditer(line):
            address = match.group(0)
            octets = address.split(".")
            if address in ALLOWED_IPV4 or any(int(o) > 255 for o in octets):
                # Out-of-range octets are a version string or an OID, not an address.
                continue
            findings.append(f"{at}: IPv4 address {address!r}")
        for match in _MAC_SEPARATED.finditer(line):
            findings.append(f"{at}: MAC address {match.group(0)!r}")
        for match in _MAC_BARE.finditer(line):
            findings.append(f"{at}: controller MAC {match.group(0)!r}")
        for match in _GROUP_ADDRESS.finditer(line):
            findings.append(f"{at}: KNX group address {match.group(0)!r}")
        for match in _CREDENTIAL.finditer(line):
            value = match.group(1)
            if _looks_like_a_controller_password(value):
                findings.append(
                    f"{at}: a credential-shaped literal assigned to a "
                    f"password/secret field ({len(value)} chars, not quoted here)"
                )
        for match in _OPAQUE_TOKEN.finditer(line):
            if _looks_like_a_signing_key(match.group(1)):
                findings.append(
                    f"{at}: a {len(match.group(1))}-character opaque token literal "
                    "(the push callback secret has this shape)"
                )
    return findings


def _files(roots: list[Path]) -> Iterator[Path]:
    for root in roots:
        if root.is_file():
            yield root
        else:
            for path in sorted(root.rglob("*")):
                if path.is_file():
                    yield path


def check(roots: list[Path]) -> list[str]:
    """Every finding across `roots`. Empty means the artefact is publishable."""
    findings: list[str] = []
    seen = 0
    for path in _files(roots):
        seen += 1
        name = path.name
        for pattern in FORBIDDEN_NAMES:
            if pattern.match(name):
                findings.append(f"{path}: a file of this name must never be published")
                break
        if path.suffix.lower() not in ALLOWED_SUFFIXES:
            findings.append(
                f"{path}: suffix {path.suffix or '(none)'!r} is not one of "
                f"{sorted(ALLOWED_SUFFIXES)} -- a candidate carries code, not data"
            )
            continue
        if (
            path.suffix.lower() == ".json"
            and name.lower() not in ALLOWED_JSON_NAMES
            and path.parent.name not in ALLOWED_JSON_DIRS
        ):
            findings.append(
                f"{path}: JSON file outside the allowlist "
                f"{sorted(ALLOWED_JSON_NAMES)} and translations/ -- a candidate "
                "carries code, not data"
            )
            continue
        if ".storage" in path.parts:
            findings.append(f"{path}: inside a Home Assistant .storage directory")
            continue
        if path.suffix.lower() in BINARY_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append(f"{path}: not UTF-8 text, so its content cannot be checked")
            continue
        findings.extend(scan_text(text, str(path)))
        if path.suffix.lower() in _DATA_SUFFIXES:
            ids = set(_ENTITY_ID.findall(text))
            if len(ids) > ENTITY_ID_LIMIT:
                findings.append(
                    f"{path}: {len(ids)} distinct entity IDs in a data file "
                    "-- this looks like an export of an instance"
                )
    if not seen:
        # A gate that passes because it looked at nothing is the failure mode this
        # project has been bitten by: prove the instrument can see something.
        findings.append(f"no files found under {[str(r) for r in roots]}")
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "paths", nargs="+", type=Path, help="Files or directories to scan."
    )
    args = parser.parse_args(argv)
    findings = check(args.paths)
    if findings:
        print(
            "This tree must not be published: it carries installation data.",
            file=sys.stderr,
        )
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        print(
            "\nNothing above is a style nit. Each line is a value that would be "
            "world-readable forever once a release asset exists.",
            file=sys.stderr,
        )
        return 1
    print(f"no installation data in {[str(p) for p in args.paths]}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
