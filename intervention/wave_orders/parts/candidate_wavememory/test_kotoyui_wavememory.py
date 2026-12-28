"""python test_kotoyui_wavememory.py（L01 の sym が要ります）"""
import sys, hashlib
import numpy as np
sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/symwave")
import kotoyui_symwave as S, kotoyui_wavememory as W
sha = lambda ys: hashlib.sha256(b"".join(y.tobytes() for y in ys)).hexdigest()
def world(d, n=32, tag="試"):
    names = ["名%d" % j for j in range(n)] + ["物%d" % j for j in range(n)] + ["外%d" % j for j in range(8)]
    sy = [S.sym("%s#%s" % (w, tag), d).astype(np.complex128) for w in names]; return sy, np.stack(sy)
# 1) 足す方式: 32 組が全部読める。読み出しで状態が変わらない
sy, C = world(2048); m = W.Memory("W01", [S.sym("初期#試", 2048)])
for j in range(32): m.write(sy[j], sy[32 + j])
before = sha(m.Y); ok = sum(int(np.argmax(m.read(sy[j], C)) == 32 + j) for j in range(32)); assert ok == 32, ok; assert sha(m.Y) == before
# 2) 位相の方式: 1 束では新しい方から 8 組前後だけ。一番新しい組は読める
m = W.Memory("W27", [S.sym("初期#試", 2048)])
for j in range(32): m.write(sy[j], sy[32 + j])
ok1 = sum(int(np.argmax(m.read(sy[j], C)) == 32 + j) for j in range(32)); assert 4 <= ok1 <= 14, ok1; assert np.argmax(m.read(sy[31], C)) == 63
# 3) 4 束に分けると、読める数が増える（総成分は同じ）
sy4, C4 = world(512); m4 = W.Memory("W27", [S.sym("初期束%d#試" % b, 512) for b in range(4)])
for j in range(32): m4.write(sy4[j], sy4[32 + j])
ok4 = sum(int(np.argmax(m4.read(sy4[j], C4)) == 32 + j) for j in range(32)); assert ok4 > ok1 + 5, (ok1, ok4)
# 4) 訂正を元の束へ書くと、新しい物が首位に成る事が多い（512 成分では、必ずでは無い。6 組の記号の中 4 組以上）
won = 0
for tag in ("試", "試2", "試3", "試4", "試5", "試6"):
    s4, c4 = world(512, tag=tag); mm = W.Memory("W27", [S.sym("初期束%d#%s" % (b, tag), 512) for b in range(4)])
    for j in range(32): mm.write(s4[j], s4[32 + j])
    mm.write(s4[31], s4[32 + 30], bundle=31 % 4); won += int(np.argmax(mm.read(s4[31], c4)) == 62)
assert won >= 4, won
# 5) 区切りからの書き直しは、1 ビットも違わない
m = W.Memory("W31", [S.sym("初期#試", 2048)]); log = W.ReplayLog(m, every=8); snaps = {}
for j in range(32): log.write(j, 32 + j, sy); snaps[j + 1] = sha(m.Y)
for t in (1, 7, 8, 9, 16, 31, 32): assert sha(log.rebuild(t, sy).Y) == snaps[t], t
print("全部通りました", dict(足す方式=ok, 位相1束=ok1, 位相4束=ok4, 訂正が通った組=won))
