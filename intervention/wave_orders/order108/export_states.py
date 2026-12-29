# order108 の受け渡し（#3409）。order107 の別案の待ちの板から、12 状態の波を作って書き出す。思考ループは走らせない。
# 使い方: python export_states.py [出力先フォルダ]（省くと、今居る場所の order108_states。出力は Git の外に。manifest.json が照合の一覧）
# 記号（order99 と同じ）: T = items[2]、X = items[6]、本 = items[3]、物7 = items[7]。丙 = people[2]、丁 = people[3]。6 日 = days[0]、8 日 = days[1]、9 日 = days[2]、次の入力の日 = days[5]。
import sys, os, json, hashlib, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NT, SEEDS = 2048, 16, (92, 93)
out = sys.argv[1] if len(sys.argv) > 1 else "order108_states"
os.makedirs(out, exist_ok=True)
if os.listdir(out): sys.exit("出力先が空ではありません")
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
sha = lambda a: hashlib.sha256(np.ascontiguousarray(a).astype("<c16" if np.iscomplexobj(a) else "<f8").tobytes()).hexdigest()
NAMES = {"before2": "曖昧な行の前。丙に T と X の 2 件、丁に 本。誰も答えていない",
         "amb1_E": "(1) 丙に 1 件（T）。丙「8 日」の直後。別案。E あり", "amb1_noE": "(1) 同。E なし", "amb2_E": "(1) 丙に 2 件（T、X）。丙「8 日」の直後。別案。E あり", "amb2_noE": "(1) 同。E なし",
         "T_Xopen_E": "(2) 丙に 2 件。その後に明示 T（別案の取り消しと書き直し）。X は未回答。E あり", "T_Xopen_noE": "(2) 同。E なし",
         "T_Xans_E": "(2) 丙に 2 件。曖昧な行の後に 丙「X は 9 日」、その後に明示 T。E あり", "T_Xans_noE": "(2) 同。E なし",
         "ref1": "参照。丙に 1 件。初めから 丙「T は 8 日」", "ref2_Xopen": "参照。丙に 2 件。初めから 丙「T は 8 日」。X は未回答", "ref2_Xans": "参照。丙に 2 件。丙「T は 8 日」の後に 丙「X は 9 日」"}
