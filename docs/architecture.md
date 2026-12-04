# Architecture

Diagram current as of `ea2fa56` — 2026-12-04. Kept current by the diagram-upkeep routine
(SMA-250, SMA-339, SMA-303, SMA-361, SMA-396, SMA-419). Range checked: `d3d346f..ea2fa56`. **No
component was added and none moved** — one existing decision changed direction: `55fc826` made a
cumulative energy meter take its unit from the controller instead of from a role. Its own follow-up
commit `ea2fa56` had already corrected six claims about it here, in five places; what that commit
did not reach, and this revision does, is both master diagrams, the row that promised the opposite,
and [§8](#8-confidence), which had no evidence stated for the new decision at all. Amended: the
provenance paragraph, the `datapoints.py` box in [§1](#1-master-diagram--ascii) and the matching
node in [§2](#2-master-diagram--mermaid) plus the write/read note in both, one added edge row
(**52b**), one row in [§3](#3-components-and-responsibilities), one edge label in
[§4](#4-the-load-bearing-data-path) plus a clause in its item 12, two rows in
[§5](#5-per-component-in--out), one added *Has no rollback* bullet in
[§6](#6-change-exposure), one row in [§7](#7-failure-attribution), one
added and one amended row plus one *Never probed* bullet in [§8](#8-confidence), and the validation
line and one added lesson in [§9](#9-keeping-this-page-honest). Everything else is byte-stable.
Mermaid re-parsed by running the parser: 2 blocks, 0 failures.

🆕 **For the first time, a unit crosses the boundary into Home Assistant's own semantics — and the
page's own rule was that it never would.** Until 2026-12-03 `sensor.py` refused the controller's
`unit` string outright, because it reports `C` for degrees, a Greek mu for micrograms and nothing
at all for lux; every unit on this page came from a role in `datapoints.py`. `55fc826` makes one
exception on the owner's explicit decision: the two cumulative meter slots of an Energy equipment
(`dic:dpa.65531.52`/`.54`) are typed from their **published label** — energy device class, that
unit, `TOTAL_INCREASING` — which is what Home Assistant requires of an Energy dashboard source.
🪜 **The distinction that makes it sound is between a label and a scale, and it is the sharpest
thing in this revision.** Edge 52a says the *scale* of a `fct.power` value is set by free text no
API field reveals, and that remains true and still forbids both deriving a unit from the DPT and
ever adding a 1000× correction. But the controller converts into the **base** unit *and publishes
that base unit beside the converted number*, so the label always agrees with the value next to it —
which is all a Home Assistant unit has to do. What stays undetectable is whether the installer's
free text matched the object's real DPT; if it did not, number and label are wrong **together** and
nothing in the payload moves. The owner accepted exactly that risk in terms. 🪤 Two consequences
this revision draws that neither commit did: the typed path has **never run against hardware** (the
`Wh` it expects rests on one A/B, `kWh`/`MWh` have never matched anything, and no Energy
equipment's unit has been read anywhere), and a `TOTAL_INCREASING` sensor puts the first item on
this page whose mistakes are **not rollable back out of Home Assistant's own database**.

🟢 **The previous revision's load-bearing item was a confirmation rather than a
correction, and it is worth as much as one: the boundary this page has drawn since v0.8.0 was acted
on, and it held exactly.** [§7](#7-failure-attribution) has said since 2026-11-29 that "Home
Assistant shows no sockets" was a question about the Touch configuration and not about this repo —
the raw material was all on that controller (24 socket control/status object pairs) and not one
socket *widget* existed. Those widgets have now been created: one by the owner by hand, 23 over the
API on their instruction, taking that installation's export from 29 functions / 44 datapoints to
**51 / 63**. Run against that live export, this code produces **24 switch entities, one per
`fct.switchingSocket`, with 0 orphan datapoints, 0 datapoints without a role and 0 leftovers** — and
the owner reports the ~24 entities arriving on their installation **on their own, with no Home
Assistant restart**. So the diagnosis was right, the fix was entirely controller-side, and the code
change required here was **none**. Two rows get stronger for it: the dynamic add path moves from an
accidental witness (a deprecation warning) to a burst of 24 entities seen from the installation's
own side, and the whole decision chain now has a clean run against the widest real export this page
has ever been checked against. 🚩 **Two side effects will read as regressions and are not**: the
same round deleted the controller's two pre-existing virtual fixtures, so that installation exports
**no `climate` function at all** any more and two entities are permanently unavailable — and with
those fixtures went the only non-actuating write target on the box, which is now a
[§8](#8-confidence) *Never probed* entry rather than a capability.

⬛ **One correction, and it is this page's own: the two master diagrams disagreed with each other
for one commit.** `753158f` moved edge 1d's actor from the publisher job to the owner's agent and
amended the **Mermaid** `MIRROR` node, edge 1d and [§8](#8-confidence) — but not the ASCII box,
which still read *"Private mirror: written, never read, never pruned (1d)"* with no actor in it. By
this page's own rule that is a bug rather than an untidiness: the ASCII drawing is the one that
renders in a diff, a terminal and a plain-text mail, so a reader comparing the two would have found
them contradicting on who writes to a private repository. Fixed in the ASCII box here, and the
general rule is now written down in [§9](#9-keeping-this-page-honest): **the ASCII and the Mermaid
are one claim in two notations and must be edited in the same pass.**

🔴 **This page spent nine revisions reasoning about a distribution channel that the one
installation it has readings from does not run.** Measured 2026-12-01 (`0850fc5`), on that Home
Assistant 2026.11.3: the registry row for the integration's update entity reports
`platform: marketplace`, there is **no `hacs` config entry** among the 60 loaded, and every
`hacs/*` websocket command answers `unknown_command`. The integration arrives through **Home
Assistant's own `marketplace` integration**, not HACS. No box or edge changes shape for that — a
release is a release, `manifest.json` is still the authority, and nothing in the integration can
see which client installed it — but two things on this page were wrong and one of them was
load-bearing. ⬛ **The bound on [§6](#6-change-exposure)'s largest exposure is gone.** The
candidate channel was bounded by "a pre-release is offered only where beta versions are enabled for
this repository", and this page read that bound as *known* for the installation that matters, off a
diagnostics file reporting `0.9.0-beta.1`. **That is a HACS setting.** Whether the marketplace
client offers that box a pre-release is **undetermined**, so the honest state of the exposure is
unbounded rather than bounded. 🪤 **And the instrument that looks like it would settle it lies.**
That update entity's `latest_version` **goes stale, and `homeassistant.update_entity` will not
refresh it**: it reported `v0.9.2` with a two-day-old `last_changed` while two candidates were
published, six forced refreshes over 90 s moved nothing, and a reload of its config entry surfaced
a release minutes old within 10 s. This project read that stale value as "pre-releases are off for
this repository" and wrote the claim into a release commit message before catching it. 🪜 So
**"the user is not being offered the release" is evidence about neither the release nor the beta
setting** — the honest check for whether a build reached an installation is the **loaded** version
(`manifest/get` over the websocket), never an update entity's `latest_version`. Amended in both
master diagrams, edges 1/1a/1b, [§6](#6-change-exposure) and [§7](#7-failure-attribution), with the
measurement in [§8](#8-confidence).

✅ **Edge 63 has run, and it is the oldest never-probed row on this page to come off that list.**
On the stable v0.10.0, after a 51 s restart, the entry reported `supports_remove_device: true` and
**40 of 40** `config/device_registry/remove_config_entry` calls were permitted: the registry went
**69 devices → 29** (28 plan devices plus the controller) with all **41 entities untouched**, 0
unavailable, and still 29 a poll cycle later — so nothing resurrected them and the dynamic add path
did not fight the deletion. 🪤 **Its three refusals were deliberately not exercised, and should
not be**: each is unit-tested, and a refusal that failed would delete a live device and take its
history with it. That is the lesson of the 60-scratch-widget paragraph below, one turn on — a
negative tested on someone's house costs their registry when it is wrong.

⬛ **One correction to this page's own previous revision, from the same range: the candidate
schedule is proven, and was merely late.** `v0.10.0-rc.2` was published 2026-12-01 at 17:22Z by a
run GitHub reports as `event: schedule`, its 01:07Z slot having fired about **16 hours** late. So
[§8](#8-confidence)'s claim that the schedule itself was unproven, and the *Never probed* bullet
resting on a hand dispatch, are both retired: a slot that produces nothing at the expected hour is
a late slot,
not a broken workflow, and the push-to-re-register remedy was never needed.

🔴 **This revision adds a component nobody in this repo has to act for, and it publishes to the
whole internet.** `.github/workflows/release-candidate.yml` (`91bc632`) is a nightly job that
reads the tag graph and, when `main` has moved under `custom_components/` or `hacs.json`, cuts a
**public GitHub pre-release** `vX.Y.Z-rc.N`. So for the first time on this page **a build can
reach an installation with no human cutting a release.** Everything in the EXTERNAL box of
[§1](#1-master-diagram--ascii) until now either sat still (a hand-cut release) or only reported
(CI); this one ships. Three facts about it are load-bearing and none of them is the version
number. It **never writes to `main`** — the `manifest.json` bump lives on a detached commit that
only the tag keeps reachable, which is what lets `AGENTS.md` §6's "do not bump the manifest" rule
stand while still giving a client a tag whose manifest agrees with it. Change detection **is the
tag graph**: a candidate commit's *first parent* is the commit it was cut from, so there is no
state file that can drift, and an old `-rc` tag whose release was pruned is the detector rather
than litter — but the "has anything installable changed?" diff is bounded by the **later** of that
tree and the newest *stable release* commit, because a stable cut bumps `manifest.json` on `main`
and that file is itself under `custom_components/` (see `docs/development.md`; this was wrong until
2026-12-02 and would have published a candidate identical to `v0.10.0`). And `scripts/check_no_house_data.py` is a **gate, not a lint**, because a release
asset on a public repository is world-readable permanently and deleting it does not unpublish it
— the artefact is built with `git archive` so only committed files can be in it, and the gate
then reads the *result*, because this repo's own lesson is that a filename list cannot see a
value pasted into a file it does commit. Drawn into both master diagrams, edges 1a–1e,
[§3](#3-components-and-responsibilities), [§5](#5-per-component-in--out),
[§6](#6-change-exposure), [§7](#7-failure-attribution) and [§8](#8-confidence).

✅ **It has published once, and that is read off the GitHub API rather than off the workflow
file**: `v0.10.0-rc.1`, `prerelease: true`, `draft: false`, published 2026-12-01T06:10:23Z. So
edge 1a is `observed-only` one day after it was written, not `inferred`. 🪤 That first run was a
manual `workflow_dispatch`, because **GitHub silently dropped the cron's first slot** on a repo
whose `Validate` workflow was running normally — read a missed *first* scheduled slot as GitHub
being best-effort, not as a broken file.

Two further things this revision draws, and both are boundary corrections rather than new
components. **(a) This integration can *permit* a removal, for the first time.**
`async_remove_config_entry_device` (`d3206dd`) is what puts Home Assistant's **Delete device**
button on a device page at all — without it `config/device_registry/remove_config_entry`
refuses, which is why 40 empty leftover devices could not be deleted on the one real
installation. It is emphatically **not** the entity sweep [§4](#4-the-load-bearing-data-path)
item 6 forbids: it decides nothing, deletes nothing and answers only Home Assistant's "may the
user delete this device?" question, with the user still pressing the button. Its two refusals
carry more than its permission — an **empty** exported set refuses, because a cold or failed poll
knows no function ids and answering yes there would offer to delete every device on the
installation, and the controller device refuses, because deleting the entry is how that goes.
Drawn as edge 63, and as the one sanctioned exit in [§4](#4-the-load-bearing-data-path) item 6.
**(b) 🔴 `fct.power` publishes a value whose scale is set by free text the API never shows you.**
Measured upstream 2026-11-27 and corrected 2026-11-28: the controller derives an exponent from
the group object's own `units` string and publishes the **base** unit, so a DPT 13.013 object
labelled `kWh` publishes a raw `7` as **`7000`** while `attributes.unit` reads `Wh` — and in a
one-object A/B with nothing changed but that text the published value moved `7000` → `7` while
the unit, the datapoint id and the `@type` all stood still. That is the sharpest silent transform
on this page: item 10's "values are already in engineering units" is still true, and *which*
engineering unit is a controller-side editorial decision with **no API-visible discriminator**.
What it buys is a negative rule — **never add a 1000× correction**, there is nothing to key one
on. ⬛ It *used* to read "and it is why the five new `dpa.65531.*` quantity rows carry statistics
and no unit"; that holds for three of the five as of 2026-12-03. The two cumulative meters (`.52`,
`.54`) are typed from the datapoint's own published `attributes.unit` on the owner's decision,
because the controller publishes the **base** unit alongside the converted value, so the number
and the label always agree with each other even when the free text was a guess. Deriving a unit
from the **DPT** is still forbidden and so is the correction. Drawn as edge 52a, the typing of the
two meters as edge 52b, and both into item 10.

The revision before this one (`92bb288`, range `c153626..92bb288`) had a load-bearing correction
of its own, and it is still the shape of the push path. **It was not a new component — it was two
one-line reads of the wrong field, and a controller resource this page never knew was counted.**
`POST /subscribe` answers 200 with a list of **datapoint** rows,
not with the subscription object the specification describes: the subscription id exists only inside
`data[n].relationships.datapointSubscription.links.related`. `subscription_id_from_response` was
returning `data[0].id` — the first *datapoint's* id, a well-formed UUID that no
`DELETE /subscriptions/{id}` can ever match. A 404 counts as success here on purpose, so **every
unload and every re-assert reported a clean teardown and left the record in place.** The second
read compounds it: `GET /subscriptions` reports a record's callback url in **`attributes`**, while
`callback_path_matches` read `meta` (which carries only the subscription *type*), so orphan
reconciliation — the one thing that would have caught the leak — was a **silent no-op** on the only
firmware it has ever run against. Measured consequence on the owner's installation: **25
subscriptions** for one entry, each covering all 44 datapoints with its own secret, so every change
was delivered 25× with 24 copies unable to verify against the one secret Home Assistant keeps.
🔴 **And that is what the 503 was.** `POST /subscribe` with a body of *one* id, driven while those
25 were registered, answered a considered `503` whose body read *"There is too many subscriptions.
Free some to unblock"*. So a subscription is a **counted, finite, non-self-healing controller
resource — the first thing on this page that this integration can exhaust**, and its own leak was
what exhausted it. 🆕 **The ceiling is now measured and 25 was not a coincidence: the firmware allows
exactly 25 records, counted per record and not per datapoint** (24 probe records of 44 ids each —
1056 datapoint-slots — were accepted, and the 25th record was refused just as 24 one-id records
were). So the leak was terminal at the 25th re-assert on an installation of *any* size. Drawn into
edges 53/53a/53b, the new push-lifecycle block in
[§4](#4-the-load-bearing-data-path), [§7](#7-failure-attribution) and [§8](#8-confidence).

Three things ride along with it, and each changes how this page should be read rather than what it
draws. **(a) A status code names a layer and only the body names the fault**, so `api.py` now carries
`status` and `detail` on `WiserKnxConnectionError` and parses a refusal body — the controller had
volunteered its one-sentence diagnosis in the response this client was discarding, and recovering it
took LAN access and a hand-driven reproduction instead. `push_utils.safe_error_detail` lifts it onto
the **Push** sensor's `reason`, and **drops** rather than trims any explanation quoting a scheme, an
`@` or a dotted quad: `reason` is not in `REDACT_KEYS` and rides out through edge 62, so losing a
hint is the cheaper mistake. **(b) The fixtures were the fault, not the firmware.** Both defects sat
under *green, fully unit-tested pure helpers* whose fixtures were written from **this repo's own
prose** rather than from a recorded response, so they asserted a shape the controller has never
emitted — and the sentence they came from was in this document's own ancestor. A `measured` row that
describes a *response shape* is therefore only as good as the recording behind it; [§8](#8-confidence)
now says which recording. **(c) This page has its first readings from a real Home Assistant**, and
they move rows rather than components — see the two paragraphs below.

🔴 **The first real-installation reads, 2026-11-28 and 2026-11-29, and the boundary surprise in
them.** A diagnostics file and then a full entity list were produced by the owner's running Home
Assistant, which retires a whole class of this page's "never run" caveats: the dynamic add path
demonstrably fired, the registry × export join ran against a real registry, and push reached
`pending` for the first time ever. The decision chain came back **clean** — `composite_not_viable`,
`datapoints_without_role`, `datapoints_without_title`, `unnamed` and `orphan_datapoints` all **0**
against a plan of 28 entities. The population did not: **114** registry entities, **66** devices,
**73** unavailable — and the 73 unavailable are *exactly* the 73 `no_longer_exported`. 🪤 **The
attribution was wrong, and it was wrong in this project's favour, which is why only a live read
could see it: 60 of those 73 are this project's own scratch widgets**, left by the measurement rigs
that established half the rows in [§8](#8-confidence). Only 13 are the owner's own re-created ones.
So the honest form of [§4](#4-the-load-bearing-data-path) item 6's rule is now sharper than
"recreating a widget costs you entities": **a measurement run against a live controller spends that
installation's entity registry, permanently, and nothing in this repo will ever clean it up** — by
design, because the alternative is a sweep a 500 can weaponise. Tear a scratch widget down *and*
expect to delete entities by hand afterwards.

🔴 **The one thing on this page not to attribute here.** The same read found **every published value
in that export sitting at its type default** — 29 numeric datapoints at `0` (gauges, dimmer
brightnesses, a thermostat's current temperature *and* its setpoint), 12 switch datapoints `off`,
enums on a first member — with no change at all across 72 h of Home Assistant's own history, in a
lived-in house, while the poll succeeded every 10 s in ~0.7 s with `last_update_success true`. Home
Assistant is faithfully reporting what the API publishes, so the zeros start on the controller. It
is **not** the frozen-export story either, which was measured to leave values live. 🆕 **And it is
no longer unexplained: the controller is not connected to the house bus at all** — measured
controller-side the same day and confirmed by the owner, so those 44 values are the honest rendering
of a value cache that has never been told anything. It stays in [§7](#7-failure-attribution) so that
nobody debugs it in this repo, and the repair is a wire.

Deliberately **not** revised for, in this range: `5518634` and `28a9ea2`-style release commits
(`manifest.json`'s version is not a claim this page makes, though [§6](#6-change-exposure) now
carries what v0.9.2 *verified*), `b985407` and `2c830a2` (`README.md` and `AGENTS.md`, with their
findings folded into [§7](#7-failure-attribution)), and the `docs/controller-api.md` additions,
whose measurements are summarised here and cited rather than copied. Note again that two commits
inside the range — `2442a0b` and `9c61b25` — revised this page without moving the baseline line,
so the subscription ceiling's measured value and the not-on-the-bus answer were already here
before this run and are untouched by it.

Deliberately **not** revised for, in the previous range: `28a9ea2` (the v0.9.1 release — `manifest.json`'s version is not a
claim this page makes), and `c3fcc93` / `31a61ca` / `b55235e` / `96a51f3` / `6052dac`, which are
`AGENTS.md`, `README.md` and [docs/controller-api.md](controller-api.md) edits — though the
*findings* in the last three are folded into [§7](#7-failure-attribution) and
[§8](#8-confidence) above. Note also that `c6738dc` and `a970049` had already revised this page
without moving the baseline line, so the `failed` push status and the gauge typing were here before
this run and are untouched by it.

The revision before this one is where the never-remove rule got its witness, and it still holds.
[§4](#4-the-load-bearing-data-path) item 6 has said since v0.8.0 that nothing here ever deletes an
entity, because a datapoint missing from a
poll is a failed read and not a deletion. What that *costs* was never drawn. A Touch widget
**recreated rather than edited** publishes **new** ids, so every entity keyed on the old ones stays
in the registry for ever, permanently unavailable, under the name it had at the time, usually beside
the working duplicate that replaced it — and from inside Home Assistant that is indistinguishable
from a broken entity. It was indistinguishable in the diagnostics file too: the ids were all in
there, in the registry rows and in the export, but only a reader cross-referencing them by hand
would have found it. `b08ab04` closed that: `diagnostics_utils.stale_entities` joins the registry's
own unique ids against the ids the export currently publishes and lists the misses as `review` →
`no_longer_exported`, each with the id it is still looking for. **That join is the only place in
this system where *what exists in Home Assistant* is compared against *what the controller
publishes*** — and it **reports only**. An entity sweep stays forbidden: a 500 from `/datapoints`
would make one delete the house. Drawn into both master diagrams, edge 60,
[§3](#3-components-and-responsibilities), §4 item 6, [§7](#7-failure-attribution) and
[§8](#8-confidence). **It has since run, and what it found is the paragraph above**: the join was
right about the mechanism and wrong about whose widgets. Alongside it,
[§3](#explicitly-not-part-of-this-system)'s *no colour temperature* was an assertion read off the
dumps in hand and is now a **measurement over the controller's whole widget catalogue**, which
reframes the item — it is not an integration gap and cannot become one.

The revision before this one is where push arrived, and that remains the current shape:
`push.py` and `push_utils.py` are components, the controller has an **inbound** edge to Home
Assistant (edge 54, the only one in that direction), `manifest.json` declares `iot_class:
local_push`, and the coordinator's poll has two cadences rather than one. What push did *not*
change is the destination of every failure: the poll never stops, so every way push can break
lands on the behaviour v0.8.0 already had.

🔴 The honest line on it, repeated in [§8](#8-confidence) because it is the thing most likely to be
mis-read, and now **split three ways rather than two**: the **controller** side of push is measured;
the **pure** half of the implementation is unit-tested and was *wrong anyway* in two places, because
two of its fixtures were copied from prose instead of from a response; **registration** from inside
Home Assistant is no longer unexercised — it ran on 2026-11-28, failed with the 503 above, and on
2026-11-29 reached `pending` with all 44 datapoints subscribed once the leaked records were cleared
by hand; and **delivery** is still unwitnessed. **No Home Assistant has yet received a callback from
a controller** — and note that the one run that could have shown one was a quiet house at 01:00 with
0 of 44 values moving in 100 s, so `pending` with no callbacks there is the correct reading of
silence, not a second fault.

Subject: the `wiser_for_knx` custom integration and the whole path between Home Assistant and
a Wiser for KNX controller — config flow and options, the coordinators, the API client, the
role map and the entity plan, all ten entity platforms, the backup manager, the two CI
workflows and the candidate channel that publishes a build, and the KNX IoT
3rd Party API contract
(`schneider_knx_iot_3rdparty_v1_openapi.json`, [docs/controller-api.md](controller-api.md)).

Everything here is derived from the code, `manifest.json`, `hacs.json`, the two CI workflows and
the measurement write-ups already in this repo and in `bartosekpetr/wiser-knx-skillset` — **a private
repository, and one its own 2026-11-23 audit found carrying live controller credentials, so it is
unpublishable rather than merely unpublished**. A measurement quoted here therefore has to stand
on its own description, and nothing may be copied out of it verbatim; there is no link a reader
outside the project could follow either. Confidence per edge is in [§8](#8-confidence), and the
rows marked **measured 2026-11-22** come from a live `fct.blindsVertical` built on scratch group
addresses — the one session that did touch a controller. The rows added on **2026-11-23** are
second-hand by construction: the release gate and the certificate-changed card are *reports*
of things that happened on the owner's own installation (`AGENTS.md` §6, `15fbab6`, `16feae7`) —
and the release-gate report was recorded as HACS behaviour, which the 2026-12-01 channel
measurement makes **unreconciled**: what was observed is that a tag with no release reached
nobody, and not which client was doing the reading;
and the push protocol and the `Accept` matrix were measured by the skillset's rigs and are
summarised here from `AGENTS.md` and [docs/controller-api.md](controller-api.md). The two rows
added on **2026-11-24** — the `apit3` component split and the plaintext callback secret — are
second-hand in the same way: both were measured on the skillset's reference controller on
2026-11-22 and only written up on 2026-11-23, and they are here because they are the *mechanism*
under two rows that already existed. The row added on **2026-11-27** is a plain read of
`diagnostics.py` and `diagnostics_utils.py` against the leak class `AGENTS.md` §5 records from the
skillset's own tracked tree, dated 2026-11-26. The two rows added on **2026-11-28** are of
different kinds and the difference is the point: the registry × export join is a plain read of
`diagnostics_utils.py`, unit-tested and — *as of that date* — never run against a real registry
(it has since run; see below), while colour
temperature's absence is **measured** — the skillset's widget rig enumerates the controller's own
widget catalogue and builds *every* type in it with all optional slots populated, 47 types and 269
distinct slots, which makes it an enumeration rather than a sample — **and that matrix was
regenerated and re-checked on 2026-11-30 at 49 types and 281 slots, with the conclusion
unchanged**, so it is now carried by a wider survey rather than weakened by one. The rows added or re-graded on
**2026-11-29** are the first on this page whose evidence is the owner's **own running Home
Assistant** rather than a rig or a read of the code: a diagnostics download and an entity list
(2026-11-28 and 2026-11-29), that installation's Home Assistant log, and a hand-driven
`POST /subscribe` / `GET /subscriptions` / `DELETE` round against their controller — all taken by
the Wiser agent on the owner's instruction, written up in [docs/controller-api.md](controller-api.md)
§3d–§3e and `AGENTS.md` §6, and summarised here. 🪤 That round also **repaired** that installation by
deleting 25 leaked subscriptions, which makes it the one piece of evidence behind this page that was
not read-only with respect to a live system; it is cited here, never re-run from here. The rows
added on **2026-12-01** are a plain read of `.github/workflows/release-candidate.yml`,
`scripts/rc_version.py` and `scripts/check_no_house_data.py`, plus **one network call this
revision did make and the earlier ones did not**: `GET /repos/bartosekpetr/HomelYnk-HA/releases`,
which is how the `v0.10.0-rc.1` row and the `prerelease` flags in [§6](#6-change-exposure) are
measured rather than taken from prose. That is a read of a public repository, not of a device. The
rows added on **2026-12-02** made no call of any kind: the install-channel reads, the stale
`latest_version`, the 40-of-40 device removals and the `event: schedule` candidate were all taken
on the owner's own running Home Assistant **by the Wiser agent on 2026-12-01**, on their
instruction, and are cited here from `AGENTS.md` §5–§6 (`0850fc5`, `5faebfd`) rather than re-run —
this revision read the repository and nothing else. The rows added or re-graded on **2026-12-03**
made no call either, and they are of two kinds that this page should not blur. The controller-side
and installation-side facts — the owner's own socket tile, the 23 written over the API, the export
moving to 51 functions / 63 datapoints, the two virtual fixtures being deleted, the ~24 entities
appearing with no restart, and the 2026-12-02 candidate run's own notice — were all taken by the
Wiser agent on **2026-12-02** on the owner's instruction and are cited here from `AGENTS.md` §6
(`9da35f5`, `70d5d07`, `c218940`, `d3d346f`). The decision-chain results beside them were produced
**by running this repository's own pure modules over that recorded export**, which is a read of code
against data and not a measurement of anything live. The rows added on **2026-12-04** made no call
of any kind: edge 52b and its [§8](#8-confidence) row are a plain read of `datapoints.py` and
`sensor.py` as changed by `55fc826`, of the tests pinning them, and of the two commit messages
that record the owner's answer and the upstream corroboration — the A/B behind it was measured by
the Wiser agent on 2026-11-28 and is cited, never re-run, and no Energy equipment's published unit
has been read by anybody.
**No revision of this page has touched a controller or a Home Assistant** — this document is
assembled from code, config, the public release list and other people's dated measurements, and
that is the whole basis of [§8](#8-confidence).

The single most important thing on this page: **the integration owns almost nothing of what a
user sees.** Which devices exist, which channels are exported, what a value means and whether a
write has any effect are all controller-side decisions. Most "integration bugs" are the
controller answering honestly. [§7](#7-failure-attribution) is the table for that.

---

## 1. Master diagram — ASCII

```
  EXTERNAL - can change with nobody in this repo acting
  +----------------------+  +----------------------------+  +---------------------------+
  | GitHub releases      |  | GitHub Actions             |  | Wiser Touch widget config |
  | read by an UPDATE    |  | .github/workflows/         |  | slots / channels /        |
  | CLIENT in HA: HACS,  |  | validate.yml  (CI only)    |  | disable_export            |
  | or HA's OWN          |  | ruff==0.17.3, pytest,      |  | the real source of truth, |
  | marketplace app -    |  | compileall, hassfest@master|  | NOT readable over either  |
  | which is what the    |  | hacs/action@main, nightly  |  | API                       |
  | one measured box     |  +----------------------------+  +------------+--------------+
  | actually runs.       |                                            (2)| gates export
  | A PUBLISHED release  |                                               |
  | only; a tag alone    |                                               |
  | is invisible (1).    |                                               |
  | A PRE-release needs  |                                               |
  | beta versions ON in  |                                               |
  | that client; whether |                                               |
  | the measured box has |                                               |
  | them: UNDETERMINED   |                                               |
  | (1a)                 |                                               |
  +--------^-------+-----+                                               |
           |       |                                                     |
      (1b) |       +-----------------------+ (1) installs                |
           |                               |     custom_components/      |
  +--------+---------------------------+   |     wiser_for_knx           |
  | release-candidate.yml   (1a..1e)   |   |                             |
  | NIGHTLY 01:07 UTC, or by hand.     |   |                             |
  | The first thing on this page that  |   |                             |
  | SHIPS WITH NOBODY ACTING: it cuts  |   |                             |
  | a PUBLIC PRE-RELEASE vX.Y.Z-rc.N   |   |                             |
  | from main's tip.                   |   |                             |
  | It NEVER writes main - the         |   |                             |
  | manifest bump is a DETACHED commit |   |                             |
  | only the tag keeps reachable.      |   |                             |
  | Detection IS the tag graph (a      |   |                             |
  | candidate's FIRST PARENT): no      |   |                             |
  | state file to drift, and an old    |   |                             |
  | rc tag whose release was pruned    |   |                             |
  | IS the detector, not litter (1e).  |   |                             |
  | Six gates, then the artefact from  |   |                             |
  | git archive ONLY (committed files  |   |                             |
  | - a dirty workspace cannot reach   |   |                             |
  | it), then check_no_house_data.py   |   |                             |
  | reads what that produced (1c).     |   |                             |
  | A PUBLIC ASSET IS PERMANENT:       |   |                             |
  | deleting it does not unpublish it. |   |                             |
  | Private mirror (1d): write-only,   |   |                             |
  | never read, never pruned - and fed |   |                             |
  | by the OWNER'S AGENT, not the job: |   |                             |
  | the PAT was declined, so the step  |   |                             |
  | SKIPS with a NOTICE, by design     |   |                             |
  +------------------------------------+   |                             |
                                           v                             |
 +============================ HOME ASSISTANT PROCESS =====================|===========+
 |                                                                        |           |
 |  HA-OWNED SURFACES                                                     |           |
 |  zeroconf (3)   dhcp (4)   user "Add integration" (5)                  |           |
 |  config entry store: data + options (6,7,8)   entity registry (11,12)  |           |
 |  device registry (10,11,63)  issue registry (13)  service registry (14)|           |
 |  HA backup subsystem (16)  HA executor (18,21)  shared aiohttp session (20)        |
 |  reauth trigger (9)  <config>/wiser_backups/ (17)  diagnostics API (59)|           |
 |      |                                                                 |           |
 |      v                                                                 |           |
 |  +-------------------------+                 +---------------------------+         |
 |  |     config_flow.py      |  (6) creates    |        __init__.py        |         |
 |  | user|zeroconf|dhcp ->   |---------------->| migrate v1->v2->v3 (7)    |         |
 |  | credentials ->          |  entry, then    | setup / unload / remove   |         |
 |  | [trust_certificate] ->  |  (8) reload     | create_backup svc (14,15) |         |
 |  | backup -> entry         |<----------------| initial-backup task       |         |
 |  | options flow, reauth (9)|                 | deletes no entity (12),   |         |
 |  +-----------+-------------+                 | but MAY PERMIT A USER to  |         |
 |        (30)  | uses tls, identity,           | DELETE a dead device (63) |         |
 |              | backup_utils, api         (23)+--+------+--------+--------+         |
 |              |                               |  (24)|   (25)|   (22)|              |
 |              |                              |      |        |       |              |
 |              |                              v      v        v       |              |
 |              |       +-----------------------+  +---------+  +-----------+         |
 |              |       |    coordinator.py     |  | health  |  | backup.py |         |
 |              |       | WiserKnxDataUpdate-   |  | coordi- |  | manager + |         |
 |              |       | Coordinator           |  | nator   |  | HA pre/   |         |
 |              |       | datapoints every 10 s |  | 5 min   |  | post hooks|         |
 |              |       | static cache 1 h,     |  | poll,   |  | lock,     |         |
 |              |       |   retry 5 min,        |  | best    |  | schedule, |         |
 |              |       |   give up at 3 h      |  | effort  |  | prune     |         |
 |              |       | enum-verbatim writes  |  +----+----+  +--+-----+--+         |
 |              |       | optimistic local state|  (28)|        (37)|  (17)|          |
 |              |       | entity_plan per poll  |       v            |      v          |
 |              |       +--+-----------------+--+     +----------+   |  <config>/      |
 |              |     (27)|                 |         | health.py|   |  wiser_backups  |
 |              |          v                |         | parse    |   |  /*.zip        |
 |              |     +-----------+          |        +----------+   |  (18 executor) |
 |              |     |  plan.py  |          |                        |                |
 |              |     | composite |          |                        |                |
 |              |     | + datapnt |          |                        |                |
 |              |     | entity    |          |                        |                |
 |              |     | specs     |          |                        |                |
 |              |     +--+-----+--+          |                        |                |
 |              |        |     |             |                        |                |
 |              |        v     v             |(32,33,34,35,36)        |                |
 |              | widgets.py  datapoints.py  |                        |                |
 |              | classify    dpa -> role =  |                        |                |
 |              | (fct URN)   the SLOT. 75 of|                        |                |
 |              |             80 measured, 5 |                        |                |
 |              |             refused. Energy|                        |                |
 |              |             meter unit from|                        |                |
 |              |             the LABEL, not |                        |                |
 |              |             here; else none|                        |                |
 |              |                   +--------+--+--------+------+     |                |
 |              |                   v           v        v      v     |                |
 |              |        light switch cover climate lock  sensor binary_sensor         |
 |              |        select number button (scenes + controller actions)            |
 |              |                   \            |        |        /   |               |
 |              |                    +-----------+--------+-------+    |               |
 |              |                                |                     |               |
 |              |                entity.py base + datapoint entity (36)|               |
 |              |                async_setup_plan_entities: adds what   |              |
 |              |                the plan grew, never removes          |               |
 |              |                     -> entity + device registries    |               |
 |              +-------------------------+----------------------------+               |
 |                                        v                                            |
 |                          +----------------------------+     +------------------+    |
 |                          |          api.py            |(38) |     tls.py       |    |
 |                          | WiserKnxClient             |<----| normalize/format |    |
 |                          | the ONLY aiohttp caller    |     | fingerprint,     |    |
 |                          | 5xx retried 3x (0.5s,1.0s) |     | fetch cert (21)  |    |
 |                          | api_base regex-guarded     |     +--------+---------+    |
 |                          | TLS mode fixed per client  |              |              |
 |                          | refusal body -> status +   |              |              |
 |                          |   detail (for the sensor); |              |              |
 |                          | an ERROR STRING is egress: |              |              |
 |                          |   no host in a backup fail |              |              |
 |                          +------------+---------------+              |              |
 |                                       | (40..48, 53)                 | (49)         |
 |   +-------------------------------------------------------------+                   |
 |   |                      push.py  (53..56)                      |                   |
 |   | WiserKnxPushManager: owns the subscription, the webhook HA  |                   |
 |   | answers on, the signing secret and the fallback to polling. |                   |
 |   | A frame: read it under a 64 KiB CAP (a chunked POST has     |                   |
 |   | no Content-Length, so the READ is bounded, not measured     |                   |
 |   | after), verify X-Callback-Signature -> filter by datapoint  |                   |
 |   | id -> coordinator.async_apply_push_values -> listeners.     |                   |
 |   | THE POLL NEVER STOPS: 300 s while callbacks arrive,         |                   |
 |   | scan_interval the moment they do not (push fails SILENT).   |                   |
 |   | A SUBSCRIPTION IS A COUNTED, FINITE CONTROLLER RESOURCE and |                   |
 |   | the controller never prunes one: the create answer hides its|                   |
 |   | id in a relationship link and a listed record hides its url |                   |
 |   | in attributes, so BOTH teardown paths read a field that must|                   |
 |   | be the measured one. A full table answers 503, and said so. |                   |
 |   | push_utils.py (pure): signature, frame decode, subscribe    |                   |
 |   | body, the subscription id, orphan match, safe_error_detail  |                   |
 |   +-------------------------------------------------------------+                   |
 |   +-------------------------------------------------------------+                   |
 |   |                  diagnostics.py  (59..62)                   |                   |
 |   | HA pull, on demand only - never polled, decides nothing.    |                   |
 |   | Reads both registries, hass.states and the coordinator;     |                   |
 |   | puts each decision next to its result: category and         |                   |
 |   | viability, dpa archetype, role, platform, entity, state.    |                   |
 |   | Also the ONE JOIN nothing else makes: the registry ids      |                   |
 |   | against the ids the export still publishes, so an           |                   |
 |   | entity whose widget was RECREATED is named, not just        |                   |
 |   | unavailable. It REPORTS - it never sweeps.                  |                   |
 |   | THE ONLY EGRESS, and the only one not to the controller.    |                   |
 |   | It carries YOUR OWN group object names, room names and      |                   |
 |   | values on purpose - they are the diagnosis - so it is a     |                   |
 |   | PRIVATE send, not a public paste. redact() gates it BY KEY  |                   |
 |   | NAME and cannot see a label inside a field it keeps;        |                   |
 |   | api_base is safe only because api.py regex-guards it to a   |                   |
 |   | path (no host in it). The README sentence is the only gate. |                   |
 |   | diagnostics_utils.py: shaping, review, redact (pure)        |                   |
 |   +-------------------------------------------------------------+                   |
 |   const.py (39) supplies every constant above; identity.py (31) the stable ids;     |
 |   backup_utils.py (37) the pure password / filename / prune / ZIP-parse helpers     |
 +=======================================|==============================|=============+
                                         |     TRUST / OWNERSHIP BOUNDARY
                                         |     HTTPS:443, HTTP Basic (admin),
                                         |     self-signed cert pinned by SHA-256
 +=======================================v==============================v=============+
 |                       WISER FOR KNX CONTROLLER  (not ours)                          |
 |                                                                                     |
 |  GET /.well-known/knx (40)  unauthenticated, returns api.base                       |
 |                                                                                     |
 |  3rd Party API  /api/w4knx/3rdparty/v1                                              |
 |    GET /locations            (41)  also the authentication probe                    |
 |    GET /functions            (42)  meta["@type"] = fct.* URNs -> platform           |
 |    GET /datapoints           (43)  THE WHOLE ENTITY GRAPH, one request;             |
 |                                    meta["@type"] also = dic:dpa.* -> widget slot    |
 |    PUT /datapoints/values    (44)  answers 202 Accepted before deciding             |
 |    POST /subscribe           (53)  registers the callback; FINITE: 503 when full,   |
 |                                    and a 200 answers DATAPOINT rows, not the        |
 |                                    subscription - its id is in a relation link      |
 |    GET  /subscriptions       (53a) orphans, matched on attributes.url (NOT meta)    |
 |    DELETE /subscriptions/{id}(53b) on unload and before every re-assert; 404 is     |
 |                                    counted as success, so a wrong id looks clean    |
 |    ---> POST to HA's webhook (54)  the ONLY inbound edge; signed, see below         |
 |    NOT USED: GET /messaging/ws - 404 on this firmware: the path DOES NOT            |
 |                   EXIST, however fully the spec describes it                        |
 |                   /sites, /node, /devices, /installations, bulk + project writes,   |
 |                   PUT /functions|locations/attributes                               |
 |                                                                                     |
 |  Management API  /api/management/v1                                                 |
 |    GET  /custom/deviceInfo                  (45)  firmware, hardware, arch, uptime  |
 |                                                   (NO MAC/serial on fw 3.1.0)       |
 |    GET  /flashsys/Status/SystemStatus       (46)  uptime, load, memory, partitions  |
 |    POST /flashsys/system/backupConfiguration(47)  system ZIP; body IS the ZIP       |
 |    POST /scada-main/general/backup          (48)  project ZIP; size drifts          |
 |    NOT USED on purpose: restore x2, admin password, hostname, KNX/BACnet, logs.     |
 |      A POLICY choice, not a missing endpoint: this route is 39 operations wide      |
 |      and every one answers 200 to the credentials the integration already holds     |
 |                                                                                     |
 |                         ^                                ^                          |
 |                         |                           (50) | export engine, gated by  |
 |                         |                                | write-object + status    |
 |                         |                                | slot pair AND by         |
 |                         |                                | disable_export, and      |
 |                         |                                | ASYNCHRONOUS (>= 15 s)   |
 |                         |                        +-------+--------+                 |
 |                         +------------------------| Touch widget   |                 |
 |                                                  | configuration  |                 |
 |                                                  +----------------+                 |
 |                                                                                     |
 |   datapoint write --(51)--> CONTROL group object --> KNX bus --> actuator           |
 |   datapoint value <--(52)-- STATUS  group object <-- actuator <-- KNX bus           |
 |   ^ the same single datapoint. Read slot and write slot are different objects.      |
 |   ^ and a fct.power value is SCALED BY THE OBJECT'S free-text `units`, then         |
 |     published in the BASE unit. NOTHING in the payload moves when that text         |
 |     does, so the scale is unknowable from here (52a). Never add a 1000x fix.        |
 |     The base unit IS published, though, and a cumulative meter is typed from        |
 |     that label - the one unit sensor.py takes from the controller (52b).            |
 +=====================================================================================+
```

### Every edge, with direction

| # | From | To | Direction / carries |
|---|---|---|---|
| 1 | GitHub release, read by an update client inside HA | user's `custom_components/` | one-way, out-of-band install/update, **gated on a published release**: a client reads releases, so a pushed tag with no release — or a draft — reaches nobody, and a **pre-release** reaches only an installation that has opted into them. 🪤 Read the `prerelease` flag off the API rather than off the version string: `v0.9.1` was *intended* as a stable release and GitHub reports `prerelease: true` on it, while `v0.8.0-beta.2` was published as a **normal** release and reached an installation that had beta versions off. 🔴 **Which client is at the HA end is not a detail, and this page assumed the wrong one for nine revisions.** HACS is *one* reader; **Home Assistant's own `marketplace` integration is another, and it is what the one installation with readings actually runs** (measured 2026-12-01: `platform: marketplace` on the update entity, no `hacs` config entry, every `hacs/*` websocket command `unknown_command`). Both read the same release object, so nothing above changes — but *Show beta versions for this repository* is a HACS setting, so no statement about it describes that installation, and the measured mechanics there are `update.install` (0.9.2 → 0.10.0 in under 10 s) and a `supported_features` of 23, which includes install-a-specific-version |
| 1a | `.github/workflows/release-candidate.yml` | GitHub pre-release `vX.Y.Z-rc.N` → an update client → a test controller | **the first edge on this page that ships a build with nobody in this repo acting.** Nightly at 01:07 UTC (plus `workflow_dispatch`), and it cuts only when `main`'s tip is not already released, no candidate was cut from this exact tree, and something under `custom_components/` or `hacs.json` moved since the later of the last candidate's tree and the newest stable release. Its answer to all three comes out of the **tag graph** — a candidate commit's *first parent* is the commit it was cut from — so there is no state file to drift out of step with reality. 🪤 Whether the one installation with readings would be **offered** what this edge publishes is **undetermined**, not bounded: see edge 1 and [§6](#6-change-exposure) |
| 1b | the same job | the tag, then the release object | **two writes, in that order, and neither is to `main`.** The `manifest.json` bump is committed on a **detached** commit that only the annotated tag keeps reachable, because a client installs the repository tree *at the tag* and Home Assistant then shows what `manifest.json` says — a tag whose manifest still read the last stable version would install as that version and be indistinguishable from it in the UI. (Measured for HACS; **inferred** for the `marketplace` client, which was only ever watched installing a *stable* tag whose manifest already agreed.) `main` is never written, which is what lets `AGENTS.md` §6's "do not bump the manifest" rule hold at the same time |
| 1c | `git archive` of the candidate commit → `scripts/check_no_house_data.py` | the release asset | **a gate on a permanent, world-readable publication.** Two layers, and the order is the point: the artefact comes from `git archive` so only *committed* files can be in it (a dirty workspace, a dump, a `__pycache__` the gates just created cannot be swept in), and the script then reads **what that produced** — because this repo's own lesson is that a filename list cannot see a controller address pasted into a file it does commit. Gate 6 then unzips the asset and compares every file byte-for-byte against the commit, and checks the packaged manifest reads the candidate version |
| 1d | **the owner's agent, after the run** — not this job | `bartosekpetr/HomelYnk-HA-rc` (private) | write-only mirror of the same tag, zip and notes, as the owner's complete record. **Written and never read**, so a candidate is complete without it, and deliberately never pruned. 🆕 **The actor changed on 2026-12-02 and that is the load-bearing part of this row**: this job's own mirror step needs `RC_MIRROR_TOKEN` (`GITHUB_TOKEN` cannot reach another repository) and the owner declined to mint that PAT, because their agent's managed credential already has `admin`/`push` on the mirror — measured, and both existing candidates were back-filled through it. So the step emits a **notice** and skips by design, and the mirror is reconciled afterwards from `scripts/mirror_backlog.py`'s answer. The agent's credential cannot replace the secret: it is broker-minted per invocation and never visible, so there is nothing to paste into Actions |
| 1e | the same job | the public release list | prune to the newest 10 candidate *releases* while **keeping every tag**. The retained tag is not litter: it is the change detector of edge 1a, and it means a pruned candidate can still be rebuilt from the exact tree. A failed delete warns rather than reddening a run whose candidate is already published |
| 2 | Touch widget config | controller export engine | one-way; decides what the API publishes |
| 3 | HA zeroconf | `config_flow.async_step_zeroconf` | push; IP, hostname, port, properties |
| 4 | HA dhcp | `config_flow.async_step_dhcp` | push; IP + MAC (OUI-matched) |
| 5 | User | `config_flow.async_step_user` | push; manual host/port/credentials |
| 6 | `config_flow` | config entry store | write, once per flow (`data` + `options`) |
| 7 | config entry store | `__init__.async_migrate_entry` | read+write; v1→v2→v3 |
| 8 | options flow | config entry store → `async_reload_entry` | write, then full entry reload |
| 9 | `ConfigEntryAuthFailed` | HA reauth → `config_flow.async_step_reauth` | one-way signal out of the coordinator |
| 10 | `__init__` | device registry | write; the controller device |
| 11 | entity platforms | entity + device registries | write; one device per function |
| 12 | entity platforms | entity registry | **add only**, at setup and on every later poll; v0.8.0 removed the setup-time delete sweep |
| 13 | `__init__._sync_transport_issues` / `async_remove_entry` | issue registry | create/delete repair issues |
| 14 | `__init__` | service registry | register/remove `wiser_for_knx.create_backup` |
| 15 | service call | **every** loaded entry's backup manager | fan-out, no target selector |
| 16 | HA backup subsystem | `backup.async_pre_backup` / `async_post_backup` | pull; never blocked by failure |
| 17 | backup manager | `<config>/wiser_backups/*.zip` | write (parse-as-ZIP, temp, `chmod 0600`, rename) and **unlink** on prune |
| 18 | backup manager | HA executor | blocking filesystem work off the loop |
| 19 | `async_track_time_interval` | `backup manager._scheduled_backup` | timer, every `backup_interval_hours` |
| 20 | HA shared aiohttp session | `api.WiserKnxClient` | injected; **not** used in pinned-cert mode |
| 21 | HA executor | `tls._fetch_fingerprint` | blocking socket off the loop |
| 22 | `__init__` | `api.WiserKnxClient` | constructs it; owns its lifetime |
| 23 | `__init__` | `coordinator` | constructs + `async_config_entry_first_refresh` |
| 24 | `__init__` | health coordinator | constructs + `async_refresh` (best effort) |
| 25 | `__init__` | backup manager | constructs + `async_start` |
| 26 | `api` | `coordinator` | locations, functions, datapoints |
| 27 | `coordinator` | `widgets.classify_function` | pure call, per function |
| 28 | health coordinator | `api.async_get_health` → `health.parse_health` | pull, every 5 min |
| 29 | health coordinator | `__init__` | `device_id` → entry `unique_id`; firmware/hw → device info |
| 30 | `config_flow` | `tls`, `identity`, `backup_utils`, `api` | probe, verify, validate |
| 31 | `__init__` | `identity.stable_id_from_legacy` | v1 unique-id migration |
| 32 | `light.py` / `switch.py` | `coordinator.data` (read), `async_write_datapoint` (write) | **different slots, see §4** |
| 33 | last-backup sensor | backup manager listener | push on every backup result |
| 34 | health sensors | health coordinator | pull from its last payload |
| 35 | buttons | backup manager / `coordinator.async_refresh_structure` | one-shot commands |
| 36 | `entity.py` | `coordinator.data`, `client.base_url` | name, area, availability, `configuration_url` |
| 37 | backup manager | `api.async_get_backup`, `backup_utils` | download, **validate as a ZIP**, name, list, prune |
| 38 | `api` | `tls.fingerprint_bytes` | builds `aiohttp.Fingerprint` once |
| 39 | `const.py` | everything | constants only, no behaviour |
| 40 | `api` | `GET /.well-known/knx` | unauthenticated; returns `api.base` |
| 41 | `api` | `GET {api_base}/locations` | also the authentication probe |
| 42 | `api` | `GET {api_base}/functions` | slow cadence only |
| 43 | `api` | `GET {api_base}/datapoints` | every poll; the whole graph |
| 44 | `api` | `PUT {api_base}/datapoints/values` | write; 202 before deciding |
| 45 | `api` | `GET /api/management/v1/custom/deviceInfo` | identity + firmware |
| 46 | `api` | `GET /api/management/v1/flashsys/Status/SystemStatus` | health |
| 47 | `api` | `POST /api/management/v1/flashsys/system/backupConfiguration` | system ZIP; the **body is the archive**, no envelope |
| 48 | `api` | `POST /api/management/v1/scada-main/general/backup` | project ZIP; same, and its size drifts upwards |
| 49 | `tls._fetch_fingerprint` | raw TLS handshake on `host:port` | **second boundary crossing**, no aiohttp, no credentials |
| 50 | Touch config | 3rd Party API | gated and asynchronous; see §4 |
| 51 | datapoint write | CONTROL group object → KNX bus → actuator | write direction |
| 52 | STATUS group object | datapoint value | read direction; may never follow 51 |
| 52a | the group object's free-text `units` field | the **scale** of a `fct.power` datapoint's published value | 🔴 **a transform with no discriminator anywhere in the payload, and the only one on this page that cannot be detected from Home Assistant at all.** The controller derives an exponent from that text (`w`, `kw`, `kwh`, `mwh`, …) and publishes the **base** unit, so a DPT 13.013 object labelled `kWh` publishes a raw `7` as `7000` with `attributes.unit` reading `Wh`. Measured by changing nothing but that text on one object: the value moved `7000` → `7` while the unit, the datapoint id and the `@type` all stood still. Two negatives follow and both are rules: **never derive an energy unit from the DPT** (13.013 is natively kWh and is published as Wh), and **never add a 1000× correction** — there is nothing to key one on. It is why **three** of the five `dpa.65531.*` quantity roles carry statistics and no unit — the other two, the cumulative meters `.52`/`.54`, are typed from the published `attributes.unit` as of 2026-12-03, because the base unit is published *beside* the converted value and so agrees with it; the forbidden thing is deriving a unit from the DPT, which this edge is about |
| 52b | a datapoint's published `attributes.unit` | the Home Assistant **unit** of a cumulative energy meter (`dic:dpa.65531.52`/`.54`) | 🆕 **read direction, and the only unit in `sensor.py` that comes from the controller rather than from a role.** New on 2026-12-03 (`55fc826`), on the owner's explicit decision. `datapoints.energy_unit` matches the label against `ENERGY_UNITS` (`Wh`, `kWh`, `MWh`) **case-sensitively** — `mWh` and `MWh` differ by nine orders of magnitude and one letter's case — and answers `None` for anything else, which leaves the reading the bare number with statistics it was before, because Home Assistant rejects an energy device class with no unit. 🪜 Why this is sound while 52a forbids deriving a unit from the **DPT**: 52a is about the *scale*, which no field reveals; this is about the *label*, which the controller publishes **beside** the already-converted value, so number and label always agree with each other. What they cannot tell you is whether the installer's free text matched the object's real DPT — if it did not, both are wrong together, and that residual risk is the one the owner accepted. 🪤 `.55` last-consumed carries the same `Wh` label and is deliberately **not** on this edge: it resets per charging transaction, so a total would read every new session as a meter rollover. The discriminator is the archetype, never the label |
| 53 | `push.WiserKnxPushManager` | `POST {api_base}/subscribe` | write; registers the callback URL, a fresh per-entry secret and every exported datapoint id. Re-asserted on startup, when the exported set grows, after delivery stops, and on a slow beat. **The subscription table is a counted resource with a ceiling** — a full one answers `503` with `"There is too many subscriptions. Free some to unblock"` in its body, which is the only reason this edge has ever failed in the field. 🪤 Its `200` is **not** the subscription object the spec describes: the body is a list of *datapoint* rows and the id of the thing just created exists only in `data[n].relationships.datapointSubscription.links.related`. `data[0].id` is a **datapoint** id |
| 53a | `push` | `GET {api_base}/subscriptions` | read; **orphan reconciliation only** — a record whose callback *path* is this entry's is deleted before a new one is made, and a record whose url cannot be read is left alone rather than deleted on a guess. 🪤 This firmware reports that url in **`attributes`**; its `meta` carries only `{"type": "subscribe.datapoint"}`. Reading `meta.url` — the shape the spec and this page's own earlier text described — matched nothing, so for as long as push has existed this edge was a **silent no-op** |
| 53b | `push` | `DELETE {api_base}/subscriptions/{id}` | write; on unload, on reload and before every re-assert. **404 counts as success on purpose** ("a record that is already absent is the state the caller wanted"), which is what made the two misreads above invisible: given a datapoint's id this edge answered 404 and reported a clean teardown, every time. A record left behind makes the controller POST at a dead listener for ever **and consumes one of the finite slots in edge 53** — measured at 25 records on one installation, each delivering all 44 datapoints under its own secret, so 24 of every 25 frames could not verify. ✅ **Both reads are now verified against the firmware that broke them**, in the field rather than by a code review: on v0.9.2 the pre-subscribe reconcile found and deleted the whole leaked pile with no hand deletion, and `GET /subscriptions` answered **exactly 1 record** an hour and a half later across the update's own restart — where the unfixed build took the count 1 → 2 on a single config-entry reload |
| 54 | controller delivery daemon | HA webhook → `push._async_handle_callback` | **inbound, and the only edge that crosses the boundary in that direction.** Unauthenticated by necessity (the controller speaks HTTP Basic, not HA auth), so the gate is `X-Callback-Signature` + `local_only`. Always answers 200. 🪤 The signature can only be checked once the whole body is buffered, so the **size is bounded before the credential is**, and since `025f226` the bound is on the *read itself*: a chunked POST carries no `Content-Length`, so the pre-read length check was no bound at all and the loop now stops one byte past `MAX_CALLBACK_BODY` (64 KiB) instead of measuring afterwards. An unauthenticated inbound endpoint is the one place on this page where "check the size after reading" is a different statement from "check the size" |
| 55 | `push` | `coordinator.async_apply_push_values` | per frame; patches the value and notifies listeners. **Never** `async_set_updated_data`, which would reset the poll timer |
| 56 | `coordinator._check_push_delivery` | `push.async_delivery_stopped` | the liveness signal, and the only one that exists: a backstop poll finding values no callback reported |
| 57 | `push` | `coordinator.async_set_push_cadence` | switches the poll between the 300 s backstop and `scan_interval`. Never switches it off |
| 58 | `GET /messaging/ws` | — | **not an edge at all**: 404 on this firmware in every form tried. The spec describes it; the controller does not serve it |
| 59 | HA diagnostics API | `diagnostics.async_get_config_entry_diagnostics` | pull, **on demand only** — a human clicking *Download diagnostics*. Never polled, never scheduled, and the only edge on this page a user triggers by hand after setup |
| 60 | entity registry + device registry + `hass.states` | `diagnostics.py` | read. The registry is the authority on **what exists**, which is the one thing a screenshot of the device page cannot distinguish from a fresh install: an entity that was created and then stopped being exported is still a row. **This is also where the system's only cross-check happens** — `diagnostics_utils.stale_entities` joins these unique ids against the ids edge 61 says are currently exported and reports the misses as `review` → `no_longer_exported`. It is a *read* on both sides and changes nothing: an empty export (a cold or failed poll) reports nothing rather than condemning every entity |
| 61 | `coordinator` | `diagnostics.py` | read-only: `data`, `entity_plan`, health, push, the backup manager, and `server_errors` / `structure_age` — two properties that exist for this edge and no other. Reads nothing from the controller, so a diagnostics download cannot disturb a poll |
| 62 | `diagnostics_utils.build_diagnostics` | a JSON file the user sends to a maintainer — **privately** | **egress, and the only one on this page that leaves for a human rather than the controller.** `redact()` is the entire gate and it matches **by key name**, so it cannot see what rides out inside a field it *keeps*: every datapoint and function `title` is an installer-chosen KNX group object name, each device row carries that name and the HA `area_id` suggested from the controller's room, and every current value is there. That is deliberate — the title is what a leftover datapoint entity is **named** from — so the file is safe privately and **not** safe to paste in public, and the only thing saying so is a sentence in `README.md`. One more unredacted field now arrives from *outside* this system: the push `reason`, which since `92bb288` can carry the controller's own sentence about why `POST /subscribe` was refused. `push_utils.safe_error_detail` is what keeps that safe, by **dropping** any explanation containing a scheme, an `@` or a dotted quad rather than trimming it — a firmware that quoted a URL back must not become the one exception to a redactor that strips the host everywhere else. See [§8](#8-confidence) for both halves: why `api_base` survives a key-name gate, and what the payload deliberately contains |
| 63 | HA device page *Delete device* | `__init__.async_remove_config_entry_device` → `identity.device_is_removable` | **a permission, asked inbound, and the only removal anything in this integration participates in.** Home Assistant does not offer the button at all unless an integration defines this hook — `config/device_registry/remove_config_entry` refuses outright — which is why 40 empty leftover devices were undeletable on the one real installation even after their entities were deleted by hand. 🪤 It is **not** the sweep [§4](#4-the-load-bearing-data-path) item 6 forbids and must never become one: it deletes nothing, schedules nothing and runs only when a user presses the button; HA does the removal. Its two refusals carry the design — an **empty** exported set answers False, because a cold or failed poll knows no function ids and a 500 would otherwise offer to delete the whole installation, and the **controller device** answers False, because deleting the entry is how that goes. A device is identified by the `function_id` suffix of its `(DOMAIN, f"{entry_id}_{function_id}")` identifier, never by its name, which on a leftover is a reused title |

---

## 2. Master diagram — Mermaid

```mermaid
flowchart TB
  subgraph EXT["External - changes with nobody in this repo acting"]
    DIST["GitHub releases, read by an UPDATE CLIENT<br/>inside HA: HACS, or HA's OWN marketplace app -<br/>and marketplace is what the one measured<br/>installation actually runs.<br/>A PUBLISHED release only;<br/>a tag alone is invisible.<br/>A PRE-release needs beta versions on in that<br/>client, and whether the measured box has them<br/>is UNDETERMINED - that is a HACS setting"]
    CI["GitHub Actions validate.yml<br/>ruff 0.17.3 pinned, pytest,<br/>compileall, hassfest at master,<br/>hacs action at main, nightly cron"]
    RC["release-candidate.yml<br/>NIGHTLY, and it SHIPS: cuts a PUBLIC<br/>pre-release vX.Y.Z-rc.N off main's tip<br/>WITH NOBODY ACTING.<br/>Never writes main - the manifest bump is<br/>a DETACHED commit the tag keeps alive.<br/>Detection IS the tag graph (first parent),<br/>so there is no state file to drift"]
    RCGATE["git archive, committed files ONLY,<br/>then scripts/check_no_house_data.py<br/>then an unzip-and-compare of every byte.<br/>A PUBLIC ASSET IS PERMANENT:<br/>deleting it does not unpublish it"]
    MIRROR["Private mirror HomelYnk-HA-rc<br/>same tag, zip and notes.<br/>WRITTEN, never read, never pruned.<br/>Fed by the OWNER'S AGENT after the run,<br/>not by the job: the PAT was declined, and<br/>the agent's own credential has push here.<br/>The job's mirror step skips with a NOTICE"]
  end

  subgraph HA["Home Assistant process"]
    subgraph HAS["HA-owned surfaces"]
      ZC["zeroconf discovery"]
      DH["dhcp discovery"]
      USR["User: Add integration"]
      CE["Config entry store<br/>data plus options, version 3"]
      ER["Entity registry"]
      DR["Device registry"]
      IR["Issue registry"]
      SR["Service registry"]
      HB["HA backup subsystem"]
      EX["HA executor"]
      SESS["Shared aiohttp session"]
      FS["config/wiser_backups/*.zip"]
      HADG["HA diagnostics API<br/>Download diagnostics,<br/>on demand only"]
    end

    subgraph INT["custom_components/wiser_for_knx"]
      CF["config_flow.py<br/>user, zeroconf, dhcp,<br/>credentials, trust_certificate,<br/>backup, options, reauth"]
      INIT["__init__.py<br/>migrate, setup, unload,<br/>service, deletes no entity,<br/>initial-backup task,<br/>and the one hook that lets a USER<br/>delete a device the export dropped"]
      COORD["coordinator.py<br/>datapoints every scan_interval,<br/>300 s while push delivers<br/>static cache 1 h / retry 5 min / die 3 h<br/>enum-verbatim writes<br/>optimistic local state<br/>a poll finding what push did not reported it dead"]
      HCOORD["health coordinator<br/>5 min, best effort"]
      BM["backup.py<br/>manager, lock, schedule, prune<br/>ZIP gate then temp, 0600, rename<br/>plus HA pre/post backup hooks"]
      APIC["api.py WiserKnxClient<br/>the only aiohttp caller<br/>5xx retried 3x<br/>api_base regex-guarded<br/>parses a REFUSAL BODY: status plus detail<br/>and keeps the HOST out of an error string,<br/>because an error string is egress"]
      PM["push.py WiserKnxPushManager<br/>webhook, per-entry secret,<br/>READS A FRAME UNDER A 64 KiB CAP<br/>(a chunked POST has no Content-Length,<br/>so the read is bounded, not measured),<br/>verify every frame,<br/>re-assert, orphan reconcile,<br/>switches the poll cadence"]
      PU["push_utils.py (pure)<br/>signature, frame decode, subscribe body,<br/>the subscription id out of a relation link,<br/>orphan match on attributes.url,<br/>safe_error_detail drops a host-shaped reason"]
      TLSM["tls.py<br/>fingerprint pin, fetch, format"]
      IDM["identity.py<br/>MAC / serial, v1 id migration,<br/>device_is_removable: refuses an EMPTY<br/>export and the controller device"]
      WID["widgets.py<br/>function URN to category"]
      DPM["datapoints.py<br/>dic:dpa archetype to widget-slot role<br/>75 mapped, 5 refused, 80 measured<br/>plus the fct.se8000 F to C fix.<br/>A power or charger quantity gets statistics<br/>and NO UNIT: the scale is a free-text field.<br/>The 2 cumulative energy meters take their<br/>unit from the published LABEL, not here (52b)"]
      PLAN["plan.py<br/>composite viability plus<br/>the platform of every leftover datapoint"]
      HLT["health.py<br/>deviceInfo plus SystemStatus parsing"]
      BU["backup_utils.py<br/>password rule, filenames, prune,<br/>ZIP parse and entry count"]
      ENT["entity.py<br/>base and datapoint entity,<br/>controller device info,<br/>async_setup_plan_entities"]
      LI["light.py<br/>on/off, brightness, RGB, RGBW"]
      SW["switch.py<br/>function and datapoint switches"]
      CV["cover.py<br/>position inverted, tilt, up/down, stop"]
      CL["climate.py<br/>setpoint, HVAC mode, preset, fan"]
      LK["lock.py"]
      BS["binary_sensor.py<br/>role to device class"]
      SEL["select.py / number.py<br/>writable enums and numbers"]
      SE["sensor.py<br/>datapoint readings, 7 health,<br/>last backup, export counts"]
      BT["button.py<br/>Create backup, Rescan devices,<br/>one per KNX scene"]
      DIAG["diagnostics.py<br/>reads both registries, hass.states<br/>and the coordinator;<br/>decides nothing, writes nothing"]
      DU["diagnostics_utils.py<br/>payload shaping, the review block,<br/>the registry-against-export join,<br/>and redact() BY KEY NAME (pure)"]
      CONST["const.py<br/>constants only"]
    end
  end

  DLOAD["Downloaded JSON file - a PRIVATE send<br/>carries the installation's own group object<br/>names, room names and values ON PURPOSE<br/>redact() gates BY KEY NAME and cannot see them"]

  subgraph CTRL["Wiser for KNX controller - not ours"]
    WK["GET /.well-known/knx<br/>unauthenticated, returns api.base"]
    TP["3rd Party API /api/w4knx/3rdparty/v1<br/>GET /locations, /functions, /datapoints<br/>PUT /datapoints/values"]
    PUSH["Push API: POST /subscribe,<br/>GET and DELETE /subscriptions/id<br/>plus the delivery daemon that POSTs back<br/>SUBSCRIPTIONS ARE COUNTED, FINITE<br/>and never pruned by the controller:<br/>a full table answers 503 and says so"]
    WS["GET /messaging/ws<br/>in the spec, 404 on this firmware:<br/>NOT SERVED at all"]
    MG["Management API /api/management/v1<br/>GET /custom/deviceInfo<br/>GET /flashsys/Status/SystemStatus<br/>POST backupConfiguration<br/>POST scada-main/general/backup<br/>backup body IS the archive, no envelope"]
    EXPORT["Export engine<br/>gated and asynchronous"]
    TOUCH["Touch widget configuration<br/>slots, channels, disable_export<br/>unreadable over both APIs"]
    GOC["CONTROL group object"]
    GOS["STATUS group object"]
    BUS["KNX bus and actuators"]
  end

  DIST -->|"installs the folder (1)"| INT
  CI -.->|"CI only, never runs in HA"| INT
  RC -->|"six gates on the exact tree (1a)"| RCGATE
  RCGATE -->|"publishes the pre-release<br/>plus its SHA256SUMS (1b),<br/>then prunes releases but<br/>KEEPS EVERY TAG (1e)"| DIST
  RCGATE -.->|"write-only archive (1d)"| MIRROR

  ZC --> CF
  DH --> CF
  USR --> CF
  CF -->|"creates entry"| CE
  CE -->|"data plus options"| INIT
  CF -->|"options change triggers reload"| INIT
  COORD -->|"ConfigEntryAuthFailed"| CF
  CF --> IDM
  CF --> TLSM
  CF --> BU
  CF --> APIC

  INIT --> APIC
  INIT --> COORD
  INIT --> HCOORD
  INIT --> BM
  INIT --> IDM
  INIT -->|"controller device"| DR
  INIT -->|"may the USER delete this device? (63)<br/>a permission, never a sweep;<br/>an empty export answers NO"| DR
  INIT -->|"insecure_tls, insecure_http"| IR
  INIT -->|"registers create_backup"| SR
  SR -->|"fans out to every entry"| BM
  HCOORD -->|"device_id, firmware, hardware"| INIT

  COORD --> WID
  COORD --> DPM
  COORD --> APIC
  HCOORD --> APIC
  HCOORD --> HLT
  BM --> APIC
  BM --> BU
  BM -->|"write and prune"| FS
  BM --> EX
  HB -->|"pre_backup refresh, never blocking"| BM
  SESS -->|"unless a cert is pinned"| APIC
  EX --> TLSM
  TLSM -->|"fingerprint bytes"| APIC
  CONST -.-> INT

  COORD -->|"entity_plan, once per poll"| PLAN
  WID --> PLAN
  DPM --> PLAN
  PLAN --> ENT
  ENT --> LI
  ENT --> SW
  ENT --> CV
  ENT --> CL
  ENT --> LK
  ENT --> BS
  ENT --> SEL
  ENT --> SE
  ENT --> BT
  COORD --> LI
  COORD --> SW
  COORD --> CV
  COORD --> CL
  COORD --> LK
  COORD --> BS
  COORD --> SEL
  COORD --> SE
  COORD --> BT
  HCOORD --> SE
  BM --> SE
  BM --> BT
  LI -->|"entities and devices;<br/>ADD ONLY, nothing in the<br/>integration removes one"| ER
  SW --> ER
  CV --> ER
  CL --> ER
  LK --> ER
  BS --> ER
  SEL --> ER
  SE --> ER
  BT --> ER
  ENT -->|"one device per function,<br/>via_device the controller"| DR

  APIC -->|"api_base discovery"| WK
  APIC -->|"reads and writes"| TP
  APIC -->|"health and backups"| MG
  TLSM -->|"raw TLS handshake, no credentials"| CTRL
  APIC -->|"subscribe, list, delete.<br/>The create answer hides the new id in a<br/>relation link; a listed record hides its<br/>url in attributes; DELETE counts 404 as<br/>success, so reading either field wrongly<br/>leaks records until the table is full"| PUSH
  PM --> APIC
  PM --> PU
  PM -->|"verified frame:<br/>patch value, notify listeners.<br/>NEVER resets the poll timer"| COORD
  COORD -->|"a change no callback reported"| PM
  INIT --> PM
  PM --> SE
  PUSH ==>|"POST signed callback;<br/>THE ONLY INBOUND EDGE.<br/>unauthenticated by necessity,<br/>gated by X-Callback-Signature"| PM
  APIC -.->|"never called, and<br/>there is nothing to call"| WS

  HADG -->|"a human clicks it;<br/>never polled"| DIAG
  ER -->|"what exists, plus each state;<br/>joined against the exported ids to name<br/>an entity whose widget was RECREATED.<br/>REPORTS ONLY - never a sweep"| DIAG
  DR -->|"controller plus one per function"| DIAG
  COORD -->|"data, entity_plan, health, push,<br/>server_errors, structure_age"| DIAG
  DIAG --> DU
  DU ==>|"JSON redacted BY KEY NAME; THE ONLY EGRESS,<br/>and the only edge that leaves<br/>for a human, not the controller"| DLOAD

  TOUCH --> EXPORT
  EXPORT -->|"functions first, datapoints 15 s plus later"| TP
  TP -->|"write lands on"| GOC
  GOC -.->|"its free-text units field sets the SCALE<br/>of what fct.power publishes, and NOTHING<br/>in the payload moves when it does (52a).<br/>The BASE unit is published though, and a<br/>cumulative meter is typed from it (52b)"| TP
  GOC --> BUS
  BUS --> GOS
  GOS -->|"read comes from"| TP
```

---

## 3. Components and responsibilities

| Component | Owns | Does **not** own | If removed |
|---|---|---|---|
| `config_flow.py` | the only place credentials, transport mode and a certificate pin are decided; probe-before-prompt for discovery; options and reauth | any runtime polling or writing | integration cannot be added or reconfigured at all; existing entries keep working until an auth or certificate failure, which then has nowhere to go |
| `__init__.py` | entry lifecycle: migrate → client → coordinator → backup manager → health → device → service → platforms → initial backup; and since `d3206dd` the `async_remove_config_entry_device` hook, which is what puts Home Assistant's **Delete device** button on a device page at all | deciding *what* the controller publishes; **it still deletes no entity and no device of its own accord** (every exported type has a platform again since v0.8.0) — the hook answers a question and the *user* presses the button | nothing loads. Without the hook specifically, a leftover device stays in the registry for ever: Home Assistant refuses `config/device_registry/remove_config_entry` for an integration that does not define it |
| `api.py` (`WiserKnxClient`) | the single HTTP chokepoint for both controller APIs; the `Accept: application/vnd.api+json` header; 5xx retry; the exception taxonomy that decides reauth vs retry; `api_base` validation; and since `92bb288` **the refusal body** — `WiserKnxConnectionError` carries the HTTP `status` and the controller's own one-line `detail`, because the exception *message* names the controller's URL and cannot be put in an entity attribute while the status and detail can. 🪤 `07e8cf7` applied that same lesson to a second path it had been missed on: a failed backup wrapped `aiohttp`'s own exception text, which names the host, into `last_error` — and `last_error` rides out through the **Last backup** sensor's attributes and through edge 62. It now carries the endpoint and the exception *class* only. The general rule is the one worth keeping: **an error string is egress**, so every message this client raises has to be written for an attribute, not for a log | interpreting values, classifying, or deciding entity state; deciding whether a `detail` is safe to publish (that is `push_utils.safe_error_detail`) | everything controller-facing stops; `tls.py`'s cert read still works |
| `coordinator.py` | polling cadence, the locations/functions cache and its staleness policy, enum-verbatim writes, optimistic local state, the auth/TLS → reauth escalation, and `entity_plan` — the plan recomputed once per successful poll and shared by every platform | HTTP, classification rules, what an entity *means*, backups | every controller entity and the Rescan button die. The backup *logic* is independent of it — but the manager and the health coordinator are **attached to** this object (`coordinator.backup_manager`, `coordinator.health`) and `hass.data[DOMAIN][entry_id]` *is* the coordinator, so every platform reaches them through it. Backups survive a failing coordinator; they would not survive deleting it |
| health coordinator | the controller-health values, on an independent 5-minute cadence, best effort | the entity graph | the health sensors go away; the entry still loads, and would stop learning its MAC/serial-based `unique_id` |
| `widgets.py` | **function**-level classification: Touch widget id → KNX URN (matched on the *whole* URN) → datapoint roles → title, in that order, to one of light/switch/cover/climate/lock/sensor/binary_sensor/scene/skip | which datapoint becomes which entity | every function would fall to the default category and the platform split would collapse |
| `datapoints.py` | **datapoint**-level roles: `dic:dpa.*` archetype → the Touch slot it came from (`DPA_ROLES`, every row measured), with the `dpt.*` type as fallback; the gauge's one exception, where the role comes from the function URN instead (`FCT_GAUGE_ROLES`) because that slot carries any DPT; the binary-token map; the `fct.se8000` F→C conversion. **75 archetypes mapped against 80 measured, with the other five refused one by one in the file for a stated reason** — that sum, not equality, is the invariant, and `tests/test_datapoints.py` now pins it so a regenerated matrix fails a test rather than relying on somebody remembering to re-add. Pure, HA-free, unit-tested | which platform a role lands on; **the unit of an energy or power quantity**, which the controller derives from a free-text field (edge 52a), so three of those rows are a number with statistics and no unit on purpose — the two cumulative meters take theirs from the published `attributes.unit`, the one place in this module where a unit comes from the payload | every entity would be back to guessing from titles and units; two `dpt.scaling` slots on one function could not be told apart |
| `plan.py` | the entity plan: which composite a function supports (`composite_is_viable`), which datapoints that composite consumes, and the platform for every datapoint left over (`datapoint_platform`). Pure, HA-free, unit-tested | reading or writing anything | platforms would each re-derive their own entity set and a datapoint could end up on two platforms, or on none |
| `health.py` | parsing `deviceInfo` + `SystemStatus` into flat values | fetching them | health sensors go blank |
| `identity.py` | the stable entry `unique_id` (MAC, then serial), the pre-0.7 id migration, and `device_is_removable` — the decision behind edge 63, which reads a device's `function_id` out of its identifier and compares it against the exported set | entity or device ids — those are keyed on `entry_id` — and the removal itself, which is Home Assistant's | entries would key on host/IP again and DHCP churn would duplicate them, and the Delete-device button would have no decision behind it |
| `tls.py` | trust-on-first-use: read a certificate without trusting it, normalise and display the SHA-256 | deciding to trust (the user does) | 🔴 **this controller could not be reached over verified HTTPS at all.** The negative is stronger than "self-signed would be inconvenient": measured 2026-11-29, the certificate carries **no X.509 extensions**, so no `subjectAltName`, and its `Subject: CN = Wiser for KNX` contains spaces — an IP host never falls back to CN and that CN is not a hostname, so **no host string validates against it**, and `px5g selfsigned` cannot emit one. `verify_ssl=True` on its own can therefore never succeed against this hardware however the user arranges their trust store, which makes the pin the *only* working mode rather than a shortcut. The client-side matrix agrees: with the correct pin all four of `verify=True`/`False`/`<ca bundle>`/unset answer 200 and all four refuse a wrong pin, so `api.py::tls_setting`'s rule — a fingerprint always wins and is never combined with `verify_ssl=False` — is the decision, and the per-call flag cannot weaken it |
| `backup.py` | the lock, the schedule, the **refusal to store a body that is not a readable ZIP**, atomic write at `0600`, prune, `last_error`, and the HA pre/post-backup hooks | the controller's backup format or password rule; whether the archive can actually be *restored* | controller backups are gone; every other entity is unaffected |
| `backup_utils.py` | the password rule, filenames, listing, pruning and the ZIP parse / entry count — pure, HA-free, unit-tested | any I/O decision | same as above |
| `entity.py` | naming, area suggestion, `via_device` nesting, the "no datapoints ⇒ unavailable" rule, role lookup for composites, the datapoint entity base (unique id = `datapoint.id`), and `async_setup_plan_entities` — the one place entities are added, on setup *and* on every later poll, and the one place that never removes any | state semantics; what the plan says | entities would lose device grouping and availability honesty, and a device added in Touch would need a reload |
| `light.py` | on/off, brightness as a percentage, RGB from the hex triplet and RGBW from the per-channel scaling slots | whether the write takes effect | dimmers and colour lights disappear |
| `switch.py` | the function-level switch, plus a switch for a writable on/off datapoint no composite took (a thermostat's fan manual mode) | — | the most-used entities disappear |
| `cover.py` | the KNX→HA position inversion, tilt, open/close via the movement object, and `STOP` as the enum member that puts a 0 on the bus | whether the actuator's stop object agrees with the controller's own stop button | shutters become a position number and a select |
| `climate.py` | the current/setpoint split, operation mode as a **preset** (not an HVAC mode), heat/cool + the `dpa.417.72` thermostat switch as the HVAC mode, fan modes, and the `fct.se8000` conversion on both directions | the thermostat obeying (202 is not confirmation) | thermostats become a temperature sensor and a setpoint number |
| `lock.py` | lock/unlock, and the fact that `ajar` is neither | — | smart locks become a select and a sensor |
| `binary_sensor.py` | the role → device-class map, the alarm/contact classes that can only come from the function, and the published-token → on/off mapping | which datapoints are binary (that is `datapoints.py`) | alarms and contacts become string sensors |
| `select.py` / `number.py` | the generic fallbacks for a writable enum and a writable number, so no exported control is invisible | role semantics | anything not modelled by a richer platform becomes read-only |
| `sensor.py` | a sensor per readable datapoint (units and device classes from the role — the controller's own unit string is refused, because it reports `C` for degrees, a Greek mu for micrograms and nothing at all for lux), the seven controller-health sensors, the **Last backup** sensor, and the exported function/datapoint counts. 🆕 **One role breaks that rule as of 2026-12-03 and it is the only one**: `ROLE_ENERGY` takes its unit from the datapoint's published label (edge 52b) and is answered per reading rather than from `_NUMERIC_ROLES`, which is also why it is the only role here with `TOTAL_INCREASING` and therefore the only one Home Assistant's Energy dashboard will accept as a source | fetching anything | every reading the controller publishes becomes invisible, and so does the controller's own state |
| `button.py` | **Create backup** and **Rescan devices** (both `EntityCategory.CONFIG`), plus one button per KNX scene number | scheduling | manual backup still available via the service; rescan and scene recall have no replacement |
| `push.py` | the push subscription's whole life: the webhook Home Assistant answers on, the per-entry signing secret, verifying every frame, re-asserting the subscription, and switching the poll between its backstop and `scan_interval`. **It is therefore the only component here that can exhaust a controller resource**, and the only one whose correctness depends on *deleting* something on the far side | deciding *state* (that is the coordinator) and decoding a value (that is `datapoints.py`); reading the response shapes that identify a subscription (that is `push_utils.py`, and both of those reads were wrong until `ba9414e`) | the integration polls every `scan_interval` and nothing else, which is exactly v0.8.0's behaviour — **and any records it has already leaked stay on the controller**, since nothing there prunes them and no other component can see them |
| `push_utils.py` | the pure parts of that: the `X-Callback-Signature` construction, the frame decode, the subscribe body, the secret, orphan matching, **the two response reads that identify a subscription** (its id, out of a relationship link; a listed record's url, out of `attributes`), and `safe_error_detail`, which turns a refusal body into one line fit for an entity attribute and drops anything host-shaped. 🪤 This file is pure, HA-free and fully unit-tested, and it is where both subscription-leak defects lived — a reminder that the test suite can only be as right as the fixture, and these fixtures were written from prose | anything needing Home Assistant | — |
| `diagnostics.py` / `diagnostics_utils.py` | the only read-only consumer of the whole graph: HA's **Download diagnostics** for an entry, assembling the entity and device registries, the coordinator's state and the entity plan into one payload, with every function's category and composite viability, every datapoint's archetype, role and platform, and the redaction that keeps password, user, host, MAC/serial and callback path out of the file. Also the **only cross-check in the system**: `stale_entities` joins the registry's unique ids against the currently exported ids, so an entity left behind by a *recreated* widget is named rather than merely unavailable. It does **not** own the other half of that: group object names, room names and current values stay in, because they are the diagnosis, which is what makes the download a private send rather than a public attachment. Pure half unit-tested | any decision — it reports the ones already taken, and writes nothing. In particular it does **not** act on its own stale list: deleting is the user's call and an entity sweep stays forbidden | the project loses its only way to see what an installation actually became; a report of a wrong entity goes back to being a screenshot, and a permanently orphaned entity goes back to being indistinguishable from a broken one |
| `const.py` | every tunable and every KNX URN | behaviour | — |
| `.github/workflows/release-candidate.yml` + `scripts/rc_version.py` + `scripts/check_no_house_data.py` + `scripts/mirror_backlog.py` | **the publishing path, and the only part of this repo that acts on its own.** The workflow decides whether there is a candidate to cut (out of the tag graph, statelessly), bumps `manifest.json` on a detached commit, re-runs all six gates on that exact tree, builds the asset from `git archive`, publishes a public pre-release, mirrors it privately and prunes releases while keeping tags. `rc_version.py` answers "what is the next `X.Y.Z-rc.N`" from a tag list — the base is the next *minor* of the highest **stable** tag rather than anything read out of the manifest, and `N` counts **tags** rather than releases, because releases are pruned and counting them would hand one version to two trees. `check_no_house_data.py` refuses a few precise shapes (an IPv4 literal, a MAC including this hardware's own bare OUI forms, a KNX group address, a credential matched against the controller's own password rule so the shipped `"password": "Password"` UI labels do not trip it, a long opaque token of the push-secret shape, a non-code file, and too many entity ids in a data file). 🆕 **`mirror_backlog.py` (`753158f`) owns the one decision in that path that is no longer the job's**: which published candidates the private mirror is missing. It exists because the mirror leg moved out of the run on 2026-12-02 (edge 1d), and it is a *script with tests* rather than a sentence in a routine because this channel has already paid once for leaving its one consequential decision untested — it refuses to act on an **empty** public release list (a failed read is an empty list, not an empty channel, the same guard as edge 63's empty export) and it only ever **adds**, since the mirror is deliberately never pruned and a tag only the mirror still holds is the channel working | **anything that reaches a device.** Nothing here installs, deploys, or talks to a controller or a Home Assistant: a candidate is published and installing it is an owner operation, per controller, on a house somebody lives in. It also owns no *promotion* — a candidate never becomes a stable release by itself. None of these four files is shipped into Home Assistant or imported by the integration, and `mirror_backlog.py` owns no *action* either — it prints a list and a human or an agent acts on it | candidates stop appearing and the project returns to hand-cut releases only. Removing `mirror_backlog.py` costs the mirror its reconciliation and nothing else, because the mirror is never read. Removing `check_no_house_data.py` alone is the dangerous one: the `git archive` half would still bound the artefact to committed files, and nothing would then read their *content*, which is the half this repo's own history says is needed |

### Explicitly not part of this system

- **No restore.** Backups are downloaded only. Recovery is a manual upload in the controller's own
  web UI with the backup password. There is no code path that can restore, and deliberately so.
- **No controller administration, and this is now a policy choice rather than a limitation.**
  Measured 2026-11-22: the `management` route is **39 operations** wide and every one answers 200
  to the credentials this entry already holds — including `POST scada-main/general/restore`,
  `flashsys/system/RestoreConfiguration`, `PATCH flashsys/system/hostname`, `PATCH
  flashsys/Network/KNCConnection` (the KNX connection itself), `POST flashsys/system/AdminAccess`
  and `DELETE scada-main/ErrorLogs`. This integration calls **four** of them (health ×2, backup
  ×2). An earlier revision of this page and of `docs/controller-api.md` said no path to the others
  existed; that was wrong, and it was wrong in the direction that matters — a one-tap restore in
  Home Assistant is one POST away. Reboot and shutdown really are absent from this surface. Two
  values must stay out of entities, attributes and any future diagnostics: the BACnet settings'
  `Password` field, and the **service tag** `custom/deviceInfo` returns (`health.parse_health`
  publishes neither; see [§8](#8-confidence) for what is still unresolved about that field).
- **No WebSocket.** `GET /messaging/ws` **answers 404 on this firmware in every form tried** — it
  is specified and not served, so the websocket is not "the harder option", it is not an option.
  Do not write a frame encoder for it; re-probe after a firmware update instead of assuming it
  stays absent. The *other* route is no longer absent from this system: `POST /subscribe` is
  implemented in `push.py`, on by default, and `manifest.json` now declares `iot_class:
  local_push`. **Polling did not go away** — it is the backstop, because push fails silent and
  nothing on the controller restarts the daemon that delivers it. The protocol and its traps are
  in [§8](#8-confidence) and [docs/controller-api.md](controller-api.md) §3.
- **No scenes, schedulers or automations from the controller's own engine.** They exist on the
  LogicMachine side (Configurator `scenes`, `schedulers`, the automation plugin) and the 3rd-party
  API does not expose them — all of those paths answer 404 locally. A KNX `fct.scene` *function*
  is exposed, as one button per published scene number, because that is a datapoint write.
- **No colour temperature, no transitions, no effects — and colour temperature is not a gap here,
  it is absent from the controller.** Measured 2026-11-27 over the whole widget catalogue, not
  sampled from one installation's dump: across **47 widget types and 269 distinct slots** — re-checked
  on 2026-11-30 against a regenerated matrix of **49 types and 281 slots**, same answer — the only
  colour slots are `se-rgb-dimmer`'s `rgb`/`rgb-status` (DPT 232.600, the hex triplet) and
  `se-rgbw-dimmer`'s per-channel red/green/blue/white (DPT 5.001) — exactly the five rows already
  in `DPA_ROLES`. **There is no colour-temperature or tunable-white slot on any widget**, so no
  `dic:dpa.*` archetype for one can exist and none may be invented. Three corroborations: the nine
  lighting-system widgets publish only DPT 1.001, 5.001, 9.001 and 232.600; the catalogue's slot
  datatypes are the majors 1, 5, 7, 9, 12, 14, 16, 20 and 232, with no 7.600 and no
  242/249/250.600; and DPT **250.600**, which the controller's own datatype catalogue labels "3
  byte DALI brightness and color temperature control", is used by **no slot of any widget** — the
  two DALI group widgets expose only a 1.001 switch and a 5.001 value. The two apparent back doors
  are both shut: the catalogue's single 2-byte-unsigned slot is `se-air-quality`'s read-only
  `tvoc-index`, and `se-gauge`'s generic slot (`dpa.417.65`/`dpt.generic`, the one slot carrying an
  arbitrary DPT) is `writable: false`. 🪤 A multi-channel dimmer's spare channel *is* a writable
  0–100 % path to a CCT actuator that accepts DPT 5.001 — and it is unusable as one **here**,
  because each channel exports as its own separate `fct.dimming` function carrying the **same**
  `dpa.418.61`/`.63` archetypes as plain brightness, so nothing in the data distinguishes it from a
  dimmer. That is [§4](#4-the-load-bearing-data-path) item 12's rule meeting the one case where the
  discriminator genuinely does not exist. Colour temperature therefore belongs to Home Assistant's
  own KNX integration over KNX/IP, alongside this one — the same route that retired the
  controller-side-app idea (SMA-246). Do not file it here as a gap again.
- **No history backfill from the controller.** `vis/graph` is the only series endpoint, it reads
  the `objectlog` table rather than the trend configuration, and object ids are recycled: a
  freshly created object came back carrying 100+ rows left by previous occupants of its id.
  Recorder history is Home Assistant's own.
- **No backup download from the HA UI, and no copying backups elsewhere** (e.g. `/media`).
- **No pagination.** Deliberate: `?offset=`/`?limit=` are ignored by this firmware.
- **No `title` writes.** `PUT /functions|locations/attributes` answers 405; renaming happens in HA.

---

## 4. The load-bearing data path

`GET /datapoints` is the load-bearing request: the entire entity graph is built from it, once per
`scan_interval`. Everything below is on that path or on the write path that mirrors it.

```mermaid
flowchart TB
  W0["Touch widget channel"] -->|"GATE 1: needs BOTH a write object<br/>AND its status feedback object"| W1["Channel is exportable"]
  W1 -->|"GATE 2: disable_export,<br/>only honoured as a real JSON boolean;<br/>the integer 1 is stored and ignored"| W2["Channel is exported"]
  W2 -->|"GATE 3: asynchronous.<br/>Function appears FIRST,<br/>datapoints attach 15 s later,<br/>minutes under config churn"| F["fct.* function plus its datapoints"]

  F --> G1["GET /functions - slow cadence only"]
  F --> G2["GET /datapoints - every poll"]

  G2 -->|"GATE 4: 5xx retried 3x,<br/>then UpdateFailed = no new data.<br/>NEVER an empty installation"| CD["coordinator.data"]
  G1 -->|"GATE 5: cached 1 h.<br/>Refresh failure keeps serving the cache,<br/>retries at 5 min, dies at 3 h"| CD

  CD -->|"join on schneider:parentFunction"| FN["functions with datapoints attached"]
  FN -->|"classify_function:<br/>widget id, then WHOLE URN,<br/>then datapoint roles, then title"| CAT["category: light, switch, cover,<br/>climate, lock, sensor,<br/>binary_sensor, scene, skip"]
  FN -->|"datapoint_role:<br/>dic:dpa.* archetype = the widget slot,<br/>dpt.* only as fallback,<br/>and for a gauge ONLY the function URN,<br/>because that slot takes any DPT"| ROLE["role per datapoint"]
  CAT --> PLAN["plan_entities"]
  ROLE --> PLAN
  PLAN -->|"composite_is_viable:<br/>no writable slot = no composite,<br/>so a misread category degrades<br/>to sensors instead of breaking"| COMP["composite entity:<br/>light, switch, cover, climate, lock"]
  PLAN -->|"every datapoint the composite<br/>did not consume"| DPE["datapoint entity:<br/>sensor, binary_sensor,<br/>select, number, switch, button"]
  COMP --> E["HA entity"]
  DPE --> E
  E -->|"GATE 6: the plan is recomputed on every<br/>successful poll and new entities are added.<br/>Nothing is ever removed, because a<br/>missing datapoint means a failed read"| REG["entity registry"]

  E -->|"TRANSFORM: percent to 0-255 for brightness,<br/>100 minus position for a cover,<br/>F to C for fct.se8000.<br/>And the one UNIT read off the payload:<br/>a cumulative energy meter, case-sensitively,<br/>else a bare number (52b)"| HAST["HA state - read path"]
  E -->|"TRANSFORM: the same, inverted - except<br/>brightness FLOORS AT 1 percent,<br/>so the write is not the read's inverse"| WR["write value"]

  WR -->|"GATE 7: value replaced by the<br/>datapoint's own enum member, verbatim"| PUT["PUT /datapoints/values"]
  PUT -->|"GATE 8: 202 Accepted means<br/>WELL-FORMED, not APPLIED"| CTL["CONTROL group object"]
  CTL --> BUS["KNX bus, actuator"]
  BUS --> STAT["STATUS group object"]
  STAT -->|"ASYMMETRY: this is what the<br/>datapoint VALUE reads back.<br/>If no actuator bridges control to status,<br/>it NEVER follows the write"| G2

  PUT -->|"optimistic: coordinator mutates<br/>its own cached value in place"| HAST
```

### Walked through, with the places the obvious model is wrong

1. **A channel is not a device, and a widget is not a device.** One Touch widget publishes 1..N
   functions, of possibly *different* types. A 6-gang light switch with all 18 slots filled gives
   **6** `fct.switchingLight` functions; `se-logic-thermostat` at full slots gives **25 functions
   and 48 datapoints**. All of them share one `schneider:widgetId`. So grouping is by
   `schneider:parentFunction` and every match is enumerated — stopping at the first match yields
   one plausible-looking entity while five channels silently go missing.

2. **A missing device is usually not a bug.** Three separate controller-side gates (above) can hide
   a correctly configured widget, and only one of them is visible in the function/datapoint graph.
   A channel with a write object but no status feedback is simply never exported, even where the
   Touch documentation calls the feedback optional.

3. **A function with no datapoints is a normal state, not an empty device.** `entity.py::available`
   returns False for it rather than reporting a confident "off" that ignores every command.

   🆕 It happens on the way **out** as well as on the way in, which the publish-order gate above
   does not cover. Measured on a `fct.power` teardown (2026-11-27): its datapoints were withdrawn
   **~30 s before the function was**, so a function can serve zero datapoints while being deleted
   as well as while being created. Nothing needed handling for it — a zero-datapoint function
   correctly yields no entity in both directions — but it does mean a non-zero
   `composite_not_viable` in a diagnostics file is not by itself a defect: read the function's
   `datapoint_count` before treating it as one.

4. **A failed read is not an empty installation.** `/datapoints` and `/functions` answer 500
   intermittently — most often while the controller recomputes its export — and *permanently* while
   an `se-danfoss-thermostat` widget has its `object-device-status` slot populated. `api.py` retries
   5xx three times (0.5 s then 1.0 s); the coordinator then raises `UpdateFailed`, which makes
   entities unavailable and removes nothing. After 3 consecutive refusals the log names the Danfoss
   cause, because nothing in HA looks wrong.

5. **The structure is up to an hour stale by design.** Locations and functions are cached for
   `STATIC_REFRESH_INTERVAL` (1 h). Two things shorten that: a datapoint referencing a function or
   location id the cache has never seen triggers one extra refresh (de-duplicated through
   `_unresolved_refs`, so an orphan datapoint costs one refresh and not one per poll), and the
   **Rescan devices** button forces it. If refreshes fail the cache is still served, retried every
   5 minutes, and abandoned at 3 hours — at which point entities go unavailable rather than serving
   stale structure forever.

6. **Entities follow the plan, and the plan only grows.** Every platform registers the same
   helper (`entity.py::async_setup_plan_entities`), which reads `coordinator.entity_plan` at setup
   *and* on every coordinator update, and adds whatever key it has not seen before. That is what
   makes a widget added in Touch appear without a reload — it has to be, because a function is
   published seconds to minutes before its datapoints, so the set at setup time is routinely
   incomplete. The deliberate asymmetry: **nothing is ever removed**, because a datapoint missing
   from a poll means the controller did not answer (or the installer set `disable_export`), not
   that a device is gone. Stale entities are left for the user to delete; up to v0.7 the entry
   setup deleted "leftover" entities instead, which is exactly the behaviour a 500 could weaponise.
   The plan is computed once per poll in the coordinator rather than once per platform, because
   `se-logic-thermostat` alone can produce 25 functions and 48 datapoints.

   🪤 **The price of that rule is a state nothing in Home Assistant can explain, and it is paid
   whenever a widget is recreated rather than edited.** Entity unique ids are keyed on the
   controller's `function_id` / `datapoint.id`, and those ids are *stable across edits and
   renames* (measured) — but a widget deleted and rebuilt, which is what a bulk import does,
   publishes **new** ones. So the replacement arrives as a fresh set of working entities while the
   old set stays in the registry for ever, permanently unavailable, under whatever names and areas
   it had been given, sitting next to its own duplicates. A failed read looks identical from the
   device page and recovers by itself; this never does. Since `b08ab04` the one place that can tell
   them apart is `diagnostics_utils.stale_entities`, which joins the registry's unique ids against
   the ids the export currently carries and lists the misses as `review` → `no_longer_exported`
   with the id each is still looking for. Three details in that join are load-bearing: it matches
   **any** dashed id inside the unique id rather than the tail, so a scene button — whose unique id
   ends in its enum member — is matched on the datapoint in the middle of it, and the `entry_id` is
   plain hex so it cannot collide; an entity carrying no controller id at all is one of the
   controller device's own (health, backup, push, the export counts) and is never stale; and an
   export of **zero** ids reports nothing, because a cold or failed poll would otherwise condemn
   every entity in the registry — the same 500 that makes a sweep dangerous would make this
   diagnostic lie. It only reports. Deleting is the user's call, which Home Assistant already
   offers on an unavailable entity.

   🆕 **That join has now run on a real installation, and it found the rule's cost being paid by
   this project rather than by the owner.** Read 2026-11-29: **114** registry entities against a
   plan of 28, **73** unavailable, and the 73 unavailable are *exactly* the 73 `no_longer_exported`
   — the mechanism confirmed. But **60 of the 73 were this project's own scratch widgets**, built
   and torn down on the owner's live controller by the measurement rigs that produced half of
   [§8](#8-confidence); only 13 were the owner's own re-created tiles, and **7** of the strays are
   named `Function <uuid>` because a rig created a widget with no title. Two rig widgets are still
   exported, and the only `climate` entity on that installation is one of them. So the rule to carry
   is wider than "recreating a widget costs you entities": **every measurement taken against a live
   controller spends that installation's entity registry permanently, and nothing in this repo will
   ever clean it up.** Tear a scratch widget down *and* delete its entities by hand. And still do
   not add a sweep: the fault here is in how the evidence was gathered, not in the never-remove
   rule, which is the only thing standing between a 500 and the registry.

   ✅ **Since `d3206dd` there is one sanctioned way out, and it is a door rather than a broom.**
   Deleting the stale *entities* never removed their *device*, so the registry kept 40 empty
   devices that Home Assistant would not delete — it refuses
   `config/device_registry/remove_config_entry` unless the integration defines
   `async_remove_config_entry_device`, which this one did not. It does now (edge 63), and the
   distinction from a sweep is the whole of it: **nothing is scheduled, nothing is scanned and
   nothing is deleted by this integration.** Home Assistant asks "may the user delete this
   device?", `identity.device_is_removable` answers from the same exported set the plan is built
   from, and a human presses the button. The two refusals are where the never-remove rule survives
   inside the new permission: an **empty** exported set answers no, because a cold or failed poll
   knows no function ids and the same 500 that makes a sweep dangerous would otherwise offer to
   delete every device on the installation; and the controller device answers no, because deleting
   the entry is how that goes. 🚤 It reaches an installation only after a release **and a Home
   Assistant restart** — the update client writes the file but the module is already imported, so a
   config-entry reload will not pick the hook up.

   ✅ **All of that has now happened, which makes this the one item in §4 with a field witness
   rather than a code reading.** On the stable v0.10.0 and after a 51 s restart, the entry reported
   `supports_remove_device: true` and **40 of 40** removals were permitted, taking the registry
   **69 devices → 29** with all **41 entities untouched** and still 29 a poll cycle later — so the
   permission works, the dynamic add path did not re-create what a user deleted, and the 40 empty
   devices the paragraph above describes are gone. 🪤 The **three refusals were deliberately not
   tried there**, and that is the rule rather than an omission: each is unit-tested, and a refusal
   that wrongly answered yes on a live house would delete a real device and take its history.

7. **Read slot ≠ write slot.** A widget's control and status objects collapse into **one**
   datapoint: its `value` is the status object, a write to it drives the control object. So both
   optimistic *and* pessimistic state are wrong in general — where an actuator bridges control to
   status the value follows shortly, where nothing does (a lone KNX output) it never follows. The
   integration therefore updates its own cached value optimistically and **never** does
   write-then-verify-else-error.

8. **202 means well-formed, not applied.** A value that is not a member of the datapoint's `enum`
   *verbatim* is accepted and silently discarded: on the same writable switch datapoint `on`
   produces a telegram while `1` and `true` produce nothing. `coordinator._enum_member` maps the
   value onto the published spelling case-insensitively and logs a value that matches no member,
   because nothing else will report it. It reads the enum from the *last poll*, so a datapoint that
   was not in the last successful poll gets no enum mapping.

9. **Optimistic state works by reference sharing.** `async_write_datapoint` mutates
   `self.data["datapoints"][id]["value"]` in place. Entities read through
   `function_data["datapoints"][dp_id]`, which is the *same dict object* — `_async_update_data`
   attaches datapoints by reference. The optimistic update is visible to entities only because of
   that aliasing; a defensive `deepcopy` anywhere in that assignment would silently break it.

10. **Values are already in engineering units.** A `dpt.scaling` raw 128 is published as `50` with
    `unit: "%"`. Re-deriving a percentage from 0–255 would be wrong by 2.55×, so the published
    percentage is used as a percentage throughout. The 0–255 conversion in `light.py` is purely
    HA-side, between HA's brightness scale and the controller's percent.

    🔴 **But *which* engineering unit is an installer's free text, and that is the one transform on
    this page nothing in Home Assistant can see.** Measured 2026-11-27 and corrected 2026-11-28
    (edge 52a): the controller derives an exponent from the group object's own `units` string
    (`w`, `kw`, `kwh`, `mwh`, …) and publishes the **base** unit, so a DPT 13.013 object labelled
    `kWh` publishes a raw `7` as **`7000`** while `attributes.unit` reads `Wh`. The A/B is what
    makes it load-bearing rather than a curiosity: on one object, one bus value and one datapoint
    id, with nothing changed but that text, the published value moved `7000` → `7` while the unit,
    the datapoint id and the `@type` all **stood still**. So reading the published unit is
    necessary and *not* sufficient, deriving a unit from the DPT is wrong (13.013 is natively kWh
    and is published as Wh), and there is no field to key a correction on. Three rules, all of them
    negative: never derive an energy unit from the DPT, **never add a 1000× correction**, and read
    an unexplained 1000× step as a units edit rather than a device fault. It is why **three** of
    `datapoints.py`'s five `dpa.65531.*` quantity rows give a parsed number with long-term
    statistics and **no unit at all** — a bare number is the honest answer when Wh and kWh are
    indistinguishable from the *type*, and a guessed unit would be wrong on an energy dashboard by
    a factor of a thousand. ⬛ The other two, the cumulative meters `.52` and `.54`, are typed from
    the published `attributes.unit` as of 2026-12-03 (`ROLE_ENERGY`): the label is not the scale,
    and because the controller converts into the base unit *and* publishes that base unit, label
    and number always agree with each other. What remains undetectable — and is the owner's
    accepted risk, not a solved problem — is whether the installer's free text matched the object's
    real DPT; if it did not, both are wrong together. 🪤 It also sets a trap for any future rig: writing a raw value and comparing it to the
    published number will report a working read path as broken, the same trap as `dpt.scaling`,
    three orders of magnitude louder.

11. **That percent↔255 conversion is lossy in both directions, truncating, and the write is not
    the read's inverse.** `int(percent/100*255)` on read; on write `int(brightness/255*100)`
    **floored at 1 % for any non-zero brightness** (`b7c69ae`, v0.8.1-beta.1). Consequences, from
    the code: HA brightness 128 writes 50 % and reads back **127**, and HA brightness 1 writes 1 %
    and reads back **2** — so the bottom of the slider moves one step on its own. The floor is
    there because the alternative was worse than a rounding artefact: 1 of 255 is 0.4 %, which
    truncated to 0 %, and 0 % is *off*, so the end of the slider a user reaches for to dim a light
    all the way turned it out instead. `turn_off` still writes a real 0 — the floor applies only to
    a brightness the user asked for. None of this is controller behaviour.

12. **Datapoint selection is by archetype, not by title or unit.** Each datapoint carries a
    `dic:dpa.*` archetype that identifies the Touch **slot** it came from, which nothing else in
    the API exposes: `dpa.800.65` is a shutter's height and `dpa.800.66` its slats, `dpa.65533.51`
    a battery level and `dpa.65533.52` its low-battery flag, although each pair shares one
    `dpt.*`. The sharpest case is a thermostat, which publishes **two** writable `dpt.switch`
    datapoints — `dpa.417.72` is the thermostat's own on/off and `dpa.417.70` its fan manual mode —
    so a lookup by type alone would turn the fan off when Home Assistant asked for the thermostat.
    Titles are user-defined KNX group-object names in the installer's own language and are used
    for nothing but a last-resort category guess. A dimmer that publishes only brightness
    correctly has *no* switch datapoint; `is_on` and the turn on/off calls fall back to brightness.

    **One slot defeats this on purpose, and it is the exception that proves the rule.** A gauge's
    `dpa.417.65` means "whatever the installer wired here": the slot carries an arbitrary DPT, so
    the archetype genuinely cannot say what the reading is, and a role invented for it would be
    wrong for every gauge measuring something else. What *can* speak is the **function**: a
    gauge's `gauge-device` setting is published as a second `@type`
    (`urn:knx:fct.schneider.weather.humiditySensor`), so `datapoints.FCT_GAUGE_ROLES` types that
    one datapoint from the function URN — exact whole-URN keys only, since the "Other device"
    option composes that string from **unvalidated free text**, and `fct.schneider.generic` (what
    an unconfigured gauge *and* every temperature gauge publish) is never typed. A unit is claimed
    only where every DPT the quantity can arrive in shares it; a power gauge is kW or W with
    nothing published to tell them apart, so it becomes a number with statistics and no unit.
    🪤 That holds even for a gauge set to **Energy meter**, which is the one case that now reads as
    an inconsistency beside edge 52b: a gauge publishes `dpt.generic` with an **empty** unit
    whatever its Device setting says, so there is no label to fall back on, and the untyped number
    is the only honest answer. The promotion of 2026-12-03 was asked and answered about an Energy
    *equipment*'s cumulative slots, not about this one.

13. **Match on the whole URN.** Vendor types exist
    (`urn:knx:fct.schneider.logicThermostat.type.thermostat`). Splitting on `.` and taking the last
    segment reads that as `thermostat`; taking the segment after `fct.` reads it as `schneider`.
    `widgets.py` substring-matches the full URN for exactly this reason.

14. **A misclassified function degrades, it does not break.** `plan.py::composite_is_viable`
    refuses to build a composite whose datapoints cannot drive it: `fct.temperatureAir` with one
    reading and `fct.iTRV` with one heating demand are both classified climate and both fall
    through to plain sensors rather than becoming thermostats with no controls. Everything the
    composite does not consume becomes its own entity, so the worst case of a wrong category is a
    sensor where a richer entity could have been — never a missing reading.

15. **Two transforms are asserted, not measured.** A KNX height position counts travel *downwards*
    (0 % = fully up) while Home Assistant counts how far a cover is *open*, so `cover.py` inverts
    it; that is the KNX convention and HA's own KNX integration default, but this project has not
    verified it against a real actuator. And `fct.se8000`'s F→C conversion is measured on the
    *published* value only: undoing it on the read path follows from that measurement, while
    redoing it on a setpoint write has never been seen on a bus. Both are called out in the README
    with a request to report a mismatch.

16. **The cover stop object writes the member that puts a 0 on the bus** — `decrease`, for the
    `increase,decrease` enum this controller publishes on a `dpt.step`. Measured end to end on a
    live `fct.blindsVertical` on 2026-11-22: through the API `increase` put raw `01` on the stop
    group object and `decrease` put raw `00`, and Schneider's own Touch widgets
    (`se-shutter-vertical`, `se-shutter-horizontal`, `se-shutter-rotary`) all write literal `0`
    there from their stop button. Two independent lines, one from the bus and one from the
    vendor's own front-end, and they agree.

    The earlier **inference was wrong, in the direction that would have mattered**: it read
    `increase` → raw 1 → DPT 1.010 *Stop*, when DPT 1.010 has 0 = Stop, so the member it named
    was the one that moves a shutter. What saved it was refusing to ship an inference — item 15's
    rule applied to the one case where being wrong costs movement rather than a no-op.

    The member is resolved through `datapoints.enum_member_for_bit`, from a table of measured
    token → bit pairs, rather than hard-coded: a member encodes to its own DPT's bit and not to
    its position in the published list, so the only safe way to ask for "the member that sets this
    bit" is a lookup that can *fail*. When it fails, `STOP` is not advertised — an enum this
    project has never measured still gets no guess.

### The push subscription lifecycle (the one path that holds state on the controller)

Everything else on this page is stateless across the boundary: a poll asks, the controller answers,
and nothing is left behind. `POST /subscribe` is the exception — it **creates a record on the
controller that outlives the request, the entry reload and Home Assistant itself** — which is why it
is the only path here with a resource-exhaustion failure mode, and why its *teardown* is as
load-bearing as its setup.

```
   _async_assert()   on startup, when the exported set grows, after delivery
                     stops, and on a slow beat
   |
   v  resolve HA's own URL        -> none? status=failed, poll at scan_interval, retry
   v  register the webhook        -> the path is derived from the entry id
   v  secret = None               <- nothing is accepted while there is no subscription
   |
   v  _async_drop_subscriptions()  THE HALF THAT WAS BROKEN FOR AS LONG AS PUSH EXISTED
   |     for each id we think we own:  DELETE /subscriptions/{id}
   |        GATE: 404 counts as SUCCESS ("already absent is what the caller wanted"),
   |              so a WRONG id is indistinguishable from a clean teardown
   |     then reconcile: GET /subscriptions, keep records whose callback PATH is ours
   |        the url is in attributes.url   (meta carries only the subscription TYPE)
   |        a record whose url cannot be read is LEFT ALONE, never deleted on a guess
   |
   v  POST /subscribe  {data:[{id,type:datapoint}...], meta:{url,secret,type}}
   |     GATE: the subscription table is FINITE and the controller never prunes it.
   |           Full => 503, and the BODY names the fault; the status alone does not
   |     the 200 body is a list of DATAPOINT rows, each with its current value.
   |     The new subscription's id is ONLY in
   |       data[n].relationships.datapointSubscription.links.related
   |     => data[0].id is a DATAPOINT id. Storing it leaks the record, for ever
   |     a re-subscribe DUPLICATES rather than replaces, so a missed delete is a leak
   |
   v  status=pending (NOT live). Only an arriving callback slows the poll to 300 s
```

Asymmetries on it, and they are the reason push was down on the one real installation for two days:

- **The create answer and the delete argument are different objects.** The spec describes a
  subscription object; this firmware answers datapoint rows and puts the subscription id in a
  relationship link. Both ids are well-formed UUIDs, so the wrong one looks right everywhere except
  on the controller.
- **The one error that is indistinguishable from success is the one this path relies on.** `DELETE`
  treating 404 as success is correct in itself — a re-assert must not fail because a record is
  already gone — but it means *no* teardown can ever report a wrong id. The leak was therefore
  silent on both sides: the delete said fine, and reconciliation, reading `meta.url` on a firmware
  that reports `attributes.url`, matched nothing and said there was nothing to reconcile.
- **Leaking is not idempotent, it is cumulative and terminal.** A duplicate subscription is not
  merely untidy: each one delivers every datapoint under its *own* secret while Home Assistant keeps
  only the newest, so N records mean N× the traffic with (N−1)/N of it unverifiable — and the table
  fills. Measured: 25 records, 44 datapoints each, then a `503` on a body of **one** id.
- **The ceiling is 25 records, and it counts records rather than datapoints.** 🆕 Measured
  2026-11-29 (`docs/controller-api.md` §3f): 24 probe records of 44 ids each — 1056
  datapoint-slots — were accepted and the 25th record refused, exactly as 24 one-id records were.
  So breadth is free, records are not, and the leak above was terminal at the 25th re-assert on an
  installation of *any* size. The rule is still "finite and leaking is fatal", and the code still
  encodes no number: knowing the value is for reasoning about headroom, not for branching on it.
- 🆕 **A stray subscription pointing at a listener that is gone is not inert — it costs the
  controller.** With 24 records × 44 datapoints registered against a blackholed address, that
  controller's **TLS handshake began timing out** and one `DELETE` needed a retry; the control run,
  24 records × 1 datapoint against the same dead address, cost nothing measurable. So the price
  tracks subscribed datapoints × undeliverable callbacks, not record count. The mechanism is **not**
  measured and must not be guessed — the obvious reading is contradicted by a 12.5 h subscription
  delivering 0 callbacks — but it is a second, independent reason the leak was harmful, since a
  stray from an entry whose webhook path has changed points at nothing. Read "the controller got
  slow" as a possible symptom of exactly this.
- **A refused subscribe is the only place the controller explains itself in prose.** `503` names a
  layer; `"There is too many subscriptions. Free some to unblock"` names the fault. The client
  discarded that body for two days of hypothesis-ranking, which is why `api.py` now keeps it and
  `safe_error_detail` publishes it — minus anything host-shaped, because it lands in an entity
  attribute and in edge 62's download.
- ✅ **The fix is verified in the field, and the mechanism that verifies it is the teardown doing
  its job before the setup.** `_async_assert` calls `_async_drop_subscriptions(reconcile=True)`
  **before** it subscribes, and the callback path it matches on is derived deterministically from
  the entry id — so the orphans a previous run left behind carry *this* entry's own path, get
  listed, matched and deleted, and the subscribe that follows is the first one under the ceiling.
  Measured within the hour of v0.9.2 reaching the owner's installation (2026-11-29): a controller
  whose table was full, no hand deletion of any kind, and the Push sensor at **`pending` with all
  44 datapoints subscribed**; `GET /subscriptions` answered **exactly 1 record** an hour and a half
  later, across the update's own restart. So an affected installation can simply take the fix.
- 🪤 **Before it, a hand repair bought about half a day.** The same installation's sensor was
  repaired to `pending` at 00:59 and was back to `failed` at **13:30 the same day** on a build
  carrying neither fix — one `pending` band between two `failed` ones. That is the measured refill
  rate of the leak, and it is why the release rather than the repair is what closes this.
- **`pending` is the correct state for a healthy quiet house.** Registration succeeding only moves
  the status to `pending`; the cadence stays at `scan_interval` until a callback actually arrives.
  A measured startup has the REST surface answering at 25 s and the first callback at 39.6 s, so
  there is a window in which everything answers and nothing is delivered — and on a house with no
  activity that window has no end. `pending` with `callbacks_received: 0` is not evidence of a
  fault.

### The backup path (the project's actual main feature)

```
trigger: schedule (every backup_interval_hours, default 24) | Create backup button
       | wiser_for_knx.create_backup service (fans out to EVERY loaded entry)
       | HA pre-backup hook | initial backup after setup (2 attempts, 60 s apart)
   |
   v  async with self._lock      <- serialises every trigger; no concurrent downloads
   v  configured?  -> password must pass the controller's rule (>=8, upper, lower, digit)
   |                  an empty/invalid password raises and backups are simply skipped
   v  POST backupConfiguration  -> system ZIP   (180 s timeout)
   v  POST scada-main/general/backup -> project ZIP
   |     BOTH downloads complete before anything is written
   |     400 => password rule violated; 401/403 => auth; timeout => connection error
   v  executor, then PER KIND in order (system, then project):
   |     GATE: zip_entry_count parses the body. HTTP 200 is NOT evidence:
   |           the body IS the archive, so a JSON error or a login page
   |           answered with 200 is refused here and never stored
   v     write wiser_<host>_<kind>_<ts>.zip.tmp, chmod 0600, rename
   v  prune: keep newest `backup_keep` (default 7) PER KIND and PER HOST
   v  last_backup / last_error / last_files -> listeners -> Last backup sensor
```

Asymmetries on it:

- **The status code proves nothing about the body.** There is no JSON envelope and no `success`
  key: the body *is* the archive. So the only check that means anything is parsing it, which is
  why `zip_entry_count` runs before any write. Equally, the check that looks obvious is the wrong
  one — the project archive's **byte size drifts upwards** on its own because the controller's
  trend data lives inside it, while the entry count stays put. A size band would reject a good
  archive exactly when a restore matters.
- **The gate proves "readable ZIP", not "usable backup".** `zipfile` lists entries of a
  password-protected archive without the password, so the parse never needs it — but it also
  never opens an entry. A well-formed archive with **zero entries passes** (the unit tests assert
  that a zero-entry ZIP is valid), and no code path anywhere in this repo has ever restored one.
- **A per-kind failure is not all-or-nothing.** `_store` validates *and writes* one kind at a time
  in `BACKUP_KINDS` order — `system`, then `project`. If the system body is a ZIP and the project
  body is not, the freshly written **system file is already renamed into place** when the project
  one raises, `prune_backups` never runs for that round, and `last_backup` / `last_files` are left
  at their previous values while `last_error` is set. So the **Last backup** sensor reports a
  failure next to a new file on disk that it does not list. Only the single-kind refusal is
  covered by a test; this interleaving is read from the code (confirmed by running `_store`
  against a temp directory, see [§8](#8-confidence)).
- **`0600` is not retroactive.** The mode is applied to each file as it is written, so backups
  taken by v0.7.0-beta.2 or earlier (the mode arrived in v0.8.0) keep whatever the
  process umask gave them. Nothing re-modes the directory, so a `wiser_backups/` folder will hold
  both modes for as long as the old files survive pruning.
- **Pruning is keyed on the host string.** Filenames are `wiser_<safe_host>_<kind>_<ts>.zip` and
  `list_backups` filters on that prefix. If the controller's address changes (DHCP, or the user
  edits the host), the old files are no longer matched by any prune pass and accumulate forever.
- **The HA backup hook never blocks.** `async_pre_backup` catches `HomeAssistantError` and logs a
  warning, so an unreachable controller degrades the HA backup to "no fresh controller backup"
  rather than failing it.
- **The backup password is not the controller password.** It is stored in the entry *options*, and
  it is the only thing that can open the ZIPs. Losing it makes every stored backup unusable — there
  is no recovery path in this repo or in the controller.
- **The service has no target.** `wiser_for_knx.create_backup` iterates every loaded entry's
  manager, so on a multi-controller setup one call backs up all of them.

---

## 5. Per-component in / out

| Component | Reads | Publishes | Over |
|---|---|---|---|
| `config_flow.py` | discovery payloads; user form input; `/.well-known/knx`; `/locations`; `/custom/deviceInfo`; the peer certificate | a config entry (`data`: host, port, ssl, verify_ssl, username, password, api_base, certificate_fingerprint; `options`: backup_*), `DATA_INITIAL_BACKUP` | HA flow API; aiohttp; raw TLS socket |
| `__init__.py` | entry `data` + `options`; health payload; a device's identifiers plus the exported function ids, when Home Assistant asks whether it may be deleted | client, coordinators, backup manager, controller device, the `create_backup` service, repair issues, and a **yes/no** on deleting one device | HA registries, `hass.data[DOMAIN][entry_id]` |
| `api.py` | both controller APIs | parsed dicts (locations, functions, datapoints), health dict, raw ZIP bytes, bool for a write | HTTPS + HTTP Basic |
| `coordinator.py` | `api` collections | `{"locations", "functions", "datapoints"}`, `entity_plan`, plus `UpdateFailed` / `ConfigEntryAuthFailed` | `DataUpdateCoordinator` listeners |
| health coordinator | `api.async_get_health` | flat health dict | same |
| `widgets.py` | a function dict | one of `light`/`switch`/`cover`/`climate`/`lock`/`sensor`/`binary_sensor`/`scene`/`skip` | pure call |
| `datapoints.py` | a datapoint dict (its `types`, `unit`, `enum`, `value`); a function's types | a role, an on/off state, a parsed number, a Celsius value, and — since 2026-12-03 — **a Home Assistant energy unit from the published label** (`energy_unit`, the one answer in this module taken from the payload rather than from a table of its own; `None` for an unrecognised label, which is a full answer) | pure call |
| `plan.py` | the functions of the last poll | `{platform: [spec]}`, where a spec is a composite (`function_id`) or a datapoint (`datapoint_id`, `role`, `diagnostic`) | pure call |
| `health.py` | `deviceInfo`, `SystemStatus` | `device_id`, firmware, hardware, architecture, uptime, loads, memory %, storage % | pure call |
| `identity.py` | a controller info payload, a legacy unique id, or a device's identifiers plus the exported function ids | a normalised MAC or a serial — **`None` on firmware 3.1.0**, which publishes neither (measured 2026-11-21: `deviceInfo` returns only `architecture`, `fwVersion`, `hwVersion`, `lastUpdate`, `uptime`), so a manually added entry keeps its original `unique_id` for life and only the DHCP path ever learns a MAC. Handled, not a bug; `/.well-known/knx` carries no identity either, and `/node`'s `id` ends in `456789101112`, which looks like a vendor placeholder and must not be adopted as identity on the evidence of one unit | pure call |
| `tls.py` | a fingerprint string; the live peer certificate | normalised/displayable fingerprint, `aiohttp.Fingerprint` bytes | `ssl.get_server_certificate` in the executor |
| `backup.py` | options (password, interval, keep); existing files' mtimes; `api` ZIPs | `0600` ZIP files, `last_backup`/`last_error`/`last_files`, listener callbacks, a debug line carrying the entry count | filesystem, HA timer, HA backup hooks |
| `backup_utils.py` | a directory, a host, kinds, keep; a downloaded blob | validity bool, filenames, file lists, deletions, ZIP entry count (or `ValueError`) | pure + `pathlib` + `zipfile` |
| `entity.py` | `coordinator.data`, `coordinator.entity_plan`, `client.base_url` | entity name, `device_info` (model = the KNX function type), `suggested_area`, availability, extra attributes, and the `async_add_entities` calls for every platform | HA entity API |
| `light.py` | the function's datapoints | `is_on`, `brightness`, `color_mode`, `rgb_color`, `rgbw_color`; writes `on`/`off`, a percentage or a hex triplet | coordinator |
| `cover.py` | the function's datapoints | position and tilt (inverted), `is_closed`/`is_opening`/`is_closing`, supported features; writes a position, `up`/`down`, or the stop member | coordinator |
| `climate.py` | the function's datapoints | current and target temperature, HVAC mode, preset, fan mode, min/max from the datapoint; writes a Celsius setpoint, `heat`/`cool`, `on`/`off`, an enum member | coordinator |
| `lock.py` | the function's datapoints | `is_locked`, `is_jammed`, `is_open`; writes `lock`/`unlock` | coordinator |
| `binary_sensor.py` | one datapoint | `is_on`, device class | coordinator |
| `select.py` | one datapoint | options (the published enum), current option; writes a member verbatim | coordinator |
| `number.py` | one datapoint | value, min/max/step, unit; writes a number | coordinator |
| `switch.py` | the function's datapoints, or one datapoint | `is_on`; writes `on`/`off` | coordinator |
| `sensor.py` | backup manager state; health coordinator; one datapoint — **including its published `unit`, for one role only** | `Last backup` (timestamp + attributes), 7 health sensors and 2 export counts (all `DIAGNOSTIC`), and a value per readable datapoint with a role-derived unit, device class and enum options — plus, for a cumulative energy meter, the published unit, `SensorDeviceClass.ENERGY` and `TOTAL_INCREASING` instead (edge 52b) | HA entity API |
| `button.py` | — | two `CONFIG` buttons, plus one per scene number | coordinator / backup manager |
| `push.py` | the exported datapoint ids from the coordinator; Home Assistant's own internal URL; an inbound signed POST on its webhook; `GET /subscriptions` when reconciling | `POST /subscribe`, `DELETE /subscriptions/{id}`; `coordinator.async_apply_push_values` per verified frame; `coordinator.async_set_push_cadence`; a status of `off`/`failed`/`pending`/`live`/`degraded` with `reason`, `datapoints_subscribed`, `callbacks_received`, `callbacks_rejected`, `delivery_stops` and `callback_path` — never the secret | HTTPS to the controller; HA's webhook API inbound; coordinator calls; listener callbacks to the **Push** sensor |
| `push_utils.py` | a raw frame plus its `Date` and `X-Callback-Signature`; a `POST /subscribe` response; a listed subscription record; a refusal body; an exception | a verification verdict, decoded datapoint rows, a subscribe body, a fresh secret, **a subscription id** (from a `type: "subscription"` row, else a relationship link), an orphan-path match (from `attributes.url`, else `meta.url`), and a one-line failure reason with the controller's own `detail` — host-shaped text **dropped**, never trimmed | pure call |
| `diagnostics.py` | the entity and device registries, `hass.states`, the coordinator (data, `entity_plan`, poll state, health, push, backup manager), the entry's `data`/`options` | one JSON payload: `export` counts, `plan` counts, a `review` block (composites that were not viable, datapoints with no role or no title, unavailable/unknown/unnamed/`_2`-suffixed entities, and entities naming a function or datapoint the controller has stopped exporting), then every function, datapoint and registry row — redacted | HA diagnostics API (on demand, never polled) |
| `rc_version.py` | a tag list on stdin (and optionally a `--base`) | one `X.Y.Z-rc.N` on stdout | pure: no git, no network, no Home Assistant — which is why `tests/test_rc_scripts.py` can exercise every branch |
| `check_no_house_data.py` | a directory of files, as unpacked from `git archive` | a non-zero exit and a list of findings, or silence | pure stdlib; **runs in CI only and is never imported by the integration** |
| `mirror_backlog.py` | two tag lists (files or stdin): the public repository's, then the mirror's | the candidate tags present in the first and absent from the second, oldest first, one per line — and **nothing at all if the public list is empty**, because a failed read is an empty list rather than an empty channel | pure: no network, no git, no Home Assistant. Unlike the other two it runs **neither in CI nor in the integration** — it is read by whoever feeds the mirror, which since 2026-12-02 is the owner's agent rather than the publisher job |

---

## 6. Change exposure

### Can change version or behaviour with nobody acting

| Thing | Why it moves | Blast radius |
|---|---|---|
| 🔴 **The candidate channel itself — a new *build* reaching a test controller** | `.github/workflows/release-candidate.yml` runs nightly and publishes a public pre-release whenever `main` has moved under `custom_components/` or `hacs.json`. Nobody in this repo has to act, and nobody outside it either | **this is the largest exposure on this page, and as of 2026-12-01 it is no longer bounded in the one way this row used to claim.** The bound was: a pre-release is offered only where *Show beta versions* is enabled for this repository, so an ordinary installation never sees a candidate — and this row read that as *known-on* for the one installation with readings, off a diagnostics file reporting `0.9.0-beta.1`. ⬛ **That is a HACS setting, and that installation does not run HACS** (edge 1): it installs through Home Assistant's own `marketplace` integration, so whether it would be offered a candidate is **undetermined**, and the only honest reading of the blast radius is that nobody knows who is offered these builds. 🪤 Do not try to settle it off the update entity — its `latest_version` goes stale and a forced `homeassistant.update_entity` will not move it. Three bounds do survive, because they are structural rather than conventional: the job never writes `main`; the asset is `git archive` of committed files and then content-gated (edge 1c); and nothing in it reaches a Home Assistant or a controller — taking a candidate is still a per-controller decision by a human, and installing it needs a user. What it does **not** bound is behaviour: a candidate has every gate this project has and **no time on real hardware**, which is the whole reason it exists |
| GitHub's own scheduler | `cron` is best-effort: a slot can be dropped, and — measured here — can fire **hours** late | two readings, and the second corrects the first. The workflow registered `active` 11.5 h before its first 01:07 UTC slot and `total_count` was still **0** five hours after it, on a repo that is not a fork, not archived and whose `Validate` workflow was running normally — so the channel was bootstrapped by hand. ⬛ **That read "dropped" and it was in fact late**: the same 01:07Z slot delivered `v0.10.0-rc.2` at **17:22Z**, ~16 h behind, in a run GitHub reports as `event: schedule`. So the schedule does register, an empty run list in the morning is not yet evidence of anything, and the remedy ladder (dispatch by hand; after two consecutive silent days, a push touching `.github/workflows/`) is for a whole day of silence rather than a late morning. The cost of a genuinely missed night is one day of staleness on the candidate channel and nothing else. 🆕 **Two slots are now measured and the lateness is a range rather than a one-off: 16.2 h (fired 17:20Z, 2026-12-01) and 21.5 h (fired 22:40:36Z, 2026-12-02), both still inside a 26 h window.** So an empty run list at *any* hour of the day is not evidence about this channel, and the only thing that is evidence is a slot still empty 26 h on — which narrows the row from "can be dropped" to "arrives late, by a margin that has twice been most of a day" |
| `hassfest@master` and `hacs/action@main` in `validate.yml` | **mutable refs**, re-resolved on every run, and there is a nightly `cron: "0 0 * * *"` | CI can start failing or start passing differently on an untouched repo. `actions/checkout`, `actions/setup-python` are SHA-pinned and `ruff==0.17.3` is version-pinned, so this is the only moving piece in CI |
| `pytest-homeassistant-custom-component==0.13.375` | pinned, but it pulls a **real** `homeassistant` transitively | see the next table row — this pin is what decides which code the suite exercises |
| `tests/conftest.py` mocking | it injects `homeassistant.*` mocks **only when `homeassistant` is not importable** | so CI (HA installed) and the documented local Windows setup (HA not installed) run *different code* from the same test files. "Tests pass locally" and "tests pass in CI" are not the same claim — and this is **no longer hypothetical**: the `tests` job was red on every push from `a086d28` until `3baacd9` (2026-11-27) on one test, which stubbed `er`/`dr.async_entries_for_config_entry` but not `async_get`. A MagicMock `async_get` returns a MagicMock; the real one raises `RuntimeError: Device registry not set up` on a `hass` whose `data` the test owns. The test, not the code, was wrong — and the test in question is the one backing edges 59–61 |
| Controller firmware | updated by the installer/user, out of band | the export gates, the 500 behaviour, `api.base` from `/.well-known/knx`, and the engineering-unit conversions are all firmware behaviour. Every measured fact in [docs/controller-api.md](controller-api.md) is pinned to firmware 3.1.0. The absences are firmware facts too: `GET /messaging/ws` 404s *on this firmware*, and a later one could serve it — so that row is a reason not to build a websocket client today, not proof that one will never be possible |
| The Touch widget configuration | an installer edits a widget; nothing notifies HA | devices appear, change type, fan out or vanish. Nothing is exported until the gates pass, and nothing becomes an *entity* until the entry reloads |
| The size of the project backup | the controller's **trend data lives inside the archive** and keeps growing; nobody acts | `wiser_backups/` grows without any config change, and any size-based assertion about a backup rots on its own. Measured on the skillset's reference controller: 423–431 KB earlier, 452133 B on 2026-11-20, entry count unchanged throughout. This is why the entry count is the only thing compared |
| The controller's self-signed certificate | ⬛ **almost nothing — this row has been demoted and it is the one correction in this pass.** Re-measured 2026-12-01: nginx serves the certificate from a fixed file, the init script regenerates it **only when that file is absent or empty**, and the firmware's upgrade keep-list preserves it — the fingerprint recorded 2026-11-20 still matched on 2026-12-01 **across a firmware upgrade**. So it does not rotate on a timer, it is not re-issued on upgrade, and expiry is not the exposure this row used to claim. What *does* move it is a controller-side write to the HTTPS certificate configuration or its `regen`, or the file being deleted: administrative actions, not churn. 🆕 And the one administrative action that would legitimately roll it **has been put to the owner and refused** (2026-11-29, in a neighbouring project — replacing it with a SAN-bearing certificate, which the box can generate — declined precisely because it would break every pin that depends on it). Nobody is planning to change this certificate | a pinned fingerprint stops matching → `WiserKnxCertificateError` → `ConfigEntryAuthFailed` → reauth, which shows the old and new fingerprints and never re-trusts automatically. This fired on a real installation on 2026-11-22 and the card appeared as designed; submitting it calls `async_update_reload_and_abort`, so the **entry survives and the entity ids with it**. The branch a user is likely to take instead — delete and re-add — is the one that re-keys everything (see *Has no rollback*), which is why the README now says to submit the card. 🪜 The corollary for any future feature on this page: **nothing here may require a SAN-bearing certificate as its prerequisite**, because that trade has already been weighed and answered |
| The controller's IP | DHCP | zeroconf/dhcp re-discovery updates the entry host when the stable `unique_id` matches. Already-written backup filenames keep the old host and fall out of pruning |
| The controller's **subscription table**, on a build with the `ba9414e` fixes absent | it fills on its own: each entry reload or re-assert adds a record that no teardown path could remove and the controller never prunes | measured on the owner's installation — a single config-entry reload took the count **1 → 2**, and an earlier run of that build had reached **25**, at which point `POST /subscribe` refuses with `503` and push stays down until something deletes them by hand. Nothing in Home Assistant can see the table, so this accumulates invisibly. The only component affected is push; the poll is unaffected throughout. ✅ **Closed from v0.9.2 and verified in the field**, with a measured refill rate for anyone still on an older build: a hand repair held for about **12.5 hours** (`pending` at 00:59, `failed` again at 13:30) before the ceiling refilled, and on v0.9.2 the count was **exactly 1** across an update and a restart. So this row is now a reason to take the release rather than an open exposure |
| HA core | users update it | min supported is `hacs.json`'s `2024.12.0`. **Four deprecation warnings are now measured** rather than predicted, on HA 2026.11.3 (2026-11-29): `climate.py`'s `_attr_temperature_unit` → `_attr_native_temperature_unit` (stops working HA 2027.11), `sensor.py`'s `CONCENTRATION_MICROGRAMS_PER_CUBIC_METER` → `UnitOfDensity.…` and `CONCENTRATION_PARTS_PER_MILLION` → `UnitOfRatio.…` (removed HA 2027.8), and `entity.py`'s `via_device` → `via_device_id` (HA 2027.8) — the last of which this page already carried as the known cosmetic one. All four horizons are over a year out and each replacement has to be checked against the `2024.12.0` floor before it can be used, so none is a change to make now. Nothing else in the integration logged a warning or an error in five days of that installation's log |
| GitHub releases, and whichever update client reads them | a published release is offered to every user | a client only offers an update when tag, published release and `manifest.json` `version` agree — and it reads **releases**, not tags. 🔴 **There is more than one client and this page had the wrong one**: HACS is one, Home Assistant's own `marketplace` integration is another, and the latter is what the one installation with readings runs (edge 1, measured 2026-12-01). Every sentence below about *Show beta versions* is therefore about a channel that installation does not have. 🔴 **The `prerelease` flag on the release object, not the version string and not the release notes, is what decides who is offered a build**, and this project has now been wrong about it in both directions: `v0.9.1` was cut as a stable release and GitHub reports `prerelease: true` on it, so it was only ever offered where beta versions are enabled; while `v0.8.0-beta.2` was published as a **normal** release and duly arrived on an installation that had the setting off. Read the flag off the API. It is also the exact mechanism the candidate channel depends on, which is how the `v0.9.1` mistake was eventually noticed. A pushed tag with no release, a draft, or a pre-release reaches nobody: v0.8.0 sat tagged on GitHub for a day while HACS offered nothing (2026-11-22), and v0.7.0-beta.1/.2 are published as pre-releases and are therefore still invisible unless the user has turned on beta versions for this repository. The release step is manual and there is no `gh` CLI on the maintainer's host, which is what makes it skippable |

`manifest.json` has `"requirements": []` — the integration itself pulls no Python dependency, so
there is no runtime dependency-bump exposure at all. Everything above is either CI or the
controller.

### Has no rollback

- **Entity deletion is gone, and that is the point.** Up to v0.7.x `_remove_unsupported_entities`
  deleted every `binary_sensor`/`cover`/`climate` entity and any `sensor` whose unique id was not
  on an allow-list, on **every** setup — and registry removal takes the entity's customisations
  with it (name, area, icon, hidden/disabled state), which is not recoverable. v0.8.0 deleted that
  code path. Nothing in this integration removes an entity now; what a user upgrading from
  v0.5.0–v0.7.x already lost is not recoverable either. **Do not re-introduce a sweep**: the
  controller can answer "no datapoints" for reasons that have nothing to do with the device
  existing (a 500, an export being recomputed, `disable_export`), and a sweep turns any of those
  into permanent data loss.
- **A measurement taken against a live controller spends that installation's entity registry.**
  Every scratch widget a probe creates becomes a device and a set of entities in the Home Assistant
  watching that controller, and tearing the widget down leaves them behind for ever — unavailable,
  under whatever names the rig gave them, because nothing here removes an entity. Measured
  2026-11-29: **60 of the 73** permanently unavailable entities on the owner's installation were
  this project's own, against 13 of theirs. There is no undo and no sweep is coming; the only
  remedy is deleting them by hand in the UI, which is the owner's call on their own installation.
- **A leaked push subscription cannot be removed from inside Home Assistant.** Once the record's id
  is lost, nothing in this integration can name it: `DELETE` needs the id, reconciliation needs the
  callback url to match, and a build that read either field wrongly has already discarded both.
  Clearing them needs a hand-driven `GET /subscriptions` + `DELETE` against the controller.
- **Pruning unlinks files.** `prune_backups` calls `Path.unlink`. Past the `keep` count per kind,
  the file is gone.
- **The backup password.** Lost ⇒ every stored ZIP is permanently unopenable.
- **Deleting and re-adding the integration re-keys everything.** Entity unique ids are
  `wiser_for_knx_<entry_id>_<function_id>` and device identifiers are `<entry_id>_<function_id>`,
  so a new entry means new unique ids: new registry entries, suffixed entity ids, and broken
  automations. The *entry* `unique_id` is stable (MAC/serial), but the entities are not keyed on it.
- **Config entry migration is forward-only.** `async_migrate_entry` returns `False` for
  `version > 3`, so an entry written by a newer version will not load on an older one.
- 🔴 **A published release asset.** This repository is public, so a candidate's zip is
  world-readable from the moment it exists and **deleting it does not unpublish it** — the objects
  stay fetchable and anyone who already fetched it has it. Edge 1e's pruning tidies the release
  *list*; it un-publishes nothing. That asymmetry is the whole reason `check_no_house_data.py` runs
  **before** the release is created rather than as a lint afterwards, and the reason the artefact
  is `git archive` of committed files rather than a copy of the workspace: both of those are
  recoverable mistakes only while they are still unpublished.
- **A candidate that has been installed.** Going back is a *user* action in whichever update client
  they run — HACS's *Redownload*, or the `marketplace` client's install-a-specific-version, which
  its measured `supported_features` of 23 includes — then a restart. Nothing in this repo can
  initiate it, see it, or know a candidate was ever taken. Nothing here reaches an installation.
- 🆕 **A wrong energy number that has already entered long-term statistics.** Since 2026-12-03 a
  cumulative meter is a `TOTAL_INCREASING` energy sensor (edge 52b), so Home Assistant's recorder
  keeps hourly and daily sums of it and the Energy dashboard adds them up. If the group object's
  free-text `units` was wrong, nothing in the payload can say so (edge 52a) — and correcting that
  text on the controller only stops *further* wrong values: it does not un-record the ones already
  summed, and the 1000× step it causes is itself indistinguishable from a meter rollover, which is
  what that state class treats as a fresh start. The remedy is Home Assistant's own statistics
  adjustment, per statistic, outside this integration. ⚪ **Inferred** from what `TOTAL_INCREASING`
  means to the recorder; nothing here has produced or repaired such a record, and the one
  installation with readings exports no `fct.power` function yet. It is the first thing on this page
  whose cost is borne by Home Assistant's database rather than by the registry or the controller.
- **A write that lands on the bus.** No undo, by nature. This is why there is no bulk-write or
  scene-firing surface here.
- **A device the user deletes through edge 63.** Home Assistant removes the device and its
  entities, and that takes their customisations — name, area, icon, hidden/disabled state — with
  it, exactly as the pre-v0.8.0 sweep did. The difference is who decided: a person pressing a
  button on a device the export no longer mentions, rather than a setup-time scan. There is no
  undo, and if the controller starts exporting that `function_id` again the device comes back as a
  fresh one with nothing it had before.

---

## 7. Failure attribution

| Symptom | Suspect first | Notes |
|---|---|---|
| **Every** entity unavailable at once, HA log shows `Error fetching data` | the controller, not the integration | `/datapoints` is 5xx-ing. After 3 consecutive refusals the log names the likely cause |
| …and it never recovers | a Touch **`se-danfoss-thermostat` (floor heating) widget with `object-device-status` populated** | makes `GET /datapoints` return 500 for as long as the widget exists; deleting it restores the endpoint immediately. 37 other widget types declare the same slot and are all harmless — it is the combination |
| Entry fails to set up, retries with backoff | `ConfigEntryNotReady` from the first refresh | a 5xx or an unreachable controller at startup. Correct behaviour, not a fault |
| HA asks to re-authenticate | `ConfigEntryAuthFailed` | either 401/403 (credentials changed on the controller) **or** a certificate that no longer matches the pin. The reauth flow distinguishes them |
| A **"Controller certificate changed"** card on an installation that was working | not a code fault, but ⬛ **no longer "routine" either — corrected 2026-12-01** | the card means the controller is presenting a certificate whose SHA-256 is not the pinned one, and the handling is right. What changed is the *prior*: this certificate is now measured **durable**, including across a firmware upgrade ([§6](#6-change-exposure)), so the explanation this row used to give — a regeneration that an upgrade merely made visible — is now the **least** likely one. Read the card as evidence that something re-generated, replaced or deleted the certificate file, i.e. a controller-side administrative action. 🪤 That also leaves the one card anybody has actually seen (2026-11-22, on the v0.8.0-beta.2 upgrade) **unexplained**: the certificate on that unit was durable across the whole window. The card behaved as designed, which is what that round was testing, and nothing on this page depends on the trigger. Either way the user action is unchanged: compare the new fingerprint against the controller and **submit the card** — that keeps the entry, the entity ids and the history, where deleting the integration to get past it re-keys every entity |
| One device shows **Unavailable** while the rest are fine | **not a fault** | the function is published but its datapoints have not attached yet — 15 s typically, minutes during config churn. Recovers on a later poll. `fct.content` (Content widget) legitimately never has any |
| **A whole class of device is missing** — no sockets, no covers, no thermostats — with nothing wrong in the file and no `review` row for it | **the Touch configuration, before anything here** | measured 2026-11-29 on the one real installation: six dead socket entities, nothing socket-shaped replacing them, and the controller's Touch config holding **30 widgets and not one socket widget** — while the raw material was all present (24 socket control/status object pairs, DPT 1.001, both halves). No widget means no `fct.switchingSocket` function, which means `plan.py` is never offered one. 🪤 **No diagnostics field can show this**, and that is structural: a widget that does not exist has no function, no datapoint and no `review` row, so the file is silent in exactly the same way as for a correctly configured installation. The widget is the unit of export, so "Home Assistant shows no X" is a question about the Touch config before it is a question about this repo — `classify_function` already answers `switch` for that URN, and the six dead entities are themselves the proof that such a widget exports and arrives correctly. ✅ **That is now settled rather than argued, and it settled the way this row said it would: the missing widgets were created on the controller and the sockets arrived here with no code change at all.** The owner built one socket tile by hand (2026-12-02), 23 more were written over the API on their instruction, and the installation's export went from 29 functions / 44 datapoints to **51 / 63** — of which 24 are `fct.switchingSocket`, each publishing exactly one writable `dic:dpa.417.70` / `dpt.switch`. Run against that live export, the decision chain gives **24 switch specs, one per socket function, with 0 orphan datapoints, 0 datapoints without a role and 0 leftover datapoint entities**. So the whole fix was controller-side, which is what makes this the cleanest boundary measurement on the page. 🚩 **Two side effects on that installation that will read as regressions and are not**: the same round deleted the controller's two pre-existing virtual fixtures, so `fct.dimming` went 12 → 11 and `fct.temperatureAirFan` is **gone entirely** — the installation now exports **no `climate` function at all**, and its one climate entity plus one light are permanently unavailable, to be deleted by hand like any other leftover |
| A widget configured in Touch has no HA device at all | the controller's export gates | needs **both** a write object and its status feedback; and `disable_export` suppresses export when stored as a real boolean (stored as the integer `1` it is ignored, so it *looks* set and is not). Neither is visible in the function/datapoint graph |
| …and both its slots and `disable_export` are right, and the API keeps answering 200 | the controller's **export daemon**, and there is nothing here to detect it | the function/datapoint graph is a cache that `apit3`'s daemon regenerates when the Touch config CRC changes, and nothing on the controller supervises that daemon. With it stopped the whole REST surface still answers 200 with live values and **no new widget ever appears** — because the half that answers requests is nginx-embedded Lua with no process of its own, while the half that maintains the export is the daemon ([§8](#8-confidence)). So a frozen export is indistinguishable from a complete one from inside Home Assistant and **no detector should be added**; the fix is controller-side, and neither a reboot nor an app update is a reliable one |
| A new widget appears in the API but gets no entity | the controller's export latency, then the integration | since v0.8.0 every platform adds what the plan grew on each poll, so a new device appears within one poll of its *datapoints* being published. A function with no datapoints yet produces nothing, by design |
| A 6-gang switch shows one entity instead of six | the integration, if it ever stops enumerating | channel fan-out is 1:N; grouping must be by `schneider:parentFunction`, never by widget id, and must not stop at the first match |
| Entity state lags the bus by minutes, and the **Push** sensor says `live` | the delivery daemon stopping *between* backstop polls | push has no in-band liveness signal at all, so the backstop poll is the probe: `live` only means a callback arrived at some point and no poll has caught a missed change since. A poll finding two changed values no callback reported flips it to `degraded` and puts the poll back on `scan_interval`. Worst-case lag is therefore one backstop interval (300 s), not forever |
| The **Push** sensor says `pending` and `callbacks_received` stays 0 | **a quiet house first, then the controller's reach to Home Assistant's URL** | the subscription was accepted — that is what `pending` means. A callback only arrives when a *value changes*, so an idle installation sits at `pending` indefinitely and correctly: the only run this has been observed on was a house at 01:00 where **0 of 44** values moved in 100 s. If values are demonstrably changing on the bus and nothing arrives, check that HA's **internal** URL is one the controller can reach (the callback is registered against it) and that nothing between them drops the POST. Polling is at the configured interval throughout, so this costs freshness and nothing else |
| The **Push** sensor says `failed` | the registration, not the delivery | the `reason` attribute names which step failed: no reachable HA URL, no datapoints exported yet, or the controller refusing `POST /subscribe`. Since `92bb288` a refusal also carries **the HTTP status and the controller's own sentence** — `WiserKnxServerError (HTTP 503): There is too many subscriptions. Free some to unblock` — because a status code names a layer and only the body names the fault. It is retried with backoff for as long as the entry is loaded, and the poll runs at `scan_interval` throughout |
| …and the `reason` is **HTTP 503**, with or without that sentence | **leaked push subscriptions, almost certainly this integration's own** | the subscription table is finite and the controller never prunes it. On a build before `ba9414e` every teardown was a no-op, so records accumulated one per reload until a subscribe was refused — 25 of them on the one installation this has been seen on. The fix stops new leaks; **existing records have to be deleted against the controller by hand** (`GET /subscriptions`, then `DELETE` each one whose url is this entry's), because nothing in Home Assistant can see or name them. Do not read 503 as a down controller component: authentication is checked before this handler, so a 503 here is a considered answer from a handler that ran |
| …and the `reason` is a bare class name with no status | **a build before `c118257`** | `WiserKnxServerError` alone says the controller answered 5xx without saying which, and 500, 503 and 504 point at different halves of it. The exception's *message* is deliberately never published — it names the controller's URL and `reason` is not redacted |
| **Every** value in Home Assistant sits at its type default — numbers `0`, switches `off`, enums on the first member — while the poll succeeds and nothing is unavailable | 🔴 **the controller has no connection to the KNX bus** | measured 2026-11-29 on the owner's installation: 29 numeric datapoints all `0` (gauges, dimmer brightnesses, a thermostat's current temperature *and* its setpoint), 12 switch datapoints all `off`, no change across **72 h** of Home Assistant's own history in a lived-in house, while the poll succeeded every 10 s in ~0.7 s with `last_update_success true`. Home Assistant is faithfully reporting what `/datapoints` publishes, so **nothing in this repo is the cause and nothing here can fix it.** It is also *not* the frozen-export row above, which was measured to leave values live. 🆕 The controller-side measurement has since been taken and the owner has confirmed it: **not one of that installation's 434 group objects has ever received a telegram** (empty `datahex`, 7 days of the controller's own object log with zero house rows), and an authorised `GroupValue_Read` left the box and went unanswered. The controller is not attached to the house bus, so the repair is physical — a path to the bus, then the matching bus mode, then an ETS commissioning. Do not add a detector, a workaround or a "stale value" heuristic here for it |
| Devices and entities nobody recognises, often named `lab…`, `wlab…` or `Function <uuid>`, all permanently unavailable | **a measurement run against this controller**, not an integration fault | scratch widgets created and torn down by this project's own probe rigs leave a device and an entity behind for ever, because nothing here removes one. 60 of the 73 strays on the one installation examined were of this kind, and `Function <uuid>` is specifically a rig widget created with no title. They appear in `review` → `no_longer_exported` exactly like a recreated widget's leftovers; the two are indistinguishable from inside Home Assistant and both are safe to delete |
| The **Push** sensor says `unavailable` | **the installation is on v0.9.0 or older** | that was the name this status carried through v0.9.0, and it collided with the string Home Assistant writes for an entity it is not being given a state for — so the row above and "this entity is broken" were the same screenshot. Worse, `extra_state_attributes` are kept only while an entity is `available`, so `reason` was exactly the thing a reader could not be sure they were seeing. Renamed to `failed`; on a current version this row cannot occur |
| `callbacks_rejected` climbing | a frame that failed verification | an unsigned, mis-signed or oversized POST reached the endpoint and was dropped without touching state. One or two around a re-assert is normal (a frame signed with the previous secret); a steady climb means something else is POSTing at the webhook |
| The controller restarted, and the **Push** sensor dipped through `degraded` and back to `live` while `delivery_stops` rose by one | **not a fault** — the two halves of the controller come back separately | measured 2026-11-25: the REST surface answers `200` at 25 s and the first callback lands at **39.6 s**, and delivery is heavily coalesced for roughly the first minute (3 of 7 driven changes, each the latest value). So a poll in that window legitimately finds values no callback reported, which is exactly what `_push_missed` is for. The subscription itself survives a clean reboot, and the re-assert that follows costs nothing |
| Entity state is stale after a **power cut** and the **Push** sensor says `live` | ⚪ **inferred** — the subscription may simply be gone | a subscription is a Redis cache entry on the controller, snapshotted to flash only every 1800 s, so an unclean loss of power can drop one registered since the last snapshot. The backstop poll catches it within 300 s, flips to `degraded` and re-asserts. Nothing has to be done in Home Assistant; if it recurs, note that a clean restart does **not** have this failure mode |
| A command does nothing, HA shows the new state anyway | the controller accepted and discarded it | 202 ≠ applied. Check the log for the `accepts only …` warning from `_enum_member`; if it is absent the value matched the enum and the write did reach the bus |
| A command reaches the bus but the entity snaps back on the next poll | **not a fault** | the datapoint value is the *status* object. If no actuator bridges control → status, it will never follow. Optimistic state is the only honest option |
| An energy or power reading jumps by a factor of **1000** | **somebody edited the group object's `units` text**, not the device and not this integration | the controller derives the scale from that free text and publishes the base unit, and **no field in the payload moves when it does** (edge 52a): the same bus value on the same datapoint id published `7000` with `unit: Wh`, then `7` with `unit: Wh`. So a 1000× step is a configuration change, not a fault, and there is nothing here to fix — **do not add a correction**, because there is no field to key one on. It is also why the non-cumulative readings carry statistics and no unit: Wh and kWh are indistinguishable from the DPT, and a guessed unit is wrong by a thousand on an energy dashboard. The two cumulative meters are the exception and are typed from the published label, which moves *with* the value rather than against it |
| A cumulative energy meter arrives as a plain number — statistics and a graph, but **no unit and no device class**, so it cannot be picked as a source in Home Assistant's own **Energy dashboard** | ⬛ **No longer the default: since 2026-12-03 a labelled meter is a real energy sensor.** If one still reads bare, the controller published a `unit` this repo cannot name | `dic:dpa.65531.52` / `.54` are the `se-energy` meter slots, and they now map to `ROLE_ENERGY`: an energy device class, the unit the controller published, and `TOTAL_INCREASING` — which is exactly what the Energy dashboard requires of a source. The open decision this row used to describe (raised on SMA-382) **was taken**: the owner answered "type it" on 2026-12-02, accepting that a wrong upstream `units` guess shows a 1000×-wrong number under a confident label. The reasoning is that the label is not the scale — the controller converts into the base unit *and* publishes that base unit, so the two always agree with each other. 🪤 A label outside `datapoints.ENERGY_UNITS` (`Wh`, `kWh`, `MWh`, matched **case-sensitively**, since `mWh` and `MWh` differ by nine orders of magnitude) falls back to the old bare number *on purpose*: an energy device class with no unit is rejected by Home Assistant. So "still shows the eye icon" is a question about the published label, not about this map. A charger's `.55` **last-consumed** keeps the bare number whatever its label, because it resets per transaction and a total would read each new session as a rollover |
| A meter or charger the owner **deleted** still has a device and live sensors in Home Assistant, and `/functions` is still exporting it | 🪤 **the controller-side app that wrote the widget — and this is a phantom with a live function behind it, which is a different shape from every other leftover on this page** | read off that app's own code rather than measured: an equipment can own **two** Touch widgets, and its delete branch `table.remove`s while walking the same list with `ipairs`, so it skips an element and leaves one widget behind **still exporting**. The result is a `fct.power` function with no equipment behind it, which is correctly an entity here and is *not* stale — the export still publishes it, so `review` → `no_longer_exported` will not name it and edge 63 will **refuse** to let the device be deleted, both correctly. Tell it apart from the recreated-widget row below by exactly that: a leftover from a recreated widget is unavailable and unexported, this one is available and exported. The repair is to delete the surviving widget on the controller; nothing here can or should sweep it |
| Brightness comes back one or two steps off what was set | the integration's percent↔255 truncation | HA 128 → 50 % → 127, HA 1 → 1 % → 2. Lossy both ways and truncating; not a controller behaviour |
| The faintest setting on the dimmer slider switches the light off | a version **before** v0.8.1-beta.1 | 1 of 255 is 0.4 %, which truncated to 0 %, and 0 % is off. Fixed in `b7c69ae`: any non-zero brightness now writes at least 1 %. On a current version, suspect the actuator's own minimum dim level instead |
| Device names or rooms are wrong / stale | the Touch config, then the 1 h cache | `PUT /functions\|locations/attributes` answers 405, so the API `title` is an initial value only; rename in HA. `/locations` is flat with every `type: null`, so the room name is used directly as the suggested area and no floor hierarchy exists |
| A device moves to a different area after a restart | the flat `/locations` list | `suggested_area` is re-derived from `schneider:parentLocationName` each time the device is created |
| A backup fails with `Controller returned an invalid … backup` | the controller's answer, not the filesystem | HTTP 200 with a body that is not a readable ZIP (a JSON error, a login page). The response body *is* the archive, so it is parsed before it is stored, and the archive named in the message was **not** written. Never diagnose a stored archive by its size — the project archive grows with the trend data inside it, the entry count is the invariant |
| …and a new `_system_` file is on disk anyway, while **Last backup** still shows the old one | **not a fault, and not a partial write** | kinds are validated and written one at a time in order, so a refused `project` body leaves an already-renamed, complete `system` file behind. That round's prune is also skipped, so the `keep` count can sit one over until the next successful backup |
| A stored backup cannot be opened, but no error was ever reported | **the backup password, or the controller** | the ZIP gate only proves the bytes parse as an archive; it never opens an entry and a zero-entry archive passes it. Nothing in this repo restores, so "a backup exists" is not "a backup works" — check the password first |
| Entities vanished after an upgrade | upgrades **to** v0.5.0-v0.7.x | those versions deleted `binary_sensor`/`cover`/`climate` entities and function-derived sensors on every setup. v0.8.0 removed that sweep entirely, so nothing is deleted any more — the platforms are back and the entities are re-created with their old unique ids |
| Entities left over after the v0.8.0 upgrade, permanently unavailable | **not a fault** | function-keyed sensors from before v0.5.0 are not re-adopted: sensors are now keyed on `datapoint.id`. Delete them in the UI |
| An entity stuck **Unavailable** for ever, usually beside a working duplicate of the same thing | the widget was **recreated rather than edited** — and this is the common cause, not an upgrade | ids are stable across widget *edits* and renames; a widget deleted and rebuilt — which is what a bulk import does — publishes new ones, and nothing here removes the entities keyed on the old ones. Tell it apart from a failed read by the duration: a failed read recovers on the next good poll, this never recovers. **Download diagnostics** → `review` → `no_longer_exported` names each one and the id it is still looking for. Deleting them is safe and is the user's call; the integration will not do it, by design |
| `no_longer_exported` names something the installer insists still exists | **the list is honest about the export, not about the widget** | the join is against the ids of the last successful poll, so a widget whose `disable_export` was just set, or one the controller dropped while recomputing its export, is indistinguishable in that file from one that was recreated. Two guards exist and neither covers this: a poll that fails serves the previous complete data (so the ids do not thin out), and an export of **zero** ids reports nothing at all rather than condemning the whole registry. The resolution is a second file after a good poll, not a change here |
| A reading, control or flag the controller exports has no entity | the plan | `plan.py` assigns a platform to every datapoint; only the `dpt.uuid` automation-trigger virtuals and whole `skip` categories (media, camera, Content) are dropped on purpose. Anything else missing is a gap in `datapoint_platform` |
| A tunable-white or CCT light has brightness in HA but **no colour temperature** | **not a fault, and not a missing feature here** | measured over the controller's whole widget catalogue (47 types, 269 slots, 2026-11-27): **no widget has a colour-temperature slot**, so no datapoint for one is ever published and no archetype for one can exist. Even the workaround does not surface: a multi-channel dimmer's spare channel can drive a DPT 5.001 CCT actuator, but it exports as another `fct.dimming` with the *same* archetypes as brightness, so it arrives as a second ordinary dimmable light and nothing in the data can tell it apart. The route is Home Assistant's own KNX integration over KNX/IP, alongside this one. Do not add a role for it |
| A gauge tile's sensor has an eye icon, no unit and no graph | **the tile, and for a temperature the controller** | a gauge whose **Device** setting names its quantity is typed from the function URN it publishes (humidity → `%`, CO2 → ppm, brightness → lux; power/energy/voltage/current/frequency/wind speed → a number with statistics but no unit, because the API never says kW from W). A gauge with no Device set publishes `fct.schneider.generic` and stays a plain string sensor — **as does every temperature gauge**, since that enum has no temperature value. Do not give `dpa.417.65` a temperature role to fix it: the slot takes any DPT, and °C for a temperature gauge would be °C for every other gauge too. 🆕 **The fix is a widget choice on the controller and it needs nothing here**, measured 2026-11-28 and verified against this code on 2026-11-30: the *same* temperature object on an `se-co2-humidity` tile with only its `temperature-value` slot bound exports `urn:knx:fct.airQuality` with a `dpt.valueTemp` datapoint and a real unit, which `plan_entities` turns into exactly **1 sensor with `ROLE_TEMPERATURE`** — °C, a temperature device class and long-term statistics, no code change. The control arm is what makes it decisive: the same object on an `se-gauge` *with* min/max/decimals set still exports `dpt.generic` with an empty unit. So re-create the tile as a Multi Sensor; and failing that, read the sensor over KNX/IP with HA's own KNX integration. 🪤 Expect the old gauges to **stay** beside any new tiles — nothing here removes an entity, and the existing 15 were deliberately left alone. 🪤 A gauge set to **Energy meter** is the one case that now looks like an inconsistency and is not: an Energy *equipment*'s meter slot is typed from its published label (edge 52b), while a gauge publishes `dpt.generic` with an **empty** unit whatever its Device setting says, so there is nothing to type from and it stays a bare number |
| A thermostat's fan turned off when the thermostat was turned off | the integration, if roles ever merge again | the two are different archetypes (`dpa.417.72` the thermostat, `dpa.417.70` the fan manual mode) and carry different roles for this reason |
| A cover's position reads inverted | the actuator's convention vs KNX's | `cover.py` assumes the KNX convention (0 % = fully up) and inverts for HA. Not verified against hardware; the widget's own `height-invert` slot is measured not to affect what the API publishes |
| A cover's stop button moves the shutter | the actuator's stop object | the integration sends the value the controller's own stop button sends (raw 0 = `decrease`, measured). An actuator wired to stop on 1 would move instead |
| An SE 8000 thermostat reads ~18 °C low or sets ~32 off | `fct.se8000`'s own F→C conversion | undone on the read path and redone on the write path. The read side follows a measurement; the write side has never been seen on a bus |
| No backup files appear, no error anywhere | no valid backup password | an empty or rule-violating password makes `configured` False and backups are skipped silently by design. Set it in **Configure** |
| Backup fails with HTTP 400 | the password rule | ≥ 8 chars with an upper-case letter, a lower-case letter and a digit, enforced by the controller |
| Backup fails with HTTP 404 on a backup endpoint while the button works at other times | **the management app restarting**, not a missing endpoint | it recurred and then stopped: `/flashsys/system/backupConfiguration` answered 404 twice on 2026-11-26 (once on the pre-HA-backup hook, once on the scheduled run) and never since, with a successful backup two days later. Both failures fall inside a window in which that controller was being restored and rebooted by other tooling, so the endpoint is absent *while the app is coming back* rather than gone. The handling is already right — the endpoint is named, retried once after 60 s, surfaced in `last_error`, and it never blocked the Home Assistant backup. Do not chase this one |
| Old backups never get cleaned up | the host string changed | pruning matches on `wiser_<safe_host>_`; files from a previous address are orphaned |
| An HA backup succeeded but contains a stale controller backup | the controller was unreachable at pre-backup time | by design: a warning is logged and the HA backup is never blocked |
| Health sensors are blank, everything else works | the management API | the health coordinator is best effort — a failure there never blocks setup |
| Everything goes unavailable for a minute or two and recovers, and the **Uptime** sensor has restarted | **the controller rebooted itself** | its process monitor `reboot`s the unit when the 1-minute load average reaches **18**. Nothing in the integration triggers it or can prevent it, and nothing in either API announces it — the **Load (1 min)** health sensor climbing is the only advance warning, which is what makes it the one health value worth an alert threshold. Measured on the skillset's reference controller, not on this project's |
| The entry has no `unique_id` | the management API was unreachable at setup | a legacy IP-based id cannot be converted offline, so it is cleared and re-learned from `deviceInfo` or from discovery later |
| HTTP 406 from the 3rd-party API | the `Accept` header | the rule is **match the served `application/vnd.api+json` or wildcard it, and never omit the header** (full matrix in [§8](#8-confidence)): `application/json` *alone*, `text/*` and an **absent** header all answer 406, while the served type, `*/*`, `application/*` and any list containing `*/*` answer 200. So trimming `_get_headers` to plain JSON, or dropping the `*/*` from either `/.well-known/knx` probe, turns every answer on that surface into a 406 that reads like a wrong endpoint. The management API is a separate surface and takes `application/json` |
| A repair issue about insecure transport | configuration, not a fault | `insecure_tls` (ssl on, verification off, no pin) and `insecure_http` (ssl off) are mutually exclusive and are re-synced on every setup |
| Reads are slow / the controller is loaded | collection size | collections are never paged, so every poll transfers the whole datapoint set. `se-logic-thermostat` at full slots alone is 25 functions / 48 datapoints |
| Tests pass locally but fail in CI (or the reverse) | the conftest mock/real divergence | mocks are injected only when `homeassistant` is not importable |
| A new version is committed, tagged and pushed, and the user is offered nothing | the **release** step first — then, before anything else, **the staleness of whatever told you they were offered nothing** | a client reads published releases. A tag on GitHub with no release attached is invisible, and so is a draft or a pre-release unless that installation has opted into them. Check `GET /repos/.../releases/latest`: it must answer the new tag with `draft=false` and `prerelease=false`, and `manifest.json` at that tag must match it. 🪤 **Read `prerelease` off the API, not off the version string**: `v0.9.1` was cut as a stable release and is flagged `prerelease: true`. 🔴 **And do not take the update entity's word for the other half.** `latest_version` goes stale — measured 2026-12-01, it read `v0.9.2` with a two-day-old `last_changed` while two candidates were published, and **six forced `homeassistant.update_entity` calls over 90 s moved nothing**, while a reload of that config entry surfaced a minutes-old release within 10 s. So "not being offered it" is evidence about neither the release nor the beta setting; this project read exactly that value as "pre-releases are off for this repository" and was wrong. The honest check that a build *reached* an installation is the **loaded** version from the websocket `manifest/get` |
| **Delete device** is missing, or greyed out, on a device page | **the integration version first, then the poll** | the button exists only from the release carrying `async_remove_config_entry_device` (v0.10.0 or newer), and it needs a Home Assistant **restart** rather than an update alone, because the module is already imported — measured at 51 s on the one installation, after which the entry reported `supports_remove_device: true` and permitted **40 of 40** removals. On a build that has it, a refusal is one of three deliberate answers: the device's function is still being exported (it is live — not stale), it is the **controller** device (deleting the config entry is how that goes), or the exported set is **empty** because the poll is cold or failing — in which case nothing is offered rather than everything, on purpose. Wait for a good poll and look again. 🪤 All three refusals are unit-tested and **none has been seen in a real Home Assistant**, deliberately: provoking one on a live house risks deleting a device that is not stale |
| A version nobody cut appeared in the update client, ending in `-rc.N` | **the candidate channel, working as designed** | a pre-release is published nightly whenever the code moves, and the client is offering it because that installation has opted into pre-releases — in HACS that is *Show beta versions* for this repository; **on a `marketplace` installation the equivalent switch has not been identified from here**, so if an `-rc` build arrives on one, that is the answer to a question [§6](#6-change-exposure) currently records as undetermined and is worth reporting as such. It is not a stable release and never becomes one by itself. To go back, install a stable version in that client and restart. A candidate has every automated gate this project has and **no time on real hardware** — that is the trade it exists to make |
| A candidate release has no attached zip, or its SHA-256 does not match | **the candidate is not installable by hand; use the update client, which reads the tree at the tag** | the zip is a convenience, and `hacs.json` deliberately does **not** set `zip_release` — turning it on would make HACS require that named asset on *every* release, including the hand-cut stable ones, which the documented release process does not produce. So a missing asset breaks the unzip-by-hand route and nothing else |
| No candidate was published last night | **check whether anything installable changed, then whether GitHub ran the cron at all** | the job stops without publishing if `main`'s tip is already released, if a candidate was already cut from that exact tree (its *first parent* is the tip), or if nothing under `custom_components/` or `hacs.json` moved since the later of that tree and the newest stable release — all three are reported as a notice in the run, so read the run before reading the code. If there is **no run at all**, the slot is late or was dropped, and 🪤 **late is the measured case here: the 2026-12-01 slot produced its run at 17:20 UTC, ~16 h after its 01:07 UTC trigger.** So an empty run list in the morning is not yet evidence of anything; that is best-effort scheduling, not a broken file, and the remedy if a whole day passes is a manual `workflow_dispatch` (and, after two consecutive misses, a push touching `.github/workflows/`). ✅ **Both halves of this row have now been seen working on the same run, and it is the one to read before suspecting anything.** The 2026-12-02 slot fired **21.5 h** late (22:40:36Z) — so the lateness is a range of 16–22 h across two measurements rather than a single data point, and an empty run list at *any* hour of the day says nothing — and that run was also the first *scheduled* exercise of the "bounded by the later of the last candidate's tree and the newest stable release" fix: it took **23 s**, every gate step reported `skipped`, and its notice read *"No candidate: nothing under custom_components or hacs.json has changed since 24849c2"* — `24849c2` being the **stable v0.10.0** commit rather than the last candidate's tree, which is exactly what that fix is for. 🪜 **A candidate-channel run that publishes nothing is the publisher being right**, and the thing to read is the notice, not the absence |
| A candidate run is red at **Gate 5** | **something in the published tree looks like an installation** | `check_no_house_data.py` found an IPv4 literal, a MAC, a KNX group address, a credential-shaped string, a push-secret-shaped token, a file that is not code, or too many entity ids in a data file. Treat it as correct until proven otherwise: a release asset here is world-readable permanently and deleting it does not unpublish it. The gate is deliberately narrow — an over-broad gate gets ignored, and an ignored gate is worse than none |
| HACS shows a commit hash instead of a version | HACS installed from the `main` branch | ⋮ → *Redownload* and pick a release version. Nothing in the integration can detect or report this |

---

## 8. Confidence

### Edges

| Edge | Confidence | Basis |
|---|---|---|
| `GET /locations`, `/functions`, `/datapoints` shapes and fields | **measured** | real-controller dumps via `tools/dump_controller.py`; unit tests use real URNs and datapoint types |
| `PUT /datapoints/values` → 202, and 202 ≠ applied | **measured** | enum-verbatim probing: `on` produced a telegram, `1`/`true` produced nothing |
| Control/status collapse into one datapoint | **measured** | writing an `se-ac-switch` status datapoint emitted a `groupwrite` to `object-1` |
| `dpt.scaling` published as percent (raw 128 → `50`) | **measured** | written both ways round on the same object |
| `dic:dpa.*` archetype ⇒ the Touch slot the datapoint came from | **measured**, and the invariant is a **sum rather than an equality** | every row of `datapoints.py::DPA_ROLES` comes from the skillset's `widget-api-matrix.json`. That file was **regenerated** and re-checked on 2026-11-30: **80** measured archetypes, **75** mapped, **5** refused one at a time in the file with a stated reason — a status bool whose polarity was never driven, a charger state that already reports verbatim, a writable command that already reaches `select`, and two `dpt.epoch` slots whose epoch base nothing pins. `tests/test_datapoints.py` now pins the 75, so a future regeneration fails a test rather than relying on somebody remembering to check the sum. 🪤 Two of the 49 widget types were measured **another way** — `se-energy` and `se-charger` in a scratch object bank rather than through the three-way sweep — which is why `tests/test_measured_coverage.py`'s 144 rows are *not* expected to grow with the matrix, and why a reconstruction of those rows that silently skips what it cannot resolve will report "0 missing" either way |
| Which `fct.*` a widget publishes, and with which datapoint types | **measured** | the same sweep; the mapping is the summary table in `widget-matrix.md` |
| A gauge's `gauge-device` setting is published as a second function `@type`, `urn:knx:fct.schneider.<value>` | **measured** | scratch gauges on one object, read back from the API: `{}` → `fct.schneider.generic` (and `minimum 0, maximum 100`), `weather.humiditySensor` / `power.powerSensor` / `weather.CO2Sensor` → the matching URN, `device.*` plus a typed name → `fct.schneider.device.<name>`, **composed without validation**. Confirmed again on 15 live tiles |
| …and which role each of those values means | **three measured, six inferred from the rule** | `weather.humiditySensor`, `weather.CO2Sensor` and `power.powerSensor` were read back as published types; the other six rows of `FCT_GAUGE_ROLES` apply the measured composition rule to `gauge-device` values read off the widget's own `script.js`. Safe in this direction: a URN that is never published simply never matches and the gauge stays the plain sensor it was. 🪤 There is **no temperature value in that enum at all**, so a temperature gauge is indistinguishable from an unconfigured one — the quantity most likely to be on a gauge is the one that cannot be typed |
| `fct.se8000` publishes `(bus − 32) × 5/9` and labels it `C` | **measured** on the read path | three bus values, cross-checked against a control `se-thermostat` on the same group address. **Undoing it on a write is inferred**, never observed |
| A KNX height position is 0 % when fully up, so HA's position is its inverse | **asserted** | the KNX convention for DPT 5.001 and Home Assistant's own KNX integration default. Not measured here, and not reported by the API |
| The stop object's `decrease` is what a stop sends | **measured** ×2 | the write put raw `00` on the group object (2026-11-22, bus monitor), and all three vendor Touch shutter widgets write literal `0` to that slot. What an *actuator* then does with a 0 is its own affair — untested, and the README asks for a report |
| The Touch `height-invert` slot does not change what the API publishes | **measured** | the slot exports no datapoint at all, driving it from the bus left the published height unchanged, and nothing in the Touch front-end bundles reads it (2026-11-22). So HA's fixed inversion is not undermined by an installation that wires it |
| An enum member encodes by name, not by list position | **measured** | `dpt.heatCool` published `["heat","cool"]`; `heat` → raw `01`, `cool` → raw `00`, decoding the same way back |
| The function/datapoint graph is a cache the `apit3` daemon regenerates | **measured** | with that daemon stopped: 200s, live values, and no new widget exported at any wait |
| …and the half that answers requests is not a process at all | **measured 2026-11-22** | `apit3` is **two components**: the REST surface (`/functions`, `/datapoints`, `/subscribe`, `/subscriptions`) is nginx-embedded Lua with no process of its own and answers whenever nginx is up, while the export-maintaining, callback-delivering daemon is a separate process with its own pidfile. That is the *mechanism* behind the row above and behind the silent-push row below: both failures are one dead process that the answering half does not depend on. It is also why a frozen export has no in-band detector to add: the standing rule in `AGENTS.md` §4 is not to try |
| `dpt.R-G-B` carries a six-digit hex triplet | **observed-only** | the `3BHEX` unit and the measured values match it; a non-triplet value is reported as no colour rather than parsed |
| The 3rd-party API's `Accept` rule: **match the served type or wildcard it, and never omit the header** | **measured**, full matrix | 2026-11-22: `*/*`, `application/*`, `application/vnd.api+json` and any list containing `*/*` → 200; `application/json` alone, `text/*` **and an absent header** → 406. So the earlier summary ("plain json is 406") was true but misleading — the two `/.well-known/knx` probes in `api.py` send `application/json, */*` and sit in the 200 column *only* because of the `*/*`. Dropping it would turn every answer on that surface into a 406, which reads like a wrong endpoint. The matrix is in [docs/controller-api.md](controller-api.md) |
| The management route is 39 operations wide, HTTPS-only, and restore is callable with the integration's own credentials | **measured** | the skillset's app-store survey, 2026-11-22. This integration calls four of those operations; see [§3](#explicitly-not-part-of-this-system) for why the rest stay unexposed |
| `custom/deviceInfo` carries no MAC and no serial on firmware 3.1.0 | **measured 2026-11-21**, and now **in conflict with a later reading** | the 2026-11-21 live read returned only `architecture`, `fwVersion`, `hwVersion`, `lastUpdate`, `uptime`; the 2026-11-22 management-surface survey reports the same endpoint returning the unit's **service tag**. Both cannot be complete. Unresolved here, and deliberately not guessed at — ask for a re-read of the payload's key names. What *is* certain from the code: `identity.py` matches only `macAddress`/`mac`/`MAC`/`macaddress` and `serialNumber`/`serial`/`serialnumber`, and `health.parse_health` publishes neither, so a field under any other name is adopted as identity by nothing and published by nothing. If a re-read names it `serialNumber`, that changes — and it would become entry identity *and* a value in a public diagnostic |
| Collections ignore `?offset=`/`?limit=` | **measured** | `items == total` on every request |
| Export needs write object **and** status feedback | **measured** | a test layout built with channels deliberately incomplete, compared against the dump |
| `disable_export` is a real second gate, boolean-only | **measured** | written both as `true` and as `1`, then read back |
| Function published before its datapoints (~15 s, longer under churn) | **measured** | `se-alarm-water`, `se-light-dimmer-rotary`, `se-thermostat-vdc`, re-measured on a quiet controller |
| Channel fan-out 1:N; `se-logic-thermostat` → 25 functions / 48 datapoints | **measured** | full-slot sweep |
| `se-danfoss-thermostat` + `object-device-status` wedges `/datapoints` | **measured** | bisected one slot at a time; 37 other types with the same slot are harmless |
| Intermittent 5xx on `/datapoints` / `/functions` | **measured** | observed repeatedly during export recomputation |
| Datapoint and function ids stable across widget edits and renames | **measured** | ids byte-identical across edits; API `title` follows the rename |
| `PUT /functions\|locations/attributes` → 405 | **measured** | probed |
| `/locations` is flat, every `type: null` | **measured** | dumps |
| Both management backup endpoints return a password-protected ZIP | **measured** | `tools/probe_management.py`, and end-to-end in a real HA |
| The backup response has no JSON envelope and no `success` key — the body is the archive | **measured** | the same probe; re-confirmed in the wiser-knx-skillset round of 2026-11-20 |
| The project archive's size drifts upwards while its entry count holds | **measured, but not on this repo's controller** | the skillset's reference controller, **2026-11-20**: 452133 B against the 423–431 KB band recorded earlier, entry count identical at every measurement. A fact about that controller on that date — the direction is what the code relies on, not the numbers |
| `zip_entry_count` refuses a non-ZIP body, and `_store` writes nothing for that kind | **inferred from code**, unit-tested | `tests/test_backup.py` covers the single-kind refusal, the `0600` mode and a zero-entry archive. No controller has been made to answer 200 with a non-archive, so the *trigger* has never been reproduced against real hardware |
| The per-kind interleaving: a refused `project` leaves a written `system` file and skips that round's prune | **inferred from code**, confirmed locally | not covered by any test. Verified for this revision by calling `_store` directly against a temp directory with a valid `system` and an invalid `project` payload: the system file was present at `0600` and two over-`keep` files survived. Local filesystem only — no controller, no HA |
| Entries of a password-protected ZIP list without the password | **inferred** | a property of the ZIP format and of `zipfile` (only entry *contents* are encrypted); asserted in the code's docstring, not probed against a real controller archive |
| Backup password rule | **measured** | controller returns 400 below it |
| `/custom/deviceInfo`, `/flashsys/Status/SystemStatus` field names | **measured** | management-API probe; `health.py` parses the real payloads |
| Light/switch control end to end, including the 202 | **measured** | real HA against a real controller |
| The 1 % brightness floor reaches the controller as 1 % and `turn_off` still as 0 | **inferred from code**, unit-tested | `tests/test_platform_entities.py` pins 1 → 1, 128 → 50, 255 → 100 and `turn_off` → 0, and is red against the pre-`b7c69ae` conversion. No dimmer has been driven from a real Home Assistant since the change, so what an *actuator* does when asked for 1 % — dim to its own minimum, or ignore it — is unobserved |
| `/.well-known/knx` returns an `api.base` | **observed-only** | the probe works; a controller actually *moving* its base has never been seen, and the regex guard has only been unit-tested |
| HTTP 404 from a backup endpoint on the initial automatic backup | **observed-only** | seen exactly once; the button worked at the same time. Cause unknown |
| `fct.se8000` F→C conversion on `dpt.valueTemp` | **measured**, but **not on this integration's path** | verified against an `se-thermostat` on the same group address. Only matters if climate returns |
| `fct.gasSensor` concentrations (factor of 1000) | **observed-only, unexplained** | `se-air-quality` `no2`/`ozone` published `0.0215` for a raw 21.5. Sensors from functions are not imported, so it is off-path |
| zeroconf matchers (`wiser*`, `spacelynk*`, `logicmachine*` on `_http._tcp`) | **inferred** | from `manifest.json`; the probe-before-prompt guard exists precisely because the match is a guess |
| DHCP OUI matchers (`000CC6*`, `000054*`, `E04F43*`) | **inferred** | vendor ranges; they cover far more than controllers, hence the probe |
| `GET /messaging/ws` is **not served** by this firmware | **measured — an absence, deliberately established** | 2026-11-22, firmware 3.1.0 / `apit3` 1.36.3: 404 for every subprotocol and path shape, with and without a credential, identical to a deliberately invented path, while the same request builder reached 200 on `/node` in the same run; nginx registers no `messaging/*` route, the on-box OpenAPI set defines none, and the string is absent from `/data/apps` and `/www`. Four independent lines agreeing on an absence is as close as this project gets to proving one. **Do not write a frame encoder for it** |
| `POST /subscribe` + `DELETE /subscriptions/{id}` work, and a plain `http://` callback is accepted and genuinely delivered | **measured** | same round. The spec says the callback `url` must be HTTPS; the controller stores the scheme intact and delivers to it anyway — which is what makes push reachable for an ordinary HA install, at the price of values and signature crossing the LAN in clear text. `DELETE` → 204, proven by re-driving the bus and recording silence |
| A `200` from `POST /subscribe` carries **datapoint** rows, not a subscription object, and the new subscription's id is only in `data[n].relationships.datapointSubscription.links.related` | **measured 2026-11-28/29**, against the owner's own controller with the exact body the integration sends | 🪤 This row replaces a sentence in this document's own ancestor that said "200 with the subscription object" — read off the specification, never off a response. That sentence is where both of `ba9414e`'s defects came from, because the unit-test fixtures were written from it: `subscription_id_from_response` returned `data[0].id`, which on this firmware is a **datapoint** id. The code now prefers a row that says `type: "subscription"` (the spec's shape) and falls back to the relationship link (the measured one), so it serves either firmware and guesses on neither |
| A listed subscription reports its callback url in **`attributes`**; its `meta` carries only `{"type": "subscribe.datapoint"}` | **measured 2026-11-28** | same round, off `GET /subscriptions`. `callback_path_matches` read `meta.url`, got nothing for every record, and — because an unidentifiable record is deliberately left alone rather than deleted on a guess — made orphan reconciliation a **silent no-op** for the whole life of the feature. `attributes` is now read first and `meta` kept as the fallback |
| Subscriptions are a **counted, finite controller resource**, the controller never prunes them, and a full table answers `503` with its reason in the body | **measured 2026-11-29** | driven against the live controller while 25 leaked records were registered: a body of **one** datapoint id was refused `503` with `{"errors":[{"detail":"There is too many subscriptions. Free some to unblock","title":"Blocket due consumed resources","status":503}]}`. Two things that follow and are *also* measured rather than reasoned: a one-id body is refused exactly as a 44-id body is (so the ceiling counts **records**, not datapoints), and an unauthenticated `POST /subscribe` answers 401, so authentication precedes this handler and a 503 on this surface is always handler-level rather than a component being down. 🪤 An earlier note read the count dropping 25 → 1 as the firmware tidying up; it was this project deleting 24 by hand. **Nothing about the leak self-heals on the controller.** 🆕 The ceiling's **value** is now measured too (§3f, 2026-11-29): **25 records**, counted per record and not per datapoint — 24 records × 44 ids were accepted and the 25th refused, identically to 24 records × 1 id. Still do not encode it; what it buys is the knowledge that the leak was terminal at the 25th re-assert on any installation, however few datapoints it exports |
| A re-subscribe for the same url **duplicates** rather than replaces | **measured 2026-11-29** | 25 records for one callback path proves it. This was on the "never probed" list and is now off it; the code depended on neither answer (a re-assert deletes before it creates) and still does, but the consequence of a *failed* delete is now known to be cumulative rather than idempotent |
| `attributes.timestamp` on a datapoint row is the **time of the read**, not the time the value last changed | **measured 2026-11-29** | all 44 rows came back stamped within a second of the request. So it can never be used to detect a stale value or a frozen export — which is the one use anybody would reach for it for |
| The callback payload reuses the existing decoder: JSON:API, one datapoint per POST, `value` **always a string**, same engineering units as `GET /datapoints`, `timestamp` real ISO-8601 UTC | **measured** | same round. The subscription silently includes the two automation-trigger virtuals, so a consumer must filter inbound by datapoint id |
| `X-Callback-Signature` = `base64(lowercase_hex(HMAC-SHA256(secret, msg)))` over `"POST " + path + " HTTP/1.1" + authority + Date + len(body) + body` | **measured** | same round. Two traps in one row: it is base64 **of the ASCII hex**, not of the digest; and the `Date` header must be fed in **verbatim** — it is local time mislabelled `GMT`, an hour off the payload's own UTC timestamp, so parsing or re-rendering it breaks the HMAC and it is not a usable clock. The construction is not an inference from the frames: it was read instruction-by-instruction off the delivery daemon's stripped LuaJIT bytecode and then matched against live frames **2 of 2 exactly**. Delivery itself still has a single witness (our own listener); the signature no longer has none |
| The callback `secret` is a signing key the controller stores in **plaintext** | **measured 2026-11-22** | it sits in Redis under `meta.secret` beside the callback URL, readable by anything with a root shell or on-box Lua, and it is never echoed back to the subscriber. So a valid `X-Callback-Signature` proves the frame was not tampered with in flight — worth having, because the channel may be plain HTTP — and does **not** prove origin. The consequences are implemented: a fresh `secrets.token_urlsafe(32)` per config entry, regenerated on every re-assert, never logged and absent from the diagnostic sensor's attributes ([docs/controller-api.md](controller-api.md) §3b–3c) |
| A callback is a **state notification, not an event**, and push **fails silent** | **measured** | changes to one datapoint closer than ~0.8 s are coalesced to the latest value (8 transitions at 0.4 s delivered 4) — so never count edges or reconstruct a sequence; and with the delivery daemon killed the subscription stays listed and the whole REST surface keeps answering 200 while nothing is delivered indefinitely. At 1 Hz neither shows up, so casual testing will not find them. This is why **polling must stay** as a backstop with a full re-read on reconnect |
| A subscription **survives a clean controller reboot** and delivery resumes with no re-subscribe — but the REST surface answers `200` at 25 s while the first callback lands at **39.6 s** | **measured 2026-11-25** | one authorised run on the reference unit; a reboot is a destructive action on a live house and the rig refuses this leg without the owner's recorded authorisation, so it has **not** been re-run. Two controls make it a measurement rather than a tautology: the reboot demonstrably happened (uptime 13 days → 12.7 s, `apit3` back under a new pid) and the record was provably not on flash beforehand (0 greps of the on-flash snapshot for the subscription id while it was live, against 1 after). The consequence for this repo is the ~15 s window in which **every endpoint answers and nothing is being delivered** — a `200` is not evidence push is flowing, on a healthy box |
| An **unclean** power loss can drop a subscription younger than the controller's last Redis snapshot | ⚪ **inferred** from a measured storage model | measured 2026-11-25: a subscription is a Redis key (`app:se-apit3:subscriptions`) in no SQLite table and in no file on disk, and Redis's only flash copy is a snapshot on `save 1800 1` plus one on clean shutdown — which is why the clean reboot preserved it. Pulling power on a live house will not be measured, and nothing in the 3rd Party API can force a flush. This is the standing reason the subscription is re-asserted on a slow beat instead of `GET /subscriptions` being trusted |
| Coalescing is **much wider for about the first minute** after a reboot — 3 of 7 driven changes, each the latest value; 7 of 7 once settled | **measured 2026-11-25** | same run. It changes no state here (nothing counts edges) and it is *expected* to trip `_push_missed`, which lands on full-speed polling and a re-assert — the right answer for a channel that was in fact not delivering yet |
| The nine protocol rows above | **measured outside this repo** | by the skillset's `push_lab.py` / `push.md` (private, `0ca7709`, 2026-11-22; the signature and secret-storage rows re-stated in its architecture revision `c46a9f9`, 2026-11-23; the three reboot rows measured 2026-11-25 and written up in its `push.md` §2i–§2j, artefacts `push-storage-20261125T162807Z.json` and `push-reboot-20261125T161557Z.json`), summarised in this repo's `AGENTS.md` §6. They describe a *controller* contract — they are evidence about the controller, never about the code here. 🪤 Those two shas are **re-pointed**: that repository rewrote every commit on 2026-11-25 to purge two credentials it had committed, so the `63f6ace` and `f2bce62` cited here until now no longer resolve. A sha in a citation is only stable until someone rewrites history — match by subject line when one dangles |
| The four 2026-11-28/29 rows above | **measured on the owner's own controller**, by the Wiser agent on their instruction | not by a rig on a reference unit. That makes them the most direct evidence on this page and the only evidence behind it that **changed** a live system: the same round deleted 25 leaked subscription records to repair that installation. Written up in [docs/controller-api.md](controller-api.md) §3d–§3e and `AGENTS.md` §6; nothing here re-ran any of it |
| `push.py` / `push_utils.py` implement that contract correctly | **no — this was the one row on this page that was wrong, and the failure mode is worth more than the fix** | the **pure half is unit-tested**: `tests/test_push_utils.py` pins the signed byte string, the base64-of-ASCII-hex encoding, the verbatim `Date` and the frame decode, and `tests/test_push_coordinator.py` covers applying a callback, the cadence switch and the liveness decision. 🪤 **Two of those green tests asserted a shape the controller has never emitted**, because their fixtures were written from this project's prose rather than from a recorded response — so the subscription id and the orphan url were both read from the wrong field and the whole teardown path was a no-op under full coverage. Fixed in `ba9414e`, and the tests now carry the verbatim measured shapes, named as such. **The rule this row now exists to carry: a fixture for a remote API is evidence only if it was copied from that API's answer.** ✅ **Both corrected reads are now verified against the firmware that broke them, in the field rather than by review**: on v0.9.2 the pre-subscribe reconcile cleared a full ceiling with no hand deletion and the sensor reached `pending` with all 44 datapoints, and `GET /subscriptions` answered **exactly 1 record** an hour and a half later across the update's own restart — against 1 → 2 on a single reload of the unfixed build. So `subscription_id_from_response` and `callback_path_matches` are `observed-only` on a real installation rather than merely unit-tested, and neither should be re-opened without a new measurement. The rest of the Home Assistant half is still **inferred from code**, with two exceptions now observed on a real installation (see the next two rows) |
| Registration from inside a real Home Assistant: URL resolution, webhook registration and `POST /subscribe` | **observed-only**, twice, on one installation | 2026-11-28 it resolved a URL, registered the webhook and was refused by the controller (`503`), which is what exonerated the two halves that had never run; 2026-11-29, after the leaked records were cleared by hand, the *unfixed* build subscribed all 44 datapoints at the first attempt and the sensor reached `pending`. Seen happening on someone's house, not deliberately exercised, and the watchdog, the re-assert and the unload-time delete are still read off the code. **No Home Assistant has yet received a callback from a controller** |
| v0.9.1's `failed` status and its `reason` attribute reach a reader | **observed-only 2026-11-29** | the sensor read `failed` with `reason`, `datapoints_subscribed` and `callback_path` all legible on the owner's installation — which is exactly what the `unavailable` collision had been hiding, since Home Assistant drops `extra_state_attributes` for an entity it considers unavailable. The rename did the job it was made for |
| A frame the integration refuses never reaches entity state | **inferred from code**, unit-tested | an unsigned, mis-signed or oversized frame is counted and dropped before `async_apply_push_values` is reached, and a datapoint id the last poll did not return is ignored. The endpoint answers 200 either way: what the delivery daemon does with a non-200 is **not measured**, so provoking it is not worth the diagnostic |
| Push degrading always lands on working polling | **inferred from code** | every failure path — no reachable HA URL, a refused `POST /subscribe`, a callback that never arrives, delivery stopping mid-run — calls `async_set_push_cadence(False)` and leaves the coordinator on `scan_interval`, which is what the integration did before push existed. Reasoned from the code and from the fact that the poll is never cancelled, **not** demonstrated in a real Home Assistant |
| Edge 52a: a `fct.power` value's scale comes from the group object's free-text `units`, and **nothing in the payload moves when it does** | **measured 2026-11-27, corrected 2026-11-28** | an A/B on one object, one bus value and one datapoint id: changing nothing but that text moved the published value `7000` → `7` while `attributes.unit` stayed `Wh`, as did the id and the `@type`. The correction matters as much as the measurement — the first round read it as a straightforward DPT-to-unit question, and it is not one: 13.013 is natively kWh and is published as Wh. Measured upstream, not here, and written up in [docs/controller-api.md](controller-api.md); nothing in this repo re-ran it. The code's response is three refusals rather than a conversion, which is why this row cannot rot: **there is nothing to key a fix on**, so no future measurement can make one correct |
| 🆕 Edge 52b: a cumulative energy meter is typed from the datapoint's own published label | **deliberately split four ways, and the split is the whole row** — the mechanism is **measured upstream**, the `Wh` label rests on **one A/B and nothing wider**, the `kWh`/`MWh` keys are ⚪ **inferred and have never matched anything from hardware**, and the code is **inferred from code**, unit-tested | the mechanism is the 2026-11-28 A/B of edge 52a read the other way round: changing the group object's free text moved the published value `7000` → `7` while `attributes.unit` stayed `Wh` throughout, which is what establishes that the controller publishes the **base** unit beside the already-converted number — so the label agrees with the value it sits next to. ✅ That reading is corroborated from the controller side, independently of ours: the wizard project's own architecture revision of 2026-12-03 records the same A/B as a direction asymmetry ("the `units` string is the scale factor, and `attributes.unit` reads the same in both directions"). 🪤 **What is *not* measured is the table.** `Wh` is the only label this firmware has ever been seen publishing, from that single A/B; `kWh` and `MWh` are in `ENERGY_UNITS` so that a controller which *does* publish a scaled label is typed rather than silently untyped, and they are **not** a claim that one ever does. No Energy equipment on the one live controller has had its `attributes.unit` read at all — that installation exported no `fct.power` function at the 2026-12-02 read, and the two the wizard created that morning were removed by hand. The Home Assistant half is read off the code and pinned by `tests/test_datapoints.py` and `tests/test_platform_entities.py`, with **both new entity assertions mutation-checked** before being trusted (forcing `MEASUREMENT` breaks the positive case, accepting any unit string breaks the fallback) — this page's own rule about a fixture that the code cannot read, applied rather than restated. 🪜 Read the row for what it claims: that a label is published beside the value and agrees with it. Whether that label names the object's **real** quantity is a property of the installer's free text, is undetectable from here by construction, and is the risk the owner accepted in terms on 2026-12-02 |
| A measured room temperature on an `se-co2-humidity` tile arrives as a real °C sensor with statistics | **measured upstream 2026-11-28**, and **verified against this code by running it** on 2026-11-30 | the upstream half is a live read: that widget with **only** its `temperature-value` slot bound exports `urn:knx:fct.airQuality` with a `urn:knx:dpt.valueTemp` datapoint, unit `C`, reading a real value — so the firmware catalogue's `requiredForApp` list of all three slots describes the Touch editor and not the export gate. The control arm is what makes it decisive: the *same* object on an `se-gauge` with min/max/decimals set still exports `dpt.generic` with an empty unit. The half this repo owns was then run rather than reasoned — that shape yields exactly 1 sensor with `ROLE_TEMPERATURE`, the three-slot shape yields temperature + humidity + CO2, and both are pinned in `tests/test_plan.py`. 🪤 The one-slot case is asserted **twice**, once with the archetype the three-slot arm publishes and once with an archetype the role map has never seen, because the measurement recorded the DPT and the unit for that arm but **not** the archetype — so `dpt.valueTemp` alone has to be enough. Do not expect these entities on the one real installation yet: the upstream change sits in a build its own release note marks not built and not installed |
| Edge 63: the Delete-device permission | ✅ **measured 2026-12-01** for the permission and the removal; still **inferred from code** for all three refusals | the pure half was always unit-tested (`tests/test_identity.py` covers `device_is_removable`, `function_id_from_identifiers`, the empty-export refusal and the controller device). The field half is now the stronger evidence: on the stable v0.10.0 and after a 51 s restart the entry reported `supports_remove_device: true`, **40 of 40** `config/device_registry/remove_config_entry` calls succeeded with **0 refusals**, the registry went **69 devices → 29**, all **41 entities** were untouched with 0 unavailable, and it was still 29 a poll cycle later — which also means the dynamic add path did not re-create what a user had deleted. 🪤 **The three refusals were deliberately not exercised and this row should stay split**: a refusal that wrongly permitted would delete a live device and its history, so the negatives are tested where a mistake is free. By the same logic, what a user *sees* on the device page and whether the refusal messages read sensibly is still unknown — nobody was watching the UI, the evidence is the websocket result and the registry counts |
| Edge 54's body cap bounds the *read* rather than measuring it afterwards | **inferred from code**, unit-tested | `tests/test_push_api.py` covers it. The reasoning is the part worth checking rather than the code: `request.content_length` is `None` for a chunked request, so the pre-read check cannot bound anything, and `StreamReader.read(n)` returns what has arrived rather than `n` bytes, so the loop reads to one byte past the cap and then refuses. **No oversized or chunked callback has ever been sent by a controller** — the frames measured are small and have a `Content-Length` — so the path this closes has never been seen in use, and it is closed because the endpoint is unauthenticated by necessity, not because anything exercised it |
| A failed backup's `last_error` no longer names the controller host | **inferred from code** | `07e8cf7` replaced the wrapped `aiohttp` exception text with the endpoint plus the exception class. The reason it matters is an egress fact rather than a cosmetic one: `last_error` reaches the **Last backup** sensor's attributes and edge 62's download, and `REDACT_KEYS` works by key name, so it could never have seen a host inside a message it keeps. Read off the code on 2026-12-01; no test pins the absence of a host in that string |
| Edges 1a–1e: the candidate channel publishes a gated build with nobody acting | **observed-only for the publication, inferred from the workflow for every gate** | the publication is measured in the weakest possible sense and that is still better than reading the YAML: `GET /repos/bartosekpetr/HomelYnk-HA/releases` reports **`v0.10.0-rc.1`, `prerelease: true`, `draft: false`, published 2026-12-01T06:10:23Z**, read for the previous revision. Everything *inside* the run is read off the file: the six gates, the detached manifest bump, the `git archive` artefact, the byte-identity check and the prune. ✅ **The schedule is no longer unproven, which was the open half of this row**: `v0.10.0-rc.2` was published 2026-12-01 at **17:22Z** by a run GitHub reports as `event: schedule`, i.e. the 01:07Z slot fired ~16 h late rather than being dropped. So "nobody acting" is now witnessed end to end — a cron the repo did not touch produced a second public build — and the lateness, not the absence, is the thing to expect. ⬛ **The private mirror (edge 1d) never ran in this job, and now it never will** — the previous revision read "almost certainly never run" and that was right for the wrong actor. Measured 2026-12-02: the repository has **0 Actions secrets**, so the step had been taking its skip branch on every candidate; the owner then declined to mint the PAT, and the mirror moved to the agent. ✅ **The mirror itself is no longer unexercised**: `v0.10.0-rc.1` and `-rc.2` are both on `bartosekpetr/HomelYnk-HA-rc` as pre-releases, tags and `rc` branch included, with all four assets downloaded back out and their SHA-256 matching the public ones byte for byte. 🪜 What is observed is therefore the *mirror*, not this edge as drawn: a human-triggered agent did it, so "with nobody acting" covers 1a–1c and 1e and stops short of 1d. 🆕 **One piece of edge 1a that was `inferred` is now `observed-only`, and it is the decision step rather than the publication**: the 2026-12-02 scheduled run exercised the "bounded by the later of the last candidate's tree and the newest stable release" logic for the first time and declined to cut, in 23 s with every gate step `skipped`, printing a notice that names the **stable `v0.10.0`** commit as its comparison point. That is the fix's whole purpose — bounded by the last candidate's tree alone, every stable release schedules exactly one spurious candidate the night after it, because a stable cut bumps `manifest.json` on `main` and that file is under `custom_components/`. So the *stateless* half of the detector has now been watched answering correctly on both branches: cut (twice) and skip (once) |
| `scripts/check_no_house_data.py` finds what it claims to find | **inferred from code**, unit-tested, and **at zero findings against the tree as committed** | `tests/test_rc_scripts.py` covers both scripts. 🪤 Read the limit plainly rather than trusting the name: it is a **pattern gate**, so it catches the shapes this project's own history says leak (an IPv4 literal, a MAC, a group address, a credential matched against the controller's password rule, a push-secret-shaped token) and it **cannot see a room name or an appliance name** — the same blind spot edge 62 has, for the same reason. What covers that is the file-type allowlist and the entity-id count in data files, which is why those exist at all; what does not cover it is anything line-level, in a tree whose own modules are called `sensor.py` and `cover.py`. The structural protection is `git archive`, not this script |
| Every other spec path (`/sites`, `/node`, `/devices`, `/installations`, bulk and project writes, `POST`/`PUT /locations`) | **inferred from the spec only** | never called by this integration, never probed |
| Edge 1: a client offers an update only from a published, non-draft, non-pre-release release | **observed-only, and for HACS specifically** | v0.8.0 was tagged and pushed on 2026-11-22 and HACS offered nothing until the release was published; v0.7.0-beta.1/.2 were published *as* pre-releases and are invisible by default. Seen happening, not deliberately tested, and never bisected against HACS's own source. ⚪ **Unprobed for the client that actually matters**: the `marketplace` integration was only ever watched taking a *stable* release (0.9.2 → 0.10.0), so what it does with a draft or a pre-release is unknown here |
| 🔴 Edge 1's HA end on the one installation with readings is **Home Assistant's own `marketplace` integration, not HACS** | **measured 2026-12-01**, on that installation, by the Wiser agent | three independent reads agreeing: the registry row for the integration's update entity reports `platform: marketplace`; the 60 loaded config entries include **no `hacs` domain at all**; and every `hacs/*` websocket command tried — `hacs/repositories`, `hacs/repositories/list`, `hacs/info`, `hacs/config`, `hacs/status` — answers `unknown_command`. The mechanics measured in its place: `update.install` took 0.9.2 → 0.10.0 in under 10 s, and `supported_features` of 23 includes install-a-specific-version. 🪜 **Why this is a confidence row and not a trivia row**: for nine revisions this page carried HACS statements as facts about that installation, including the *Show beta versions* premise that bounded [§6](#6-change-exposure)'s largest exposure. A fact about a distribution channel is not a fact about an installation until somebody has looked at the installation. ⚪ **Unprobed:** whether `marketplace` has a pre-release opt-in at all, and whether any *other* user of this integration is on HACS — the sample here is one box |
| 🪤 An update entity's `latest_version` is a **stale** value, and `homeassistant.update_entity` does not refresh it | **measured 2026-12-01** | with `v0.10.0-rc.1` and `-rc.2` both published, that entity reported `latest_version v0.9.2` with a `last_changed` two days old; **six** forced `homeassistant.update_entity` calls across 90 s moved it not at all, while a `POST` reload of the marketplace config entry surfaced a release published minutes earlier within 10 s. This row exists because the stale value was *acted on*: it was read as "pre-releases are off for this repository" and written into a release commit message before a reload showed the data was merely old. 🪜 The general form is worth more than the instance — **an entity that reports an external system's state is evidence about when it last looked, not about that system** — and the consequence for this page is a negative: "the user is not being offered it" can never be cited here as evidence about a release or a setting. Whether that installation would be offered a pre-release remains **undetermined**; the honest check for whether a build arrived is the **loaded** version from `manifest/get` |
| The certificate-changed reauth card is raised on a real installation | **observed-only** for the card, ⚪ and its **trigger is now unexplained** | owner-confirmed 2026-11-22: a controller presenting a different certificate than the pinned one produced the **"Controller certificate changed"** card with the new and previously trusted fingerprints, exactly as the code draws it. **Submitting** that card — `async_update_reload_and_abort`, entry and entity ids preserved — is still **inferred from code**: the owner removed and re-added the entry instead, so that branch has never been run. 🪤 **What the 2026-12-01 durability measurement takes away is the explanation, not the observation.** The certificate on that unit was stable from 2026-11-20 to 2026-12-01 across a firmware upgrade, so "the upgrade re-issued it" cannot be right, and nothing recorded the fingerprint the client actually saw that day — so the card is a real observation with no established cause. Do not write one into this page to tidy it up |
| The certificate cannot be validated by any host string, and is durable across a firmware upgrade | **measured 2026-11-29 / re-measured 2026-12-01**, by the Wiser agent on the one live controller, not here | the no-SAN finding is `openssl x509 -text` on the served certificate (no extensions at all, `CN = Wiser for KNX`) plus a four-arm client matrix (`verify=True`/`False`/`<ca bundle>`/unset, all 200 with the right pin, all refusing a wrong one); the durability finding is the fixed serving path, the absent-or-empty regeneration condition, the upgrade keep-list and a fingerprint that matched 11 days and one firmware upgrade later. Written up in [docs/controller-api.md](controller-api.md) §*The certificate: durable, and unvalidatable by anyone*, and reported there on its own description because the research repo it came from is private. ⚪ **Unprobed:** whether a *different* unit or a later firmware ships a certificate with extensions — every statement here is about this hardware on firmware 3.1.0 |
| The v0.7.x → v0.8.x upgrade path | **never run** | v0.8.0 stable is the version every existing user will take it on, and no installation has upgraded across it. The one installation this project has readings from was a **fresh** v0.8.0-beta.2 install on 2026-11-22; its entity list (2026-11-29) therefore says nothing about an upgrade, because none of those entities predates v0.8.0. ⬛ That install was recorded here and in `AGENTS.md` as having come **through HACS**, which the 2026-12-01 measurement makes doubtful — there is no `hacs` entry on that installation now — so the *channel* of that first install is **unreconciled** (it could have been marketplace all along, or HACS since removed). Nothing depends on it: what matters for this row is that the install was fresh, which the entity list confirms. What a v0.7.x registry looks like after the sweep was removed is still unobserved |
| Everything HA-runtime: flow steps, registries, scheduler, services, backup hooks, migration | **inferred from code** | `tests/conftest.py` mocks HA when it is not installed, so these are reasoned from the code and from the manual checklist in [docs/development.md](development.md), not asserted by the suite in every environment |
| Edges 59–61: diagnostics reads the registries, `hass.states` and the coordinator | **observed-only** since 2026-11-28, pure half unit-tested | the whole path has now run twice on the owner's Home Assistant (HA OS 2026.11.3, integration `0.9.0-beta.1` then `0.9.1`) and produced files that were read in full — so this row is no longer read off the code, and the standing worry that it was "the one unexercised path the project is actively depending on" is closed. It is `observed-only` rather than `measured` because nobody constructed the conditions: the files were taken as-is from a live installation, and the three reads themselves (`er.async_entries_for_config_entry`, `dr.async_entries_for_config_entry`, `hass.states.get`) are still mocked in the suite. 🪤 The test that covers the shaping was **red in CI from `a086d28` to `3baacd9`** while passing locally, because it stubbed the registry *row* lookups and not `async_get`; a green local suite was never evidence about this row (see [§6](#6-change-exposure)) |
| Edge 60's join: `stale_entities` names an entity whose controller id is no longer exported | **observed-only 2026-11-29** for the join, ⚪ still **inferred** for the premise under it | the join ran against a real registry and worked: **73** entities reported `no_longer_exported`, exactly the same 73 that were unavailable, with the 23 `numeric_suffix` entities inside that set and every other `review` category at 0. Its unit tests still pin the ranking (any dashed id inside the unique id matches, so a scene button matches on the datapoint in the middle of it rather than its trailing enum member; an entity with no controller id is never stale; an export of zero ids reports nothing). 🪤 **What the live run did *not* settle is the premise**, and it is worth being exact about why: 60 of the 73 came from scratch widgets that were **deleted**, which explains a missing id without saying anything about recreation, and the 13 owner-side ones are consistent with a bulk import having rebuilt their tiles but were not watched happening. Id stability across widget **edits and renames** is measured; stability across a delete-and-rebuild is the opposite claim and still **nobody has measured it**. So: the join is now evidence rather than code-reading, the *deletion* half of the mechanism is confirmed, and the *recreation* half remains a well-supported inference |
| No Touch widget on firmware 3.1.0 has a **colour-temperature** slot | **measured — an absence, over the catalogue rather than a sample** | 2026-11-27, SMA-246. The skillset's widget rig reads the controller's *own* widget catalogue and builds **every** type in it (not the `app`-tagged subset) with all optional slots populated, recording each type's full slot definition: across **47 types and 269 distinct slots** the only colour slots are `se-rgb-dimmer`'s `rgb`/`rgb-status` (DPT 232.600) and `se-rgbw-dimmer`'s four DPT 5.001 channels. ✅ **Re-checked on 2026-11-30 against the regenerated matrix — 49 types and 281 slots — with the same answer**: still 0 colour-temperature slots and still no DPT 250.600, 7.600 or 242.600 anywhere. A wider enumeration reaching the same absence strengthens this row rather than aging it. Three independent corroborations in the same data: the nine lighting-system widgets publish only DPT 1.001/5.001/9.001/232.600; the catalogue's slot datatypes are the majors 1, 5, 7, 9, 12, 14, 16, 20 and 232, with no 7.600 and no 242/249/250.600; and DPT **250.600** — the controller's own catalogue entry "3 byte DALI brightness and color temperature control" — is used by no slot of any widget, including both DALI group widgets. An enumeration can establish an absence in a way a sample cannot, which is why this row is `measured` and the sentence it replaced in [§3](#explicitly-not-part-of-this-system) was only asserted. **What was not checked**, because it needs the owner's controller rather than the catalogue: what one particular tile in their installation currently publishes. It cannot change the conclusion — no configuration of any widget produces a colour-temperature datapoint — so it is worth asking only if they want to know what that tile is |
| Edge 62: `redact()` keeps the owner's host, credentials, MAC/serial and callback path out of the downloaded file | **inferred from code**, unit-tested | the gate is a **key-name blocklist** (`password`, `backup_password`, `username`, `host`, `certificate_fingerprint`, `unique_id`, `device_id`, `callback_path`, `secret`), applied at any depth. 🪤 A key-name gate is exactly the shape `AGENTS.md` §5 warns about — "a list is not a gate" — because a value can ride out under a key nobody listed, and the entry's `data` is passed through wholesale. The one field that could re-introduce the host is **`api_base`, which is not redacted**; it is safe only because `api.py`'s setter regex-guards it to a plain path and rejects anything containing `//`, so it holds `/api/w4knx/3rdparty/v1` and never a URL. **That is a guarantee enforced in a different file from the redactor, and no test pins the pair** — checked by reading both on 2026-11-26, not by running them. `port` is unredacted by choice. The signing secret is not reachable from here at all: the push manager does not expose it |
| Edge 62's payload deliberately carries the installation's own group object names, room names and current values, and a key-name gate structurally cannot see them | **inferred from code** for the content, on a **leak class measured 2026-11-26** for the blind spot | read off `diagnostics_utils.py` and `diagnostics.py` on 2026-11-27: every datapoint row keeps `title` and `value`, every function row keeps `title` and `location_id`, each device row keeps `name` (`name_by_user or name`) and `area_id` — which `entity.py` suggests from the controller's own room name — and each entity row keeps its name and state. None of those keys is in `REDACT_KEYS`, and none could be: the title is **the** diagnosis, because a leftover datapoint entity is named from it. The blind spot is not hypothetical. The skillset's own artefacts carried three real group-object names in twelve places while *both* its gates passed them — the value stage keyed on credential-shaped facts and could not look at a label, and because it reads raw bytes a JSON `\uXXXX` escape hid one of the three from it entirely (`AGENTS.md` §5–§6, 2026-11-26). So the honest statement of this edge is: the redactor is a credential gate, the label gate is a **sentence in `README.md`** asking the user to read the file first, and `AGENTS.md` states the rule as safe-privately / not-safe-in-public. This repo's own tracked tree was swept on the same date and carries no house label |
| Edge 62 is the only egress from this system that is **not** to the controller | **inferred from code** for the claim, **observed-only** for the payload | everything else crosses the boundary at the bottom of §1 to a device on the owner's LAN. This one crosses to a human, and nothing in Home Assistant warns a user what is in the file before it downloads — see the row above for what that is. 🆕 Two real payloads have now been produced and read in full (2026-11-28, 2026-11-29), so what the file contains is no longer only reasoned from the code: the installation's own function and datapoint titles, room-derived areas, device names and every current value were all in there as drawn, under no redacted key. One field has since joined them from outside the system — the push `reason`, carrying the controller's own refusal sentence — which is why `safe_error_detail` drops anything host-shaped rather than trimming it |
| The dynamic add path (`async_setup_plan_entities` firing on a later poll) runs in a real Home Assistant | ✅ **observed-only 2026-11-29, and now observed *at scale and from the installation's own side* 2026-12-02** | it had been on the never-run list since v0.8.0 and came off it by accident: Home Assistant's own frame warning for the deprecated `via_device` is raised from exactly that call site, on that installation, which proved the later-poll branch executed. That evidence was a deprecation warning — as indirect as `observed-only` gets, and it is now superseded by a direct one. After 24 `fct.switchingSocket` tiles were created on the controller, the owner reports **~24 new switch entities appeared on their installation on their own, with no Home Assistant restart**. So the branch is exercised carrying a burst rather than a trickle, and the two readings bracket it usefully: it adds what the plan grew (24 in one poll), and the 2026-12-01 removal run showed it does **not** re-create what a user deleted (29 devices, still 29 a poll cycle later). ⚪ Still `observed-only` rather than `measured` for one honest reason: nobody instrumented the poll that did it — the evidence is the entity count on one side and the function count on the other, taken after the fact. The next burst due is the wizard's `fct.airQuality` tiles, and it should be read the same way |
| Every value that installation's controller publishes sits at its type default | **measured 2026-11-29, and explained — the controller is not on the house bus** | 29 numeric datapoints at `0`, 12 switch datapoints `off`, enums on a first member, the two automation virtuals on the nil UUID — with no change across 72 h of Home Assistant history in a lived-in house, while the poll succeeded every 10 s in ~0.7 s. Three things this is **not**: not a parsing fault here (the values arrive that way), not the frozen-export row above (that was measured to leave values *live*), and not a failing poll (`last_update_success true`, zero `consecutive_server_errors`). 🆕 The controller-side round closed it the same day: **0 of that installation's 434 house group objects has ever received a telegram**, 7 days of the controller's own object log hold zero house rows, every object carrying a value is one of this project's own `32/*` fixtures, and an authorised `GroupValue_Read` left the box and went unanswered — the owner then confirmed the controller is not attached to their bus. So every layer in this diagram is faithful and the repair is a wire; see [§7](#7-failure-attribution) |
| The whole decision chain runs clean against that installation's **current** export — 13 locations, 51 functions, 63 datapoints | **verified by running this code against the live export, 2026-12-02** — not measured on a controller by this page, and not reasoned from the code either | the export was read off the controller by the Wiser agent and the decision chain was then run over it here: **24 switch specs** (one per `fct.switchingSocket`, each consuming its single writable `dic:dpa.417.70`), 11 light, 15 sensor — **50 entities against 51 functions**, with the `fct.alarmAutomation` virtual correctly skipped, **0 orphan datapoints, 0 datapoints without a role and 0 leftover datapoint entities** from any socket. This is the widest real export this page has ever been checked against and the only code change it needed was none. 🪤 Read what it is evidence *about*: the classification, role and plan decisions on real data, and **not** the Home Assistant half — the entity count on the installation is the owner's report (see the dynamic-add row), not something taken from a registry here |
| A `fct.schneider.power.equipment.<family>` URN this page has never seen still degrades correctly | **verified by running it 2026-12-02**, with a negative control in the same run | the controller-side Energy app copies an equipment's family into the function's second `@type`, and the wizard's is **`custom`** — a member of a 27-value enum chosen with no reference to Home Assistant, i.e. the same hostile-vocabulary case as `fct.schneider.device.<name>`. Run against that exact two-slot shape (`dic:dpa.65531.51` active power, `.52` cumulative consumption, both read-only): `classify_function` → `sensor`, the two roles resolve, `plan_entities` → **2 sensor entities, nothing on any other platform, 0 datapoints without a role**. ⬛ That run predates edge 52b by a day, so read it precisely: `.52` answered `ROLE_MEASUREMENT` then and answers `ROLE_ENERGY` now, and the **plan** outcome is what was verified and is unchanged — the platform split does not depend on which of the two roles it is. The published label in that shape was never read, which is why 52b's own row is split as it is. 🪜 Why it is safe whatever the family string says: both slots are **read-only**, so `composite_is_viable` finds no writable role and the function degrades to datapoint sensors by the [§3](#3-components-and-responsibilities) contract rather than by anything knowing the word `custom`. The negative control is what makes this a measurement rather than a fixture reading its own answer back — an archetype the role map has never seen answered `None` in the same run |

### Never probed

- **Delivery into a running Home Assistant.** Registration is no longer on this list — it ran on
  2026-11-28 and 2026-11-29 (see the edge table) — but **no Home Assistant has yet received a
  callback from a controller**. The one opportunity was a quiet house at 01:00 with 0 of 44 values
  moving in 100 s, which is silence rather than failure. Still read off the code: the liveness
  watchdog, the slow-beat re-assert, and the unload-time delete *as a whole flow* (its one
  `DELETE` has now been seen answering 204 with a correctly extracted id, driven by hand). What to
  ask for when a callback first lands: the **Push** sensor's state, `callbacks_received`,
  `callbacks_rejected`, and whether entity state tracks the bus between backstop polls.
- Whether the **25** is global or **per callback url**. The ceiling's value left this list on
  2026-11-29 (§3f: 25 records, counted per record) but its scope did not: every record in both runs
  belonged to this project or to the integration, so what a second consumer of the same controller
  would get is unknown. It changes no code — one record per entry is already the cheapest shape —
  and it only matters to somebody running a second subscriber alongside Home Assistant.
- Whether there is any cap on **datapoints per subscribe body**. Still unmeasured and separate from
  the ceiling: 44 ids in one body are accepted, but 44 is every datapoint this installation exports,
  so there is no way to ask the question from here. The code depends on no answer: the whole set goes
  in one request and `PUSH_SUBSCRIBE_CHUNK` batching is the fallback, not a prediction. 🪤 Do not
  reach for that batching to be safe — §3f measured that each extra record costs one of only 25
  slots, so splitting a body for size trades a cheap unknown for a measured scarcity.
  🆕 Two items left this list on 2026-11-29 and are now in the edge table: a re-subscribe
  **duplicates** rather than replaces, and `attributes.timestamp` is the time of the read. A third
  left it on 2026-11-25 — what a subscription does across a **controller reboot** — and is measured
  for a *clean* one. What stands in its place is the *unclean* case, a power cut, which will not be
  measured on a live house; the subscription is still re-asserted on a slow beat rather than
  trusted to survive, now for that stated reason.
- Restore. Deliberately out of scope; the download side is the only half that was measured. The
  restore *endpoints* are no longer unknown — they are among the 39 operations measured on the
  management route and they answer to these credentials — but no stored archive has ever been
  opened with its password or fed back to a controller, by anything in this repo or any record in
  it. The ZIP gate narrows "we stored something" to "we stored
  something that parses" — it does not reach "we stored something that restores", and nothing
  here does.
- **Whether a recreated Touch widget really does publish new ids.** Id stability across widget
  *edits* and renames is measured; a delete-and-rebuild is the opposite case and has never been
  probed, deliberately — it means destroying and rebuilding a widget on a live house. It is the
  premise under `review` → `no_longer_exported` and under this page's reading of the owner's
  "permanently unavailable" report, so it is the one inference on the diagnostics path doing real
  explanatory work. 🪤 **The 2026-11-29 file did not settle it, although it looks as though it
  should have.** 73 entities did show up carrying ids the export no longer knows — but 60 of them
  belonged to scratch widgets that were **deleted**, and a deleted widget's id disappearing is not
  evidence about what a *rebuilt* one publishes. The remaining 13 are consistent with the premise
  and were not watched happening. So the deletion half is now confirmed and the recreation half is
  exactly as inferred as it was.
- ~~**Why that installation's every published value is a type default.**~~ **Closed 2026-11-29, off
  this page and off this repo**: the controller has never received a telegram from the house, and the
  owner confirmed it is not connected to their bus at all. It was the largest unexplained thing here
  and the one most likely to be mistaken for an integration bug; it keeps its
  [§7](#7-failure-attribution) row for that reason, now carrying the answer instead of a warning.
  🪤 The lead that looked strongest was the one that misled — the controller's `uptime` happened to
  be 3.3 days against 72 h of flat history, which read as "nothing since the last boot" and was a
  coincidence of the measurement window. The defaults date from the ETS import that created the
  objects. *A correlation with `uptime` is cheap, because `uptime` correlates with everything that
  has not changed recently.*
- **A candidate on a controller.** The channel publishes; nothing in this repo installs, and
  nothing here can see whether a candidate was ever taken, by whom, or how it behaved. That is the
  gap the channel exists to close and it can only be closed by the owner, per controller. 🆕 **And
  it is now a wider gap than this bullet used to say, for a reason that is not about the channel at
  all**: whether the one installation with readings would even be *offered* a candidate is
  undetermined, because *Show beta versions* is a HACS setting and that installation runs Home
  Assistant's own `marketplace` client instead. ✅ The **schedule** left this list on
  2026-12-01 — `v0.10.0-rc.2` was published by an `event: schedule` run, ~16 h after its slot — and
  the **private mirror** (edge 1d) left it on 2026-12-02, carrying both candidates with their assets
  verified byte-identical to the public ones. The mirror is now fed by the agent rather than by the
  job, so what stays unobserved inside the run is only the job's own mirror step, which is expected
  to skip for as long as `RC_MIRROR_TOKEN` is deliberately unset.
- **Whether `rc_version.py`'s base guess is ever wrong in the way it predicts.** It takes the next
  *minor* of the highest stable tag, and its own docstring names the case that breaks: a patch
  release cut *after* candidates for the next minor already exist, where semver puts `0.10.0-rc.1`
  above `0.9.3` and the candidate channel would offer an older tree as newer. The `--base` override
  and the `RC_BASE_VERSION` repository variable exist for it; neither has been exercised, and the
  situation has not arisen.
- ~~**A removal through edge 63.**~~ **Closed 2026-12-01**: on the stable v0.10.0, after a restart,
  40 of 40 removals were permitted and the registry went 69 devices → 29 with 41 entities
  untouched. What remains on this list is narrower and deliberately so: **all three refusals** — a
  device whose function is still exported, the controller device, and an empty export — have never
  been seen in a real Home Assistant, because provoking one means risking the deletion of a live
  device and its history, so they are tested where a wrong answer is free. Also still unobserved:
  what the device page actually *shows* a user, since the evidence here is a websocket result and
  two registry counts rather than anyone watching the UI.
- 🆕 **Anything further on the write path, and the reason is new as of 2026-12-02: that controller no
  longer exports a safe write target.** Every write this page records as exercised in a real Home
  Assistant was driven at the controller's two pre-existing virtual fixtures — a dimmer and a
  thermostat, which actuate nothing — and the socket round deleted both on the owner's instruction.
  So the installation now exports **no `climate` function at all** and no non-actuating control, and
  the next round that wants to watch a write has to create a tile on the live house and tear it down
  afterwards. 🪤 That is not free: this page already records that doing so **spends that
  installation's entity registry permanently** (60 of 73 strays were ours), so the cost of the next
  write measurement is a hand-deletion round for the owner. Ask before planning one.
- 🆕 **A published energy label, from a real Energy equipment.** Edge 52b decides a sensor's unit,
  device class and state class off `attributes.unit`, and **no controller has ever been watched
  publishing that field for one of these slots**: the `Wh` it expects comes from the 2026-11-28 A/B
  on a `fct.power` object, the one live installation exported no `fct.power` function at the
  2026-12-02 read, and the two equipments the wizard created that morning were deleted by hand
  before anything read them back. So the typed path has never run against hardware; the untyped
  fallback is what every real reading has produced so far. 🪤 The two unprobed sub-cases are the
  ones that would be noticed in opposite ways: a label this firmware spells differently (a trailing
  space is handled, a different case is **not**, on purpose) shows a bare number and looks like the
  old behaviour, while a label that is right about the unit and wrong about the object's real DPT
  shows a confident number that is wrong by a thousand. What to ask for when an Energy equipment
  next exports: the datapoint's `attributes.unit` verbatim, beside the value.
- Multi-controller setups. The code supports them (`hass.data[DOMAIN]` is keyed by `entry_id`,
  pruning and filenames are per host, the service fans out), but nothing in the repo records this
  being run against two controllers at once.
- A controller actually moving its `api.base`. The code path exists and is unit-tested; it has
  never been exercised against real hardware.
- 🆕 **Why the pin stopped matching on 2026-11-22.** The *card* no longer belongs on this list —
  it was raised on a real installation and behaved as designed. What does belong here is the
  cause: the certificate on that unit is now measured durable across that whole window, so a
  controller-side change is the least likely explanation and no fingerprint of what the client
  saw that day was kept. The mismatch is real and unattributed; see the edge table above.
- Behaviour on any firmware other than 3.1.0 (`i.MX6UL LM2i`).
- Anything about `/datapoints` response time or memory at installation sizes larger than the dumps
  in hand. Collections are unpageable, so this is the scaling limit if one is ever hit.

---

## 9. Keeping this page honest

Every revision records `Diagram current as of <sha> — <date>` at the top. The next run diffs that
sha against `HEAD` and only re-revises if the components, their responsibilities, or how data moves
between them actually changed. Dependency bumps, test-only changes, copy edits and release notes
are not changes to this diagram.

Both Mermaid blocks on this page are validated by parsing them with `mermaid.parse`, not by eye.
For this revision: 2 blocks, 0 failures.

🆕 **A behaviour change can arrive with its own paperwork already done, and that is the most
convincing way for this page to go stale.** The 2026-12-04 revision found exactly that: `55fc826`
changed what an energy meter is, and `ea2fa56` followed the same morning and corrected six claims
about it across five places — the load-bearing paragraph, edge 52a, a
[§3](#3-components-and-responsibilities) row, [§4](#4-the-load-bearing-data-path) item 10 and both
of [§7](#7-failure-attribution)'s energy rows — all of them accurate. What that commit did not reach
was **both master diagrams** (the ASCII box and the Mermaid node still read "energy gets NO unit"),
the [§3](#3-components-and-responsibilities) row that promised units were "never from the
controller's own unit string", [§5](#5-per-component-in--out), and
[§8](#8-confidence) — where the new decision had no row at all, so the page typed a unit off a
field whose only evidence it never stated. 🪜 The generalisable half: **prose upkeep is not diagram
upkeep.** A reader who follows a correction through the paragraphs will believe the page is current,
and the two things most likely to be left behind are the picture (which no `grep` of the changed
claim will hit, because it is drawn in different words) and the confidence table (which records
*evidence* rather than behaviour, so a behaviour change leaves it looking untouched rather than
wrong). When a diff to this file is docs-only and follows a code commit, check those three places
first, and check the drawings in both notations.

🆕 **And the ASCII and the Mermaid are one claim in two notations, so they must be edited in the
same pass.** The 2026-12-03 revision paid for this: the commit that moved edge 1d's actor from the
publisher job to the owner's agent amended the Mermaid node, the edge row and
[§8](#8-confidence) and left the ASCII box saying nothing about an actor at all, so for one commit
the page's two drawings of the same system disagreed about who writes to a private repository.
There is no validator for this — `mermaid.parse` checks that a block parses, never that it agrees
with the picture above it — so the only guard is the habit. A change that touches a box in one
notation is not finished until the other says the same thing.

One thing this page cannot do for itself, new as of the 2026-12-01 revision: **the candidate
channel changes the repository without a commit on `main`.** A candidate's manifest bump lives on a
detached commit, so `git log <baseline>..HEAD` will never show it and a future upkeep run diffing
only `main` is right to ignore it. What *would* be a change to this page is the workflow file, the
two scripts, or the channel's own shape — not the fact that it published again last night.

And one lesson about this page's own method, which the 2026-12-02 revision paid for: **a fact about
an external channel is not a fact about an installation until somebody has looked at the
installation.** "HACS offers a pre-release only where beta versions are enabled" is true, was never
in doubt, and was load-bearing here for nine revisions as a statement about the one installation
this project has readings from — which turned out not to run HACS at all. Nothing was wrong with
the external fact; what was wrong was the silent step from *how the channel works* to *what this
user has*. The same step is available everywhere on this page, because almost every row describes
something owned by somebody else. When one of them is doing explanatory work about a specific
installation, [§8](#8-confidence) should say which installation was looked at, and when.
