"""I49zzzs: 作業と状態の組を、波で持てるか（研究担当の案 #35、未確定の試し）。状態と問いは正しく渡し、記憶の部品だけを測る。

比べる持ち方:
  足すだけ（ADD）   作業の波と状態の波を、別々に同じ重みで足す。どの作業がどの状態かは入らない（比べ役。A と B が同じ波になる）。
  結んで足す（BIND） 作業の鍵と状態の波を掛け合わせて（位相を足して）から足す。聞く時は鍵の位相を引いて、状態の候補との近さで読む。
                    この波は大きさ 1 の位相なので、循環畳み込みで結ぶ形（Plate 1995）と同じ事を、位相の足し算でやっている（I49zzs の掛け合わせと同じ作り）。
                    結びを解く所に近似は無く、雑音は一緒に足した他の組からだけ来る。
  表（TABLE）       作業ごとに最新の状態を書く。この作りでは必ず全部当たる（上限）。
鍵の作り方:
  別々   作業ごとに別の記号（素数の平方根から作る位相。乱数は使わない）。
  似せる 作業 =（物, 動き）の組。鍵は 2 つの波を足した物の位相（同じ物・同じ動きを持つ作業どうしが似る。「値札を貼る」と「値札を確かめる」）。
聞き方:
  作業 → 状態  1 つの鍵で引く。候補は状態の全部。
  状態 → 作業  状態の波で解くと、当てはまる作業の鍵の和が出る。近い順に、当てはまる数だけ取って、集合で比べる（全部合えば当たり）。
更新の持ち方（1 つの作業の状態を替えた後、古い状態を返さないか。替えていない作業も一緒に聞く）:
  足すだけ / 古い状態を外から渡して引く / 自分で読んだ状態を引く / 薄める（1 歩ごとに 2^(-1/半減期) を掛ける。消さない）
保持: 間に、聞かない別の組（関係ない発話の代わり）を何個か足してから聞く。薄める形では古い組ほど小さくなる。

乱数は使わない。記号の位相は、素数の平方根 × 黄金比 × 次元の番号の 3 乗（waves。I49zzs の sym_phases は、記号が多いと似た波の組が出るので使わない）。繰り返しは、記号の番号のずらしと、状態の割り当ての回しで作る。
手で置いた物: 次元、件数、状態の数、半減期、繰り返しの数、似せる鍵の作り（2 つの波の和の位相）、位相の作りの 3 乗。
"""
from __future__ import annotations

import numpy as np

import i49zzs_bind as B

ADD, BIND, TABLE = "足すだけ", "結んで足す", "表"
PLAIN, ORACLE, SELF, FADE = "足すだけ", "古い状態を渡して引く", "自分で読んで引く", "薄める"
N_STATE = 4        # 完了・中断・進行中・未着手 に当たる数（手で置いた値）
REPEATS = 16       # 繰り返し（記号のずらし × 割り当ての回し）


PHI = (5 ** 0.5 - 1) / 2
POWER = 3          # 位相の作り: 素数の平方根 × 黄金比 ×（次元の番号の 3 乗）の小数（手で置いた値）


def waves(n, dims, skip=0, power=POWER):
    """記号 n 個の波（大きさ 1 の位相、complex64）。乱数は使わない。
    I49zzs の sym_phases（素数の平方根 × 次元の番号）は、記号が多いと、ほとんど同じ波の組が出る（平方根の差が整数に近い素数の組。160 個で、1024 次元でも近さ .98）。
    次元の番号を 3 乗にすると、近さの平均も一番大きい値も、でたらめに作った時の見込みに近くなる（key_check で数える）。"""
    r = np.sqrt(np.array(B.primes(n + skip)[skip:], dtype=np.float64))[:, None]
    d = (np.arange(dims, dtype=np.float64)[None, :] + 1.0) ** power
    return np.exp(2j * np.pi * ((r * PHI * d) % 1.0)).astype(np.complex64)


def key_check(n, dims):
    """鍵がどれだけ別々かを数える。→ 作り方ごとの 近さの一番大きい値・平均 と、でたらめに作った時の見込み（平均 .886/√次元、一番大きい値 √(ln(組の数)/次元)）。"""
    def ov(k):
        g = np.abs(k @ np.conj(k).T) / k.shape[1]
        off = g[~np.eye(len(k), dtype=bool)]
        return [round(float(off.max()), 4), round(float(off.mean()), 4)]
    return dict(記号の数=n, 次元=dims, 平方根だけ_I49zzs=ov(np.exp(1j * B.sym_phases(n, dims)).astype(np.complex64)), 二乗=ov(waves(n, dims, power=2)), 三乗=ov(waves(n, dims)),
                見込み=[round(float(np.sqrt(np.log(n * (n - 1) / 2) / dims)), 4), round(float(0.886 / np.sqrt(dims)), 4)])


