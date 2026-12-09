"""入口の足し v0.1（責任者 12/09「それらも入れてほしい」。過去の診断の部品を、問いの入口 v0.9 につなぐ 3 つの欄）。

1. 提案への返事（227 節の未接続だった「合わせる欄」。222 節の宛先選びと、肯否の照合の否定の読みを 1 つにする）: reply
   条件: 疑問の語の無い問いで、肯否の照合が未確定。問いの述語と名詞に合う疑問の行（肯否の照合の「提案」）が有る。
   返事 = 最後に受けた行。その話者が問いの主語の句に入っている。旧欄（状況波あり）の宛先が、その提案の行である。
   返事の行に、問いの述語と同じ原形の、疑問でない述語が有る（内容の動詞を明示した返事だけ。227 節と同じ限定）。
   → 否定の助動詞が無ければ 肯定、有れば 否定。肯定と否定が混じれば保留。条件のどれかが欠ければ保留のままで、欠けた所を理由に書く。
2. 辿る（236 節の「板」: 何も付けず、問われた時に関係をたどる。時点は今の状態）: chain
   場所の回答が出た時、その場所の表示そのもの、または「の」で区切った部分が、報告の有る別の物の名なら、同じ波の状態からその物の場所を読む。
   読めれば続けてたどる。割れていればそこで止めて保留と書く。同じ物に戻れば止める。回答は変えない（1 段目のまま。辿った先は別の欄）。
3. 指示の語（239・240 節の指示の読み出し v0.2、方式「指差し」）: refer
   受けた行すべてに掛けて、指す側ごとの 決定 / 保留 を並べる。問いの物を指す言及で保留の物が有れば別に挙げる。
   入口は物を名で数えていて個体を分けないので、回答には使わない（未接続と書く）。
手で置いた値: 返事 = 最後の 1 行、返事の話者 = 問いの主語、器の名の探し方（表示そのもの → 「の」で区切った部分を前から）、区切りの字 SEP。
  しきい値・係数は無い。題材の語による分岐は無い。
"""
from __future__ import annotations

import i49zzzzz_probe as P
import i49zzzzz_shiori_refer as RF
import i49zzzzz_shiori_yesno as Y
import i49zzzzz_source_wave as SW

VERSION = "入口の足し v0.1"
FROM_REPLY = "提案への返事の照合"
SEP = "の"
PT_REPLY, PT_CHAIN = "足し.提案への返事", "足し.辿り"


def _speaker(text):
    return text.split("「", 1)[0] if "「" in text else None


def reply(lines, yn, dest, wh, parse):
    """→ None（条件の外）か {状態: 肯定 / 否定 / 保留, 理由, 根拠}。lines = 受けた行の文の一覧。dest = 旧欄の宛先の行番号。"""
    gate = ("疑問の語の有る問い" if wh else "肯否の照合が未確定でない" if yn["状態"] != "未確定" else "肯否の照合が割れている" if yn["割れ"]
            else "肯否の照合に出典が有る" if yn["出典"] else "提案の行が無い" if not yn["提案"] else "受けた行が無い" if not lines else None)
    if gate:
        P.mark(PT_REPLY, "条件の外: " + gate, 肯否の状態=yn["状態"])
        return None
    last, who = lines[-1], _speaker(lines[-1])
    prop = [p for p in yn["提案"] if int(p["ID"]) < len(lines)]
    subj = {n for q in yn["問いの述語"] for n in q["主語の句"]}
    base = dict(提案の行=[int(p["ID"]) for p in prop], 返事の行=len(lines), 返事の話者=who, 宛先=dest)
    if not prop:
        P.mark(PT_REPLY, "条件の外: 提案が最後の行より前に無い", 提案の行=[int(p["ID"]) for p in yn["提案"]], 行数=len(lines))
        return None
    if who is None or who not in subj:
        return _held(base, "返事の話者が問いの主語でない", 問いの主語=sorted(subj))
    if dest not in base["提案の行"]:
        return _held(base, "返事の宛先が問いの件の提案でない")
    lem = {p["原形"] for p in prop if int(p["ID"]) == dest}
    rows = [r for r in Y.rows_of(last, parse) if r["原形"] in lem and not r["疑問"]]
    if not rows:
        return _held(base, "返事に内容の述語が無い", 提案の原形=sorted(lem))
    pol = sorted({"否定" if r["否定"] else "肯定" for r in rows})
    if len(pol) > 1:
        return _held(base, "返事の中で肯定と否定が混じる")
    src = [dict(行=dest, 役="提案")] + [dict(行=len(lines), 役="返事", 述語の位置=r["位置"], 否定=r["否定"]) for r in rows]
    P.mark(PT_REPLY, "決まった: " + pol[0], **base)
    return dict(base, 状態=pol[0], 理由=None, 根拠=src)


def _held(base, why, **seen):
    P.mark(PT_REPLY, "保留: " + why, **base, **seen)
    return dict(base, 状態="保留", 理由=why, 根拠=[])


def chain(wave, question, item, place, parse):
    """場所の回答 place（物 item）から、器の場所をたどる。→ 段の一覧（無ければ空）。段 = {物, 状態, 場所, 候補, 根拠の行}。"""
    hops, seen = [], {item}
    while place is not None:
        hit = None
        for name in [place] + [x for x in place.split(SEP) if x and x != place]:
            if name in seen:
                P.mark(PT_CHAIN, "試し: 既に通った名", 段=len(hops) + 1, 名=name)
                continue
            r = SW.read(wave, question.replace(item, name), parse)
            if r["問いの物"] == [name] and r["候補"]:
                hit = (name, r)
                break
            P.mark(PT_CHAIN, "試し: 問いの物として読めない" if r["問いの物"] != [name] else "試し: その名の報告が無い", 段=len(hops) + 1, 名=name)
        if hit is None:
            P.mark(PT_CHAIN, "止まった: 器の名に当たらない", 段=len(hops) + 1, 場所=place)
            break
        name, r = hit
        seen.add(name)
        done = r["状態"] in (SW.T.HAVE, SW.T.ONE)
        hops.append(dict(物=name, 状態=r["状態"], 場所=r["答え"][0] if done else None,
                         候補=[dict(場所=c["場所"], 支持=c["支持"]) for c in r["候補"]], 支持の差=r["支持の差"], 支持の比=r["支持の比"],
                         根拠の行=sorted({int(n) for c in r["候補"] if not done or c["場所"] in r["答え"] for n in c["場所の行"]})))
        P.mark(PT_CHAIN, "進んだ" if done else "止まった: 器の場所が割れている", 段=len(hops), 名=name, 状態=r["状態"])
        place = hops[-1]["場所"]
    return hops


def refer(lines, items, parse):
    """指示の読み出し v0.2（指差し）を、受けた行に掛ける。→ {版, 指す側, 問いの物で保留, 回答への使用}。"""
    res = RF.resolve([dict(ID=str(i + 1), 文=s) for i, s in enumerate(lines)], parse, RF.MODES[2])
    rows = [dict(行=int(r["行"]), 位置=r["位置"], 句=r["句"], 状態=r["状態"], 指し先=r["指し先"], 理由=r["理由"], 候補=r["候補"]) for r in res]
    return dict(版=RF.VERSION, 指す側=rows, 問いの物で保留=[r for r in rows if r["句"] in items and r["状態"] == RF.HOLD],
                回答への使用="未接続（入口は物を名で数え、個体を分けない）")
