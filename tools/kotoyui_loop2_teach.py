"""報告の読み v0.4 の板（句の板・行いの板）を、教えた例と覚えた例から作る（完成の道。docs/completion_track.md の 4 節と 道 8）。

  python tools/kotoyui_loop2_teach.py build [--teach examples/loop2/teach] [--learned examples/loop2/learned] [--out assets/loop2/boards.json]
  python tools/kotoyui_loop2_teach.py check [--teach examples/loop2/teach] [--folds 10] [--show]
  python tools/kotoyui_loop2_teach.py test [--audit examples/loop2/audit] [--boards assets/loop2/boards.json] [--show]
教えた例（<teach>/*.txt、名前の順）: 1 行 = 「行い<TAB>話者「…{物}…[場所]…(無い場所)…〈自分で見た・した述語〉…《無いと言う述語》…【引っ込める語】…」」。
  # の行と空の行は読まない。行いの欄（有った / 無かった / 取り下げ / 他）は、印から決まる行いと合っているかの確かめに使う。
  行いの欄が「句」の行は、句の札だけを教える行（述語の札は教えない。物語から覚えた行 = tools/kotoyui_loop2_learn.py が書き出す）。
覚えた例（<learned>/*.txt。在れば、教えた例に足して板を作る。無ければ、教えた例だけ）。check は、--learned を渡した時だけ足す。
build: 全部の例で板を作って書く。印と句が合わない行（印の中に句の頭が無い、2 つ以上在る）は数えて並べる（その印は使わない）。
check: 例を folds 個の組に分け（並びの順に 1 つずつ配る）、1 組を外して残りで板を作り、外した組を読ませる。全部の組でこれをして、外れを数える。
  板を作るのに使っていない例での当たり外れなので、教えていない言い方でどの位読めるかの目安に成る（教えた人が同じなので、独立した試験ではない）。
test: 作り終えた板で、確かめ用の例（<audit>/*.txt。教えた例と同じ形で、板を作るのには使わない）を読んで、外れを数える。
出力（build）: {版, 句: 票の板, 句2: 票の板, 述語: 票の板, 元: {行の数, 覚えた行の数, 句の例の数, 述語の例の数, 合わなかった印の数, 役の板}}。
乱数なし。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import kotoyui_report_reader as R  # noqa: E402
import kotoyui_role_board as RB  # noqa: E402
import kotoyui_tally as TL  # noqa: E402

LEARNED = os.path.join(ROOT, "examples", "loop2", "learned")

PHRASE_ONLY = "句"                                                  # 行いの欄がこれなら、句の札だけを教える行


def load_teach(folder):
    """→ [(ファイル, 行の番号, 行い, 印つきの行)]。フォルダが無ければ空。"""
    rows = []
    if not folder or not os.path.isdir(folder):
        return rows
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith(".txt"):
            continue
        with open(os.path.join(folder, fn), encoding="utf-8") as f:
            for no, raw in enumerate(f, 1):
                s = raw.rstrip("\n")
                if not s.strip() or s.lstrip().startswith("#"):
                    continue
                assert "\t" in s, f"{fn} {no} 行目: タブが無い"
                act, line = s.split("\t", 1)
                assert act in R.ACT_LABELS or act == PHRASE_ONLY, f"{fn} {no} 行目: 知らない行い {act}"
                rows.append((fn, no, act, line.strip()))
    return rows


def shape_row(reader, line):
    """印つきの行 → {発話, 文: [語の並び], 句: [(句, 手がかり, 札)], 句の文, 印: [{句の頭: 札}], 述語: [(文の番号, 語の番号, 札)], 問題}。"""
    plain, spans = R.strip_marks(line)
    who, text = R.split_line(plain)
    shift = len(plain) - len(text) - (1 if who is not None else 0)       # 発話が始まる位置（話者と「 の分）
    spans = [(s - shift, e - shift, lab) for s, e, lab in spans]
    pos, sents, items, used, marks, preds, pred_lab = 0, [], [], [0] * len(spans), [], [], {}
    shapes = reader.shapes(text)
    for toks, phs, feats in shapes:
        at = {}
        marks.append({})
        for t in toks:
            k = text.find(t[5], pos)
            assert k >= 0, (text, t)
            at[t[0]] = (k, k + len(t[5]))
            pos = k + len(t[5])
        sents.append(toks)
        for ph, f in zip(phs, feats):
            hs, he = at[ph["頭"]]
            lab = R.OTHER
            for j, (s, e, mark) in enumerate(spans):
                if mark in R.NP_LABELS and s <= hs and he <= e:
                    lab = mark
                    used[j] += 1
            if ph["品詞"] == "PRON":
                lab = R.OTHER
            marks[-1][ph["頭"]] = lab
            items.append((ph, f, lab, len(sents) - 1))
        cand = R.predicates(toks)
        for j, (s, e, mark) in enumerate(spans):                       # 述語の印: 印の中の候補のうち、印の外に掛かる語（根）だけに札を付ける
            if mark not in R.PRED_LABELS:
                continue
            inside = [i for i in cand if s <= at[i][0] and at[i][1] <= e]
            used[j] += len(inside)
            tops = [i for i in inside if toks[i - 1][3] not in inside or toks[i - 1][3] == i] or inside
            for i in tops[:1]:
                pred_lab[(len(sents) - 1, i)] = mark
        for i in cand:
            preds.append((len(sents) - 1, i, pred_lab.get((len(sents) - 1, i), R.OTHER)))
    bad = [f"印「{text[s:e]}」（{lab}）に合う語が {n} 個" for (s, e, lab), n in zip(spans, used)
           if n == 0 or (n > 1 and lab in R.NP_LABELS)]              # 述語の印は、2 語に分かれた動詞（置き＋忘れ）に掛かっても良い
    return dict(話者=who, 発話=text, 文=sents, 句=[x[:3] for x in items], 句の文=[x[3] for x in items], 印=marks, 述語=preds, 問題=bad, 形=shapes)


def around_rows(sh, marks=None):
    """行の形 → 2 回目の読みの例 [(手がかり + 周りの札の手がかり, 札, 句)]。marks = 周りの札（無ければ教えた札）。"""
    extra = R.around_feats(sh["形"], marks or sh["印"])
    flat = [a for rows in extra for a in rows]
    return [(f + a, lab, ph) for (ph, f, lab), a in zip(sh["句"], flat)]


def pred_rows_of(reader, sh, marks=None):
    """行の形 → 述語の例 [(手がかり, 札)]。marks = 句の札（無ければ教えた札）。"""
    marks = marks or sh["印"]
    cues = R.line_cues(sh["文"])
    return [(R.pred_feats(sh["文"][k], i, marks[k], reader.role_board, cues), lab) for k, i, lab in sh["述語"]]


def examples(reader, rows):
    """→ (句の例, 述語の例, 行ごとの形, 問題の並び)。"""
    np_rows, pred_rows, shapes, bad = [], [], [], []
    for fn, no, act, line in rows:
        sh = shape_row(reader, line)
        shapes.append(sh)
        bad += [f"{fn} {no}: {b}" for b in sh["問題"]]
        np_rows += [(f, lab) for ph, f, lab in sh["句"] if ph["品詞"] != "PRON"]
        sh["句だけ"] = act == PHRASE_ONLY
        if sh["句だけ"]:                                             # 句の札だけを教える行: 述語の札は、教えない
            continue
        pred_rows += pred_rows_of(reader, sh)
        got = R.act_of([lab for _, _, lab in sh["述語"]], [lab for _, _, lab in sh["句"]])
        if got != act:
            bad.append(f"{fn} {no}: 行いの欄が {act}、印からは {got} ｜ {sh['発話']}")
    return np_rows, pred_rows, shapes, bad


def make_reader(a):
    rb = RB.load(a.role_board) if a.role_board and os.path.exists(a.role_board) else None
    return R.Reader(R.make_parse(), None, rb)


def build_boards(reader, rows, learned=()):
    """教えた例（rows）と覚えた例（learned）→ (板, 合わなかった印の並び)。"""
    rows, learned = list(rows), list(learned)
    np_rows, pred_rows, shapes, bad = examples(reader, rows + learned)
    np2 = [(f, lab) for sh in shapes for f, lab, ph in around_rows(sh) if ph["品詞"] != "PRON"]
    boards = dict(版=R.VERSION, 句=TL.teach(np_rows, R.NP_LABELS), 句2=TL.teach(np2, R.NP_LABELS), 述語=TL.teach(pred_rows, R.PRED_LABELS),
                  元=dict(行の数=len(rows), 覚えた行の数=len(learned), 句の例の数=len(np_rows), 述語の例の数=len(pred_rows), 合わなかった印の数=len(bad),
                         役の板=bool(reader.role_board)))
    return boards, bad


def cmd_build(a):
    reader = make_reader(a)
    rows, learned = load_teach(a.teach), load_teach(a.learned)
    boards, bad = build_boards(reader, rows, learned)
    np_n, pred_n = boards["元"]["句の例の数"], boards["元"]["述語の例の数"]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(boards, f, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    for b in bad:
        print("合わない:", b)
    print(json.dumps(dict(行=len(rows), 覚えた行=len(learned), 句の例=np_n, 述語の例=pred_n, 合わなかった数=len(bad),
                          句の板=dict(手がかり=len(boards["句"]["票"]), 回った数=boards["句"]["回った数"], 最後の周の外れ=boards["句"]["最後の周の外れ"]),
                          述語の板=dict(手がかり=len(boards["述語"]["票"]), 回った数=boards["述語"]["回った数"], 最後の周の外れ=boards["述語"]["最後の周の外れ"])),
                     ensure_ascii=False))


class Tally:
    """読みと教えた札の、当たり外れの数え。"""

    def __init__(self):
        self.hit = dict(句=0, 述語=0, 行い=0)
        self.tot = dict(句=0, 述語=0, 行い=0)
        self.conf = dict(句={}, 述語={}, 行い={})
        self.misses = []

    def count(self, kind, want, got):
        self.tot[kind] += 1
        self.hit[kind] += want == got
        self.conf[kind][(want, got)] = self.conf[kind].get((want, got), 0) + 1

    def judge(self, reader, nb, pb, row, sh, nb2=None):
        """1 行を、板 nb（句）・nb2（句の 2 回目）・pb（述語）で読んで、教えた札と比べる。読み方は、読み手（Reader.read_shapes）そのもの。"""
        boards = dict(句=nb, 述語=pb)
        if nb2 is not None:
            boards["句2"] = nb2
        rows, preds = R.Reader(reader.parse, boards, reader.role_board).read_shapes(sh["形"])
        got_marks = [{} for _ in sh["文"]]
        for (ph, f, lab), sk, r in zip(sh["句"], sh["句の文"], rows):
            got = r["札"]
            got_marks[sk][ph["頭"]] = got
            if ph["品詞"] == "PRON":
                continue
            self.count("句", lab, got)
            if got != lab:
                self.misses.append(f"句 {row[0]} {row[1]}: 「{ph['句']}」 教えた {lab} / 読んだ {got} ｜ {sh['発話']}")
        if row[2] == PHRASE_ONLY:                                    # 句の札だけを教える行: 述語と行いは、数えない
            return
        at = {(p["文"], p["頭"]): p["札"] for p in preds}
        got_preds = []
        for sk, ti, lab in sh["述語"]:
            got = at[(sk, ti)]
            got_preds.append(got)
            self.count("述語", lab, got)
            if got != lab:
                self.misses.append(f"述語 {row[0]} {row[1]}: 「{sh['文'][sk][ti - 1][5]}」 教えた {lab} / 読んだ {got} ｜ {sh['発話']}")
        got = R.act_of(got_preds, [x for m in got_marks for x in m.values()])
        self.count("行い", row[2], got)
        if got != row[2]:
            self.misses.append(f"行い {row[0]} {row[1]}: 教えた {row[2]} / 読んだ {got} ｜ {sh['発話']}")

    def report(self, show, bad, **head):
        if show:
            for m in self.misses:
                print(m)
        for b in bad:
            print("合わない:", b)

        def table(c, labels):
            return {lab: {g: c.get((lab, g), 0) for g in labels if c.get((lab, g), 0)} for lab in labels}
        print(json.dumps(dict(head,
                              句=dict(当たり=self.hit["句"], 全部=self.tot["句"], 教えた札ごと=table(self.conf["句"], R.NP_LABELS)),
                              述語=dict(当たり=self.hit["述語"], 全部=self.tot["述語"], 教えた札ごと=table(self.conf["述語"], R.PRED_LABELS)),
                              行い=dict(当たり=self.hit["行い"], 全部=self.tot["行い"], 教えた札ごと=table(self.conf["行い"], R.ACT_LABELS))), ensure_ascii=False))


def cmd_check(a):
    reader = make_reader(a)
    rows = load_teach(a.teach) + load_teach(a.learned)
    _, _, shapes, bad = examples(reader, rows)
    k, tl = a.folds, Tally()
    for fold in range(k):
        train = [i for i in range(len(rows)) if i % k != fold]
        nb = TL.teach([(f, lab) for i in train for ph, f, lab in shapes[i]["句"] if ph["品詞"] != "PRON"], R.NP_LABELS)
        nb2 = TL.teach([(f, lab) for i in train for f, lab, ph in around_rows(shapes[i]) if ph["品詞"] != "PRON"], R.NP_LABELS)
        pb = TL.teach([r for i in train if not shapes[i]["句だけ"] for r in pred_rows_of(reader, shapes[i])], R.PRED_LABELS)
        for i in range(len(rows)):
            if i % k == fold:
                tl.judge(reader, nb, pb, rows[i], shapes[i], nb2)
    tl.report(a.show, bad, 行=len(rows), 組=k)


def cmd_test(a):
    """作り終えた板で、確かめ用の例（板を作るのに使っていない例）を読む。"""
    reader = make_reader(a)
    boards = R.load_boards(a.boards)
    rows = load_teach(a.audit)
    _, _, shapes, bad = examples(reader, rows)
    tl = Tally()
    for row, sh in zip(rows, shapes):
        tl.judge(reader, boards["句"], boards["述語"], row, sh, boards.get("句2"))
    tl.report(a.show, bad, 行=len(rows), 板=os.path.basename(a.boards))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("build", cmd_build), ("check", cmd_check), ("test", cmd_test)):
        p = sub.add_parser(name)
        p.add_argument("--teach", default=os.path.join(ROOT, "examples", "loop2", "teach"))
        p.add_argument("--role-board", default=R.ROLE_BOARD)
        p.set_defaults(fn=fn)
        if name == "build":
            p.add_argument("--out", default=R.BOARDS)
            p.add_argument("--learned", default=LEARNED, help="覚えた例のフォルダ（無ければ、教えた例だけで作る）")
        else:
            p.add_argument("--show", action="store_true")
        if name == "check":
            p.add_argument("--folds", type=int, default=10)
            p.add_argument("--learned", default=None, help="覚えた例のフォルダ（渡した時だけ足す）")
        if name == "test":
            p.add_argument("--audit", default=os.path.join(ROOT, "examples", "loop2", "audit"))
            p.add_argument("--boards", default=R.BOARDS)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
