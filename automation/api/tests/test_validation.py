"""Field-level validation on POST/PATCH /api/part/  (manual cases API-VAL-*). Limits come from the Part schema."""
import pytest

from conftest import err_fields


def post(api, cleanup, payload):
    r = api.post("part/", json=payload)
    if r.status_code == 201:
        cleanup.append(("part", r.json()["pk"]))
    return r


@pytest.mark.case("API-VAL-01")
@pytest.mark.parametrize("payload", [{}, {"name": ""}, {"name": None}], ids=["missing", "empty", "null"])
def test_name_required(api, cleanup, payload):
    r = post(api, cleanup, payload)
    assert r.status_code == 400
    assert "name" in err_fields(r)


BOUNDS = [
    ("name", 100), ("IPN", 100), ("description", 250), ("keywords", 250), ("revision", 100),
]


@pytest.mark.case("API-VAL-02", "API-VAL-03", "API-VAL-04", "API-VAL-05", "API-VAL-06")
@pytest.mark.parametrize("field,limit", BOUNDS)
@pytest.mark.parametrize("delta,ok", [(0, True), (1, False)], ids=["at-limit", "one-over"])
def test_max_length_boundaries(api, cleanup, seq, field, limit, delta, ok):
    value = ("x" * (limit + delta))
    payload = {"name": seq("len"), field: value}
    if field == "name":
        payload["name"] = (seq("len") + "-" + "n" * limit)[:limit + delta]
        value = payload["name"]
    r = post(api, cleanup, payload)
    if ok:
        assert r.status_code == 201, r.text[:200]
        assert r.json()[field] == value
    else:
        assert r.status_code == 400
        assert field in err_fields(r)


@pytest.mark.case("API-VAL-07")
@pytest.mark.verify
@pytest.mark.parametrize("units,ok", [("m", True), ("kg", True), ("x" * 21, False), ("foo", False)])
def test_units(api, cleanup, seq, units, ok, observe):
    r = post(api, cleanup, {"name": seq("u"), "units": units})
    observe("API-VAL-07", r, note=units[:25])
    assert (r.status_code == 201) is ok


@pytest.mark.case("API-VAL-08")
@pytest.mark.parametrize("link,ok", [("https://example.com/x", True), ("", True), ("not a url", False),
                                     ("https://example.com/" + "a" * 2000, False)])
def test_link(api, cleanup, seq, link, ok):
    r = post(api, cleanup, {"name": seq("l"), "link": link})
    assert (r.status_code == 201) is ok
    if not ok:
        assert "link" in err_fields(r)


@pytest.mark.case("API-VAL-09")
@pytest.mark.parametrize("value,ok", [(-1, False), (0, True), (1, True)])
def test_default_expiry(api, cleanup, seq, value, ok):
    r = post(api, cleanup, {"name": seq("e"), "default_expiry": value})
    assert (r.status_code == 201) is ok


@pytest.mark.case("API-VAL-10")
@pytest.mark.verify
@pytest.mark.parametrize("value,ok", [(0, True), (10.5, True), ("abc", False)])
def test_minimum_stock(api, cleanup, seq, value, ok, observe):
    r = post(api, cleanup, {"name": seq("s"), "minimum_stock": value})
    observe("API-VAL-10", r, note=str(value))
    assert (r.status_code == 201) is ok


@pytest.mark.case("API-VAL-10")
@pytest.mark.verify
def test_negative_minimum_stock_recorded(api, cleanup, seq, observe):
    observe("API-VAL-10", post(api, cleanup, {"name": seq("s"), "minimum_stock": -1}), note="negative")


@pytest.mark.case("API-VAL-11")
@pytest.mark.parametrize("field", ["category", "default_location", "keywords", "units", "variant_of", "revision_of"])
def test_nullable_fields_accept_null(api, make_part, field):
    pk = make_part().json()["pk"]
    r = api.patch(f"part/{pk}/", json={field: None})
    assert r.status_code == 200, r.text[:200]
    assert r.json()[field] in (None, "")


