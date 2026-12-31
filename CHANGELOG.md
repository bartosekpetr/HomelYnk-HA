# Changelog

All notable changes to this project are documented in this file.

## Unreleased

### Changed

- **A switched-off 3rd Party API is now named.** Newer firmware answers 404 to every
  3rd Party API request while local access to that API is off, which setup reported as a
  generic connection error. When that 404 comes from an address whose management API
  answers with the same credentials, setup (and the running integration) now says the
  3rd Party API looks switched off and where to turn it on. A 404 from anything else
  (a wrong address) stays a plain connection error.
- **A busy controller is no longer reported as a full subscription list.** A `503` on
  `POST /subscribe` is labelled "too many subscriptions" only when the controller says so;
  any other 503 is shown as "controller busy, retrying". Both were already retried on the
  existing back-off; only the label changed.
- Unknown datapoint archetypes and function types are covered by a test that they fall
  back to plain entities (or nothing) without raising.

- **An energy meter's running total can now be used in the Energy dashboard.**
  0.10.0 reported it as a bare number on purpose, because the controller's energy
  datapoints carry no type information that pins watt-hours against
  kilowatt-hours, and a unit that is wrong by a thousand is worse than no unit.
  A measurement has since settled it the other way round: the controller treats
  the `units` text on the group object as a *scale* rather than a name — it
  converts the value to the base unit and publishes `Wh` whichever text was used
  — so the number and the published label always agree with each other, and the
  label is therefore safe to report.

  So an Energy equipment's or `se-energy` tile's consumption and production
  totals now get an energy device class, the unit the controller published and a
  *total* state class, which is what Home Assistant requires of an Energy
  dashboard source. Active power is unchanged, and so is every other reading.

  ⚠️ **What this cannot check is whether that `units` text was right.** If an
  object that really carries kilowatt-hours is labelled `Wh`, its reading is a
  thousand times out and nothing in the data changes to say so. If a meter reads
  a thousand times high or low, the text on the KNX object is the thing to
  correct; nothing here rescales a value, and no correction for this will be
  added, because there is no field to key one on. A label that cannot be
  recognised is still left as a plain number with long-term statistics.

  A charger's **"last consumed"** is deliberately left alone: it is the energy of
  the most recent charging session and falls back to zero when the next one
  starts, so recording it as a meter total would read every new session as a
  rollover and invent the whole previous total as fresh consumption. A Gauge tile
  set to *Energy meter* is also unchanged, because a gauge publishes no unit at
  all and so there is nothing to read the quantity from.

## 0.10.0 - 2026-12-01

Everything that had accumulated since 0.9.2, promoted to a stable release. The
one change worth updating for is the **Delete device** button: empty leftover
devices could not be removed from the registry at all before this, and the fix
needs a Home Assistant restart to take effect, not just an update.

This tree has been through the nightly candidate channel twice (`0.10.0-rc.1`
and `-rc.2`) and every automated gate the project has.

### Added

- **Release candidates can now be installed for testing.** Whenever the code
  changes, a pre-release `vX.Y.Z-rc.N` is published automatically, so a build can
  be tried on a controller before it becomes a release. You are never offered one
  by accident — HACS hides pre-releases unless you turn them on for this
  repository, per repository. To take one: HACS → **Wiser for KNX** → ⋮ →
  **Redownload** → enable **Show beta versions** → pick the `-rc.N` → restart
  Home Assistant. Pick a stable version in the same dialog to go back.

  A candidate has passed every automated check the project has, including one
  that refuses to publish files carrying any detail of an installation. What it
  has not had is time on real hardware, which is what trying one helps with.

- **An EV charger and an energy meter tile are recognised.** The controller's
  `se-charger` and `se-energy` widgets were added to the measured widget survey,
  and their readings are now identified by the slot they came from rather than
  falling back on the datapoint type. Active power keeps its watts; energy
  consumption, energy production, "last consumed" and the charging transaction
  time become proper numbers with long-term statistics instead of plain text, so
  they can be graphed and used in the energy dashboard's own cards.

  They are deliberately reported **without a unit**. The controller derives the
  scale from a free-text field on the KNX group object and publishes the base
  unit — an object labelled `kWh` has its value multiplied by a thousand and is
  still published as `Wh` — and nothing in the API changes when that text does.
  Reporting watt-hours as kilowatt-hours, or guessing between the two, would be
  worse than reporting a bare number, so the number is what you get.

  The charger's remote command was already a dropdown and still is. Its status
  flag, its state and the two charging timestamps are left exactly as they were:
  each would need a measurement nobody has taken — the flag's polarity, or the
  epoch the timestamps count from — and a wrong guess would show a healthy
  charger as disconnected, or an entity with no value at all.

