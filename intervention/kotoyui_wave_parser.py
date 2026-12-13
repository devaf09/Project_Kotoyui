"""波の解析 v0.1（責任者 12/13「GiNZA の互換で、成長して追い越す部品」、12/14 8:17「控えを溜め、並行して波の解析の最初の形を作る順で進めてよい」）。

最初の形: GiNZA を先生にして例を覚え、語ごとに候補を 40 まで持ち、いちばん支持の大きい候補を出す。点は GiNZA と照らして数えるだけ。
  まだ追い越す仕組み（違和感で決める、どちらが良いかを確かめる）は無い。まずは寄せる段階の土台。

波:
  文字 1 つ = 長さ D の位相の並び（名前から sha256 で決まる。乱数は使わない。文字の雲 v0.1 と同じ作り）。
  語の波 = 頭から数えた位置でずらした文字の波の和 ＋ 終わりから数えた位置でずらした文字の波の和（別の名で結ぶ）。
    頭からの和は語の始まりの似かた、終わりからの和は語尾（活用・助詞）の似かたを拾う。
  場面の波（語 i を読む時に見せる物）= 前後 WIN 語の語の波を、相対の位置の印（位置/-2 … 位置/+2）と要素ごとに掛けて結び、足した物。
    文の外は「端」の印。
覚える: 先生の文の語ごとに（場面の波, 札）を足すだけ（雲に積む）。札 = (品詞, 掛かり方, 掛かる先の相対の位置, 見出し語の作り方)。
  見出し語の作り方 = 表の形の終わりを何文字削って何を足すか（例: 読み → 読む は 1 文字削って「む」）。同じ作り方は別の語にも使える。
読む: 場面の波と覚えた例の重なり（実部 ÷ D）を測り、正の重なりを札ごとに足して支持とする。支持の大きい順に TOP 個まで候補に残す。
  出力は候補の 1 番目。ただし掛かる先が文の外に出る候補は飛ばして次へ。候補はすべて記録に残す（後の段で違和感に使う）。
切れ目: この版は GiNZA の切れ目をそのまま使う（語の分け方はまだ学ばない）。よって採点は札の一致だけを見ている。
手で置いた値: D = 2048（責任者 12/13 で足りる）、SHIFT = 37（文字の雲 v0.1 と同じ）、WIN = 2、TOP = 40（責任者 12/13）、
  正の重なりだけを足す事、札の 4 つの欄の選び方、見出し語の作り方の形。しきい値は無い。
数の型: complex64（float32 の対）。
v0.2（376 節）: mode="nearest" で、札ごとの支持を「いちばん近い例の重なり」にする（足さない）。375 節で、足すと例の多い札に
  関係の無い重なりが積もって場面の似かたが埋もれた様に見えたので。既定は v0.1 の "sum" のまま。手で置く値は増えない。
"""
from __future__ import annotations

import hashlib

import numpy as np

VERSION = "波の解析 v0.1"
NAME = "波 v0.1"
D, SHIFT, WIN, TOP = 2048, 37, 2, 40
EDGE = "端"
MODES = ("sum", "nearest")   # sum = v0.1（正の重なりを札ごとに足す）、nearest = v0.2（札ごとにいちばん近い例の重なりだけ、376 節）


def _stream(tag):
    i = 0
    while True:
        h = hashlib.sha256(f"{tag}/{i}".encode()).digest()
        i += 1
        for j in range(0, 32, 2):
            yield int.from_bytes(h[j:j + 2], "big")


