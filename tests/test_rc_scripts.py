"""Tests for the two pure helpers the release-candidate workflow leans on, and
for the one decision in that workflow that is not a Python helper at all.

`scripts/check_no_house_data.py` is the one gate in this repository whose job is
to stop something irreversible: a release asset on a public repo is world-readable
permanently, and deleting it does not unpublish it. So its tests are written the
way this project writes a measurement — the negative result is only worth having
once the instrument has been shown to produce a positive one, which is why every
shape it looks for is planted here and asserted to be found.

The last section drives the publisher's own "is there a candidate to cut?" shell
against a synthetic git repository. It is here because that step decides whether
something gets published and was the one part of the channel with no test behind
it — which is how it came to read a stable release's own `manifest.json` bump as
an installable change for a whole release cycle (fixed 2026-12-02, one slot
before it would have published a candidate identical to v0.10.0).
"""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from scripts.check_no_house_data import check, scan_text
from scripts.mirror_backlog import candidates, unmirrored
from scripts.rc_version import highest_stable, next_base, next_counter, next_version

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = REPO_ROOT / ".github" / "workflows" / "release-candidate.yml"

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


# --- the publisher's decision step ---------------------------------------------
#
# `release-candidate.yml`'s `decide` step answers the only question in this
# channel that can cause a publish, and it is shell rather than Python. So it is
# *driven* here instead of reimplemented: the script is lifted out of the
# workflow and run against a synthetic repository whose tag graph has the shapes
# the real one has. A reimplementation would pin this file's reading of the rule
# rather than the rule, which is the mistake AGENTS.md records twice.


