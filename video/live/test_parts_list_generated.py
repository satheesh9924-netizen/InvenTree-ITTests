"""GET /api/part/ : filtering, pagination (limit, offset) and search.

Source: https://docs.inventree.org/en/stable/api/schema/part/ , section "GET /api/part/".

Environment: INVENTREE_URL   e.g. http://localhost
             INVENTREE_TOKEN API token (sent as "Authorization: Token <token>")

Run: pytest video/live/test_parts_list_generated.py -q
     (add -rP to see the behaviour observed for the NOT STATED cases)

The module creates two categories and eight parts, and deletes them at the end.

"NOT STATED" marks behaviour the schema does not define. Those cases live in
test_not_stated_in_schema, which records what the server does instead of asserting a guess.
"""
import os
import uuid

import pytest
import requests

TIMEOUT = 30
RUN = "qa" + uuid.uuid4().hex[:10]  # unique per run, so searches only match this module's parts
PART_FLAGS = ("active", "assembly", "component", "consumable", "is_template", "locked", "purchaseable",
              "salable", "testable", "trackable", "virtual")

# Part fields checked in every result: name -> (type, nullable), from the "Part" schema table.
PART_FIELDS = {
    "pk": (int, False),
    "name": (str, False),
    "description": (str, False),
    "IPN": (str, False),
    "keywords": (str, True),
    "revision": (str, True),
    "units": (str, True),
    "category": (int, True),
    "revision_of": (int, True),
    "variant_of": (int, True),
    **{flag: (bool, False) for flag in PART_FLAGS},
}


# ---------------------------------------------------------------- client and test data

class Client:
    def __init__(self, base, token):
        self.root = base.rstrip("/") + "/api/"
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Token {token}", "Accept": "application/json"})

    def call(self, method, path, **kwargs):
        return self.session.request(method, self.root + path, timeout=TIMEOUT, **kwargs)

    def parts(self, **params):
        return self.call("GET", "part/", params=params)


@pytest.fixture(scope="module")
def client():
    missing = [name for name in ("INVENTREE_URL", "INVENTREE_TOKEN") if not os.environ.get(name)]
    if missing:
        pytest.fail(f"Environment variables not set: {', '.join(missing)}")
    if "demo.inventree.org" in os.environ["INVENTREE_URL"]:
        pytest.fail("This module creates and deletes data; do not run it against the public demo.")
    return Client(os.environ["INVENTREE_URL"], os.environ["INVENTREE_TOKEN"])


@pytest.fixture(scope="module")
def data(client):
    """Returns {"parts": {key: pk}, "categories": {key: pk}}; removes everything afterwards."""
    parts, categories = {}, {}

    def create(path, payload):
        r = client.call("POST", path, json=payload)
        assert r.status_code == 201, f"setup POST {path}: {r.status_code} {r.text[:300]}"
        return r.json()["pk"]

    def part(key, flags=(), **fields):
        # Every flag is sent explicitly: server defaults must not influence the expected results.
        payload = {"name": f"{RUN}name{key}", "category": categories["parent"],
                   **{flag: flag in flags for flag in PART_FLAGS}, **fields}
        parts[key] = create("part/", payload)

    try:
        categories["parent"] = create("part/category/", {"name": f"{RUN}catparent"})
        categories["child"] = create("part/category/",
                                     {"name": f"{RUN}catchild", "parent": categories["parent"]})
        part("alpha", ("active", "assembly", "salable"), IPN=f"{RUN}ipnalpha", units="m",
             description=f"{RUN}descalpha")
        part("bravo", ("active", "component", "purchaseable"), IPN=f"{RUN}ipnbravo",
             keywords=f"{RUN}keybravo")
        part("charlie", ("active", "locked", "trackable", "testable"), category=categories["child"])
        part("delta", ("virtual", "consumable"))  # the only inactive part
        part("template", ("active", "is_template"))
        part("variant", ("active",), variant_of=parts["template"])
        part("revision", ("active", "assembly"), revision=f"{RUN}revb", revision_of=parts["alpha"])
        part("orphan", ("active",), category=None)  # outside both categories, for category=null
        yield {"parts": parts, "categories": categories}
    finally:
        problems = []
        for key, pk in reversed(parts.items()):  # dependants (variant, revision) go first
            client.call("PATCH", f"part/{pk}/", json={"active": False, "locked": False})  # or DELETE is refused
            r = client.call("DELETE", f"part/{pk}/")
            if r.status_code != 204:
                problems.append(f"part {key} ({pk}): {r.status_code} {r.text[:150]}")
        for key, pk in reversed(categories.items()):
            r = client.call("DELETE", f"part/category/{pk}/",
                            json={"delete_parts": False, "delete_child_categories": False})
            if r.status_code != 204:
                problems.append(f"category {key} ({pk}): {r.status_code} {r.text[:150]}")
        assert not problems, "cleanup left records behind: " + "; ".join(problems)


