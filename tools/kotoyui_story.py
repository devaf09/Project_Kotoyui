"""物語の台本と「人の読み」の形（完成の道。docs/completion_writer_guide.md）。標準の部品だけで動く（書き手に渡す道具を兼ねる）。

  python tools/kotoyui_story.py check <フォルダ>          # 形の確かめ。全部の 物語.txt と 物語.gold.json を見る
  python tools/kotoyui_story.py spec <フォルダ> --out 仕様.json   # 循環の道具に渡す形（条件ごとの、日の並び）に直す。対照（返事の行を抜いた版）も作る

台本（物語.txt、UTF-8。1 行に 1 つ）:
  # で始まる行        覚え書き（読まない）。最初の「# 題: …」は題
  話者「発話」        会話の行
  ？問い              ことゆいへの問い（半角の ? でも良い）
  ＞話者「発話」      聞き返しへの返事の行（半角の > でも良い）。対照の版では抜く
  /翌日               日を替える
人の読み（物語.gold.json）:
  {"問い": [{"日": 1, "番": 1, "種類": "保留", "場所": null, "報告": {"場所": ["人", ...], ...}}, ...],
   "経験": [{"日": 1, "物": "…", "当たり": ["人"], "外れ": ["人"]}, ...],
   "対照の問い": [...同じ形...], "対照の経験": [...]}
  種類 = 回答 / 仮の答え / 保留。場所は、回答と仮の答えの時だけ書く。報告 = その問いの時点で生きている報告（場所ごとの、言っている人）。
  番 = その日の中での、問いの順番（1 始まり）。
別の読み（物語.alt.gold.json。在る時だけ）: 同じ決まりで読んでも、別の読みが成り立つ物語の、もう 1 つの読み。形は人の読みと同じ（全部の問いと経験を、その読みで書く）。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

KINDS = ("回答", "仮の答え", "保留")
NEXT_DAY = "/翌日"
LINE = re.compile(r"^([^「」\s][^「」]*)「(.*)」$")
Q_MARK, R_MARK = ("？", "?"), ("＞", ">")


def parse_story(text):
    """台本 → {題, 日: [[段, ...], ...]}。段 = {"行": 文} / {"問い": 文} / {"返事": 文}。形が違えば ValueError。"""
    title, days = None, [[]]
    for no, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if not s:
            continue
        if s.startswith("#"):
            m = re.match(r"^#\s*題\s*[:：]\s*(.+)$", s)
            if m and title is None:
                title = m.group(1).strip()
            continue
        if s == NEXT_DAY:
            days.append([])
            continue
        if s[0] in Q_MARK:
            q = s[1:].strip()
            if not q:
                raise ValueError(f"{no} 行目: 問いが空")
            days[-1].append({"問い": q})
            continue
        reply = s[0] in R_MARK
        body = s[1:].strip() if reply else s
        if not LINE.match(body):
            raise ValueError(f"{no} 行目: 「話者「発話」」の形でない: {s[:30]}")
        days[-1].append({"返事" if reply else "行": body})
    if any(not d for d in days):
        raise ValueError("行の無い日が在る")
    return dict(題=title, 日=days)


def to_days(story, control=False):
    """循環の道具の台本（1 日 = [{"行": …} か {"問い": …}]）。control=True なら返事の行を抜く。"""
    out = []
    for day in story["日"]:
        steps = []
        for st in day:
            if "返事" in st:
                if not control:
                    steps.append({"行": st["返事"]})
            else:
                steps.append(dict(st))
        out.append(steps)
    return out


def speakers(story):
    names = []
    for day in story["日"]:
        for st in day:
            body = st.get("行") or st.get("返事")
            if body:
                n = LINE.match(body).group(1)
                if n not in names:
                    names.append(n)
    return names


def questions(story):
    """→ [(日, 番)]（台本の順）。"""
    out = []
    for d, day in enumerate(story["日"], 1):
        k = 0
        for st in day:
            if "問い" in st:
                k += 1
                out.append((d, k))
    return out


def check_gold(story, gold):
    """人の読みの形を確かめる。→ 問題の一覧（空なら良い）。"""
    bad = []
    names = speakers(story)
    qs = questions(story)
    for key in ("問い", "経験", "対照の問い", "対照の経験"):
        if key not in gold:
            bad.append(f"「{key}」の欄が無い")
    for key in ("問い", "対照の問い"):
        rows = gold.get(key) or []
        got = [(r.get("日"), r.get("番")) for r in rows]
        if got != qs:
            bad.append(f"「{key}」の (日, 番) の並びが、台本の問いと合わない: 台本 {qs} / 読み {got}")
        for r in rows:
            tag = f"{key} {r.get('日')}-{r.get('番')}"
            if r.get("種類") not in KINDS:
                bad.append(f"{tag}: 種類が 回答 / 仮の答え / 保留 でない")
            if r.get("種類") in ("回答", "仮の答え") and not r.get("場所"):
                bad.append(f"{tag}: 場所が無い")
            if r.get("種類") == "保留" and r.get("場所"):
                bad.append(f"{tag}: 保留なのに場所が在る")
            rep = r.get("報告")
            if not isinstance(rep, dict):
                bad.append(f"{tag}: 報告の欄が無い（空なら {{}}）")
                continue
            for place, who in rep.items():
                if not isinstance(who, list) or not who:
                    bad.append(f"{tag}: 報告「{place}」の人が空")
                for w in who or []:
                    if w not in names:
                        bad.append(f"{tag}: 報告の人「{w}」が、台本の話者に居ない（行頭の名前で書く）")
    for key in ("経験", "対照の経験"):
        for e in gold.get(key) or []:
            if not isinstance(e.get("日"), int) or not e.get("物"):
                bad.append(f"{key}: 日 か 物 が無い")
            for side in ("当たり", "外れ"):
                for w in e.get(side) or []:
                    if w not in names:
                        bad.append(f"{key}: 「{w}」が、台本の話者に居ない")
    return bad


def load_dir(folder):
    """フォルダの中の 物語.txt と 物語.gold.json の組。→ [(名, 台本, 読み か None)]（名の順）。"""
    out = []
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith(".txt") or fn.startswith("MANIFEST"):   # 指紋の一覧は、台本でない
            continue
        name = fn[:-4]
        with open(os.path.join(folder, fn), encoding="utf-8") as f:
            story = parse_story(f.read())
        gp = os.path.join(folder, name + ".gold.json")
        gold = None
        if os.path.exists(gp):
            with open(gp, encoding="utf-8") as f:
                gold = json.load(f)
        out.append((name, story, gold))
    return out


ALT = ".alt.gold.json"


def load_alt(folder, name, bad=None):
    """別の読み（名.alt.gold.json）。無ければ None。JSON として読めなければ None で、bad に書く。"""
    ap = os.path.join(folder, name + ALT)
    if not os.path.exists(ap):
        return None
    try:
        with open(ap, encoding="utf-8") as f:
            return json.load(f)
    except ValueError as e:
        if bad is not None:
            bad.append(f"別の読みが JSON として読めない: {e}")
        return None


def cmd_check(a):
    n_bad, n = 0, 0
    for fn in sorted(os.listdir(a.folder)):
        if not fn.endswith(".txt") or fn.startswith("MANIFEST"):   # 指紋の一覧は、台本でない
            continue
        n += 1
        name = fn[:-4]
        try:
            with open(os.path.join(a.folder, fn), encoding="utf-8") as f:
                story = parse_story(f.read())
        except ValueError as e:
            print(f"× {name}: 台本: {e}")
            n_bad += 1
            continue
        gp = os.path.join(a.folder, name + ".gold.json")
        if not os.path.exists(gp):
            print(f"× {name}: {name}.gold.json が無い")
            n_bad += 1
            continue
        try:
            with open(gp, encoding="utf-8") as f:
                gold = json.load(f)
        except ValueError as e:
            print(f"× {name}: 読みが JSON として読めない: {e}")
            n_bad += 1
            continue
        bad = check_gold(story, gold)
        if len(story["日"]) < 2:
            bad.append("日が 1 つしか無い（/翌日 で 2 日以上にする）")
        if not questions(story):
            bad.append("問いが無い")
        alt = load_alt(a.folder, name, bad)
        if alt is not None:
            bad += ["別の読み: " + b for b in check_gold(story, alt)]
        if bad:
            n_bad += 1
            print(f"× {name}:")
            for b in bad:
                print("   -", b)
        else:
            print(f"○ {name}: 日 {len(story['日'])}、問い {len(questions(story))}、話者 {len(speakers(story))}" + ("、別の読み有り" if alt is not None else ""))
    print(f"物語 {n}、直す物 {n_bad}")
    return 1 if n_bad else 0


def cmd_spec(a):
    conds = {}
    for name, story, _ in load_dir(a.folder):
        conds[name] = to_days(story)
        conds[name + "＿対照"] = to_days(story, control=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"条件": conds}, f, ensure_ascii=False, indent=1)
    print(f"条件 {len(conds)}（物語 {len(conds) // 2} と、その対照）")
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("folder")
    c.set_defaults(fn=cmd_check)
    s = sub.add_parser("spec")
    s.add_argument("folder")
    s.add_argument("--out", required=True)
    s.set_defaults(fn=cmd_spec)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
