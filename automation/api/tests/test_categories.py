"""Part categories  (manual cases API-CAT-*)."""
from helpers import rows
import pytest

from conftest import CATEGORY_DELETE_BODY, err_fields


@pytest.mark.case("API-CAT-01")
def test_create_top_level(make_category):
    body = make_category().json()
    assert body["pk"] and not body["parent"]
    assert {"level", "pathstring", "part_count"} <= set(body)


@pytest.mark.case("API-CAT-02")
def test_create_subcategory(api, make_category):
    parent = make_category().json()
    child = make_category(parent=parent["pk"]).json()
    assert child["parent"] == parent["pk"]
    assert parent["name"] in child["pathstring"]
    assert api.get(f"part/category/{parent['pk']}/").json()["subcategories"] == 1


@pytest.mark.case("API-CAT-03")
def test_create_all_writable_fields(make_category, make_location, seq):
    loc = make_location().json()["pk"]
    payload = {"description": "d", "default_keywords": "k1 k2", "icon": "ti:box:outline", "default_location": loc,
               "structural": True}
    body = make_category(**payload).json()
    for k, v in payload.items():
        assert body[k] == v, k


@pytest.mark.case("API-CAT-04")
@pytest.mark.parametrize("payload", [{}, {"name": ""}], ids=["missing", "empty"])
def test_name_required(api, payload):
    r = api.post("part/category/", json=payload)
    assert r.status_code == 400 and "name" in err_fields(r)


@pytest.mark.case("API-CAT-05")
@pytest.mark.parametrize("field,limit", [("name", 100), ("description", 250), ("default_keywords", 250)])
@pytest.mark.parametrize("delta,ok", [(0, True), (1, False)], ids=["at-limit", "one-over"])
def test_length_boundaries(api, cleanup, seq, field, limit, delta, ok):
    value = "z" * (limit + delta)
    payload = {"name": seq("c")[:90], field: value}
    if field == "name":
        # Unique name of exactly the requested length, so a repeated run never meets a leftover record.
        payload["name"] = (seq("c") + "-" + "z" * (limit + delta))[:limit + delta]
    r = api.post("part/category/", json=payload)
    if r.status_code == 201:
        cleanup.append(("category", r.json()["pk"]))
    assert (r.status_code == 201) is ok, f"{field} length {limit + delta}: {r.status_code} {r.text[:300]}"
    if not ok:
        assert field in err_fields(r)


@pytest.mark.case("API-CAT-06")
@pytest.mark.parametrize("field,value", [("pk", 424242), ("level", 9), ("pathstring", "forced"), ("part_count", 77)])
def test_read_only_ignored(api, make_category, field, value):
    created = make_category().json()
    r = api.patch(f"part/category/{created['pk']}/", json={field: value})
    assert r.status_code in (200, 400)
    # A read-only field must not take the value that was sent (create-time and read-time values can differ,
    # for example part_count is absent on create and 0 on read, so compare with the sent value).
    assert api.get(f"part/category/{created['pk']}/").json()[field] != value


@pytest.mark.case("API-CAT-07")
def test_retrieve_with_path_detail(api, make_category):
    parent = make_category().json()
    child = make_category(parent=parent["pk"]).json()
    on = api.get(f"part/category/{child['pk']}/", params={"path_detail": "true"})
    assert on.status_code == 200 and "path" in on.json()
    off = api.get(f"part/category/{child['pk']}/", params={"path_detail": "false"})
    assert off.status_code == 200


@pytest.mark.case("API-CAT-08")
@pytest.mark.verify
@pytest.mark.readonly
def test_retrieve_missing(api, observe):
    assert observe("API-CAT-08", api.get("part/category/999999999/")) == 404


@pytest.mark.case("API-CAT-09")
def test_patch_and_put(api, make_category):
    c = make_category().json()
    assert api.patch(f"part/category/{c['pk']}/", json={"description": "p"}).json()["description"] == "p"
    r = api.put(f"part/category/{c['pk']}/", json={"name": c["name"], "description": "q"})
    assert r.status_code == 200 and r.json()["description"] == "q"


@pytest.mark.case("API-CAT-10")
def test_delete_empty(api, make_category):
    pk = make_category().json()["pk"]
    r = api.delete(f"part/category/{pk}/", json=CATEGORY_DELETE_BODY)
    assert r.status_code == 204, r.text[:300]
    assert api.get(f"part/category/{pk}/").status_code == 404


@pytest.mark.case("API-CAT-11")
@pytest.mark.verify
def test_delete_with_parts_and_children(api, make_category, make_part, observe):
    parent = make_category().json()
    child = make_category(parent=parent["pk"]).json()
    part = make_part(category=parent["pk"]).json()
    r = api.delete(f"part/category/{parent['pk']}/", json=CATEGORY_DELETE_BODY)
    observe("API-CAT-11", r)
    assert r.status_code in (204, 400, 409)
    # nothing is silently lost: the part must still exist whatever the outcome
    assert api.get(f"part/{part['pk']}/").status_code == 200
    assert api.get(f"part/category/{child['pk']}/").status_code in (200, 404)