- **A leftover device can now be deleted.** Deleting a widget, or recreating one
  instead of editing it, leaves its device behind in Home Assistant for good —
  nothing here removes a device or an entity on its own, because a channel
  missing from a poll is a failed read and not a deletion. Deleting the stale
  entities never removed their device either, so empty devices accumulated with
  no way out of the registry. The device page now offers **Delete device** for
  exactly those: a device whose function the controller has stopped publishing.
  A device that is live refuses, the controller device refuses, and while the
  controller is unreachable or has not been read yet nothing is offered at all
  rather than everything. Nothing is ever deleted automatically; the button is
  yours to press.

### Fixed

- **A failed backup no longer puts the controller's address in its error
  message.** The underlying network error's text names the host it was talking
  to, and that message is reported on the *Last backup* sensor and included in
  the diagnostics download — both of which redact the controller's address
  everywhere else. A failed backup now names the endpoint it was asking for and
  the kind of failure, which is what diagnosing one actually needs.

- **An oversized push callback is now refused while it is being read.** The
  callback body is size-limited before its signature can be checked, but the
  limit was applied to the declared length and then to what had arrived. A
  request sent in chunks declares no length, so the read is now capped as it
  goes rather than measured afterwards. Nothing legitimate comes close to the
  limit; this closes the gap for a request that is not legitimate.

### Documentation

- **The certificate section now says what the controller's certificate actually
  is.** Two things were measured on a real unit. Installing the controller's
  certificate as a trusted authority **cannot** work: the firmware generates it
  without a `subjectAltName` and names it `Wiser for KNX`, with spaces, so no IP
  address and no host name can ever match it — trusting it just changes the error.
  Confirming the fingerprint once is the only route, and the README says so
  instead of leaving it to be discovered. And the controller *keeps* its
  certificate — fixed file, regenerated only if that file is missing or empty,
  preserved across a firmware upgrade — so a **"Controller certificate changed"**
  card is no longer described as routine. The advice is now to compare the new
  fingerprint against the controller before submitting the card, because on this
  hardware something had to have replaced the certificate for the card to appear.

- **Troubleshooting: every reading is 0 and nothing ever changes.** Measured on
  a real unit: a controller with no working path to the KNX bus answers every
  read with the value its group objects were created with, for ever, while the
  poll succeeds and the log stays clean. Commands still leave for the bus, so a
  light switches on and then reverts on the next poll. The README now says how
  to tell that apart from an integration fault, what to check on the controller,
  and why the controller's own *KNX connected* indication must not be trusted —
  it reports connected whenever the unit is in IP-routing mode, with or without
  anything on the other end, which is why it is not published as a sensor.

## 0.9.2 - 2026-11-29

A push fix, and the only one that matters: without it the channel breaks itself
after about half a day and stays broken. Everything here was measured against a
live controller rather than inferred from the protocol description.

### Fixed

- **Push subscriptions were never cleaned up, and piled up on the controller.**
  Two separate defects, both found by running the real requests against a live
  controller for the first time on 2026-11-28, and both invisible to the test
  suite because its fixtures had been written from the protocol description
  rather than from a recorded response.
  - A successful `POST /subscribe` does **not** answer with the subscription
    object the specification describes: this firmware returns a list of
    *datapoint* rows, and the subscription id appears only inside
    `relationships.datapointSubscription.links.related`. The integration was
    taking `data[0].id`, which is the first **datapoint's** id — a
    plausible-looking UUID that no `DELETE /subscriptions/{id}` can ever match.
    Deleting it answered 404, which counts as success, so unload and every
    re-assert silently left the real record behind.
  - Orphan reconciliation, the second line of defence, could not catch them
    either: it read the callback url from a listed record's `meta.url`, while
    this firmware reports it in `attributes.url`. Every record therefore looked
    unidentifiable and was left alone by design.

  Together these left **25 live subscriptions** against one installation, each
  covering every exported datapoint and each with its own signing secret — so
  the controller delivered every change 25 times, and 24 of those copies could
  never verify against the one secret Home Assistant still held. Both shapes are
  now read from the measured response, with the specification's shape kept as a
  fallback, and the fix was confirmed end to end against the controller:
  subscribe, find the record by its callback path, delete it, 204. Existing
  strays are cleaned up automatically on the next re-assert.

