#!/usr/bin/env python3
"""Remove records left behind by earlier test runs on the LOCAL instance.

Only touches records whose name starts with the suite's prefix (QA + 8 hex characters + a dash) or that are
all 'z' (the 100-character boundary names). Refuses to run against the public demo.
Standard library only. Reads INVENTREE_URL, INVENTREE_USERNAME, INVENTREE_PASSWORD from the environment.
"""
import base64, json, os, re, sys, urllib.request, urllib.error

base = os.environ["INVENTREE_URL"].rstrip("/")
if "demo.inventree.org" in base:
    sys.exit("Refusing to run against the public demo.")
cred = base64.b64encode(f"{os.environ['INVENTREE_USERNAME']}:{os.environ['INVENTREE_PASSWORD']}".encode()).decode()


def call(method, path, token=None, body=None):
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    headers["Authorization"] = f"Token {token}" if token else f"Basic {cred}"
    req = urllib.request.Request(f"{base}/api/{path}", method=method, headers=headers,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        return e.code, None


token = call("GET", "user/me/token/?name=qa-cleanup")[1]["token"]
mine = re.compile(r"^(QA[0-9a-f]{8}[A-Z]?-|z{20,})")
counts = {"parts": 0, "categories": 0, "locations": 0, "companies": 0}


def rows(path):
    body = call("GET", path, token)[1] or []
    return body["results"] if isinstance(body, dict) else body


for p in rows("part/"):
    if mine.match(p["name"]):
        call("PATCH", f"part/{p['pk']}/", token, {"active": False})
        call("PATCH", f"part/{p['pk']}/", token, {"locked": False})
        counts["parts"] += call("DELETE", f"part/{p['pk']}/", token)[0] == 204
for c in sorted(rows("part/category/"), key=lambda c: -c["level"]):
    if mine.match(c["name"]):
        counts["categories"] += call("DELETE", f"part/category/{c['pk']}/", token,
                                      {"delete_parts": False, "delete_child_categories": False})[0] == 204
for loc in sorted(rows("stock/location/"), key=lambda c: -c["level"]):
    if mine.match(loc["name"]):
        counts["locations"] += call("DELETE", f"stock/location/{loc['pk']}/", token)[0] == 204
for co in rows("company/"):
    if mine.match(co["name"]):
        counts["companies"] += call("DELETE", f"company/{co['pk']}/", token)[0] == 204
print("removed:", counts)
