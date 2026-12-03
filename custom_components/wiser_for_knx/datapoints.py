"""What a datapoint *is*, decided from the controller's own type tags.

A datapoint's ``meta["@type"]`` carries two tags: a `dic:dpa.<archetype>` and a
`urn:knx:dpt.<type>`. The archetype is the useful one — it identifies the Touch
widget **slot** the datapoint came from, which the API does not otherwise
expose. Measured over every app-exportable widget type (47 types, built three
ways each, in the wiser-knx-skillset `widget-api-matrix.json`), the mapping is
one-to-one in the direction that matters here:

    dic:dpa.800.65   -> shutter height position     dic:dpa.65533.51 -> battery level
    dic:dpa.800.66   -> shutter slat position       dic:dpa.65533.52 -> low battery
    dic:dpa.399.56   -> current temperature         dic:dpa.901.51   -> active power
    dic:dpa.392.52+  -> setpoint                    dic:dpa.812.51   -> device status

That is why nothing in this module looks at a datapoint's title: titles are
user-defined KNX group object names (the installer's own language), so they are
display text, never a key. The datapoint type is the fallback when an archetype
has not been measured, and a role of ``None`` is a valid answer.

One slot defeats that on purpose: a gauge's `dic:dpa.417.65` is "whatever the
installer wired here", so the archetype genuinely cannot say what the reading
is. Only there does ``datapoint_role`` look outside the datapoint, at the
owning function's own URN - see ``FCT_GAUGE_ROLES``.

Pure module: no Home Assistant imports, so it stays unit-testable.
"""

from __future__ import annotations

from typing import Any

# --- roles -----------------------------------------------------------------

ROLE_SWITCH = "switch"
ROLE_SWITCH_FEEDBACK = "switch_feedback"
ROLE_BRIGHTNESS = "brightness"
ROLE_COLOR_RGB = "color_rgb"
ROLE_COLOR_RED = "color_red"
ROLE_COLOR_GREEN = "color_green"
ROLE_COLOR_BLUE = "color_blue"
ROLE_COLOR_WHITE = "color_white"
ROLE_POSITION = "position"
ROLE_TILT = "tilt"
ROLE_MOVE = "move"
ROLE_STOP = "stop"
ROLE_MOVING = "moving"
ROLE_DIRECTION = "direction"
ROLE_TEMPERATURE = "temperature"
ROLE_TEMPERATURE_OUTDOOR = "temperature_outdoor"
ROLE_SETPOINT = "setpoint"
ROLE_SETPOINT_SHIFT = "setpoint_shift"
ROLE_HVAC_MODE = "hvac_mode"
ROLE_HEAT_COOL = "heat_cool"
ROLE_SYSTEM_MODE = "system_mode"
ROLE_FAN_PERCENT = "fan_percent"
ROLE_FAN_MODE = "fan_mode"
ROLE_FAN_SEQUENCE = "fan_sequence"
ROLE_OCCUPANCY_MODE = "occupancy_mode"
ROLE_HEATING_DEMAND = "heating_demand"
ROLE_BATTERY_LEVEL = "battery_level"
ROLE_BATTERY_LOW = "battery_low"
ROLE_HUMIDITY = "humidity"
ROLE_CO2 = "co2"
ROLE_CO = "co"
ROLE_NO2 = "no2"
ROLE_OZONE = "ozone"
ROLE_TVOC = "tvoc"
ROLE_TVOC_INDEX = "tvoc_index"
ROLE_FORMALDEHYDE = "formaldehyde"
ROLE_PM1 = "pm1"
ROLE_PM25 = "pm25"
ROLE_PM5 = "pm5"
ROLE_PM10 = "pm10"
ROLE_ILLUMINANCE = "illuminance"
ROLE_MOTION = "motion"
ROLE_OPEN_CLOSE = "open_close"
ROLE_LOCK_CONTROL = "lock_control"
ROLE_LOCK_STATE = "lock_state"
ROLE_DOOR_STATE = "door_state"
ROLE_DEVICE_STATUS = "device_status"
ROLE_WIND_SPEED = "wind_speed"
ROLE_POWER = "power"
ROLE_ALARM = "alarm"
ROLE_RAIN = "rain"
ROLE_WIND_ALARM = "wind_alarm"
ROLE_TEMP_ALARM = "temp_alarm"
ROLE_DEW_POINT_ALARM = "dew_point_alarm"
ROLE_FAILURE = "failure"
ROLE_SCENE = "scene"
ROLE_VALUE = "value"
# A number whose quantity the controller names but whose unit it does not pin
# down. Reported as a parsed number with no unit, which is what keeps a reading
# out of the wrong unit; see FCT_GAUGE_ROLES.
ROLE_MEASUREMENT = "measurement"
# A cumulative energy meter reading. Unlike every other role, its unit is taken
# from the datapoint's own published `unit` rather than from this module - see
# `energy_unit` for why that is sound here and nowhere else.
ROLE_ENERGY = "energy"
ROLE_TRIGGER = "trigger"