- **A failed push subscription now names the HTTP status, not just the error
  class.** The first time push ran on a real installation it failed and the
  sensor's `reason` read `WiserKnxServerError` — which says the controller
  answered 5xx without saying which, and 500, 503 and 504 point at different
  halves of it. The status is now included where the controller gave one:
  `WiserKnxServerError (HTTP 500)`. The error's message is still left out
  deliberately, because it names the controller's address and the diagnostics
  download redacts that everywhere else.

- **A failed push subscription now quotes the controller's own explanation.**
  The 503 that kept push down on a real installation carried a complete
  diagnosis in its body — *"There is too many subscriptions. Free some to
  unblock"* — and the integration was discarding it, reporting a bare error
  class for a fault the controller had already named in plain words. A refusal
  body is now parsed and its one-line reason appended, so the Push sensor reads
  `WiserKnxServerError (HTTP 503): There is too many subscriptions. Free some
  to unblock`. An explanation that quotes a url, an `@` or an IP address is
  dropped rather than shortened, because that text reaches an entity attribute
  and the diagnostics download, which redact the controller's address
  everywhere else. A body that is missing or unreadable simply leaves the
  status reported on its own.

  This was the cause of that installation's failure: the two cleanup defects
  above leaked one subscription per re-assert until the controller hit a
  ceiling on how many it will hold, after which it refused every new one.
  Fixing the cleanup is what prevents it; this change is what would have made
  it legible in minutes rather than days.

## 0.9.1 - 2026-11-28

Two changes on top of 0.9.0, both answering reports from an installation running
it. Neither touches the push channel's behaviour or any entity id.

### Added

- **A Gauge tile that says what it measures is now read as that.** A gauge
  publishes one anonymous datapoint — the same archetype, no unit — whatever is
  wired to it, so until now every gauge became a plain sensor showing the
  published string: no unit, no device class, no graph and no long-term
  statistics. A gauge whose **Device** setting names the quantity publishes that
  on its function, and that is now used: humidity becomes a humidity sensor in
  `%`, CO2 a CO2 sensor in ppm, brightness an illuminance sensor in lux.

  Power, energy, voltage, current, frequency and wind speed name a quantity
  whose **unit the API does not state** — a power gauge is kilowatts or watts
  and nothing published says which — so those become a parsed number with
  long-term statistics and no unit at all, instead of a unit that would be wrong
  by a factor of 1000 on half the installations.

  ⚠️ **Temperature is not among them, and cannot be.** The controller's own
  Device list has no temperature entry, so a temperature gauge publishes exactly
  what an unconfigured one publishes and stays a plain sensor. For °C with a
  graph, read that sensor over KNX directly with Home Assistant's own KNX
  integration alongside this one. Nothing is guessed here from a widget's
  *name*: the Device setting's "Other device" option composes a function type
  from free text the controller does not validate, and that text never picks a
  device class.

  An affected entity keeps its entity id and its history — only its unit,
  device class and statistics change.

### Fixed

- **The Push sensor no longer reports `unavailable`, which is a state Home
  Assistant renders itself.** When push could not be registered the sensor
  reported the literal string `unavailable` — the same thing Home Assistant
  writes for an entity it is not being given a state for at all. The two are
  indistinguishable in the UI and in a screenshot, and they call for opposite
  responses: one means "read the `reason` attribute", the other means "something
  is broken in the integration". The attributes could not settle it either,
  because Home Assistant keeps `extra_state_attributes` only while an entity is
  available, so `reason` — the one thing worth reading — is exactly what a
  reader could not be sure was there. That status is now **`failed`**. If your
  Push sensor reads `unavailable`, you are on 0.9.0 or older.

  This changes a published state value. An automation or template that tests
  for `unavailable` on this sensor should test for `failed` instead; nothing
  else in the integration is affected, and the push channel's behaviour is
  unchanged.

