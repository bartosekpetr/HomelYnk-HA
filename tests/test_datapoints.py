"""What a datapoint is, decided from its `dic:dpa.*` archetype.

Every archetype and enum below is one the controller actually published, taken
from the wiser-knx-skillset widget matrix (47 widget types built three ways
each). The point of these tests is that the decision never depends on a
datapoint's title: titles are user-defined KNX group object names, in the
installer's own language.
"""

import pytest

from custom_components.wiser_for_knx.datapoints import (
    DPA_ROLES,
    ENERGY_UNITS,
    FCT_GAUGE_ROLES,
    ROLE_ALARM,
    ROLE_BATTERY_LEVEL,
    ROLE_BATTERY_LOW,
    ROLE_BRIGHTNESS,
    ROLE_CO2,
    ROLE_DEVICE_STATUS,
    ROLE_ENERGY,
    ROLE_HEATING_DEMAND,
    ROLE_HUMIDITY,
    ROLE_HVAC_MODE,
    ROLE_ILLUMINANCE,
    ROLE_LOCK_CONTROL,
    ROLE_MEASUREMENT,
    ROLE_MOTION,
    ROLE_MOVE,
    ROLE_OPEN_CLOSE,
    ROLE_POSITION,
    ROLE_POWER,
    ROLE_SCENE,
    ROLE_SETPOINT,
    ROLE_SWITCH,
    ROLE_TEMPERATURE,
    ROLE_TILT,
    ROLE_VALUE,
    binary_state,
    datapoint_role,
    energy_unit,
    enum_member_for_bit,
    is_binary,
    temperature_in,
    temperature_out,
    to_float,
)


def _dp(dpa, dpt, **kwargs):
    """A datapoint as the API reports it: both type tags in `types`."""
    return {"types": [dpa, dpt], **kwargs}


@pytest.mark.parametrize(
    ("dpa", "dpt", "role"),
    [
        ("dic:dpa.417.70", "urn:knx:dpt.switch", ROLE_SWITCH),
        ("dic:dpa.418.63", "urn:knx:dpt.scaling", ROLE_BRIGHTNESS),
        ("dic:dpa.800.65", "urn:knx:dpt.scaling", ROLE_POSITION),
        ("dic:dpa.800.66", "urn:knx:dpt.scaling", ROLE_TILT),
        ("dic:dpa.801.61", "urn:knx:dpt.upDown", ROLE_MOVE),
        ("dic:dpa.399.56", "urn:knx:dpt.valueTemp", ROLE_TEMPERATURE),
        ("dic:dpa.392.52", "urn:knx:dpt.valueTemp", ROLE_SETPOINT),
        ("dic:dpa.399.50", "urn:knx:dpt.hvacOperationMode", ROLE_HVAC_MODE),
        ("dic:dpa.399.65", "urn:knx:dpt.scaling", ROLE_HEATING_DEMAND),
        ("dic:dpa.65533.51", "urn:knx:dpt.scaling", ROLE_BATTERY_LEVEL),
        ("dic:dpa.65533.52", "urn:knx:dpt.bool", ROLE_BATTERY_LOW),
        ("dic:dpa.65534.51", "urn:knx:dpt.airQuality", ROLE_CO2),
        ("dic:dpa.414.62", "urn:knx:dpt.valueLux", ROLE_ILLUMINANCE),
        ("dic:dpa.414.63", "urn:knx:dpt.startStop", ROLE_MOTION),
        ("dic:dpa.811.51", "urn:knx:dpt.openClose", ROLE_OPEN_CLOSE),
        ("dic:dpa.811.52", "urn:knx:dpt.doorControl", ROLE_LOCK_CONTROL),
        ("dic:dpa.812.51", "urn:knx:dpt.deviceStatus", ROLE_DEVICE_STATUS),
        ("dic:dpa.901.51", "urn:knx:dpt.power", ROLE_POWER),
        ("dic:dpa.810.51", "urn:knx:dpt.bool", ROLE_ALARM),
        ("dic:dpa.1010.54", "urn:knx:dpt.sceneControl", ROLE_SCENE),
        # se-charger / se-energy, measured 2026-11-22
        ("dic:dpa.65531.51", "urn:knx:dpt.power", ROLE_POWER),
        # The two cumulative meter readings are typed from their published unit
        # (owner's decision, 2026-12-02); "last consumed" resets per charging
        # transaction, so it stays a plain number whatever its label says.
        ("dic:dpa.65531.52", "urn:knx:dpt.energy", ROLE_ENERGY),
        ("dic:dpa.65531.54", "urn:knx:dpt.energy", ROLE_ENERGY),
        ("dic:dpa.65531.55", "urn:knx:dpt.energy", ROLE_MEASUREMENT),
        ("dic:dpa.65531.58", "urn:knx:dpt.duration", ROLE_MEASUREMENT),
    ],
)
def test_measured_archetypes_identify_the_slot(dpa, dpt, role):
    assert datapoint_role(_dp(dpa, dpt)) == role