# ---------------------------------------------------------------- helpers

def resolve(value, data):
    """Turn table placeholders into real ids: "part:alpha", "category:child"."""
    if isinstance(value, str) and value.startswith("part:"):  # "part:a,b" gives "1,2"
        return ",".join(str(data["parts"][key]) for key in value[5:].split(","))
    if isinstance(value, str) and value.startswith("category:"):
        return data["categories"][value[9:]]
    return value


def assert_page(response):
    """Status code and response shape (PaginatedPartList). Returns the body."""
    assert response.status_code == 200, f"{response.status_code} {response.text[:300]}"
    body = response.json()
    assert isinstance(body, dict), f"expected a paginated object, got {type(body).__name__}"
    assert {"count", "results"} <= body.keys()  # the two required properties
    assert type(body["count"]) is int
    assert isinstance(body["results"], list)
    for link in ("next", "previous"):  # optional and nullable in the schema
        assert body.get(link) is None or isinstance(body[link], str)
    for item in body["results"]:
        assert "pk" in item and "name" in item
        for field, (kind, nullable) in PART_FIELDS.items():
            if field not in item:  # the schema does not list Part fields as required
                continue
            value = item[field]
            assert (value is None and nullable) or type(value) is kind, f"{field}={value!r}"
    return body


def keys_of(body, data):
    """Dataset keys of the returned parts, in order. An unknown part shows up as its name."""
    by_pk = {pk: key for key, pk in data["parts"].items()}
    return [by_pk.get(item["pk"], item["name"]) for item in body["results"]]


# ---------------------------------------------------------------- filtering

# Every part inside the test categories ("orphan" has no category).
ALL = {"alpha", "bravo", "charlie", "delta", "template", "variant", "revision"}

# (query parameters, parts expected back)
FILTERS = [
    # Boolean flags
    ({"active": "true"}, ALL - {"delta"}),
    ({"active": "false"}, {"delta"}),
    ({"assembly": "true"}, {"alpha", "revision"}),
    ({"assembly": "false"}, ALL - {"alpha", "revision"}),
    ({"component": "true"}, {"bravo"}),
    ({"component": "false"}, ALL - {"bravo"}),
    ({"consumable": "true"}, {"delta"}),
    ({"consumable": "false"}, ALL - {"delta"}),
    ({"is_template": "true"}, {"template"}),
    ({"is_template": "false"}, ALL - {"template"}),
    ({"locked": "true"}, {"charlie"}),
    ({"locked": "false"}, ALL - {"charlie"}),
    ({"purchaseable": "true"}, {"bravo"}),
    ({"purchaseable": "false"}, ALL - {"bravo"}),
    ({"salable": "true"}, {"alpha"}),
    ({"salable": "false"}, ALL - {"alpha"}),
    ({"testable": "true"}, {"charlie"}),
    ({"testable": "false"}, ALL - {"charlie"}),
    ({"trackable": "true"}, {"charlie"}),
    ({"trackable": "false"}, ALL - {"charlie"}),
    ({"virtual": "true"}, {"delta"}),
    ({"virtual": "false"}, ALL - {"delta"}),
    # Presence of a value
    ({"has_ipn": "true"}, {"alpha", "bravo"}),
    ({"has_ipn": "false"}, ALL - {"alpha", "bravo"}),
    ({"has_units": "true"}, {"alpha"}),
    ({"has_units": "false"}, ALL - {"alpha"}),
    # Relations
    ({"is_variant": "true"}, {"variant"}),
    ({"is_variant": "false"}, ALL - {"variant"}),
    ({"variant_of": "part:template"}, {"variant"}),
    ({"is_revision": "true"}, {"revision"}),
    ({"is_revision": "false"}, ALL - {"revision"}),
    ({"revision_of": "part:alpha"}, {"revision"}),
    ({"has_revisions": "true"}, {"alpha"}),
    ({"has_revisions": "false"}, ALL - {"alpha"}),
    # Text
    ({"IPN": f"{RUN}ipnalpha"}, {"alpha"}),
    ({"IPN": f"{RUN}ipn"}, set()),  # "exact IPN": a prefix must not match
    ({"IPN_regex": f"^{RUN}ipn(alpha|bravo)$"}, {"alpha", "bravo"}),
    ({"name_regex": f"^{RUN}name(charlie|delta)$"}, {"charlie", "delta"}),
    # Exclusion
    ({"exclude_id": "part:alpha"}, ALL - {"alpha"}),
    ({"exclude_id": "part:alpha,bravo"}, ALL - {"alpha", "bravo"}),  # "comma-separated"
]
# Not covered: filters on stock, pricing, BOM, orders, locations, tags, related parts and stars.
# They need more than parts to be created.


