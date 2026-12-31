"""Which entities a function becomes.

The functions below are the shapes the controller published in the widget
matrix: a socket with active power, a dimmer, a fully configured vertical
shutter, a thermostat, a motion sensor, a smart lock, a scene and the two
degenerate cases that must not become composites (`fct.temperatureAir` with
nothing but a reading, `fct.iTRV` with nothing but a heating demand).
"""

from custom_components.wiser_for_knx.plan import (
    PLATFORM_BINARY_SENSOR,
    PLATFORM_BUTTON,
    PLATFORM_CLIMATE,
    PLATFORM_COVER,
    PLATFORM_LIGHT,
    PLATFORM_LOCK,
    PLATFORM_NUMBER,
    PLATFORM_SELECT,
    PLATFORM_SENSOR,
    PLATFORM_SWITCH,
    plan_entities,
)


def _dp(dp_id, dpa, dpt, writable=False, **kwargs):
    return {
        "id": dp_id,
        "title": dp_id,
        "types": [dpa, dpt],
        "writable": writable,
        "unit": kwargs.pop("unit", ""),
        "value": kwargs.pop("value", None),
        **kwargs,
    }


def _func(func_id, types, *datapoints):
    return {
        func_id: {
            "id": func_id,
            "title": func_id,
            "types": types,
            "datapoints": {dp["id"]: dp for dp in datapoints},
        }
    }


def _keys(plan, platform):
    return sorted(spec["key"] for spec in plan.get(platform, []))


def test_a_socket_is_a_switch_and_its_power_is_a_sensor():
    plan = plan_entities(
        _func(
            "f1",
            ["urn:knx:fct.switchingSocket"],
            _dp("sw", "dic:dpa.417.70", "urn:knx:dpt.switch", True, value="on"),
            _dp("pw", "dic:dpa.901.51", "urn:knx:dpt.power", unit="W", value="41.5"),
        )
    )
    assert _keys(plan, PLATFORM_SWITCH) == ["f1"]
    assert _keys(plan, PLATFORM_SENSOR) == ["pw"]


def test_a_dimmer_consumes_both_of_its_datapoints():
    plan = plan_entities(
        _func(
            "f1",
            ["urn:knx:fct.dimming"],
            _dp("sw", "dic:dpa.418.61", "urn:knx:dpt.switch", True, value="on"),
            _dp(
                "br",
                "dic:dpa.418.63",
                "urn:knx:dpt.scaling",
                True,
                unit="%",
                value="50",
            ),
        )
    )
    assert _keys(plan, PLATFORM_LIGHT) == ["f1"]
    assert plan.get(PLATFORM_SENSOR) is None
    assert plan.get(PLATFORM_NUMBER) is None


def test_a_full_shutter_keeps_its_extra_slots_as_their_own_entities():
    """7 datapoints, which is what a full `se-shutter-vertical` really exports.

    Measured live on 2026-11-22: the two control slots collapse into their
    status datapoints, so the cover takes position, slats, movement and stop,
    and what is left is the three diagnostics. `height-invert` exports nothing
    at all.
    """
    plan = plan_entities(
        _func(
            "f1",
            ["urn:knx:fct.blindsVertical"],
            _dp(
                "pos",
                "dic:dpa.800.65",
                "urn:knx:dpt.scaling",
                True,
                unit="%",
                value="0",
            ),
            _dp(
                "slat",
                "dic:dpa.800.66",
                "urn:knx:dpt.scaling",
                True,
                unit="%",
                value="0",
            ),
            _dp(
                "move",
                "dic:dpa.801.61",
                "urn:knx:dpt.upDown",
                True,
                enum=["down", "up"],
            ),
            _dp(
                "stop",
                "dic:dpa.801.62",
                "urn:knx:dpt.step",
                True,
                enum=["increase", "decrease"],
            ),
            _dp(
                "moving",
                "dic:dpa.801.90",
                "urn:knx:dpt.startStop",
                enum=["start", "stop"],
            ),
            _dp("dir", "dic:dpa.801.91", "urn:knx:dpt.upDown", enum=["down", "up"]),
            _dp(
                "status",
                "dic:dpa.812.51",
                "urn:knx:dpt.deviceStatus",
                enum=["offline", "online"],
            ),
        )
    )
    assert _keys(plan, PLATFORM_COVER) == ["f1"]
    # The stop object is the cover's STOP now that its bus value is measured,
    # so it is no longer offered as a select of increase/decrease.
    assert plan.get(PLATFORM_SELECT) is None
    assert _keys(plan, PLATFORM_BINARY_SENSOR) == ["moving", "status"]
    # "last direction" is down/up, which is not an on/off state - it is an enum
    assert _keys(plan, PLATFORM_SENSOR) == ["dir"]


