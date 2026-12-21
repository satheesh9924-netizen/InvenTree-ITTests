"""Additional list filters, secondary endpoints and a concurrency check."""
from helpers import rows, total
import concurrent.futures

import datetime

import pytest


@pytest.mark.case("API-LIST-13")
def test_variant_filters(api, make_part):
    tpl = make_part(is_template=True).json()["pk"]
    var = make_part(variant_of=tpl).json()["pk"]
    kids = {p["pk"] for p in rows(api.get("part/", params={"variant_of": tpl}))}
    assert kids == {var}
    assert var in {p["pk"] for p in rows(api.get("part/", params={"is_variant": "true", "variant_of": tpl}))}
    assert tpl not in {p["pk"] for p in rows(api.get("part/", params={"is_variant": "true"}))}


@pytest.mark.case("API-LIST-15")
@pytest.mark.verify
def test_created_after_before(api, make_part, observe):
    part = make_part().json()
    day = api.get(f"part/{part['pk']}/").json()["creation_date"]
    # The filters are strict (greater than / less than a date), so a part created today is not returned for today.
    same = api.get("part/", params={"created_after": day, "limit": 1000})
    observe("API-LIST-15", same, note=f"created_after={day} (same day)")
    assert part["pk"] not in {p["pk"] for p in rows(same)}
    yesterday = (datetime.date.fromisoformat(day) - datetime.timedelta(days=1)).isoformat()
    tomorrow = (datetime.date.fromisoformat(day) + datetime.timedelta(days=1)).isoformat()
    after = api.get("part/", params={"created_after": yesterday, "limit": 1000})
    before = api.get("part/", params={"created_before": tomorrow, "limit": 1000})
    assert part["pk"] in {p["pk"] for p in rows(after)}
    assert part["pk"] in {p["pk"] for p in rows(before)}
    far = api.get("part/", params={"created_after": "2999-01-01"})
    assert total(far) == 0


@pytest.mark.case("API-LIST-16")
def test_exclude_id(api, make_part, prefix):
    a, b = make_part().json()["pk"], make_part().json()["pk"]
    r = api.get("part/", params={"exclude_id": f"{a}", "limit": 1000, "ordering": "-id"})
    got = {p["pk"] for p in rows(r)}
    assert a not in got and b in got


@pytest.mark.case("API-CRUD-21")
@pytest.mark.verify
def test_secondary_endpoints(api, make_part, observe):
    pk = make_part(assembly=True, trackable=True).json()["pk"]
    for path in (f"part/{pk}/requirements/", f"part/{pk}/serial-numbers/", f"part/{pk}/bom-validate/"):
        r = api.get(path)
        observe("API-CRUD-21", r, note=path)
        assert r.status_code == 200, path


@pytest.mark.case("API-REL-07")
def test_category_default_location_exposed(api, make_category, make_location, make_part):
    loc = make_location().json()["pk"]
    cat = make_category(default_location=loc).json()["pk"]
    part = make_part(category=cat).json()
    got = api.get(f"part/{part['pk']}/").json()
    assert got.get("category_default_location") == loc


@pytest.mark.case("API-EDGE-13")
@pytest.mark.verify
def test_parallel_duplicate_creates(api, cleanup, seq, observe):
    payload = {"name": seq("race"), "revision": "A"}
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: api.post("part/", json=payload), range(2)))
    for r in results:
        if r.status_code == 201:
            cleanup.append(("part", r.json()["pk"]))
    codes = sorted(r.status_code for r in results)
    observe("API-EDGE-13", results[0], note=f"codes={codes}")
    bodies = [(r.status_code, r.text[:300]) for r in results if r.status_code >= 500]
    assert codes.count(201) == 1 and 400 in codes, f"codes={codes}; server-error bodies={bodies}"
