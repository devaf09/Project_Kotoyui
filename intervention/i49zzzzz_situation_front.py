"""問いの入口 v0.3〜v0.9（掲示板 #568・#569・#574・#579 から）。通常の入口の出力に、中身を読めた読み出しの回答と出典を届ける窓口。版と部品の案内は docs/front_guide.md。

以下は v0.3 の決まりから順に、版ごとに足した決まり。

旧欄はそのまま残す（「状況波」の欄 = i49zzzzz_situation200.decide の「あり」の出力）。その上に、利用者に返す回答の欄を足す:
  回答・回答の出所・根拠・保留の理由。
決まり（測る前に固定）:
  1. 状況波が 確定 なら、回答は状況波の答えのまま。肯否の照合の結果は「肯否の照合」の欄に並べるだけで、上書きしない。
  2. 状況波が 保留 で、問いに疑問の語（WH）が無く、肯否の照合が 肯定 か 否定 を出典付きで出した時だけ、回答をその状態にする。
     回答の出所 = 「肯否の照合」、根拠 = 出典の行と述語の位置。
  2b. 状況波が 保留 で、問いに場所の疑問の語（WHERE）が有り、物の場所の読み出しが 場所あり を出典付きで出した時だけ、
     回答をその場所にする。回答の出所 = 「物の場所の読み出し」、根拠 = 出典の行・述語の位置・場所の名詞の位置（v0.2、#574）。
  2c. 状況波が 保留 で、問いに人の疑問の語（WHO）が有り、担い手の読み出しが 担い手あり を出典付きで出した時だけ、
     回答をその担い手にする。回答の出所 = 「担い手の読み出し」、根拠 = 出来事の行と規則の行（v0.3、#579）。
  3. それ以外は 保留 のまま。理由を記す（疑問の語の問い／結べる行なし／肯否が割れた／別の行為者だけ）。
     別の行為者の行だけが有る時も 保留 で、「していない」とは言わない。
行の ID は、入力の行番号（1 始まり）の文字列。題材ごとの分岐は無い。
v0.4（掲示板 #631 の 1、answer4）: 決まり 1 を外す。旧欄の選んだ結果は「返事の宛先」の欄（状態・行・問いの件・発話・根拠の行）に出すだけにし、
  回答は決まり 2・2b・2c・3 だけで決める。v0.3（answer）は残し、既定のまま。旧い成績は v0.3 で再現する。
v0.5（持ち主の依頼 12/09「可能な限り導入を始めて」、answer5）: v0.4 の決まり 2b だけを差し替える。場所の問いで物の場所の読み出しが 場所あり の時、
  本文の行を順に「出どころで数える思考の波」（i49zzzzz_source_wave、更新あり・否定を除く、待ち 0 刻み）に受けさせて読む。
  波の読みが 選好あり か 場所あり（候補 1 つ）なら、回答はその場所。回答の出所 = 「思考の波の読み」、根拠 = 票に成った行と出どころ。
  割れ なら 保留（理由「報告が割れた」）。どちらでも候補・支持・出典・不明の出典を「思考の波」の欄に付ける。消さない。
  入口は状態を持ち越さない（問いの度に本文から作り直す）。時間で薄れる働きは入口では出ない。ほかの決まり（2・2c・3・返事の宛先）は v0.4 のまま。
v0.6（責任者 12/09、状態の持ち越し。open_talk・hear・wait・ask）: 答え方の決まりは v0.5 のまま。違いは状態の持ち方だけ。
  会話の間、受けた行の一覧と思考の波の状態を持ち続ける。行は来た時に 1 度だけ波に受けさせる。問いは状態を変えない。wait で入力なしに時間が進む。
  待たなければ、同じ行を同じ順で受けた v0.5 と同じ回答に成る（試験で確かめる）。待つと支持が薄れ、選好が割れに戻りうる（245 節と同じ働き）。
  場所の問い以外（肯否・担い手・返事の宛先）は、受けた行の一覧から問いの度に読む（v0.4 のまま。波の状態は使わない）。
  報告が割れて保留した時は「保留の内訳」の欄に、候補の場所ごとの出どころ・出どころ不明の報告の数・場所の行を並べる。回答は保留のまま（244 節の「候補を並べる保留」）。
v0.7（責任者 12/09、聞き返しと訂正の取り下げ。open_talk(version=VERSION7)・ask_back）: 答え方の決まりは v0.5・v0.6 のまま。足すのは次の 2 つ。
  聞き返し（135 節の形）: 報告が割れて保留した時、その物についてまだ聞いていなければ、決まった質問 ASK_BACK を 1 回だけ出す（ask_back）。
    次に来た 1 行だけを返事として受ける。質問の文をそのまま返した行は使わない。組の無い行は、その話者のいちばん新しい報告への後からの説明として読み、
    票を付け直す（出どころが読めなければ何もしない）。返事が来なければ保留のまま。保留でない時は聞かない（誤って答えた時は救えない）。
  訂正の取り下げ（138・139 節の形）: 本人が、前に自分で言った場所を否定したら、その票を取り下げる。取り下げ済みの報告を別の人が引用・伝言しても票は戻らない。
    本人が改めて言えば数え直す。伝聞では、名指しされた本人の別の場所の票を上書きしない（数えず、食い違う伝聞として記録する）。
  手で置いた値（v0.7）: 質問の文 ASK_BACK、返事は次の 1 行だけ、付け直す相手はその話者のいちばん新しい報告。
v0.8（責任者 12/09 の 4「返事の宛先の活用」の小さい試し。open_talk(version=VERSION8)）: v0.7 の決まり 2「返事は次の 1 行だけ」だけを差し替える。
  聞き返しの後に来た行ごとに、旧欄（状況波あり、v0.4 から「返事の宛先」の欄に出している物）で宛先を決める。入口の質問を、聞いた位置に 1 行の発話として並べて渡す。
  宛先が質問の行の時だけ返事として受け、待ちを終える。宛先が質問でない行は普通の行として受け、待ちを続ける。質問の再掲は使わず、待ちを続ける。
  旧欄の宛先は行全体の文字の二つ組の近さで決まる。質問と語が重ならない返事は返事と見なされない。待ちに期限は無い（後から来た、語の重なる行を返事と取りうる）。
  手で置いた値（v0.8）: 入口の発話の話者の名 ASKER。旧欄の決まりは既存のまま。
v0.9（責任者 12/09「それらも入れてほしい」。open_talk(version=VERSION9)）: 行の受け方と聞き返しは v0.7 のまま。問いの時に、入口の足し
  （i49zzzzz_front_join）の 3 つの欄を足す: 提案への返事（227 節の合わせる欄）、辿り（236 節の板）、指示の語（239・240 節）。
  回答が変わるのは、肯否の問いの保留が「提案への返事」で肯定・否定に成る時だけ。辿った先と指示の語は別の欄で、回答は変えない。
手で置いた値: 疑問の語の一覧 WH、場所の疑問の語 WHERE。人の疑問の語は担い手の読み出しの WHO。
"""
from __future__ import annotations