class Waves:
    def __init__(self, dim=D):
        self.dim, self._v = dim, {}

    def __getitem__(self, tag):
        if tag not in self._v:
            g = _stream("位相/" + tag)
            ph = np.array([next(g) for _ in range(self.dim)], dtype=np.float32) / 65536
            self._v[tag] = np.exp(2j * np.pi * ph).astype(np.complex64)
        return self._v[tag]

    def word(self, text):
        if text == EDGE:
            return self[EDGE]
        n = len(text)
        head = sum(np.roll(self["字/" + c], k * SHIFT) for k, c in enumerate(text))
        tail = sum(np.roll(self["字/" + c], k * SHIFT) for k, c in enumerate(reversed(text)))
        return (head + tail * self["印/終わりから"]).astype(np.complex64) / np.float32(np.sqrt(2 * n))

    def scene(self, forms, i):
        out = np.zeros(self.dim, dtype=np.complex64)
        for o in range(-WIN, WIN + 1):
            j = i + o
            w = self.word(forms[j]) if 0 <= j < len(forms) else self.word(EDGE)
            out += w * self[f"位置/{o}"]
        return out / np.float32(np.sqrt(2 * WIN + 1))


def lemma_rule(form, lemma):
    """表の形 → 見出し語 の作り方 (削る文字数, 足す文字)。"""
    k = 0
    while k < min(len(form), len(lemma)) and form[k] == lemma[k]:
        k += 1
    return (len(form) - k, lemma[k:])


def apply_rule(form, rule):
    cut, add = rule
    return (form[:len(form) - cut] if cut else form) + add


class WaveParser:
    """先生の並びから例を覚え、同じ形の並びを返す。segment(文) → 表の形の並び（この版は外から渡す）。"""

    def __init__(self, segment, dim=D, mode="sum"):
        assert mode in MODES, mode
        self.segment, self.w, self.mode = segment, Waves(dim), mode
        self.X, self.labels, self._label_ids, self._M = [], [], {}, None

    def learn(self, toks):
        """先生の 1 文 [(番号, 見出し語, UPOS, 掛かる先, 掛かり方, 表の形)] を覚える。"""
        forms = [t[5] for t in toks]
        for i, t in enumerate(toks):
            rel = 0 if t[3] == 0 else t[3] - t[0]
            lab = (t[2], t[4], rel, lemma_rule(t[5], t[1]))
            if lab not in self._label_ids:
                self._label_ids[lab] = len(self.labels)
                self.labels.append(lab)
            self.X.append((self.w.scene(forms, i), self._label_ids[lab]))
        self._M = None

    def size(self):
        return dict(例=len(self.X), 札=len(self.labels))

    def candidates(self, forms, i):
        """語 i の候補 [(札, 支持)]、支持の大きい順に TOP まで。"""
        if not self.X:
            return []
        q = self.w.scene(forms, i)
        if self._M is None:
            self._M = (np.stack([x for x, _ in self.X]).conj(), np.array([k for _, k in self.X]))
        M, ids = self._M
        sim = (M @ q).real / np.float32(self.w.dim)
        if self.mode == "sum":
            sup = np.zeros(len(self.labels), dtype=np.float32)
            np.add.at(sup, ids, np.maximum(sim, 0))
        else:
            sup = np.full(len(self.labels), -np.inf, dtype=np.float32)
            np.maximum.at(sup, ids, sim.astype(np.float32))
        order = np.argsort(-sup, kind="stable")[:TOP]
        return [(self.labels[k], float(sup[k])) for k in order if sup[k] > (0 if self.mode == "sum" else -np.inf)]

    def read(self, forms):
        """表の形の並び → (並び, 候補の記録)。"""
        out, record = [], []
        for i, f in enumerate(forms):
            cands = self.candidates(forms, i)
            pick = next(((lab, s) for lab, s in cands if lab[2] == 0 or 0 <= i + lab[2] < len(forms)), None)
            if pick is None:
                lab = ("X", "dep", 0, (0, ""))
            else:
                lab = pick[0]
            head = 0 if lab[2] == 0 else i + 1 + lab[2]
            out.append((i + 1, apply_rule(f, lab[3]), lab[0], head, lab[1], f))
            record.append(dict(語=i + 1, 候補の数=len(cands), 選んだ順位=None if pick is None else cands.index(pick) + 1))
        return out, record

    def parse(self, text, sents=False):
        assert not sents, "この版は文ごとの分けを持たない"
        return self.read(self.segment(text))[0]