@pytest.mark.case("API-VAL-12")
@pytest.mark.parametrize("field", ["name", "description"])
def test_non_nullable_rejects_null(api, make_part, field):
    pk = make_part().json()["pk"]
    r = api.patch(f"part/{pk}/", json={field: None})
    assert r.status_code == 400
    assert field in err_fields(r)


@pytest.mark.case("API-VAL-13")
@pytest.mark.verify
@pytest.mark.parametrize("field,value", [("active", "yes please"), ("category", "abc"), ("tags", "not-a-list"),
                                         ("default_expiry", "soon")])
def test_wrong_types(api, cleanup, seq, field, value, observe):
    r = post(api, cleanup, {"name": seq("t"), field: value})
    assert observe("API-VAL-13", r, note=f"{field}={value!r}") == 400
    assert field in err_fields(r)


@pytest.mark.case("API-VAL-14")
@pytest.mark.parametrize("field,value", [("pk", 987654), ("full_name", "forced"),
                                         ("creation_date", "1999-01-01")])
def test_read_only_fields_not_writable(api, make_part, field, value):
    created = make_part().json()
    r = api.patch(f"part/{created['pk']}/", json={field: value})
    assert r.status_code in (200, 400)
    after = api.get(f"part/{created['pk']}/").json()
    assert after[field] == created[field]


@pytest.mark.case("API-VAL-15")
def test_write_only_fields_not_returned(make_part):
    body = make_part(copy_category_parameters=True).json()
    for field in ("copy_category_parameters", "duplicate", "initial_stock", "initial_supplier", "existing_image"):
        assert field not in body, field


@pytest.mark.case("API-VAL-16")
@pytest.mark.verify
def test_unknown_field_ignored(api, cleanup, seq, observe):
    r = post(api, cleanup, {"name": seq("u"), "foo": "bar"})
    observe("API-VAL-16", r)
    assert r.status_code == 201 and "foo" not in r.json()


@pytest.mark.case("API-VAL-17")
@pytest.mark.parametrize("tags", [["a", "b"], []])
def test_tags(make_part, tags):
    body = make_part(tags=tags).json()
    assert sorted(body["tags"]) == sorted(tags)


@pytest.mark.case("API-VAL-18", "API-EDGE-14")
@pytest.mark.verify
@pytest.mark.parametrize("text", ["Résistance µΩ", "部品 ✓", "O'Reilly \"quoted\"", "<script>alert(1)</script>",
                                  "x'; DROP TABLE part_part;--"])
def test_unicode_and_injection_strings_stored_as_text(api, cleanup, seq, text, observe):
    # Observed in the first run: a description containing HTML tags is rejected with a 400
    # ("Remove HTML tags from this value"). Plain text, quotes and SQL-like text must be stored unchanged.
    r = post(api, cleanup, {"name": seq("txt"), "description": text})
    observe("API-VAL-18", r, note=text[:30])
    if "<" in text:
        assert r.status_code == 400 and "description" in err_fields(r)
    else:
        assert r.status_code == 201, r.text[:200]
        got = api.get(f"part/{r.json()['pk']}/").json()
        assert got["description"] == text


@pytest.mark.case("API-VAL-19")
@pytest.mark.verify
def test_surrounding_spaces(api, cleanup, seq, observe):
    name = seq("sp")
    r = post(api, cleanup, {"name": f"  {name}  "})
    observe("API-VAL-19", r)
    assert r.status_code == 201 and r.json()["name"].strip() == name


@pytest.mark.case("API-VAL-14")
@pytest.mark.verify
def test_starred_is_a_subscription_flag(api, make_part, observe):
    # `starred` is computed for the current user, but PATCH accepts it and subscribes or unsubscribes the user.
    pk = make_part().json()["pk"]
    on = api.patch(f"part/{pk}/", json={"starred": True})
    observe("API-VAL-14", on, note="starred=true")
    assert on.status_code == 200 and api.get(f"part/{pk}/").json()["starred"] is True
    off = api.patch(f"part/{pk}/", json={"starred": False})
    assert off.status_code == 200 and api.get(f"part/{pk}/").json()["starred"] is False
