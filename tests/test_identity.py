"""Tests for stable controller ids and the v1 -> v2 entry migration."""

import asyncio
from types import SimpleNamespace
from unittest.mock import MagicMock

from custom_components.wiser_for_knx import (
    async_migrate_entry,
    async_remove_config_entry_device,
)
from custom_components.wiser_for_knx.identity import (
    device_is_removable,
    function_id_from_identifiers,
    normalize_mac,
    stable_id_from_device_info,
    stable_id_from_legacy,
)


def test_normalize_mac():
    assert normalize_mac("00:0C:C6:AA:BB:CC") == "00:0c:c6:aa:bb:cc"
    assert normalize_mac("000cc6aabbcc") == "00:0c:c6:aa:bb:cc"
    assert normalize_mac("192.168.1.20") is None
    assert normalize_mac(None) is None


def test_stable_id_prefers_mac_over_serial():
    assert (
        stable_id_from_device_info({"serialNumber": "S1", "macAddress": "000CC6AABBCC"})
        == "00:0c:c6:aa:bb:cc"
    )
    assert stable_id_from_device_info({"serialNumber": " S1 "}) == "S1"
    assert stable_id_from_device_info({"fwVersion": "3.1.0"}) is None
    assert stable_id_from_device_info(None) is None


def test_legacy_ids():
    assert stable_id_from_legacy("wiser_knx_000cc6aabbcc") == "00:0c:c6:aa:bb:cc"
    assert stable_id_from_legacy("wiser_knx_192.168.1.20") is None
    assert stable_id_from_legacy(None) is None


def _hass(entries):
    hass = MagicMock()
    hass.config_entries.async_entries.return_value = entries
    return hass


def _entry(entry_id, unique_id, version=1):
    return SimpleNamespace(entry_id=entry_id, unique_id=unique_id, version=version)


def test_migrate_ip_based_entry_clears_id_and_keeps_entry_id():
    entry = _entry("e1", "wiser_knx_192.168.1.20")
    hass = _hass([entry])
    assert asyncio.run(async_migrate_entry(hass, entry)) is True
    hass.config_entries.async_update_entry.assert_called_once_with(
        entry, unique_id=None, version=2
    )


def test_migrate_mac_based_entry_uses_plain_mac():
    entry = _entry("e1", "wiser_knx_000cc6aabbcc")
    hass = _hass([entry])
    assert asyncio.run(async_migrate_entry(hass, entry)) is True
    hass.config_entries.async_update_entry.assert_called_once_with(
        entry, unique_id="00:0c:c6:aa:bb:cc", version=2
    )


def test_migrate_does_not_duplicate_an_existing_id():
    first = _entry("e1", "00:0c:c6:aa:bb:cc", version=2)
    dup = _entry("e2", "wiser_knx_000cc6aabbcc")
    hass = _hass([first, dup])
    assert asyncio.run(async_migrate_entry(hass, dup)) is True
    hass.config_entries.async_update_entry.assert_called_once_with(
        dup, unique_id=None, version=2
    )


def test_migrate_refuses_future_version():
    assert (
        asyncio.run(async_migrate_entry(_hass([]), _entry("e1", None, version=4)))
        is False
    )


DOMAIN = "wiser_for_knx"
LIVE = "f-live"
GONE = "f-gone"


def _ident(value, domain=DOMAIN):
    return {(domain, value)}


def test_function_id_is_read_off_the_identifier_suffix():
    assert function_id_from_identifiers(_ident("e1_f-live"), DOMAIN, "e1") == "f-live"
    # The controller device carries the bare entry id, so it answers None.
    assert function_id_from_identifiers(_ident("e1"), DOMAIN, "e1") is None
    # A trailing underscore with nothing after it is not a function id.
    assert function_id_from_identifiers(_ident("e1_"), DOMAIN, "e1") is None
    # Another integration's identifier on the same device is not ours to read.
    assert (
        function_id_from_identifiers(_ident("e1_f-live", "knx"), DOMAIN, "e1") is None
    )
    # An identifier belonging to a different entry of this integration.
    assert function_id_from_identifiers(_ident("e2_f-live"), DOMAIN, "e1") is None


def test_only_a_device_whose_function_is_gone_may_be_deleted():
    assert device_is_removable(_ident(f"e1_{GONE}"), DOMAIN, "e1", {LIVE}) is True
    assert device_is_removable(_ident(f"e1_{LIVE}"), DOMAIN, "e1", {LIVE}) is False


def test_an_empty_export_permits_nothing():
    """A cold or failed poll knows no ids; answering True would offer the lot."""
    assert device_is_removable(_ident(f"e1_{GONE}"), DOMAIN, "e1", set()) is False


def test_the_controller_device_is_never_removable():
    assert device_is_removable(_ident("e1"), DOMAIN, "e1", {LIVE}) is False


def _hass_with(data):
    coordinator = SimpleNamespace(data=data)
    return SimpleNamespace(data={DOMAIN: {"e1": coordinator}})


def _device(value):
    return SimpleNamespace(identifiers=_ident(value))


def test_the_hook_reads_the_exported_functions_from_the_coordinator():
    hass = _hass_with({"functions": {LIVE: {}}})
    entry = SimpleNamespace(entry_id="e1")
    assert (
        asyncio.run(
            async_remove_config_entry_device(hass, entry, _device(f"e1_{GONE}"))
        )
        is True
    )
    assert (
        asyncio.run(
            async_remove_config_entry_device(hass, entry, _device(f"e1_{LIVE}"))
        )
        is False
    )


def test_the_hook_refuses_when_there_is_no_data_to_judge_by():
    entry = SimpleNamespace(entry_id="e1")
    device = _device(f"e1_{GONE}")
    # A poll that has never succeeded.
    assert (
        asyncio.run(async_remove_config_entry_device(_hass_with(None), entry, device))
        is False
    )
    # An entry whose coordinator is not in hass.data at all (mid-unload).
    hass = SimpleNamespace(data={DOMAIN: {}})
    assert asyncio.run(async_remove_config_entry_device(hass, entry, device)) is False
    assert (
        asyncio.run(
            async_remove_config_entry_device(SimpleNamespace(data={}), entry, device)
        )
        is False
    )
