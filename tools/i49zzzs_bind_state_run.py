"""I49zzzs: 作業と状態の組を波で持つ形を、作り物で比べる道具（`intervention/i49zzzs_bind_state.py`。研究担当の案、未確定の試し）。

文は使わない。状態と問いは正しく渡す。乱数は使わない。
  1. 鍵がどれだけ別々かを先に数える（key_check）。
  2. A と B の対（どの作業がどの状態かだけ替える）で、記憶の波が同じになるか（pair_same）。
  3. 件数 × 次元 × 鍵（別々・似せる）× 持ち方（足すだけ・結んで足す・表）で、作業 → 状態、状態 → 作業 の当たり。
  4. 保持と更新: 間に聞かない組を足し、1 つの作業の状態を替えてから聞く。足すだけ・古い状態を渡して引く・自分で読んで引く・薄める（半減期を並べる）。
手で置いた物: DIMS、KS、FILLERS、HALVES、UPDATE_KS、UPDATE_DIMS、繰り返しの数。

python tools/i49zzzs_bind_state_run.py --out out.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49zzzs_bind_state as M  # noqa: E402

DIMS = (16, 64, 256, 1024, 4096)
KS = (2, 4, 8, 16, 32)
FILLERS = (0, 8, 32)
HALVES = (2, 8, 32)
UPDATE_KS = (4, 8)
UPDATE_DIMS = (64, 1024)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--repeats", type=int, default=M.REPEATS)
    a = ap.parse_args()
    res = dict(繰り返し=a.repeats, 状態の数=M.N_STATE)
    res["鍵の確かめ"] = [M.key_check(160, d) for d in DIMS]
    res["対の波の差"] = {f"{k} 件・{d} 次元・{'似せる' if s else '別々'}": M.pair_same(k, d, s) for k in (2, 4) for d in (64, 1024) for s in (False, True)}
    res["件数と次元"] = [M.score_world(k, d, s, how, a.repeats) for s in (False, True) for d in DIMS for k in KS for how in (M.BIND,)]
    res["比べ役"] = [M.score_world(k, 1024, False, how, a.repeats) for k in KS for how in (M.ADD, M.TABLE)]
    ups = []
    for s in (False, True):
        for d in UPDATE_DIMS:
            for k in UPDATE_KS:
                for f in FILLERS:
                    for how in (M.PLAIN, M.ORACLE, M.SELF):
                        ups.append(M.update_world(k, d, f, how, None, s, a.repeats))
                    for h in HALVES:
                        ups.append(M.update_world(k, d, f, M.FADE, h, s, a.repeats))
    res["保持と更新"] = ups
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: (v if k in ("繰り返し", "状態の数", "鍵の確かめ", "対の波の差") else len(v)) for k, v in res.items()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
