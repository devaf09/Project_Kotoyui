"""語板の本体（Model とその派生）の、学んだ状態の保存と読み込み v0.2（責任者 12/14「語板の学習済み状態の保存が無い（毎回生成）」、377 節）。

学び（fit）は、ならしの強さ β を取りおきの文で選ぶ所に時間の大半が掛かる（PC の下調べ: 5 万文で 23〜25 分）。
学んだ板・数え・β・介入の記録をまとめて 1 つのファイルに書き、次からは読むだけにする。
  save(m, path)            # path（.pkl）と path + ".json"（中身の一覧・大きさ・sha256）を書く
  m = load(path, S, fill)  # S・fill は、作った時と同じ材料から作り直した物を渡す（材料そのものは保存しない）
保存しない物（読んだ時に付け直すか、空から始める）:
  S・fill の材料の部分（語の板と詰め物の表。材料から数秒で作れる。ファイルに材料の語の波を入れない為でもある）、
  feat（関数）、語の波の覚え書き（Whole._w・Placer._codes。使うたびに溜まる物で、空でも答えは同じ）。
v0.2（PC の確かめ 12/14 で分かった事）: S は、属性の名前に初めて出会った順に番号を振り（AttrSpace.f_of の idx）、その番号が波の位置に成る。
  この順は学びの間に決まるので、材料から作り直した S には無い。v0.1 は S を丸ごと保存の外に置いたので、作り直した S で読むと点が全部違った。
  v0.2 は番号の表（S.idx）を一緒に保存し、読む時に S へ戻す。S と fill の覚え書き（_cache・c）は番号から作る物なので、読む時に空にする。
  詰め物の表の中身（fill.toks の表記の並び）は材料から作るが、同じ材料かを数で照らす。
材料が違うと答えが変わるので、S の D・帯・語の数を一覧に書き、読む時に照らす（違えば止める）。
乱数は使わない（Whole.P は固定の種の行列で、保存した物をそのまま読む）。手で置いた値は無い。
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import pickle

import numpy as np

VERSION = "語板の状態の保存 v0.2"


def _sig(S):
    """材料の照らし用の印（D と、有れば語の数）。"""
    out = {"D": int(getattr(S, "D", 0)), "語の板の語": len(getattr(S, "cb", {}))}
    for nm in ("shift", "topk"):
        if isinstance(getattr(S, nm, None), (int, float)):
            out[nm] = getattr(S, nm)
    return out


def _skip(m):
    """保存しない覚え書きの dict を集める（id で見分ける）。"""
    ids = set()
    who = getattr(m, "who", None)
    for o in (getattr(who, "_w", None), getattr(getattr(who, "pl", None), "_codes", None)):
        if isinstance(o, dict):
            ids.add(id(o))
    return ids


class _P(pickle.Pickler):
    def __init__(self, f, m):
        super().__init__(f, protocol=4)
        self.m, self.skip = m, _skip(m)

    def persistent_id(self, o):
        if o is self.m.S:
            return "S"
        if o is self.m.fill:
            return "fill"
        if o is self.m.__dict__.get("feat"):
            return "feat"
        if id(o) in self.skip:
            return "empty"
        return None


class _U(pickle.Unpickler):
    def __init__(self, f, S, fill):
        super().__init__(f)
        self.S, self.fill = S, fill

    def persistent_load(self, pid):
        if pid == "S":
            return self.S
        if pid == "fill":
            return self.fill
        if pid == "feat":
            return None                                     # load の最後に付け直す
        if pid == "empty":
            return {}
        raise pickle.UnpicklingError(pid)


def summary(m):
    """中身の一覧: 配列の名前・形・型（見て確かめる為。語は書かない）。"""
    out = {}

    def walk(o, name, depth):
        if isinstance(o, np.ndarray):
            out[name] = [list(o.shape), str(o.dtype)]
        elif isinstance(o, dict) and depth < 2:
            for k, v in o.items():
                if isinstance(v, np.ndarray):
                    walk(v, f"{name}[{k}]", depth + 1)
        elif hasattr(o, "__dict__") and depth < 2 and o is not m.S and o is not m.fill:
            for k, v in vars(o).items():
                walk(v, f"{name}.{k}" if name else k, depth + 1)

    walk(m, "", 0)
    return out


def save(m, path):
    """学んだ状態を書く。返り値は一覧（path + ".json" と同じ中身）。"""
    buf = io.BytesIO()
    _P(buf, m).dump(dict(模型=m, 番号の表=dict(getattr(m.S, "idx", {})), 詰め物の表記=sorted(getattr(m.fill, "toks", {}))))
    data = buf.getvalue()
    tmp = path + ".tmp"
    with open(tmp, "wb") as fo:
        fo.write(data)
    os.replace(tmp, path)
    meta = dict(版=VERSION, 型=type(m).__name__, 材料の印=_sig(m.S), 候補の数=int(getattr(m, "nc", 0)), β=getattr(m, "beta", None),
                介入の記録=len(getattr(m, "log", [])), 単位=len(getattr(m, "units", [])), バイト=len(data),
                sha256=hashlib.sha256(data).hexdigest(), 番号の数=len(getattr(m.S, "idx", {})), 配列=summary(m))
    with open(path + ".json", "w", encoding="utf-8") as fo:
        json.dump(meta, fo, ensure_ascii=False, indent=1)
    return meta


def load(path, S, fill, check=True):
    """保存した状態を読む。S・fill は作った時と同じ材料から作った物。check: ファイルの sha256 と材料の印を一覧と照らす。"""
    with open(path, "rb") as f:
        data = f.read()
    if check and os.path.exists(path + ".json"):
        meta = json.load(open(path + ".json", encoding="utf-8"))
        assert meta["sha256"] == hashlib.sha256(data).hexdigest(), "保存したファイルが一覧と違う"
        assert meta["材料の印"] == _sig(S), f"材料が保存した時と違う: {meta['材料の印']} / {_sig(S)}"
    st = _U(io.BytesIO(data), S, fill).load()
    m = st["模型"]
    if hasattr(S, "idx"):                                   # 学びの間に振られた番号を戻す（波の位置が同じに成る）
        old = dict(S.idx)
        assert all(st["番号の表"].get(k) == v for k, v in old.items()) or not check, "渡した S に、保存した時と違う番号がもう振られている（作り直した S を渡す）"
        S.idx = dict(st["番号の表"])
        for o, nm in ((S, "_cache"), (fill, "c")):
            if isinstance(getattr(o, nm, None), dict):
                getattr(o, nm).clear()
    if check and hasattr(fill, "toks"):
        miss = [g for g in st["詰め物の表記"] if g not in fill.toks]
        assert not miss, f"詰め物の表が保存した時より少ない（{len(miss)} 個足りない。同じ学びの文を fill.see に通す）"
    import sys

    import i48ae_marks as AE
    mode = next(getattr(sys.modules[c.__module__], "MODE") for c in type(m).__mro__ if hasattr(sys.modules.get(c.__module__), "MODE") and "fit" in vars(c))
    m.feat = lambda x: AE.feats(S, x, mode)                 # Model.__init__ と同じ作り（MODE は fit を持つ元の型の置き場の値）
    return m
