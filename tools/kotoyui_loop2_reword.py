"""物語の台本の行を、別の系統の書き手（手元で動く言語モデル）に言い直させる（完成の道 13。docs/completion_track.md）。

  python tools/kotoyui_loop2_reword.py <束のフォルダ> --model <GGUF> --out <出力のフォルダ> [--nothink] [--only s01,s02]

何をするか:
- 台本（物語.txt）の会話の行と、聞き返しへの返事の行を、1 行ずつ、モデルに言い直させる。問い、日の区切り、覚え書きは写すだけ。
- 人の読み（物語.gold.json、物語.alt.gold.json）は、そのまま写す。言い直しで読みが変わっていないかは、この道具では決めない（別の読み手に頼む）。
- 形と名の確かめ（機械で決まる物だけ）: 話者が同じ、1 行の「話者「発話」」の形、元の行に在る名（問いの物の名、人の読みの場所の名とその区切り、話者の名）が残っている、
  元の行に無い英字や括弧が入っていない。外れたら、残す名を書き足して 1 回だけ書き直させ、それでも外れたら、元の行をそのまま使う（数える）。
- 乱数は使わない（温度 0）。同じモデルと同じ入力なら、同じ出力に成る。
- 記録（reword_log.json）: 行ごとの元の行、言い直した行、何回目か、外れた訳。束ごとの数。モデルのファイルの sha256。

モデルは、llama-cpp-python で動く GGUF（この道具は、会話の型を GGUF に入っている物から読む）。ことゆいの中身には、このモデルを使わない。
試験の材料を別の書き手の言い回しにする為だけに使う。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kotoyui_story as ST  # noqa: E402

VERSION = "言い直しの道具 v0.1"
SYSTEM = "あなたは、日本語の会話文を書く人です。"
HEAD = """次の会話の台本の中の 1 行を、同じ意味のまま、別の言い回しで言い直してください。

決まり:
- 意味は変えない。足さない、減らさない。台本のほかの行から分かる事を、この行に足さない。
- 話す人がその事をどう知ったか（自分でした、自分で見た、人から聞いた、覚えが怪しい、思い違いだった）は、元の行のまま。元の行に無い「〜って」「〜らしい」「〜そうだ」「〜と思う」を足さない。元の行に在れば残す。
- 時（今、さっき、昨日、先週 など）は、元の行のまま。
- 物の名前と場所の名前は、元の行に在る語を、一字も変えずにそのまま使う。
- 変えて良いのは、語順、助詞、文末、動詞の言い方。話し言葉として自然な文にする。元の行と同じ文にはしない。
- 答えは 1 行だけ。言い直した行を、元と同じ「話者「発話」」の形で書く。説明は書かない。