## 0.9.0 - 2026-11-27

The first stable release with the push channel and the diagnostics download.
Coming from 0.8.0, this brings everything in the two pre-release sections below —
push, the diagnostics file and the dimmer fix — plus the addition below.

Push is on by default and can be turned off under **Configure**. Its Home
Assistant half has still never been exercised by any test, because the suite
mocks Home Assistant; what is verified is the decisions it takes and the
signature it checks. Every failure path in it lands on the polling behaviour of
0.8.0 exactly, which is also where turning it off puts you.

- **The diagnostics file now names the entities the controller has stopped
  exporting.** Deleting a widget, or recreating one instead of editing it, makes
  the controller publish new channel ids — so the entities built from the old
  ones are left behind, permanently unavailable, under the names they had at the
  time, often right next to the working duplicates that replaced them. Nothing
  here ever deletes an entity because a read failed, which is deliberate, and
  this is the cost of it. `review` → `no_longer_exported` now lists each one with
  the id it is still looking for, so a stale entity can be told from a channel
  that will come back. They are safe to delete by hand; the README says where.
- **Security: upgrade if you are still on 0.7.x or earlier.** Those versions
  trusted the API base path returned by the controller's own discovery response
  and used it unchecked when building authenticated requests, so a tampered or
  spoofed response could have sent the controller credentials to another host.
  The path is validated as of 0.8.0. Upgrading is all that is required — a value
  stored before the fix is re-validated when the integration loads, so there is
  nothing to clear by hand.

## 0.9.0-beta.1 - 2026-11-26

A pre-release carrying the push channel and the diagnostics download. It is only
offered by HACS if you have turned on beta versions for this repository.

Both of the features below are new code paths that have never run inside a real
Home Assistant — the test suite mocks Home Assistant, so what is verified is the
decisions they take, not the wiring. Push can be turned off under **Configure**
if it misbehaves, and every failure path in it falls back to the polling
behaviour of 0.8.0.

- **Download diagnostics now works for a Wiser for KNX entry.** The ⋮ menu on the
  integration page produces a file listing every exported function and channel
  with the decision the integration took about it — its category, whether the
  composite entity was viable, each channel's type archetype, role and value —
  next to the entity id, name and state each one became. It carries no password,
  user name, controller address, MAC, serial or push callback path. This is what
  to attach to an issue about an entity that looks wrong; see the README.
- **The controller pushes changes now, and the poll stays on as the backstop.** The
  integration subscribes every exported datapoint to the controller's HTTP callback
  channel, so a change on the bus reaches Home Assistant in well under a second
  instead of waiting for the next poll. It is on by default and can be turned off
  under **Configure**. Each frame's `X-Callback-Signature` is verified before it
  touches any entity state, and the signing key is random per configuration entry
  and never logged.
  Polling does **not** go away: it slows to five minutes once a callback has
  actually arrived, and returns to the configured interval the moment a poll finds
  a change no callback reported. The controller's delivery can stop without saying
  so — the subscription stays listed and every endpoint keeps answering — so that
  slow poll is the only thing able to notice. A **Push** sensor on the controller
  device shows whether it is live, and every failure path lands back on plain
  polling rather than on stale state.

## 0.8.1-beta.1 - 2026-11-25

A pre-release carrying one fix. It is only offered by HACS if you have turned on
beta versions for this repository.

- **The lowest brightness on the slider no longer switches a dimmer off.** Home
  Assistant's minimum brightness is 1 of 255, which is 0.4 % and was being
  truncated to 0 % — and 0 % is off, so asking a dimmer for its faintest setting
  turned the light out instead. Any non-zero brightness now reaches the
  controller as at least 1 %.

## 0.8.0 - 2026-11-22

