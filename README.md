# Ghost Reports
Fact-Check API for AI Agents by Ghost Reports: source checks for AI agents, with a receipt on every successful check.

Ghost Reports is a paid API and a remote MCP server that checks claims an agent is about to rely on against public sources, and records and proves what each source returned (not that the source itself is right). Sources are public APIs and bulk files; Crossref, OpenAlex and CourtListener are third-party indexes, not official government sources. Every successful check comes with a **receipt** (errors do not): the source URLs, a UTC timestamp, the SHA-256 hash of each raw source response, the SHA-256 hash of the whole answer, and a receipt ID anyone can re-fetch the receipt by, for free.

- Website: https://ghostreports.com
- Remote MCP server (Streamable HTTP, stateless): `https://ghostreports.com/mcp`
- MCP Registry name: `com.ghostreports/ghost-reports`
- **Your first 5 checks are free.** No wallet, card, API key or sign-up.

## What it checks

| Check | REST | MCP tool | What you get | Price |
| --- | --- | --- | --- | --- |
| Package | `GET /v1/package` | `check_package` | Does an npm or PyPI package exist; versions, dates, downloads, typosquat and risk flags | $0.005 |
| Vulnerabilities | `GET /v1/vulns` | `check_vulns` | Known advisories for a package version (OSV.dev): IDs, CVE aliases, severity, fixed versions, safe/unsafe verdict | $0.005 |
| Paper / DOI | `GET /v1/paper` | `check_paper` | Does a DOI or free-text reference match a real record (Crossref, OpenAlex); canonical metadata, retraction status, title-match score, `likely_fabricated` flag | $0.01 |
| Company | `GET /v1/company` | `check_company` | Does a legal entity exist by name, ticker, CIK or LEI (SEC EDGAR, GLEIF); identifiers, status, jurisdiction, latest SEC filing | $0.01 |
| Federal law | `GET /v1/statute` | `check_statute` | Does a U.S. Code or CFR citation resolve to official text (GovInfo, eCFR); heading, excerpt, source URL, current-as-of date | $0.01 |
| Case citation | `GET /v1/citation` | `check_citation` | Does a US case-law citation resolve to a real case (CourtListener) | $0.02 |
| Wallet sanctions | `GET /v1/wallet` | `check_wallet` | Is a crypto address listed on the OFAC SDN list; SDN entry and programs when listed, list date | $0.005 |
| Receipt | `GET /v1/receipt/{id}` | `get_receipt` | Re-fetch a stored receipt and its answer | free |

Results about law or sanctions are not legal advice.

## Free trial: 5 free checks

Every caller gets **5 free checks in total** (lifetime, not per day), on any paid check, over REST or MCP. Send no API key and no payment header, and just call.

- Free responses carry the headers `X-Free-Checks-Remaining` and `X-Free-Checks-Total` (5), and a `free_trial` field in the JSON. Over MCP, the same counts are in the result `_meta` as `free_trial/remaining` and `free_trial/total`.
- Only successful checks use one. Failed or invalid calls cost nothing.
- The count is kept per caller, using a salted hash of the network address.
- A call that carries an API key or an x402 payment never uses a free check.
- When the 5 are used, or the site-wide free quota for the day is used up, calls get the normal HTTP 402 with payment requirements.
- Receipts work the same for free checks.

```bash
curl -i "https://ghostreports.com/v1/package?ecosystem=pypi&name=requests"
```

## Quick start with an API key

Buy prepaid credits by card at https://ghostreports.com/credits. After payment you see your API key (`gr_live_...`) **once**; save it. Send it on paid calls, REST or MCP, as either header:

```
Authorization: Bearer gr_live_...
X-API-Key: gr_live_...
```

REST:

```bash
export GHOST_REPORTS_API_KEY="gr_live_..."   # keep it out of files and commits

curl "https://ghostreports.com/v1/vulns?ecosystem=npm&name=lodash&version=4.17.15" \
  -H "Authorization: Bearer $GHOST_REPORTS_API_KEY"

curl "https://ghostreports.com/v1/citation?cite=410+U.S.+113" \
  -H "X-API-Key: $GHOST_REPORTS_API_KEY"
```

Check your balance (free):

```bash
curl "https://ghostreports.com/v1/credits/balance" \
  -H "Authorization: Bearer $GHOST_REPORTS_API_KEY"
```

Responses to calls paid with credits carry the remaining balance in `X-Credits-Balance-USD`. Each successful check is taken from the balance; failed checks cost nothing. An invalid key gets HTTP 401; a balance that is too low or expired gets HTTP 402, and nothing is charged in either case.