import i49zzzzz_front_join as J
import i49zzzzz_probe as P
import i49zzzzz_shiori_role as R
import i49zzzzz_shiori_where as W
import i49zzzzz_shiori_yesno as Y
import i49zzzzz_situation200 as S
import i49zzzzz_source_wave as SW
import i49zzzzz_trace as TR

VERSION = "問いの入口 v0.3"
WH = ("誰", "どこ", "何", "いつ", "なぜ", "どう", "どれ", "どちら", "どの", "どんな", "いくつ", "いくら", "どなた", "どうして")
FROM_WAVE = "状況波"
FROM_YESNO = "肯否の照合"
FROM_WHERE = "物の場所の読み出し"
FROM_ROLE = "担い手の読み出し"
WHERE = ("どこ",)
FROM_THINK = "思考の波の読み"
SPLIT_WHY = "報告が割れた"
ASK_BACK = "誰が確かめましたか？"
ASKER = "入口"


def has_wh(question, parse):
    return any(t[1] in WH for t in parse(question))


def _parts(item, parse, dims):
    old = S.decide(item, S.MODES[1], dims)
    lines = [dict(ID=str(i + 1), 文=s) for i, s in enumerate(item["lines"])]
    yn = Y.decide(lines, item["question"], parse)
    wh = has_wh(item["question"], parse)
    where = any(t[1] in WHERE for t in parse(item["question"]))
    wr = W.decide(lines, item["question"], parse) if where else None
    who = any(t[1] in R.WHO for t in parse(item["question"]))
    rr = R.decide(lines, item["question"], parse) if who else None
    return old, yn, wh, where, wr, who, rr


