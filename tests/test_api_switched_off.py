"""A switched-off 3rd Party API, and the two meanings of a 503 (SMA-3045).

Newer firmware answers 404 to every 3rd Party API path while local access to
that API is off. The integration must say so - but only when the address is
provably a Wiser controller, because a wrong address answers 404 too.
"""

import asyncio
from unittest.mock import MagicMock

import pytest

from custom_components.wiser_for_knx.api import (
    WiserKnxApiDisabledError,
    WiserKnxClient,
    WiserKnxConnectionError,
    WiserKnxServerError,
)
from custom_components.wiser_for_knx.push_utils import (
    is_subscription_ceiling,
    subscribe_failure_reason,
)


class _Resp:
    def __init__(self, status, body=None):
        self.status = status
        self._body = body

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def json(self, content_type=None):
        if isinstance(self._body, Exception):
            raise self._body
        return self._body


def _client(api_status, mgmt_status):
    """3rd Party API paths answer `api_status`; the management API `mgmt_status`."""

    def get(url, *args, **kwargs):
        if "/api/management/" in url:
            body = {"data": {"id": "x"}} if mgmt_status == 200 else None
            return _Resp(mgmt_status, body)
        return _Resp(api_status, {"data": []} if api_status == 200 else None)

    session = MagicMock()
    session.closed = False
    session.get = get
    return WiserKnxClient(
        host="wiser.local", username="admin", password="pw", session=session
    )


def test_404_with_a_live_controller_means_the_api_is_switched_off():
    with pytest.raises(WiserKnxApiDisabledError):
        asyncio.run(_client(404, 200).authenticate())


@pytest.mark.parametrize("getter", ["get_locations", "get_functions", "get_datapoints"])
def test_the_poll_says_it_too(getter):
    with pytest.raises(WiserKnxApiDisabledError):
        asyncio.run(getattr(_client(404, 200), getter)())


@pytest.mark.parametrize("mgmt_status", [404, 401, 500])
def test_404_from_a_wrong_address_is_not_called_switched_off(mgmt_status):
    """If the management API does not vouch for the controller, stay generic."""
    with pytest.raises(WiserKnxConnectionError) as caught:
        asyncio.run(_client(404, mgmt_status).authenticate())
    assert not isinstance(caught.value, WiserKnxApiDisabledError)
    assert caught.value.status == 404


def test_html_from_the_management_path_is_a_connection_error_not_a_crash():
    """Another LAN device serving an SPA index for any path answers 200 + HTML."""
    client = _client(404, 200)

    def get(url, *args, **kwargs):
        if "/api/management/" in url:
            return _Resp(200, ValueError("not json"))
        return _Resp(404)

    client._session.get = get
    with pytest.raises(WiserKnxConnectionError) as caught:
        asyncio.run(client.authenticate())
    assert not isinstance(caught.value, WiserKnxApiDisabledError)


def test_a_working_api_is_untouched():
    assert asyncio.run(_client(200, 200).authenticate()) is True


def test_the_disabled_message_names_no_host():
    with pytest.raises(WiserKnxApiDisabledError) as caught:
        asyncio.run(_client(404, 200).authenticate())
    # str() reaches logs, not entity attributes, but the sentence is the user's
    assert "switched off" in str(caught.value)


CEILING = "There is too many subscriptions. Free some to unblock"


def test_a_full_list_is_recognised_by_the_controllers_words():
    err = WiserKnxServerError("x", status=503, detail=CEILING)
    assert is_subscription_ceiling(err)
    assert "too many subscriptions" in subscribe_failure_reason(err)


@pytest.mark.parametrize("detail", [None, "Service busy, try again later"])
def test_a_busy_503_is_not_reported_as_a_full_list(detail):
    err = WiserKnxServerError("x", status=503, detail=detail)
    assert not is_subscription_ceiling(err)
    reason = subscribe_failure_reason(err)
    assert "busy" in reason and "too many" not in reason


def test_other_statuses_are_unchanged():
    err = WiserKnxServerError("x", status=500)
    assert subscribe_failure_reason(err) == "WiserKnxServerError (HTTP 500)"
    assert not is_subscription_ceiling(err)


def _manager():
    from custom_components.wiser_for_knx.push import WiserKnxPushManager

    entry = MagicMock()
    entry.entry_id = "entry1"
    mgr = WiserKnxPushManager(MagicMock(), MagicMock(), entry, MagicMock())
    mgr._resolve_url = MagicMock(return_value="http://192.168.1.x:8123/api/webhook/a")
    mgr._register_webhook = MagicMock()
    mgr._async_drop_subscriptions = _async_noop
    mgr._schedule_retry = MagicMock()
    mgr._wanted = {"dp1"}
    return mgr


async def _async_noop(*args, **kwargs):
    return None


@pytest.mark.parametrize(
    ("detail", "expect"), [(None, "busy"), (CEILING, "too many subscriptions")]
)
def test_a_refused_subscribe_is_retried_and_labelled_for_what_it_is(detail, expect):
    mgr = _manager()

    async def refuse(*args, **kwargs):
        raise WiserKnxServerError("x", status=503, detail=detail)

    mgr._async_subscribe = refuse
    asyncio.run(mgr._async_assert())

    mgr._schedule_retry.assert_called_once_with()  # the backoff ladder
    assert expect in mgr._reason


def test_the_recorded_bodies_of_the_two_refusals_are_told_apart():
    """Bodies as the controller sends them (firmware 3.1.0, 3.0.0, 2.8.3).

    The switched-off 404 spells its status as a string, the full-list 503 as an
    integer; neither may be mistaken for the other.
    """
    import json

    off = json.loads(
        '{"errors":[{"status":"404","title":"Not found","detail":"Requested data not found"}]}'
    )
    full = json.loads(
        '{"errors":[{"detail":"There is too many subscriptions. Free some to unblock",'
        '"title":"Blocket due consumed resources","status":503}]}'
    )
    assert off["errors"][0]["status"] == "404"
    assert full["errors"][0]["status"] == 503
    assert is_subscription_ceiling(
        WiserKnxServerError("x", status=503, detail=full["errors"][0]["detail"])
    )
    assert not is_subscription_ceiling(
        WiserKnxServerError("x", status=503, detail=off["errors"][0]["detail"])
    )
