"""Offline tests for the Apify Actor: the rows match the schema, and nothing the Store shows or a run prints promotes anything off Apify
(Store Publishing Terms 2.2.4.2(i) and 10.4.1)."""
import contextlib, io, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import actor_main as A

BOARD = {"asof": "2026-12-10", "published": "2026-12-10 07:35:34", "next": {"docs": "https://coil.trade/agents"}, "disclaimer": "x", "books": {
    k: {"regime_mode": "RISK_OFF", "regime_verdict": "CASH", "ladder_rung": "CASH" if k in ("spx", "qqq") else None,
        "top3": [{"sym": "AAA", "name": "A Co", "sector": "Tech", "opp": 75, "state": "cold", "price": 1.5}] * 3} for k in A.BOOKS}}
OFF_PLATFORM = re.compile(r"https?://|www\.|coil\.trade|github|x402|usdc|licen[cs]e key|subscri|coil (scanner|live|mirror|brief)|\$\s?\d", re.I)


def read(p):
    with open(os.path.join(ROOT, p), encoding="utf8") as f:
        return f.read()


def test_rows_match_the_dataset_schema():
    fields = json.loads(read(".actor/dataset_schema.json"))["fields"]
    rows = A.rows_for(BOARD, A.BOOKS, True)
    assert len(rows) == 16
    py = {"string": str, "number": (int, float), "null": type(None)}
    for r in rows:
        assert set(r) <= set(fields["properties"]), set(r) - set(fields["properties"])
        for k, v in r.items():
            t = fields["properties"][k]["type"]
            assert isinstance(v, tuple(x for n in ([t] if isinstance(t, str) else t) for x in (py[n] if isinstance(py[n], tuple) else (py[n],)))), (k, v)
    assert len(A.rows_for(BOARD, ["spx"], False)) == 3


def test_views_and_inputs_name_real_fields():
    d = json.loads(read(".actor/dataset_schema.json"))
    for v in d["views"].values():
        assert set(v["transformation"]["fields"]) <= set(d["fields"]["properties"])
    assert set(json.loads(read(".actor/input_schema.json"))["properties"]) == {"book", "includeRegime"}


def test_nothing_promotes_off_platform():
    for p in (".actor/README.md", ".actor/actor.json", ".actor/input_schema.json", ".actor/output_schema.json", ".actor/dataset_schema.json"):
        text = read(p).replace("http://json-schema.org/draft-07/schema#", "")
        assert not OFF_PLATFORM.search(text), (p, OFF_PLATFORM.search(text).group(0))
    assert not OFF_PLATFORM.search(json.dumps(A.rows_for(BOARD, A.BOOKS, True)))
    assert OFF_PLATFORM.search("See coil.trade/scanner, $19/mo")   # the check itself bites


def test_stand_down_rule_names_both_fields():
    """Crypto and macro carry no ladder_rung: a rule on ladder_rung alone reads a RISK_OFF crypto book as open (Risk, 2026-12-10)."""
    rule = "A book is standing down when regime_mode is RISK_OFF or ladder_rung is CASH."
    crypto = A.rows_for(BOARD, ["crypto"], True)[0]
    assert (crypto["regime_mode"], crypto["ladder_rung"]) == ("RISK_OFF", None)
    readme, fields = read(".actor/README.md"), json.loads(read(".actor/dataset_schema.json"))["fields"]["properties"]
    assert readme.count(rule) == 3   # the output section, the agent section and the example prompt
    assert rule in json.loads(read(".actor/input_schema.json"))["properties"]["includeRegime"]["description"]
    assert rule in fields["regime_mode"]["description"] and rule in fields["ladder_rung"]["description"]
    for text in (readme.replace("`", ""), fields["state"]["description"]):
        assert re.search(r"firing does(n't| not) override a book that is standing down", text)


def test_failures_are_one_plain_line_and_exit_1():
    def boom(): raise A.urllib.error.URLError("https://coil.trade refused")
    for fetch, inp in ((boom, {}), (lambda: {}, {}), (lambda: BOARD, {"book": "nope"})):
        err, f0, i0 = io.StringIO(), A.fetch, A.get_input
        A.fetch, A.get_input = fetch, lambda: inp
        try:
            with contextlib.redirect_stderr(err):
                assert A.main() == 1
        finally:
            A.fetch, A.get_input = f0, i0
        assert err.getvalue().count("\n") == 1 and not OFF_PLATFORM.search(err.getvalue())


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("ok  ", n)