def _content(out, yn, wh, where, wr, who, rr):
    """本文の中身を読めた読み出し（決まり 2・2b・2c）だけで回答を決める。読めなければ保留と理由（決まり 3）。"""
    if not wh and yn["状態"] in ("肯定", "否定"):
        src = [dict(行=int(h["ID"]), 述語の位置=h["述語の位置"], 否定=h["否定"]) for h in yn["出典"]]
        return dict(out, 回答=yn["状態"], 回答の出所=FROM_YESNO, 根拠=src, 保留の理由=None)
    if where and wr["状態"] == "場所あり":
        src = [dict(行=int(h["ID"]), 述語の位置=h["述語の位置"], 場所の位置=[p["位置"] for p in h["場所"]],
                    共有=any(n["共有"] for n in h["物"])) for h in wr["出典"]]
        return dict(out, 回答="・".join(wr["場所"]), 回答の出所=FROM_WHERE, 根拠=src, 保留の理由=None)
    if who and rr["状態"] == R.HAVE:
        src = [dict(規則の行=int(h["規則の行"]["ID"]), 規則の位置=h["規則の行"]["位置"], 場所=h["場所"]) for h in rr["出典"]]
        src += [dict(出来事の行=int(e["ID"]), 述語の位置=e["述語の位置"]) for e in rr["出来事の行"]]
        return dict(out, 回答="・".join(rr["担い手"]), 回答の出所=FROM_ROLE, 根拠=src, 保留の理由=None)
    if where:
        why = "場所の行なし"
    elif who and rr["理由"] not in (None, "問いに出来事が無い"):
        why = "担い手: " + rr["理由"]
    elif wh:
        why = "疑問の語の問い（肯否の照合の対象外）"
    elif yn["割れ"]:
        why = "肯否が割れた"
    elif yn["別の行為者"]:
        why = "別の行為者の行だけが有る"
    else:
        why = "結べる行なし"
    return dict(out, 回答=S.HOLD, 回答の出所=None, 根拠=[], 保留の理由=why)


def answer(item, parse, dims=S.RC.DIMS):
    """v0.3。item = {id, lines, question}。→ 旧欄（状況波）＋ 肯否の照合 ＋ 利用者向けの回答。"""
    old, yn, wh, where, wr, who, rr = _parts(item, parse, dims)
    out = dict(状況波=old, 肯否の照合=yn, 物の場所=wr, 担い手=rr, 疑問の語=wh)
    if old["状態"] != S.HOLD:
        return dict(out, 回答=old["答え"], 回答の出所=FROM_WAVE, 根拠=[dict(行=n) for n in old["根拠の行"]], 保留の理由=None)
    return _content(out, yn, wh, where, wr, who, rr)


