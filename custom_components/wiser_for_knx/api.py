"""API client for communicating with Wiser for KNX IoT 3rd Party API."""

from __future__ import annotations

import asyncio
import logging
import re
from typing import Any

import aiohttp
from aiohttp import BasicAuth

from .const import (
    COLLECTION_RETRIES,
    COLLECTION_RETRY_BACKOFF,
    DEFAULT_API_BASE,
    MGMT_API_BASE,
    SUBSCRIBE_PATH,
    SUBSCRIPTIONS_PATH,
)
from .health import parse_health
from .push_utils import (
    safe_error_detail,
    subscribe_body,
    subscription_id_from_response,
)
from .tls import fingerprint_bytes

_LOGGER = logging.getLogger(__name__)


_API_BASE_RE = re.compile(r"/[A-Za-z0-9._~/-]*")


class WiserKnxAuthError(Exception):
    """Raised when authentication fails."""


class WiserKnxConnectionError(Exception):
    """Raised when connection to Wiser for KNX fails.

    `status` carries the HTTP status that caused it, where one did. It stays
    `None` for a timeout, a TLS refusal or a transport error, so a caller must
    treat it as "if known" rather than as "the controller answered". It exists
    because the exception's *message* names the controller's URL and is
    therefore not safe to put in an entity attribute, while the status code is
    the half that identifies the fault.

    `detail` carries the controller's own one-line explanation, where it sent
    one and it survived `safe_error_detail`. A status code narrows a fault to a
    layer; this names it. The controller said "There is too many subscriptions.
    Free some to unblock" in the body of the very first 503 this project ever
    saw, and that body was discarded - two days of ranking hypotheses for a
    sentence the controller had already volunteered.
    """

    def __init__(
        self, *args: Any, status: int | None = None, detail: str | None = None
    ) -> None:
        super().__init__(*args)
        self.status = status
        self.detail = detail


class WiserKnxApiDisabledError(WiserKnxConnectionError):
    """Raised when the controller is there but its 3rd Party API answers 404.

    Newer firmware answers 404 to every 3rd Party API path while local access
    to that API is switched off. A 404 alone is also what a wrong address
    (some other web server) gives, so this is raised only when the controller
    proves it is a Wiser controller by answering its management API with the
    same credentials - see `WiserKnxClient._async_not_found`.
    """


class WiserKnxServerError(WiserKnxConnectionError):
    """Raised when the controller answers 5xx, i.e. reached but unable to answer."""


class WiserKnxCertificateError(WiserKnxConnectionError):
    """Raised when the controller's TLS certificate is not trusted."""


class WiserKnxFingerprintMismatchError(WiserKnxCertificateError):
    """Raised when the certificate does not match the pinned fingerprint."""


def format_datapoint_value(value: Any) -> str:
    """Return the string the controller speaks for a datapoint value.

    The controller reports and accepts datapoint values as strings, with
    booleans as ``on``/``off``. The same form is used for the request body and
    for the optimistic local state so the two cannot diverge.
    """
    if isinstance(value, bool):
        return "on" if value else "off"
    return str(value)


async def _read_json(resp: Any) -> Any:
    """Return a response body parsed as JSON, or None if it is not readable.

    Used only on a refusal, to recover the controller's own explanation. A body
    that is truncated, empty or not JSON at all is an ordinary outcome here and
    must never replace the HTTP status with a parse error: the status is the
    half we already know is useful.
    """
    try:
        return await resp.json(content_type=None)
    except Exception:  # noqa: BLE001 - a missing explanation is not a failure
        return None


def _connection_error(
    message: str, err: aiohttp.ClientError
) -> WiserKnxConnectionError:
    """Map an aiohttp error to the matching client exception, keeping TLS failures distinct."""
    if isinstance(err, aiohttp.ServerFingerprintMismatch):
        return WiserKnxFingerprintMismatchError(message)
    if isinstance(err, aiohttp.ClientSSLError):
        return WiserKnxCertificateError(message)
    return WiserKnxConnectionError(message)