Everything the controller exports now becomes an entity. Built on measured
per-widget evidence — 47 widget types, each built three ways and read back over
the local API — recorded in a private research repository, so the findings this
project relies on are written up in `docs/controller-api.md` instead of linked.

- **Covers, thermostats, locks, binary sensors and readings are back, and there is more of them.**
  Shutters and blinds become `cover` entities with position and slat tilt; thermostats become
  `climate` with a setpoint, heating/cooling, the KNX operation mode as a preset and a fan mode
  where one exists; smart locks become `lock`; alarms, window and door contacts and motion
  detectors become `binary_sensor` with a matching device class; temperatures, humidity, CO2 and
  the other air-quality readings, illuminance, wind speed, a socket's active power and battery
  levels become `sensor`. Lights gained RGB and RGBW colour.
- **Nothing the controller publishes stays invisible.** Each device's remaining channels — its
  battery level and low-battery alert, its online/offline device status, a valve drive's heating
  demand, a shutter's "is moving" and last direction — become their own entities, and any other
  writable channel becomes a `select` (when the controller publishes a list of accepted values) or
  a `number`. KNX scenes become one button per scene number.
- **New devices appear without restarting Home Assistant.** The controller publishes a device a
  few seconds — and during heavy reconfiguration, minutes — before its channels, so entities are
  now added as soon as they show up instead of only when the integration starts.
- **Which channel is which is no longer guessed from its name.** Every datapoint carries a type
  archetype that identifies the Touch widget slot it came from, which is the only way to tell a
  shutter's height from its slats, a battery level from its low-battery alert, or a thermostat's
  on/off from its fan manual mode — each pair looks identical otherwise, and the names are
  whatever the installer typed. Among other things this means turning a thermostat off no longer
  risks stopping its fan instead.
- **The integration no longer deletes entities on startup.** Versions 0.5.0 to 0.7.x removed
  covers, thermostats, binary sensors and function sensors from the entity registry on every
  setup; those platforms exist again, so the sweep is gone. Upgrading restores your previous
  lights and switches unchanged. Sensors from before 0.5.0 are *not* re-adopted — they are keyed
  per channel now — so delete any that stay unavailable.
- **More of the controller itself is visible**: CPU load over 5 and 15 minutes (disabled by
  default), and how many functions and datapoints the controller is currently exporting — the
  only in-band signal that a widget stopped being exported.
- An SE 8000 thermostat's temperatures are corrected: that function type reports every temperature
  through a Fahrenheit-to-Celsius conversion while still labelling it Celsius.
- **Covers have a stop button**, and which value stops a shutter was measured rather than
  inferred: the controller publishes a shutter's stop object with the values `increase` and
  `decrease`, and `decrease` is the one that puts a 0 on the group object — the same value the
  controller's own Touch shutter widgets send from their stop button. The stop object is no longer
  a separate entity sitting next to the cover. What is still unverified is the *actuator*: an
  actuator wired to stop on 1 would move instead, and the README asks for a report. A stop object
  whose value list this project has never measured gets no stop button rather than a guess.