man = dict(仕様=dict(D=D, 型="complex128（リトルエンディアン）。照合値は、配列の生のバイトの sha256", 種=list(SEEDS), 組=NT, 記号="order99 と同じ（items、people、days、cands_pairs は order99 の件フォルダの物を使う。ここでは sha256 だけ載せる）",
        添字=dict(T="items[2]", X="items[6]", 本="items[3]", 物7="items[7]", 丙="people[2]", 丁="people[3]", 日8="days[1]", 日9="days[2]", 次の入力の日="days[5]"),
        組の番号={"T×丙": 24, "X×丙": 68, "本×丁": 36}, 状態=NAMES, ret="待ちの板から初期の波を引き、依頼の記号の共役を掛けた波（長さ 2048）",
        次の入力={"next_input_1": "people[2] × days[1]（丙「8 日」。物を入れない。(1) 用）", "next_input_2": "items[7] × people[2] × days[5]（丙の、T にも X にも触れない 1 行。(2) と参照用）"},
        人の案の照合="ret_amb2_E に、話者 people[2] で人の案を当てた戻りの、T × 丙 と X × 丙 の成分と大きさを、件ごとに載せる"), 件=[])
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
        def board(npend):
            B2 = R.LongMemory(sym("初期板2#" + t), ppl); B2.write_relearn(T * r, HE)
            if npend == 2: B2.write_relearn(X6 * r, HE)
            B2.write_relearn(HON * r, TE); return B2.Y - B2.H
        cancel = lambda Wb, Y: Wb - Y * r * HE * float(sc(np.conj(Y * r) * Wb, ppl)[2])   # 明示: 読んで話者の分を引く
        def amb(Wb, g):
            a2 = sc(np.conj(r * HE) * Wb, items); P = (a2[:, None] * items).sum(0); dW = -w_of(g) * P * r * HE; return Wb + dW, dW
        st = {"before2": board(2), "ref1": cancel(board(1), T), "ref2_Xopen": cancel(board(2), T), "ref2_Xans": cancel(cancel(board(2), T), X6)}
        for g, tag in ((True, "E"), (False, "noE")):
            st["amb1_" + tag] = amb(board(1), g)[0]
            Wa, dW = amb(board(2), g); st["amb2_" + tag] = Wa
            st["T_Xopen_" + tag] = cancel(Wa - dW, T)
            st["T_Xans_" + tag] = cancel(cancel(Wa, X6) - dW, T)
        d = os.path.join(out, "s%d_%02d" % (sd, q_)); os.makedirs(d)
        rec = dict(件="s%d_%02d" % (sd, q_), 種=sd, 組=q_, 記号のsha256=dict(items=sha(items), people=sha(ppl), days=sha(days), cands_pairs=sha(pairs)), ファイル={})
        for name in NAMES:
            Q = np.conj(r) * st[name]; w0 = sc(Q, pairs); o = np.argsort(-w0)
            np.save(os.path.join(d, "ret_%s.npy" % name), Q); np.save(os.path.join(d, "w0_%s.npy" % name), w0)
            rec["ファイル"]["ret_" + name] = dict(sha256=sha(Q), 大きさ=float(np.mean(np.abs(Q) ** 2)), W0_T丙=float(w0[24]), W0_X丙=float(w0[68]), W0_本丁=float(w0[36]), W0_ほかの最大=float(np.delete(w0, [24, 68, 36]).max()), W0_首位=int(o[0]), W0_2位=int(o[1]), W0_sha256=sha(w0))
        for name, x in (("next_input_1", ppl[2] * days[1]), ("next_input_2", items[7] * ppl[2] * days[5])):
            np.save(os.path.join(d, name + ".npy"), x); rec["ファイル"][name] = dict(sha256=sha(x))
        Q = np.conj(r) * st["amb2_E"]; s_ = sc(Q * np.conj(ppl[2]), items); G = (s_[:, None] * items).sum(0) * ppl[2]; c = sc(G, pairs)
        rec["人の案の照合"] = dict(T丙="%.10f" % c[24], X丙="%.10f" % c[68], 大きさ="%.10f" % np.mean(np.abs(G) ** 2), sha256=sha(G))
        rec["同じ波か"] = dict(Xopen_EとnoE=float(np.max(np.abs(st["T_Xopen_E"] - st["T_Xopen_noE"]))), Xopen_Eと参照=float(np.max(np.abs(st["T_Xopen_E"] - st["ref2_Xopen"]))))
        man["件"].append(rec)
json.dump(man, open(os.path.join(out, "manifest.json"), "w"), ensure_ascii=False, indent=1)
A = lambda v: "%.2f(%.2f〜%.2f)" % (float(np.mean(v)), min(v), max(v))
print("件", len(man["件"]), "同じ波か（差の最大）", "E と E なし %.1e" % max(x["同じ波か"]["Xopen_EとnoE"] for x in man["件"]), "E と参照 %.1e" % max(x["同じ波か"]["Xopen_Eと参照"] for x in man["件"]))
for name in NAMES:
    f = [x["ファイル"]["ret_" + name] for x in man["件"]]
    print("%s: T×丙 %s X×丙 %s 本×丁 %s ほかの最大 %s 大きさ %s 首位 本×丁 %d T %d X %d" % (name, A([x["W0_T丙"] for x in f]), A([x["W0_X丙"] for x in f]), A([x["W0_本丁"] for x in f]), A([x["W0_ほかの最大"] for x in f]), A([x["大きさ"] for x in f]), sum(x["W0_首位"] == 36 for x in f), sum(x["W0_首位"] == 24 for x in f), sum(x["W0_首位"] == 68 for x in f)))
