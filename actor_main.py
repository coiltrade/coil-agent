"""Apify Actor entry point: write the free sample of Coil's scored market board to the run's dataset.

Self-contained and standard-library only. It reads one public endpoint and writes rows; it takes no keys,
places no orders and sells nothing. Apify's Store terms (2.2.4.2(i)) bar links to or promotion of anything
off the platform, so no row, log line or listing text may carry a URL (tests/test_actor.py checks this).

    python3 -m actor_main            # local: prints rows as JSON lines
    (on Apify)                       # pushes rows to the run's default dataset
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

API = "https://api.apify.com/v2"
SOURCE = "https://coil.trade/api/board/free"
UA = "coil-apify-actor/0.2"
BOOKS = ["spx", "qqq", "macro", "crypto"]


def _api(path: str, method: str = "GET", payload=None):
    req = urllib.request.Request(
        API + path, method=method,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {os.environ['APIFY_TOKEN']}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
        return json.loads(raw) if raw else None


def on_apify() -> bool:
    return bool(os.environ.get("APIFY_TOKEN") and os.environ.get("APIFY_DEFAULT_DATASET_ID"))


def get_input() -> dict:
    """The run's INPUT record. Absent locally, and absent on a run with no input: both fine."""
    store = os.environ.get("APIFY_DEFAULT_KEY_VALUE_STORE_ID")
    if not (on_apify() and store):
        return {}
    try:
        return _api(f"/key-value-stores/{store}/records/INPUT") or {}
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {}
        raise


def fetch() -> dict:
    req = urllib.request.Request(SOURCE, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def rows_for(b: dict, books: list, include_regime: bool) -> list:
    """One regime row per book (optional), then that book's sample names, in the order published."""
    out = []
    for key in books:
        bk = (b.get("books") or {}).get(key)
        if not bk:
            continue
        base = {"book": key, "asof": b.get("asof"), "published": b.get("published")}
        if include_regime:
            out.append({"row_type": "regime", **base, "regime_mode": bk.get("regime_mode"),
                        "verdict": bk.get("regime_verdict"), "ladder_rung": bk.get("ladder_rung")})
        for n in bk.get("top3") or []:
            out.append({"row_type": "name", **base, **{k: n.get(k) for k in ("sym", "name", "sector", "opp", "state", "price")}})
    return out


def main() -> int:
    inp = get_input()
    book = str(inp.get("book") or "all").lower()
    if book != "all" and book not in BOOKS:
        print(f"unknown book '{book}': use all, {', '.join(BOOKS)}", file=sys.stderr)
        return 1
    try:
        b = fetch()
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        print(f"could not read the board ({type(e).__name__}); try again in a few minutes", file=sys.stderr)
        return 1
    rows = rows_for(b, BOOKS if book == "all" else [book], inp.get("includeRegime", True) is not False)
    if not rows:
        print("the board came back empty; nothing written", file=sys.stderr)
        return 1
    if on_apify():
        _api(f"/datasets/{os.environ['APIFY_DEFAULT_DATASET_ID']}/items", "POST", rows)
    else:
        for r in rows:
            print(json.dumps(r, separators=(",", ":")))
    print(f"wrote {len(rows)} rows (book={book}, as of {b.get('asof')})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
