"""足す方式の記憶の学び直しと、短期からの転送（測りの手順の候補。番号は未定。本流には繋いでいない）。

- LongMemory: 足す方式（W01）の 1 本。write_plain は普通に足す。write_relearn は、その問いで今いちばん強く読める候補を、
  読めた強さの分だけ引いてから、教える物を足す（掲示 #3091 の「ウ」）。weight で更新の全体を弱められる。
- clarity: 短期の読みの上位 2 つの得点から作る重み (a - b) / (a + b)（掲示 #3101。研究担当が手で設計した比べ用の式）。
- transfer: 短期（kotoyui_wavememory の Memory。W27 など）を問いで読み、首位の記号を、長期へ write_relearn で渡す。

記憶の原本へは差を足すだけで、伸び縮みも増幅もしない。読みは写しで行い、読む側の波は変えない。
候補の一覧（どの語が答えに成り得るか）は、外から渡す。元: kotoyui_results/order79〜order83。
"""
import numpy as np
import kotoyui_wavememory as W


def scores(x, cands):
    return np.real(np.conj(cands) @ x) / x.shape[0]


class LongMemory:
    def __init__(self, init, cands):
        self.H = np.asarray(init, np.complex128); self.Y = self.H.copy(); self.cands = np.asarray(cands, np.complex128)

    def read(self, key):
        return scores(np.conj(key) * (self.Y - self.H), self.cands)

    def write_plain(self, key, value):
        self.Y = self.Y + key * value

    def write_relearn(self, key, value, weight=1.0, exclude=None):
        """今の首位の候補を、読めた得点の分だけ引いてから、value を足す。返り値は（引いた候補の番号、その得点）。"""
        s = self.read(key).copy()
        if exclude is not None:
            s[exclude] = -np.inf
        j = int(np.argmax(s))
        self.Y = self.Y + weight * key * (value - s[j] * self.cands[j])
        return j, float(s[j])

    def size(self):
        """波の大きさ（|Y - H| の 2 乗 ÷ 成分数。1 組で 1.0）。"""
        return float(np.sum(np.abs(self.Y - self.H) ** 2) / self.Y.shape[0])


def short_read(short, key, cands, bundle=0):
    """短期（W.Memory）を、問いで読んだ得点の並び。短期の波は変えない。"""
    r = W.READ[short.read_kind](short.Y[bundle], short.H[bundle])
    return scores(W.UNBIND[short.bind_kind](r, key), cands)


def clarity(s):
    """上位 2 つの得点の正の部分 a、b から (a - b) / (a + b)。分母が 0 なら 0。手で設計した式。"""
    o = np.sort(s)[::-1]; a, b = max(float(o[0]), 0.0), max(float(o[1]), 0.0)
    return (a - b) / (a + b) if a + b > 0 else 0.0


def transfer(short, long, key, weighted=True, bundle=0):
    """短期の首位の記号を、長期へ渡す。いつ呼ぶかは、外で決める。返り値は（渡した候補の番号、重み）。"""
    s = short_read(short, key, long.cands, bundle); j = int(np.argmax(s)); w = clarity(s) if weighted else 1.0
    long.write_relearn(key, long.cands[j], weight=w)
    return j, w
