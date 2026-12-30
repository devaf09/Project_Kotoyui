# order111 の受け渡し（#3426）。order110 の「人で読んだ後の波」を 9 状態、書き出す。思考ループは走らせない。
# 使い方: python export_states.py [出力先フォルダ]（省くと、今居る場所の order111_states。出力は Git の外に。manifest.json が照合の一覧）
# 渡す波は、人の案を当て終えた物。ret の口へそのまま 1 回渡す（もう一度、人の案を当てない）。
import sys, os, json, hashlib, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NT, SEEDS = 2048, 16, (92, 93)
out = sys.argv[1] if len(sys.argv) > 1 else "order111_states"
os.makedirs(out, exist_ok=True)
if os.listdir(out): sys.exit("出力先が空ではありません")
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
sha = lambda a: hashlib.sha256(np.ascontiguousarray(a).astype("<c16" if np.iscomplexobj(a) else "<f8").tobytes()).hexdigest()
NAMES = {"amb_mul_E": "① 丙に 2 件（T、X）。丙「8 日」の直後。掛け算。E あり。次の入力 1", "amb_mul_noE": "① 同。E なし",
         "T_Xopen_E": "② 明示 T の後。X は未回答。行の印は消えている。E あり。次の入力 2", "T_Xopen_noE": "② 同。E なし（波は E あり と同じ）",
         "T_Xans_E": "② 途中に 丙「X は 9 日」、その後に明示 T。E あり。次の入力 2", "T_Xans_noE": "② 同。E なし（波は E あり と同じ）",
         "reask_mul_E": "③ 丙「8 日」の後に、丙へ T を問い直した後。行は有効。掛け算。E あり。次の入力 2", "reask_mul_noE": "③ 同。E なし", "reask_raw": "③ の対照。抑えない読み（E に依らない）。次の入力 2"}
man = dict(仕様=dict(D=D, 型="complex128（リトルエンディアン）。照合値は、配列の生のバイトの sha256", 種=list(SEEDS), 組=NT,
        記号="order99 と同じ（items、people、days、cands_pairs は order99 の件フォルダの物を使う。ここでは sha256 だけ載せる）。次の入力は order108 の next_input_1、next_input_2 を使う（sha256 だけ載せる）",
        添字=dict(T="items[2]", X="items[6]", 本="items[3]", 物7="items[7]", 丙="people[2]", 丁="people[3]"), 組の番号={"T×丙": 24, "X×丙": 68, "本×丁": 36}, 状態=NAMES,
        波="read_名前.npy。待ちの板（初期の波を引き、依頼の記号の共役を掛けた波）を話者 people[2] で解いた物の得点 18 個に、行が有効なら (1 − w × 行の見立ての得点) を掛け、物の波を足し合わせて people[2] を掛けた波。長さ 2048",
        渡し方="ret の口へそのまま 1 回。人の案をもう一度当てない"), 件=[])