@pytest.mark.parametrize(
    ("dpa", "dpt"),
    [
        ("dic:dpa.65531.56", "urn:knx:dpt.chargerState"),
        ("dic:dpa.65531.57", "urn:knx:dpt.chargerCommand"),
        ("dic:dpa.65531.59", "urn:knx:dpt.epoch"),
        ("dic:dpa.65531.60", "urn:knx:dpt.epoch"),
    ],
)
def test_the_charger_slots_without_a_measured_answer_stay_untyped(dpa, dpt):
    """These four are exported and deliberately carry no role.

    Their DPTs pin neither a unit nor, for the two `dpt.epoch` slots, an epoch
    base, so any role would be a guess. `None` leaves them reporting the value
    the controller published, which is the documented safe default. The writable
    command slot still reaches `select` on its enum, which `test_plan` pins.
    """
    assert datapoint_role(_dp(dpa, dpt)) is None


def test_the_role_map_still_accounts_for_every_measured_archetype():
    """The sum, not equality: 75 mapped + 5 reasoned omissions = 80 measured.

    The widget matrix measured **80** archetypes. Five of them are deliberately
    unmapped - the four pinned just above plus `.53`, whose polarity was never
    driven - so this map is expected to hold the other 75 and never to be equal
    to the measured set. The count is pinned because the matrix is regenerated
    outside this repo: when it grows, the new rows have to be read and either
    mapped or refused with a reason, and a silent drift in either direction is
    what this catches. If you are changing it, change the sum here too.
    """
    assert len(DPA_ROLES) == 75


def test_a_charger_status_bool_keeps_its_datapoint_type_answer():
    """`.53` has no archetype row, so the coarse `dpt.bool` fallback answers.

    Its polarity was never driven on a bus, and the one measured sibling is
    inverted (`dpt.deviceStatus` publishes `online` as raw 00), so this must not
    be promoted to a connectivity role on the strength of the slot's name.
    """
    assert datapoint_role(_dp("dic:dpa.65531.53", "urn:knx:dpt.bool")) == ROLE_ALARM


@pytest.mark.parametrize(
    ("published", "expected"),
    [
        # The one this firmware actually publishes: it derives the scale from the
        # group object's free-text `units` and reports the base unit either way.
        ("Wh", "Wh"),
        # Never measured from this firmware, accepted so a controller that does
        # scale its label is typed rather than silently left bare.
        ("kWh", "kWh"),
        ("MWh", "MWh"),
        (" Wh ", "Wh"),  # the label is trusted, not its surrounding whitespace
        # 🪤 Case is the whole discriminator between milli and mega, so a label
        # that differs only in case must NOT be accepted as its neighbour.
        ("mWh", None),
        ("wh", None),
        ("KWH", None),
        ("mwh", None),
        # Energy-adjacent labels that are not an energy unit we can name
        ("varh", None),
        ("kvarh", None),
        ("J", None),
        ("W", None),
        # No label at all: what `api.py` reports when `attributes.unit` is absent
        ("", None),
        ("   ", None),
        (None, None),
        (7, None),
    ],
)
def test_only_a_named_energy_unit_is_accepted(published, expected):
    """`energy_unit` answers from the controller's own label, or not at all.

    This is the one place a unit comes from the payload instead of from a role,
    so the whole safety of it is that an unrecognised label answers `None` and
    leaves the reading the bare number it already was - never a neighbouring
    unit that would be wrong by three or nine orders of magnitude.
    """
    assert energy_unit(published) == expected