# Archetype -> role. Every row was measured; the comment is the Touch slot it came from.
DPA_ROLES: dict[str, str] = {
    "dic:dpa.417.69": ROLE_SWITCH,  # switch-object-status (RGB/RGBW)
    "dic:dpa.417.70": ROLE_SWITCH,  # object-status-N, switch-status, fan-manual-mode
    # The thermostat's own on/off. Kept apart from 417.70 because a thermostat
    # publishes both - 417.70 is its fan manual mode - and picking the wrong one
    # would turn the fan off when Home Assistant asked for the thermostat.
    "dic:dpa.417.72": ROLE_SWITCH_FEEDBACK,  # thermostat-switch-status, switch-feedback
    "dic:dpa.418.61": ROLE_SWITCH,  # switch-object-status-N (dimmer)
    "dic:dpa.427.71": ROLE_SWITCH,  # object-status-1 (AC/fan switch)
    "dic:dpa.418.63": ROLE_BRIGHTNESS,  # value-object-status-N (dimmer)
    "dic:dpa.423.52": ROLE_COLOR_RGB,  # rgb-status
    "dic:dpa.423.58": ROLE_COLOR_RED,  # red-value-object-status
    "dic:dpa.423.61": ROLE_COLOR_GREEN,  # green-value-object-status
    "dic:dpa.423.64": ROLE_COLOR_BLUE,  # blue-value-object-status
    "dic:dpa.424.67": ROLE_COLOR_WHITE,  # white-value-object-status
    "dic:dpa.800.65": ROLE_POSITION,  # height-position-status
    "dic:dpa.800.66": ROLE_TILT,  # slat-position-status
    "dic:dpa.801.61": ROLE_MOVE,  # movement-object
    "dic:dpa.801.62": ROLE_STOP,  # stop-object
    "dic:dpa.801.90": ROLE_MOVING,  # moving
    "dic:dpa.801.91": ROLE_DIRECTION,  # last-direction
    "dic:dpa.320.51": ROLE_TEMPERATURE,  # temperature-value (weather, multi sensor)
    "dic:dpa.399.56": ROLE_TEMPERATURE,  # temperature, indoor-temperature
    "dic:dpa.399.57": ROLE_TEMPERATURE_OUTDOOR,  # outdoor-temperature
    "dic:dpa.392.52": ROLE_SETPOINT,  # setpoint-status, scale-status, occupied heat
    "dic:dpa.392.53": ROLE_SETPOINT,  # setpoint-unoccupied-heat
    "dic:dpa.392.54": ROLE_SETPOINT,  # setpoint-standby-heat
    "dic:dpa.392.55": ROLE_SETPOINT,  # setpoint-occupied-cool
    "dic:dpa.392.56": ROLE_SETPOINT,  # setpoint-unoccupied-cool
    "dic:dpa.392.57": ROLE_SETPOINT,  # setpoint-standby-cool
    "dic:dpa.399.113": ROLE_SETPOINT_SHIFT,  # current-setpoint-shifting
    "dic:dpa.399.50": ROLE_HVAC_MODE,  # hvac-status
    "dic:dpa.399.51": ROLE_HEAT_COOL,  # system-mode
    "dic:dpa.399.53": ROLE_SYSTEM_MODE,  # system-mode-feedback (airzone)
    "dic:dpa.399.64": ROLE_HEAT_COOL,  # heating-cooling-status, rtc-status
    "dic:dpa.399.65": ROLE_HEATING_DEMAND,  # object-itrv-heating-demand-N
    "dic:dpa.399.74": ROLE_FAN_PERCENT,  # fan-speed-status
    "dic:dpa.399.75": ROLE_FAN_MODE,  # fan-mode (SE8000)
    "dic:dpa.399.77": ROLE_FAN_MODE,  # fan-mode-feedback (airzone)
    "dic:dpa.417.71": ROLE_OCCUPANCY_MODE,  # occupancy, occupancy-status
    "dic:dpa.65533.51": ROLE_BATTERY_LEVEL,  # battery-level, object-itrv-battery-N
    "dic:dpa.65533.52": ROLE_BATTERY_LOW,  # battery-alert, object-battery-low
    "dic:dpa.337.51": ROLE_HUMIDITY,  # humidity-value
    "dic:dpa.65534.51": ROLE_CO2,  # co2-value
    "dic:dpa.65534.52": ROLE_PM1,  # 1um
    "dic:dpa.65534.53": ROLE_PM25,  # 2_5um
    "dic:dpa.65534.54": ROLE_PM5,  # 5um
    "dic:dpa.65534.55": ROLE_PM10,  # 10um
    "dic:dpa.65534.56": ROLE_TVOC,  # tvoc
    "dic:dpa.65534.57": ROLE_FORMALDEHYDE,  # formaldehyde
    "dic:dpa.65534.58": ROLE_CO,  # co
    "dic:dpa.65534.59": ROLE_NO2,  # no2
    "dic:dpa.65534.60": ROLE_OZONE,  # ozone
    "dic:dpa.65534.61": ROLE_TVOC_INDEX,  # tvoc-index
    "dic:dpa.414.62": ROLE_ILLUMINANCE,  # object-illuminance
    "dic:dpa.414.63": ROLE_MOTION,  # object-detection (motion)
    "dic:dpa.811.51": ROLE_OPEN_CLOSE,  # object-detection (window/door)
    "dic:dpa.811.52": ROLE_LOCK_CONTROL,  # door-control
    "dic:dpa.811.53": ROLE_LOCK_STATE,  # lock-state
    "dic:dpa.811.54": ROLE_DOOR_STATE,  # door-state
    "dic:dpa.812.51": ROLE_DEVICE_STATUS,  # object-device-status
    "dic:dpa.900.52": ROLE_WIND_SPEED,  # wind-speed
    "dic:dpa.901.51": ROLE_POWER,  # object-power-N
    "dic:dpa.802.51": ROLE_WIND_ALARM,  # wind-threshold
    "dic:dpa.803.51": ROLE_RAIN,  # rain-sensor
    "dic:dpa.804.51": ROLE_ALARM,  # alarm-object (fire)
    "dic:dpa.805.51": ROLE_ALARM,  # alarm-object (gas)
    "dic:dpa.806.51": ROLE_ALARM,  # alarm-object (water)
    "dic:dpa.807.51": ROLE_TEMP_ALARM,  # temp-alarm-object, temperature-threshold
    "dic:dpa.808.51": ROLE_FAILURE,  # failure-status
    "dic:dpa.810.51": ROLE_ALARM,  # alarm-object (general)
    "dic:dpa.344.51": ROLE_DEW_POINT_ALARM,  # dev-point-alarm-status
    "dic:dpa.1010.54": ROLE_SCENE,  # scene
    "dic:dpa.417.65": ROLE_VALUE,  # gauge-object, info text
    # --- se-charger and se-energy, the dpa.65531.* block ------------------
    # Measured 2026-11-22 (matrix tag `wlab`): both widgets built in a scratch
    # object bank, polled on the 3rd Party API and removed, cross-checked
    # against each widget's own shipped `apit3.lua` export contract. The two
    # widgets share .51/.52/.53; `se-energy`'s battery slot reuses
    # `dpa.65533.51` above. Functions are `fct.powerCharger` and `fct.power`.
    #
    # Their DPTs - `dpt.power`, `dpt.energy`, `dpt.duration`, `dpt.epoch`,
    # `dpt.chargerState`, `dpt.chargerCommand` - are Schneider extensions, not
    # standard KNX DPTs, and none of them carries a subtype. So no unit here may
    # be derived from the *type*: Wh and kWh (and s and min) cannot be told
    # apart that way, exactly as for the untyped gauge quantities below.
    #
    # The two cumulative meter readings are the exception, and they take their
    # unit from the datapoint's own published `unit` instead - see `energy_unit`.
    "dic:dpa.65531.51": ROLE_POWER,  # object-active-power (both widgets)
    "dic:dpa.65531.52": ROLE_ENERGY,  # object-energy-consumption (both)
    "dic:dpa.65531.54": ROLE_ENERGY,  # object-energy-production
    # Not ROLE_ENERGY: "last consumed" is the energy of the *last charging
    # transaction*, which falls back to zero when the next one starts, so a
    # TOTAL_INCREASING meter is the wrong shape for it however well its unit is
    # labelled. A number with statistics is still right.
    "dic:dpa.65531.55": ROLE_MEASUREMENT,  # object-last-consumed
    "dic:dpa.65531.58": ROLE_MEASUREMENT,  # object-transaction-time
    # Five archetypes in this block are deliberately left out, because the
    # measurement does not support an answer better than the one they already
    # get. Do not add them without a new measurement:
    #   .53 object-modbus-status / object-device-status (`dpt.bool`) - a status
    #       bool whose polarity was never driven. The one measured sibling is
    #       inverted (`dpt.deviceStatus` publishes `online` as raw 00), so a
    #       CONNECTIVITY class could read "Disconnected" on a healthy charger.
    #   .56 object-status (`dpt.chargerState`) - reports a published member
    #       verbatim already; ROLE_VALUE here would wrongly open the gauge
    #       refinement path in `_in_function`.
    #   .57 object-remote-command (`dpt.chargerCommand`) - the one writable
    #       slot, and `plan.datapoint_platform` already makes it a `select`.
    #   .59/.60 object-charging-start / -stop (`dpt.epoch`) - a timestamp needs
    #       an epoch base and a unit, and the only measured value was `0` on a
    #       scratch widget, which pins neither. A wrong TIMESTAMP class makes
    #       the entity unavailable rather than merely unhelpful.
}

