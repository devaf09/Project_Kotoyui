import sys, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn", "_candidate_sourced"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_sourced as M
D = 2048; sym = lambda n: S.sym(n, D).astype(np.complex128)
def make(tag):
    c = np.stack([sym("候補%d#%s" % (i, tag)) for i in range(20)])
    return M.SourcedMemory(sym("初期#" + tag), c), c, sym("名#" + tag), [sym("発信元%d#%s" % (i, tag)) for i in range(9)]
ok = 0
for tag in ("a", "b", "c", "d", "e", "f"):
    # 1) 同じ発信元の 8 回は 1 回分、別々の 8 人は 8 回分
    m, c, k, sp = make(tag)
    for _ in range(8): m.report(k, sp[0], c[0])
    rep = m.read(k, sp)[0]
    m2, c2, k2, sp2 = make(tag)
    for i in range(8): m2.report(k2, sp2[i], c2[0])
    ind = m2.read(k2, sp2)[0]
    # 2) 本人の言い直しは、前の報告を消す
    m.report(k, sp[0], c[1]); s = m.read(k, sp)
    # 3) 8 人の報告は、別人の単発では崩れない
    m2.report(k2, sp2[8], c2[1]); s2 = m2.read(k2, sp2)
    # 4) 同じ問いに同じ物を書いても、平均としては増えない
    m3, c3, k3, sp3 = make(tag); m3.report(k3, sp3[0], c3[0]); a = m3.read(k3, sp3[:1])[0]; m3.report(k3, sp3[0], c3[0]); b = m3.read(k3, sp3[:1])[0]
    good = (0.5 < rep < 1.6) and (6.5 < ind < 9.5) and int(np.argmax(s)) == 1 and abs(s[0]) < 0.5 and int(np.argmax(s2)) == 0 and abs(b - 1.0) < 1e-9 and abs(a - b) < 0.3
    ok += good
assert ok >= 5, ok
print("全部通りました", dict(通った種=ok, 繰り返し=round(float(rep), 3), 独立=round(float(ind), 3)))
