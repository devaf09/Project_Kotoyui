"""未返答の依頼だけを置く板（候補の部品。order91〜94 で測った形）。

依頼を「名 × 依頼の記号」へ書き、返事が来たら、板を読んだ首位を得点の分だけ引く。
板を解いた波を、事実の波（名 × 発信元）を読む問いに使える。限界は README.md。
"""
import sys
import numpy as np
for _p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + _p)
import kotoyui_relearn as R


class PendingBoard:
    def __init__(self, init, cands, req):
        """init: 板の初期の波。cands: 相手の候補（行ごとに 1 つ）。req: 依頼の記号。"""
        self.m = R.LongMemory(init, cands); self.req = np.asarray(req, np.complex128)

    def ask(self, name, whom):
        """依頼を書く（今の首位を引いて足す書き方）。"""
        return self.m.write_relearn(name * self.req, whom)

    def read(self, name):
        """この名で待っている相手の得点（候補ごと）。"""
        return self.m.read(name * self.req)

    def answered(self, name):
        """返事が来た。相手は渡さない。板を読んだ首位を、その得点の分だけ引く。返すのは（引いた候補の番号、得点）。"""
        s = self.read(name); j = int(np.argmax(s))
        self.m.Y = self.m.Y - name * self.req * s[j] * self.m.cands[j]
        return j, float(s[j])

    def answered_by(self, name, whom):
        """上限の形。対応する相手を外から指定して 1 件分を引く。同じ返事が 2 回来ると負の痕が残る（README）。"""
        self.m.Y = self.m.Y - name * self.req * whom

    def beam(self, name):
        """再照射の問いに使う波。事実の波を「名 × この波」で読むと、待っている相手の発言が出る。首位は取らない。"""
        return np.conj(name * self.req) * (self.m.Y - self.m.H)

    def size(self):
        return self.m.size()
