"""記録（docs/i49_inner_vessel.md）の全部の節の一覧を作る（持ち主の頼み 2026-12-08「過去の実験結果は体系的に保存されてる？」から）。

節の見出し（## 番号. 題）を全部読み、テーマの帯ごとに、節の番号・題（そのまま）・その節に出る掲示板の番号・部品や道具のファイル・行の位置を並べて
docs/sections_index.md に書く。手では書き換えない。節を足したら、これを回して作り直す（tests/test_sections_index.py が、古くなっていないかを確かめる）。
題は記録の見出しの写しで、言い換えない。結果の一行は、見出しの「:」より後ろに書いてある物をそのまま使う。
使い方: python tools/make_sections_index.py [出力.md]
手で置いた値: 3 つの欄で拾う語の一覧（ENTRY・FRESH・GIVEN）、テーマの帯の区切り（THEMES）と、1 節に並べる掲示板の番号の数（8）・ファイルの数（4）。
"""
from __future__ import annotations

import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "docs", "i49_inner_vessel.md")
OUT = os.path.join(ROOT, "docs", "sections_index.md")
THEMES = ((1, "内面の器と思考のループ（速さの違う波 20 本、時間が進む器）"),
          (11, "関係の表・波で解く形・席・束ね方"),
          (49, "介入の板・外付けの覚え・足りない物の一覧"),
          (58, "状況波（時制・口調・間柄）"),
          (69, "3 つ組の波・返事を組む・通しでつなぐ"),
          (85, "先の向きを読む・場面の席・状態の表・問い掛けが指す状態"),
          (102, "作業と状態を波で持つ・日誌で教える・呼び名と話者"),
          (127, "読み落としの読み直し・今の問いへの返事の見分け"),
          (130, "休止中の振り返り・持ち越す経験・後報・聞き返し・訂正を戻す（P0-A）"),
          (145, "表し方の比べ・行の検索・離れた根拠・聞き返しの入口（P0-B）"),
          (193, "試験環境の会話段・章読み・窓口・観測器・役割と出来事の照合"),
          (220, "200 問の状況波あり／なし・返事の対象を選ぶ・属性で選ぶ"),
          (229, "問いの入口（肯否・物の場所・担い手）と、読み出しの診断"),
          (243, "最小の認知循環の完成試験と、思考の波の経路"))
HEAD = re.compile(r"^## (\d+)\. (.*)$")
BOARD = re.compile(r"#(\d{2,4})(?!\d)")
FILE = re.compile(r"(?:intervention|tools)/(?:past/)?[A-Za-z0-9_]+\.py")
N_BOARD, N_FILE = 8, 4
# 研究担当の案（#631）で足した 3 つの欄。語を機械で拾うだけで、中身を読んだ判定ではない。拾えなければ「—」。
ENTRY = (("通常入口", ("通常入口", "通常の入口")), ("部品", ("試験部品", "部品単独", "参照試験", "観測経路", "観察だけ", "診断")))
FRESH = (("初見", ("未見", "初見")), ("開発", ("開発", "作り物", "追試", "架空資料")))
GIVEN = ("札を渡", "作成者の札", "試験側が", "明示して渡", "参照の列", "参照（")


def tags(title, table):
    """見出しの語から欄の値を拾う（両方有れば両方）。"""
    return "・".join(name for name, words in table if any(w in title for w in words)) or "—"


def given(body):
    """本文に出る「測定側から渡した」事を示す語を、決めた一覧からそのまま拾う。"""
    text = "\n".join(body)
    return "・".join("「%s」" % w for w in GIVEN if w in text) or "—"


def sections(text):
    """→ [(番号, 題, 行の位置, 本文の行の一覧)]（見出しの順）。"""
    out, cur = [], None
    for i, line in enumerate(text.splitlines(), 1):
        m = HEAD.match(line)
        if m:
            cur = [int(m.group(1)), m.group(2).strip(), i, []]
            out.append(cur)
        elif cur is not None:
            cur[3].append(line)
    return [tuple(c) for c in out]


def uniq(xs, n):
    seen = []
    for x in xs:
        if x not in seen:
            seen.append(x)
    return seen[:n], len(seen)


def row(sec):
    num, title, pos, body = sec
    text = title + "\n" + "\n".join(body)
    boards, nb = uniq(BOARD.findall(text), N_BOARD)
    files, nf = uniq(FILE.findall(text), N_FILE)
    b = "・".join("#" + x for x in boards) + (" ほか" if nb > N_BOARD else "")
    f = "<br>".join("`%s`" % x for x in files) + ("<br>ほか" if nf > N_FILE else "")
    return "| %d | %s | %s | %s | %s | %s | %s | %d |" % (num, title.replace("|", "／"), tags(title, ENTRY), tags(title, FRESH), given(body),
                                                    b or "—", f or "—", pos)


def theme_of(num):
    name = THEMES[0][1]
    for start, title in THEMES:
        if num >= start:
            name = title
    return name


def build(text):
    secs = sections(text)
    lines = ["# 記録の全部の節の一覧", "",
             "`python tools/make_sections_index.py` で作り直す（手で書き換えない）。元は [i49_inner_vessel.md](i49_inner_vessel.md) の見出しで、題はその写し。",
             "読み方の案内と、今の状態（使っている・閉じた・未接続）は [experiments_index.md](experiments_index.md) の 6 節。部品と道具の一覧は [parts_list.md](parts_list.md)。",
             "掲示板の欄は、その節に出てくる投稿の番号（出た順、%d 個まで）。ファイルの欄は、その節に出てくる部品と道具（出た順、%d 個まで）。" % (N_BOARD, N_FILE),
             "入口か部品・初見か開発 の欄は、見出しに書いてある語を機械で拾った物（通常入口 = 「通常入口」「通常の入口」、部品 = 「試験部品」「参照試験」「診断」など、"
             "初見 = 「未見」「初見」、開発 = 「開発」「作り物」「追試」「架空資料」）。見出しに無ければ「—」で、「—」は未分類の意味。",
             "渡した情報 の欄は、本文に出る決まった語（%s）を拾った物。語が出るだけで、渡した事の判定ではない（「渡さない」と書いた節も拾う）。読む時の手掛かりに使う。" % "・".join(GIVEN),
             "全部で %d 節。" % len(secs), ""]
    last = None
    for s in secs:
        t = theme_of(s[0])
        if t != last:
            nums = [x[0] for x in secs if theme_of(x[0]) == t]
            lines += ["", "## %d〜%d 節: %s" % (nums[0], nums[-1], t), "", "| 節 | 題（記録の見出しの写し） | 入口か部品 | 初見か開発 | 渡した情報（本文の語） | 掲示板 | 部品・道具 | 行 |",
                      "|---|---|---|---|---|---|---|---|"]
            last = t
        lines.append(row(s))
    return "\n".join(lines) + "\n"


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    with open(SRC, encoding="utf-8") as f:
        s = build(f.read())
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


if __name__ == "__main__":
    main()