# Datapoint type -> role, used when the archetype is unknown (a firmware the matrix
# has not seen). Deliberately coarse: a wrong guess here must still be harmless.
DPT_ROLES: dict[str, str] = {
    "urn:knx:dpt.switch": ROLE_SWITCH,
    "urn:knx:dpt.scaling": ROLE_BRIGHTNESS,
    "urn:knx:dpt.R-G-B": ROLE_COLOR_RGB,
    "urn:knx:dpt.upDown": ROLE_MOVE,
    "urn:knx:dpt.step": ROLE_STOP,
    "urn:knx:dpt.startStop": ROLE_MOVING,
    "urn:knx:dpt.valueTemp": ROLE_TEMPERATURE,
    "urn:knx:dpt.valueTempShift": ROLE_SETPOINT_SHIFT,
    "urn:knx:dpt.hvacOperationMode": ROLE_HVAC_MODE,
    "urn:knx:dpt.heatCool": ROLE_HEAT_COOL,
    "urn:knx:dpt.se8000Mode": ROLE_SYSTEM_MODE,
    "urn:knx:dpt.airzoneMode": ROLE_SYSTEM_MODE,
    "urn:knx:dpt.se8000Fan": ROLE_FAN_MODE,
    "urn:knx:dpt.airzoneFan": ROLE_FAN_MODE,
    "urn:knx:dpt.se8000FanSequence": ROLE_FAN_SEQUENCE,
    "urn:knx:dpt.occupancyMode": ROLE_OCCUPANCY_MODE,
    "urn:knx:dpt.humidity": ROLE_HUMIDITY,
    "urn:knx:dpt.airQuality": ROLE_CO2,
    "urn:knx:dpt.airQualityDensity": ROLE_PM25,
    "urn:knx:dpt.tvocIndex": ROLE_TVOC_INDEX,
    "urn:knx:dpt.valueLux": ROLE_ILLUMINANCE,
    "urn:knx:dpt.openClose": ROLE_OPEN_CLOSE,
    "urn:knx:dpt.doorControl": ROLE_LOCK_CONTROL,
    "urn:knx:dpt.lockState": ROLE_LOCK_STATE,
    "urn:knx:dpt.doorState": ROLE_DOOR_STATE,
    "urn:knx:dpt.deviceStatus": ROLE_DEVICE_STATUS,
    "urn:knx:dpt.windSpeed": ROLE_WIND_SPEED,
    "urn:knx:dpt.power": ROLE_POWER,
    "urn:knx:dpt.bool": ROLE_ALARM,
    "urn:knx:dpt.sceneControl": ROLE_SCENE,
    "urn:knx:dpt.generic": ROLE_VALUE,
    "urn:knx:dpt.genericValue": ROLE_VALUE,
    "urn:knx:dpt.uuid": ROLE_TRIGGER,
}

