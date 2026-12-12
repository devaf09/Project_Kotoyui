"""時刻の核 v0.1（開発用。BOT の核の差し替え。既定の循環は変えない）。掲示板 #774 の案。

持ち主 12/12 の考え: 状況（語り = 話者の無い行）とセリフ（話者「…」の行）を分ける。持ち越す波を参考に行をまたいで変化を読む。
行と日の差を無くし、全部の文章を一列の行として扱う（日の変わり目は空き NIGHT 行）。
  語りの行: 入口の解析で (物, 場所) を取り（否定の付いた述語は入れない）、時刻の刻みの波 v0.4 の「速い」組（素数 2〜47 の 15 本）に、通し行番号で結んで入れる。
            この記録は日をまたいで持ち越す（JSON の並びで持ち、読む時に波を作り直す。同じ入力なら同じ結果）。
  セリフの行: 今の循環のまま（出どころごとに数える）。
  問い「X は…？」: X の語りの報告が在れば、今の行番号で読んだ 1 位を「状況の答え」とする。
    mode="並べ"（#775 の形。既定）: 循環に場所の行が無い（保留・場所の行なし）時だけ、状況の答えを回答にする。
      循環の答えや候補と食い違う時は保留（状況とセリフが割れた）にし、候補に状況の答えを「状況」の印で並べる。同じなら循環のまま。
    mode="先"（比べから除いた形。残すだけ）: 状況の答えが在れば、それを回答にする。
    reader="整数"（対照）: 波を使わず、同じ報告を整数の行番号で持ち、いちばん新しい報告の場所を状況の答えにする。
  状況の報告が無ければ、循環の返事のまま。
手で置いた値: 空き NIGHT 行（刻みの波の物）、15 本、「状況が先」の決まり（mode="先" の時だけ）、問いの物を「…は」の前から取る事。
今できない事: 予定・伝聞・セリフの中の「移した」。語りの中の予定は、完了と同じに入る。
"""
from __future__ import annotations

import re

import i49zzzzz_small_loop as L
import i49zzzzz_time_clock as C
import kotoyui_bot as B

VERSION = "時刻の核 v0.1"
SPEECH = re.compile(r"^[^「」]+「.*」\s*$")
ITEM_Q = re.compile(r"^(.+?)は")


def _pairs(line, parse):
    """語りの 1 行 → [(物, 場所)]。入口の物の場所の読み出しの行から取る。否定の付いた述語は入れない。"""
    t = L.F.open_talk(version=L.F.VERSION9)
    t = L.F.hear(t, line, parse)
    out = []
    for r in t["波"]["保存"]["行"]:
        if r.get("否定") or not r.get("場所") or not r.get("ほかの名詞"):
            continue
        out.append((r["ほかの名詞"][0]["句"], r["場所"][0]["表示"]))
    return out


def point(reports, item, at, reader="波"):
    """診断口（327 の後、掲示板 #789）: 外から与えた時点 at（通し行番号）で、item の所在を読む。会話の入口ではない。
    reports = [(物, 場所, 行)]。波: 全部の報告を速い組の波に入れ、at で読んだ並び（前後の区別は持たない）。
    整数: at 以前のいちばん新しい報告。無ければ答えなし（根拠なし）。"""
    mine = [x for x in reports if x[0] == item]
    if reader == "整数":
        before = [x for x in mine if x[2] <= at]
        if not before:
            return dict(答え=None, 根拠の行=[], 並び=[])
        last = max(before, key=lambda x: x[2])
        return dict(答え=last[1], 根拠の行=[last[2]], 並び=[(last[1], float(last[2]))])
    if not mine:
        return dict(答え=None, 根拠の行=[], 並び=[])
    m = C.Line(kind="速い")
    for it, pl, t in mine:
        m.put(it, pl, t)
    read = m.read(item, at)
    return dict(答え=read[0][0], 根拠の行=[x[2] for x in mine if x[1] == read[0][0]], 並び=read)


LONG_P = 24   # 329 節: 向きを読む長い周期（行）。照会と報告の差が半周期（12 行）未満の範囲だけで使う。手で置いた値


