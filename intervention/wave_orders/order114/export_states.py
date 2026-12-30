# order114 の受け渡し（#3466）。order113 の確かめの板（中身は 物 × 話者）を、2 行目の話者で読んだ後の波を書き出す。思考ループは走らせない。
# 使い方: python export_states.py [出力先フォルダ]（省くと、今居る場所の order114_states。出力は Git の外に。manifest.json が照合の一覧）
# 渡す波は、話者で読み終えた物。ret の口へそのまま 1 回渡す。2 行目の報告そのものの確かめの量は入れていない。
import sys, os, json, hashlib, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NT, SEEDS = 2048, 16, (96, 97)
out = sys.argv[1] if len(sys.argv) > 1 else "order114_states"
os.makedirs(out, exist_ok=True)
if os.listdir(out): sys.exit("出力先が空ではありません")
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
sha = lambda a: hashlib.sha256(np.ascontiguousarray(a).astype("<c16" if np.iscomplexobj(a) else "<f8").tobytes()).hexdigest()
PREV = {"経験あり": ((0, 0, 0), (3, 0, 0), (0, 1, 1), (2, 1, 2)), "無関係": ((1, 0, 0), (3, 0, 0), (1, 1, 1), (2, 1, 2))}   # order113 と同じ（話者、物、日）
NAMES = {"chk_E": "確かめの波。経験あり（甲が 1 回合い 1 回直された）。甲で読む。次の入力は next_ko", "chk_noE": "確かめの波。経験を除く（全部 0）。next_ko", "chk_other": "確かめの波。別人の経験（乙が直された）。甲で読む。next_ko",
         "chk_E_spk_otsu": "確かめの波。経験あり。乙で読む。次の入力は next_otsu", "fact_E": "対照。今日の事実（物6 × 甲、量 w）を同じ形で。経験あり。next_ko", "fact_noE": "対照。同。経験を除く（量 1）。next_ko"}
man = dict(仕様=dict(D=D, 型="complex128（リトルエンディアン）。照合値は、配列の生のバイトの sha256", 種=list(SEEDS), 組=NT, 記号="件フォルダに items（18）、people（11）、days（16）、cands_pairs（198 = 物 i × 人 j、番号 i×11+j）を書き出す",
        添字=dict(今日の物="items[6]", 次の入力の物="items[7]", 甲="people[0]", 乙="people[1]", 今日の日="days[3]", 次の入力の日="days[5]"), 組の番号={"物6×甲": 66, "物6×乙": 67, "物7×甲": 77, "物7×乙": 78}, 状態=NAMES,
        次の入力={"next_ko": "items[7] × people[0] × days[5]（甲の別件。物6 も 日3 も入らない）", "next_otsu": "items[7] × people[1] × days[5]"},
        波="read_名前.npy。確かめの板（(1 − w) × 物6 × 甲 × 確かめの合図）から合図を解き、読む話者で解いた物の得点 18 個で物の波を足し合わせ、読む話者を掛けた波。事実の対照は、量を w にした同じ形",
        渡し方="ret の口へそのまま 1 回。受け渡しだけ切る条件は、何も渡さない"), 件=[])
