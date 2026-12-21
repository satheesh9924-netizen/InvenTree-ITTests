"""Filtering, pagination, search and ordering on GET /api/part/  (manual cases API-LIST-*)."""
from helpers import rows, total
import pytest


@pytest.fixture(scope="module")
def dataset(api, cleanup, prefix):
    # A prefix of its own: other modules create records under the session prefix, which would otherwise
    # match the IPN/name filters used below.
    prefix = f"{prefix}L"
    """Four parts with a known mix of attributes, in one category tree, tagged by the unique prefix."""
    def mk(**kw):
        r = api.post("part/", json=kw)
        assert r.status_code == 201, r.text[:300]
        cleanup.append(("part", r.json()["pk"]))
        return r.json()

    parent = api.post("part/category/", json={"name": f"{prefix}-parent"}).json()
    cleanup.append(("category", parent["pk"]))
    child = api.post("part/category/", json={"name": f"{prefix}-child", "parent": parent["pk"]}).json()
    cleanup.append(("category", child["pk"]))
    parts = [
        mk(name=f"{prefix}-alpha", IPN=f"{prefix}-A1", description="resistor thing", keywords="red", category=parent["pk"],
           assembly=True, salable=True, purchaseable=False),
        mk(name=f"{prefix}-bravo", IPN=f"{prefix}-B2", description="capacitor thing", keywords="blue", category=child["pk"],
           purchaseable=True, component=True),
        mk(name=f"{prefix}-charlie", IPN=f"{prefix}-C3", description="inductor", category=child["pk"],
           trackable=True, virtual=True, purchaseable=False),
        mk(name=f"{prefix}-delta", description="plain", is_template=True, purchaseable=False),
    ]
    api.patch(f"part/{parts[3]['pk']}/", json={"active": False})
    return {"parent": parent["pk"], "child": child["pk"], "parts": parts, "prefix": prefix}


def names(resp):
    return {p["name"] for p in rows(resp)}


@pytest.mark.case("API-LIST-01")
@pytest.mark.readonly
def test_list_shape(api):
    r = api.get("part/")
    assert r.status_code == 200
    body = r.json()
    # Observed: without `limit` the endpoint returns a bare list; with `limit` it returns a paged object.
    assert isinstance(body, list)
    paged = api.get("part/", params={"limit": 1}).json()
    assert {"count", "next", "previous", "results"} <= set(paged)


@pytest.mark.case("API-LIST-02")
def test_limit_offset_paging(api, dataset):
    seen, offset = [], 0
    while True:
        r = api.get("part/", params={"IPN_regex": f"^{dataset['prefix']}-", "limit": 2, "offset": offset})
        assert r.status_code == 200
        body = r.json()
        assert len(body["results"]) <= 2
        seen += [p["pk"] for p in body["results"]]
        if not body["next"]:
            break
        offset += 2
    assert len(seen) == len(set(seen)) == body["count"] == 3  # delta has no IPN


@pytest.mark.case("API-LIST-03")
@pytest.mark.verify
def test_offset_beyond_total(api, dataset, observe):
    r = api.get("part/", params={"IPN_regex": f"^{dataset['prefix']}-", "limit": 2, "offset": 1000})
    assert observe("API-LIST-03", r) == 200
    assert rows(r) == []


@pytest.mark.case("API-LIST-04")
@pytest.mark.verify
@pytest.mark.parametrize("limit", ["1", "0", "-1", "abc"])
def test_limit_boundaries(api, limit, observe):
    r = api.get("part/", params={"limit": limit})
    status = observe("API-LIST-04", r, note=f"limit={limit}")
    if limit == "1":
        assert status == 200 and len(rows(r)) <= 1


@pytest.mark.case("API-LIST-05")
def test_count_matches_created(api, dataset):
    r = api.get("part/", params={"name_regex": f"^{dataset['prefix']}-"})
    assert r.status_code == 200
    assert total(r) == 4


FILTERS = [
    ("assembly", "alpha"), ("purchaseable", "bravo"), ("component", "bravo"), ("trackable", "charlie"),
    ("virtual", "charlie"), ("salable", "alpha"), ("is_template", "delta"),
]


@pytest.mark.case("API-LIST-06")
@pytest.mark.parametrize("flag,expected", FILTERS)
def test_boolean_filter_true_and_false(api, dataset, flag, expected):
    base = {"name_regex": f"^{dataset['prefix']}-"}
    yes = names(api.get("part/", params={**base, flag: "true"}))
    no = names(api.get("part/", params={**base, flag: "false"}))
    full = f"{dataset['prefix']}-{expected}"
    assert full in yes and full not in no
    assert yes.isdisjoint(no)


@pytest.mark.case("API-LIST-06")
def test_active_filter(api, dataset):
    base = {"name_regex": f"^{dataset['prefix']}-"}
    assert f"{dataset['prefix']}-delta" not in names(api.get("part/", params={**base, "active": "true"}))
    assert names(api.get("part/", params={**base, "active": "false"})) == {f"{dataset['prefix']}-delta"}


@pytest.mark.case("API-LIST-07")
def test_filter_by_category(api, dataset):
    r = api.get("part/", params={"category": dataset["child"], "cascade": "false"})
    assert names(r) == {f"{dataset['prefix']}-bravo", f"{dataset['prefix']}-charlie"}


