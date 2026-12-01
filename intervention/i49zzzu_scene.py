"""I49zzzu: 状況波（場面の波）を一緒に入れると、状態を保てるか。持ち主の案を、まず作り物で確かめる段。

持ち主の言葉（掲示板 #49 に研究担当が引いた物。そのまま）:「波に詰め込むときは状況波とかもセットにすれば状態を保持できるんじゃないかな」
作り物の世界: 場面が S 個、出来事（語や行の代わりの記号）が N 個。出来事はどれも 1 つの場面に属する。
  入れ替えた世界: 場面を 2 つずつ組にして、番号が奇数の出来事だけ、相手の場面へ移す（出来事も場面も同じ物・同じ数で、どの場面に属するかだけが違う）。
持ち方（どれも合計の保存量は同じ、複素数 dims 個）:
  "元だけ"     節 = 出来事の波の和。場面の情報は持たない（比べ役）。
  "ただ足す"   節 = 出来事の波の和 + その場面の波の和。場面も出来事も入るが、どれがどれの物かは入らない。
  "結ぶ"       節 = 出来事の波 × その場面の波（位相を足す。I49zzzs と同じ結び方）の和。
  "分ける"     場面ごとに節を分ける。1 つの節の次元は dims ÷ S（合計の保存量を揃えるため）。
数える物:
  場面を当てる      入っている出来事を 1 つ聞いて、どの場面の物かを当てる割合（当てずっぽうは 1/S）。入れ替えた世界でも数え、移した出来事が両方の世界で当たる割合も出す。
  出来事を見分ける  入っている出来事と入っていない出来事を、点で分けられる割合（半々が .5）。場面を渡す時、渡さない時（全部の場面で試して一番高い点）、違う場面を渡した時。
乱数は使わない（波は I49zzzs の waves）。手で置いた物: 場面の数、出来事の数、次元、入れ替え方。
"""
from __future__ import annotations

import numpy as np

import i49zzzs_bind_state as M

KINDS = ("元だけ", "ただ足す", "結ぶ", "分ける")


def scene_of(n_events, n_scenes, swapped=False):
    """出来事ごとの場面の番号。swapped: 場面 2k と 2k+1 の間で、番号が奇数の出来事を移す。"""
    per = n_events // n_scenes
    sc = np.minimum(np.arange(n_events) // per, n_scenes - 1)
    if swapped:
        odd = (np.arange(n_events) % 2 == 1) & ((sc ^ 1) < n_scenes)
        sc = np.where(odd, sc ^ 1, sc)
    return sc


def build(kind, ev, sk, sc, small=None):
    """ev: 入れる出来事の波 (N, dims)、sk: 場面の波 (S, dims)、sc: 出来事ごとの場面。"分ける" は small（次元の小さい出来事の波）を使う。"""
    if kind == "元だけ":
        return ev.sum(0)
    if kind == "ただ足す":
        return ev.sum(0) + sk[sc].sum(0)
    if kind == "結ぶ":
        return (ev * sk[sc]).sum(0)
    out = np.zeros((len(sk), small.shape[1]), dtype=np.complex64)
    np.add.at(out, sc, small)
    return out


def _auc(a, b):
    a, b = np.asarray(a)[:, None], np.asarray(b)[None, :]
    return float(np.mean((a > b) + 0.5 * (a == b)))


def measure(kind, n_events, n_scenes=8, dims=1024, swapped=False):
    """→ 場面の当たり（出来事ごとの 0/1 の並び）と、出来事を見分ける割合（場面を渡す / 渡さない / 違う場面を渡す）。"""
    w = M.waves(2 * n_events + n_scenes, dims)
    ev, out_ev, sk = w[:n_events], w[n_events:2 * n_events], w[2 * n_events:]
    sc = scene_of(n_events, n_scenes, swapped)
    fake = scene_of(n_events, n_scenes, False)                  # 入っていない出来事に、試しに渡す場面
    sd = max(dims // n_scenes, 1)
    ws = M.waves(2 * n_events, sd) if kind == "分ける" else None
    node = build(kind, ev, sk, sc, ws[:n_events] if ws is not None else None)
    if kind == "分ける":
        tab_in = np.real(ws[:n_events].conj() @ node.T) / sd     # (出来事, 場面)
        tab_out = np.real(ws[n_events:].conj() @ node.T) / sd
    elif kind == "結ぶ":
        un = node[None, :] * np.conj(sk)                         # 場面ごとにほどいた節 (S, dims)
        tab_in = np.real(ev.conj() @ un.T) / dims
        tab_out = np.real(out_ev.conj() @ un.T) / dims
    else:
        base_in = np.real(ev.conj() @ node) / dims
        base_out = np.real(out_ev.conj() @ node) / dims
        s_sc = np.real(sk.conj() @ node) / dims                  # 場面の波その物が、節にどれだけ入っているか（出来事に依らない）
        guess = np.full(n_events, int(np.argmax(s_sc)) if kind == "ただ足す" else 0)
        hit = (guess == sc).astype(int)
        v = round(_auc(base_in, base_out), 4)
        return dict(hit=hit, 場面を渡す=v, 場面を渡さない=v, 違う場面を渡す=v)
    idx = np.arange(n_events)
    hit = (np.argmax(tab_in, axis=1) == sc).astype(int)
    wrong = (sc + 1) % n_scenes
    return dict(hit=hit, 場面を渡す=round(_auc(tab_in[idx, sc], tab_out[idx, fake]), 4), 場面を渡さない=round(_auc(tab_in.max(1), tab_out.max(1)), 4),
                違う場面を渡す=round(_auc(tab_in[idx, wrong], tab_out[idx, (fake + 1) % n_scenes]), 4))


def compare(n_events, n_scenes=8, dims=1024):
    """持ち方ごとの数。場面を当てる = 元の世界と入れ替えた世界の平均。移した出来事が両方の世界で当たる割合も。"""
    out = []
    moved = scene_of(n_events, n_scenes, False) != scene_of(n_events, n_scenes, True)
    for kind in KINDS:
        a, b = measure(kind, n_events, n_scenes, dims, False), measure(kind, n_events, n_scenes, dims, True)
        out.append(dict(持ち方=kind, 出来事の数=n_events, 場面の数=n_scenes, 次元=dims, 入れた割合=round(n_events / dims, 4),
                        場面を当てる=round(float((a["hit"].mean() + b["hit"].mean()) / 2), 4), 移した出来事が両方の世界で当たる=round(float((a["hit"][moved] * b["hit"][moved]).mean()), 4),
                        出来事を見分ける_場面を渡す=a["場面を渡す"], 出来事を見分ける_場面を渡さない=a["場面を渡さない"], 出来事を見分ける_違う場面を渡す=a["違う場面を渡す"]))
    return out