@pytest.mark.parametrize("params, expected", FILTERS,
                         ids=[f"{k}={v}".replace(RUN, "") for p, _ in FILTERS for k, v in p.items()])
def test_filter(client, data, params, expected):
    # NOT STATED: how several filters combine. category + cascade is added to keep other data on the
    # server out of the result, which relies on filters being ANDed.
    query = {"category": data["categories"]["parent"], "cascade": "true", "limit": 100}
    query.update({name: resolve(value, data) for name, value in params.items()})
    body = assert_page(client.parts(**query))
    keys = keys_of(body, data)
    assert len(keys) == len(set(keys)), "a part was returned twice"
    assert set(keys) == expected


@pytest.mark.parametrize("params, expected", [
    ({"category": "category:parent", "cascade": "true"}, ALL),  # "include items in child categories"
    ({"category": "category:child"}, {"charlie"}),
    ({"category": "category:child", "cascade": "true"}, {"charlie"}),
    # "the literal 'null'". name_regex keeps other uncategorised parts on the server out.
    # cascade is sent because the schema gives no default for it.
    ({"category": "null", "cascade": "false", "name_regex": f"^{RUN}name"}, {"orphan"}),
], ids=["parent-cascade", "child", "child-cascade", "null-no-cascade"])
def test_category_filter(client, data, params, expected):
    query = {name: resolve(value, data) for name, value in params.items()}
    body = assert_page(client.parts(limit=100, **query))
    assert set(keys_of(body, data)) == expected


# ---------------------------------------------------------------- pagination

TOTAL = len(ALL)

# (limit, offset, number of parts expected on the page)
PAGES = [
    (1, 0, 1),
    (3, 0, 3),
    (3, 3, 3),
    (3, 6, 1),               # last page is partly filled
    (TOTAL, 0, TOTAL),       # limit equal to the number of matches
    (TOTAL + 1, 0, TOTAL),   # limit above the number of matches
    (1, TOTAL - 1, 1),       # last single item
]


@pytest.mark.parametrize("limit, offset, size", PAGES)
def test_limit_and_offset(client, data, limit, offset, size):
    # NOT STATED: which values "ordering" accepts. "name" is a Part field, and the first assertion
    # below checks that it took effect, because comparing pages needs a stable order.
    query = {"category": data["categories"]["parent"], "cascade": "true", "ordering": "name"}
    everything = keys_of(assert_page(client.parts(limit=100, offset=0, **query)), data)
    assert everything == sorted(ALL)

    body = assert_page(client.parts(limit=limit, offset=offset, **query))
    page = keys_of(body, data)
    assert len(page) == size                              # limit: results per page
    assert page == everything[offset:offset + limit]      # offset: initial index
    # NOT STATED: that "count" is the total over all pages, and when "next"/"previous" are null.
    # The schema gives only their types (checked in assert_page), so the values are printed.
    print(f"observed: count={body['count']} next={body.get('next')} previous={body.get('previous')}")


# ---------------------------------------------------------------- search