def test_the_energy_unit_table_names_only_units_home_assistant_has():
    """Every value must be a real `homeassistant.const.UnitOfEnergy` member.

    The table is plain strings so this module stays free of Home Assistant
    imports, which means nothing else checks the spelling. A unit Home Assistant
    does not know is rejected at the entity, so a typo here would show up as a
    broken sensor rather than as a wrong number - still worth catching here.
    """
    assert set(ENERGY_UNITS.values()) == {"Wh", "kWh", "MWh"}
    # And the mapping is identity: this helper names a unit, it never converts.
    assert all(key == value for key, value in ENERGY_UNITS.items())


def test_the_archetype_beats_the_datapoint_type():
    """Four roles share `dpt.scaling`: brightness, position, battery, demand."""
    battery = _dp("dic:dpa.65533.51", "urn:knx:dpt.scaling", unit="%")
    position = _dp("dic:dpa.800.65", "urn:knx:dpt.scaling", unit="%")
    assert datapoint_role(battery) == ROLE_BATTERY_LEVEL
    assert datapoint_role(position) == ROLE_POSITION


def test_the_title_never_decides():
    """A group object someone called "Alarm" is still a brightness slot."""
    dp = _dp("dic:dpa.418.63", "urn:knx:dpt.scaling", title="Alarm detection")
    assert datapoint_role(dp) == ROLE_BRIGHTNESS
    assert is_binary(datapoint_role(dp), dp) is False


def test_an_unknown_archetype_falls_back_to_the_datapoint_type():
    dp = {"types": ["dic:dpa.999.99", "urn:knx:dpt.switch"]}
    assert datapoint_role(dp) == ROLE_SWITCH


def test_an_unknown_datapoint_has_no_role():
    assert (
        datapoint_role({"types": ["dic:dpa.999.99", "urn:knx:dpt.somethingNew"]})
        is None
    )
    assert datapoint_role({}) is None


# --- the gauge, the one slot typed from its function -----------------------
#
# A gauge always publishes `dic:dpa.417.65` / `urn:knx:dpt.generic` with no unit,
# whatever is wired to it, and the function carries a second `@type` composed
# from the widget's `gauge-device` setting. The URNs below are the measured ones.

_GAUGE = ("dic:dpa.417.65", "urn:knx:dpt.generic")


def _gauge_types(second=None):
    types = ["urn:knx:fct.gauge"]
    if second:
        types.append(second)
    return types


@pytest.mark.parametrize(
    ("fct", "role"),
    [
        ("urn:knx:fct.schneider.weather.humiditySensor", ROLE_HUMIDITY),
        ("urn:knx:fct.schneider.weather.CO2Sensor", ROLE_CO2),
        ("urn:knx:fct.schneider.weather.BrightnessSensor", ROLE_ILLUMINANCE),
        ("urn:knx:fct.schneider.power.powerSensor", ROLE_MEASUREMENT),
        ("urn:knx:fct.schneider.power.energyMeter", ROLE_MEASUREMENT),
        ("urn:knx:fct.schneider.weather.WindSpeedSensor", ROLE_MEASUREMENT),
        ("urn:knx:fct.schneider.power.voltageSensor", ROLE_MEASUREMENT),
        ("urn:knx:fct.schneider.power.currentSensor", ROLE_MEASUREMENT),
        ("urn:knx:fct.schneider.power.frequencySensor", ROLE_MEASUREMENT),
    ],
)
def test_a_configured_gauge_is_typed_from_its_function_urn(fct, role):
    assert datapoint_role(_dp(*_GAUGE), _gauge_types(fct)) == role