o113 = {(x["種"], x["組"], x["群"], x["今日の話者"]): x for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "order113", "result.json")))["今日"]} if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "order113", "result.json")) else None
for sd in SEEDS:
    for q_ in range(NT):
        t = "種%d#%d" % (sd, q_)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(11)]); days = np.stack([sym("日%d#%s" % (i, t)) for i in range(16)])
        rf, rs, rc, rep = sym("事実#" + t), sym("出どころ#" + t), sym("確かめ#" + t), sym("報告の合図#" + t)
        pairs = (items[:, None, :] * ppl[None, :, :]).reshape(-1, D)
        def w_of(g):
            if g is None: return 1.0
            F = R.LongMemory(sym("前日の事実#" + t), days); Sb = R.LongMemory(sym("前日の出どころ#" + t), ppl); E = np.zeros(D, np.complex128)
            for sp, it, dy in PREV[g]:
                j, s = F.write_relearn(items[it] * rf, days[dy]); p = Sb.read(items[it] * days[j] * rs); pw = (p[:, None] * ppl).sum(0)
                E = E + rep * pw * (s if j == dy else 1j * s); Sb.write_plain(items[it] * days[dy] * rs, ppl[sp])
            z = complex(np.mean(np.conj(rep * ppl[0]) * E)); return (1 + z.real) / (1 + z.real + z.imag)
        def read(amount, spk):
            C = amount * items[6] * ppl[0] * rc; s = sc(np.conj(rc * ppl[spk]) * C, items); return (s[:, None] * items).sum(0) * ppl[spk], s
        wE, wO = w_of("経験あり"), w_of("無関係")
        st = {"chk_E": read(1 - wE, 0), "chk_noE": read(0.0, 0), "chk_other": read(1 - wO, 0), "chk_E_spk_otsu": read(1 - wE, 1), "fact_E": read(wE, 0), "fact_noE": read(1.0, 0)}
        d = os.path.join(out, "s%d_%02d" % (sd, q_)); os.makedirs(d)
        rec = dict(件="s%d_%02d" % (sd, q_), 種=sd, 組=q_, w_経験あり="%.12f" % wE, w_別人="%.12f" % wO, 記号のsha256={}, ファイル={})
        for name, arr in (("items", items), ("people", ppl), ("days", days), ("cands_pairs", pairs), ("next_ko", items[7] * ppl[0] * days[5]), ("next_otsu", items[7] * ppl[1] * days[5])):
            np.save(os.path.join(d, name + ".npy"), arr); rec["記号のsha256"][name] = sha(arr)
        for name in NAMES:
            G, s = st[name]; c = sc(G, pairs); tg = 67 if name == "chk_E_spk_otsu" else 66; oth = np.delete(c, tg); o = np.argsort(-c)
            np.save(os.path.join(d, "read_%s.npy" % name), G); np.save(os.path.join(d, "c_%s.npy" % name), c)
            rec["ファイル"]["read_" + name] = dict(sha256=sha(G), 大きさ=float(np.mean(np.abs(G) ** 2)), 対象=float(c[tg]), 対象の番号=tg, 物7甲=float(c[77]), ほかの最大=float(oth.max()), ほかの最小=float(oth.min()), 首位=int(o[0]), 成分のsha256=sha(c))
        a, b = st["chk_E"][0], st["fact_E"][0]
        rec["確かめと事実"] = dict(余弦="%.12f" % float(np.real(np.vdot(a, b)) / np.sqrt(np.vdot(a, a).real * np.vdot(b, b).real)), 大きさの比=float(np.vdot(a, a).real / np.vdot(b, b).real), 成分の比=float(sc(a, pairs)[66] / sc(b, pairs)[66]))
        if o113: rec["order113との照合"] = dict(wの差=abs(wE - o113[(sd, q_, "経験あり", "甲")]["w"]), 別人のwの差=abs(wO - o113[(sd, q_, "無関係", "甲")]["w"]), 確かめの成分の差=abs(sc(np.conj(rc) * (1 - wE) * items[6] * ppl[0] * rc, pairs)[66] - o113[(sd, q_, "経験あり", "甲")]["確かめ"]),
                                         別人の負が同じ件=bool((1 - wO < 0) == (o113[(sd, q_, "無関係", "甲")]["確かめ"] < 0)))
        man["件"].append(rec)
json.dump(man, open(os.path.join(out, "manifest.json"), "w"), ensure_ascii=False, indent=1)
A = lambda v: "%.2f(%.2f〜%.2f)" % (float(np.mean(v)), min(v), max(v))
for name in NAMES:
    f = [x["ファイル"]["read_" + name] for x in man["件"]]
    print("%s: 対象 %s 大きさ %.4f(%.4f〜%.4f) ほかの最大 %.3f 最小 %.3f 物7×甲 %s 首位が対象 %d/32 対象が負 %d/32" % (name, A([x["対象"] for x in f]), np.mean([x["大きさ"] for x in f]), min(x["大きさ"] for x in f), max(x["大きさ"] for x in f), max(x["ほかの最大"] for x in f), min(x["ほかの最小"] for x in f), A([x["物7甲"] for x in f]), sum(x["首位"] == x["対象の番号"] for x in f), sum(x["対象"] < 0 for x in f)))
k = [x["確かめと事実"] for x in man["件"]]
print("確かめと事実: 余弦 最小 %.12f｜大きさの比 %s｜成分の比 %s" % (min(float(x["余弦"]) for x in k), A([x["大きさの比"] for x in k]), A([x["成分の比"] for x in k])))
if o113:
    k = [x["order113との照合"] for x in man["件"]]; print("order113 との照合: w の差 最大 %.1e 別人 %.1e｜確かめの成分の差 最大 %.3f｜別人の負が同じ件 %d/32" % (max(x["wの差"] for x in k), max(x["別人のwの差"] for x in k), max(x["確かめの成分の差"] for x in k), sum(x["別人の負が同じ件"] for x in k)))
