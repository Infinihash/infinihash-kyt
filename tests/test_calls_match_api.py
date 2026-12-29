"""0.2.2 could not create a webhook with its default event (422), and every
bulk call failed: wrong body field, no ids. Contract: KYT openapi.json."""
import pytest

from infinihash_kyt import KYT
from infinihash_kyt.client import WEBHOOK_EVENTS


class Resp:
    status_code, content, reason = 200, b"address,chain\\n", "OK"

    def json(self):
        return {"id": "s1", "status": "complete"}


@pytest.fixture
def api():
    c, calls = KYT(api_key="k"), []

    class S:
        def request(self, method, url, json=None, params=None, **kw):
            calls.append((method, url.split(".com")[1], json, params))
            return Resp()
    c._session = S()
    return c, calls


def test_webhook_default_event_is_one_the_api_accepts(api):
    c, calls = api
    c.webhooks.create("https://x.test")
    assert calls[0][2] == {"url": "https://x.test", "events": ["screening.high_risk"]}
    assert "screening.high_risk" in WEBHOOK_EVENTS and "high_risk_screening" not in WEBHOOK_EVENTS


def test_bulk_round_trip(api):
    c, calls = api
    c.bulk.screen([{"address": "a"}])
    c.bulk.status(["1", "2"])
    assert c.bulk.export(["1", "2"]).startswith("address,chain")
    assert calls[0][2] == {"items": [{"address": "a"}]}
    assert calls[1][3] == calls[2][3] == {"ids": "1,2"}


def test_transaction_and_monitor_bodies(api):
    c, calls = api
    c.screen.transaction("0xh", "base")
    c.monitor.register("0xa", webhook_url="https://x.test")
    assert calls[0][2] == {"type": "transaction", "value": "0xh", "chain": "base"}
    assert calls[1][2] == {"address": "0xa", "chain": "ethereum", "threshold": 50, "webhook_url": "https://x.test"}


def test_wait_polls_and_never_returns_an_unfinished_screen(api):
    c, _ = api
    assert c.screen.wait({"id": "s1", "status": "queued"}, interval=0)["status"] == "complete"
    c.screen.get = lambda i: {"id": i, "status": "queued"}
    with pytest.raises(TimeoutError):
        c.screen.wait({"id": "s1", "status": "queued"}, timeout=0, interval=0)


def test_travel_rule_field_names(api):
    c, calls = api
    c.travel_rule.check("0xa", "0xb", 5000)
    assert {"originator_address", "beneficiary_address", "amount_usd"} <= set(calls[0][2])