# --- the gauge, the one slot a datapoint cannot describe on its own ---------

# `se-gauge` publishes a single read-only datapoint - `dic:dpa.417.65` /
# `urn:knx:dpt.generic`, no unit - whatever quantity is wired to it, because the
# archetype identifies the tile's *slot* and that slot takes an arbitrary DPT.
# From the datapoint alone the only honest answer is ROLE_VALUE: a string with no
# unit, no device class and no statistics. That is what an installer's humidity
# tile became in Home Assistant, and it is correct for a gauge that says nothing
# about itself.
#
# A *configured* gauge does say something, in the function's second `@type`.
# Measured against the 3rd Party API with scratch gauges on one object
# (wiser-knx-skillset `widget-matrix.md`, 2026-11-25/27) and again on 15 live
# tiles: the widget's `gauge-device` setting composes that type as
# `urn:knx:fct.schneider.<value>`, so a configured gauge function arrives as
#
#     ["urn:knx:fct.gauge", "urn:knx:fct.schneider.weather.humiditySensor"]
#
# and an unconfigured one as `urn:knx:fct.schneider.generic`.
#
# Three rules this table obeys, each of which something was measured to need:
#
# * **Whole-URN keys, matched exactly.** `fct.schneider.device.<name>` is
#   composed from an unvalidated free-text field, and
#   `fct.schneider.windoor.type.door` and `fct.schneider.logicThermostat.*` share
#   the prefix, so a substring match would take a device class from a user's
#   typing.
# * **`generic` stays generic.** `fct.schneider.generic` and
#   `fct.schneider.device.generic` are what an unconfigured gauge publishes - and
#   also the *only* thing a temperature gauge can publish, because 🪤 the
#   firmware's `gauge-device` enum has **no temperature option** at all (it
#   offers power/energy/voltage/current/frequency, humidity, CO, CO2, ozone,
#   battery, brightness, dimmer level, shutter position, wind speed and
#   `device.*`). So the one quantity an installer is most likely to put on a
#   gauge is the one quantity this cannot type, and that is a property of the
#   controller rather than a gap here.
# * **A unit is claimed only where every DPT the quantity can arrive in shares
#   it.** A humidity gauge is a percentage whether it is wired to DPT 9.007 or
#   5.001, so it can carry one; a power gauge is 9.024 **kW** or 14.056 **W** and
#   the API publishes no DPT subtype to tell them apart, so a unit here would be
#   wrong by a factor of 1000 on half the installations. Those get
#   ROLE_MEASUREMENT - a parsed number with long-term statistics and no unit.
#
# Per-edge confidence: the `weather.humiditySensor`, `weather.CO2Sensor` and
# `power.powerSensor` rows were read back from the API as published function
# types. The other six are the measured composition rule applied to
# `gauge-device` enum values read off the widget's own `script.js` and written to
# live tiles, so the value is measured and the composed URN is inferred - which
# is safe in this direction, because a URN that never appears simply never
# matches and the gauge stays the plain sensor it is today.
FCT_GAUGE_ROLES: dict[str, str] = {
    "urn:knx:fct.schneider.weather.humiditySensor": ROLE_HUMIDITY,  # % on any DPT
    "urn:knx:fct.schneider.weather.CO2Sensor": ROLE_CO2,  # ppm
    "urn:knx:fct.schneider.weather.BrightnessSensor": ROLE_ILLUMINANCE,  # lux
    # Named quantity, ambiguous unit: a number, never a guessed unit
    "urn:knx:fct.schneider.weather.WindSpeedSensor": ROLE_MEASUREMENT,  # m/s | km/h
    "urn:knx:fct.schneider.power.powerSensor": ROLE_MEASUREMENT,  # W | kW
    # Deliberately NOT ROLE_ENERGY, even though the `fct.power` meter slots are.
    # That role types itself from the datapoint's published `unit`, and a gauge
    # publishes `dpt.generic` with an **empty** unit however its Device setting
    # reads - so there would be nothing to type from, and the answer would be the
    # untyped number this already gives. The 2026-12-02 decision to type an energy
    # reading was asked and answered about the Energy equipment's cumulative
    # slots; typing a gauge is a separate question nobody has measured a unit for.
    "urn:knx:fct.schneider.power.energyMeter": ROLE_MEASUREMENT,  # Wh | kWh
    "urn:knx:fct.schneider.power.voltageSensor": ROLE_MEASUREMENT,  # V | mV
    "urn:knx:fct.schneider.power.currentSensor": ROLE_MEASUREMENT,  # A | mA
    "urn:knx:fct.schneider.power.frequencySensor": ROLE_MEASUREMENT,  # Hz
}

