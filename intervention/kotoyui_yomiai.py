"""読み合い v0.1（責任者 12/12「一般常識的な LLM にことゆいを乗せて、小説などを一緒に読み合う」の最小の試し。開発用）。

役は 3 つ + ことゆい。LLM の役は、外から渡す関数 chat(役の指示, 入力の文) → 返事の文 で動く（道具の側で Ollama などにつなぐ。確かめでは台本どおりに答える偽物を渡す）。
  読み手   : 読んだ所に書かれている「誰・何が、どこに」を、短い文で言い直す。問いにも答える。
  聞き手   : 読んだ所から、場所の問いを 1 つ出す。問いにも答える。
  確かめ役 : ことゆいが聞き返した時だけ、ここまでの本文に書かれている事だけで答える。
  ことゆい : 小さな BOT の入口（核は差し替えられる）。2 体の答えを見る前に自分の答えを出し、2 体の答えを聞いてからもう 1 回、聞き返したら確かめ役の返事のあとにもう 1 回、答える。
1 区切り（本文の数行）の流れ:
  1. 読み手の言い直しを、行としてことゆいに渡す（「読み手の名「…」」の形）。
  2. 聞き手が場所の問いを 1 つ出す（出なければこの区切りは問い無し）。
  3. ことゆいが答える（前）。4. 読み手と聞き手が答え、その 2 行をことゆいに渡す。5. ことゆいが答える（後）。
  6. ことゆいが聞き返していたら、確かめ役の返事を渡し、ことゆいが答える（確かめの後）。
  per_day 区切りごとに日を進める（会話の状態は捨て、経験だけ持ち越す。核の決まりのまま）。
v0.2（315 節）: (1) 渡した行ごとに「場所の報告として拾えたか」と、拾えなければ最初に落ちた段（読み落としの追跡 v0.6 の follow の段の名）を記録する。
  新しい会話に 1 行だけ聞かせた時の通り方を見る（本番の状態・票・回答は変えない）。核が解析を持たない時は記録しない。
  (2) listener = "本文" / "言い直し"。"言い直し" なら、聞き手は本文を見ず、読み手が言い直した行だけを見て問いを作り、答える（2 役の見え方を分ける）。既定は "本文"（v0.1 と同じ）。
v0.2 の足し（316 節、研究担当 #762）: 読み手の別の指示 SYS_READ_EVENTS（出来事の順と、起きた・起きなかった・まだの事を保って言い直す）と、
  その返事を形で選ばずに渡す events（最大 MAX_EVENTS 行）。言い直しの比べの道具だけが使う（読み合いの流れは変えない）。
v0.3（331 節、研究担当 #798・#800）: replay = 前の実行の 区切りごと の記録。渡すと、区切りごとに 読み手の言い直し（生）・聞き手の問い（生）・
  読み手の答え（生）を記録から写し、LLM を呼ばない（行に 写し=True）。新しく呼ぶのは、聞き手の答えと（聞き返した時の）確かめ役だけ。
  状態は区切りごとに揃えない（連続実行）。332 節: 写しの時は、聞き手の見る物が空でも写した問いを使う（見る物は空のまま。補わない）。
  ことゆいの返事の記録に 根拠 を足した。「分からない」などの答えでない返事は、今までどおりことゆいに渡さない（票に成らない）。各行に 聞き手の答えの型（答えた / 分からない / その他）と、答えの文が聞き手の見た行に在るか を足す。
記録する物: 区切りごとの全部の発言と返事（生の出力）。集計 = ことゆいの返事の種類の数（前 / 後 / 確かめの後）、ことゆいの回答が 2 体の答えの文に含まれた数（ズレの粗い物差し）、経験。
本文とのズレは、この版では機械では測らない（本文と照らす採点は、記録を読む人の側）。LLM の答えに合う事を成功とは数えない。
ことゆいに渡す前の整え（決まり）: 返事を行に分け、行頭の記号・番号と、かぎ括弧・句点を落とす。言い直しは「は」と「に」か「へ」を含む行だけ、最大 MAX_FACTS 行。問いは「どこ」を含む最初の行。
手で置いた値: 役の指示の文、MAX_FACTS、区切りの行数、per_day、役の名。しきい値は無い。
"""
from __future__ import annotations

import re

import i49zzzzz_probe as P
import i49zzzzz_situation_front as F
import i49zzzzz_trace as TR
import kotoyui_bot as B

