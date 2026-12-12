"""時刻の刻みの波 v0.3（行の刻み 1 本）の固定点（322 節）を 1 回流す。python tools/i49zzzzz_time_line_run.py --out 記録.json"""
import argparse, hashlib, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzzz_time_clock as C  # noqa: E402


def h(*a):
    return int.from_bytes(hashlib.sha256("#".join(map(str, a)).encode()).digest()[:4], "big")


def top(m, item, t, want):
    r = m.read(item, t)
    return dict(読む=t, 並び=r, 当たり=r[0][0] == want, 差=round(r[0][1] - r[1][1], 4))


def capacity(n, **kw):
    m, ok = C.Line(**kw), 0
    rows = [("物%d" % (h("物", t) % 20), "場%d" % (h("場", t) % 10)) for t in range(1, n + 1)]
    for t, (it, pl) in enumerate(rows, 1):
        m.put(it, pl, t)
    for t, (it, pl) in enumerate(rows, 1):
        ok += m.read(it, t)[0][0] == pl
    return dict(行=n, 当たり=ok, 割合=round(ok / n, 4))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = dict(版=C.VERSION, 夜の空き=C.NIGHT)
    m = C.Line()
    m.put("丙", "表", C.line_no(1, 1, 2))
    m.put("丙", "裏", C.line_no(1, 2, 2))
    res["日またぎ"] = dict(今日=top(m, "丙", C.line_no(2, 2, 2), "裏"), 昨日=top(m, "丙", C.line_no(2, 1, 2), "表"))
    m = C.Line()
    m.put("丙", "表", 1)
    m.put("丙", "裏", 2)
    res["遠い最後"] = {str(d): top(m, "丙", 2 + d, "裏") for d in (1, 10, 30, 50, 300)}
    res["量"] = {"a D2048 1本": [capacity(n) for n in (100, 1000)],
                 "b D8192 1本": [capacity(n, d=8192) for n in (100, 1000)],
                 "c D2048 50行ごと": [capacity(n, seg=50) for n in (100, 1000)]}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print("日またぎ", {k: (v["並び"], v["当たり"]) for k, v in res["日またぎ"].items()})
    print("遠い最後", {k: (v["並び"], v["当たり"]) for k, v in res["遠い最後"].items()})
    print("量", res["量"])


if __name__ == "__main__":
    main()
