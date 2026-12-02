"""Tests for Touch widget based device classification."""

from custom_components.wiser_for_knx.widgets import (
    WIDGET_CATEGORIES,
    binary_device_class,
    classify_function,
    detect_widget_type,
    is_binary_datapoint,
)


def _func(title="Device", types=None, settings=None, dp_titles=()):
    return {
        "title": title,
        "types": types or [],
        "widget_settings": settings,
        "datapoints": {str(i): {"title": t} for i, t in enumerate(dp_titles)},
    }


def test_widget_type_from_settings_wins():
    func = _func(
        title="Hall",
        types=["urn:knx:fct.switching"],
        settings={"type": "se-alarm-water"},
    )
    assert detect_widget_type(func) == "se-alarm-water"
    assert classify_function(func) == "binary_sensor"


def test_every_known_widget_maps_to_a_category():
    for widget, category in WIDGET_CATEGORIES.items():
        assert classify_function(_func(settings={"widget": widget})) == category


def test_unknown_widget_in_settings_is_ignored():
    assert detect_widget_type(_func(settings={"type": "se-unknown-thing"})) is None


def test_urn_classification():
    assert classify_function(_func(types=["urn:knx:fct.switchingLight"])) == "light"
    assert classify_function(_func(types=["urn:knx:fct.dimming"])) == "light"
    assert classify_function(_func(types=["urn:knx:fct.switchingSocket"])) == "switch"
    assert classify_function(_func(types=["urn:knx:fct.blindsVertical"])) == "cover"
    assert classify_function(_func(types=["urn:knx:fct.VDCThermostat"])) == "climate"
    assert classify_function(_func(types=["urn:knx:fct.alarmWater"])) == "binary_sensor"
    assert (
        classify_function(_func(types=["urn:knx:fct.windowDoorSensor"]))
        == "binary_sensor"
    )
    assert (
        classify_function(_func(types=["urn:knx:fct.movementDetector"]))
        == "binary_sensor"
    )
    assert classify_function(_func(types=["urn:knx:fct.power"])) == "sensor"
    assert classify_function(_func(types=["urn:knx:fct.weather"])) == "sensor"
    # An Energy-app equipment's second `@type` carries its *family*, and the
    # controller-side wizard writes `custom` rather than the measured `grid`.
    # A family is a free-ish string from a 27-value enum, so it is the same
    # hostile-vocabulary case as `fct.schneider.device.<name>`: it must not
    # pull the function away from `sensor`.
    assert (
        classify_function(_func(types=["urn:knx:fct.schneider.power.equipment.custom"]))
        == "sensor"
    )


def test_datapoint_role_inference():
    shutter = _func(dp_titles=["Height position", "Slat position", "Movement object"])
    assert classify_function(shutter) == "cover"

    thermostat = _func(dp_titles=["Temperature", "Setpoint", "Operation mode"])
    assert classify_function(thermostat) == "climate"

    logic = _func(dp_titles=["Temperature", "Setpoint", "Heating demand"])
    assert classify_function(logic) == "climate"

    motion = _func(dp_titles=["Detection", "Illuminance"])
    assert classify_function(motion) == "binary_sensor"

    # A scene is recalled by writing its number, so it is a button, not a skip
    scene = _func(dp_titles=["Scene"])
    assert classify_function(scene) == "scene"


def test_title_fallback_and_default():
    assert classify_function(_func(title="Kitchen spot")) == "light"
    assert classify_function(_func(title="Coffee plug")) == "switch"
    assert classify_function(_func(title="Mystery")) == "sensor"


def test_plain_temperature_title_is_not_climate():
    assert classify_function(_func(title="Outdoor temperature")) == "sensor"


def test_binary_device_classes():
    assert binary_device_class(_func(settings={"t": "se-alarm-water"})) == "MOISTURE"
    assert binary_device_class(_func(settings={"t": "se-motion-sensor"})) == "MOTION"
    assert binary_device_class(_func(title="Gas leak")) == "MOISTURE"
    assert (
        binary_device_class(_func(types=["urn:knx:fct.alarm"], title="Siren"))
        == "SAFETY"
    )
    assert binary_device_class(_func(title="Hallway")) is None


def test_binary_datapoint_selection():
    func = _func()
    assert is_binary_datapoint(func, {"title": "Alarm object"})
    assert is_binary_datapoint(func, {"title": "Detection"})
    assert is_binary_datapoint(func, {"title": "Low battery"})
    assert not is_binary_datapoint(func, {"title": "Battery level", "unit": "%"})
    assert not is_binary_datapoint(func, {"title": "Illuminance", "unit": "lx"})