_FCT_GAUGE_ROLES = {urn.casefold(): role for urn, role in FCT_GAUGE_ROLES.items()}

# The published `unit` strings a cumulative energy reading may be labelled with,
# and the Home Assistant unit each one is. Values are plain strings on purpose:
# they are exactly `UnitOfEnergy.WATT_HOUR` and friends, and spelling them out
# keeps this module free of Home Assistant imports.
#
# Why reading the published unit is sound *here* when §"fct.power" forbids
# deriving one from the DPT: measured on 2026-11-28 by changing nothing but a
# group object's free-text `units` field, the published value moved `7000` -> `7`
# while `attributes.unit` stayed `Wh` throughout. The controller derives an
# exponent from that free text and publishes the **base** unit, so the number and
# the label always agree with each other: the same object holding raw 7 publishes
# `7000`/`Wh` when the text says `kWh` and `7`/`Wh` when it says `Wh`. The label
# is therefore sound to type from, and that reading is corroborated rather than
# only ours - the controller-side wizard's own architecture revision of
# 2026-12-03 records the same A/B as a direction asymmetry ("the `units` string is
# the scale factor, and `attributes.unit` reads the same in both directions").
#
# What still cannot be detected from here is whether the installer's free text
# matched the object's real DPT. If it did not, the value and the label are wrong
# *together* and nothing in the payload moves, so no 1000x correction may ever be
# added for it - the owner accepted exactly that risk when they asked for this
# typing (2026-12-02), on an installation whose metering group addresses are all
# stored main-type-only.
#
# 🪤 Keys are matched **case-sensitively**, and that is load-bearing: `mWh` and
# `MWh` differ by nine orders of magnitude and by one letter's case. An unknown
# label answers None, which leaves the reading the bare number with statistics
# that it was before - never a unit that might be wrong.
ENERGY_UNITS: dict[str, str] = {
    "Wh": "Wh",  # the measured one: the base unit this firmware publishes
    # Neither of these has ever been seen from this firmware, which normalises to
    # the base unit above. They are here so that a controller that does publish a
    # scaled label is typed correctly rather than silently untyped; they are not a
    # claim that it happens.
    "kWh": "kWh",
    "MWh": "MWh",
}