## MCP setup

Endpoint: `https://ghostreports.com/mcp` (Streamable HTTP). No key is needed for the free trial. To pay from prepaid credits, send your `gr_live_` key as a header.

### Claude Desktop

Claude adds remote servers as custom connectors:

1. Open **Customize > Connectors**.
2. Click **+ Add**, then **Add custom connector**.
3. Enter `https://ghostreports.com/mcp` and click **Continue**.
4. Under **Sign-in method**:
   - Free trial or x402: choose **No sign-in**.
   - Prepaid credits: choose **API key**, paste your `gr_live_` key, and set **Send as** to **Authorization: Bearer**.
5. Click **Add**, then enable the connector in a conversation from the **+** menu, **Connectors**.

Claude connects to remote servers from Anthropic's cloud, so the endpoint must be reachable on public HTTPS (it is). Team and Enterprise plans: an Owner adds the connector first under **Organization settings > Connectors**.


### Cursor

Add to `~/.cursor/mcp.json` (all projects) or `.cursor/mcp.json` (one project). Free trial:

```json
{
  "mcpServers": {
    "ghost-reports": {
      "url": "https://ghostreports.com/mcp"
    }
  }
}
```

With a prepaid API key, read from the environment (Cursor expands `${env:NAME}`):

```json
{
  "mcpServers": {
    "ghost-reports": {
      "url": "https://ghostreports.com/mcp",
      "headers": {
        "Authorization": "Bearer ${env:GHOST_REPORTS_API_KEY}"
      }
    }
  }
}
```

See [`mcp-config/cursor.mcp.json`](mcp-config/cursor.mcp.json).

### Generic Streamable HTTP client

```bash
curl -sS https://ghostreports.com/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"check_package","arguments":{"ecosystem":"pypi","name":"requests"}}}'
```

Add `-H "Authorization: Bearer $GHOST_REPORTS_API_KEY"` to pay from credits. List tools with `"method":"tools/list"`.

MCP tools: `check_package`, `check_vulns`, `check_paper`, `check_company`, `check_statute`, `check_citation`, `check_wallet`, `get_receipt`. Note: the MCP `check_citation` argument is `citation`; the REST parameter is `cite`.

## Pricing and payment

| Item | Price |
| --- | --- |
| First 5 checks per caller | free |
| Package check | $0.005 |
| Vulnerability check | $0.005 |
| Wallet sanctions check | $0.005 |
| Paper / DOI check | $0.01 |
| Company check | $0.01 |
| Federal law check | $0.01 |
| Case citation check | $0.02 |
| Re-fetch a receipt | free |

Two ways to pay after the free checks:

1. **x402, USDC on Base.** Pay per call, no account or API key. Unpaid calls get HTTP 402 with a `PAYMENT-REQUIRED` header; retry with a `PAYMENT-SIGNATURE` header. For MCP, a payment-required tool result carries the requirements in `structuredContent`; retry with the payment in `params._meta["x402/payment"]`. Base (eip155:8453) is the only network accepted; the 402 response lists exactly what to pay. You are only charged when the check succeeds.
2. **Prepaid card credits** at https://ghostreports.com/credits, paid with your `gr_live_` key:
   - $10 pack = $10 of credit
   - $50 pack = $55 of credit
   - $250 pack = $275 of credit

   Lost key: use https://ghostreports.com/credits/recover or `POST /v1/credits/recover` with the checkout `session_id` and the checkout email. You get a new key once; the old key is revoked and its balance moves to the new key. Credits expire 24 months after the key's last use. No refunds unless the law requires them; see the Terms.

## Receipt example

A real response from a free call, `GET /v1/package?ecosystem=pypi&name=requests`:

