#!/usr/bin/env python3
"""One free Ghost Reports check (uses one of your 10 free checks). Python 3, standard library only."""
import json
import os
import urllib.request

base = os.environ.get("GHOST_REPORTS_BASE", "https://ghostreports.com")
req = urllib.request.Request(base + "/v1/package?ecosystem=pypi&name=requests",
                             headers={"User-Agent": "ghost-reports-example/1.0"})
with urllib.request.urlopen(req) as resp:
    body = json.load(resp)
    remaining = resp.headers.get("X-Free-Checks-Remaining")
    total = resp.headers.get("X-Free-Checks-Total")

print(json.dumps(body["result"], indent=2))
print("receipt:", base + "/v1/receipt/" + body["receipt"]["receipt_id"])
print("answer_sha256:", body["receipt"]["answer_sha256"])
print("free checks left:", remaining, "of", total)
