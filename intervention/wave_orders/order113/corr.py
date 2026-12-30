# order113（#3456、predict.md の条件）。python corr.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NT, SEEDS = 2048, 16, (96, 97)
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
PREV = {"経験あり": ((0, 0, 0), (3, 0, 0), (0, 1, 1), (2, 1, 2)), "無関係": ((1, 0, 0), (3, 0, 0), (1, 1, 1), (2, 1, 2)), "合っただけ": ((0, 0, 0), (3, 0, 0), (0, 1, 1), (2, 1, 1)), "経験なし": ()}   # （話者、物、日）
rows, lines = [], []
for sd in SEEDS:
    for q_ in range(NT):
        t = "種%d#%d" % (sd, q_)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(11)]); days = np.stack([sym("日%d#%s" % (i, t)) for i in range(16)])
        rf, rs, rc, rep = sym("事実#" + t), sym("出どころ#" + t), sym("確かめ#" + t), sym("報告の合図#" + t)
        pairs = (items[:, None, :] * ppl[None, :, :]).reshape(-1, D); idays = (items[:, None, :] * days[None, :, :]).reshape(-1, D)
        for g, pl in PREV.items():
            F = R.LongMemory(sym("前日の事実#" + t), days); Sb = R.LongMemory(sym("前日の出どころ#" + t), ppl); E = np.zeros(D, np.complex128)
            for ln, (sp, it, dy) in enumerate(pl, 1):
                j, s = F.write_relearn(items[it] * rf, days[dy]); p = Sb.read(items[it] * days[j] * rs); pw = (p[:, None] * ppl).sum(0)
                same = j == dy; E = E + rep * pw * (s if same else 1j * s); Sb.write_plain(items[it] * days[dy] * rs, ppl[sp])
                o = np.argsort(-p); lines.append(dict(種=sd, 組=q_, 群=g, 行=ln, 引いた量=s, 同じ日=bool(same), 引いた日=j, 出どころの首位=int(o[0]), 首位の得点=float(p[o[0]]), 二位の得点=float(p[o[1]])))
            for spk, tag in ((0, "甲"), (1, "乙")):
                z = complex(np.mean(np.conj(rep * ppl[spk]) * E)); w = (1 + z.real) / (1 + z.real + z.imag)
                F2 = np.zeros(D, np.complex128) + w * items[6] * rf * days[3]; C = (1 - w) * items[6] * ppl[spk] * days[3] * rc
                f = sc(np.conj(items[6] * rf) * F2, days); c = sc(np.conj(rc * days[3]) * C, pairs); tgt = 66 + spk; rd = sc(np.conj(rc * ppl[spk]) * C, idays)
                rows.append(dict(種=sd, 組=q_, 群=g, 今日の話者=tag, Re=z.real, Im=z.imag, w=w, 事実=float(f[3]), 事実の対象外の最大=float(np.abs(np.delete(f, 3)).max()), 確かめ=float(c[tgt]), 確かめの対象外の最大=float(np.abs(np.delete(c, tgt)).max()),
                                 読み=float(rd[6 * 16 + 3]), 読みの対象外の最大=float(np.abs(np.delete(rd, 6 * 16 + 3)).max())))
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 組=NT, 型="complex128"), 前の日の行=lines, 今日=rows), open("result.json", "w"), ensure_ascii=False)
A = lambda v: "%.2f(%.2f〜%.2f)" % (float(np.mean(v)), min(v), max(v))
for g in ("経験あり", "無関係", "合っただけ"):
    for ln in range(1, 5):
        ll = [x for x in lines if x["群"] == g and x["行"] == ln]
        print("前の日｜%s｜%d 行目: 引いた量 %s｜同じ日 %d/32｜出どころの首位 甲 %d 乙 %d 丁 %d ほか %d｜首位の得点 %s 2 位 %s" % (g, ln, A([x["引いた量"] for x in ll]), sum(x["同じ日"] for x in ll), sum(x["出どころの首位"] == 0 for x in ll), sum(x["出どころの首位"] == 1 for x in ll), sum(x["出どころの首位"] == 3 for x in ll), sum(x["出どころの首位"] not in (0, 1, 3) for x in ll), A([x["首位の得点"] for x in ll]), A([x["二位の得点"] for x in ll])))
for tag in ("甲", "乙"):
    for g in PREV:
        rr = [x for x in rows if x["群"] == g and x["今日の話者"] == tag]
        print("今日の話者 %s｜%s: Re %s Im %s w %s｜事実 %s（対象外 %.3f）｜確かめ %s（対象外 %.3f）｜読み %s（対象外 %.3f）｜確かめが負 %d/32" % (tag, g, A([x["Re"] for x in rr]), A([x["Im"] for x in rr]), A([x["w"] for x in rr]), A([x["事実"] for x in rr]), max(x["事実の対象外の最大"] for x in rr), A([x["確かめ"] for x in rr]), max(x["確かめの対象外の最大"] for x in rr), A([x["読み"] for x in rr]), max(x["読みの対象外の最大"] for x in rr), sum(x["確かめ"] < 0 for x in rr)))
