"""時計の波（素数の刻み）と、それ 1 本で持つ報告の記憶（ことゆいの部品 2）。

成分ごとに周期の違う（素数の）波を並べ、長い長さを一意にする。近い時刻ほど似る。報告 = 物 × 場所 × 時刻の波 を 1 本に足す。
元: Project_Kotoyui の intervention/i49zzzzz_time_clock（記録 320〜322 節）。
依存: numpy。乱数は使わない。ほかの部品は import しない（1 ファイルだけ写しても動く）。
"""
from __future__ import annotations

import hashlib

import numpy as np

__version__ = "0.1.0"
D = 2048            # 既定の次元（手で置いた値）
__all__ = ['primes', 'clock', 'clock_near', 'line_no', 'LineClock', 'NIGHT', 'D']


# ---- ここから下の sym / bind / unbind / near_wave は kotoyui_symwave と同じ中身の写し（部品同士を import しない為）
def sym(name: str, d: int = D) -> np.ndarray:
    """記号の波: 名前から sha256 の流れで位相を作る（大きさ 1 の複素数 d 個）。同じ名前は必ず同じ波。
    元: i49zzzzz_time_clock.sym。別々の名前の波どうしの近さは 0 の周り（±1/√d 程度）。"""
    out, k = b"", 0
    while len(out) < 2 * d:
        out += hashlib.sha256(f"{name}#{k}".encode()).digest()
        k += 1
    a = np.frombuffer(out[:2 * d], dtype=np.uint16).astype(np.float64)
    return np.exp(2j * np.pi * a / 65536.0).astype(np.complex64)


def bind(*waves: np.ndarray) -> np.ndarray:
    """結ぶ = 要素ごとの掛け算（位相の足し算）。循環畳み込みで結ぶ形（Plate 1995）と同じ働き。"""
    out = np.ones_like(waves[0])
    for w in waves:
        out = out * w
    return out


def unbind(wave: np.ndarray, key: np.ndarray) -> np.ndarray:
    """解く = 鍵の共役を掛ける（鍵の位相を引く）。鍵の大きさが 1 なら近似は無く、雑音は一緒に足した他の組からだけ来る。"""
    return wave * np.conj(key)


def near_wave(a: np.ndarray, b: np.ndarray) -> float:
    """近さ = Re(<a, b>) / 次元。大きさ 1 の波どうしなら 同じ = 1、無関係 ≈ 0。"""
    return float(np.real(np.vdot(a, b))) / a.size


# ---- 時計の波
def primes(n: int, start: int = 2) -> list[int]:
    ps, k = [], start
    while len(ps) < n:
        if k > 1 and all(k % q for q in range(2, int(k ** 0.5) + 1)):
            ps.append(k)
        k += 1
    return ps


def clock(t: float, ps, d: int = D) -> np.ndarray:
    """時計の波（持ち主の言う刻みの波）: 成分 j ごとに exp(2πi t / p_j)。p_j は素数の並びを順に回す。
    周期が互いに素なので、全部の成分がそろって元に戻るのは素数の積（40 本なら天文学的な長さ）の後。長大な長さを一意にする。
    隣の時刻は大きい素数の成分がほぼ同じなので似ていて、離れるほど似なくなる（近い時刻ほど似る）。
    元: i49zzzzz_time_clock.clock（320〜322 節、PR 345〜347）。"""
    ps = np.asarray(ps, dtype=np.float64)
    per = ps[np.arange(d) % len(ps)]
    return np.exp(2j * np.pi * t / per).astype(np.complex64)


def clock_near(t1: float, t2: float, ps, d: int = D) -> float:
    """2 つの時刻の近さ（成分ごとの cos の平均）。ずれ 0 で 1。"""
    ps = np.asarray(ps, dtype=np.float64)
    per = ps[np.arange(d) % len(ps)]
    return float(np.mean(np.cos(2 * np.pi * (t1 - t2) / per)))


NIGHT = 10   # 日の変わり目に足す空きの行数（手で置いた値。v0.3）


def line_no(line: int, day: int, per_day: int, night: int = NIGHT) -> int:
    """行と日の差を無くす（持ち主 12/12 12:21）: 日を行番号の続きにし、日の変わり目は「夜の空き」night 行として扱う。
    日 1 の行 1 = 1。これで「昨日」は「少し前の行」と同じに読める（322 節で今日 / 昨日とも正しく、差もはっきり出た）。"""
    return (day - 1) * (per_day + night) + line


class LineClock:
    """時計の波 1 本の記憶。報告 =（物, 場所, 時刻 t）を 物 × 場所 × clock(t) として 1 本の波に足す。
    read(物, t) は時刻 t に近い報告ほど強く鳴る。強さを削らないので古い報告も消えない（薄れの器と違う所）。
    seg を与えると seg 行ごとに新しい波を始める（棚に並べる）。1 本に詰める量の限り（100 個で 9 割弱、1000 個で 5 割強）への対策。
    分かっている弱さ: 「T の時点で最後に言われた場所」ではなく「T に一番近い報告」を引く（T より後の報告も近ければ鳴る）。
      同じ物が数行おきに別の場所で言われると隣と混ざる（時刻の細かさの限り。小さい素数を増やすと細かく成る見込み、未確認）。
      刻みは状況（地の文）の報告向け。セリフ（意見）の割れに使うと、後に言った方が勝ってしまう。"""

    def __init__(self, d: int = D, n_primes: int = 40, seg: int | None = None, ps=None):
        self.d, self.seg = d, seg
        self.ps = np.asarray(primes(n_primes) if ps is None else ps, dtype=np.float64)
        self.waves: dict[int, np.ndarray] = {}
        self.places: list[str] = []

    def _k(self, t):
        return 0 if self.seg is None else (int(t) - 1) // self.seg

    def put(self, item: str, place: str, t: float):
        w = self.waves.setdefault(self._k(t), np.zeros(self.d, np.complex64))
        w += bind(sym(item, self.d), sym(place, self.d), clock(t, self.ps, self.d))
        if place not in self.places:
            self.places.append(place)

    def read(self, item: str, t: float):
        """→ [(場所, 重なり)] 多い順。"""
        w = self.waves.get(self._k(t))
        if w is None:
            return []
        key = bind(sym(item, self.d), clock(t, self.ps, self.d))
        s = [(p, round(near_wave(bind(key, sym(p, self.d)), w), 4)) for p in self.places]
        return sorted(s, key=lambda x: -x[1])