def test_a_thermostat_is_a_climate_entity_with_its_batteries_alongside():
    plan = plan_entities(
        _func(
            "f1",
            ["urn:knx:fct.temperatureAirFan"],
            _dp(
                "temp",
                "dic:dpa.399.56",
                "urn:knx:dpt.valueTemp",
                unit="C",
                value="21.5",
            ),
            _dp(
                "set",
                "dic:dpa.392.52",
                "urn:knx:dpt.valueTemp",
                True,
                unit="C",
                value="22",
            ),
            _dp(
                "hvac",
                "dic:dpa.399.50",
                "urn:knx:dpt.hvacOperationMode",
                True,
                enum=["auto", "comfort", "standby", "economy", "buildingProtection"],
            ),
            _dp(
                "hc",
                "dic:dpa.399.64",
                "urn:knx:dpt.heatCool",
                True,
                enum=["heat", "cool"],
            ),
            _dp(
                "onoff",
                "dic:dpa.417.72",
                "urn:knx:dpt.switch",
                True,
                enum=["on", "off"],
            ),
            _dp("fan", "dic:dpa.399.74", "urn:knx:dpt.scaling", True, value="0"),
            _dp(
                "batt", "dic:dpa.65533.51", "urn:knx:dpt.scaling", unit="%", value="90"
            ),
            _dp(
                "demand", "dic:dpa.399.65", "urn:knx:dpt.scaling", unit="%", value="30"
            ),
            _dp("dew", "dic:dpa.344.51", "urn:knx:dpt.bool", value="false"),
        )
    )
    assert _keys(plan, PLATFORM_CLIMATE) == ["f1"]
    # the fan percentage is writable but not a fan *mode*, so it is a number
    assert _keys(plan, PLATFORM_NUMBER) == ["fan"]
    assert _keys(plan, PLATFORM_SENSOR) == ["batt", "demand"]
    assert _keys(plan, PLATFORM_BINARY_SENSOR) == ["dew"]


def test_a_bare_temperature_reading_is_not_a_thermostat():
    """`se-danfoss-thermostat` publishes `fct.temperatureAir` with one reading."""
    plan = plan_entities(
        _func(
            "f1",
            ["urn:knx:fct.temperatureAir"],
            _dp(
                "temp", "dic:dpa.399.56", "urn:knx:dpt.valueTemp", unit="C", value="21"
            ),
        )
    )
    assert plan.get(PLATFORM_CLIMATE) is None
    assert _keys(plan, PLATFORM_SENSOR) == ["temp"]


def test_a_valve_drive_demand_is_not_a_thermostat():
    plan = plan_entities(
        _func(
            "f1",
            ["urn:knx:fct.iTRV"],
            _dp(
                "demand", "dic:dpa.399.65", "urn:knx:dpt.scaling", unit="%", value="30"
            ),
        )
    )
    assert plan.get(PLATFORM_CLIMATE) is None
    assert _keys(plan, PLATFORM_SENSOR) == ["demand"]


def test_a_function_without_datapoints_yet_produces_nothing():
    """Measured: a function is published 2-13 s before its datapoints."""
    plan = plan_entities(_func("f1", ["urn:knx:fct.switchingLight"]))
    assert plan == {}


