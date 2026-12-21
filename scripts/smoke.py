"""Live smoke test against the real upstream APIs.

Runs weekly in CI so we hear about upstream API changes before users do.
Each check prints a GitHub Actions annotation, so results show on the run page.
Exit code is non-zero if a core (no-key) check fails.
"""

from __future__ import annotations

import json
import sys
import urllib.request

from ukcivic import Client

client = Client(sandbox=True, retries=2)
failures = 0


def note(title: str, msg: str, level: str = "notice") -> None:
    msg = msg.replace("\n", " ")[:900]
    print(f"::{level} title={title}::{msg}")


def check(title: str, core: bool, fn) -> None:
    global failures
    try:
        note(title, fn())
    except Exception as exc:  # noqa: BLE001 - we want every failure reported
        note(title, f"{type(exc).__name__}: {exc}", "error" if core else "warning")
        if core:
            failures += 1


def area():
    a = client.area("SW1A 1AA")
    assert a.constituency and a.local_authority and a.ward, a
    return json.dumps(a.to_dict())


def mp():
    m = client.mp("SW1A 1AA")
    assert m.name and m.party, m
    return json.dumps(m.to_dict())


def bulk():
    out = client.areas(["M1 1AE", "EH1 2NG", "CF10 1EP", "BT1 5GS"])
    return json.dumps({k: (v.constituency, v.local_authority) if v else None for k, v in out.items()})


def mp_scotland_wales():
    return "; ".join(f"{p}: {client.mp(p).name}" for p in ["EH1 2NG", "CF10 1EP"])


def ballots_sandbox():
    bs = client.ballots("AA1 4AA")
    return json.dumps([(b.poll_date, b.title, b.cancelled, len(b.candidates)) for b in bs])


def foi():
    b = client.foi_body("westminster_city_council")
    return json.dumps(b.to_dict())


def foi_search():
    url = client.foi.search_url("Westminster")
    req = urllib.request.Request(url, headers={"User-Agent": "ukcivic-smoke"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return f"{r.status} {url}"


def profile():
    p = client.profile("SW1A 1AA")
    return json.dumps({"mp": p.mp and p.mp.name, "errors": p.errors, "sources": p.sources})


check("postcodes.io area", True, area)
check("Parliament MP", True, mp)
check("postcodes.io bulk", True, bulk)
check("MP Scotland and Wales", True, mp_scotland_wales)
check("profile", True, profile)
check("Democracy Club sandbox", False, ballots_sandbox)
check("WhatDoTheyKnow body", False, foi)
check("WhatDoTheyKnow search URL", False, foi_search)

sys.exit(1 if failures else 0)