VERSION = "読み合い v0.3"
MAX_FACTS = 3
MAX_EVENTS = 5
READER, LISTENER, CHECKER = "ヨミ", "キキ", "タシカ"
NONE = "なし"
SYS_READ = ("あなたは小説を一緒に読む読み手です。渡された本文に、人や物が「どこにいる・どこにある」とはっきり書かれている事だけを、"
            "「AはBにいる。」「AはBにある。」の形の短い文で、1 行に 1 つ、最大 3 つ書いてください。本文に書かれていない事や推測は書かないでください。"
            "一つも無ければ「なし」とだけ書いてください。説明や前置きは要りません。")
SYS_READ_EVENTS = ("あなたは小説を一緒に読む読み手です。渡された本文を、出来事の順と、起きたこと・起きなかったこと・まだのことを保ったまま、"
                   "短い文で、1 行に 1 つ、最大 5 つに言い直してください。本文に書かれていない事や推測は書かないでください。説明や前置きは要りません。")
SYS_ASK = ("あなたは小説を一緒に読む聞き手です。渡された本文に出てくる人か物を 1 つ選び、その場所を尋ねる問いを 1 つだけ、"
           "「Aはどこ？」の形で書いてください。場所が本文から分かる物を選んでください。選べなければ「なし」とだけ書いてください。問いの文だけを書いてください。")
SYS_ANS = ("あなたは小説を一緒に読んでいます。渡された本文だけを手掛かりに、問いに「AはBにいる。」か「AはBにある。」の形の短い文 1 つで答えてください。"
           "本文から分からなければ「分からない」とだけ書いてください。説明は要りません。")
SYS_CHECK = ("あなたは本文を確かめる係です。渡された本文に書かれている事だけで、問いに「AはBにいる。」か「AはBにある。」の形の短い文 1 つで答えてください。"
             "推測はせず、書かれていなければ「書かれていない」とだけ書いてください。")
_HEAD = re.compile(r"^[\s\-\*・●\d\.\)）、]+")


def clean(text):
    """LLM の返事 → 整えた行の並び。"""
    out = []
    for ln in str(text).splitlines():
        ln = _HEAD.sub("", ln).strip().replace("「", "").replace("」", "").replace("『", "").replace("』", "")
        ln = ln.rstrip("。.．").strip()
        if ln:
            out.append(ln)
    return out


def facts(text):
    return [ln for ln in clean(text) if ln != NONE and "は" in ln and ("に" in ln or "へ" in ln)][:MAX_FACTS]


def events(text):
    """出来事を保つ言い直し（SYS_READ_EVENTS）の返事 → 渡す行（形で選ばない。最大 MAX_EVENTS 行）。"""
    return [ln for ln in clean(text) if ln != NONE][:MAX_EVENTS]


def question(text):
    for ln in clean(text):
        if "どこ" in ln:
            return ln.rstrip("?？").strip() + "？"
    return None


def answer(text):
    got = facts(text)
    return got[0] if got else None


def _brief(r):
    return dict(返事=r["返事"], 種類=r["種類"], 回答=r["回答"], 保留の理由=r["保留の理由"], 聞き返し=r["聞き返し"], 根拠=r.get("根拠"))


def _in(ans, r):
    """ことゆいの回答（場所）が、相手の答えの文に含まれるか。回答でなければ None。"""
    if r["種類"] != "回答" or not ans:
        return None
    return all(p in ans for p in str(r["回答"]).split("・"))


def pick(bot, line):
    """1 行を新しい会話に聞かせ、場所の報告として拾えたか。→ {拾えた, 落ちた段} か None（核が解析を持たない時）。"""
    parse = getattr(bot.core, "parse", None)
    if parse is None:
        return None
    with P.watch() as marks:
        F.hear(F.open_talk(version=F.VERSION9), line, parse)
    lost = TR.follow(marks, 1)["最初に落ちた段"]
    return dict(拾えた=lost is None, 落ちた段=lost)


def _kind(raw):
    if answer(raw):
        return "答えた"
    return "分からない" if any("分からない" in ln for ln in clean(raw)) else "その他"


