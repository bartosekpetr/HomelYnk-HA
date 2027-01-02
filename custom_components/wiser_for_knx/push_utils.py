"""Pure helpers for the controller's HTTP callback channel (`POST /subscribe`).

No Home Assistant imports, so everything here is unit-tested. The Home
Assistant side - the webhook view, the subscription lifecycle and the watchdog -
is in `push.py`.

Every rule in this module is a measurement from `docs/controller-api.md` §3b,
not a reading of the vendor spec. The two that are easy to get wrong:

* the `X-Callback-Signature` is **base64 of the ASCII hex** of the HMAC, not
  base64 of the 32 raw digest bytes, so a verifier that base64-decodes the
  header and compares a digest never matches; and
* the `Date` header is inside the signed string and is **local time labelled
  `GMT`**, so it is fed back verbatim and is never parsed, re-rendered or used
  as a clock.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import re
import secrets
from typing import Any
from urllib.parse import urlsplit

# `meta.type` the controller requires in a subscribe body; all three meta fields
# (url, secret, type) are mandatory.
SUBSCRIBE_TYPE = "subscribe.datapoint"

# One callback carries exactly one datapoint, so a generous JSON:API envelope is
# a few hundred bytes. Anything past this is refused unread: the endpoint is
# unauthenticated (the controller cannot speak Home Assistant's auth) and the
# signature can only be checked after the whole body has been buffered.
MAX_CALLBACK_BODY = 65536


def generate_secret() -> str:
    """Return a fresh signing secret for one subscription.

    A new one per config entry and per re-assert. It is never the controller
    password and never anything else Home Assistant holds: the controller keeps
    it in plaintext in its Redis beside the callback URL, so anything with a
    root shell on the controller can read every secret it was ever given.
    """
    return secrets.token_urlsafe(32)


def split_callback_url(url: str) -> tuple[str, str]:
    """Return `(path, authority)` of a callback URL, as the signature needs them."""
    parts = urlsplit(url)
    return (parts.path or "/"), parts.netloc


def signature_message(
    path: str, authority: str, date_header: str, body: bytes
) -> bytes:
    """Return the exact byte string the controller signs.

    `"POST " + url.path + " HTTP/1.1" + url.authority + Date + str(len(body)) + body`,
    concatenated with no separators. Read off the delivery daemon's stripped
    LuaJIT bytecode instruction by instruction and then matched against live
    frames 2 of 2 exactly.

    `path` and `authority` come from the URL that was *registered* with the
    controller, not from the inbound request: the controller builds the string
    from the URL it was given, so a reverse proxy that rewrites `Host` cannot
    invalidate the signature.
    """
    return b"".join(
        (
            b"POST ",
            path.encode("utf-8"),
            b" HTTP/1.1",
            authority.encode("utf-8"),
            date_header.encode("utf-8"),
            str(len(body)).encode("ascii"),
            body,
        )
    )


def expected_signature(
    secret: str, path: str, authority: str, date_header: str, body: bytes
) -> str:
    """Return the `X-Callback-Signature` value a frame should carry.

    base64 of the lowercase hex digest: the controller's `hmacsha256` returns a
    64-character hex string and base64-encodes those characters.
    """
    digest = hmac.new(
        secret.encode("utf-8"),
        signature_message(path, authority, date_header, body),
        hashlib.sha256,
    ).hexdigest()
    return base64.b64encode(digest.encode("ascii")).decode("ascii")


def verify_callback_signature(
    secret: str | None,
    header: str | None,
    path: str,
    authority: str,
    date_header: str | None,
    body: bytes,
) -> bool:
    """Return True when `header` is the signature this body should carry.

    A valid signature proves only that the frame was not tampered with between
    the controller and here. It is not proof of origin - the secret is readable
    on the controller - so it must not authorise anything beyond "this
    datapoint's value is now X".
    """
    if not secret or not header or date_header is None:
        return False
    if len(body) > MAX_CALLBACK_BODY:
        return False
    # compare_digest raises TypeError on non-ASCII str; a bad header is a
    # rejected frame, not an exception.
    if not header.isascii():
        return False
    return hmac.compare_digest(
        header.strip(),
        expected_signature(secret, path, authority, date_header, body),
    )


def subscribe_body(
    datapoint_ids: list[str] | tuple[str, ...], url: str, secret: str
) -> dict[str, Any]:
    """Return the body of a `POST /subscribe` request."""
    return {
        "data": [{"id": dp_id, "type": "datapoint"} for dp_id in datapoint_ids],
        "meta": {"url": url, "secret": secret, "type": SUBSCRIBE_TYPE},
    }


def chunked(ids: list[str], size: int) -> list[list[str]]:
    """Split datapoint ids into subscribe-sized batches (never an empty batch)."""
    if size < 1:
        return [list(ids)] if ids else []
    return [ids[i : i + size] for i in range(0, len(ids), size)]


def parse_callback_body(raw: bytes) -> list[dict[str, Any]]:
    """Return `[{"id", "value", "timestamp"}]` from a callback body.

    JSON:API, one datapoint per POST in every frame measured, but a `data` list
    is accepted as well because the subscribe body is a list and the shape costs
    nothing to allow. `attributes.value` is always a string, in the same
    engineering units as `GET /datapoints` (`dpt.scaling` as a percent, enum
    members by name), which is why nothing here converts it: `datapoints.py`
    decodes both paths unchanged.

    An entry with no id, or with no `value` at all, carries no state and is
    dropped. Anything that is not the expected JSON shape yields an empty list
    rather than raising, because the caller's answer to a bad frame is to ignore
    it.
    """
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return []
    if not isinstance(payload, dict):
        return []
    data = payload.get("data")
    items = data if isinstance(data, list) else [data]
    values: list[dict[str, Any]] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        dp_id = item.get("id")
        attributes = item.get("attributes")
        if not isinstance(dp_id, str) or not dp_id:
            continue
        if not isinstance(attributes, dict) or "value" not in attributes:
            continue
        values.append(
            {
                "id": dp_id,
                "value": attributes.get("value"),
                "timestamp": attributes.get("timestamp"),
            }
        )
    return values


# The id is concatenated into a DELETE path, so only a plain token is trusted.
_SUBSCRIPTION_ID_RE = re.compile(r"[A-Za-z0-9._-]{1,64}")


def subscription_id_from_response(payload: Any) -> str | None:
    """Return the subscription id from a `POST /subscribe` response.

    🪤 **A 200 from this firmware does not contain a subscription object.**
    Measured against the live controller on 2026-11-28 with the exact body the
    integration sends: `data` is a list of **datapoint** rows, each carrying its
    own value, and the subscription id appears only inside

        data[n].relationships.datapointSubscription.links.related
            == "/subscriptions/<subscription-id>"

    So `data[0].id` is a **datapoint** id, and returning it - which is what this
    helper used to do - stored a plausible-looking UUID that no
    `DELETE /subscriptions/{id}` can ever match. That answers 404, which
    `async_delete_subscription` counts as success, so neither unload nor a
    re-assert ever removed a record and 25 of them accumulated against one
    installation.

    A row's `id` is therefore only trusted when the row says `type:
    "subscription"`, which is the shape the KNX spec describes and the earlier
    measurement write-up recorded; the related link is what this firmware
    actually answers. Neither present answers None, which the caller turns into
    a failure rather than a guess.
    """
    if not isinstance(payload, dict):
        return None
    data = payload.get("data")
    rows = data if isinstance(data, list) else [data]
    rows = [row for row in rows if isinstance(row, dict)]
    for row in rows:
        if row.get("type") == "subscription":
            sub_id = row.get("id")
            if isinstance(sub_id, str) and _SUBSCRIPTION_ID_RE.fullmatch(sub_id):
                return sub_id
    for row in rows:
        sub_id = _subscription_id_from_relationships(row)
        if sub_id:
            return sub_id
    return None


def _subscription_id_from_relationships(row: dict[str, Any]) -> str | None:
    """Return the subscription id a datapoint row links to, if it carries one."""
    relationships = row.get("relationships")
    if not isinstance(relationships, dict):
        return None
    for relationship in relationships.values():
        if not isinstance(relationship, dict):
            continue
        links = relationship.get("links")
        related = links.get("related") if isinstance(links, dict) else None
        if not isinstance(related, str) or "/subscriptions/" not in related:
            continue
        candidate = related.rstrip("/").rsplit("/", 1)[-1]
        if _SUBSCRIPTION_ID_RE.fullmatch(candidate):
            return candidate
    return None


def callback_path_matches(subscription: Any, path: str) -> bool:
    """Return True when a listed subscription points at our own callback path.

    Reconciliation matches on the **path**, which is derived from the config
    entry id and so is unique to this entry, and deliberately not on the
    authority: the case that leaves an orphan behind is exactly the one where
    Home Assistant's address changed, and an authority match would then miss it.
    Matching on the path also means one entry can never delete another's
    subscription.

    A record whose url this firmware does not report answers False - a
    subscription that cannot be identified is left alone rather than deleted on
    a guess.

    🪤 **The url is in `attributes`, not in `meta`.** Measured against
    `GET /subscriptions` on the live controller (2026-11-28): a listed record is
    `{"id", "type": "subscription", "meta": {"type": "subscribe.datapoint"},
    "attributes": {"url", "secret", "schneider:origin"}}` - so `meta` carries
    only the subscription *type* and reading the url from it answered None for
    every record, which made reconciliation a no-op and let orphans pile up
    unseen. `meta` is still read as a fallback, because that is the shape the
    spec describes.
    """
    if not isinstance(subscription, dict):
        return False
    url = None
    for section in ("attributes", "meta"):
        container = subscription.get(section)
        if isinstance(container, dict):
            candidate = container.get("url")
            if isinstance(candidate, str) and candidate:
                url = candidate
                break
    if url is None:
        return False
    try:
        return (urlsplit(url).path or "/") == path
    except ValueError:
        return False


#: Longest controller-supplied explanation kept in an entity attribute. The
#: measured one is 48 characters; this leaves room without letting a chatty
#: firmware turn a state attribute into a paragraph.
MAX_ERROR_DETAIL = 160


def safe_error_detail(payload: Any) -> str | None:
    """Return the controller's own one-line reason from a JSON:API error body.

    🪤 **A 5xx body is where this firmware explains itself, and it was being
    thrown away.** Measured 2026-11-29: `POST /subscribe` refused with

        {"errors": [{"title": "Blocket due consumed resources",
                     "detail": "There is too many subscriptions. Free some to
                                unblock",
                     "status": 503}]}

    - a complete diagnosis, in the response the code discarded while three
    rounds ranked guesses for what a bare `503` meant.

    `detail` is preferred over `title` because the measured `title` names a
    category and the `detail` names the fault. Anything carrying a scheme, an
    `@` or a bare IPv4 address is dropped rather than trimmed: this value
    reaches an entity attribute and a diagnostics download, both of which
    redact the controller's host everywhere else, so a firmware that quoted a
    url back at us must not be the one exception. Dropping loses a hint;
    trimming could leak an address.
    """
    if not isinstance(payload, dict):
        return None
    errors = payload.get("errors")
    if not isinstance(errors, list):
        return None
    for error in errors:
        if not isinstance(error, dict):
            continue
        for key in ("detail", "title"):
            value = error.get(key)
            if not isinstance(value, str):
                continue
            text = " ".join(value.split())
            if not text or len(text) > MAX_ERROR_DETAIL:
                continue
            if "://" in text or "@" in text or _HAS_IPV4.search(text):
                continue
            return text
    return None


#: A dotted quad anywhere in the string. Deliberately crude: this decides
#: whether to *drop* a diagnostic, so a false positive costs a hint and a false
#: negative could publish the controller's address.
_HAS_IPV4 = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")


#: The controller's own words for a full subscription list (measured 2026-11-29).
_CEILING_PHRASE = "too many subscriptions"


def is_subscription_ceiling(err: BaseException) -> bool:
    """True when a refused subscribe means the controller's list is full.

    A 503 has two meanings on current firmware: the measured "There is too many
    subscriptions. Free some to unblock" (a counted ceiling that only deleting
    records clears) and a plain "busy right now" that clears on its own. Only
    the controller's `detail` tells them apart, so a 503 without that sentence
    is treated as busy, never as a full list.
    """
    detail = getattr(err, "detail", None)
    return (
        getattr(err, "status", None) == 503
        and isinstance(detail, str)
        and _CEILING_PHRASE in detail.lower()
    )


def subscribe_failure_reason(err: BaseException) -> str:
    """Name a failed `POST /subscribe` in one line fit for an entity attribute.

    The exception class alone is what the first real-installation failure
    reported, and it was not enough: `WiserKnxServerError` says the controller
    answered 5xx without saying *which* 5xx, and 500, 503 and 504 point at
    different halves of the controller. The status is therefore included where
    the error carries one.

    The exception's **message** is deliberately left out: it names the
    controller's URL, and an entity attribute is read by anyone who can read
    the state machine and travels into a diagnostics download, which redacts
    the host everywhere else.

    The controller's own `detail` is appended where it sent one, because a
    status code identifies a layer and only the detail identifies the fault:
    the 503 that kept push down for two days meant "too many subscriptions",
    which no amount of reasoning about `503` would have produced. It has
    already passed `safe_error_detail`, so it carries no host.
    """
    name = type(err).__name__
    status = getattr(err, "status", None)
    detail = getattr(err, "detail", None)
    if status == 503 and not is_subscription_ceiling(err):
        # busy, not full: say so, so nobody goes deleting subscriptions
        busy = f"{name} (HTTP 503): controller busy, retrying"
        return f"{busy} - {detail}" if isinstance(detail, str) and detail else busy
    head = f"{name} (HTTP {status})" if isinstance(status, int) else name
    if isinstance(detail, str) and detail:
        return f"{head}: {detail}"
    return head