def task_keys(k, dims, skip=0, similar=False):
    """作業 k 個の鍵。similar なら、物 k/2 個 × 動き 2 個の組にして、2 つの波の和の位相を鍵にする（k は偶数）。"""
    if not similar:
        return waves(k, dims, skip)
    if k % 2:
        raise ValueError("似せる鍵は、作業の数が偶数の時だけ")
    things, acts = waves(k // 2, dims, skip), waves(2, dims, skip + k)
    out = [np.exp(1j * np.angle(things[t] + acts[a])) for t in range(k // 2) for a in range(2)]
    return np.asarray(out, dtype=np.complex64)


def key_overlap(keys):
    """鍵どうしの近さ（実部の平均 ÷ 次元）の、自分以外での一番大きい値と平均。"""
    g = np.real(keys @ np.conj(keys).T) / keys.shape[1]
    off = g[~np.eye(len(keys), dtype=bool)]
    return float(np.max(np.abs(off))) if len(off) else 0.0, float(np.mean(np.abs(off))) if len(off) else 0.0


def assign(k, r):
    """作業 j の状態（r は回し）。どの状態も、出来るだけ同じ数だけ出る。"""
    return [(j + r) % N_STATE for j in range(k)]


def swap_pair(st):
    """対の相手（A に対する B）: 状態の並びを 1 つ回す。出て来る状態と数は同じで、どの作業がどれかだけが替わる。"""
    return st[1:] + st[:1]


def write(keys, states, st, how=BIND, weights=None):
    """記憶の波 1 本。weights は組ごとの重み（薄める形で使う）。"""
    w = np.ones(len(st), dtype=np.float32) if weights is None else np.asarray(weights, dtype=np.float32)
    if how == ADD:
        return ((w[:, None] * keys[:len(st)]).sum(0) + (w[:, None] * states[st]).sum(0)).astype(np.complex64)
    return (w[:, None] * keys[:len(st)] * states[st]).sum(0).astype(np.complex64)


def read_state(mem, keys, states, j, how=BIND):
    """作業 j の状態を読む。→ (一番近い状態, 状態ごとの近さ)。"""
    v = mem if how == ADD else mem * np.conj(keys[j])
    sc = np.real(states.conj() @ v) / mem.shape[0]
    return int(np.argmax(sc)), sc


def read_tasks(mem, keys, states, s, m, how=BIND):
    """状態 s の作業を、近い順に m 個。→ (作業の集合, 作業ごとの近さ)。"""
    v = mem if how == ADD else mem * np.conj(states[s])
    sc = np.real(keys.conj() @ v) / mem.shape[0]
    return set(int(i) for i in np.argsort(-sc, kind="stable")[:m]), sc


def score_world(k, dims, similar=False, how=BIND, repeats=REPEATS):
    """件数 k の世界を繰り返して、作業 → 状態 と 状態 → 作業 の当たりを数える。"""
    f_hit = f_n = r_hit = r_n = r_multi_hit = r_multi_n = ties = 0
    margin, over = [], []
    for r in range(repeats):
        skip = 7 * r
        keys, states = task_keys(k, dims, skip, similar), waves(N_STATE, dims, skip + 2 * k + 3)
        over.append(key_overlap(keys)[0])
        st = assign(k, r)
        if how == TABLE:
            f_hit += k
            f_n += k
            by = sorted(set(st))
            r_hit += len(by)
            r_n += len(by)
            r_multi_n += sum(st.count(s) > 1 for s in by)
            r_multi_hit += sum(st.count(s) > 1 for s in by)
            continue
        mem = write(keys, states, st, how)
        for j in range(k):
            y, sc = read_state(mem, keys, states, j, how)
            top = np.sort(sc)[::-1]
            ties += bool(top[0] == top[1])
            margin.append(float(sc[st[j]] - np.max(np.delete(sc, st[j]))))
            f_hit += y == st[j]
            f_n += 1
        for s in sorted(set(st)):
            want = {j for j in range(k) if st[j] == s}
            got, _ = read_tasks(mem, keys, states, s, len(want), how)
            r_hit += got == want
            r_n += 1
            if len(want) > 1:
                r_multi_hit += got == want
                r_multi_n += 1
    return dict(件数=k, 次元=dims, 鍵="似せる" if similar else "別々", 持ち方=how, 作業から状態=round(f_hit / f_n, 4), 偶然=round(1 / N_STATE, 4), 同点=int(ties),
                差の一番小さい値=round(min(margin), 4) if margin else None, 状態から作業=round(r_hit / r_n, 4),
                状態から作業_当てはまる物が複数=round(r_multi_hit / r_multi_n, 4) if r_multi_n else None, 鍵の近さの一番大きい値=round(max(over), 4))


def pair_same(k, dims, similar=False):
    """A と B（どの作業がどの状態かだけ替えた対）で、記憶の波が同じになるか。→ 持ち方ごとの、波の差の大きさ ÷ 波の大きさ。"""
    keys, states = task_keys(k, dims, 0, similar), waves(N_STATE, dims, 2 * k + 3)
    a = assign(k, 0)
    b = swap_pair(a)
    out = {}
    for how in (ADD, BIND):
        ma, mb = write(keys, states, a, how), write(keys, states, b, how)
        out[how] = round(float(np.linalg.norm(ma - mb) / max(np.linalg.norm(ma), 1e-9)), 4)
    return out


def update_world(k, dims, fillers, how, half=None, similar=False, repeats=REPEATS):
    """k 個を順に書き、間に聞かない組を fillers 個足し、作業 0 の状態を替えてから、全部を聞く。
    → 替えた作業が新しい状態を返す割合、古い状態を返す割合、替えていない作業の当たり。half は薄める形の半減期（歩）。"""
    new_hit = old_hit = keep_hit = keep_n = n = 0
    lam = 1.0 if how != FADE else float(2.0 ** (-1.0 / half))
    for r in range(repeats):
        skip = 7 * r
        keys = task_keys(k + fillers + (fillers % 2 if similar else 0), dims, skip, similar)
        states = waves(N_STATE, dims, skip + 2 * len(keys) + 3)
        st = assign(k, r)
        mem = np.zeros(dims, dtype=np.complex64)
        for j in range(k):
            mem = (lam * mem + keys[j] * states[st[j]]).astype(np.complex64)
        for f in range(fillers):
            mem = (lam * mem + keys[k + f] * states[(f + r) % N_STATE]).astype(np.complex64)
        old, new = st[0], (st[0] + 1 + r % (N_STATE - 1)) % N_STATE
        if how == ORACLE:
            mem = mem - keys[0] * states[old]
        elif how == SELF:
            guess, _ = read_state(mem, keys, states, 0)
            mem = mem - keys[0] * states[guess]
        mem = (lam * mem + keys[0] * states[new]).astype(np.complex64)
        y, _ = read_state(mem, keys, states, 0)
        new_hit += y == new
        old_hit += y == old
        n += 1
        for j in range(1, k):
            yj, _ = read_state(mem, keys, states, j)
            keep_hit += yj == st[j]
            keep_n += 1
    return dict(件数=k, 次元=dims, 間の組=fillers, 更新=how, 半減期=half, 鍵="似せる" if similar else "別々", 新しい状態を返す=round(new_hit / n, 4), 古い状態を返す=round(old_hit / n, 4),
                替えていない作業の当たり=round(keep_hit / keep_n, 4) if keep_n else None)


# 本物の文から作る鍵が、どのくらい似ているか（run117。数えるだけ）。
GRAM_MOD = 1000003   # 文字の組の番号を収める素数（手で置いた値）
def gram_wave(gram, dims):
    """文字の組 1 つの波。組の文字の番号から決まる数の平方根 × 黄金比 × 次元の番号の 3 乗（乱数は使わない）。"""
    n = 0
    for ch in gram:
        n = (n * 65536 + ord(ch)) % GRAM_MOD      # 大きい数のままだと、小数の桁が足りなくなるので、素数で割った余りにする
    d = (np.arange(dims, dtype=np.float64) + 1.0) ** POWER
    return np.exp(2j * np.pi * ((((np.sqrt(float(n + 2)) * PHI) % 1.0) * d) % 1.0)).astype(np.complex64)


def text_key(text, dims, n=2):
    """文の鍵: 文字 n つ組の波を足した物の位相（大きさ 1）。同じ組を多く持つ文どうしが似る。"""
    t = "".join(text.split())
    grams = [t[i:i + n] for i in range(len(t) - n + 1)]
    if not grams:
        return np.ones(dims, dtype=np.complex64)
    acc = np.zeros(dims, dtype=np.complex64)
    for g in grams:
        acc += gram_wave(g, dims)
    return np.exp(1j * np.angle(acc)).astype(np.complex64)


def text_key_overlap(groups, dims=1024):
    """groups: 話ごとの [(作業の名前, 文)]。同じ話の中で、同じ作業の行どうし・違う作業の行どうしの鍵の近さを数える。
    → 組の数、近さの平均・一番大きい値・一番小さい値、違う作業の近さが同じ作業の近さを下回る割合（1 に近いほど分かれる）。"""
    same, diff = [], []
    for rows in groups:
        ks = [(name, text_key(text, dims)) for name, text in rows]
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                v = float(np.real(np.vdot(ks[i][1], ks[j][1])) / dims)
                (same if ks[i][0] == ks[j][0] else diff).append(v)
    st = lambda xs: dict(組=len(xs), 平均=round(float(np.mean(xs)), 4), 一番大きい値=round(float(np.max(xs)), 4), 一番小さい値=round(float(np.min(xs)), 4)) if xs else dict(組=0)
    sep = None
    if same and diff:
        a, b = np.asarray(same)[:, None], np.asarray(diff)[None, :]
        sep = round(float(np.mean((a > b) + 0.5 * (a == b))), 4)
    return dict(次元=dims, 同じ作業の行どうし=st(same), 違う作業の行どうし=st(diff), 分かれ具合=sep)
