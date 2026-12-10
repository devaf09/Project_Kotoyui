"""覗き口 v0.1（責任者 12/09 16:30「デバッグ用のプローブポイントを何箇所か作っておいて、推敲に役立て」）。

部品の途中に「印」を置く。普段は何もしない（集める先が無ければ素通り）。集める時だけ、通った点と、そこでの分かれ方の名を順に残す。
決まり:
  - 印は見るだけ。部品の出力・状態・順序を変えない（覗き口を開けても閉じても、出力は同じ）。
  - 印 = {点, 印, ほかの値}。「点」は置いた場所の名、「印」はそこでの分かれ方の名（決まった文字列。題材の語を入れない）。
    題材の語（物・場所・話者・文）は「ほかの値」の側にだけ入れる。tally は 点 と 印 だけを数えるので、数だけなら題材の語は出ない。
  - 値を作るのに重い計算をしない（その場に既に有る値だけを渡す）。
使い方:
    with P.watch() as marks:
        ...部品を動かす...
    P.tally(marks)   → {点: {印: 件数}}
置いた点の一覧は docs/front_guide.md の「覗き口」。
手で置いた値: 点と印の名。しきい値・係数は無い。
"""
from __future__ import annotations

VERSION = "覗き口 v0.1"
_sink = None


def mark(point, label, **data):
    """印を 1 つ置く。集めていなければ何もしない。"""
    if _sink is not None:
        _sink.append(dict(点=point, 印=label, **data))


def on():
    """集めている最中か（印の値を作るのに解析が要る所は、これを見てから作る）。"""
    return _sink is not None


class watch:
    """with の間だけ印を集める。入れ子にした時は内側だけに入り、出ると外側に戻る（外側には内側の印は入らない）。"""

    def __enter__(self):
        global _sink
        self._prev, self.marks = _sink, []
        _sink = self.marks
        return self.marks

    def __exit__(self, *exc):
        global _sink
        _sink = self._prev
        return False


def tally(marks):
    """→ {点: {印: 件数}}（点・印とも名前の順）。題材の語は入らない。"""
    out = {}
    for m in marks:
        out.setdefault(m["点"], {})
        out[m["点"]][m["印"]] = out[m["点"]].get(m["印"], 0) + 1
    return {p: dict(sorted(v.items())) for p, v in sorted(out.items())}


def at(marks, point):
    """その点の印だけを、置いた順に。"""
    return [m for m in marks if m["点"] == point]