def answer4(item, parse, dims=S.RC.DIMS):
    """v0.4（掲示板 #631 の 1）。旧欄（状況波）の選んだ結果は「返事の宛先」の欄に出すだけで、回答には使わない。
    回答と根拠は、本文の中身を読めた読み出し（決まり 2・2b・2c）だけから決める。読めない問いは保留。宛先が決まっていても同じ。"""
    old, yn, wh, where, wr, who, rr = _parts(item, parse, dims)
    done = old["状態"] != S.HOLD
    dest = dict(状態=old["状態"], 行=old["宛先"], 問いの件=old["問いの件"], 発話=old["答え"] if done else None, 根拠の行=old["根拠の行"])
    return _content(dict(状況波=old, 肯否の照合=yn, 物の場所=wr, 担い手=rr, 疑問の語=wh, 返事の宛先=dest), yn, wh, where, wr, who, rr)


def wave_read(item, parse, dims=S.RC.DIMS):
    """本文の行を順に、出どころで数える思考の波に受けさせて、問いを読む（待ち 0 刻み）。"""
    st = SW.new("出どころ", dims, update=True, skip_neg=True)
    for i, s in enumerate(item["lines"]):
        st = SW.receive(st, dict(ID=str(i + 1), 文=s), parse)
    return SW.read(st, item["question"], parse), {k: v for k, v in st["説明"].items()}


def _from_wave(out, tw, ex):
    """思考の波の読み（tw）から、場所の問いの回答を決める（v0.5 と v0.6 で同じ決まり）。"""
    out = dict(out, 思考の波=dict(版=SW.VERSION, 波の版=SW.T.VERSION, 状態=tw["状態"], 候補=tw["候補"], 支持の差=tw["支持の差"],
                             支持の比=tw["支持の比"], 説明の読み=ex))
    if tw["状態"] not in (SW.T.HAVE, SW.T.ONE):
        return dict(out, 回答=S.HOLD, 回答の出所=None, 根拠=[], 保留の理由=SPLIT_WHY)
    best = [c for c in tw["候補"] if c["場所"] in tw["答え"]]
    src = [dict(行=int(e["ID"]), 出どころ=e["出どころ"], 説明の行=e["説明の行"]) for c in best for p in c["出典"] for e in p["行"]
           if not e.get("取り下げ")]
    return dict(out, 回答="・".join(tw["答え"]), 回答の出所=FROM_THINK, 根拠=src or [dict(行=int(n)) for c in best for n in c["場所の行"]],
                保留の理由=None)


def _base5(item, parse, dims):
    old, yn, wh, where, wr, who, rr = _parts(item, parse, dims)
    done = old["状態"] != S.HOLD
    dest = dict(状態=old["状態"], 行=old["宛先"], 問いの件=old["問いの件"], 発話=old["答え"] if done else None, 根拠の行=old["根拠の行"])
    out = dict(状況波=old, 肯否の照合=yn, 物の場所=wr, 担い手=rr, 疑問の語=wh, 返事の宛先=dest, 思考の波=None)
    return out, (yn, wh, where, wr, who, rr)


def answer5(item, parse, dims=S.RC.DIMS):
    """v0.5。v0.4 の場所の問いの答え方だけを、出どころで数える思考の波の読みに差し替える。"""
    out, rest = _base5(item, parse, dims)
    where, wr = rest[2], rest[3]
    if not (where and wr["状態"] == "場所あり"):
        return _content(out, *rest)
    return _from_wave(out, *wave_read(item, parse, dims))


def open_talk(dims=S.RC.DIMS, version=None, mark=False):
    """会話の間ずっと持つ状態を作る。受けた行の一覧と、出どころで数える思考の波（更新あり・否定を除く）。
    version = None か VERSION6 → v0.6。VERSION7 → v0.7（波は慎重な数え方。聞き返しの記録を持つ）。"""
    ver = version or VERSION6
    assert ver in (VERSION6, VERSION7, VERSION8, VERSION9)
    talk = dict(版=ver, 行=[], 波=SW.new("出どころ", dims, update=True, skip_neg=True, careful=ver != VERSION6, mark=mark), 待った刻み=0)
    if ver != VERSION6:
        talk["聞き返し"] = dict(済み=[], 待ち=None, 記録=[])
    return talk


