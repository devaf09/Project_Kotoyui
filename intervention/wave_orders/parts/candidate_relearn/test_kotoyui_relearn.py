import sys
sys.path[:0] = ["/mnt/project-files/kotoyui_parts_lib/symwave", "/mnt/project-files/kotoyui_parts_lib/_candidate_wavememory", "."]
import numpy as np, kotoyui_symwave as S, kotoyui_wavememory as W, kotoyui_relearn as R
D, NB = 2048, 32
def sym(n): return S.sym(n, D).astype(np.complex128)
nm = [sym("名%d" % j) for j in range(NB)]; th = [sym("物%d" % j) for j in range(NB)]
k, old, new = sym("対象"), sym("旧"), sym("新"); cands = np.stack(th + [old, new]); OLD, NEW = NB, NB + 1
def long(plain=False):
    m = R.LongMemory(sym("初期足"), cands)
    for j in range(NB): (m.write_plain if plain else m.write_relearn)(nm[j], th[j])
    for _ in range(8): (m.write_plain if plain else m.write_relearn)(k, old)
    return m
bg = lambda m: sum(int(np.argmax(m.read(nm[j])) == j) for j in range(NB))
# 1) 普通に足すと、8 回の反復の後の訂正は通らない。引いてから書くと通り、反復しても 1.0 で止まる
p = long(True); p.write_plain(k, new); assert np.argmax(p.read(k)) == OLD
m = long(); assert abs(m.read(k)[OLD] - 1) < 0.1
j, s = m.write_relearn(k, new); r = m.read(k)
assert j == OLD and np.argmax(r) == NEW and abs(r[OLD]) < 0.15 and bg(m) == NB, (j, r[OLD], r[NEW], bg(m))
# 2) 旧を候補から除くと、旧が残る
m = long(); m.write_relearn(k, new, exclude=OLD); assert m.read(k)[OLD] > 0.8
# 3) 短期に新が在る直後は、重み付きの転送で新が首位。短期に無い時は、1 回の転送では旧が首位で残る
def short(has_new):
    s = W.Memory("W27", [sym("初期位")])
    for j in range(NB): s.write(nm[j], th[j])
    if has_new: s.write(k, new)
    return s
m = long(); j, w = R.transfer(short(True), m, k); assert j == NEW and w > 0.5 and np.argmax(m.read(k)) == NEW, (j, w)
m = long(); j, w = R.transfer(short(False), m, k); assert w < 0.5 and np.argmax(m.read(k)) == OLD, (j, w)
# 4) 重みなしで、短期に無い物を渡すと、旧が消える（弱点の確かめ）
m = long(); R.transfer(short(False), m, k, weighted=False); assert np.argmax(m.read(k)) != OLD
print("全部通りました")
