"""Tests for the two pure helpers the release-candidate workflow leans on.

`scripts/check_no_house_data.py` is the one gate in this repository whose job is
to stop something irreversible: a release asset on a public repo is world-readable
permanently, and deleting it does not unpublish it. So its tests are written the
way this project writes a measurement — the negative result is only worth having
once the instrument has been shown to produce a positive one, which is why every
shape it looks for is planted here and asserted to be found.
"""

import shutil
import subprocess
from pathlib import Path

from scripts.check_no_house_data import check, scan_text
from scripts.rc_version import highest_stable, next_base, next_counter, next_version

REPO_ROOT = Path(__file__).resolve().parent.parent

# The tag list of this repository as of v0.9.2, stable and pre-release mixed.
REAL_TAGS = [
    "v0.5.1",
    "v0.6.0",
    "v0.7.0-beta.1",
    "v0.7.0-beta.2",
    "v0.8.0",
    "v0.8.0-beta.1",
    "v0.8.0-beta.2",
    "v0.8.1-beta.1",
    "v0.9.0",
    "v0.9.0-beta.1",
    "v0.9.1",
    "v0.9.2",
]


# --- the next candidate version ------------------------------------------------


def test_the_next_candidate_is_a_minor_past_the_newest_stable_tag():
    assert next_version(REAL_TAGS) == "0.10.0-rc.1"


def test_a_pre_release_tag_never_raises_the_base_on_its_own():
    # v0.9.0-beta.1 existed before v0.9.0 did. If a pre-release counted as a
    # stable tag the base would run away from the releases actually cut.
    assert next_base(["v0.8.0", "v0.9.0-beta.1"]) == "0.9.0"


def test_versions_are_compared_as_numbers_and_not_as_text():
    # The trap this pins: sorted as text, "0.9.2" is greater than "0.10.0", so a
    # lexicographic implementation would cut 0.10.0-rc.N again for a tree that is
    # past 0.10.0 and hand the same version to a second tree.
    assert highest_stable(["v0.9.2", "v0.10.0"]) == (0, 10, 0)
    assert next_version(["v0.9.2", "v0.10.0"]) == "0.11.0-rc.1"


def test_the_counter_steps_past_the_highest_tag_not_the_number_of_tags():
    # Candidates are pruned to the newest few and their *tags* are kept on
    # purpose, so rc.2 and rc.3 can have no release behind them. Counting
    # releases, or counting tags, would reissue rc.5 for a different tree.
    assert next_counter(["v0.10.0-rc.1", "v0.10.0-rc.5"], "0.10.0") == 6
    assert next_version(["v0.9.2", "v0.10.0-rc.1", "v0.10.0-rc.5"]) == "0.10.0-rc.6"


def test_a_counter_is_per_base_version():
    tags = ["v0.9.2", "v0.10.0-rc.1", "v0.10.0-rc.2"]
    assert next_version(tags, "0.11.0") == "0.11.0-rc.1"


def test_the_base_can_be_overridden_for_a_patch_release():
    # The escape hatch for the one case the minor guess gets wrong: the owner
    # cutting 0.9.3 after candidates for 0.10.0 exist.
    assert next_version(REAL_TAGS, "0.9.3") == "0.9.3-rc.1"


def test_a_repository_with_no_release_starts_at_the_first_version_it_could_ship():
    assert next_version([]) == "0.1.0-rc.1"


def test_a_base_that_is_not_a_version_is_refused():
    try:
        next_version(REAL_TAGS, "0.10")
    except ValueError:
        return
    raise AssertionError("a malformed --base must not produce a tag")


def test_blank_lines_in_the_tag_list_are_ignored():
    # `git tag --list` piped through a shell can arrive with a trailing newline.
    assert next_version(["v0.9.2", "", "  "]) == "0.10.0-rc.1"


# --- the house-data gate -------------------------------------------------------
#
# Every shape below is one the measured history of this project says is real,
# and each is asserted to be *found*. A gate whose only evidence is that it
# passed has not been shown to be able to fail.


def test_a_controller_address_is_found():
    findings = scan_text('HOST = "192.168.0.68"', "leak.py")
    assert any("IPv4" in f for f in findings), findings


def test_loopback_and_the_any_address_are_configuration_not_a_house():
    assert scan_text('HOST = "127.0.0.1"', "ok.py") == []
    assert scan_text('BIND = "0.0.0.0"', "ok.py") == []


def test_a_version_string_is_not_read_as_an_address():
    # Four dot-separated numbers are an address; three are a version, and an
    # octet over 255 is neither.
    assert scan_text('"homeassistant": "2024.12.0"', "hacs.json") == []
    assert scan_text('RUFF = "0.17.3"', "ok.py") == []
    assert scan_text('BUILD = "2026.11.30.1"', "ok.py") == []


def test_both_forms_of_a_unit_address_are_found():
    assert scan_text('MAC = "00:0c:c6:aa:bb:cc"', "leak.py")
    assert scan_text('MAC = "00-0C-C6-AA-BB-CC"', "leak.py")
    # The bare 12-hex form behind this hardware's own three dhcp OUIs. The
    # matchers in manifest.json are six hex digits and a `*`, so they stay clean.
    assert scan_text('UNIT = "000CC6AABBCC"', "leak.py")
    assert scan_text('{"macaddress": "000CC6*"}', "manifest.json") == []


