// One free Ghost Reports check (uses one of your 10 free checks). Node.js 18+, no dependencies.
const base = process.env.GHOST_REPORTS_BASE || "https://ghostreports.com";

const res = await fetch(`${base}/v1/package?ecosystem=pypi&name=requests`);
const body = await res.json();

if (!res.ok) {
  console.error(`HTTP ${res.status}`, body);
  process.exit(1);
}

console.log(JSON.stringify(body.result, null, 2));
console.log("receipt:", `${base}/v1/receipt/${body.receipt.receipt_id}`);
console.log("answer_sha256:", body.receipt.answer_sha256);
console.log("free checks left:", res.headers.get("x-free-checks-remaining"), "of", res.headers.get("x-free-checks-total"));