def test_binary_datapoints_use_type_and_value_not_title():
    # Titles on a real controller are user-defined group object names.
    func = _func()
    assert is_binary_datapoint(
        func, {"title": "switch 0n Off", "types": ["dic:dpa.810.51"], "value": "false"}
    )
    assert is_binary_datapoint(
        func, {"title": "x", "types": ["dic:dpa.811.51"], "value": "close"}
    )
    assert is_binary_datapoint(
        func, {"title": "x", "types": ["dic:dpa.414.63"], "value": "start"}
    )
    assert is_binary_datapoint(
        func, {"title": "x", "types": ["dic:dpa.344.51"], "value": None}
    )


def test_numeric_and_uuid_datapoints_are_not_binary():
    func = _func()
    assert not is_binary_datapoint(
        func, {"title": "Motion lux", "types": ["dic:dpa.414.62"], "value": "2200.32"}
    )
    assert not is_binary_datapoint(
        func, {"title": "Detection", "types": ["dic:dpa.65533.51"], "value": "77"}
    )
    assert not is_binary_datapoint(
        func, {"title": "Alarm trigger", "types": ["urn:knx:dpt.uuid"], "value": "0000"}
    )


def test_real_controller_function_urns():
    assert (
        classify_function(_func(types=["urn:knx:fct.temperatureAirFan"])) == "climate"
    )
    assert (
        classify_function(
            _func(
                types=[
                    "urn:knx:fct.genericThermostat",
                    "urn:knx:fct.schneider.logicThermostat.type.thermostat",
                ]
            )
        )
        == "climate"
    )
    assert classify_function(_func(types=["urn:knx:fct.iTRV"])) == "climate"
    assert (
        classify_function(_func(types=["urn:knx:fct.alarmDewPoint"])) == "binary_sensor"
    )
    assert classify_function(_func(types=["urn:knx:fct.alarmLight"])) == "binary_sensor"
    assert classify_function(_func(types=["urn:knx:fct.alarmAutomation"])) == "skip"
    assert (
        classify_function(
            _func(
                types=[
                    "urn:knx:fct.power",
                    "urn:knx:fct.schneider.power.group.invertor",
                ]
            )
        )
        == "sensor"
    )
    assert classify_function(_func(types=["urn:knx:fct.gasSensor"])) == "sensor"
    assert classify_function(_func(types=["urn:knx:fct.info"])) == "sensor"


def test_the_rest_of_the_measured_function_urns():
    """Every `fct.*` the widget matrix recorded lands on a platform."""
    expected = {
        "urn:knx:fct.switchingAC": "switch",
        "urn:knx:fct.switchingFan": "switch",
        "urn:knx:fct.dimmingDali": "light",
        "urn:knx:fct.colorRGB": "light",
        "urn:knx:fct.colorRGBW": "light",
        "urn:knx:fct.blindsHorizontal": "cover",
        "urn:knx:fct.shadingRotary": "cover",
        "urn:knx:fct.blinds": "cover",
        "urn:knx:fct.temperatureFloor": "climate",
        "urn:knx:fct.temperatureAir": "climate",
        "urn:knx:fct.se8000": "climate",
        "urn:knx:fct.airzone": "climate",
        "urn:knx:fct.smartLock": "lock",
        "urn:knx:fct.scene": "scene",
        "urn:knx:fct.alarmFire": "binary_sensor",
        "urn:knx:fct.alarmGas": "binary_sensor",
        "urn:knx:fct.alarmWind": "binary_sensor",
        "urn:knx:fct.alarmTemp": "binary_sensor",
        "urn:knx:fct.schneider.windoor.type.door": "binary_sensor",
        "urn:knx:fct.particleSensor": "sensor",
        "urn:knx:fct.gauge": "sensor",
        "urn:knx:fct.content": "skip",
    }
    for urn, category in expected.items():
        assert classify_function(_func(types=[urn])) == category, urn


def test_a_vendor_urn_is_matched_whole_not_by_segment():
    """Splitting on "." reads this one as `thermostat`, or as `schneider`."""
    urn = "urn:knx:fct.schneider.logicThermostat.type.thermostat"
    assert classify_function(_func(types=[urn])) == "climate"