```json
{
  "ok": true,
  "kind": "package",
  "cached": false,
  "result": {
    "ecosystem": "pypi",
    "name": "requests",
    "requested_version": null,
    "exists": true,
    "version_exists": null,
    "latest_version": "2.34.2",
    "checked_version": "2.34.2",
    "created_at": "2011-02-14T08:49:42.641660Z",
    "last_published_at": "2026-05-14T19:25:27.735762Z",
    "age_days": 5781,
    "version_count": 163,
    "maintainer_count": null,
    "downloads_last_week": null,
    "repository": "https://github.com/psf/requests",
    "deprecated": false,
    "deprecated_message": null,
    "yanked": false,
    "risk_flags": [],
    "verdict": "ok",
    "notes": [
      "PyPI's JSON API does not publish maintainer lists or download counts"
    ]
  },
  "receipt": {
    "receipt_id": "rcpt_71b0901c4a8d28f08c0c",
    "kind": "package",
    "query": { "ecosystem": "pypi", "name": "requests", "version": null },
    "checked_at": "2026-12-14T01:35:24.282Z",
    "sources": [
      {
        "url": "https://pypi.org/pypi/requests/json",
        "method": "GET",
        "http_status": 200,
        "sha256": "bcfc6a202592e4e90f5a28ff002694eaa7c58ba741b76077f432b8bee1480111",
        "bytes": 192973,
        "fetched_at": "2026-12-14T01:35:24.133Z",
        "used": true
      }
    ],
    "hash_algorithm": "SHA-256",
    "answer_sha256": "066814e0658384ac86608ff04e29a33a76ec16a577c9884832f735c69dbcbd83",
    "issuer": "ghost-reports/0.1.0"
  },
  "billing": {
    "price_usd": "0.005",
    "payments_enabled": true,
    "charged": false,
    "method": "free_trial",
    "note": "free trial check: nothing was charged"
  }
}
```

(The live response also carries a `free_trial` block with the remaining count. It is left out here.)

Re-fetch it any time, for free: https://ghostreports.com/v1/receipt/rcpt_71b0901c4a8d28f08c0c

## Verify a receipt

Each source entry's `sha256` is the hash of that raw source response. `answer_sha256` covers the answer as a whole:

> `answer_sha256` = SHA-256 of canonical JSON (keys sorted, no whitespace) of `{kind, query, checked_at, sources, result}`

For a re-fetched receipt, `kind`, `query`, `checked_at` and `sources` come from its `receipt` object, and `result` is the top-level `result`.

Python (standard library):

```python
import hashlib, json, urllib.request

url = "https://ghostreports.com/v1/receipt/rcpt_71b0901c4a8d28f08c0c"
d = json.load(urllib.request.urlopen(url))
rc = d["receipt"]
payload = {"kind": rc["kind"], "query": rc["query"], "checked_at": rc["checked_at"],
           "sources": rc["sources"], "result": d["result"]}
canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
h = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
print("VALID" if h == rc["answer_sha256"] else "MISMATCH", h)
```

Node.js:

```js
import { createHash } from "node:crypto";

const canonical = (v) =>
  v === null || typeof v !== "object" ? JSON.stringify(v)
  : Array.isArray(v) ? "[" + v.map(canonical).join(",") + "]"
  : "{" + Object.keys(v).sort().map((k) => JSON.stringify(k) + ":" + canonical(v[k])).join(",") + "}";

const d = await (await fetch("https://ghostreports.com/v1/receipt/rcpt_71b0901c4a8d28f08c0c")).json();
const { kind, query, checked_at, sources } = d.receipt;
const h = createHash("sha256").update(canonical({ kind, query, checked_at, sources, result: d.result })).digest("hex");
console.log(h === d.receipt.answer_sha256 ? "VALID" : "MISMATCH", h);
```

A matching hash shows the receipt and answer have not changed since they were issued. It does not certify that the underlying sources were correct. Receipts carry SHA-256 hashes that anyone can recompute against the re-fetched receipt; they are not digitally signed or tamper-proof.

## Warning: receipts are public

Anyone who has a receipt ID can read the query you submitted and the result, without logging in. Receipts are kept indefinitely. **Do not put secrets, API keys, confidential information or personal information in a query.** Do not look up individuals.

## Examples

- [`examples/free-check.sh`](examples/free-check.sh): curl
- [`examples/free-check.mjs`](examples/free-check.mjs): Node.js 18+
- [`examples/free_check.py`](examples/free_check.py): Python 3, standard library

Each runs one free package check and prints the result, the receipt ID and the free checks left.

## Links

- Home: https://ghostreports.com
- llms.txt: https://ghostreports.com/llms.txt
- OpenAPI: https://ghostreports.com/openapi.json
- x402 resources: https://ghostreports.com/.well-known/x402
- MCP server card: https://ghostreports.com/server-card
- Prepaid credits: https://ghostreports.com/credits
- Terms: https://ghostreports.com/terms
- Privacy: https://ghostreports.com/privacy
- Glama connector: https://glama.ai/mcp/connectors/com.ghostreports/ghost-reports
- Contact: hello@ghostreports.com

## License

The examples and config files in this repository are MIT licensed; see [LICENSE](LICENSE). This repository does not contain the Ghost Reports service source code. Use of the service is governed by the [Terms](https://ghostreports.com/terms).
