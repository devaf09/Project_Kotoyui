import sys
sys.path[:0] = ["/mnt/project-files/kotoyui_parts_lib/symwave", "/mnt/project-files/kotoyui_parts_lib/clock", "/mnt/project-files/kotoyui_parts_lib/_candidate_wavememory", "."]
import numpy as np, kotoyui_symwave as S, kotoyui_evidence as E
D = 2048
def sym(n): return S.sym(n, D).astype(np.complex128)
def new(): return E.Evidence(sym("初期"), sym("支持"), sym("反証"))
A, B, Cc, X, Y, Z = (sym(n) for n in ("話者甲", "話者乙", "話者丙", "出来事X", "出来事Y", "出来事Z"))
# 1) 入れ替えで正味の差が逆に成り、別人への追加では動かない
def diff(ws):
    e = new()
    for sp, k in ws: e.add(sp, k)
    return e.read(A)["正味"] - e.read(B)["正味"]
d0, d1, d2, d3 = diff([]), diff([(A, "支持"), (B, "反証")]), diff([(B, "支持"), (A, "反証")]), diff([(Cc, "支持")])
assert d1 > 1.5 and d2 < -1.5 and abs(d3 - d0) < 0.15, (d0, d1, d2, d3)
# 2) 逆の報告を足すと正味は戻り、両方の得点は残る
e = new(); [e.add(sp, k) for sp, k in ((A, "支持"), (A, "反証"))]; r = e.read(A)
assert abs(r["正味"]) < 0.4 and r["支持"] > 0.7 and r["反証"] > 0.7, r
# 3) 別の時点の証拠は、刻みの近さの分だけ混ざる（負の近さでは負）
for g in (1, 5, 17):
    e = new(); e.add(A, "支持", t=100); e.add(A, "反証", t=100 + g); r = e.read(A, t=100)
    assert abs(r["支持"] - 1) < 0.3 and abs(r["反証"] - e.near(100, 100 + g)) < 0.3, (g, r)
assert new().near(100, 117) < -0.4
# 4) 出来事を足すと別件は入らず、未記録の件には何も出ない
e = new(); e.add(A, "支持", t=100, event=X); e.add(A, "反証", t=117, event=Y)
r, z = e.read(A, t=100, event=X), e.read(A, t=100, event=Z)
assert r["支持"] > 0.7 and abs(r["反証"]) < 0.3 and abs(z["支持"]) < 0.3 and abs(z["反証"]) < 0.3, (r, z)
print("全部通りました", dict(差=[round(v, 3) for v in (d0, d1, d2, d3)]))
