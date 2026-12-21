"""CRUD on /api/part/ and /api/part/{id}/  (manual cases API-CRUD-*)."""
from helpers import rows
import pytest

from conftest import err_fields

FLAGS = ["active", "assembly", "component", "consumable", "is_template", "locked",
         "purchaseable", "salable", "testable", "trackable", "virtual"]


@pytest.mark.case("API-CRUD-01")
def test_create_minimal_part(api, make_part):
    r = make_part()
    body = r.json()
    assert body["pk"] and body["name"]
    got = api.get(f"part/{body['pk']}/")
    assert got.status_code == 200
    assert got.json()["name"] == body["name"]


@pytest.mark.case("API-CRUD-02")
def test_create_part_with_writable_fields(api, make_part, make_category, make_location, seq):
    cat = make_category().json()["pk"]
    loc = make_location().json()["pk"]
    payload = {
        "IPN": seq("ipn"), "description": "full payload", "keywords": "a b c",
        "link": "https://example.com/p", "units": "m", "revision": "A", "category": cat,
        "default_location": loc, "default_expiry": 30, "minimum_stock": 1.5, "maximum_stock": 9.5,
        "tags": ["qa", "full"],
    }
    body = make_part(**payload).json()
    for key, value in payload.items():
        if key == "tags":
            assert sorted(body[key]) == sorted(value)
        else:
            assert body[key] == value, key
    # NOTE: 'responsible' (an owner id) is not set here; covered only on request.


@pytest.mark.case("API-CRUD-03")
@pytest.mark.parametrize("flag", FLAGS)
def test_create_part_with_each_flag(make_part, flag):
    # 'consumable' parts and 'virtual' parts may have restrictions on instance level; the flag must round-trip.
    body = make_part(**{flag: True}).json()
    assert body[flag] is True


@pytest.mark.case("API-CRUD-04")
@pytest.mark.readonly
def test_read_only_fields_present_in_list_response(api):
    r = api.get("part/", params={"limit": 1})
    assert r.status_code == 200
    results = rows(r)
    if not results:
        pytest.skip("no parts on this instance")
    part = results[0]
    for key in ("pk", "full_name", "thumbnail", "starred", "creation_date", "in_stock"):
        assert key in part, key
    assert isinstance(part["pk"], int)


@pytest.mark.case("API-CRUD-04")
def test_read_only_fields_present_after_create(make_part, make_category):
    # category_name is derived from the category, so it is only present when the part has one.
    body = make_part(category=make_category().json()["pk"]).json()
    for key in ("pk", "full_name", "category_name", "starred", "thumbnail", "creation_date"):
        assert key in body, key


@pytest.mark.case("API-CRUD-09")
def test_retrieve_part(api, make_part):
    pk = make_part().json()["pk"]
    r = api.get(f"part/{pk}/")
    assert r.status_code == 200
    assert r.json()["pk"] == pk


@pytest.mark.case("API-CRUD-10")
@pytest.mark.verify
@pytest.mark.readonly
def test_retrieve_missing_part(api, observe):
    r = api.get("part/999999999/")
    assert observe("API-CRUD-10", r) in (404,)


@pytest.mark.case("API-CRUD-11")
def test_patch_description_leaves_other_fields(api, make_part):
    created = make_part(description="old", keywords="k").json()
    r = api.patch(f"part/{created['pk']}/", json={"description": "new"})
    assert r.status_code == 200
    body = r.json()
    assert body["description"] == "new"
    assert body["name"] == created["name"] and body["keywords"] == "k"


@pytest.mark.case("API-CRUD-12")
def test_toggle_active(api, make_part):
    pk = make_part().json()["pk"]
    for value in (False, True):
        r = api.patch(f"part/{pk}/", json={"active": value})
        assert r.status_code == 200 and r.json()["active"] is value
        assert api.get(f"part/{pk}/").json()["active"] is value


@pytest.mark.case("API-CRUD-13")
@pytest.mark.verify
def test_put_full_update(api, make_part, observe):
    created = make_part().json()
    payload = {"name": created["name"], "description": "put-updated"}
    r = api.put(f"part/{created['pk']}/", json=payload)
    observe("API-CRUD-13", r)
    assert r.status_code == 200
    assert r.json()["description"] == "put-updated"


@pytest.mark.case("API-CRUD-14")
@pytest.mark.verify
def test_put_without_name_rejected(api, make_part, observe):
    pk = make_part().json()["pk"]
    r = api.put(f"part/{pk}/", json={"description": "no name"})
    assert observe("API-CRUD-14", r) == 400
    assert "name" in err_fields(r)


@pytest.mark.case("API-CRUD-15")
@pytest.mark.verify
def test_delete_inactive_part(api, make_part, observe):
    pk = make_part().json()["pk"]
    assert api.patch(f"part/{pk}/", json={"active": False}).status_code == 200
    r = api.delete(f"part/{pk}/")
    assert observe("API-CRUD-15", r) == 204
    assert api.get(f"part/{pk}/").status_code == 404


@pytest.mark.case("API-CRUD-16")
@pytest.mark.verify
def test_delete_active_part_outcome_recorded(api, make_part, observe):
    pk = make_part().json()["pk"]
    r = api.delete(f"part/{pk}/")
    status = observe("API-CRUD-16", r, note="active part delete")
    assert status in (204, 400, 403, 409)
    # state must agree with the answer
    after = api.get(f"part/{pk}/").status_code
    assert after == (404 if status == 204 else 200)


@pytest.mark.case("API-CRUD-18")
@pytest.mark.verify
def test_delete_twice(api, make_part, observe):
    pk = make_part().json()["pk"]
    api.patch(f"part/{pk}/", json={"active": False})
    assert api.delete(f"part/{pk}/").status_code == 204
    assert observe("API-CRUD-18", api.delete(f"part/{pk}/")) == 404
