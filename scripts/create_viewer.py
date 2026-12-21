"""Create a view-only user through the InvenTree API (admin credentials required). Standard library only.

Steps: group -> view-only rulesets -> user in the group -> set password -> prove the viewer can sign in.
Reads INVENTREE_URL, INVENTREE_USERNAME, INVENTREE_PASSWORD, INVENTREE_VIEWER_USERNAME, INVENTREE_VIEWER_PASSWORD.
Every non-success response is printed, so unknown request shapes are visible rather than guessed.
"""
import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ["INVENTREE_URL"].rstrip("/") + "/api/"
ADMIN = (os.environ["INVENTREE_USERNAME"], os.environ["INVENTREE_PASSWORD"])
VNAME, VPASS = os.environ["INVENTREE_VIEWER_USERNAME"], os.environ["INVENTREE_VIEWER_PASSWORD"]


def basic(user, pw):
    return "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()


def call(method, path, headers, body=None, params=None, quiet=False):
    url = BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={**headers, "Accept": "application/json", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            text = r.read().decode()
            return r.status, (json.loads(text) if text else None)
    except urllib.error.HTTPError as e:
        text = e.read().decode()[:400]
        if not quiet:
            print(f"FAILED {method} {path}: {e.code} {text}")
        return e.code, None


def items(j):
    return j["results"] if isinstance(j, dict) and "results" in j else (j or [])


status, tok = call("GET", "user/me/token/", {"Authorization": basic(*ADMIN)}, params={"name": "qa-setup"})
if status != 200:
    sys.exit("could not get an admin token")
H = {"Authorization": f"Token {tok['token']}"}

st, group = call("POST", "user/group/", H, {"name": "qa-viewers"})
print("group create:", st)
if st != 201:
    _, found = call("GET", "user/group/", H, params={"search": "qa-viewers"})
    group = next((g for g in items(found) if g["name"] == "qa-viewers"), None)
    if not group:
        sys.exit("could not create or find the group")

_, rulesets = call("GET", "user/ruleset/", H, params={"group": group["pk"]})
for rs in items(rulesets):
    call("PATCH", f"user/ruleset/{rs['pk']}/", H,
         {"can_view": True, "can_add": False, "can_change": False, "can_delete": False})

st, user = call("POST", "user/", H, {"username": VNAME, "first_name": "QA", "last_name": "Viewer", "email": "qa_viewer@example.test",
                                     "is_active": True, "is_staff": False,
                                     "is_superuser": False, "group_ids": [group["pk"]]})
print("user create:", st)
if st != 201:
    _, found = call("GET", "user/", H, params={"search": VNAME})
    user = next((u for u in items(found) if u["username"] == VNAME), None)
    if not user:
        sys.exit("could not create or find the viewer user")

pst, _ = call("PUT", f"user/{user['pk']}/set-password/", H, {"password": VPASS})
rst, roles = call("GET", "user/me/roles/", {"Authorization": basic(VNAME, VPASS)})
print("viewer sign-in:", rst, "(200 = the viewer can authenticate)")
if rst == 200:
    print("viewer roles:", json.dumps(roles)[:300])
sys.exit(0 if pst in (200, 204) and rst == 200 else 1)
