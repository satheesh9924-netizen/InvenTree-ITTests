"""Cases that were manual-only until the live schema (`reports/schema.json`, InvenTree 1.7.7) gave the request shapes.

Request shapes used here come from that schema: initial_stock, initial_supplier, duplicate, bom-copy,
category parameter templates, bulk PATCH on the list endpoint (`items` plus the fields to change).
Where the schema does not say what the result must be, the case is marked verify and the outcome is recorded.
"""
import pytest

from helpers import rows


def _stock_for(api, cleanup, part_pk):
    found = rows(api.get("stock/", params={"part": part_pk, "limit": 100}))
    for item in found:
        cleanup.append(("stock", item["pk"]))
    return found


def _make_stock(api, cleanup, part_pk, quantity, **extra):
    r = api.post("stock/", json={"part": part_pk, "quantity": quantity, **extra})
    assert r.status_code == 201, f"create stock: {r.status_code} {r.text[:300]}"
    body = r.json()
    item = body[0] if isinstance(body, list) else body
    cleanup.append(("stock", item["pk"]))
    return item


@pytest.mark.case("API-CRUD-05")
def test_create_with_initial_stock(api, cleanup, make_location, seq):
    loc = make_location().json()["pk"]
    r = api.post("part/", json={"name": seq("stock"), "initial_stock": {"quantity": 5, "location": loc}})
    assert r.status_code == 201, r.text[:300]
    pk = r.json()["pk"]
    cleanup.append(("part", pk))
    items = _stock_for(api, cleanup, pk)
    assert len(items) == 1 and float(items[0]["quantity"]) == 5 and items[0]["location"] == loc


@pytest.mark.case("API-CRUD-06")
@pytest.mark.verify
def test_create_with_initial_supplier(api, cleanup, make_company, seq, observe, prefix):
    supplier = make_company().json()["pk"]
    sku = f"{prefix}-SKU-1"
    r = api.post("part/", json={"name": seq("sup"), "purchaseable": True,
                                "initial_supplier": {"supplier": supplier, "sku": sku}})
    observe("API-CRUD-06", r)
    assert r.status_code == 201, r.text[:300]
    pk = r.json()["pk"]
    cleanup.append(("part", pk))
    linked = rows(api.get("company/part/", params={"part": pk}))
    assert [x["SKU"] for x in linked] == [sku]


@pytest.mark.case("API-CRUD-07")
@pytest.mark.verify
def test_create_by_duplicating(api, cleanup, make_part, seq, observe):
    original = make_part(description="original description", keywords="orig").json()
    r = api.post("part/", json={"name": seq("dup"), "duplicate": {"original": original["pk"], "copy_bom": True}})
    observe("API-CRUD-07", r, note=f"description on copy: {r.json().get('description')!r}" if r.status_code == 201 else "")
    assert r.status_code == 201, r.text[:300]
    cleanup.append(("part", r.json()["pk"]))
    assert r.json()["pk"] != original["pk"]
    after = api.get(f"part/{original['pk']}/").json()
    assert after["description"] == "original description" and after["name"] == original["name"]


def _template(api, cleanup, seq):
    r = api.post("parameter/template/", json={"name": seq("tpl")})
    assert r.status_code == 201, f"create parameter template: {r.status_code} {r.text[:300]}"
    cleanup.append(("ptemplate", r.json()["pk"]))
    return r.json()["pk"]


@pytest.mark.case("API-CRUD-08")
@pytest.mark.verify
@pytest.mark.parametrize("copy", [True, False], ids=["copy", "no-copy"])
def test_copy_category_parameters(api, cleanup, make_category, make_part, seq, observe, copy):
    tpl = _template(api, cleanup, seq)
    cat = make_category().json()["pk"]
    link = api.post("part/category/parameters/", json={"category": cat, "template": tpl, "default_value": "7"})
    assert link.status_code == 201, link.text[:300]
    cleanup.append(("catparam", link.json()["pk"]))
    r = make_part(category=cat, copy_category_parameters=copy)
    got = api.get(f"part/{r.json()['pk']}/", params={"parameters": "true"})
    observe("API-CRUD-08", got, note=f"copy_category_parameters={copy}")
    assert got.status_code == 200
    assert len(got.json().get("parameters") or []) == (1 if copy else 0)


@pytest.mark.case("API-CRUD-17")
@pytest.mark.verify
def test_delete_locked_part(api, make_part, observe):
    pk = make_part().json()["pk"]
    assert api.patch(f"part/{pk}/", json={"active": False, "locked": True}).status_code == 200
    r = api.delete(f"part/{pk}/")
    observe("API-CRUD-17", r, note="locked, inactive part")
    still_there = api.get(f"part/{pk}/").status_code == 200
    assert (r.status_code == 204) is (not still_there)   # a refusal must leave the part in place
    assert r.status_code in (204, 400, 403, 409)


@pytest.mark.case("API-CRUD-19", "API-CRUD-20")
@pytest.mark.verify
@pytest.mark.parametrize("method", ["patch", "put"])
def test_bulk_update_on_list_endpoint(api, make_part, observe, method):
    a, b, c = (make_part().json()["pk"] for _ in range(3))
    r = getattr(api, method)("part/", json={"items": [a, b], "description": f"bulk-{method}"})
    observe("API-CRUD-19" if method == "patch" else "API-CRUD-20", r, note=method)
    assert r.status_code == 200, r.text[:300]
    assert api.get(f"part/{a}/").json()["description"] == f"bulk-{method}"
    assert api.get(f"part/{b}/").json()["description"] == f"bulk-{method}"
    assert api.get(f"part/{c}/").json()["description"] != f"bulk-{method}"


