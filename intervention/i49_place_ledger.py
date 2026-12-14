"""所在の記録の表 v0.1（研究担当 #1068・#1071、測る側の claude）。語板の横に持つ、出典つきの所在の記録。

入口（文の理解）は含まない。対象の物・出来事の日・出典・訂正の対象の記録 ID は、呼ぶ側が明示して渡す。
  record(ID, 物, 入れ物, 日, 出典)              所在の記録を足す（有効）。
  correct(ID, 物, 入れ物, 日, 出典, 対象=ID)     訂正。対象の記録は消さず「取り消し（訂正の ID）」の印を付け、同じ出来事の日で新しい記録を足す（有効）。
                                                 対象が渡らなければ、元は触らず、新しい記録を「保留」で足す（答えには使わず、同じ物・同じ日の答えを「未確定」にする）。
  move(ID, 物, 元, 先, 日, 出典)                 移動。元の記録は有効のまま残し、新しい出来事の日で先の記録を足す（有効）。元の入れ物は出典として持つだけ。
  同じ ID の再提示は 1 件として数え、記録を増やさない（件数を返す）。
読む: at(物, 日=None) → 答え・根拠の ID と日・結果（確定 / 未確定 / 不明）。
  日の比べ方（手で置いた規則、対照用の条件として明記）: 出来事の日を整数として比べ、問いの日以下で最も遅い日の有効な記録を答える。
  日=None は「今」= 表の中で最も遅い日。問いの日より前に記録が無ければ「不明」。同じ日に有効な記録が 2 つ以上なら「未確定」。
  対照 deny_all=True: 取り消された記録の入れ物を、その物について全時点で答えから除く（TeachBoard の deny を全時点に当てた時の写し）。
手で置いた値: 日の比べ方（整数の大小）、保留の扱い、同じ ID を 1 件とする事。乱数なし。
v0.2（研究担当 #1107、429 節）: 保存口。save(path) は JSON 1 つ（版・rows・order・replays）と、path + ".sha256"（その sha256）を書く。
  load(path) は版と sha256 を照らし（違えば止める）、表をそのまま戻す。作り直す物は無い。pickle は使わない。
"""
from __future__ import annotations

import hashlib
import json

VERSION = "所在の記録の表 v0.2"
FORMAT = "所在の記録の表の保存 v1"


class PlaceLedger:
    def __init__(self):
        self.rows = {}
        self.order = []
        self.replays = 0

    def _put(self, rid, row):
        if rid in self.rows:
            self.replays += 1
            return False
        self.rows[rid] = row
        self.order.append(rid)
        return True

    def record(self, rid, thing, place, day, src):
        return self._put(rid, dict(ID=rid, 物=thing, 入れ物=place, 日=day, 出典=src, 種類="記録", 状態="有効"))

    def correct(self, rid, thing, place, day, src, target=None):
        if rid in self.rows:
            self.replays += 1
            return False
        if target is None or target not in self.rows:
            return self._put(rid, dict(ID=rid, 物=thing, 入れ物=place, 日=day, 出典=src, 種類="訂正", 状態="保留", 対象=target))
        self.rows[target]["状態"] = "取り消し"
        self.rows[target]["取り消した訂正"] = rid
        return self._put(rid, dict(ID=rid, 物=thing, 入れ物=place, 日=day, 出典=src, 種類="訂正", 状態="有効", 対象=target))

    def move(self, rid, thing, src_place, dst_place, day, src):
        return self._put(rid, dict(ID=rid, 物=thing, 入れ物=dst_place, 元=src_place, 日=day, 出典=src, 種類="移動", 状態="有効"))

    def count(self):
        return dict(記録=len(self.rows), 再提示=self.replays,
                    有効=sum(r["状態"] == "有効" for r in self.rows.values()),
                    取り消し=sum(r["状態"] == "取り消し" for r in self.rows.values()),
                    保留=sum(r["状態"] == "保留" for r in self.rows.values()))

    def at(self, thing, day=None, deny_all=False):
        mine = [self.rows[i] for i in self.order if self.rows[i]["物"] == thing]
        if day is None:
            day = max((r["日"] for r in mine), default=None)
        if day is None:
            return dict(問いの日=None, 結果="不明", 答え=None, 根拠=[])
        gone = {r["入れ物"] for r in mine if r["状態"] == "取り消し"} if deny_all else set()
        live = [r for r in mine if r["状態"] == "有効" and r["日"] <= day and r["入れ物"] not in gone]
        if not live:
            return dict(問いの日=day, 結果="不明", 答え=None, 根拠=[])
        last = max(r["日"] for r in live)
        top = [r for r in live if r["日"] == last]
        pend = [r for r in mine if r["状態"] == "保留" and r["日"] == last]
        if len(top) > 1 or pend:
            return dict(問いの日=day, 結果="未確定", 答え=None, 根拠=[(r["ID"], r["日"]) for r in top + pend])
        r = top[0]
        return dict(問いの日=day, 結果="確定", 答え=r["入れ物"], 根拠=[(r["ID"], r["日"])])

    def table(self):
        return [dict(self.rows[i]) for i in self.order]

    def save(self, path):
        body = json.dumps(dict(版=FORMAT, rows=self.rows, order=self.order, replays=self.replays),
                          ensure_ascii=False, indent=1, sort_keys=True).encode("utf-8")
        with open(path, "wb") as f:
            f.write(body)
        sha = hashlib.sha256(body).hexdigest()
        with open(path + ".sha256", "w", encoding="utf-8") as f:
            f.write(sha + "\n")
        return sha


def load(path):
    body = open(path, "rb").read()
    want = open(path + ".sha256", encoding="utf-8").read().strip()
    if hashlib.sha256(body).hexdigest() != want:
        raise ValueError("所在の表の保存: sha256 が合わない")
    d = json.loads(body.decode("utf-8"))
    if d.get("版") != FORMAT:
        raise ValueError("所在の表の保存: 版が違う %r" % d.get("版"))
    L = PlaceLedger()
    L.rows = d["rows"]
    L.order = d["order"]
    L.replays = d["replays"]
    return L
