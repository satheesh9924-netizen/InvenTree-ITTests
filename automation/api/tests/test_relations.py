"""Relational integrity  (manual cases API-REL-*)."""
import pytest

from conftest import err_fields


@pytest.mark.case("API-REL-01")
def test_assign_category_on_create(api, make_category, make_part):
    cat = make_category().json()
    part = make_part(category=cat["pk"]).json()
    assert part["category"] == cat["pk"] and part["category_name"] == cat["name"]
    assert api.get(f"part/category/{cat['pk']}/").json()["part_count"] == 1


@pytest.mark.case("API-REL-02")
@pytest.mark.verify
def test_assign_missing_category(api, cleanup, seq, observe):
    r = api.post("part/", json={"name": seq("p"), "category": 999999999})
    assert observe("API-REL-02", r) == 400 and "category" in err_fields(r)


@pytest.mark.case("API-REL-03", "API-REL-04")
def test_move_and_clear_category(api, make_category, make_part):
    a, b = make_category().json()["pk"], make_category().json()["pk"]
    pk = make_part(category=a).json()["pk"]
    assert api.patch(f"part/{pk}/", json={"category": b}).json()["category"] == b
    assert api.get(f"part/category/{a}/").json()["part_count"] == 0
    assert api.get(f"part/category/{b}/").json()["part_count"] == 1
    assert api.patch(f"part/{pk}/", json={"category": None}).json()["category"] is None


@pytest.mark.case("API-REL-05")
def test_valid_default_location(api, make_part, make_location):
    loc = make_location().json()["pk"]
    pk = make_part().json()["pk"]
    r = api.patch(f"part/{pk}/", json={"default_location": loc})
    assert r.status_code == 200 and r.json()["default_location"] == loc


@pytest.mark.case("API-REL-06")
@pytest.mark.verify
def test_missing_default_location(api, make_part, observe):
    pk = make_part().json()["pk"]
    r = api.patch(f"part/{pk}/", json={"default_location": 999999999})
    assert observe("API-REL-06", r) == 400 and "default_location" in err_fields(r)


@pytest.mark.case("API-REL-08")
@pytest.mark.verify
def test_supplier_linkage(api, make_part, make_company, cleanup, observe):
    part = make_part(purchaseable=True).json()["pk"]
    supplier = make_company().json()["pk"]
    r = api.post("company/part/", json={"part": part, "supplier": supplier, "SKU": f"SKU-{part}"})
    observe("API-REL-08", r)
    assert r.status_code == 201, r.text[:300]
    listed = api.get("company/part/", params={"part": part}).json()
    items = listed["results"] if isinstance(listed, dict) else listed
    assert [i["supplier"] for i in items] == [supplier]
    api.delete(f"company/part/{r.json()['pk']}/")


@pytest.mark.case("API-REL-09")
@pytest.mark.verify
def test_supplier_part_on_non_purchaseable(api, make_part, make_company, observe):
    part = make_part(purchaseable=False).json()["pk"]
    supplier = make_company().json()["pk"]
    r = api.post("company/part/", json={"part": part, "supplier": supplier, "SKU": f"SKU-{part}"})
    observe("API-REL-09", r)
    if r.status_code == 201:
        api.delete(f"company/part/{r.json()['pk']}/")


@pytest.mark.case("API-REL-10")
@pytest.mark.verify
def test_delete_part_with_supplier_part(api, make_part, make_company, observe):
    part = make_part(purchaseable=True).json()["pk"]
    supplier = make_company().json()["pk"]
    sp = api.post("company/part/", json={"part": part, "supplier": supplier, "SKU": f"SKU-{part}"})
    if sp.status_code != 201:
        pytest.skip(f"supplier part could not be created: {sp.status_code}")
    api.patch(f"part/{part}/", json={"active": False})
    r = api.delete(f"part/{part}/")
    observe("API-REL-10", r)
    assert r.status_code in (204, 400, 409)


@pytest.mark.case("API-REL-11")
def test_variant_of_template(api, make_part):
    tpl = make_part(is_template=True).json()["pk"]
    var = make_part(variant_of=tpl).json()
    assert var["variant_of"] == tpl


@pytest.mark.case("API-REL-12")
@pytest.mark.verify
def test_variant_of_non_template(api, make_part, observe):
    plain = make_part().json()["pk"]
    r = api.post("part/", json={"name": "x-never-created", "variant_of": plain})
    if r.status_code == 201:
        api.patch(f"part/{r.json()['pk']}/", json={"active": False})
        api.delete(f"part/{r.json()['pk']}/")
    assert observe("API-REL-12", r) == 400


@pytest.mark.case("API-REL-13")
@pytest.mark.verify
@pytest.mark.parametrize("target", ["self", "missing"])
def test_variant_of_self_or_missing(api, make_part, target, observe):
    pk = make_part(is_template=True).json()["pk"]
    r = api.patch(f"part/{pk}/", json={"variant_of": pk if target == "self" else 999999999})
    assert observe("API-REL-13", r, note=target) == 400


