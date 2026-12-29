import sys, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn", "_candidate_pending"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R, kotoyui_pending as P
D = 2048; sym = lambda n: S.sym(n, D).astype(np.complex128)
ok = 0
for tag in ("a", "b", "c", "d", "e", "f"):
    who = np.stack([sym("相手%d#%s" % (i, tag)) for i in range(9)]); things = np.stack([sym("物%d#%s" % (i, tag)) for i in range(20)])
    k = sym("名#" + tag); others = [sym("ほかの名%d#%s" % (i, tag)) for i in range(8)]
    F = R.LongMemory(sym("事実#" + tag), things); F.write_relearn(k * who[0], things[0]); F.write_relearn(k * who[1], things[1])
    b = P.PendingBoard(sym("板#" + tag), who, sym("依頼#" + tag))
    for i in range(8): b.ask(others[i], who[3 + i % 6])
    # 1) 依頼の相手が板から読める。照らすと、その相手の発言が出る
    b.ask(k, who[0]); s1 = b.read(k); f1 = F.read(k * b.beam(k))
    # 2) 返事の後は、板から消える（相手は渡していない）
    j, sc = b.answered(k); s2 = b.read(k)
    # 3) 同じ返事がもう一度来ても、負の痕を作らない。その後の再依頼が通る
    b.answered(k); s3 = b.read(k); b.ask(k, who[0]); s4 = b.read(k)
    # 4) 上限の形は、再掲の後の再依頼を失う
    b2 = P.PendingBoard(sym("板#" + tag), who, sym("依頼#" + tag)); b2.ask(k, who[0]); b2.answered_by(k, who[0]); b2.answered_by(k, who[0]); neg = b2.read(k)[0]; b2.ask(k, who[0]); lost = b2.read(k)[0]
    # 5) ほかの名の依頼は残る
    keep = sum(int(np.argmax(b.read(others[i])) == 3 + i % 6) for i in range(8))
    good = (int(np.argmax(s1)) == 0 and s1[0] > 0.8 and f1[0] > 0.2 and j == 0 and abs(s2[0]) < 0.05 and abs(s3[0]) < 0.05 and int(np.argmax(s4)) == 0 and s4[0] > 0.9
            and neg < -0.9 and abs(lost) < 0.1 and keep == 8)
    ok += good
assert ok >= 5, ok
print("ok", ok, "/ 6")