@pytest.mark.parametrize(
    "fct",
    [
        None,
        # What an unconfigured gauge publishes - and the only thing a temperature
        # gauge can publish, because `gauge-device` has no temperature option
        "urn:knx:fct.schneider.generic",
        "urn:knx:fct.schneider.device.generic",
        # Composed from an unvalidated free-text field: never a device class
        "urn:knx:fct.schneider.device.Temperature",
        "urn:knx:fct.schneider.device.Humidity",
    ],
)
def test_a_gauge_that_says_nothing_about_itself_stays_a_plain_value(fct):
    assert datapoint_role(_dp(*_GAUGE), _gauge_types(fct)) == ROLE_VALUE


def test_every_gauge_device_the_wizard_writes_is_typed_here():
    """The eight `gauge-device` values the controller-side wizard actually sets.

    `bartosekpetr/wiser-knx-wizard` creates these tiles in bulk, and since its
    SMA-350 (2026-12-01) the per-DPT settings it writes live in one measured
    table, `engine/wizard/data/gauge_settings.json`: 19 DPTs, of which eleven
    carry no `device` (they publish `fct.schneider.generic` and stay a plain
    value by design) and eight carry one of the names below. Each composes the
    function's second `@type` as `urn:knx:fct.schneider.<device>`, which is the
    key `FCT_GAUGE_ROLES` matches whole.

    Pinned here because that table is maintained outside this repo and a row
    added to it would otherwise arrive as a silently untyped sensor - no unit,
    no device class, no statistics - with nothing failing. The casing is part
    of the assertion: the firmware's enum capitalises `BrightnessSensor` and
    `WindSpeedSensor` but not `humiditySensor`, and a whole-URN key that
    disagrees on one letter matches nothing.
    """
    written_by_the_wizard = (
        "weather.humiditySensor",
        "weather.BrightnessSensor",
        "weather.WindSpeedSensor",
        "power.powerSensor",
        "power.energyMeter",
        "power.voltageSensor",
        "power.currentSensor",
        "power.frequencySensor",
    )
    for device in written_by_the_wizard:
        fct = f"urn:knx:fct.schneider.{device}"
        assert fct in FCT_GAUGE_ROLES, device
        assert datapoint_role(_dp(*_GAUGE), _gauge_types(fct)) != ROLE_VALUE, device


def test_a_gauge_url_is_matched_whole_and_never_by_prefix():
    """The two other `fct.schneider.*` functions must not reach this table."""
    for fct in (
        "urn:knx:fct.schneider.windoor.type.door",
        "urn:knx:fct.schneider.logicThermostat.type.thermostat",
        "urn:knx:fct.schneider.weather",
        "urn:knx:fct.schneider.weather.humiditySensorExtra",
    ):
        assert datapoint_role(_dp(*_GAUGE), _gauge_types(fct)) == ROLE_VALUE


def test_the_function_urn_only_ever_types_a_generic_reading():
    """Every other archetype keeps its own answer, whatever the function is."""
    hostile = _gauge_types("urn:knx:fct.schneider.weather.humiditySensor")
    temperature = _dp("dic:dpa.399.56", "urn:knx:dpt.valueTemp", unit="C")
    battery = _dp("dic:dpa.65533.51", "urn:knx:dpt.scaling", unit="%")
    assert datapoint_role(temperature, hostile) == ROLE_TEMPERATURE
    assert datapoint_role(battery, hostile) == ROLE_BATTERY_LEVEL


def test_an_untyped_gauge_reading_is_the_same_answer_as_before():
    """Omitting the function types must not change any existing answer."""
    dp = _dp(*_GAUGE)
    assert datapoint_role(dp) == ROLE_VALUE
    assert datapoint_role(dp, []) == ROLE_VALUE
    assert datapoint_role(dp, [None, 5]) == ROLE_VALUE


def test_a_typed_gauge_is_still_a_measurement_not_a_binary_sensor():
    dp = _dp(*_GAUGE, value="41.8")
    role = datapoint_role(dp, _gauge_types("urn:knx:fct.schneider.power.powerSensor"))
    assert is_binary(role, dp) is False


