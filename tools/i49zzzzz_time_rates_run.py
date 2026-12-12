"""時刻の刻みの波 v0.4 の固定点（323 節）を 1 回流す。python tools/i49zzzzz_time_rates_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzzz_time_clock as C  # noqa: E402
from i49zzzzz_time_line_run import h, top  # noqa: E402


def capacity(n, kind):
    m, ok = C.Line(kind=kind), 0
    rows = [("物%d" % (h("物", t) % 20), "場%d" % (h("場", t) % 10)) for t in range(1, n + 1)]
    for t, (it, pl) in enumerate(rows, 1):
        m.put(it, pl, t)
    for t, (it, pl) in enumerate(rows, 1):
        ok += m.read(it, t)[0][0] == pl
    return dict(行=n, 当たり=ok, 割合=round(ok / n, 4))


def one(kind):
    res = dict(近さ=[round(C.near_r(d, C.rates(kind)), 3) for d in (0, 1, 2, 5, 10, 30, 300)])
    m = C.Line(kind=kind)
    m.put("丙", "表", C.line_no(1, 1, 2))
    m.put("丙", "裏", C.line_no(1, 2, 2))
    res["日またぎ"] = dict(今日=top(m, "丙", C.line_no(2, 2, 2), "裏"), 昨日=top(m, "丙", C.line_no(2, 1, 2), "表"))
    m = C.Line(kind=kind)
    m.put("丙", "表", 1)
    m.put("丙", "裏", 2)
    res["遠い最後"] = {str(d): top(m, "丙", 2 + d, "裏") for d in (1, 10, 30, 300)}
    res["量"] = [capacity(n, kind) for n in (100, 1000)]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = dict(版=C.VERSION, 組={k: one(k) for k in ("基本", "速い", "倍音", "混ぜ")})
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    for k, r in res["組"].items():
        print(k, "日またぎ", {x: (v["当たり"], v["差"]) for x, v in r["日またぎ"].items()},
              "遠い最後", {x: (v["当たり"], v["差"]) for x, v in r["遠い最後"].items()}, "量", [q["割合"] for q in r["量"]])


if __name__ == "__main__":
    main()
