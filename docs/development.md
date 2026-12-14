# Development guide

## Environment

- Windows + PowerShell is the primary environment; Python via `py -3` (3.14 tested), pytest.
- No Home Assistant is installed for tests: `tests/conftest.py` injects mock `homeassistant.*` modules. Only pure code (`widgets.py`, `backup_utils.py`, parts of `api.py`) is really exercised.
- Git: `$git = "$env:LOCALAPPDATA\Programs\Git\cmd\git.exe"`. The user's terminal needs a corporate proxy for pushes (see below). Every new terminal needs `$git` defined again.
- On a Linux runner (`python3 -m pytest -q tests`) the suite runs the same, with one trap worth knowing before you debug a red run. `requirements-test.txt` pins `pytest-homeassistant-custom-component`, which needs **Python ≥ 3.14** and therefore cannot be installed on a 3.13 interpreter — and it is not needed, because `tests/conftest.py` mocks Home Assistant anyway. What the suite really needs is `pytest`, **`aiohttp`** and **`pytest-asyncio`**. Both omissions fail loudly in a way that looks like a defect in this repo, so check the environment before reading the traceback:
  - 🪤 Without `aiohttp` the conftest mock stands in for it, `except aiohttp.ClientError` then catches a `MagicMock`, and the result is `TypeError: catching classes that do not inherit from BaseException` — an environment artefact that looks exactly like a broken error path in `api.py`. Measured 2026-11-30 with `pytest-asyncio` installed: **35 failed, 4 errors** — 19 in `test_error_handling.py`, 8 in `test_push_api.py`, 7 in `test_collection_retry.py`, and `test_tls.py`, which imports `aiohttp.web` outright and so cannot run at all. (27 failures on 2026-11-25; the number tracks the suite's growth, the files do not.)
  - 🪤 Without `pytest-asyncio` the config's `asyncio_mode = auto` has nothing implementing it, so async tests fail with *"async def functions are not natively supported"* and their fixtures error out on a finalizer assertion. Measured 2026-11-30: **4 failed, 4 errors** — 3 failures and all 4 errors in `test_tls.py`, plus one in `test_diagnostics.py`. Note the second file: the symptom is not confined to the obvious one, so do not read a short red list as "only the TLS tests are broken".

  `cryptography` is **not** needed, measured rather than assumed on 2026-11-30: `tls.py` fingerprints with `ssl` + `hashlib` and `test_tls.py` shells out to `openssl`. With `pytest`, `aiohttp` and `pytest-asyncio` and no `cryptography` the suite is green — **717 passed, 1 skipped** on Python 3.13.5 (2026-11-30; 547 passed on 2026-11-25, so expect this number to keep climbing).

  🪤 This is the **mocked-HA** run — the owner's-machine path, not CI. CI installs `requirements-test.txt`, where every `homeassistant.*` import is the real module, and §5 of `AGENTS.md` records failures that appear in exactly one of the two. A 3.13 interpreter cannot reproduce the CI side at all, so say which run you made.

## Tests and checks

```
py -3 -m pytest -q tests
py -3 -m compileall -q custom_components tools tests
```

Remove `__pycache__/` and `.pytest_cache/` afterwards (they are git-ignored but clutter the OneDrive folder).

| Test file | Covers |
|---|---|
| `tests/test_widgets.py` | classification with real URNs/datapoint types, binary-datapoint detection |
| `tests/test_backup.py` | password rule, filenames, pruning (`tmp_path`) |
| `tests/test_api.py` | classification of sample functions, live-data parsing |

Anything involving the config flow, scheduler, device/entity registries, services or HA backup hooks can only be verified in a real Home Assistant. Ask the user to test and to send the HA log (Settings → System → Logs → Download).

## Tools (run by hand on the user's machine, against a real controller)

```
py -3 tools\dump_controller.py <controller-ip>     # prompts for user and password
py -3 tools\probe_management.py <controller-ip>    # tests the management API, writes both backups
```

- `dump_controller.py` writes `wiser_dump_raw.json` (private) and `wiser_dump_anon.json`, then prints the classification summary using the integration's own `widgets.py`. It bypasses the corporate proxy for LAN access.
- `probe_management.py` writes `wiser_mgmt_probe.json` and `wiser_backup_*.bin` (all private, git-ignored).
- To re-classify an existing dump offline, load `tools/dump_controller.py` as a module and call `parse(raw)` (it stubs Home Assistant itself); run from the repo root.

## Manual test checklist (real HA + controller)

1. Add the integration: the "Controller backups" step appears; weak passwords are rejected; empty password skips backups.
2. With "create a backup right away" ticked, two ZIPs appear in `/config/wiser_backups/` and the **Last backup** sensor updates.
3. **Create backup** button and `wiser_for_knx.create_backup` service work; Configure shows the password/interval/keep options.
4. Lights and switches: control from HA, and from the Touch/wall switch (state updates within the polling interval); dimmers expose brightness.
5. A Home Assistant backup triggers a fresh controller backup; with the controller offline the HA backup still completes and a warning is logged.
6. Scheduled backups run at the configured interval and old files are pruned to "keep" per kind.
7. Restoring a ZIP in the Wiser web UI with the password (use a spare controller if possible; the integration itself never restores).

## Remote debugging on the user's Home Assistant (optional)

When the user enables the SSH add-on, an agent can inspect `/config` read-only (for example `ls /config/wiser_backups`, the deployed `manifest.json` version). Notes:
- Credentials are given by the user in the chat and must **never** be written to files, commits or docs; pass them via an environment variable and remove it afterwards. Recommend that the user rotates the password when debugging is finished.
- Windows `ssh.exe` cannot take a password non-interactively; use `paramiko` (`py -3 -m pip install --user paramiko`).
- The SSH user is not a supervisor user: `ha core logs` fails with "unauthorized", and HA OS keeps no `home-assistant.log`. Ask the user to download the log from Settings → System → Logs.
- Do not modify files in `/config`, restart HA or read backup contents without asking.

## Release process

1. Update code, `README.md` and, if needed, `AGENTS.md`/docs.
2. Bump `custom_components/wiser_for_knx/manifest.json` `version` (semver: features → minor, fixes → patch).
3. Run the checks above, commit with the Co-authored-by trailer, then `git tag -a vX.Y.Z -m vX.Y.Z`.
4. Push the branch **and** the tag: `git push && git push origin vX.Y.Z`. Either the user from their own terminal (`$git = "$env:LOCALAPPDATA\Programs\Git\cmd\git.exe"; & $git -c http.proxy=http://127.0.0.1:9000 push`) or an agent whose runtime supplies managed GitHub credentials.
5. **Publish the GitHub release for the tag. A pushed tag is not a release, and HACS reads releases.** Skipping this is why v0.8.0 was invisible in HACS for a day while both tags sat on GitHub. Either open `https://github.com/bartosekpetr/HomelYnk-HA/releases/new?tag=vX.Y.Z` in the browser tools (the user must be signed in), or — no `gh` CLI is installed — POST to `https://api.github.com/repos/bartosekpetr/HomelYnk-HA/releases` with a token. Use a **normal release**: a draft or a pre-release is hidden from HACS unless the user has turned on beta versions for this repository, and that is true of a `-beta.N` tag as well (v0.7.0-beta.1 and .2 were published as pre-releases and are therefore invisible by default).
6. Verify before telling the user it is ready: `GET /repos/bartosekpetr/HomelYnk-HA/releases/latest` must answer the new tag with `draft=false` and `prerelease=false`, and the `manifest.json` version at that tag must match it without the leading `v`.
7. In Home Assistant: HACS → Wiser for KNX → ⋮ → *Update information*, update, then **restart** Home Assistant.

HACS only offers updates when the tag, the published release and `manifest.json` version agree. If HACS installed from the `main` branch (shows a commit hash instead of a version), use ⋮ → *Redownload* and pick a release version.

## Release candidates (the nightly channel)

`.github/workflows/release-candidate.yml` publishes a **pre-release** `vX.Y.Z-rc.N` whenever `main` has moved in a way a user would install. It exists so a build can be tested on a controller other than the one it was written on — the gap this project has carried from the start, where every platform but `light`/`switch` has only ever run on one installation.

It does **not** replace the process above. A candidate is never promoted by itself: the rule that a build which has not reached a controller is not released still holds, and a stable cut is still the owner's explicit call, still a **normal** release, still on `main`.

**Two channels, one build.** The **public pre-release here** is the install path — it has to be, because HACS cannot install from a private repository at all (the token HACS obtains carries no scopes), so a private-only candidate would mean a hand-unzip or an unofficial "private HACS" integration on every test controller. The **private mirror `bartosekpetr/HomelYnk-HA-rc`** gets the same tag, zip and notes as the owner's own complete record of every candidate, plus an `rc` branch holding the newest one. It is written by the publisher and never read by it: a candidate is complete without it, and it is deliberately **not** pruned, because an archive that drops its oldest entries is not an archive.

🪤 **The mirror is fed agent-side, not by the publisher, and the workflow's own mirror step is expected to skip.** `GITHUB_TOKEN` is scoped to one repository and cannot write to another, so the publisher's mirror step needs a repository secret `RC_MIRROR_TOKEN` — a fine-grained PAT whose only permission is **Contents: read and write on `HomelYnk-HA-rc`**, with no access to this repo and none to the controller. The owner declined to mint it on 2026-12-02, because the agent's own managed credential already reaches every repository they own: that was measured rather than assumed (`GET /repos/bartosekpetr/HomelYnk-HA-rc` reports `admin` and `push`, and both existing candidates were back-filled through it the same morning). So the step emits a **notice** and skips, the public candidate publishes as normal, and the mirror is brought up to date afterwards. That credential cannot be used by CI even in principle: it is minted per invocation by a broker, never visible to the agent, and broad-scope where this step wants one repository.

**Bringing the mirror up to date by hand** (what the agent does, and what anyone with push on both repos can do). `scripts/mirror_backlog.py` answers *which* candidates are missing — give it the public tag list and the mirror's, and it prints the candidate tags present in the first and absent from the second, oldest first. It refuses to act on an empty public list, because a failed read of the releases API is an empty list rather than an empty channel, and it only ever adds: the mirror is never pruned, so a tag only the mirror still has is the channel working, not drift. For each tag it names: push the tag and force `rc` to the newest candidate's commit, create a **pre-release** on the mirror with the same notes under a short preamble saying what the repository is, then attach the public release's own `wiser_for_knx-<version>.zip` and `SHA256SUMS` — the published bytes, not a rebuild, so the archive and the install path cannot disagree. Verify by downloading the mirrored asset back and comparing its SHA-256 with the public one.

If the secret is ever added, that leg moves back into the run and wins: same build, same minute, no second actor. A mirror failure then turns the run red on purpose.

🪤 **The mirror receives this tree, `.github/` included, so both workflows carry a repository guard and it is load-bearing.** `candidate` runs only where `github.repository == 'bartosekpetr/HomelYnk-HA'`, and every `Validate` job skips on `bartosekpetr/HomelYnk-HA-rc`. Before the guard, `Validate` was red 25/25 there (the `hacs` job cannot validate a private repository) and the nightly publisher ran as far as the HACS gate and was stopped by nothing else. Do not "fix" that red with `ignore: hacs` on the mirror's copy: it would arm a second publisher.

**When a candidate is cut.** Nightly at 01:07 UTC (02:07 Europe/Prague in winter, 03:07 in summer — GitHub cron is UTC only), plus *Run workflow* by hand. All of the following must hold, and every answer comes out of the tag graph, so there is no state file to drift:

1. `main`'s tip is not already a release.
2. No candidate has been cut from this exact tree. A candidate commit's **first parent** is the commit it was cut from, which is how this is detected without a candidate version ever landing on `main`.
3. Something under `custom_components/` or `hacs.json` has changed since the **later** of the tree the last candidate was cut from and the newest **stable release** commit. A docs-only day publishes nothing.

A quiet night costs one checkout and stops before installing Python. `force: true` on a manual run overrides all three.

🪤 **Why gate 3 compares against the stable release too, since it is not obvious and it was wrong until 2026-12-02.** A stable cut bumps `manifest.json` on `main`, and that file lives under `custom_components/` — so for one night after every release, the diff against the last *candidate's* tree is non-empty with nothing in it but a version string. The publisher would then cut an `-rc.1` whose tree is byte-identical to the release it followed, and an installation with beta versions enabled would be offered it as "newer" with no product change in it. Taking the later of the two bounds is what makes "only when there are changes" mean the product rather than the version number. An earlier bound can only widen the diff, so this can never hide a real change — verified by simulating every decision path against the real tag graph, including a code change landing after a release.

**What the version means.** `X.Y.Z` is the next *minor* of the newest stable tag (`scripts/rc_version.py`), and `N` counts **tags**, not releases, so a pruned candidate's number is never reissued. It is a label, not a claim: nobody has decided that the next stable release is `X.Y.Z`. If the owner cuts a patch release after candidates for the next minor already exist, set the repository variable `RC_BASE_VERSION` (or the `base` input) so later candidates sort above it.

**Where the bump lives.** On the tagged commit only. `main` is never written to by CI — `git checkout --detach` runs before the bump, and only the tag is pushed, which is what keeps the commit reachable. The bump has to exist at all because HACS reads the repository tree at the tag and Home Assistant shows what `manifest.json` says; a tag whose manifest still read the last stable version would install as that version and be indistinguishable from it in the UI.

**The gates all re-run on the tree being published** — ruff, the suite, `compileall`, hassfest, HACS validation — rather than reading a green tick off an earlier `Validate` run. A scheduled run has no check-suite context worth trusting, and a candidate is the one artefact somebody installs.

🔴 **The gate this repo needs and the private sibling products do not: `scripts/check_no_house_data.py`.** This repository is public, so a release asset here is world-readable *permanently* and deleting it does not unpublish it. A candidate may therefore contain the product and nothing of an installation — no controller address, no MAC, no KNX group address, no credential, no diagnostics download. Two things enforce it and both must stay: the artefact is built with `git archive`, so only committed files can be in it, and the gate then reads what that produced, because a `.gitignore` entry is a filename gate and a filename gate cannot see a value pasted into a file this repo does commit. Run it by hand with `py -3 scripts/check_no_house_data.py custom_components` — note that it refuses a `.pyc`, so scan a `git archive` export rather than a working copy that has had the tests run in it.

🪤 **Do not set `zip_release` in `hacs.json`** to make the attached zip official. HACS would then require that asset on *every* release, including the hand-cut stable ones, which the process above does not produce. The zip is a convenience for installing without HACS; HACS itself reads the tree at the tag.

**Installing a candidate** (HACS → Wiser for KNX → ⋮ → *Redownload* → enable **Show beta versions** → pick the `-rc.N` → **restart** Home Assistant) is covered in each release's own notes, and in `README.md` for users. Without HACS, take `wiser_for_knx-<version>.zip` from either channel and `unzip -o` it into `config/custom_components/`. Public candidates are pruned to the newest 10; their tags are kept on purpose, so an old tag with no release behind it is housekeeping and not a fault.

## Conventions

- Minimal, surgical changes; comment only code that needs explanation.
- Entity unique ids: `wiser_for_knx_<entry_id>_<function_id>`; the backup sensor uses `..._last_backup`, and its suffix is how cleanup distinguishes it from stale sensors.
- Backup file names: `wiser_<host>_<system|project>_<YYYYMMDD_HHMMSS>.zip` in `<config>/wiser_backups/`.
- Options keys: `scan_interval`, `backup_password`, `backup_interval_hours` (0 = off, default 24), `backup_keep` (default 7).
