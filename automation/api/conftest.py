"""Shared configuration, API client and fixtures for the InvenTree Part API suite.

All settings come from environment variables (see .env.example). Nothing is hard-coded.
"""
import itertools
import json
import os
import pathlib
import uuid

import pytest
import requests

REPORTS = pathlib.Path(__file__).parent / "reports"
OBS_FILE = REPORTS / "observations.json"
_observations = {}


def _env(name, required=True):
    value = os.environ.get(name, "").strip()
    if required and not value:
        pytest.exit(f"Environment variable {name} is not set. See .env.example.", returncode=2)
    return value


class Api:
    """Thin wrapper over requests for /api/ calls."""

    def __init__(self, base, token=None, basic=None):
        self.base = base.rstrip("/")
        self.headers = {"Accept": "application/json"}
        if token:
            self.headers["Authorization"] = f"Token {token}"
        self.basic = basic

    def url(self, path):
        return f"{self.base}/api/{path.lstrip('/')}"

    def call(self, method, path, **kw):
        kw.setdefault("timeout", 30)
        headers = {**self.headers, **kw.pop("headers", {})}
        return requests.request(method, self.url(path), headers=headers, auth=self.basic, **kw)

    def get(self, path, **kw):
        return self.call("GET", path, **kw)

    def post(self, path, json=None, **kw):
        return self.call("POST", path, json=json, **kw)

    def patch(self, path, json=None, **kw):
        return self.call("PATCH", path, json=json, **kw)

    def put(self, path, json=None, **kw):
        return self.call("PUT", path, json=json, **kw)

    def delete(self, path, **kw):
        return self.call("DELETE", path, **kw)


# DELETE /api/part/category/{id}/ requires both flags in the body; without them it answers 400.
CATEGORY_DELETE_BODY = {"delete_parts": False, "delete_child_categories": False}


def pytest_configure(config):
    REPORTS.mkdir(exist_ok=True)


def pytest_collection_modifyitems(config, items):
    """Against the demo only tests marked readonly may run."""
    target = os.environ.get("INVENTREE_TARGET", "local").strip().lower()
    base = os.environ.get("INVENTREE_URL", "")
    if "demo.inventree.org" in base and target != "demo":
        pytest.exit("INVENTREE_URL is the public demo but INVENTREE_TARGET is not 'demo'. Refusing to run.", returncode=2)
    if target == "demo":
        skip = pytest.mark.skip(reason="demo target: only read-only tests are allowed")
        for item in items:
            if "readonly" not in item.keywords:
                item.add_marker(skip)


def pytest_sessionfinish(session, exitstatus):
    if _observations:
        REPORTS.mkdir(exist_ok=True)
        OBS_FILE.write_text(json.dumps(_observations, indent=2, sort_keys=True), encoding="utf-8")


@pytest.fixture(scope="session")
def base_url():
    return _env("INVENTREE_URL")


@pytest.fixture(scope="session")
def prefix():
    """Unique prefix so every record the suite creates can be identified."""
    return "QA" + uuid.uuid4().hex[:8]


def _login(base, user, pw):
    """Exchange basic credentials for a token (GET /api/user/me/token/)."""
    r = requests.get(f"{base.rstrip('/')}/api/user/me/token/", params={"name": "qa-suite"},
                     auth=(user, pw), headers={"Accept": "application/json"}, timeout=30)
    if r.status_code != 200 or "token" not in r.json():
        pytest.exit(f"Could not obtain a token for {user!r}: HTTP {r.status_code} {r.text[:200]}", returncode=2)
    return Api(base, token=r.json()["token"])


@pytest.fixture(scope="session")
def api(base_url):
    return _login(base_url, _env("INVENTREE_USERNAME"), _env("INVENTREE_PASSWORD"))