def point_sign(reports, item, at, period=LONG_P):
    """診断口（329 節、掲示板 #792）: 虚部の符号で前後を分ける。会話の入口ではない。
    重ねた状態から読む: その物の報告を全部、長い周期の成分（全次元が同じ周期）の波 1 本に重ね、場所ごとに解いて
    z = Σ exp(2πi(報告の行 − 時点)/周期) + 混線 を得る。虚部 > sin(π/周期)（半行より後）なら後の報告として除く。
    残った場所から、速い組の実部（近さ）がいちばん大きい場所を答える。残りが無ければ根拠なし。"""
    import numpy as np
    mine = [x for x in reports if x[0] == item]
    if not mine:
        return dict(答え=None, 根拠の行=[], 並び=[], 向き=[])
    d = C.D
    w = np.zeros(d, complex)
    for it, pl, t in mine:
        w += C.sym(it, d) * C.sym(pl, d) * np.exp(2j * np.pi * t / period)
    near = dict(point(reports, item, at, "波")["並び"])
    cut = float(np.sin(np.pi / period))
    sides = []
    for p in near:
        z = np.vdot(C.sym(item, d) * C.sym(p, d) * np.exp(2j * np.pi * at / period), w) / d
        sides.append(dict(場所=p, 虚部=round(float(z.imag), 4), 実部=round(float(z.real), 4), 近さ=near[p],
                          向き="後" if z.imag > cut else ("前" if z.imag < -cut else "同時")))
    keep = [x for x in sides if x["向き"] != "後"]
    if not keep:
        return dict(答え=None, 根拠の行=[], 並び=[], 向き=sides, 除いた=[x["場所"] for x in sides])
    best = max(keep, key=lambda x: x["近さ"])["場所"]
    return dict(答え=best, 根拠の行=[x[2] for x in mine if x[1] == best], 並び=[(x["場所"], x["近さ"]) for x in keep],
                向き=sides, 除いた=[x["場所"] for x in sides if x["向き"] == "後"])


class TimeCore(B.LoopCore):
    def __init__(self, parse=None, mode="並べ", reader="波", **flags):
        super().__init__(parse=parse, **flags)
        assert mode in ("先", "並べ") and reader in ("波", "整数")
        self.mode, self.reader = mode, reader

    def new(self):
        return dict(版=VERSION, 循環=super().new(), 状況=[], 行=0)

    def _memory(self, reports):
        m = C.Line(kind="速い")
        for it, pl, t in reports:
            m.put(it, pl, t)
        return m

    def day(self, mind, steps):
        loop, rows = super().day(mind["循環"], steps)
        reports, t = [list(r) for r in mind["状況"]], mind["行"] + (C.NIGHT if mind["行"] else 0)
        k = 0
        for st in steps:
            if "行" in st:
                t += 1
                if not SPEECH.match(st["行"]):
                    reports += [[it, pl, t] for it, pl in _pairs(st["行"], self.parse)]
                continue
            if "問い" not in st:
                continue
            r = rows[k]
            k += 1
            m = ITEM_Q.match(st["問い"])
            mine = [x for x in reports if m and x[0] == m.group(1)]
            if not mine:
                r["状況"] = None
                continue
            if self.reader == "波":
                read = self._memory(mine).read(m.group(1), t)
            else:
                last = max(mine, key=lambda x: x[2])
                read = [(last[1], float(last[2]))]
            ans = read[0][0]
            r["状況"] = dict(版=VERSION, 読み=self.reader, 答え=ans, 並び=read, 行=t, 根拠の行=[x[2] for x in mine if x[1] == ans])
            said = {x[1] for x in mine}   # 語りが言った場所（循環は語りも 1 人の語り手として数えるので、循環の候補から除いてセリフとする。324 節の後の直し）
            speech = ({c["場所"] for c in r.get("候補") or []} | ({r["回答"]} if r["種類"] == L.ANSWER else set())) - said
            if self.mode == "先" and ans != r["回答"]:
                r.update(返事=ans, 種類=L.ANSWER, 回答=ans, 聞き返し=None, 保留の理由=None, 食い違ったセリフ=sorted(speech - {ans}))
            elif self.mode == "並べ" and not speech:
                r.update(返事=ans, 種類=L.ANSWER, 回答=ans, 聞き返し=None, 保留の理由=None)
            elif self.mode == "並べ" and speech - {ans}:
                r.update(返事=B.DUNNO, 種類=L.HOLD, 回答=None, 保留の理由="状況とセリフが割れた",
                         候補=[dict(場所=ans, 印="状況")] + [dict(c, 印="セリフ") for c in r.get("候補") or [] if c["場所"] not in said]
                         + ([dict(場所=r["回答"], 印="セリフ")] if r["種類"] == L.ANSWER and r["回答"] != ans and not r.get("候補") else []))
        return dict(版=VERSION, 循環=loop, 状況=reports, 行=t), rows

    def experience(self, mind):
        return mind["循環"]["経験"]


B.register("刻み", lambda parse=None, **kw: TimeCore(parse=parse, mode="並べ", reader="波", **kw))
B.register("刻み整数", lambda parse=None, **kw: TimeCore(parse=parse, mode="並べ", reader="整数", **kw))
B.register("刻み先", lambda parse=None, **kw: TimeCore(parse=parse, mode="先", reader="波", **kw))