def test_binary_roles_and_measurements_are_told_apart():
    """The battery level and the battery alert differ by archetype, not title."""
    level = _dp("dic:dpa.65533.51", "urn:knx:dpt.scaling", unit="%", value="77")
    alert = _dp("dic:dpa.65533.52", "urn:knx:dpt.bool", value="false")
    assert is_binary(datapoint_role(level), level) is False
    assert is_binary(datapoint_role(alert), alert) is True


def test_a_unit_always_means_a_measurement():
    """A firmware that reuses an archetype must not produce a binary sensor."""
    dp = _dp("dic:dpa.810.51", "urn:knx:dpt.bool", unit="%", value="12")
    assert is_binary(datapoint_role(dp), dp) is False


def test_an_unknown_datapoint_is_binary_only_if_its_enum_says_so():
    openclose = {"types": ["dic:dpa.999.1"], "enum": ["open", "close"]}
    modes = {"types": ["dic:dpa.999.2"], "enum": ["auto", "comfort"]}
    assert is_binary(None, openclose) is True
    assert is_binary(None, modes) is False


@pytest.mark.parametrize(
    ("value", "state"),
    [
        ("on", True),
        ("off", False),
        ("online", True),
        ("offline", False),
        ("start", True),
        ("stop", False),
        ("open", True),
        ("close", False),
        ("true", True),
        ("false", False),
        ("ajar", None),
        (None, None),
    ],
)
def test_published_tokens_map_to_a_state(value, state):
    assert binary_state(value) is state


def test_values_are_parsed_not_rescaled():
    """A `dpt.scaling` raw 128 is published as 50; rescaling would give 19.6."""
    assert to_float("50") == 50.0
    assert to_float("") is None
    assert to_float(None) is None
    assert to_float("heat") is None


def test_se8000_temperatures_are_converted_back():
    """It publishes (bus - 32) x 5/9 and still labels the unit C."""
    se8000 = ["urn:knx:fct.se8000"]
    assert temperature_in(se8000, ROLE_TEMPERATURE, "0") == 32
    assert temperature_in(se8000, ROLE_TEMPERATURE, "-17.777777777778") == 0
    assert temperature_in(se8000, ROLE_TEMPERATURE, "37.777777777778") == 100
    # and a setpoint written in degrees goes out the same way round
    assert temperature_out(se8000, 32) == 0
    assert temperature_out(se8000, 100) == 37.78  # (100 - 32) x 5/9, to 2 places


def test_every_other_temperature_function_passes_through():
    for types in (["urn:knx:fct.temperatureAirFan"], ["urn:knx:fct.iTRV"], [], None):
        assert temperature_in(types, ROLE_TEMPERATURE, "21.5") == 21.5
        assert temperature_out(types, 21.5) == 21.5


@pytest.mark.parametrize(
    ("enum", "bit", "member"),
    [
        # dpt.step, measured on a live shutter 2026-11-22: increase -> raw 01
        (["increase", "decrease"], 0, "decrease"),
        (["increase", "decrease"], 1, "increase"),
        # dpt.upDown, same run: up -> raw 00, and the vendor's own up button
        # writes 0 as well
        (["down", "up"], 0, "up"),
        (["down", "up"], 1, "down"),
        # dpt.heatCool, measured 2026-11-21: published ["heat","cool"], but heat
        # is raw 01 - DPT 1.100's order, the reverse of the list
        (["heat", "cool"], 0, "cool"),
        (["heat", "cool"], 1, "heat"),
        (["start", "stop"], 0, "stop"),
        (["offline", "online"], 0, "online"),
        # nothing measured, so nothing returned - the caller must not guess
        (["schritt-auf", "schritt-ab"], 0, None),
        ([], 0, None),
    ],
)
def test_a_member_encodes_to_its_dpt_bit_not_its_list_position(enum, bit, member):
    assert enum_member_for_bit({"enum": enum}, bit) == member


def test_a_non_string_member_is_skipped_rather_than_matched():
    assert enum_member_for_bit({"enum": [0, 1]}, 0) is None