def _bom_line(api, cleanup, asm, comp, quantity=2):
    r = api.post("bom/", json={"part": asm, "sub_part": comp, "quantity": quantity})
    assert r.status_code == 201, f"create bom line: {r.status_code} {r.text[:300]}"
    cleanup.append(("bom", r.json()["pk"]))
    return r.json()


@pytest.mark.case("API-CRUD-22")
@pytest.mark.verify
def test_copy_bill_of_materials(api, cleanup, make_part, observe):
    src = make_part(assembly=True).json()["pk"]
    dst = make_part(assembly=True).json()["pk"]
    comp = make_part(component=True).json()["pk"]
    _bom_line(api, cleanup, src, comp)
    r = api.post(f"part/{dst}/bom-copy/", json={"part": src})
    observe("API-CRUD-22", r)
    assert r.status_code in (200, 201), r.text[:300]
    lines = rows(api.get("bom/", params={"part": dst}))
    for line in lines:
        cleanup.append(("bom", line["pk"]))
    assert [(x["sub_part"], float(x["quantity"])) for x in lines] == [(comp, 2.0)]


@pytest.mark.case("API-CAT-18")
@pytest.mark.verify
def test_category_parameter_template_crud(api, cleanup, make_category, seq, observe):
    tpl = _template(api, cleanup, seq)
    cat = make_category().json()["pk"]
    created = api.post("part/category/parameters/", json={"category": cat, "template": tpl, "default_value": "5"})
    observe("API-CAT-18", created, note="create")
    assert created.status_code == 201, created.text[:300]
    pk = created.json()["pk"]
    cleanup.append(("catparam", pk))
    assert api.get(f"part/category/parameters/{pk}/").json()["default_value"] == "5"
    upd = api.patch(f"part/category/parameters/{pk}/", json={"default_value": "6"})
    observe("API-CAT-18", upd, note="update")
    assert upd.status_code == 200 and upd.json()["default_value"] == "6"
    assert api.delete(f"part/category/parameters/{pk}/").status_code == 204
    assert api.get(f"part/category/parameters/{pk}/").status_code == 404


@pytest.mark.case("API-LIST-14")
@pytest.mark.verify
def test_stock_filters(api, cleanup, make_part, seq, prefix, observe):
    with_stock = make_part(name=seq("stk-with"), minimum_stock=100, maximum_stock=5).json()["pk"]
    without = make_part(name=seq("stk-none")).json()["pk"]
    _make_stock(api, cleanup, with_stock, 10)
    scope = {"name_regex": f"^{prefix}-stk-", "limit": 100}

    def ids(**flt):
        r = api.get("part/", params={**scope, **flt})
        observe("API-LIST-14", r, note=str(flt))
        assert r.status_code == 200
        return {p["pk"] for p in rows(r)}

    assert with_stock in ids(has_stock="true") and without not in ids(has_stock="true")
    assert without in ids(has_stock="false") and with_stock not in ids(has_stock="false")
    assert with_stock in ids(low_stock="true")      # stock 10 is below the minimum of 100
    assert with_stock in ids(high_stock="true")     # stock 10 is above the maximum of 5
    ids(depleted_stock="true")
    ids(unallocated_stock="true")


@pytest.mark.case("API-LIST-17")
@pytest.mark.verify
def test_relation_filters(api, cleanup, make_part, observe):
    a, b = make_part().json()["pk"], make_part().json()["pk"]
    link = api.post("part/related/", json={"part_1": a, "part_2": b})
    assert link.status_code == 201, link.text[:300]
    cleanup.append(("related", link.json()["pk"]))
    asm = make_part(assembly=True).json()["pk"]
    comp = make_part(component=True).json()["pk"]
    _bom_line(api, cleanup, asm, comp)
    tpl = make_part(is_template=True).json()["pk"]
    variant = make_part(variant_of=tpl).json()["pk"]

    def ids(**flt):
        r = api.get("part/", params={**flt, "limit": 1000})
        observe("API-LIST-17", r, note=str(flt))
        assert r.status_code == 200
        return {p["pk"] for p in rows(r)}

    assert b in ids(related=a)
    assert comp in ids(in_bom_for=asm)
    assert variant in ids(ancestor=tpl)


@pytest.mark.case("API-REL-25")
@pytest.mark.verify
def test_deleting_a_part_removes_dependents(api, cleanup, make_part, observe):
    pk = make_part(testable=True).json()["pk"]
    other = make_part().json()["pk"]
    link = api.post("part/related/", json={"part_1": pk, "part_2": other})
    assert link.status_code == 201, link.text[:300]
    tmpl = api.post("part/test-template/", json={"part": pk, "test_name": "dep-check", "description": "d"})
    assert tmpl.status_code == 201, tmpl.text[:300]
    api.patch(f"part/{pk}/", json={"active": False})
    deleted = api.delete(f"part/{pk}/")
    observe("API-REL-25", deleted)
    assert deleted.status_code == 204
    assert api.get(f"part/related/{link.json()['pk']}/").status_code == 404
    assert api.get(f"part/test-template/{tmpl.json()['pk']}/").status_code == 404