# Roles whose datapoint is a diagnostic, not part of the user-facing control
DIAGNOSTIC_ROLES = frozenset(
    {
        ROLE_DEVICE_STATUS,
        ROLE_BATTERY_LEVEL,
        ROLE_BATTERY_LOW,
        ROLE_FAILURE,
        ROLE_MOVING,
        ROLE_DIRECTION,
        ROLE_TRIGGER,
    }
)

# Roles that read as an on/off state rather than a measurement
BINARY_ROLES = frozenset(
    {
        ROLE_SWITCH,
        ROLE_SWITCH_FEEDBACK,
        ROLE_ALARM,
        ROLE_RAIN,
        ROLE_WIND_ALARM,
        ROLE_TEMP_ALARM,
        ROLE_DEW_POINT_ALARM,
        ROLE_FAILURE,
        ROLE_BATTERY_LOW,
        ROLE_MOTION,
        ROLE_OPEN_CLOSE,
        ROLE_DEVICE_STATUS,
        ROLE_MOVING,
    }
)

# The value tokens those roles report. `online`/`offline` is the device-status enum,
# `start`/`stop` the detection and movement enums, `open`/`close` the window contact.
#
# The two shutter diagnostics were measured from the bus inwards on 2026-11-22:
# raw 1 on a `dic:dpa.812.51` publishes `offline` and raw 0 `online`, raw 1 on a
# `dic:dpa.801.90` publishes `start` and raw 0 `stop`. So a device-status object
# reads "online" while its bit is **clear**, which is the opposite of the reading
# a KNX error object invites.
BINARY_TRUE_TOKENS = frozenset(
    {"true", "on", "open", "opened", "start", "detected", "online", "active"}
)
BINARY_FALSE_TOKENS = frozenset(
    {"false", "off", "close", "closed", "stop", "offline", "inactive"}
)

