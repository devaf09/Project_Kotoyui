"""時刻の刻みの波 v0.1 の固定点（320 節）を 1 回流す。python tools/i49zzzzz_time_clock_run.py --out 記録.json"""
import argparse, hashlib, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzzz_time_clock as C  # noqa: E402


def case(puts, reads):
    m = C.Memory()
    for p in puts:
        m.put(*p)
    return [dict(読む=r[:3], 期待=r[3], 並び=m.read(*r[:3]), 当たり=m.read(*r[:3])[0][0] == r[3],
                 差=round(m.read(*r[:3])[0][1] - m.read(*r[:3])[1][1], 4) if len(m.places) > 1 else None) for r in reads]


def h(*a):
    return int.from_bytes(hashlib.sha256("#".join(map(str, a)).encode()).digest()[:4], "big")


def capacity(n, items=20, places=10):
    m, ok = C.Memory(), 0
    for t in range(1, n + 1):
        it, pl = "物%d" % (h("物", t) % items), "場%d" % (h("場", t) % places)
        m.put(it, pl, t)
    for pl in ("場%d" % k for k in range(places)):
        if pl not in m.places:
            m.places.append(pl)
    for t in range(1, n + 1):
        it, pl = "物%d" % (h("物", t) % items), "場%d" % (h("場", t) % places)
        ok += m.read(it, t)[0][0] == pl
    return dict(行=n, 当たり=ok, 割合=round(ok / n, 4))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = dict(版=C.VERSION, D=C.D, 素数の本数=C.N_P, 隣の近さ=[round(C.near(0, d), 3) for d in range(0, 6)])
    res["甲"] = case([("丙", "表", 1), ("丙", "裏", 2)], [("丙", 3, 0, "裏"), ("丙", 1, 0, "表")])
    res["乙"] = case([("丙", "表", 1), ("丙", "裏", 2), ("丙", "上", 3)], [("丙", 4, 0, "上"), ("丙", 2, 0, "裏")])
    res["丙"] = case([("丙", "表", 1, 1), ("丙", "裏", 1, 2)], [("丙", 2, 2, "裏"), ("丙", 2, 1, "表")])
    res["丁"] = case([("丙", "表", 1), ("丙", "裏", 500)], [("丙", 501, 0, "裏"), ("丙", 2, 0, "表")])
    res["戊"] = case([("丙", "表", 1), ("己", "裏", 1), ("丙", "裏", 2), ("己", "表", 2)], [("丙", 3, 0, "裏"), ("己", 3, 0, "表")])
    res["容量"] = [capacity(n) for n in (10, 100, 1000)]
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    for k in ("甲", "乙", "丙", "丁", "戊"):
        print(k, [(r["読む"], r["並び"][:3], r["当たり"], r["差"]) for r in res[k]])
    print("隣の近さ", res["隣の近さ"]); print("容量", res["容量"])


if __name__ == "__main__":
    main()
