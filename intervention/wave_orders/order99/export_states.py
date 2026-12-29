# order99 の受け渡し（#3351）。order98 の状態から、5 条件の波と候補を作って書き出す。思考ループは走らせない。
# 使い方: python export_states.py [出力先フォルダ]（省くと、今居る場所の order99_states。出力は Git の外に。manifest.json が照合の一覧）
import sys, os, json, hashlib, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NB, NT, SEEDS = 2048, 32, 16, (92, 93)
out = sys.argv[1] if len(sys.argv) > 1 else "order99_states"
os.makedirs(out, exist_ok=True)
if os.listdir(out): sys.exit("出力先が空ではありません")
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
sha = lambda a: hashlib.sha256(np.ascontiguousarray(a).astype("<c16" if np.iscomplexobj(a) else "<f8").tobytes()).hexdigest()
size = lambda a: float(np.mean(np.abs(a) ** 2))
man = dict(仕様=dict(D=D, 型="complex128（リトルエンディアン）。照合値は、配列の生のバイトの sha256", 種=list(SEEDS), 組=NT, 候補="物 18 × 人 11 = 198 組。全条件で同じ。正解の印なし。順は 物 i × 人 j が i*11+j",
        条件={"ambiguous": "E あり。丙「8 日」の直後（order98 の主、直後）", "resolved": "E あり。その後に丙「T の事だよ」（order98 の主、(a)。読んで話者の分だけ引く）", "no_experience": "E なし。丙「8 日」の直後",
            "unrelated": "E あり。T × 丙 の問いの代わりに、物5 × 人4 の問いを同じ手順で立て、人4 が「8 日」と物の語なしで答えた直後（同じ w の仕組みで残った待ち。手で 0.5 は置いていない）", "no_board": "ret を渡さない（ファイル無し）"},
        ret="待ちの板から初期の波を引き、依頼の記号の共役を掛けた波（長さ 2048）。大きさは mean(abs(x)**2)", W0="内積の実部 ÷ D（R.scores）。候補 198 組との得点"), 件=[])
for sd in SEEDS:
    tg = "種%d" % sd
    for q_ in range(NT):
        t = "%s#%d" % (tg, q_)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); K, U, T, HON = items[:4]
        ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(11)]); KO, OT, HE, TE = ppl[:4]
        days = np.stack([sym("日%d#%s" % (i, t)) for i in range(16)])
        r, q = sym("依頼#" + t), sym("経路_物を補う#" + t)
        pairs = (items[:, None, :] * ppl[None, :, :]).reshape(-1, D)
        B1 = R.LongMemory(sym("初期板1#" + t), ppl); B1.write_relearn(K * r, KO); B1.write_relearn(U * r, OT)
        a = sc(np.conj(r * KO) * (B1.Y - B1.H), items); P1 = (a[:, None] * items).sum(0); n1 = float((a ** 2).sum()); m = float(sc(P1, U[None, :])[0])
        def state(g, X, who, follow):
            E = np.zeros(D, np.complex128)
            if g: E = E + r * q * (m + 1j * (n1 - m))
            z = complex(np.mean(np.conj(r * q) * E)); w = (1 + z.real) / (1 + z.real + z.imag)
            B2 = R.LongMemory(sym("初期板2#" + t), ppl); B2.write_relearn(X * r, who); B2.write_relearn(HON * r, TE)
            a2 = sc(np.conj(r * who) * (B2.Y - B2.H), items); P = (a2[:, None] * items).sum(0)
            Wb = (B2.Y - B2.H) - w * P * r * who
            if follow: b = sc(np.conj(X * r) * Wb, ppl); Wb = Wb - X * r * who * float(b[2])
            return np.conj(r) * Wb, w
        d = os.path.join(out, "s%d_%02d" % (sd, q_)); os.makedirs(d)
        rec = dict(件="s%d_%02d" % (sd, q_), 種=sd, 組=q_, 待ちの組={"T×丙": 2 * 11 + 2, "本×丁": 3 * 11 + 3, "無関係（物5×人4）": 5 * 11 + 4}, ファイル={})
        def put(name, arr, extra=None):
            np.save(os.path.join(d, name + ".npy"), arr); e = dict(sha256=sha(arr), 形=list(arr.shape), 大きさ=size(arr)); e.update(extra or {}); rec["ファイル"][name] = e
        put("cands_pairs", pairs); put("items", items); put("people", ppl); put("days", days)
        for name, args in (("ret_ambiguous", (True, T, HE, False)), ("ret_resolved", (True, T, HE, True)), ("ret_no_experience", (False, T, HE, False)), ("ret_unrelated", (True, items[5], ppl[4], False))):
            Q, w = state(*args); w0 = sc(Q, pairs); o = np.argsort(-w0)
            put(name, Q, dict(w=w, W0_T丙=float(w0[24]), W0_本丁=float(w0[36]), W0_無関係=float(w0[59]), W0_首位=int(o[0]), W0_2位=int(o[1]), W0_2位の得点=float(w0[o[1]]), W0_最小=float(w0.min()), W0_sha256=sha(w0)))
            np.save(os.path.join(d, name.replace("ret_", "w0_") + ".npy"), w0)
        man["件"].append(rec)
json.dump(man, open(os.path.join(out, "manifest.json"), "w"), ensure_ascii=False, indent=1)
print("件", len(man["件"]))
for name in ("ret_ambiguous", "ret_resolved", "ret_no_experience", "ret_unrelated"):
    f = [x["ファイル"][name] for x in man["件"]]; g = lambda k: "%.2f(%.2f〜%.2f)" % (np.mean([x[k] for x in f]), min(x[k] for x in f), max(x[k] for x in f))
    print(name, "T×丙", g("W0_T丙"), "本×丁", g("W0_本丁"), "無関係", g("W0_無関係"), "2位の得点", g("W0_2位の得点"), "大きさ", g("大きさ"), "首位が本×丁", sum(x["W0_首位"] == 36 for x in f), "2位が T×丙", sum(x["W0_2位"] == 24 for x in f), "2位が無関係", sum(x["W0_2位"] == 59 for x in f))
