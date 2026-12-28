"""記号の波と結び・解き（ことゆいの部品 1）。

記号（語・物・場所・人）を、名前から決まる大きさ 1 の位相の並びにする。結ぶ = 要素ごとの掛け算、解く = 共役を掛ける、
近さ = Re(<a, b>) / 次元。元: Project_Kotoyui の intervention/i49zzzzz_time_clock.sym、i49zzzs_bind_state。
依存: numpy。乱数は使わない。ほかの部品は import しない（1 ファイルだけ写しても動く）。
"""
from __future__ import annotations

import hashlib

import numpy as np

__version__ = "0.1.0"
D = 2048            # 既定の次元（手で置いた値）
__all__ = ['sym', 'bind', 'unbind', 'near_wave', 'D']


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
