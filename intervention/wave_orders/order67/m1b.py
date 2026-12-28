"""#2976 の ①（predict.md の条件）。python m1b.py"""
import json, time, hashlib
G = {}; src = open("/mnt/project-files/kotoyui_results/order66/m1.py").read().split("agg = {}; sha_ok = True")[0]; exec(src, G)
np, S, D, BIND, UNB, REC, READ, WAYS, WORDS, SEEDS, r3 = (G[k] for k in ("np", "S", "D", "BIND", "UNB", "REC", "READ", "WAYS", "WORDS", "SEEDS", "r3"))
H_ = "/mnt/project-files/kotoyui_results/order67/"; agg = {}; sha_ok = True; t0 = time.time()
for seed in SEEDS:
    sy = {w: S.sym("%s#m種%d" % (w, seed), D).astype(np.complex128) for w in WORDS + ["初めの波H"]}; H = sy["初めの波H"]; h0 = hashlib.sha256(H.tobytes()).hexdigest()
    for wn, (b, rec, rd) in WAYS.items():
        bd = BIND[b]; p = lambda k, v: bd(sy[k], sy[v])
        CASES = {"2組同時": [(p("名A", "物B") + p("名A2", "物B2"), p("名A", "物B2") + p("名A2", "物B"), [("名A", "物B", "物B2"), ("名A2", "物B2", "物B")])],
                 "1組だけ": [(p("名A", "物B"), p("名A", "物B2"), [("名A", "物B", "物B2")]), (p("名A2", "物B2"), p("名A2", "物B"), [("名A2", "物B2", "物B")])]}
        for cn, worlds in CASES.items():
            for T1, T2, qs in worlds:
                for on, (first, second, sw) in (("教え→訂正", (T1, T2, False)), ("訂正→教え", (T2, T1, True))):
                    Y = REC[rec](REC[rec](H.copy(), first), second); r = READ[rd](Y, H)
                    for q, x1, x2 in qs:
                        fw, sw_ = (x2, x1) if sw else (x1, x2); x = UNB[b](r, sy[q]); v = {w: float(np.real(np.vdot(sy[w], x))) / D for w in WORDS}; top = max(v, key=lambda w: v[w])
                        a = agg.setdefault((wn, cn, on), dict(first=0, second=0, other=0, vf=[], vs=[], un=[]))
                        a["first" if top == fw else "second" if top == sw_ else "other"] += 1; a["vf"].append(v[fw]); a["vs"].append(v[sw_]); a["un"].append(max(v[w] for w in WORDS if w not in (x1, x2)))
    sha_ok &= (hashlib.sha256(H.tobytes()).hexdigest() == h0)
st = lambda xs: [r3(min(xs)), r3(np.mean(xs)), r3(max(xs))]; out = {}
for (wn, cn, on), a in agg.items():
    out.setdefault(wn, {})["%s・%s" % (cn, on)] = dict(首位_先に書いた答え=a["first"], 首位_後に書いた答え=a["second"], 首位_ほか=a["other"], 先=st(a["vf"]), 後=st(a["vs"]), 後引く先=r3(np.mean(a["vs"]) - np.mean(a["vf"])), 関係の無い語の最大=st(a["un"]))
res = dict(初期波Hのsha256が前後で一致=bool(sha_ok), 処理の秒=r3(time.time() - t0), 方式=out)
json.dump(res, open(H_ + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(res["初期波Hのsha256が前後で一致"], res["処理の秒"])
for wn, o in out.items():
    print("####", wn)
    for k, v in o.items(): print("  ", k, json.dumps(v, ensure_ascii=False))
