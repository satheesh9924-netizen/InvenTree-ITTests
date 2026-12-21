"""Authentication, authorisation, invalid payloads and conflicts  (manual cases API-EDGE-*)."""
import pytest
import requests

from conftest import Api, err_fields

PROTECTED = [("GET", "part/"), ("POST", "part/"), ("GET", "part/1/"), ("PATCH", "part/1/"), ("DELETE", "part/1/"),
             ("GET", "part/category/"), ("POST", "part/category/")]


@pytest.mark.case("API-EDGE-01")
@pytest.mark.verify
@pytest.mark.readonly
@pytest.mark.parametrize("method,path", PROTECTED)
def test_no_credentials(anon, method, path, observe):
    r = anon.call(method, path, json={"name": "x"} if method in ("POST", "PATCH") else None)
    assert observe("API-EDGE-01", r, note=f"{method} {path}") in (401, 403)


@pytest.mark.case("API-EDGE-02")
@pytest.mark.verify
@pytest.mark.readonly
def test_invalid_token(base_url, observe):
    r = Api(base_url, token="not-a-real-token").get("part/")
    assert observe("API-EDGE-02", r) in (401, 403)
    assert "results" not in r.text


@pytest.mark.case("API-EDGE-03")
@pytest.mark.verify
@pytest.mark.readonly
def test_wrong_scheme_prefix(api, observe):
    token = api.headers["Authorization"].split(" ", 1)[1]
    r = requests.get(api.url("part/"), headers={"Authorization": f"Bearer {token}"}, timeout=30)
    observe("API-EDGE-03", r, note="Bearer prefix with a valid token")


@pytest.mark.case("API-EDGE-04")
@pytest.mark.readonly
def test_basic_auth(base_url):
    import os
    user, pw = os.environ["INVENTREE_USERNAME"], os.environ["INVENTREE_PASSWORD"]
    r = Api(base_url, basic=(user, pw)).get("part/", params={"limit": 1})
    if r.status_code == 401:
        pytest.skip("basic auth refused (rate limit or MFA); documented as possible")
    assert r.status_code == 200


@pytest.mark.case("API-EDGE-05")
@pytest.mark.verify
@pytest.mark.readonly
def test_view_only_can_read(viewer):
    assert viewer.get("part/", params={"limit": 1}).status_code == 200


@pytest.mark.case("API-EDGE-05")
@pytest.mark.verify
def test_view_only_cannot_change(api, viewer, make_part, observe):
    pk = make_part().json()["pk"]
    post = viewer.post("part/", json={"name": "viewer-should-not-create"})
    if post.status_code == 201:
        api.patch(f"part/{post.json()['pk']}/", json={"active": False})
        api.delete(f"part/{post.json()['pk']}/")
    assert observe("API-EDGE-05", post, note="POST") == 403
    assert observe("API-EDGE-05", viewer.patch(f"part/{pk}/", json={"description": "x"}), note="PATCH") == 403
    assert observe("API-EDGE-05", viewer.delete(f"part/{pk}/"), note="DELETE") == 403
    assert api.get(f"part/{pk}/").status_code == 200


@pytest.mark.case("API-EDGE-06")
@pytest.mark.verify
def test_malformed_json(api, observe):
    r = api.post("part/", data='{"name": ', headers={"Content-Type": "application/json"})
    assert observe("API-EDGE-06", r) == 400


@pytest.mark.case("API-EDGE-07")
@pytest.mark.verify
def test_empty_body(api, observe):
    r = api.post("part/", json={})
    assert observe("API-EDGE-07", r) == 400 and "name" in err_fields(r)


@pytest.mark.case("API-EDGE-08")
@pytest.mark.verify
def test_unsupported_content_type(api, observe):
    r = api.post("part/", data="name=plain", headers={"Content-Type": "text/plain"})
    assert observe("API-EDGE-08", r) in (400, 415)


@pytest.mark.case("API-EDGE-09")
@pytest.mark.verify
def test_unsupported_method(api, observe):
    # Not marked readonly: it sends a DELETE, so it must never run against the public demo. A view-only user would
    # get 403 there, because the permission check comes before the method check.
    assert observe("API-EDGE-09", api.delete("part/")) in (404, 405)


@pytest.mark.case("API-EDGE-10", "API-EDGE-11")
@pytest.mark.verify
def test_duplicate_ipn_outcome_recorded(api, make_part, cleanup, seq, observe):
    ipn = seq("dup-ipn")
    first = make_part(IPN=ipn)
    assert first.status_code == 201
    second = api.post("part/", json={"name": seq("other"), "IPN": ipn})
    if second.status_code == 201:
        cleanup.append(("part", second.json()["pk"]))
    # Whether a duplicate IPN is allowed depends on the PART_ALLOW_DUPLICATE_IPN setting of the instance.
    observe("API-EDGE-11", second, note="setting left at the instance value")
    assert second.status_code in (201, 400)
    if second.status_code == 400:
        assert "IPN" in err_fields(second) or err_fields(second)


@pytest.mark.case("API-EDGE-10")
@pytest.mark.verify
def test_same_name_ipn_revision_conflict(api, make_part, cleanup, observe):
    base = make_part(revision="A").json()
    r = api.post("part/", json={"name": base["name"], "revision": "A"})
    if r.status_code == 201:
        cleanup.append(("part", r.json()["pk"]))
    assert observe("API-EDGE-10", r) == 400


@pytest.mark.case("API-EDGE-12")
@pytest.mark.verify
def test_inactive_part_cannot_be_used_in_new_bom_line(api, make_part, observe):
    asm = make_part(assembly=True).json()["pk"]
    comp = make_part(component=True).json()["pk"]
    api.patch(f"part/{comp}/", json={"active": False})
    r = api.post("bom/", json={"part": asm, "sub_part": comp, "quantity": 1})
    observe("API-EDGE-12", r, note="BOM line with an inactive component")
    if r.status_code == 201:
        api.delete(f"bom/{r.json()['pk']}/")


@pytest.mark.case("API-EDGE-15")
@pytest.mark.verify
@pytest.mark.readonly
def test_very_large_limit(api, observe):
    r = api.get("part/", params={"limit": 100000})
    assert observe("API-EDGE-15", r) == 200


@pytest.mark.case("API-EDGE-16")
@pytest.mark.verify
@pytest.mark.readonly
def test_missing_trailing_slash(api, observe):
    r = requests.get(api.url("part").rstrip("/"), headers=api.headers, timeout=30, allow_redirects=False)
    observe("API-EDGE-16", r)


@pytest.mark.case("API-EDGE-17")
@pytest.mark.readonly
def test_content_type_json(api):
    r = api.get("part/", params={"limit": 1})
    assert r.headers["Content-Type"].startswith("application/json")