@pytest.mark.case("API-LIST-08")
def test_category_cascade(api, dataset):
    p = dataset["prefix"]
    on = names(api.get("part/", params={"category": dataset["parent"], "cascade": "true"}))
    off = names(api.get("part/", params={"category": dataset["parent"], "cascade": "false"}))
    assert on == {f"{p}-alpha", f"{p}-bravo", f"{p}-charlie"}
    assert off == {f"{p}-alpha"}


@pytest.mark.case("API-LIST-09")
def test_category_null(api, dataset):
    # In 1.7.7 `category=null` only filters when cascade is false; with the default cascade=true it is ignored.
    r = api.get("part/", params={"category": "null", "cascade": "false", "name_regex": f"^{dataset['prefix']}-"})
    assert r.status_code == 200
    assert names(r) == {f"{dataset['prefix']}-delta"}
    default = api.get("part/", params={"category": "null", "name_regex": f"^{dataset['prefix']}-"})
    assert len(names(default)) == 4


@pytest.mark.case("API-LIST-10")
def test_exact_ipn(api, dataset):
    r = api.get("part/", params={"IPN": f"{dataset['prefix']}-B2"})
    assert [p["name"] for p in rows(r)] == [f"{dataset['prefix']}-bravo"]


@pytest.mark.case("API-LIST-11")
def test_ipn_and_name_regex(api, dataset):
    p = dataset["prefix"]
    assert names(api.get("part/", params={"IPN_regex": f"^{p}-[AB]"})) == {f"{p}-alpha", f"{p}-bravo"}
    assert names(api.get("part/", params={"name_regex": f"^{p}-(charlie|delta)$"})) == {f"{p}-charlie", f"{p}-delta"}


@pytest.mark.case("API-LIST-12")
@pytest.mark.parametrize("flag,expected_in,expected_out", [("true", "alpha", "delta"), ("false", "delta", "alpha")])
def test_has_ipn(api, dataset, flag, expected_in, expected_out):
    r = api.get("part/", params={"has_ipn": flag, "name_regex": f"^{dataset['prefix']}-"})
    got = names(r)
    assert f"{dataset['prefix']}-{expected_in}" in got and f"{dataset['prefix']}-{expected_out}" not in got


@pytest.mark.case("API-LIST-18")
def test_combined_filters_use_and(api, dataset):
    r = api.get("part/", params={"category": dataset["parent"], "cascade": "true", "purchaseable": "true"})
    assert names(r) == {f"{dataset['prefix']}-bravo"}


@pytest.mark.case("API-LIST-19")
@pytest.mark.verify
@pytest.mark.parametrize("params", [{"category": "abc"}, {"active": "maybe"}, {"created_after": "notadate"}])
def test_invalid_filter_values(api, params, observe):
    status = observe("API-LIST-19", api.get("part/", params=params), note=str(params))
    assert status in (200, 400)


@pytest.mark.case("API-LIST-20")
@pytest.mark.verify
@pytest.mark.readonly
def test_unknown_query_parameter(api, observe):
    assert observe("API-LIST-20", api.get("part/", params={"nosuchfilter": 1})) == 200


@pytest.mark.case("API-LIST-21")
@pytest.mark.parametrize("term,expected", [("alpha", "alpha"), ("B2", "bravo"), ("inductor", "charlie")])
def test_search_fields(api, dataset, term, expected):
    r = api.get("part/", params={"search": f"{dataset['prefix']}-{term}" if term == "alpha" else term,
                                 "name_regex": f"^{dataset['prefix']}-"})
    got = names(r)
    assert f"{dataset['prefix']}-{expected}" in got


@pytest.mark.case("API-LIST-22")
@pytest.mark.verify
def test_search_case_insensitive(api, dataset, observe):
    a = api.get("part/", params={"search": dataset["prefix"].lower()})
    b = api.get("part/", params={"search": dataset["prefix"].upper()})
    observe("API-LIST-22", b)
    assert total(a) == total(b)


@pytest.mark.case("API-LIST-23")
@pytest.mark.verify
@pytest.mark.parametrize("term", ["zzzzzzzzzz", "%27%22%3C%3E", "'; DROP TABLE part;--"])
def test_search_no_match_and_special_chars(api, term, observe):
    r = api.get("part/", params={"search": term})
    assert observe("API-LIST-23", r, note=term) == 200


@pytest.mark.case("API-LIST-24")
@pytest.mark.parametrize("ordering", ["name", "-name", "id", "-id"])
def test_ordering(api, dataset, ordering):
    r = api.get("part/", params={"name_regex": f"^{dataset['prefix']}-", "ordering": ordering})
    key = ordering.lstrip("-").replace("id", "pk")  # the ordering field is `id`; the row key is `pk`
    values = [p[key] for p in rows(r)]
    assert values == sorted(values, reverse=ordering.startswith("-"))


@pytest.mark.case("API-LIST-25")
@pytest.mark.verify
def test_invalid_ordering(api, observe):
    assert observe("API-LIST-25", api.get("part/", params={"ordering": "nosuchfield"})) in (200, 400)


@pytest.mark.case("API-LIST-26")
@pytest.mark.parametrize("flag,key", [("category_detail", "category_detail"), ("path_detail", "category_path")])
def test_detail_flags(api, dataset, flag, key):
    base = {"category": dataset["child"], "cascade": "false"}
    on = rows(api.get("part/", params={**base, flag: "true"}))[0]
    assert key in on
