"""Stable controller identity helpers (pure functions, no Home Assistant imports)."""

from __future__ import annotations

import re
from collections.abc import Collection, Iterable
from typing import Any

LEGACY_PREFIX = "wiser_knx_"
_MAC_KEYS = ("macAddress", "mac", "MAC", "macaddress")
_SERIAL_KEYS = ("serialNumber", "serial", "serialnumber")


def normalize_mac(value: Any) -> str | None:
    """Return a MAC as lower-case colon-separated hex, or None if it is not a MAC."""
    if not isinstance(value, str):
        return None
    digits = re.sub(r"[:\-.]", "", value.strip()).lower()
    if not re.fullmatch(r"[0-9a-f]{12}", digits):
        return None
    return ":".join(digits[i : i + 2] for i in range(0, 12, 2))


def stable_id_from_device_info(info: dict[str, Any] | None) -> str | None:
    """Pick a stable id from a controller info payload: MAC first, then serial number."""
    info = info or {}
    for key in _MAC_KEYS:
        mac = normalize_mac(info.get(key))
        if mac:
            return mac
    for key in _SERIAL_KEYS:
        serial = info.get(key)
        if isinstance(serial, str) and serial.strip():
            return serial.strip()
    return None


def stable_id_from_legacy(unique_id: str | None) -> str | None:
    """Map a pre-0.7 unique id to a stable one.

    ``wiser_knx_<mac>`` (DHCP flow) becomes the plain MAC. ``wiser_knx_<ip or host>`` cannot be
    converted offline, so it returns None and is adopted later by discovery or at setup.
    """
    if not unique_id:
        return None
    return normalize_mac(unique_id.removeprefix(LEGACY_PREFIX))


def function_id_from_identifiers(
    identifiers: Iterable[tuple[str, str]], domain: str, entry_id: str
) -> str | None:
    """Return the function id a device's identifiers name, or None for the controller.

    `entity.py` keys a function device ``(DOMAIN, f"{entry_id}_{function_id}")`` and the
    controller device ``(DOMAIN, entry_id)``, so the controller answers None here and is
    told apart from a function by the absence of the suffix rather than by its name.
    """
    prefix = f"{entry_id}_"
    for ident_domain, value in identifiers:
        if ident_domain != domain or not isinstance(value, str):
            continue
        if value.startswith(prefix) and len(value) > len(prefix):
            return value[len(prefix) :]
    return None


def device_is_removable(
    identifiers: Iterable[tuple[str, str]],
    domain: str,
    entry_id: str,
    exported_function_ids: Collection[str],
) -> bool:
    """Whether the user may delete this device: its function is no longer exported.

    Deleting a widget, or recreating one instead of editing it, leaves a device behind
    whose function the controller has stopped publishing. Nothing here removes it on its
    own - a datapoint missing from a poll is a failed read, not a deletion - so this
    answers Home Assistant's "may the user delete this device?" question and nothing more.

    Two refusals matter more than the permission. An empty exported set is **not**
    evidence that everything is gone: a cold or failed poll knows no ids at all, and
    answering True there would offer to delete every device on the installation. And the
    controller device itself is never removable - deleting the config entry is how that
    goes.
    """
    if not exported_function_ids:
        return False
    function_id = function_id_from_identifiers(identifiers, domain, entry_id)
    return function_id is not None and function_id not in exported_function_ids
