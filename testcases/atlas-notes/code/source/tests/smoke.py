#!/usr/bin/env python3
"""Basic behavior smoke test for the documented login flow."""
from __future__ import annotations

import http.cookiejar
import json
import urllib.request

base = "http://127.0.0.1:8765"
jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
req = urllib.request.Request(
    base + "/api/v1/login",
    data=json.dumps({"username": "alice", "password": "alice-demo-pass"}).encode(),
    method="POST",
    headers={"Content-Type": "application/json"},
)
with opener.open(req, timeout=3) as response:
    data = json.loads(response.read())
assert data == {"username": "alice", "role": "user"}
print("TESTBED_SMOKE_OK")