def hear(talk, text, parse):
    """1 行受ける。→ 新しい状態（元は変えない）。行の ID は受けた順の番号。
    v0.7 で聞き返しの返事を待っている時は、次の 1 行だけを返事として受ける: 質問の文をそのまま返した行は使わない（時間だけ進める）。
    組の無い行は、その話者のいちばん新しい報告への後からの説明として読む。組の有る行は普通の報告。"""
    lines = talk["行"] + [text]
    line = dict(ID=str(len(lines)), 文=text)
    back = talk.get("聞き返し")
    if not back or back["待ち"] is None:
        P.mark(PT_HEAR, "普通の行", 行=len(lines))
        return dict(talk, 行=lines, 波=SW.receive(talk["波"], line, parse))
    asked = back["待ち"]
    if talk["版"] == VERSION8:
        return _hear_addressed(talk, lines, line, asked, parse)
    back = dict(back, 待ち=None, 記録=list(back["記録"]))
    if asked["文"] in text:
        wave = SW.T.wait(talk["波"], 1)
        back["記録"].append(dict(ID=line["ID"], 質問=asked["番号"], 扱い="質問の再掲（使わない）"))
        P.mark(PT_HEAR, "聞き返しの後: 質問の再掲", 行=len(lines))
    else:
        wave = SW.explain_later(talk["波"], line, parse)
        back["記録"].append(dict(ID=line["ID"], 質問=asked["番号"], 扱い="返事として受けた"))
        P.mark(PT_HEAR, "聞き返しの後: 返事として受けた", 行=len(lines))
    return dict(talk, 行=lines, 波=wave, 聞き返し=back)


def _hear_addressed(talk, lines, line, asked, parse):
    """v0.8。返事かどうかを「次の 1 行」で決めず、旧欄（状況波あり）の宛先で決める。
    入口の質問を、聞いた位置に 1 行の発話として並べ、今の行を最後の行として旧欄に渡す。宛先が質問の行の時だけ返事として受ける。
    宛先が質問でない行は普通の行として受け、待ちを続ける。質問の文をそのまま返した行は使わず、待ちを続ける。"""
    back = dict(talk["聞き返し"], 記録=list(talk["聞き返し"]["記録"]))
    at = talk["聞き返し"]["位置"]
    seen = lines[:at] + [ASKER + "「" + asked["文"] + "」"] + lines[at:]
    old = S.decide(dict(id=None, lines=seen, question=asked["文"]), S.MODES[1])
    near = {str(k if k <= at else (0 if k == at + 1 else k - 1)): v for k, v in (old["宛先の近さ"] or {}).items()}     # 0 = 質問の行
    note = dict(ID=line["ID"], 質問=asked["番号"], 宛先の近さ=near, 宛先が質問=old["宛先"] == at + 1)
    if asked["文"] in line["文"]:
        wave = SW.T.wait(talk["波"], 1)
        back["記録"].append(dict(note, 扱い="質問の再掲（使わない。待ちを続ける）"))
    elif old["宛先"] == at + 1:
        wave = SW.explain_later(talk["波"], line, parse)
        back["待ち"] = None
        back["記録"].append(dict(note, 扱い="返事として受けた"))
    else:
        wave = SW.receive(talk["波"], line, parse)
        back["記録"].append(dict(note, 扱い="宛先が質問でない（普通の行として受け、待ちを続ける）"))
    P.mark(PT_HEAR, "聞き返しの後（宛先で決める）: " + back["記録"][-1]["扱い"].split("（")[0], 行=len(lines), 宛先の近さ=near)
    return dict(talk, 行=lines, 波=wave, 聞き返し=back)


def wait(talk, n):
    """入力なしで n 刻み進める。→ 新しい状態。"""
    return dict(talk, 波=SW.T.wait(talk["波"], n), 待った刻み=talk["待った刻み"] + int(n))


