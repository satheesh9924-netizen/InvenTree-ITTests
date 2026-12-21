"""Small helpers shared by the API tests."""


def rows(resp):
    """Result rows of a list response.

    InvenTree returns a bare JSON list when no `limit` is sent, and a paged object
    ({count, next, previous, results}) when `limit` is sent. Both shapes are handled here.
    """
    body = resp.json()
    return body["results"] if isinstance(body, dict) else body


def total(resp):
    """Total number of records matched, in either response shape."""
    body = resp.json()
    return body["count"] if isinstance(body, dict) else len(body)