@pytest.mark.case("API-REL-14")
@pytest.mark.verify
def test_revision_of_another_part(api, make_part, observe):
    base = make_part(revision="A").json()
    rev = api.post("part/", json={"name": base["name"], "revision_of": base["pk"], "revision": "B"})
    observe("API-REL-14", rev)
    assert rev.status_code == 201, rev.text[:300]
    api.patch(f"part/{rev.json()['pk']}/", json={"active": False})
    pk = rev.json()["pk"]
    assert rev.json()["revision_of"] == base["pk"] and rev.json()["revision"] == "B"
    assert api.get(f"part/{base['pk']}/").json()["revision_count"] >= 1
    api.delete(f"part/{pk}/")


@pytest.mark.case("API-REL-15")
@pytest.mark.verify
def test_revision_of_itself(api, make_part, observe):
    pk = make_part(revision="A").json()["pk"]
    assert observe("API-REL-15", api.patch(f"part/{pk}/", json={"revision_of": pk})) == 400


@pytest.mark.case("API-REL-16")
@pytest.mark.verify
def test_duplicate_revision_code(api, make_part, cleanup, observe):
    base = make_part(revision="A").json()
    first = api.post("part/", json={"name": base["name"], "revision_of": base["pk"], "revision": "B"})
    if first.status_code != 201:
        pytest.skip(f"first revision not accepted: {first.status_code} {first.text[:120]}")
    cleanup.append(("part", first.json()["pk"]))
    second = api.post("part/", json={"name": base["name"], "revision_of": base["pk"], "revision": "B"})
    if second.status_code == 201:
        cleanup.append(("part", second.json()["pk"]))
    assert observe("API-REL-16", second) == 400


@pytest.mark.case("API-REL-17")
@pytest.mark.verify
def test_revision_of_template(api, make_part, cleanup, observe):
    tpl = make_part(is_template=True).json()
    r = api.post("part/", json={"name": tpl["name"], "revision_of": tpl["pk"], "revision": "B"})
    if r.status_code == 201:
        cleanup.append(("part", r.json()["pk"]))
    assert observe("API-REL-17", r) == 400


@pytest.mark.case("API-REL-18")
@pytest.mark.verify
def test_revision_of_a_revision(api, make_part, cleanup, observe):
    base = make_part(revision="A").json()
    first = api.post("part/", json={"name": base["name"], "revision_of": base["pk"], "revision": "B"})
    if first.status_code != 201:
        pytest.skip(f"first revision not accepted: {first.status_code}")
    cleanup.append(("part", first.json()["pk"]))
    r = api.post("part/", json={"name": base["name"], "revision_of": first.json()["pk"], "revision": "C"})
    if r.status_code == 201:
        cleanup.append(("part", r.json()["pk"]))
    observe("API-REL-18", r, note="revision of a revision: outcome recorded, schema silent")


@pytest.mark.case("API-REL-19", "API-REL-21")
def test_related_link_lifecycle(api, make_part, cleanup):
    a, b = make_part().json()["pk"], make_part().json()["pk"]
    r = api.post("part/related/", json={"part_1": a, "part_2": b})
    assert r.status_code == 201, r.text[:300]
    link = r.json()["pk"]
    listed = api.get("part/related/", params={"part": a}).json()
    items = listed["results"] if isinstance(listed, dict) else listed
    assert link in [i["pk"] for i in items]
    assert api.delete(f"part/related/{link}/").status_code == 204


@pytest.mark.case("API-REL-20")
@pytest.mark.verify
@pytest.mark.parametrize("kind", ["self", "duplicate", "reversed"])
def test_related_invalid(api, make_part, cleanup, kind, observe):
    a, b = make_part().json()["pk"], make_part().json()["pk"]
    if kind == "self":
        r = api.post("part/related/", json={"part_1": a, "part_2": a})
    else:
        first = api.post("part/related/", json={"part_1": a, "part_2": b})
        assert first.status_code == 201, first.text[:200]
        cleanup.append(("related", first.json()["pk"]))
        pair = {"part_1": a, "part_2": b} if kind == "duplicate" else {"part_1": b, "part_2": a}
        r = api.post("part/related/", json=pair)
    if r.status_code == 201:
        cleanup.append(("related", r.json()["pk"]))
    assert observe("API-REL-20", r, note=kind) == 400


@pytest.mark.case("API-REL-22", "API-REL-23", "API-REL-24")
@pytest.mark.verify
def test_test_templates(api, make_part, observe, seq):
    testable = make_part(testable=True).json()["pk"]
    plain = make_part(testable=False).json()["pk"]
    name = seq("test")
    ok = api.post("part/test-template/", json={"part": testable, "test_name": name, "description": "d", "required": True})
    observe("API-REL-22", ok)
    assert ok.status_code == 201, ok.text[:300]
    dup = api.post("part/test-template/", json={"part": testable, "test_name": name, "description": "d"})
    assert observe("API-REL-24", dup) == 400
    bad = api.post("part/test-template/", json={"part": plain, "test_name": seq("test"), "description": "d"})
    assert observe("API-REL-23", bad) == 400