@pytest.mark.case("API-CAT-12")
@pytest.mark.parametrize("variant", ["name", "parent", "top_level", "cascade", "search", "limit_offset", "ordering"])
def test_list_filters(api, make_category, seq, variant):
    parent = make_category().json()
    child = make_category(parent=parent["pk"]).json()
    if variant == "name":
        r = api.get("part/category/", params={"name": child["name"]})
        assert [c["pk"] for c in rows(r)] == [child["pk"]]
    elif variant == "parent":
        r = api.get("part/category/", params={"parent": parent["pk"], "cascade": "false"})
        assert [c["pk"] for c in rows(r)] == [child["pk"]]
    elif variant == "top_level":
        r = api.get("part/category/", params={"top_level": "true", "search": parent["name"]})
        assert parent["pk"] in [c["pk"] for c in rows(r)]
        assert child["pk"] not in [c["pk"] for c in rows(r)]
    elif variant == "cascade":
        r = api.get("part/category/", params={"parent": parent["pk"], "cascade": "true"})
        assert child["pk"] in [c["pk"] for c in rows(r)]
    elif variant == "search":
        r = api.get("part/category/", params={"search": child["name"]})
        assert child["pk"] in [c["pk"] for c in rows(r)]
    elif variant == "limit_offset":
        r = api.get("part/category/", params={"limit": 1, "offset": 0})
        assert r.status_code == 200 and len(rows(r)) <= 1
    else:
        asc = api.get("part/category/", params={"ordering": "name", "search": parent["name"]})
        desc = api.get("part/category/", params={"ordering": "-name", "search": parent["name"]})
        assert asc.status_code == desc.status_code == 200
        assert [c["pk"] for c in rows(asc)] == [c["pk"] for c in reversed(rows(desc))]


@pytest.mark.case("API-CAT-13")
@pytest.mark.verify
@pytest.mark.readonly
def test_tree_endpoint(api, observe):
    r = api.get("part/category/tree/")
    assert observe("API-CAT-13", r) == 200


@pytest.mark.case("API-CAT-14")
@pytest.mark.verify
def test_moving_updates_path(api, make_category, observe):
    a = make_category().json()
    b = make_category().json()
    r = api.patch(f"part/category/{b['pk']}/", json={"parent": a["pk"]})
    observe("API-CAT-14", r)
    assert r.status_code == 200
    assert a["name"] in api.get(f"part/category/{b['pk']}/").json()["pathstring"]


@pytest.mark.case("API-CAT-15")
@pytest.mark.verify
def test_no_cycle(api, make_category, observe):
    a = make_category().json()
    b = make_category(parent=a["pk"]).json()
    self_parent = api.patch(f"part/category/{a['pk']}/", json={"parent": a["pk"]})
    desc_parent = api.patch(f"part/category/{a['pk']}/", json={"parent": b["pk"]})
    observe("API-CAT-15", self_parent, note="self")
    observe("API-CAT-15", desc_parent, note="descendant")
    assert self_parent.status_code == 400 and desc_parent.status_code == 400


@pytest.mark.case("API-CAT-16")
def test_structural_refuses_parts(api, make_category, seq):
    cat = make_category(structural=True).json()["pk"]
    r = api.post("part/", json={"name": seq("p"), "category": cat})
    assert r.status_code == 400 and "category" in err_fields(r)


@pytest.mark.case("API-CAT-17")
def test_counters(api, make_category, make_part):
    cat = make_category().json()["pk"]
    make_category(parent=cat)
    p = make_part(category=cat).json()["pk"]
    got = api.get(f"part/category/{cat}/").json()
    assert got["part_count"] == 1 and got["subcategories"] == 1
    api.patch(f"part/{p}/", json={"category": None})
    assert api.get(f"part/category/{cat}/").json()["part_count"] == 0


@pytest.mark.case("API-CAT-05")
@pytest.mark.parametrize("icon,ok", [("ti:box:outline", True), ("ti:not-a-real-icon-name:outline", False),
                                     ("fas fa-box", False), ("a" * 101, False)],
                         ids=["valid", "unknown-name", "wrong-format", "over-length"])
def test_icon_is_validated_against_the_icon_set(api, cleanup, seq, icon, ok):
    # The icon is checked against the real icon packs, so the 100-character limit cannot be reached with a
    # valid icon; what can be tested is format and name validation.
    r = api.post("part/category/", json={"name": seq("icon"), "icon": icon})
    if r.status_code == 201:
        cleanup.append(("category", r.json()["pk"]))
    assert (r.status_code == 201) is ok, f"{icon[:30]}: {r.status_code} {r.text[:200]}"
    if not ok:
        assert "_icon" in err_fields(r) or "icon" in err_fields(r)