def read_together(chunks, chat, bot=None, per_day=3, listener="本文", replay=None):
    """chunks = 本文の区切り（文の並び）の並び。chat(役の指示, 入力) → 返事。→ {区切りごと, 集計, 最後の状態}。
    replay = 前の実行の 区切りごと（v0.3）。"""
    bot = bot or B.Bot()
    live = chat
    rows, seen = [], []
    for i, chunk in enumerate(chunks, 1):
        if i > 1 and per_day and (i - 1) % per_day == 0:
            bot.next_day()
        body = "\n".join(chunk)
        seen.append(body)
        row = dict(区切り=i, 日=getattr(bot, "days", 1), 本文の行数=len(chunk))
        old = replay[i - 1] if replay else None
        if old is not None:
            row["写し"] = True
            copied = {SYS_READ: old["読み手の言い直し"]["生"], SYS_ASK: old["聞き手の問い"]["生"],
                      "答え": (old.get("読み手の答え") or {}).get("生")}

            def chat(system, user, _c=copied, _b=body):
                if system == SYS_ANS and user.startswith("本文:\n" + _b + "\n\n問い: ") and _c["答え"] is not None:
                    return _c["答え"]
                return _c[system] if system in (SYS_READ, SYS_ASK) else live(system, user)
        else:
            chat = live
        raw = chat(SYS_READ, body)
        row["読み手の言い直し"] = dict(生=raw, 渡した行=facts(raw))
        lines = [f"{READER}「{f}」" for f in row["読み手の言い直し"]["渡した行"]]
        row["読み手の言い直し"]["拾えたか"] = [pick(bot, ln) for ln in lines]
        for ln in lines:
            bot.say(ln)
        heard = body if listener == "本文" else "\n".join(row["読み手の言い直し"]["渡した行"])
        raw = chat(SYS_ASK, heard) if heard or old is not None else NONE   # 写しの時は見る物が空でも写した問いを使う（332 節）
        q = question(raw)
        row["聞き手の問い"] = dict(生=raw, 問い=q)
        if q:
            before = bot.ask(q)
            row["ことゆい_前"] = _brief(before)
            ask = "本文:\n" + body + "\n\n問い: " + q
            ra = chat(SYS_ANS, ask)
            la = chat(SYS_ANS, "本文:\n" + heard + "\n\n問い: " + q)
            row["読み手の答え"], row["聞き手の答え"] = dict(生=ra, 渡した行=answer(ra)), dict(生=la, 渡した行=answer(la))
            row["前の一致"] = dict(読み手=_in(answer(ra), before), 聞き手=_in(answer(la), before))
            row["聞き手の答えの型"] = dict(型=_kind(la), 見た行に在る=bool(answer(la)) and answer(la) in clean(heard))
            for who, a in ((READER, answer(ra)), (LISTENER, answer(la))):
                if a:
                    bot.say(f"{who}「{a}」")
            after = bot.ask(q)
            row["ことゆい_後"] = _brief(after)
            if after["聞き返し"] or before["聞き返し"]:
                rc = chat(SYS_CHECK, "本文:\n" + "\n".join(seen) + "\n\n問い: " + q)
                row["確かめ役の答え"] = dict(生=rc, 渡した行=answer(rc))
                if answer(rc):
                    bot.say(f"{CHECKER}「{answer(rc)}」")
                row["ことゆい_確かめの後"] = _brief(bot.ask(q))
        rows.append(row)
    return dict(版=[VERSION, B.VERSION], 聞き手が見る物=listener, 写し=bool(replay), 区切りごと=rows, 集計=tally(rows, bot), 最後の状態=bot.state())


def tally(rows, bot):
    asked = [r for r in rows if r["聞き手の問い"]["問い"]]

    def kinds(key):
        out = {}
        for r in asked:
            if key in r:
                out[r[key]["種類"]] = out.get(r[key]["種類"], 0) + 1
        return out
    exp = bot.experience()
    picks = [p for r in rows for p in r["読み手の言い直し"].get("拾えたか", []) if p is not None]
    lost = {}
    for p in picks:
        if not p["拾えた"]:
            lost[p["落ちた段"]] = lost.get(p["落ちた段"], 0) + 1
    return dict(区切り=len(rows), 問い=len(asked), 渡した言い直しの行=sum(len(r["読み手の言い直し"]["渡した行"]) for r in rows),
                拾えた行=sum(p["拾えた"] for p in picks), 拾えたかを見た行=len(picks), 落ちた段=lost,
                二体の答えが同じ文=sum(r["読み手の答え"]["生"] == r["聞き手の答え"]["生"] for r in asked),
                種類_前=kinds("ことゆい_前"), 種類_後=kinds("ことゆい_後"), 種類_確かめの後=kinds("ことゆい_確かめの後"),
                前に回答した問い=sum(r["ことゆい_前"]["種類"] == "回答" for r in asked),
                前の回答が読み手の答えに含まれた=sum(r["前の一致"]["読み手"] is True for r in asked),
                前の回答が聞き手の答えに含まれた=sum(r["前の一致"]["聞き手"] is True for r in asked),
                聞き返した問い=sum("確かめ役の答え" in r for r in asked),
                経験=[dict(出どころ=e["出どころ"], 結果=e["結果"]) for e in exp["経験"]] if isinstance(exp, dict) and "経験" in exp else exp)