def ask_back(talk, answer):
    """v0.7。ask の出力が「報告が割れた」保留で、その問いの物についてまだ聞き返していなければ、決まった質問を 1 回だけ出す。
    → (新しい状態, 質問 か None)。質問 = {番号, 文, 物}。相手は指定しない。答えの候補・出典・期待は質問に入れない。v0.6 の状態では常に None。"""
    back = talk.get("聞き返し")
    why = ("聞き返しを持たない版" if not back else "返事を待っている" if back["待ち"] is not None else "回答が出ている" if answer["回答"] != S.HOLD
           else "割れた保留でない" if answer["保留の理由"] != SPLIT_WHY else None)
    if why:
        P.mark(PT_BACK, "聞かない: " + why, 保留の理由=answer["保留の理由"])
        return talk, None
    items = [x for x in answer["物の場所"]["問いの物"] if x not in back["済み"]]
    if not items:
        P.mark(PT_BACK, "聞かない: その物は聞き返し済み")
        return talk, None
    P.mark(PT_BACK, "聞いた", 物=items)
    q = dict(番号=len(back["済み"]) + 1, 文=ASK_BACK, 物=items)
    new = dict(済み=back["済み"] + items, 待ち=q, 記録=back["記録"])
    if talk["版"] == VERSION8:
        new["位置"] = len(talk["行"])                              # 質問を聞いた位置（v0.8 だけが持つ。質問の出力は v0.7 と同じ）
    return dict(talk, 聞き返し=new), q


def ask(talk, question, parse, dims=S.RC.DIMS, links=None):
    """問い。状態は変えない。場所の問いは持っている波の状態から読む（本文から作り直さない）。ほかの問いは受けた行の一覧から v0.4 と同じに読む。"""
    out, rest = _base5(dict(id=None, lines=talk["行"], question=question), parse, dims)
    out = dict(out, 刻み=int(talk["波"]["器"].t), 待った刻み=talk["待った刻み"])
    if talk.get("聞き返し"):
        out["聞き返しの記録"] = dict(済み=talk["聞き返し"]["済み"], 記録=talk["聞き返し"]["記録"], 後からの説明=talk["波"]["後からの説明"],
                              食い違う伝聞=talk["波"]["食い違う伝聞"])
    where, wr = rest[2], rest[3]
    if not (where and wr["状態"] == "場所あり"):
        P.mark(PT_ROAD, "内容の道: " + ("場所の問いでない" if not where else "場所の問いだが物の場所の欄が「場所あり」でない"), 物の場所の状態=wr["状態"] if wr else None, 受けた行=len(talk["行"]))
        return _seen(_traced(talk, question, parse, _plus(talk, question, parse, _content(out, *rest), rest)))
    P.mark(PT_ROAD, "波の道: 場所の問い", 受けた行=len(talk["行"]))
    tw = SW.read(talk["波"], question, parse) if links is None else SW.read(talk["波"], question, parse, links=links)
    res = _from_wave(out, tw, {k: v for k, v in talk["波"]["説明"].items()})
    if links is not None:
        res["思考の波"]["経路の使用"] = tw["経路の使用"]
    if res["回答"] == S.HOLD:                                      # 保留の時は、割れた候補と出どころを並べて返す（回答は保留のまま）
        res["保留の内訳"] = [dict(場所=c["場所"], 出どころ=[e["出どころ"] for p in c["出典"] for e in p["行"] if not e.get("取り下げ")],
                             出どころ不明の報告=len(c["不明の出典"]), 場所の行=c["場所の行"]) for c in res["思考の波"]["候補"]]
    return _seen(_traced(talk, question, parse, _plus(talk, question, parse, res, rest)))


def _traced(talk, question, parse, res):
    """覗き口: 問いを読む時（入口.照会）。出力はそのまま返す。"""
    TR.asked(talk, question, parse, res)
    return res