- Two more corrections that came out of the same session on a real controller: a shutter widget's
  *invert height* setting cannot change which way Home Assistant reads a position (it exports no
  channel at all, and the controller's own front end ignores it), and a device-status channel
  reports `online` for a clear bit, which is the opposite of what a KNX error object invites you
  to assume — the integration already had it that way, and it is now measured.
- The README now explains two things that were previously undiagnosable from Home Assistant: what
  to do when the integration asks you to confirm a changed controller certificate (submit the
  *Controller certificate changed* card — deleting and re-adding the entry also works but gives
  you a fresh set of entities and loses their history), and what it means when a newly configured
  Touch widget never appears (the controller's export daemon can stop regenerating the export
  while the API keeps answering normally; the two export-count sensors are the only in-band
  signal).

Also in this release, from the earlier round of measurements on a real controller (the findings that matter here are summarised in [docs/controller-api.md](docs/controller-api.md)):

- A read of the controller's datapoint or function list is now retried up to three times with a growing delay when the controller answers an HTTP 5xx. The controller does this now and then while it recomputes which group objects to export, and a single unretried failure made every entity unavailable (or, at startup, looked like an empty installation). A failed poll is still never treated as "the installation is empty" and never removes entities.
- After about 30 seconds of the controller refusing to list its datapoints, the log explains the one known permanent cause: a Wiser Touch *Danfoss thermostat* (floor heating) widget whose *device status* object is configured makes that endpoint fail for as long as the widget exists. Nothing looks wrong in Home Assistant in that case, so it was previously undiagnosable.
- Values written to a datapoint that publishes a list of accepted values now use that list's own spelling (`on` is sent as `On` where that is what the controller published). The controller accepts any well-formed write with HTTP 202 and then silently discards a value it does not recognise, so these writes were being dropped without any error. A value that matches nothing is now logged instead of disappearing.
- A light or switch whose function has no datapoints yet is reported as unavailable instead of reading "off" and ignoring commands. The controller publishes a function up to a few minutes before its datapoints after a configuration change, so this is a normal, temporary state that recovers on a later poll.
- A light or switch no longer picks a measurement as its control datapoint. A socket's active power (`W`) or a dimmer's brightness (`%`) could be chosen instead of the switch, depending on the order the controller listed them, which made the entity read a wattage as its on/off state. The datapoint type now decides before the user-defined group object name in all cases.
- The README has a troubleshooting section for missing devices, entities that all become unavailable at once, and commands that appear to do nothing.
- A downloaded backup is now parsed as a ZIP archive before it is stored. The controller answers a backup request with the archive itself — no JSON, no status field — so an error page or an error document returned with HTTP 200 used to be saved as a `.zip` that could not be opened, and it counted as a successful backup. Such a response is now reported as a failure on the *Last backup* sensor and the previously stored backups are left untouched. The number of entries in the archive is written to the debug log; the file size is deliberately not checked, because the project backup keeps growing as the controller's trend data grows.
- Stored backup files are created with file mode `0600` (readable by Home Assistant only) instead of at the system default. They contain the whole controller configuration.
- A backup download that times out is now reported as a connection failure instead of raising an unhandled timeout.
- **Security:** the API base path from the controller's discovery response is now
  validated before it is used to build authenticated request URLs. Versions
  0.1.0 through 0.7.0-beta.2 used it unchecked.

## 0.7.0-beta.2 - 2026-11-05

- Optimistic datapoint state now uses the same value format as the request sent to the controller (`on`/`off` for booleans). No current control writes a boolean, so this does not change behaviour today; it keeps the local state and the write from diverging.
- The options flow now has a *Port* field, prefilled from the stored port and validated to 1–65535. Opening and saving options without changes leaves the entry as it was. Switching *Use plain HTTP* moves a port that was at the old default (443 or 80) to the new one (80 or 443); any other port is kept as entered. The options flow still makes no connection to the controller.
- `manifest.json` declares the integration category `hubs_protocols.building_automation`.
- The README install section covers the Home Assistant Marketplace (2026.11 and newer) and HACS (earlier versions), with an *Open in Marketplace* badge.
- The validation workflow also runs nightly and can be started manually.

## 0.7.0-beta.1 - 2026-11-05

- TLS certificate verification is now enabled by default for new configuration entries. Controllers with a self-signed certificate are supported by confirming the certificate's SHA-256 fingerprint during setup. Existing entries keep their current setting; a repair notice explains how to switch verification on. Verification can be turned off per entry under Configure.
- New configuration entries now connect over HTTPS by default, including entries added through discovery. Plain HTTP is still available through *Use plain HTTP instead of HTTPS (insecure)* during setup and under Configure; while it is on, the controller username and password and the backup password are sent unencrypted, and Home Assistant shows a repair notice. Existing entries keep their current setting.
- The controller is now polled for datapoints only. Locations and functions (names, rooms, which datapoint belongs to which function) are fetched once at setup and refreshed hourly, which cuts requests to the controller from three per poll to one. Names, rooms and function-to-datapoint mapping changed on the controller can take up to an hour to show up; the new *Rescan devices* button on the controller device refreshes them immediately, and a datapoint that refers to an unknown function triggers a refresh by itself. If refreshing keeps failing, the last known layout is used for up to three hours and then the integration reports the controller as unavailable. Entities for newly added functions still require reloading the integration, as before.