台本:
"""
ASK = "\n\n言い直す行:\n"
AGAIN = "\n\n注意: 話者は「{who}」のまま。次の語は、一字も変えずに入れてください: {names}"
UTTER = re.compile(r"^([＞>]?)\s*([^「」\s][^「」]*)「(.*)」$")
WHERE = re.compile(r"^(.+?)は、?どこに(?:あ|在)りますか[。？?]?$")


def names_of(story_text, golds):
    """残す名: 問いの物の名、人の読みの場所の名と「の」での区切り（2 字以上）、話者の名。→ 長い順の一覧。"""
    names = set()
    for raw in story_text.splitlines():
        s = raw.strip()
        if s[:1] in ST.Q_MARK:
            m = WHERE.match(s[1:].strip())
            if m:
                names.add(m.group(1).strip())
                names.update(x for x in m.group(1).strip().split("の") if len(x) >= 2)
        m = UTTER.match(s)
        if m:
            names.add(m.group(2))
    for g in golds:
        for key in ("問い", "対照の問い"):
            for q in (g or {}).get(key) or []:
                for p in list((q.get("報告") or {}).keys()) + ([q["場所"]] if q.get("場所") else []):
                    names.add(p)
                    names.update(x for x in p.split("の") if len(x) >= 2)
    return sorted((n for n in names if n), key=lambda x: (-len(x), x))


def check(who, old, new_line, names):
    """言い直した 1 行を確かめる。→ (発話 か None, 外れた訳の一覧, 残っていない名の一覧)。"""
    m = UTTER.match(new_line.strip())
    if not m or m.group(1):
        return None, ["形が違う"], []
    if m.group(2) != who:
        return None, ["話者が違う"], []
    new = m.group(3).strip()
    bad, lost = [], [n for n in names if n in old and n not in new]
    if not new:
        bad.append("空")
    if lost:
        bad.append("名が残っていない")
    if re.search(r"[A-Za-zＡ-Ｚａ-ｚ]", new) and not re.search(r"[A-Za-zＡ-Ｚａ-ｚ]", old):
        bad.append("英字が入った")
    if re.search(r"[（(]", new) and not re.search(r"[（(]", old):
        bad.append("括弧が入った")
    if len(new) > 3 * len(old) + 10:
        bad.append("長すぎる")
    return (None if bad else new), bad, lost


def first_line(text):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    for s in text.splitlines():
        if s.strip():
            return s.strip()
    return ""


def reword_story(text, golds, say, nothink=False):
    """台本 1 本を言い直す。say(会話の並び) → モデルの答えの文字列。→ (新しい台本, 行ごとの記録)。"""
    names = names_of(text, golds)
    shown = "\n".join(re.sub(r"^[＞>]\s*", "", s.strip()) for s in text.splitlines() if s.strip() and not s.strip().startswith("#"))
    tail = " /no_think" if nothink else ""
    out, log = [], []
    for raw in text.splitlines():
        m = UTTER.match(raw.strip())
        if not m:
            out.append(raw)
            continue
        mark, who, old = m.group(1), m.group(2), m.group(3)
        ask = HEAD + shown + ASK + f"{who}「{old}」"
        rec = dict(話者=who, 元=old, 返事の行=bool(mark), 試み=[])
        new = None
        for k in (1, 2):
            extra = "" if k == 1 else AGAIN.format(who=who, names="、".join(n for n in names if n in old) or "（無し）")
            ans = first_line(say([dict(role="system", content=SYSTEM), dict(role="user", content=ask + extra + tail)]))
            new, bad, lost = check(who, old, ans, names)
            rec["試み"].append(dict(答え=ans, 外れ=bad, 残っていない名=lost))
            if new is not None:
                break
        rec["結果"] = "元のまま（確かめに 2 回外れた）" if new is None else ("元と同じ文" if new == old else "言い直した")
        rec["新"] = old if new is None else new
        log.append(rec)
        out.append(f"{mark}{who}「{rec['新']}」")
    return "\n".join(out) + "\n", log


def sha256_of(path, block=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(block), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--model", required=True, help="GGUF のファイル")
    ap.add_argument("--out", required=True)
    ap.add_argument("--nothink", action="store_true", help="Qwen3 系: 考える欄を止める（/no_think を足す）")
    ap.add_argument("--only", help="この物語だけ（s01,s02 の形）")
    ap.add_argument("--threads", type=int, default=os.cpu_count() or 1)
    a = ap.parse_args()
    from llama_cpp import Llama   # ここでだけ要る（ことゆいの中身には使わない）
    llm = Llama(a.model, n_ctx=4096, n_threads=a.threads, n_batch=512, verbose=False, seed=0)

    def say(messages):
        r = llm.create_chat_completion(messages, max_tokens=200, temperature=0.0)
        return r["choices"][0]["message"]["content"] or ""

    os.makedirs(a.out, exist_ok=True)
    only = set(a.only.split(",")) if a.only else None
    stories, t0 = {}, time.time()
    for fn in sorted(os.listdir(a.folder)):
        name = fn[:-4]
        if not fn.endswith(".txt") or fn.startswith("MANIFEST") or (only and name not in only):
            continue
        with open(os.path.join(a.folder, fn), encoding="utf-8") as f:
            text = f.read()
        golds = []
        for ext in (".gold.json", ST.ALT):
            gp = os.path.join(a.folder, name + ext)
            if os.path.exists(gp):
                with open(gp, encoding="utf-8") as f:
                    golds.append(json.load(f))
                shutil.copyfile(gp, os.path.join(a.out, name + ext))
        new_text, log = reword_story(text, golds, say, a.nothink)
        ST.parse_story(new_text)   # 形が壊れていれば、ここで止まる
        with open(os.path.join(a.out, fn), "w", encoding="utf-8") as f:
            f.write(new_text)
        stories[name] = log
        print(f"{name}: 行 {len(log)}、言い直した {sum(r['結果'] == '言い直した' for r in log)}、{time.time() - t0:.0f} 秒", flush=True)
    rows = [r for log in stories.values() for r in log]
    total = dict(物語=len(stories), 行=len(rows), 言い直した=sum(r["結果"] == "言い直した" for r in rows),
                 元と同じ文=sum(r["結果"] == "元と同じ文" for r in rows), 元のまま=sum(r["結果"].startswith("元のまま") for r in rows),
                 書き直しを頼んだ行=sum(len(r["試み"]) > 1 for r in rows))
    with open(os.path.join(a.out, "reword_log.json"), "w", encoding="utf-8") as f:
        json.dump(dict(版=VERSION, モデル=os.path.basename(a.model), モデルの指紋=sha256_of(a.model), 元の束=os.path.abspath(a.folder),
                       頼み方の指紋=hashlib.sha256((SYSTEM + HEAD + ASK + AGAIN).encode("utf-8")).hexdigest(), 考える欄を止めた=a.nothink,
                       計=total, 物語=stories), f, ensure_ascii=False, indent=1)
    print(json.dumps(total, ensure_ascii=False))


if __name__ == "__main__":
    main()