# What a one-bit enum member puts on the bus.
#
# A member encodes **by name, to its own DPT's bit** - never by its position in
# the published `enum` list. Measured with the controller's bus monitor on
# 2026-11-21 (`dpt.heatCool`, published `["heat","cool"]`: `heat` -> raw 01,
# `cool` -> raw 00, i.e. DPT 1.100's order, the reverse of the list) and again on
# 2026-11-22 on a live shutter function (`dpt.step`, published
# `["increase","decrease"]`: `increase` -> raw 01, `decrease` -> raw 00;
# `dpt.upDown`: `up` -> raw 00, `down` -> raw 01). Decoding agrees with
# encoding in both directions.
#
# This table is therefore the only safe way to ask "which member sets this bit",
# and it is why the shutter stop member could not be guessed from the enum.
ENUM_BIT_BY_TOKEN: dict[str, int] = {
    "decrease": 0,  # dpt.step
    "increase": 1,
    "up": 0,  # dpt.upDown
    "down": 1,
    "stop": 0,  # dpt.startStop
    "start": 1,
    "online": 0,  # dpt.deviceStatus
    "offline": 1,
    "cool": 0,  # dpt.heatCool
    "heat": 1,
    "off": 0,  # dpt.switch
    "on": 1,
}

# fct.se8000 publishes every dpt.valueTemp through an F->C conversion while still
# labelling the unit "C": a bus value of 32 is published as 0, 100 as 37.77. Measured
# against a control thermostat on the same group address, so it is the function's
# behaviour and there is no flag to detect it from - it has to be keyed on the type.
FCT_FAHRENHEIT_TEMPS = "urn:knx:fct.se8000"
_TEMPERATURE_ROLES = frozenset(
    {ROLE_TEMPERATURE, ROLE_TEMPERATURE_OUTDOOR, ROLE_SETPOINT}
)


def datapoint_role(
    dp: dict[str, Any], function_types: list[str] | None = None
) -> str | None:
    """Return the role of a datapoint, or None when nothing identifies it.

    The archetype decides; the datapoint type is only consulted when the
    archetype is unknown. A datapoint that carries a unit but reads as a role
    with no unit keeps its archetype answer either way - the unit is reported,
    never used to classify.

    `function_types` is the owning function's `@type` list, and it is consulted
    for exactly one thing: a gauge's generic reading, which no archetype can
    describe because the slot takes any DPT (see `FCT_GAUGE_ROLES`). Omitting it
    is safe - the answer is then the datapoint's own, which is what every caller
    got before gauges could be typed - but a caller that has the function should
    pass it, so that the plan, the entity and the diagnostics file all agree.
    """
    types = dp.get("types") or []
    for type_ in types:
        role = DPA_ROLES.get(type_)
        if role:
            return _in_function(role, function_types)
    for type_ in types:
        role = DPT_ROLES.get(type_)
        if role:
            return _in_function(role, function_types)
    return None


