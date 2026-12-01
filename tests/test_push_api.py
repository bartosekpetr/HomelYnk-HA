"""The subscribe and unsubscribe requests the push channel is made of."""

import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.wiser_for_knx.api import (
    WiserKnxAuthError,
    WiserKnxClient,
    WiserKnxConnectionError,
    WiserKnxServerError,
)
from custom_components.wiser_for_knx.push_utils import SUBSCRIBE_TYPE

URL = "http://192.168.1.x:8123/api/webhook/abc123"
SECRET = "not-a-real-secret"


def _client(session):
    return WiserKnxClient(
        host="192.168.1.x", username="admin", password="pw", session=session
    )


def _session(status=200, body=None, method="post"):
    session = MagicMock()
    session.closed = False
    response = MagicMock(status=status)
    response.json = AsyncMock(return_value=body)
    response.text = AsyncMock(return_value="")
    response.__aenter__ = AsyncMock(return_value=response)
    response.__aexit__ = AsyncMock(return_value=False)
    getattr(session, method).return_value = response
    return session


def test_subscribe_sends_the_measured_body_and_returns_the_id():
    session = _session(body={"data": {"id": "sub-1", "type": "subscription"}})
    client = _client(session)
    result = asyncio.run(client.async_subscribe_datapoints(["dp1", "dp2"], URL, SECRET))
    assert result == "sub-1"
    call = session.post.call_args
    assert call.args[0].endswith("/api/w4knx/3rdparty/v1/subscribe")
    body = call.kwargs["json"]
    assert body["data"] == [
        {"id": "dp1", "type": "datapoint"},
        {"id": "dp2", "type": "datapoint"},
    ]
    assert body["meta"] == {"url": URL, "secret": SECRET, "type": SUBSCRIBE_TYPE}


def test_subscribe_returns_the_id_from_the_measured_live_response():
    """🪤 A 200 from this firmware is a list of *datapoint* rows.

    Measured 2026-11-28 against the live controller with the exact body this
    client sends: the subscription id is only in the relationship link, and
    `data[0].id` is the first datapoint's id. Taking that one stored a UUID no
    `DELETE /subscriptions/{id}` could match, so records were never cleaned up.
    """
    session = _session(
        body={
            "data": [
                {
                    "type": "datapoint",
                    "id": "aaaa1111-2222-3333-4444-555555555555",
                    "attributes": {"value": "0"},
                    "relationships": {
                        "datapointSubscription": {
                            "links": {"related": "/subscriptions/cccc1111-2222"}
                        }
                    },
                }
            ]
        }
    )
    result = asyncio.run(
        _client(session).async_subscribe_datapoints(["dp1"], URL, SECRET)
    )
    assert result == "cccc1111-2222"


def test_subscribe_keeps_the_vendor_json_accept_header():
    """An `application/json`-only Accept earns a 406 on this surface."""
    session = _session(body={"data": {"id": "sub-1", "type": "subscription"}})
    asyncio.run(_client(session).async_subscribe_datapoints(["dp1"], URL, SECRET))
    headers = session.post.call_args.kwargs["headers"]
    assert "application/vnd.api+json" in headers["Accept"]


def test_subscribe_raises_when_no_id_comes_back():
    session = _session(body={"data": {}})
    with pytest.raises(WiserKnxConnectionError):
        asyncio.run(_client(session).async_subscribe_datapoints(["dp1"], URL, SECRET))


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        (401, WiserKnxAuthError),
        (403, WiserKnxAuthError),
        (500, WiserKnxServerError),
        (404, WiserKnxConnectionError),
        (400, WiserKnxConnectionError),
    ],
)
def test_subscribe_maps_failures_onto_the_client_exceptions(status, expected):
    session = _session(status=status, body={})
    with pytest.raises(expected):
        asyncio.run(_client(session).async_subscribe_datapoints(["dp1"], URL, SECRET))


def test_a_refusal_keeps_the_controllers_own_explanation():
    """🪤 The 503 that kept push down for two days said why, in its body.

    Measured on the live controller 2026-11-29 while 25 stale subscriptions
    were still registered. The body was being discarded, so the integration
    reported a bare `WiserKnxServerError` for a fault the controller had
    already named.
    """
    session = _session(
        status=503,
        body={
            "errors": [
                {
                    "detail": "There is too many subscriptions. Free some to unblock",
                    "title": "Blocket due consumed resources",
                    "status": 503,
                }
            ]
        },
    )

    with pytest.raises(WiserKnxServerError) as caught:
        asyncio.run(_client(session).async_subscribe_datapoints(["dp1"], URL, SECRET))

    assert caught.value.status == 503
    assert caught.value.detail == (
        "There is too many subscriptions. Free some to unblock"
    )


def test_an_unreadable_refusal_body_still_raises_on_the_status():
    """A body that is not JSON must not become the failure being reported."""
    session = _session(status=503, body=None)
    session.post.return_value.json = AsyncMock(side_effect=ValueError("not json"))

    with pytest.raises(WiserKnxServerError) as caught:
        asyncio.run(_client(session).async_subscribe_datapoints(["dp1"], URL, SECRET))

    assert caught.value.status == 503
    assert caught.value.detail is None


@pytest.mark.parametrize("status", [200, 202, 204, 404])
def test_delete_subscription_treats_an_absent_record_as_deleted(status):
    session = _session(status=status, method="delete")
    assert asyncio.run(_client(session).async_delete_subscription("sub-1")) is True
    assert session.delete.call_args.args[0].endswith("/subscriptions/sub-1")


def test_delete_subscription_reports_a_refusal():
    session = _session(status=409, method="delete")
    assert asyncio.run(_client(session).async_delete_subscription("sub-1")) is False


def test_delete_subscription_raises_on_bad_credentials():
    session = _session(status=401, method="delete")
    with pytest.raises(WiserKnxAuthError):
        asyncio.run(_client(session).async_delete_subscription("sub-1"))


def test_list_subscriptions_returns_the_records():
    session = _session(
        body={"data": [{"id": "sub-1", "meta": {"url": URL}}]}, method="get"
    )
    listed = asyncio.run(_client(session).async_list_subscriptions())
    assert listed == [{"id": "sub-1", "meta": {"url": URL}}]
    assert session.get.call_args.args[0].endswith("/subscriptions")


def test_backup_transport_error_does_not_carry_the_host():
    import aiohttp

    session = MagicMock()
    session.closed = False
    session.post.side_effect = aiohttp.ClientConnectionError(
        "Cannot connect to host 192.168.1.x:443 ssl:default"
    )
    with pytest.raises(WiserKnxConnectionError) as exc:
        asyncio.run(
            _client(session).async_get_backup("/scada-main/general/backup", "pw")
        )
    assert "192.168.1.x" not in str(exc.value)
    assert "ClientConnectionError" in str(exc.value)