def test_an_alarm_and_a_motion_sensor_become_binary_sensors():
    plan = plan_entities(
        {
            **_func(
                "f1",
                ["urn:knx:fct.alarmWater"],
                _dp(
                    "alarm",
                    "dic:dpa.806.51",
                    "urn:knx:dpt.bool",
                    enum=["true", "false"],
                ),
                _dp(
                    "batt",
                    "dic:dpa.65533.51",
                    "urn:knx:dpt.scaling",
                    unit="%",
                    value="80",
                ),
            ),
            **_func(
                "f2",
                ["urn:knx:fct.movementDetector"],
                _dp(
                    "det",
                    "dic:dpa.414.63",
                    "urn:knx:dpt.startStop",
                    enum=["start", "stop"],
                ),
                _dp("lux", "dic:dpa.414.62", "urn:knx:dpt.valueLux", value="2200"),
            ),
        }
    )
    assert _keys(plan, PLATFORM_BINARY_SENSOR) == ["alarm", "det"]
    assert _keys(plan, PLATFORM_SENSOR) == ["batt", "lux"]


def test_a_smart_lock_is_a_lock_and_the_door_state_is_a_sensor():
    plan = plan_entities(
        _func(
            "f1",
            ["urn:knx:fct.smartLock"],
            _dp(
                "ctl",
                "dic:dpa.811.52",
                "urn:knx:dpt.doorControl",
                True,
                enum=["lock", "unlock"],
            ),
            _dp(
                "state",
                "dic:dpa.811.53",
                "urn:knx:dpt.lockState",
                enum=["ajar", "locked", "unlocked"],
                value="locked",
            ),
            _dp(
                "door",
                "dic:dpa.811.54",
                "urn:knx:dpt.doorState",
                enum=["open", "closed", "jammed", "forced", "unspecified"],
                value="closed",
            ),
        )
    )
    assert _keys(plan, PLATFORM_LOCK) == ["f1"]
    assert _keys(plan, PLATFORM_SENSOR) == ["door"]


def test_a_scene_becomes_one_button_per_published_number():
    plan = plan_entities(
        _func(
            "f1",
            ["urn:knx:fct.scene"],
            _dp(
                "sc",
                "dic:dpa.1010.54",
                "urn:knx:dpt.sceneControl",
                True,
                enum=["1", "2"],
            ),
        )
    )
    assert _keys(plan, PLATFORM_BUTTON) == ["sc_1", "sc_2"]
    assert [spec["value"] for spec in plan[PLATFORM_BUTTON]] == ["1", "2"]


def test_the_automation_trigger_virtuals_are_skipped():
    """Every subscription carries these two; they are not devices."""
    plan = plan_entities(
        _func(
            "f1",
            ["urn:knx:fct.alarmAutomation"],
            _dp("t1", "dic:dpa.999.99", "urn:knx:dpt.uuid", value="0000"),
        )
    )
    assert plan == {}


def test_a_lone_status_datapoint_still_becomes_a_sensor():
    """A function the classifier calls a switch but that cannot be written."""
    plan = plan_entities(
        _func(
            "f1",
            ["urn:knx:fct.switching"],
            _dp("sw", "dic:dpa.417.70", "urn:knx:dpt.switch", False, value="on"),
        )
    )
    assert plan.get(PLATFORM_SWITCH) is None
    assert _keys(plan, PLATFORM_BINARY_SENSOR) == ["sw"]


# --- the gauge --------------------------------------------------------------
#
# A gauge publishes one read-only `dic:dpa.417.65` datapoint whatever is wired
# to it, and says what it measures - when it has been configured to - in a
# second function `@type` composed from its `gauge-device` setting. The whole
# decision is in `datapoints.FCT_GAUGE_ROLES`; what matters here is that it
# changes the role and nothing else, because an entity that moved platform
# would arrive as a second entity beside the one it replaced.


def _gauge(*types):
    return _func(
        "f1",
        ["urn:knx:fct.gauge", *types],
        _dp("g", "dic:dpa.417.65", "urn:knx:dpt.generic", False, value="41.8"),
    )