def _in_function(role: str, function_types: list[str] | None) -> str:
    """Type a gauge's generic reading from its function's URN, or leave it be."""
    if role != ROLE_VALUE:
        return role
    for type_ in function_types or []:
        if not isinstance(type_, str):
            continue
        refined = _FCT_GAUGE_ROLES.get(type_.casefold())
        if refined:
            return refined
    return role


def is_binary(role: str | None, dp: dict[str, Any]) -> bool:
    """Return True if the datapoint reports an on/off state.

    A datapoint with a unit is a measurement whatever its role says: the battery
    *level* and the battery *alert* share neither archetype nor unit, but a
    firmware that reuses an archetype must not turn a percentage into a
    binary_sensor.
    """
    if dp.get("unit"):
        return False
    if role in BINARY_ROLES:
        return True
    if role is not None:
        return False
    # Unknown role: fall back to the published enum, which the controller fills in
    members = {str(m).strip().casefold() for m in (dp.get("enum") or [])}
    return bool(members) and members <= (BINARY_TRUE_TOKENS | BINARY_FALSE_TOKENS)


def enum_member_for_bit(dp: dict[str, Any], bit: int) -> str | None:
    """Return the member of this datapoint's enum that puts `bit` on the bus.

    `None` when the datapoint has no enum, or when no member of it has been
    measured - a caller that cannot name the member it needs must not write a
    guess, because the controller answers 202 to anything well-formed and then
    discards what is not a member verbatim.
    """
    for member in dp.get("enum") or []:
        if not isinstance(member, str):
            continue
        if ENUM_BIT_BY_TOKEN.get(member.strip().casefold()) == bit:
            return member
    return None


def binary_state(value: Any) -> bool | None:
    """Return the on/off meaning of a datapoint value, or None if it has none."""
    token = str(value).strip().casefold() if value is not None else ""
    if token in BINARY_TRUE_TOKENS:
        return True
    if token in BINARY_FALSE_TOKENS:
        return False
    return None


def to_float(value: Any) -> float | None:
    """Return a datapoint value as a number, or None.

    Values arrive as strings (every `valueType` on this controller is `string`),
    already converted to engineering units - a `dpt.scaling` raw 128 is
    published as `50` with `unit: "%"` - so they are parsed, never rescaled.
    """
    if value is None or value == "":
        return None
    try:
        return float(str(value))
    except (TypeError, ValueError):
        return None


def energy_unit(unit: Any) -> str | None:
    """Return the Home Assistant energy unit a published `unit` names, or None.

    This is the one place a unit is taken from the controller's own label instead
    of from a role, because for an energy meter the label is the only thing that
    pins the quantity and it was measured to be correct (see `ENERGY_UNITS`).

    None is a full answer and the safe one: an unlabelled or unrecognised reading
    stays a parsed number with long-term statistics and no unit, which is what it
    was before. Nothing here guesses, and nothing here rescales.
    """
    if not isinstance(unit, str):
        return None
    return ENERGY_UNITS.get(unit.strip())


def temperature_in(
    function_types: list[str] | None, role: str | None, value: Any
) -> float | None:
    """Return a published temperature as degrees Celsius.

    Only `fct.se8000` needs anything done: it publishes `(bus - 32) x 5/9` and
    labels it `C`, so the published number is read back through the inverse. Any
    other function passes straight through.
    """
    number = to_float(value)
    if number is None:
        return None
    if role in _TEMPERATURE_ROLES and _is_fahrenheit(function_types):
        return round(number * 9 / 5 + 32, 2)
    return number


def temperature_out(function_types: list[str] | None, value: float) -> float:
    """Return a Celsius setpoint in the form `fct.se8000` expects on the wire."""
    if not _is_fahrenheit(function_types):
        return value
    return round((value - 32) * 5 / 9, 2)


def _is_fahrenheit(function_types: list[str] | None) -> bool:
    return any(FCT_FAHRENHEIT_TEMPS in t for t in (function_types or []))
