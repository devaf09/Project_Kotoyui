"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #249・#250）: 2 行目で同じ物を名詞で呼ぶ版と「それ」で呼ぶ版で、平らな検索と一度の再読が根拠を拾えるか（157 節、開発用診断）。

資料: claude-cloud が書いた 16 行の場面（研究担当の場面とは書き手も題材も別）。2 版は 1 行だけが違う。問いは 2 行が要る物と 1 行で足りる物。
方法は 156 節と同じ（`i49zzzzz_p0b12._one`）: 検索器 S と G、第 1 回 = 問いで平らに引いた首位、第 2 回 = その行の本文で残りを引いた首位、返す行 = 2 段の和。
比べる物 = 平らな上位 2 行（2 位が同点ならその点の行を全部）。この節で足す物: 同点の順位の範囲、失敗の段（第 1 回か第 2 回か）。
出力の種類は行 ID だけ。人物を答える入口は無いので、許す答えでの採点は未評価。再読の閾値は作らない。
文は claude-cloud が掲示板に固定した物で、リポジトリには入れない（行 ID と数だけ）。乱数なし。読み出しだけ。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b12 as B12

SEARCHERS = B12.SEARCHERS


def _range(sc, i):
    v = sc[i]
    return [1 + sum(w > v for w in sc.values()), sum(w >= v for w in sc.values())]


def _stage(x, proof):
    """失敗の段: 第 1 回の首位に根拠が無ければ「第 1 回」。第 1 回は根拠を含むが、2 段の和で全根拠がそろわなければ「第 2 回」。そろえば「無し」。"""
    if not set(x["第1回"]["首位"]) & set(proof):
        return "第 1 回"
    return "無し" if x["二段"]["根拠が全部そろった"] else "第 2 回"


def _one(rows, q, proof):
    out = {}
    for col in SEARCHERS:
        x = B12._one(col, rows, q, proof)
        x["第1回"]["根拠の順位の範囲"] = {p: _range(x["第1回"]["点"], p) for p in proof}
        for st in x["第2回"]:
            st["根拠の順位の範囲"] = {p: _range(st["点"], p) for p in proof if p in st["点"]}
        x["失敗の段"] = _stage(x, proof)
        x["平らな上位2行の失敗"] = "無し" if x["元の問いの上位2行"]["根拠が全部そろった"] else "根拠が欠けた"
        out[col] = x
    return out


def measure(scene):
    out = {}
    for qn, qv in scene["問い"].items():
        vs = {vn: dict(並び=sorted(rows), **_one([(i, rows[i]) for i in sorted(rows)], qv["文"], qv["根拠"])) for vn, rows in scene["版"].items()}
        out[qn] = dict(根拠=qv["根拠"], 出力の種類="行 ID", 許す答えでの採点="未評価（人物を答える入口が無い）", 版=vs)
    diff = sorted(i for i in scene["版"][next(iter(scene["版"]))] if len({v[i] for v in scene["版"].values()}) > 1)
    return dict(行の数=16, 検索器=list(SEARCHERS), 版で違う行=diff, 問い=out)


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