# (search term, parts expected back). Each term is the complete value of one searched field.
SEARCHES = [
    pytest.param(f"{RUN}namedelta", {"delta"}, id="name"),
    pytest.param(f"{RUN}ipnbravo", {"bravo"}, id="IPN"),
    pytest.param(f"{RUN}descalpha", {"alpha"}, id="description"),
    pytest.param(f"{RUN}keybravo", {"bravo"}, id="keywords"),
    pytest.param(f"{RUN}revb", {"revision"}, id="revision"),
    pytest.param(f"{RUN}catchild", {"charlie"}, id="category-name"),
    pytest.param(f"{RUN}nosuchvalue", set(), id="no-match"),
]
# Not covered: manufacturer_parts__MPN, supplier_parts__SKU, tags__name and tags__slug are also
# searched fields, but need companies or tags, which are more than parts to create and remove.


@pytest.mark.parametrize("term, expected", SEARCHES)
def test_search(client, data, term, expected):
    body = assert_page(client.parts(search=term, limit=100))
    assert set(keys_of(body, data)) == expected


# ---------------------------------------------------------------- not stated in the schema

# NOT STATED: the schema does not define the result of any request below. No expected result is
# assumed. The only assertion is a general rule, not a schema rule: input must not cause a 5xx.
NOT_STATED = [
    pytest.param({}, id="no-limit"),  # no default is given for limit
    pytest.param({"limit": 0}, id="limit-zero"),
    pytest.param({"limit": -1}, id="limit-negative"),
    pytest.param({"limit": "abc"}, id="limit-not-a-number"),
    pytest.param({"limit": 3, "offset": 100000}, id="offset-past-the-end"),
    pytest.param({"limit": 3, "offset": -1}, id="offset-negative"),
    pytest.param({"limit": 100, "active": "maybe"}, id="boolean-invalid"),
    pytest.param({"limit": 100, "category": "category:parent", "cascade": ""}, id="cascade-omitted"),
    pytest.param({"limit": 100, "category": "null", "cascade": "", "name_regex": f"^{RUN}name"},
                 id="category-null-cascade-omitted"),
    pytest.param({"limit": 100, "category": 999999999}, id="category-unknown"),
    pytest.param({"limit": 100, "name_regex": "["}, id="name_regex-invalid"),
    pytest.param({"limit": 100, "IPN_regex": "["}, id="IPN_regex-invalid"),
    # These filters have no description, so the schema does not say which parts they select.
    pytest.param({"limit": 100, "ancestor": "part:template"}, id="ancestor"),
    pytest.param({"limit": 100, "exclude_tree": "part:template"}, id="exclude_tree"),
    pytest.param({"limit": 100, "convert_from": "part:variant"}, id="convert_from"),
    # Named "created" but described as "Updated after" / "Updated before"; no date format is given.
    pytest.param({"limit": 100, "created_after": "2000-01-01"}, id="created_after"),
    pytest.param({"limit": 100, "created_before": "2000-01-01"}, id="created_before"),
    pytest.param({"limit": 100, "search": ""}, id="search-empty"),
    pytest.param({"limit": 100, "search": f"{RUN}namedel"}, id="search-partial-word"),
    pytest.param({"limit": 100, "search": f"{RUN}NAMEDELTA"}, id="search-other-case"),
    pytest.param({"limit": 100, "search": f"{RUN}namedelta {RUN}ipnbravo"}, id="search-two-words"),
]


@pytest.mark.parametrize("params", NOT_STATED)
def test_not_stated_in_schema(client, data, params):
    query = {"category": data["categories"]["parent"], "cascade": "true"}
    query.update({name: resolve(value, data) for name, value in params.items()})
    query = {name: value for name, value in query.items() if value != "" or name == "search"}
    r = client.parts(**query)
    seen = r.text[:200]
    if r.status_code == 200:
        body = r.json()
        paged = isinstance(body, dict)
        names = keys_of(body if paged else {"results": body}, data)
        seen = f"{'paginated object' if paged else 'bare list'}, parts={sorted(names)}"
    print(f"observed: HTTP {r.status_code}, {seen}")
    assert r.status_code < 500, f"server error for {params}: {r.status_code}"