def _git(lab: Path, *args: str, when: str | None = None) -> str:
    env = dict(os.environ)
    env["GIT_AUTHOR_NAME"] = "t"
    env["GIT_AUTHOR_EMAIL"] = "t@example.invalid"
    env["GIT_COMMITTER_NAME"] = "t"
    env["GIT_COMMITTER_EMAIL"] = "t@example.invalid"
    if when is not None:
        env["GIT_AUTHOR_DATE"] = when
        env["GIT_COMMITTER_DATE"] = when
    done = subprocess.run(
        [shutil.which("git"), *args],
        cwd=lab,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return done.stdout.strip()


def _decision_script() -> str:
    """Lift the `decide` step's shell out of the workflow, dedented."""
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.strip() == "id: decide":
            start = index
            break
    assert start is not None, "the decide step is gone from the workflow"
    run_at = None
    for index in range(start, len(lines)):
        if lines[index].strip() == "run: |":
            run_at = index
            break
    assert run_at is not None, "the decide step has no run block"
    indent = len(lines[run_at]) - len(lines[run_at].lstrip())
    body = []
    for line in lines[run_at + 1 :]:
        if line.strip() and len(line) - len(line.lstrip()) <= indent:
            break
        body.append(line[indent + 2 :] if line.strip() else "")
    script = "\n".join(body)
    assert "cut=true" in script, "the extracted block is not the decision"
    return script + "\n"


def _build_lab(lab: Path) -> dict[str, str]:
    """A repository shaped like this one, and the commits worth naming.

    In order: a released tree, a product change, a candidate cut from it as a
    detached manifest bump, a docs-only day, a stable release that bumps the
    manifest *on main*, another docs-only day, and a product change.
    """
    pkg = lab / "custom_components" / "wiser_for_knx"
    pkg.mkdir(parents=True)
    docs = lab / "docs"
    docs.mkdir()
    _git(lab, "init", "--quiet", "--initial-branch", "main")
    at = {}

    def commit(message: str, when: str) -> str:
        _git(lab, "add", "-A")
        _git(lab, "commit", "--quiet", "-m", message, when=when)
        return _git(lab, "rev-parse", "HEAD")

    def manifest(version: str) -> None:
        (pkg / "manifest.json").write_text(f'{{"version": "{version}"}}\n')

    manifest("0.1.0")
    (pkg / "datapoints.py").write_text("ROLES = {}\n")
    (docs / "development.md").write_text("one\n")
    at["released"] = commit("the 0.1.0 tree", "2026-01-01T00:00:00Z")
    _git(lab, "tag", "v0.1.0")

    (pkg / "datapoints.py").write_text("ROLES = {'a': 1}\n")
    at["code"] = commit("a product change", "2026-01-02T00:00:00Z")

    # The candidate. Its FIRST PARENT being the tree it was cut from is the
    # whole of the detection, and the bump is not on any branch - so this has
    # to be built detached, exactly as the workflow builds it.
    _git(lab, "checkout", "--detach", "--quiet", at["code"])
    manifest("0.2.0-rc.1")
    at["candidate"] = commit("Release candidate 0.2.0-rc.1", "2026-01-03T00:00:00Z")
    _git(lab, "tag", "v0.2.0-rc.1")
    _git(lab, "checkout", "--quiet", "main")

    (docs / "development.md").write_text("two\n")
    at["docs"] = commit("docs only", "2026-01-04T00:00:00Z")

    # The stable cut. docs/development.md's process bumps manifest.json on main,
    # and that file lives under custom_components - which is the trap below.
    manifest("0.2.0")
    at["release"] = commit("Release v0.2.0", "2026-01-05T00:00:00Z")
    _git(lab, "tag", "v0.2.0")

    (docs / "development.md").write_text("three\n")
    at["docs_after"] = commit("docs after the release", "2026-01-06T00:00:00Z")

    (pkg / "datapoints.py").write_text("ROLES = {'a': 1, 'b': 2}\n")
    at["code_after"] = commit("a product change after it", "2026-01-07T00:00:00Z")
    return at


@pytest.fixture
def publisher(tmp_path):
    """`(commits, decide)` - `decide(head)` runs the workflow's own shell."""
    if shutil.which("bash") is None or shutil.which("git") is None:
        pytest.skip("the decide step is shell and needs bash and git")
    lab = tmp_path / "repo"
    lab.mkdir()
    at = _build_lab(lab)
    script = tmp_path / "decide.sh"
    script.write_text(_decision_script(), encoding="utf-8")
    answers = tmp_path / "github_output"

    def decide(head: str, force: bool = False) -> dict[str, str]:
        _git(lab, "checkout", "--detach", "--quiet", head)
        answers.write_text("")
        env = dict(os.environ)
        env["GITHUB_OUTPUT"] = str(answers)
        env["FORCE"] = "true" if force else "false"
        done = subprocess.run(
            [shutil.which("bash"), str(script)],
            cwd=lab,
            env=env,
            capture_output=True,
            text=True,
        )
        assert done.returncode == 0, done.stderr
        answer = {}
        for line in answers.read_text().splitlines():
            if "=" in line:
                key, value = line.split("=", 1)
                answer[key] = value
        answer["log"] = done.stdout
        return answer

    return at, decide


def test_a_stable_release_does_not_schedule_a_candidate_of_itself(publisher):
    """The regression this section exists for, and it published nothing only
    because it was caught one slot early (2026-12-02).

    A stable cut bumps `manifest.json` on `main`. Compared against the last
    *candidate's* tree alone, that bump is a change under `custom_components`
    with no product in it, so the night after every release used to answer CUT
    and would have published an `-rc.1` byte-identical to the release.
    """
    at, decide = publisher
    answer = decide(at["docs_after"])
    assert answer["cut"] == "false", answer["log"]
    # The notice names the bound that was used, which is the real assertion:
    # the release, not the older candidate's tree.
    assert at["release"][:7] in answer["log"], answer["log"]


def test_a_product_change_after_a_stable_release_still_cuts(publisher):
    # The other half of the fix: a later bound must not hide a real change.
    at, decide = publisher
    answer = decide(at["code_after"])
    assert answer["cut"] == "true", answer["log"]
    assert answer["changed_since"] == at["release"]


def test_a_docs_only_day_publishes_nothing(publisher):
    at, decide = publisher
    answer = decide(at["docs"])
    assert answer["cut"] == "false", answer["log"]
    # Here the candidate's tree is the later of the two bounds and still wins.
    assert at["code"][:7] in answer["log"], answer["log"]


def test_a_tree_a_candidate_already_covers_publishes_nothing(publisher):
    at, decide = publisher
    answer = decide(at["code"])
    assert answer["cut"] == "false", answer["log"]
    assert "v0.2.0-rc.1 was already cut" in answer["log"], answer["log"]


def test_a_tip_that_is_already_released_publishes_nothing(publisher):
    at, decide = publisher
    answer = decide(at["release"])
    assert answer["cut"] == "false", answer["log"]
    assert "already released" in answer["log"], answer["log"]


def test_force_overrides_every_gate(publisher):
    at, decide = publisher
    for name in ("code", "docs", "release", "docs_after"):
        answer = decide(at[name], force=True)
        assert answer["cut"] == "true", (name, answer["log"])


# --- which candidates the private mirror is missing -------------------------
#
# The mirror leg runs agent-side rather than in CI (the owner declined to mint a
# PAT on 2026-12-02; see `scripts/mirror_backlog.py`), so its decision has no
# workflow around it to constrain it. That makes these the only thing standing
# between a mis-read of two tag lists and either a backlog of everything or a
# silent gap in the owner's archive.


def test_only_candidate_tags_are_mirrored():
    # A stable release, a beta and a plain branch name are all somebody else's.
    tags = ["v0.10.0", "v0.9.0-beta.1", "v0.10.0-rc.1", "rc", "v0.8.1-beta.1"]
    assert candidates(tags) == ["v0.10.0-rc.1"]


def test_candidates_sort_by_version_not_by_string():
    # The string order puts rc.10 before rc.2, which would mirror them in an
    # order that leaves `rc` on an older tree than the newest candidate.
    tags = ["v0.10.0-rc.2", "v0.10.0-rc.10", "v0.9.0-rc.1", "v0.10.0-rc.1"]
    assert candidates(tags) == [
        "v0.9.0-rc.1",
        "v0.10.0-rc.1",
        "v0.10.0-rc.2",
        "v0.10.0-rc.10",
    ]


def test_the_real_backlog_of_2026_12_02():
    # The two candidates that existed when the owner declined the PAT, against a
    # mirror that held neither. Both were back-filled by hand that morning.
    public = ["v0.9.2", "v0.10.0", "v0.10.0-rc.1", "v0.10.0-rc.2"]
    assert unmirrored(public, []) == ["v0.10.0-rc.1", "v0.10.0-rc.2"]


def test_a_mirror_that_is_up_to_date_has_no_backlog():
    public = ["v0.10.0", "v0.10.0-rc.1", "v0.10.0-rc.2"]
    mirror = ["v0.10.0-rc.1", "v0.10.0-rc.2"]
    assert unmirrored(public, mirror) == []


def test_an_empty_public_list_mirrors_nothing():
    # A failed or unauthenticated read of the releases API is an empty list, not
    # an empty channel. Acting on it is how a read failure becomes a decision.
    assert unmirrored([], ["v0.10.0-rc.1"]) == []
    assert unmirrored([], []) == []


def test_a_candidate_only_the_mirror_still_has_is_not_drift():
    # The public list is pruned to the newest few and the mirror never is, so
    # this is the channel working. It must not read as something to reconcile.
    public = ["v0.10.0", "v0.10.0-rc.3"]
    mirror = ["v0.10.0-rc.1", "v0.10.0-rc.2", "v0.10.0-rc.3"]
    assert unmirrored(public, mirror) == []


def test_a_leading_v_does_not_make_a_tag_look_unmirrored():
    # The releases API reports `tag_name` and `git tag --list` reports a ref; if
    # one of them ever drops the `v` the backlog must not double every entry.
    assert unmirrored(["v0.10.0-rc.1"], ["0.10.0-rc.1"]) == []
    # And the tag is returned as it was given, because that is what gets pushed.
    assert unmirrored(["0.11.0-rc.1"], []) == ["0.11.0-rc.1"]


def test_the_backlog_script_runs_as_a_command(tmp_path):
    public = tmp_path / "public.txt"
    mirror = tmp_path / "mirror.txt"
    public.write_text("v0.10.0\nv0.10.0-rc.1\nv0.10.0-rc.2\n", encoding="utf-8")
    mirror.write_text("v0.10.0-rc.1\n", encoding="utf-8")
    result = subprocess.run(
        ["python3", "-m", "scripts.mirror_backlog", str(public), str(mirror)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.split() == ["v0.10.0-rc.2"]