class WiserKnxClient:
    """Client for Wiser for KNX IoT 3rd Party API."""

    def __init__(
        self,
        host: str,
        port: int = 443,
        ssl: bool = True,
        username: str | None = None,
        password: str | None = None,
        session: aiohttp.ClientSession | None = None,
        verify_ssl: bool = True,
        fingerprint: str | None = None,
    ) -> None:
        """Initialize the client.

        TLS trust is one of three mutually exclusive modes, decided once here:
        a pinned SHA-256 `fingerprint` (self-signed controllers, trusted on first use),
        normal verification (`verify_ssl=True`), or none (`verify_ssl=False`, insecure).
        A fingerprint always wins; it is never combined with `verify_ssl=False`.
        """
        self.host = host
        self.port = port
        self.ssl = ssl
        self.fingerprint = fingerprint
        self.verify_ssl = verify_ssl
        self.username = username
        self.password = password
        self._session = (
            None if fingerprint else session
        )  # a pin needs its own connector
        self._own_session = False

        self._api_base = DEFAULT_API_BASE
        self.discovered_info: dict[str, Any] = {}

    @property
    def api_base(self) -> str:
        """Return the 3rd-party API path prefix."""
        return self._api_base

    @api_base.setter
    def api_base(self, value: Any) -> None:
        """Accept only a plain path; anything else falls back to the default.

        The value comes from the controller's discovery response and from the
        stored config entry. It is concatenated into request URLs that carry
        the admin credentials, so a value such as ".evil.example/v1" must never
        be able to change the host.
        """
        if (
            isinstance(value, str)
            and _API_BASE_RE.fullmatch(value)
            and "//" not in value
        ):
            self._api_base = value
        else:
            _LOGGER.warning("Ignoring invalid API base from controller; using default")
            self._api_base = DEFAULT_API_BASE

    @property
    def base_url(self) -> str:
        """Return base URL for controller."""
        proto = "https" if self.ssl else "http"
        if (self.ssl and self.port == 443) or (not self.ssl and self.port == 80):
            return f"{proto}://{self.host}"
        return f"{proto}://{self.host}:{self.port}"

    def _get_auth(self) -> BasicAuth | None:
        """Return BasicAuth if credentials provided."""
        if self.password and not self.username:
            raise WiserKnxAuthError("A password was provided without a username")
        if self.username and self.password:
            return BasicAuth(self.username, self.password)
        return None

    def _get_headers(self) -> dict[str, str]:
        """Headers required by KNX IoT 3rd Party API.

        The surface serves `application/vnd.api+json` and matches `Accept`
        strictly: measured 2026-11-22, `application/json` alone, `text/*` and an
        absent header all answer HTTP 406, while the served type, `application/*`
        and anything containing `*/*` answer 200. So the type below has to stay
        in the header (or be replaced by a wildcard) — never trim it to plain
        JSON, and never drop the header.
        """
        return {
            "Accept": "application/vnd.api+json, application/json",
            "Content-Type": "application/vnd.api+json",
        }

    @property
    def tls_setting(self) -> aiohttp.Fingerprint | bool:
        """Value for the connector's `ssl=` argument; set once, never per request."""
        if self.fingerprint:
            return aiohttp.Fingerprint(fingerprint_bytes(self.fingerprint))
        return self.verify_ssl

    async def _get_session(self) -> aiohttp.ClientSession:
        """Return or create aiohttp session."""
        if self._session is None or self._session.closed:
            connector = aiohttp.TCPConnector(ssl=self.tls_setting)
            self._session = aiohttp.ClientSession(connector=connector)
            self._own_session = True
        return self._session

    async def close(self) -> None:
        """Close session if created internally."""
        if self._own_session and self._session and not self._session.closed:
            await self._session.close()

    async def discover_endpoints(self) -> dict[str, Any]:
        """Probe and discover the KNX IoT entry point."""
        session = await self._get_session()
        timeout = aiohttp.ClientTimeout(total=5)

        well_known_url = f"{self.base_url}/.well-known/knx"
        try:
            async with session.get(
                well_known_url,
                # the `*/*` is what makes this acceptable to the controller;
                # `application/json` on its own answers 406 (see _get_headers)
                headers={"Accept": "application/json, */*"},
                timeout=timeout,
            ) as resp:
                if resp.status == 200:
                    data = await resp.json(content_type=None)
                    self.discovered_info = data
                    api_base = data.get("api", {}).get("base")
                    if api_base:
                        self.api_base = api_base
                    _LOGGER.info("Discovered KNX API base: %s", self.api_base)
        except (aiohttp.ClientSSLError, aiohttp.ServerFingerprintMismatch) as err:
            raise _connection_error(
                f"TLS failure talking to {well_known_url}: {err}", err
            ) from err
        except Exception as err:  # noqa: BLE001 - optional probe; any failure falls back to the default base
            _LOGGER.debug(
                "Well-known probe notice: %s (using default base %s)",
                err,
                self.api_base,
            )

        return {
            "api_base": self.api_base,
            "info": self.discovered_info,
        }

    async def probe(self) -> dict[str, Any] | None:
        """Unauthenticated check for a KNX IoT endpoint; return its /.well-known/knx data or None."""
        session = await self._get_session()
        try:
            async with session.get(
                f"{self.base_url}/.well-known/knx",
                headers={"Accept": "application/json, */*"},  # keep the `*/*`
                timeout=aiohttp.ClientTimeout(total=5),
            ) as resp:
                if resp.status != 200:
                    return None
                data = await resp.json(content_type=None)
        except (TimeoutError, aiohttp.ClientError, ValueError) as err:
            _LOGGER.debug("KNX probe of %s failed: %s", self.base_url, err)
            return None
        if not isinstance(data, dict) or not isinstance(data.get("api"), dict):
            return None
        return data

    async def async_check_tls(self) -> None:
        """Unauthenticated TLS check; raise WiserKnxCertificateError if the cert is untrusted.

        Sends no credentials, so it is safe to call before the certificate is trusted.
        It also sends no `Accept` header and ignores the status code: only the
        handshake matters here, so the 406 that an absent `Accept` earns on this
        surface is harmless.
        """
        session = await self._get_session()
        url = f"{self.base_url}/.well-known/knx"
        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as resp:
                await resp.read()
        except aiohttp.ClientError as err:
            raise _connection_error(f"Request to {url} failed: {err}", err) from err
        except TimeoutError as err:
            raise WiserKnxConnectionError(f"Request to {url} timed out") from err

    async def async_get_device_info(self) -> dict[str, Any]:
        """Return the management API deviceInfo payload (requires authentication)."""
        return await self._async_mgmt_get("/custom/deviceInfo")

    async def authenticate(self) -> bool:
        """Verify credentials; False only for 401/403, connection problems raise."""
        session = await self._get_session()
        auth = self._get_auth()
        headers = self._get_headers()
        timeout = aiohttp.ClientTimeout(total=8)

        url = f"{self.base_url}{self.api_base}/locations"
        try:
            async with session.get(
                url,
                headers=headers,
                auth=auth,
                timeout=timeout,
            ) as resp:
                if resp.status == 200:
                    return True
                if resp.status in (401, 403):
                    _LOGGER.warning(
                        "Authentication failed (HTTP %s) at %s", resp.status, url
                    )
                    return False
                not_found = resp.status == 404
                if not not_found:
                    raise WiserKnxConnectionError(
                        f"Unexpected HTTP {resp.status} from {url}", status=resp.status
                    )
        except aiohttp.ClientError as err:
            raise _connection_error(f"Connection failed to {url}: {err}", err) from err
        except TimeoutError as err:
            raise WiserKnxConnectionError(f"Connection timed out to {url}") from err
        raise await self._async_not_found(url)

    async def _async_not_found(self, url: str) -> WiserKnxConnectionError:
        """Return the error for a 404 from the 3rd Party API.

        A switched-off API and a wrong address both answer 404, and the body of
        the 404 is not a reliable witness. What is: the management API, which
        has its own switch, answers with the controller's identity. If it does,
        the address is a Wiser controller whose 3rd Party API is off; if it does
        not (or refuses the credentials), the plain 404 is reported as before.
        """
        plain = WiserKnxConnectionError(f"{url} returned HTTP 404", status=404)
        try:
            await self.async_get_device_info()
        except (WiserKnxAuthError, WiserKnxConnectionError):
            return plain
        return WiserKnxApiDisabledError(
            f"{url} returned HTTP 404 while the controller answers its management API: "
            "the 3rd Party API looks switched off (turn on local access for it)",
            status=404,
        )

    async def _async_get_items(self, resource: str) -> list[dict[str, Any]]:
        """GET a collection from the 3rd party API and return its `data` list.

        A 5xx is retried a few times with a growing delay: the controller answers
        500 on `/datapoints` and `/functions` now and then, typically while it is
        recomputing its API export after a configuration change. A persistent 5xx
        still raises WiserKnxServerError so the caller reports "no new data"
        rather than an empty installation.
        """
        delay = COLLECTION_RETRY_BACKOFF
        for attempt in range(1, COLLECTION_RETRIES + 1):
            try:
                return await self._async_get_items_once(resource)
            except WiserKnxServerError as err:
                if attempt == COLLECTION_RETRIES:
                    raise
                _LOGGER.debug(
                    "%s (attempt %d of %d); retrying in %.1f s",
                    err,
                    attempt,
                    COLLECTION_RETRIES,
                    delay,
                )
                await asyncio.sleep(delay)
                delay *= 2
        raise WiserKnxServerError(f"Reading {resource} failed")  # unreachable

    async def _async_get_items_once(self, resource: str) -> list[dict[str, Any]]:
        """GET a collection once.

        Raises WiserKnxAuthError on 401/403, WiserKnxServerError on 5xx and
        WiserKnxConnectionError on any other failure, so callers (the coordinator)
        can tell an outage from an empty installation.

        The collections are never paged: the response carries
        `meta.collection: {offset, items, total}`, but this firmware ignores
        `?offset=`/`?limit=` and always returns everything, so a pager that
        trusts `offset` re-reads the first page forever.
        """
        session = await self._get_session()
        url = f"{self.base_url}{self.api_base}/{resource}"
        try:
            async with session.get(
                url,
                headers=self._get_headers(),
                auth=self._get_auth(),
                timeout=aiohttp.ClientTimeout(total=10),
            ) as resp:
                if resp.status in (401, 403):
                    raise WiserKnxAuthError(f"Unauthorized reading {resource}")
                if resp.status >= 500:
                    raise WiserKnxServerError(
                        f"{url} returned HTTP {resp.status}", status=resp.status
                    )
                not_found = resp.status == 404
                if resp.status != 200 and not not_found:
                    raise WiserKnxConnectionError(
                        f"{url} returned HTTP {resp.status}", status=resp.status
                    )
                if not not_found:
                    json_data = await resp.json(content_type=None)
        except aiohttp.ClientError as err:
            raise _connection_error(f"Request to {url} failed: {err}", err) from err
        except TimeoutError as err:
            raise WiserKnxConnectionError(f"Request to {url} timed out") from err
        except ValueError as err:
            raise WiserKnxConnectionError(f"Invalid JSON from {url}: {err}") from err
        if not_found:
            raise await self._async_not_found(url)
        return (json_data or {}).get("data") or []

    async def get_locations(self) -> dict[str, dict[str, Any]]:
        """Retrieve all locations (sites, floors, rooms) mapped by location ID."""
        locations = {}
        for item in await self._async_get_items("locations"):
            loc_id = item.get("id")
            if loc_id:
                locations[loc_id] = {
                    "id": loc_id,
                    "type": item.get("type"),  # site, floor, room
                    "title": item.get("attributes", {}).get("title", ""),
                    "parent_id": item.get("attributes", {}).get(
                        "schneider:parentLocation"
                    ),
                }
        return locations

    async def get_functions(self) -> dict[str, dict[str, Any]]:
        """Retrieve all functions (devices/logical entities) mapped by function ID."""
        functions = {}
        for item in await self._async_get_items("functions"):
            func_id = item.get("id")
            if not func_id:
                continue

            # Extract location id from relationships if available
            loc_rel = (
                item.get("relationships", {})
                .get("functionLocations", {})
                .get("links", {})
                .get("related", "")
            )
            # loc_rel format: "/locations/{id}"
            loc_id = loc_rel.split("/")[-1] if "/locations/" in loc_rel else None

            functions[func_id] = {
                "id": func_id,
                "title": item.get("attributes", {}).get("title", f"Function {func_id}"),
                "types": item.get("meta", {}).get("@type", []),
                "location_id": loc_id,
                "alarm_text": item.get("attributes", {}).get("schneider:alarmText"),
                "widget_id": item.get("attributes", {}).get("schneider:widgetId"),
                "title_base": item.get("attributes", {}).get("schneider:titleBase"),
                "widget_settings": item.get("attributes", {}).get(
                    "schneider:widgetSettings"
                ),
                "datapoints": {},  # Will be populated with associated datapoints
            }
        return functions

    async def get_datapoints(self) -> dict[str, dict[str, Any]]:
        """Retrieve all datapoints mapped by datapoint ID."""
        datapoints = {}
        for item in await self._async_get_items("datapoints"):
            dp_id = item.get("id")
            if not dp_id:
                continue

            attr = item.get("attributes", {})
            meta = item.get("meta", {})
            datapoints[dp_id] = {
                "id": dp_id,
                "title": attr.get("title", ""),
                "value": attr.get("value"),
                "value_type": attr.get("valueType", "string"),
                "readable": attr.get("readable", True),
                "writable": attr.get("writable", False),
                "unit": attr.get("unit", ""),
                "minimum": attr.get("minimum"),
                "maximum": attr.get("maximum"),
                "enum": attr.get("enum", []),
                "parent_function_id": attr.get("schneider:parentFunction"),
                "parent_function_name": attr.get("schneider:parentFunctionName"),
                "parent_location_id": attr.get("schneider:parentLocation"),
                "parent_location_name": attr.get("schneider:parentLocationName"),
                "types": meta.get("@type", []),
            }
        return datapoints

    async def async_subscribe_datapoints(
        self, datapoint_ids: list[str], url: str, secret: str
    ) -> str:
        """Register a push subscription and return its id.

        `POST {api_base}/subscribe`, 200. All three `meta` fields are required.
        A plain `http://` callback url is accepted by this firmware against its
        own spec, which is what makes push reachable for a Home Assistant
        install with no TLS endpoint.

        🪤 **The 200 body is not the subscription object the spec describes.**
        Measured on the live controller 2026-11-28: it is a list of *datapoint*
        rows and the subscription id is only in a relationship link, so the id
        comes from `subscription_id_from_response`, which knows both shapes.
        Never read `data[0].id` here - on this firmware that is a datapoint id.

        Nothing about the body is logged: it carries the signing secret.
        """
        session = await self._get_session()
        url_str = f"{self.base_url}{self.api_base}/{SUBSCRIBE_PATH}"
        try:
            async with session.post(
                url_str,
                json=subscribe_body(datapoint_ids, url, secret),
                headers=self._get_headers(),
                auth=self._get_auth(),
                timeout=aiohttp.ClientTimeout(total=30),
            ) as resp:
                if resp.status in (401, 403):
                    raise WiserKnxAuthError("Unauthorized creating a push subscription")
                if resp.status >= 500 or resp.status not in (200, 201, 202):
                    # The refusal body is the diagnosis - see `safe_error_detail`.
                    # Reading it must never turn a clean 5xx into a parse error,
                    # so anything unreadable just leaves `detail` unset.
                    detail = safe_error_detail(await _read_json(resp))
                    error = (
                        WiserKnxServerError
                        if resp.status >= 500
                        else WiserKnxConnectionError
                    )
                    raise error(
                        f"{url_str} returned HTTP {resp.status}",
                        status=resp.status,
                        detail=detail,
                    )
                body = await resp.json(content_type=None)
        except aiohttp.ClientError as err:
            raise _connection_error(
                f"Push subscription request to {url_str} failed: {err}", err
            ) from err
        except TimeoutError as err:
            raise WiserKnxConnectionError(
                f"Push subscription request to {url_str} timed out"
            ) from err
        except ValueError as err:
            raise WiserKnxConnectionError(
                f"Invalid JSON from {url_str}: {err}"
            ) from err
        subscription_id = subscription_id_from_response(body)
        if not subscription_id:
            raise WiserKnxConnectionError(
                "The controller accepted the subscription but returned no id"
            )
        return subscription_id

    async def async_list_subscriptions(self) -> list[dict[str, Any]]:
        """Return the subscriptions the controller currently holds."""
        return await self._async_get_items_once(SUBSCRIPTIONS_PATH)

    async def async_delete_subscription(self, subscription_id: str) -> bool:
        """Delete a push subscription; True when the controller confirms it is gone.

        204 is the documented answer and 404 counts as success, because a record
        that is already absent is the state the caller wanted.
        """
        session = await self._get_session()
        url = f"{self.base_url}{self.api_base}/{SUBSCRIPTIONS_PATH}/{subscription_id}"
        try:
            async with session.delete(
                url,
                headers=self._get_headers(),
                auth=self._get_auth(),
                timeout=aiohttp.ClientTimeout(total=15),
            ) as resp:
                if resp.status in (401, 403):
                    raise WiserKnxAuthError("Unauthorized deleting a push subscription")
                if resp.status in (200, 202, 204, 404):
                    return True
                _LOGGER.warning(
                    "Deleting push subscription %s returned HTTP %s",
                    subscription_id,
                    resp.status,
                )
                return False
        except aiohttp.ClientError as err:
            raise _connection_error(f"Request to {url} failed: {err}", err) from err
        except TimeoutError as err:
            raise WiserKnxConnectionError(f"Request to {url} timed out") from err

    async def _async_mgmt_get(self, path: str) -> dict[str, Any]:
        """GET a management API path and return its `data` object."""
        session = await self._get_session()
        try:
            async with session.get(
                f"{self.base_url}{MGMT_API_BASE}{path}",
                headers={"Accept": "application/json"},
                auth=self._get_auth(),
                timeout=aiohttp.ClientTimeout(total=15),
            ) as resp:
                if resp.status in (401, 403):
                    raise WiserKnxAuthError(f"Unauthorized reading {path}")
                if resp.status != 200:
                    raise WiserKnxConnectionError(
                        f"{path} returned HTTP {resp.status}", status=resp.status
                    )
                body = await resp.json(content_type=None)
        except TimeoutError as err:
            raise WiserKnxConnectionError(f"Request to {path} timed out") from err
        except aiohttp.ClientError as err:
            raise _connection_error(f"Request to {path} failed: {err}", err) from err
        except ValueError as err:
            raise WiserKnxConnectionError(f"Invalid JSON from {path}: {err}") from err
        return (body or {}).get("data") or {}

    async def async_get_health(self) -> dict[str, Any]:
        """Return controller health values (firmware, uptime, load, memory, storage)."""
        device_info = await self._async_mgmt_get("/custom/deviceInfo")
        status = await self._async_mgmt_get("/flashsys/Status/SystemStatus")
        return parse_health(device_info, status)

    async def async_get_backup(self, kind_path: str, password: str) -> bytes:
        """Download a password-protected configuration backup from the management API."""
        session = await self._get_session()
        url = f"{self.base_url}{MGMT_API_BASE}{kind_path}"
        try:
            async with session.post(
                url,
                json={"data": {"password": password}},
                headers={
                    "Accept": "application/octet-stream, application/json",
                    "Content-Type": "application/json",
                },
                auth=self._get_auth(),
                timeout=aiohttp.ClientTimeout(total=180),
            ) as resp:
                if resp.status in (401, 403):
                    raise WiserKnxAuthError("Unauthorized creating backup")
                if resp.status == 400:
                    raise WiserKnxConnectionError(
                        "Controller rejected the backup request (check the backup password requirements)"
                    )
                if resp.status != 200:
                    raise WiserKnxConnectionError(
                        f"Backup request to {kind_path} returned HTTP {resp.status}",
                        status=resp.status,
                    )
                return await resp.read()
        except TimeoutError as err:
            raise WiserKnxConnectionError(
                f"Backup request to {kind_path} timed out"
            ) from err
        except aiohttp.ClientError as err:
            # The exception text names the controller host; it reaches a state attribute and
            # the diagnostics download, so keep the class only.
            raise _connection_error(
                f"Backup request to {kind_path} failed: {type(err).__name__}", err
            ) from err

    async def write_datapoint_value(self, datapoint_id: str, value: Any) -> bool:
        """Write value to a datapoint using PUT /datapoints/values."""
        session = await self._get_session()
        auth = self._get_auth()
        headers = self._get_headers()
        timeout = aiohttp.ClientTimeout(total=8)

        url = f"{self.base_url}{self.api_base}/datapoints/values"
        val_str = format_datapoint_value(value)

        payload = {
            "data": [
                {
                    "id": datapoint_id,
                    "type": "datapoint",
                    "attributes": {
                        "value": val_str,
                    },
                }
            ]
        }

        try:
            async with session.put(
                url,
                json=payload,
                headers=headers,
                auth=auth,
                timeout=timeout,
            ) as resp:
                if resp.status in (200, 201, 202, 204):
                    return True
                if resp.status in (401, 403):
                    raise WiserKnxAuthError("Unauthorized writing datapoint value")
                _LOGGER.warning(
                    "Write datapoint %s returned status %s: %s",
                    datapoint_id,
                    resp.status,
                    await resp.text(),
                )
                return False
        except WiserKnxAuthError:
            raise
        except Exception as err:  # noqa: BLE001 - a write must report failure (False), never crash the service call
            _LOGGER.error("Error writing datapoint %s: %s", datapoint_id, err)
            return False