for sd in SEEDS:
    for q_ in range(NT):
        t = "種%d#%d" % (sd, q_)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); K, U, T, HON = items[:4]; X6 = items[6]
        ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(11)]); KO, OT, HE, TE = ppl[:4]
        days = np.stack([sym("日%d#%s" % (i, t)) for i in range(16)])
        r, q = sym("依頼#" + t), sym("経路_物を補う#" + t)
        pairs = (items[:, None, :] * ppl[None, :, :]).reshape(-1, D)
        B1 = R.LongMemory(sym("初期板1#" + t), ppl); B1.write_relearn(K * r, KO); B1.write_relearn(U * r, OT)
        a = sc(np.conj(r * KO) * (B1.Y - B1.H), items); P1 = (a[:, None] * items).sum(0); n1 = float((a ** 2).sum()); m = float(sc(P1, U[None, :])[0])
        def w_of(g):
            E = np.zeros(D, np.complex128)
            if g: E = E + r * q * (m + 1j * (n1 - m))
            z = complex(np.mean(np.conj(r * q) * E)); return (1 + z.real) / (1 + z.real + z.imag)
        B2 = R.LongMemory(sym("初期板2#" + t), ppl); B2.write_relearn(T * r, HE); B2.write_relearn(X6 * r, HE); B2.write_relearn(HON * r, TE); W0b = B2.Y - B2.H
        cancel = lambda Wb, Y: Wb - Y * r * HE * float(sc(np.conj(Y * r) * Wb, ppl)[2])
        def ask(Wb, Y):
            s_ = sc(np.conj(Y * r) * Wb, ppl); j_ = int(np.argmax(s_)); return Wb - Y * r * s_[j_] * ppl[j_] + Y * r * HE
        a2 = sc(np.conj(r * HE) * W0b, items)                      # 行の記録: 見立ての得点
        def read(Wb, w):                                            # w が None なら抑えない
            s = sc(np.conj(HE) * np.conj(r) * Wb, items)
            if w is not None: s = s * (1 - w * a2)
            return (s[:, None] * items).sum(0) * HE, s
        Wre = ask(W0b, T); Wo = cancel(W0b, T); Wa = cancel(cancel(W0b, X6), T)
        st = {"amb_mul_E": read(W0b, w_of(True)), "amb_mul_noE": read(W0b, w_of(False)), "T_Xopen_E": read(Wo, None), "T_Xopen_noE": read(Wo, None), "T_Xans_E": read(Wa, None), "T_Xans_noE": read(Wa, None),
              "reask_mul_E": read(Wre, w_of(True)), "reask_mul_noE": read(Wre, w_of(False)), "reask_raw": read(Wre, None)}
        d = os.path.join(out, "s%d_%02d" % (sd, q_)); os.makedirs(d)
        rec = dict(件="s%d_%02d" % (sd, q_), 種=sd, 組=q_, w_Eあり="%.10f" % w_of(True), 行の見立ての得点=["%.10f" % v for v in a2],
                   記号のsha256=dict(items=sha(items), people=sha(ppl), days=sha(days), cands_pairs=sha(pairs), next_input_1=sha(ppl[2] * days[1]), next_input_2=sha(items[7] * ppl[2] * days[5])), ファイル={})
        for name in NAMES:
            G, s = st[name]; c = sc(G, pairs); o = np.argsort(-c); oth = np.delete(c, [24, 68, 36])
            np.save(os.path.join(d, "read_%s.npy" % name), G); np.save(os.path.join(d, "c_%s.npy" % name), c)
            rec["ファイル"]["read_" + name] = dict(sha256=sha(G), 大きさ=float(np.mean(np.abs(G) ** 2)), T丙=float(c[24]), X丙=float(c[68]), 本丁=float(c[36]), ほかの最大=float(oth.max()), ほかの最小=float(oth.min()), 首位=int(o[0]), 二位=int(o[1]), 成分のsha256=sha(c), 物の得点=["%.10f" % v for v in s])
        man["件"].append(rec)
json.dump(man, open(os.path.join(out, "manifest.json"), "w"), ensure_ascii=False, indent=1)
A = lambda v: "%.2f(%.2f〜%.2f)" % (float(np.mean(v)), min(v), max(v))
for name in NAMES:
    f = [x["ファイル"]["read_" + name] for x in man["件"]]
    print("%s: T×丙 %s X×丙 %s 本×丁 %s 大きさ %.3f(%.3f〜%.3f) ほかの最大 %s 最小 %s 首位 T %d X %d 本×丁 %d ほか %d｜T と X の差が 0.03 以内 %d" % (name, A([x["T丙"] for x in f]), A([x["X丙"] for x in f]), A([x["本丁"] for x in f]), np.mean([x["大きさ"] for x in f]), min(x["大きさ"] for x in f), max(x["大きさ"] for x in f), A([x["ほかの最大"] for x in f]), A([x["ほかの最小"] for x in f]),
          sum(x["首位"] == 24 for x in f), sum(x["首位"] == 68 for x in f), sum(x["首位"] == 36 for x in f), sum(x["首位"] not in (24, 68, 36) for x in f), sum(abs(x["T丙"] - x["X丙"]) <= 0.03 for x in f)))