def test_a_group_address_is_found_and_a_date_is_not():
    assert scan_text('GA = "1/2/3"', "leak.py")
    assert scan_text('GA = "32/7/11"', "leak.py")
    # Dates in this repo are ISO, and a path is not an address.
    assert scan_text("# measured 2026-11-30", "ok.py") == []
    assert scan_text('PATH = "custom_components/wiser_for_knx/plan.py"', "ok.py") == []


def test_a_real_backup_password_cannot_slip_through():
    # The controller's own rule is >= 8 with an upper-case letter, a lower-case
    # letter and a digit, so a password it would accept always matches.
    assert scan_text('BACKUP_PASSWORD = "Wiser2026"', "leak.py")
    assert scan_text('{"password": "Hunter2xy"}', "leak.json")


def test_the_strings_this_repo_legitimately_ships_do_not_trip_the_gate():
    # This is the finding the first run of the gate produced, and the reason the
    # credential rule excludes whitespace: the sentence describing the password
    # rule satisfies the rule it describes, and it is shipped under a key whose
    # name ends in `password`.
    prose = (
        '"invalid_backup_password": "The backup password must have at least 8 '
        'characters, with an uppercase letter, a lowercase letter and a digit."'
    )
    assert scan_text(prose, "strings.json") == []
    assert scan_text('"password": "Password"', "strings.json") == []
    assert scan_text('CONF_BACKUP_PASSWORD = "backup_password"', "const.py") == []


def test_a_push_callback_secret_is_found_and_an_identifier_is_not():
    # `secrets.token_urlsafe(32)` is 43 characters of opaque base64url. The
    # controller keeps that key in clear, so it must never be in an artefact.
    assert scan_text('SECRET = "k7Jq2mZx9bPvR4tLyW8sNc1dEfGh5aQi0uYbT3"', "leak.py")
    # A long readable identifier is code.
    assert scan_text('NAME = "CONCENTRATION_MICROGRAMS_PER_CUBIC_METER"', "ok.py") == []


def test_a_file_that_is_data_rather_than_code_is_refused(tmp_path):
    (tmp_path / "wiser_for_knx").mkdir()
    (tmp_path / "wiser_for_knx" / "const.py").write_text("DOMAIN = 'wiser_for_knx'\n")
    (tmp_path / "wiser_for_knx" / "api.cpython-314.pyc").write_bytes(b"\x00\x01")
    (tmp_path / "wiser_dump_2026.json").write_text("{}")
    (tmp_path / "home-assistant_wiser_diagnostics.json").write_text("{}")
    (tmp_path / "wiser_backup_system.bin").write_bytes(b"PK\x03\x04")

    findings = check([tmp_path])
    for name in (
        "api.cpython-314.pyc",
        "wiser_dump_2026.json",
        "home-assistant_wiser_diagnostics.json",
        "wiser_backup_system.bin",
    ):
        assert any(name in f for f in findings), (name, findings)
    assert not any("const.py" in f for f in findings), findings


def test_a_scan_that_found_no_files_is_a_failure_and_not_a_pass(tmp_path):
    # The lesson from this project's own withdrawn measurements: an instrument
    # that cannot see anything agrees with whatever you expected.
    assert check([tmp_path / "nothing-here"]), "an empty scan must not report clean"


def test_the_tree_this_repository_would_publish_is_clean_today():
    """The gate, run against the real artefact rather than a fixture.

    `git archive` is how the workflow builds the asset, so this scans exactly the
    committed files and nothing else — which is the point, because the working
    copy carries `__pycache__` that the artefact never can, and running the test
    suite is itself what creates it.
    """
    git = shutil.which("git")
    assert git, "git is needed to enumerate the committed artefact"
    tracked = subprocess.run(
        [git, "ls-files", "-z", "custom_components"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    paths = [REPO_ROOT / p for p in tracked.split("\0") if p]
    assert paths, "custom_components has no tracked files"
    assert check(paths) == []


def test_a_redacted_ha_diagnostics_download_is_refused(tmp_path):
    """SMA-334: HA names it `config_entry-<domain>-<id>.json`, with no "diagnostics"
    in it, and a redacted one has none of the shapes the content scan looks for."""
    pkg = tmp_path / "wiser_for_knx"
    pkg.mkdir()
    (pkg / "manifest.json").write_text('{"domain": "wiser_for_knx"}')
    assert check([tmp_path]) == []
    rooms = ", ".join(f'"light.room_{i}"' for i in range(12))
    (pkg / "config_entry-wiser_for_knx-0123abcd.json").write_text(
        '{"entities": [' + rooms + '], "host": "**REDACTED**"}'
    )
    assert any("config_entry-wiser_for_knx" in f for f in check([tmp_path]))


def test_json_outside_the_allowlist_and_entity_id_dumps_are_refused(tmp_path):
    pkg = tmp_path / "wiser_for_knx"
    (pkg / "translations").mkdir(parents=True)
    (pkg / "translations" / "cs.json").write_text("{}")
    (pkg / "notes.json").write_text('{"a": 1}')
    findings = check([tmp_path])
    assert len(findings) == 1 and "notes.json" in findings[0]
    (pkg / "notes.json").unlink()
    ids = " ".join(f"sensor.s{i}" for i in range(11))
    (pkg / "services.yaml").write_text(f"# {ids}\n")
    assert any("distinct entity IDs" in f for f in check([tmp_path]))