def test_a_configured_gauge_keeps_its_platform_and_gains_its_role():
    plan = plan_entities(_gauge("urn:knx:fct.schneider.weather.humiditySensor"))
    assert _keys(plan, PLATFORM_SENSOR) == ["g"]
    assert plan[PLATFORM_SENSOR][0]["role"] == "humidity"
    assert plan[PLATFORM_SENSOR][0]["diagnostic"] is False


def test_an_unconfigured_gauge_is_the_plain_sensor_it_has_always_been():
    plan = plan_entities(_gauge("urn:knx:fct.schneider.generic"))
    assert _keys(plan, PLATFORM_SENSOR) == ["g"]
    assert plan[PLATFORM_SENSOR][0]["role"] == "value"


def test_a_gauge_named_after_a_device_type_is_still_one_sensor():
    """`fct.schneider.device.<name>` is free text, and the name is hostile here.

    `classify_function` reads "Temperature" as a climate function; the datapoint
    is read-only, so no composite is viable and the degradation contract gives
    exactly one sensor - with no device class, because an unvalidated string
    must not pick one.
    """
    plan = plan_entities(_gauge("urn:knx:fct.schneider.device.Temperature"))
    assert list(plan) == [PLATFORM_SENSOR]
    assert plan[PLATFORM_SENSOR][0]["role"] == "value"


# --- the Multi Sensor, which is where a temperature belongs -----------------
#
# A gauge cannot carry a temperature (no temperature in its `gauge-device`
# enum, so the tests above give it `value` and no device class, on purpose).
# The tile that can is `se-co2-humidity`, the firmware's Multi Sensor, and it
# publishes `fct.airQuality`. The two shapes below are the measured arms of
# that comparison (2026-11-28, scratch bank, torn down): a Multi Sensor with
# only its temperature object bound, and one with all three.
#
# These are pinned because the neighbouring wizard now *generates* this widget
# for every single-GA DPT 9.001 in an imported ETS project, so the owner's
# room temperatures will arrive through this path in bulk rather than one at a
# time. Nothing here needed a code change - the point is that it stays true.


def test_a_multi_sensor_carrying_only_a_temperature_is_one_temperature_sensor():
    """`se-co2-humidity` with just `temperature-value` bound, measured arm A.

    The record names the function type, the datapoint type and the unit but
    **not** the archetype, so both readings are pinned: the `dpa.399.56` the
    three-slot arm publishes for that slot, and an archetype this role map has
    never seen. They have to agree, because `dpt.valueTemp` alone is enough -
    and that is what keeps a temperature a temperature if the slot's archetype
    ever turns out to differ when it is the only one bound.
    """
    for types in (
        ["dic:dpa.399.56", "urn:knx:dpt.valueTemp"],
        ["dic:dpa.0.0", "urn:knx:dpt.valueTemp"],
    ):
        plan = plan_entities(
            _func(
                "f1",
                ["urn:knx:fct.airQuality"],
                _dp("temp", *types, unit="C", value="21.5"),
            )
        )
        assert list(plan) == [PLATFORM_SENSOR]
        assert _keys(plan, PLATFORM_SENSOR) == ["temp"]
        assert plan[PLATFORM_SENSOR][0]["role"] == "temperature"
        assert plan[PLATFORM_SENSOR][0]["diagnostic"] is False


def test_a_multi_sensor_with_all_three_objects_types_each_of_them():
    """Measured arm B: one function, three read-only quantities, no composite."""
    plan = plan_entities(
        _func(
            "f1",
            ["urn:knx:fct.airQuality"],
            _dp("co2", "dic:dpa.65534.51", "urn:knx:dpt.airQuality", unit="ppm"),
            _dp("hum", "dic:dpa.337.51", "urn:knx:dpt.humidity", unit="%"),
            _dp("temp", "dic:dpa.399.56", "urn:knx:dpt.valueTemp", unit="C"),
        )
    )

    assert list(plan) == [PLATFORM_SENSOR]
    assert {spec["datapoint_id"]: spec["role"] for spec in plan[PLATFORM_SENSOR]} == {
        "co2": "co2",
        "hum": "humidity",
        "temp": "temperature",
    }