@pytest.fixture(scope="session")
def viewer(base_url):
    user = _env("INVENTREE_VIEWER_USERNAME", required=False)
    pw = _env("INVENTREE_VIEWER_PASSWORD", required=False)
    if not user or not pw:
        pytest.skip("INVENTREE_VIEWER_USERNAME / INVENTREE_VIEWER_PASSWORD not set")
    return _login(base_url, user, pw)


@pytest.fixture(scope="session")
def anon(base_url):
    return Api(base_url)


@pytest.fixture(scope="session")
def cleanup(api):
    """Registry of records to remove at the end of the session, newest first."""
    stack = []
    yield stack
    for kind, pk in reversed(stack):
        if kind == "part":
            api.patch(f"part/{pk}/", json={"active": False})
            api.patch(f"part/{pk}/", json={"locked": False})
            api.delete(f"part/{pk}/")
        elif kind == "category":
            api.delete(f"part/category/{pk}/", json=CATEGORY_DELETE_BODY)
        elif kind == "location":
            api.delete(f"stock/location/{pk}/")
        elif kind == "company":
            api.delete(f"company/{pk}/")
        elif kind == "related":
            api.delete(f"part/related/{pk}/")
        elif kind == "stock":
            api.delete(f"stock/{pk}/")
        elif kind == "bom":
            api.delete(f"bom/{pk}/")
        elif kind == "ptemplate":
            api.delete(f"parameter/template/{pk}/")
        elif kind == "catparam":
            api.delete(f"part/category/parameters/{pk}/")


@pytest.fixture(scope="session")
def _name_counter():
    return itertools.count(1)


@pytest.fixture
def seq(prefix, _name_counter):
    """Unique names for the whole session.

    The counter must be session-wide: records are only removed at the end of the session, so a counter
    that restarted for every test would re-create `<prefix>-part-1` and be rejected as a duplicate.
    """
    def _next(label="x"):
        return f"{prefix}-{label}-{next(_name_counter)}"
    return _next


@pytest.fixture
def make_part(api, cleanup, seq):
    def _make(expect=201, **fields):
        payload = {"name": seq("part"), **fields}
        r = api.post("part/", json=payload)
        assert r.status_code == expect, f"create part: {r.status_code} {r.text[:300]}"
        if r.status_code == 201:
            cleanup.append(("part", r.json()["pk"]))
        return r
    return _make


@pytest.fixture
def make_category(api, cleanup, seq):
    def _make(expect=201, **fields):
        payload = {"name": seq("cat"), **fields}
        r = api.post("part/category/", json=payload)
        assert r.status_code == expect, f"create category: {r.status_code} {r.text[:300]}"
        if r.status_code == 201:
            cleanup.append(("category", r.json()["pk"]))
        return r
    return _make


@pytest.fixture
def make_location(api, cleanup, seq):
    def _make(**fields):
        r = api.post("stock/location/", json={"name": seq("loc"), **fields})
        assert r.status_code == 201, f"create location: {r.status_code} {r.text[:300]}"
        cleanup.append(("location", r.json()["pk"]))
        return r
    return _make


@pytest.fixture
def make_company(api, cleanup, seq):
    def _make(**fields):
        r = api.post("company/", json={"name": seq("co"), "is_supplier": True, **fields})
        assert r.status_code == 201, f"create company: {r.status_code} {r.text[:300]}"
        cleanup.append(("company", r.json()["pk"]))
        return r
    return _make


@pytest.fixture
def observe(request):
    """Record the observed outcome of a 'Verify' case; the schema does not state the expected result."""
    def _observe(case_id, response, note=""):
        _observations.setdefault(case_id, []).append({
            "test": request.node.name,
            "status": response.status_code,
            "note": note,
            "body": response.text[:300],
        })
        assert response.status_code < 500, f"{case_id}: server error {response.status_code} {response.text[:200]}"
        return response.status_code
    return _observe


def err_fields(resp):
    """Field names reported in a 400 body."""
    try:
        body = resp.json()
    except ValueError:
        return set()
    return set(body.keys()) if isinstance(body, dict) else set()
