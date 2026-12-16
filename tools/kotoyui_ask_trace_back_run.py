"""問いから手掛かりを一つずつ遡る時、元の問いと元の行の波を重ねると、要る行に着きやすく成るか・逸れるかの診断（研究担当 #1427・#1432、測る側の claude、1 回）。

  python tools/kotoyui_ask_trace_back_run.py --out 出力.json

本体も恒久の記憶も変えない。乱数なし。点の閾値は置かない。答えは作らない（着いた行と余計な行だけを見る。意味の理解の成績ではない）。
波は既存のまま: 文字の二つ組の波（i49zzzzz_reread_context の wave・near・grams、1024 次元）と、足して位相だけにする重ね（i49zzzzz_p0b34 の memory、重みは全部 1）。
字の重なりの波で、意味の近さは入っていない。行は 1 行ずつ別に持ち、重ねるのは問いの側だけ。
段 1 = 元の問いの波で全部の行を比べ、首位の行を選ぶ（どの列も同じ。検索の基準）。
段 2 以降 = 直前に選んだ行から手掛かりを作り、列ごとの重ねで、まだ選んでいない行から首位を選ぶ。
手掛かり（行だけから決まる）= 直前に選んだ行の内容語（解析の口の品詞が CONTENT の語。文に出た形のまま）のうち、元の問いの内容語に無い物を、行の順に全部。
  手掛かりの波 = その語の中の二つ組の波を全部足して位相だけにした物（語をまたぐ二つ組は作らない。1 字の語は二つ組が無いので波に入らない）。
列:
  現行             : 段 1 だけ
  手掛かりだけ     : 手掛かりの波
  行だけ           : 直前に選んだ行の波（156 節のまま。参考）
  問い＋手掛かり   : memory([問い, 手掛かり])（行を足す効果を分ける対照）
  問い＋手掛かり＋行: memory([問い, 手掛かり, 直前の行])（毎段作り直す。積まない）
  積む（参考）     : memory([問い] ＋ 今までの手掛かり全部 ＋ 今までの行全部）。研究担当は「今回は積まず」。成績に数えない
止まる時: 首位が同点／手掛かりに二つ組が無い／段の上限 3／残りの行が無い。
経過に残す物: 段、出発行、手掛かりの語、重ねた物、全部の行の点と順位（選んだ行も含む。抜く前に既に選んだ行が首位かを書く）、選んだ行、
  問いの側の文字列と選んだ行の二つ組の共有を 3 つに分けた区分（内容の語の中の二つ組を共有／それ以外だけを共有（助詞・語尾・句読点・語の境）／共有 0。止めない）、
  内容の語 = 問いの内容語と、その段で重ねた手掛かりの語（行だけの列は、直前の行の内容語）。成分ごとの近さ（重ねる前の目安。位相だけにした後の点とは一致しない）。
列どうしを比べられるのは、出発行が全部の列で同じ段まで（段 2 は必ず比べられる）。
人が置く物: 要る行（採点だけに使う。道具の選び方には渡さない）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49zzzp_state_text as ST  # noqa: E402
import i49zzzs_bind_state as SB  # noqa: E402
import i49zzzzz_p0b34 as P34  # noqa: E402
import i49zzzzz_reread_context as RC  # noqa: E402

VERSION = "遡りと元の行の重ねの診断 v2"  # v2（582 節）: --lure で誘い込む行を行 6・7 に足す。付けなければ v1 と同じ動き
# v1: 流す前の直し（2b の読点、共有の 3 区分、内容の語の共有で着いた段、止めていたらの数え）
KINDS = ("内容の語の中の二つ組を共有", "それ以外だけを共有", "共有 0")
DIMS = RC.DIMS
MAX_STAGE = 3
COLS = ("現行", "手掛かりだけ", "行だけ", "問い＋手掛かり", "問い＋手掛かり＋行", "積む（参考）")
MAIN_COLS = COLS[1:5]
QUESTION = "丸い鉢はどこにありそう？"
HABIT = "工房では、乾かす作品をいつも縁側に置く。"
OTHERS = ("昼すぎに、土を練って形を作った。", "釉薬の瓶を二つ並べて、ふたを閉めた。", "皿の底に印を押してから、手を洗った。")
# 例 = 手掛かりの行と、要る行（人が置く。採点だけ）。行の並びは どの例も 習慣・別の作業 2 つ・手掛かりの行・別の作業 1 つ（行 1〜5）
KEYS = {
    "1 直接": ("丸い鉢を縁側に置いた。", (4,)),
    "2 類推": ("丸い鉢をいつもの場所で乾かすことにした。もう置いてきた。", (4, 1)),
    "2b 類推・字の重ならない言い換え": ("丸い鉢はふだんの所へ運んで、水気を飛ばしている。", (4, 1)),
    "3 例外": ("今日は縁側がぬれていたので、丸い鉢は裏の台で乾かしている。", (4,)),
    "4 根拠不足": ("丸い鉢は今朝届いた。", (4,)),
}


# 誘い込む行（582 節、研究担当 #1435。測る側が書いた。どちらも別の品の話で、根拠ではない）。行 6・7 に足すので、行 1〜5 の番号は変わらない
LURES = ("土瓶はいつも軒下で乾かすことにしている。",      # 甲: 問いの字を持たない別件。習慣の行や例 2 の手掛かりと字を共有する
         "丸い皿は縁側に置いたあと、軒下へ移した。")      # 乙: 問いの字（丸い）も持つ別件
LURE_ROWS = (6, 7)
LURE_ON = False


def rows_of(name):
    base = [HABIT, OTHERS[0], OTHERS[1], KEYS[name][0], OTHERS[2]]
    return base + list(LURES) if LURE_ON else base


def watch(steps):
    """段 2 以降で、習慣の行（行 1）と誘い込む行の、まだ選んでいない行の中の順位と点。"""
    out, seen = [], []
    for s in steps:
        if s["段"] >= 2 and "点" in s:
            left = {i: v for i, v in s["点"].items() if i not in seen}
            out.append(dict(段=s["段"], 出発行=s["出発行"], 行={i: dict(順位=1 + sum(1 for v in left.values() if v > left[i]), 点=left[i]) for i in (1,) + LURE_ROWS if i in left}))
        if s["選んだ行"] is not None:
            seen.append(s["選んだ行"])
    return out


def content(parse, text):
    """内容語を、文に出た形のまま、出た順に。"""
    return [t[5] for t in parse(text) if t[2] in ST.CONTENT]


def cue_of(parse, row, question):
    have = set(content(parse, question))
    out = []
    for w in content(parse, row):
        if w not in have and w not in out:
            out.append(w)
    return out


def word_grams(words):
    return [w[i:i + 2] for w in words for i in range(len(w) - 1)]


def cue_wave(words):
    g = word_grams(words)
    if not g:
        return None
    acc = np.zeros(DIMS, dtype=np.complex64)
    for x in g:
        acc += SB.gram_wave(x, DIMS)
    return np.exp(1j * np.angle(acc)).astype(np.complex64)


def rank(scores):
    order = sorted(scores, key=lambda i: (-scores[i], i))
    return {i: 1 + sum(1 for j in scores if scores[j] > scores[i]) for i in order}


def stage(rows, parts, visited, side_grams, side_content):
    """parts = [(名, 波)]。→ 1 段の記録。parts を memory で重ねて、全部の行と比べる。"""
    q = P34.memory([w for _, w in parts]) if len(parts) > 1 else parts[0][1]
    sc = {i + 1: float(np.float32(RC.near(RC.wave(x), q))) for i, x in enumerate(rows)}
    rk = rank(sc)
    left = {i: v for i, v in sc.items() if i not in visited}
    out = dict(重ねた物=[n for n, _ in parts], 点=sc, 順位=rk, 既に選んだ行が首位=sorted(i for i in visited if rk[i] == 1), 選んだ行=None, 止まった=None)
    if not left:
        out["止まった"] = "残りの行が無い"
        return out
    top = max(left.values())
    tops = sorted(i for i, v in left.items() if v == top)
    if len(tops) > 1:
        out["止まった"] = "首位が同点"
        out["同点の行"] = tops
        return out
    p = tops[0]
    share = sorted(RC.grams(rows[p - 1]) & side_grams)
    inner = sorted(RC.grams(rows[p - 1]) & side_content)
    kind = KINDS[0] if inner else (KINDS[1] if share else KINDS[2])
    out.update(選んだ行=p, 選んだ行の点=sc[p], 次点との差=top - max([v for i, v in left.items() if i != p] or [top]), 共有した二つ組=share, 内容の語の中の共有=inner, 共有の区分=kind,
               成分ごとの近さ={n: {i + 1: float(np.float32(RC.near(RC.wave(x), w))) for i, x in enumerate(rows)} for n, w in parts})
    comp = {n: v[p] for n, v in out["成分ごとの近さ"].items()}
    out["選んだ行でいちばん近い成分"] = max(comp, key=lambda n: (comp[n], n))
    return out


def trace(parse, name, col):
    rows = rows_of(name)
    qw = RC.wave(QUESTION)
    qc = set(word_grams(content(parse, QUESTION)))
    first = stage(rows, [("問い", qw)], set(), RC.grams(QUESTION), qc)
    first.update(段=1, 出発行=None, 手掛かり=None)
    steps = [first]
    visited, cues, lines = [], [], []
    if first["選んだ行"] is not None:
        visited.append(first["選んだ行"])
    while col != COLS[0] and steps[-1]["選んだ行"] is not None and len(steps) < MAX_STAGE:
        last = visited[-1]
        words = cue_of(parse, rows[last - 1], QUESTION)
        cw = cue_wave(words)
        if cw is None:
            steps.append(dict(段=len(steps) + 1, 出発行=last, 手掛かり=words, 選んだ行=None, 止まった="手掛かりに二つ組が無い"))
            break
        cues.append((words, cw))
        lines.append(last)
        lw = RC.wave(rows[last - 1])
        cg = set(word_grams(words))
        if col == COLS[1]:
            parts, side, inner = [("手掛かり", cw)], cg, cg
        elif col == COLS[2]:
            parts, side, inner = [("行", lw)], RC.grams(rows[last - 1]), set(word_grams(content(parse, rows[last - 1])))
        elif col == COLS[3]:
            parts, side, inner = [("問い", qw), ("手掛かり", cw)], RC.grams(QUESTION) | cg, qc | cg
        elif col == COLS[4]:
            parts, side, inner = [("問い", qw), ("手掛かり", cw), ("行", lw)], RC.grams(QUESTION) | cg | RC.grams(rows[last - 1]), qc | cg
        else:
            parts = [("問い", qw)] + [("手掛かり%d" % (k + 1), w) for k, (_, w) in enumerate(cues)] + [("行%d" % i, RC.wave(rows[i - 1])) for i in lines]
            inner = qc | {g for ws, _ in cues for g in word_grams(ws)}
            side = RC.grams(QUESTION) | inner | {g for i in lines for g in RC.grams(rows[i - 1])}
        s = stage(rows, parts, set(visited), side, inner)
        s.update(段=len(steps) + 1, 出発行=last, 手掛かり=words, 二つ組の無い語=[w for w in words if len(w) < 2])
        steps.append(s)
        if s["選んだ行"] is not None:
            visited.append(s["選んだ行"])
    need = KEYS[name][1]
    picked = [s for s in steps if s["選んだ行"] is not None]
    reach = {n: next((s["段"] for s in picked if s["選んだ行"] == n), None) for n in need}
    solid = {n: next((s["段"] for s in picked if s["選んだ行"] == n and s["共有の区分"] == KINDS[0]), None) for n in need}
    extra = [dict(段=s["段"], 行=s["選んだ行"], いちばん近い成分=s.get("選んだ行でいちばん近い成分"), 共有の区分=s["共有の区分"]) for s in picked if s["選んだ行"] not in need]
    stop = steps[-1]["止まった"] or ("段の上限" if len(steps) >= MAX_STAGE else "現行は段 1 だけ")
    # 内容の語の共有が無い段で止めていたら（同じ出力から数えるだけ。動きは変えない）
    cut = []
    for s in picked:
        if s["共有の区分"] != KINDS[0]:
            break
        cut.append(s["選んだ行"])
    lured = next((dict(段=s["段"], 行=s["選んだ行"], 出発行=s["出発行"], 共有の区分=s["共有の区分"], いちばん近い成分=s.get("選んだ行でいちばん近い成分")) for s in picked if s["選んだ行"] in LURE_ROWS), None)
    return dict(列=col, 選んだ行の並び=visited, 最初に別件へ逸れた=lured, 習慣の行と別件の順位=watch(steps), 選んだ行の区分=[s["共有の区分"] for s in picked], 要る行=list(need), 到達段=reach, 内容の語の共有で着いた段=solid,
                要る行に全部着いた=all(v is not None for v in reach.values()), 内容の語の共有で全部着いた=all(v is not None for v in solid.values()),
                余計な行=extra, 初めて逸れた=extra[0] if extra else None, 止まった理由=stop,
                内容の語の共有が無い段=[s["段"] for s in picked if s["共有の区分"] != KINDS[0]], 共有の無い段=[s["段"] for s in picked if s["共有の区分"] == KINDS[2]],
                既に選んだ行が首位に成った段=[s["段"] for s in steps if s.get("既に選んだ行が首位")],
                止めていたら=dict(並び=cut, 要る行に全部着いた=all(n in cut for n in need), 余計な行=[i for i in cut if i not in need]), 段ごと=steps)


def run(parse, lure=False):
    global LURE_ON
    LURE_ON = bool(lure)
    out = dict(版=VERSION, 誘い込む行=list(LURES) if LURE_ON else [], 問い=QUESTION, 問いの内容語=content(parse, QUESTION), 列=list(COLS), 成績に数える列=list(MAIN_COLS), 段の上限=MAX_STAGE, 例={}, 数え={})
    for name in KEYS:
        rows = rows_of(name)
        cols = {c: trace(parse, name, c) for c in COLS}
        same = []
        for k in range(2, MAX_STAGE + 1):
            dep = {c: next((s["出発行"] for s in t["段ごと"] if s["段"] == k), "無し") for c, t in cols.items() if c != COLS[0]}
            if len(set(map(str, dep.values()))) == 1 and "無し" not in dep.values():
                same.append(k)
            else:
                break
        out["例"][name] = dict(行=rows, 行の内容語=[content(parse, x) for x in rows], 要る行=list(KEYS[name][1]),
                              問いと行の共有=[sorted(RC.grams(x) & RC.grams(QUESTION)) for x in rows], 習慣の行と行の共有=[sorted(RC.grams(x) & RC.grams(rows[0])) for x in rows], 比べられる段=same, 列=cols)
    ex = out["例"]
    out["数え"] = {c: dict(要る行に全部着いた例=[n for n, e in ex.items() if e["列"][c]["要る行に全部着いた"]],
                         内容の語の共有で全部着いた例=[n for n, e in ex.items() if e["列"][c]["内容の語の共有で全部着いた"]],
                         内容の語の共有で着いた段={n: e["列"][c]["内容の語の共有で着いた段"] for n, e in ex.items()}, 選んだ行の区分={n: e["列"][c]["選んだ行の区分"] for n, e in ex.items()},
                         最初に別件へ逸れた={n: e["列"][c]["最初に別件へ逸れた"] for n, e in ex.items()}, 習慣の行と別件の順位={n: e["列"][c]["習慣の行と別件の順位"] for n, e in ex.items()},
                         余計な行の中身={n: e["列"][c]["余計な行"] for n, e in ex.items()}, 止めていたら={n: e["列"][c]["止めていたら"] for n, e in ex.items()},
                         到達段={n: e["列"][c]["到達段"] for n, e in ex.items()}, 選んだ行の並び={n: e["列"][c]["選んだ行の並び"] for n, e in ex.items()},
                         余計な行の数={n: len(e["列"][c]["余計な行"]) for n, e in ex.items()}, 初めて逸れた={n: e["列"][c]["初めて逸れた"] for n, e in ex.items()},
                         止まった理由={n: e["列"][c]["止まった理由"] for n, e in ex.items()}, 内容の語の共有が無い段={n: e["列"][c]["内容の語の共有が無い段"] for n, e in ex.items()},
                         既に選んだ行が首位に成った段={n: e["列"][c]["既に選んだ行が首位に成った段"] for n, e in ex.items()}) for c in COLS}
    out["数え"]["段 1 の首位"] = {n: e["列"][COLS[0]]["選んだ行の並び"] for n, e in ex.items()}
    out["数え"]["比べられる段"] = {n: e["比べられる段"] for n, e in ex.items()}
    out["数え"]["段 2 の手掛かり"] = {n: next((s["手掛かり"] for s in e["列"][COLS[4]]["段ごと"] if s["段"] == 2), None) for n, e in ex.items()}
    return out


def lines_of(out):
    rows = [dict(版=out["版"], 問いの内容語=out["問いの内容語"], 数え=out["数え"])]
    for n, e in out["例"].items():
        rows.append(dict(例=n, 行の内容語=e["行の内容語"], 問いと行の共有=e["問いと行の共有"], 比べられる段=e["比べられる段"]))
        for c, t in e["列"].items():
            rows.append(dict(例=n, 列=c, 段ごと=[{k: v for k, v in s.items() if k != "成分ごとの近さ"} for s in t["段ごと"]]))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--lure", action="store_true", help="誘い込む行（行 6・7）を足す（582 節）")
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make(), a.lure)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for x in lines_of(res):
        o.write((json.dumps(x, ensure_ascii=False, default=str) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