def test_a_charger_function_becomes_its_nine_datapoint_entities():
    """`se-charger`, measured 2026-11-22: one writable slot and eight readings.

    Nothing here is a composite - `fct.powerCharger` classifies as `sensor` and
    the only writable datapoint is an enum command - so every slot gets its own
    entity. The command reaching `select` is what makes the widget controllable
    at all, and the two `dpt.epoch` slots stay plain sensors on purpose.
    """
    functions = _func(
        "charger",
        ["urn:knx:fct.powerCharger"],
        _dp("power", "dic:dpa.65531.51", "urn:knx:dpt.power", value="0"),
        _dp("consumed", "dic:dpa.65531.52", "urn:knx:dpt.energy", value="0"),
        _dp("last", "dic:dpa.65531.55", "urn:knx:dpt.energy", value="0"),
        _dp("state", "dic:dpa.65531.56", "urn:knx:dpt.chargerState", value="Init"),
        _dp(
            "command",
            "dic:dpa.65531.57",
            "urn:knx:dpt.chargerCommand",
            writable=True,
            enum=["Confirmation", "Start"],
            value="Confirmation",
        ),
        _dp("duration", "dic:dpa.65531.58", "urn:knx:dpt.duration", value="0"),
        _dp("modbus", "dic:dpa.65531.53", "urn:knx:dpt.bool", value="false"),
        _dp("start", "dic:dpa.65531.59", "urn:knx:dpt.epoch", value="0"),
        _dp("stop", "dic:dpa.65531.60", "urn:knx:dpt.epoch", value="0"),
    )

    plan = plan_entities(functions)

    assert [spec["datapoint_id"] for spec in plan[PLATFORM_SELECT]] == ["command"]
    assert [spec["datapoint_id"] for spec in plan[PLATFORM_BINARY_SENSOR]] == ["modbus"]
    assert sorted(spec["datapoint_id"] for spec in plan[PLATFORM_SENSOR]) == [
        "consumed",
        "duration",
        "last",
        "power",
        "start",
        "state",
        "stop",
    ]
    for platform in (PLATFORM_LIGHT, PLATFORM_SWITCH, PLATFORM_CLIMATE):
        assert plan.get(platform) is None


def test_an_energy_function_becomes_five_readings_and_no_composite():
    """`se-energy`, measured 2026-11-22: five read-only slots, nothing writable.

    Its battery slot reuses `dpa.65533.51`, so it keeps the battery level role
    it has everywhere else rather than gaining an energy-specific one.
    """
    functions = _func(
        "energy",
        [
            "urn:knx:fct.power",
            "urn:knx:fct.schneider.power.equipment.grid",
        ],
        _dp("power", "dic:dpa.65531.51", "urn:knx:dpt.power", value="0"),
        _dp("consumed", "dic:dpa.65531.52", "urn:knx:dpt.energy", value="0"),
        _dp("produced", "dic:dpa.65531.54", "urn:knx:dpt.energy", value="0"),
        _dp("status", "dic:dpa.65531.53", "urn:knx:dpt.bool", value="false"),
        _dp("battery", "dic:dpa.65533.51", "urn:knx:dpt.scaling", value="0"),
    )

    plan = plan_entities(functions)

    assert sorted(spec["datapoint_id"] for spec in plan[PLATFORM_SENSOR]) == [
        "battery",
        "consumed",
        "power",
        "produced",
    ]
    assert [spec["datapoint_id"] for spec in plan[PLATFORM_BINARY_SENSOR]] == ["status"]
    assert plan.get(PLATFORM_SELECT) is None
    assert plan.get(PLATFORM_NUMBER) is None