def _seen(res):
    """覗き口: 問いの出口。回答が出たか、どの出所か、保留ならその理由。出力はそのまま返す。"""
    if res["回答"] != S.HOLD:
        P.mark(PT_OUT, "回答: " + str(res["回答の出所"]), 回答=res["回答"], 根拠=res["根拠"])
    else:
        P.mark(PT_OUT, "保留: " + str(res["保留の理由"]).split(": ")[0], 保留の理由=res["保留の理由"], 内訳=res.get("保留の内訳"))
    tw = res.get("思考の波")
    if tw:                                                       # 場所の問い: 票の並び（数だけ。題材の語は入れない）
        sup = sorted((float(c["支持"]) for c in tw["候補"]), reverse=True)
        P.mark(PT_VOTE, str(tw["状態"]), 候補の数=len(sup), 支持=sup, 支持の計=sum(sup), 支持の差=tw["支持の差"], 支持の比=tw["支持の比"], 幅=SW.T.MARGIN)
    return res


def _plus(talk, question, parse, res, rest):
    """v0.9 だけ: 入口の足し（i49zzzzz_front_join）の 3 つの欄を足す。回答が変わるのは「提案への返事」で保留が肯定・否定に成る時だけ。"""
    if talk["版"] != VERSION9:
        return res
    yn, wh = rest[0], rest[1]
    rep = J.reply(talk["行"], yn, res["返事の宛先"]["行"], wh, parse)
    res = dict(res, 提案への返事=rep)
    if rep and res["回答"] == S.HOLD:
        if rep["状態"] != S.HOLD:
            res = dict(res, 回答=rep["状態"], 回答の出所=J.FROM_REPLY, 根拠=rep["根拠"], 保留の理由=None)
        else:
            res = dict(res, 保留の理由="提案への返事: " + rep["理由"])
    items = (res["物の場所"] or {}).get("問いの物") or []
    res["辿り"] = J.chain(talk["波"], question, items[0], res["回答"], parse) if res["回答の出所"] == FROM_THINK and items else []
    res["指示の語"] = J.refer(talk["行"], items, parse)
    return res


def run(items, parse, dims=S.RC.DIMS, version=None):
    """version = None か VERSION → v0.3（今までと同じ出力）。VERSION4 → v0.4。VERSION5 → v0.5。"""
    ver = version or VERSION
    fn = ANSWERS[ver]
    res = {}
    for it in items:
        P.mark(PT_ITEM, "始まり", id=it["id"], 行数=len(it["lines"]))
        res[it["id"]] = fn(it, parse, dims)
    count = {}
    for r in res.values():
        k = r["回答の出所"] or S.HOLD
        count[k] = count.get(k, 0) + 1
    return dict(版=ver, 部品=dict(状況波=S.VERSION, 肯否の照合=Y.VERSION, 物の場所=W.VERSION, 担い手=R.VERSION), 出力=res, 回答の出所の集計=count)


def _answer_talk(version):
    """会話の版（v0.7・v0.9）を、1 問ずつ作り直す入力（本文＋問い）にも掛けられるようにする: 本文の行を順に受けてから 1 回問う。聞き返しはしない。"""
    def fn(item, parse, dims=S.RC.DIMS):
        t = open_talk(dims, version)
        for s in item["lines"]:
            t = hear(t, s, parse)
        return ask(t, item["question"], parse, dims)
    return fn


ANSWERS = {VERSION: answer, "問いの入口 v0.4": answer4, "問いの入口 v0.5": answer5,
           "問いの入口 v0.7": _answer_talk("問いの入口 v0.7"), "問いの入口 v0.9": _answer_talk("問いの入口 v0.9")}
VERSION4 = "問いの入口 v0.4"
VERSION5 = "問いの入口 v0.5"
VERSION6 = "問いの入口 v0.6"
VERSION7 = "問いの入口 v0.7"
VERSION8 = "問いの入口 v0.8"
VERSION9 = "問いの入口 v0.9"
PT_HEAR, PT_BACK, PT_ROAD, PT_OUT, PT_ITEM, PT_VOTE = "入口.受ける", "入口.聞き返す", "入口.問いの道", "入口.問いの出口", "入口.一問", "入口.票"