def test_the_energy_equipment_the_wizard_writes_becomes_two_readings():
    """The shape the controller-side wizard's Energy half actually publishes.

    `bartosekpetr/wiser-knx-wizard` `0.1.18` creates Energy-app *equipments*
    rather than Touch tiles by hand, and that version is the first whose tiles
    carry the `widget_type` the export index keys on - so this shape can reach
    an installation. It is narrower than the five-slot
    `test_an_energy_function_becomes_five_readings_and_no_composite` above in
    two ways that both come from the wizard's own tables: its `ENERGY_ATTR`
    binds exactly two slots, `object-energy-consumption` and
    `object-active-power`, and its `ENERGY_FAMILY` is `custom` rather than the
    measured `grid`, so the function's second `@type` is a URN this repo had
    never been handed.

    Neither moves a decision: the `custom` family must not tempt
    `classify_function` away from `sensor`, the two bound slots keep the roles
    `DPA_ROLES` already measures for them, and the three unbound slots export
    nothing, so there is no leftover entity and no datapoint without a role.

    The consumption slot's role is `energy` rather than `measurement` as of the
    owner's 2026-12-02 decision to type a cumulative meter from its published
    unit; what that role then does with the unit is `sensor.py`'s business and is
    pinned in `tests/test_platform_entities.py`, not here. The plan's own answer
    is unchanged either way: two read-only sensors and no composite.
    """
    functions = _func(
        "equipment",
        [
            "urn:knx:fct.power",
            "urn:knx:fct.schneider.power.equipment.custom",
        ],
        _dp("ap", "dic:dpa.65531.51", "urn:knx:dpt.power", unit="W", value="0"),
        _dp("ec", "dic:dpa.65531.52", "urn:knx:dpt.energy", unit="Wh", value="0"),
    )

    plan = plan_entities(functions)

    assert [(spec["datapoint_id"], spec["role"]) for spec in plan[PLATFORM_SENSOR]] == [
        ("ap", "power"),
        ("ec", "energy"),
    ]
    for platform in (
        PLATFORM_BINARY_SENSOR,
        PLATFORM_SELECT,
        PLATFORM_NUMBER,
        PLATFORM_SWITCH,
        PLATFORM_LIGHT,
        PLATFORM_CLIMATE,
    ):
        assert plan.get(platform) is None


def test_unknown_archetypes_and_functions_are_skipped_cleanly():
    """SMA-3045: items this release has never measured must not break the plan.

    `dic:dpa.800.67` (a slot beside the shutter height/slat pair that has no row
    in the role map), a made-up archetype and a function type nobody has seen
    all arrive in one export. The known scene still becomes its button, the
    unknown datapoints fall back to plain entities without raising, and the
    function with no datapoints yields nothing.
    """
    functions = {}
    functions.update(
        _func(
            "scene1",
            ["urn:knx:fct.scene"],
            _dp("sc", "dic:dpa.1010.54", "urn:knx:dpt.sceneControl", writable=True),
        )
    )
    functions.update(
        _func(
            "odd1",
            ["urn:knx:fct.somethingNew"],
            _dp("d67", "dic:dpa.800.67", "urn:knx:dpt.scaling"),
            _dp("dx", "dic:dpa.9999.1", "urn:knx:dpt.neverSeen"),
        )
    )
    functions.update(_func("empty1", ["urn:knx:fct.somethingNewer"]))

    plan = plan_entities(functions)

    assert sorted(plan) == [PLATFORM_BUTTON, PLATFORM_SENSOR]
    assert _keys(plan, PLATFORM_BUTTON) == ["sc_1"]
    assert _keys(plan, PLATFORM_SENSOR) == ["d67", "dx"]
    produced = {s["key"] for specs in plan.values() for s in specs}
    assert not any("empty1" in key for key in produced)


def test_an_airzone_with_only_a_temperature_degrades_to_one_sensor():
    """SMA-3045: `fct.airzone` is classified as climate, but a read-only temperature
    gives a climate nothing to write, so it must degrade to a single sensor
    (shape measured on firmware 3.1.0, 3.0.0 and 2.8.3)."""
    functions = _func(
        "az1",
        ["urn:knx:fct.airzone"],
        _dp("t1", "dic:dpa.399.56", "urn:knx:dpt.valueTemp"),
    )
    plan = plan_entities(functions)
    assert sorted(plan) == [PLATFORM_SENSOR]
    assert _keys(plan, PLATFORM_SENSOR) == ["t1"]
