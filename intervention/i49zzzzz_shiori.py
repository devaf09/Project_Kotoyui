"""試験環境「栞」の会話段（研究担当の仕様案 v0.1 = 掲示板 #413、ClaudeCode の提案 = #415）: 既存の読み方を、同じ会話・同じ候補に当てて、用件と宛先を発話番号ごとに別の欄で観測する計測器。

これは計測器で、ことゆいの本体・重み・しきい値・選び方は変えない。呼ぶのは既存の部品だけ:
  用件（候補 = 問いと日誌）: 日誌照合（117・118 節の `i49zzzzz_demo_log.read`、物と動作と組の和）、波・日誌ごと / 波・重ねた記憶（178 節 `wave_answer`）、
                          `attach2` の 3 方式（135 節: 問いの波だけ・文字の二つ組だけ・固有の手掛かりだけ）。
  宛先（候補 = 過去の記録の文）: `attach2` の 3 方式（191 節の形。記録には問いが無いので (文, 文) で渡す）。日誌照合と波は宛先を選ぶ入口を持たないので出さない。
  聞き返し（135 節の入口の決まり）: 宛先で固有の手掛かりが未確認の時だけ 1 回。返答は資料に書いてある文（試験側が用意）で、返答の文だけを同じ候補へ当て直す。
各発話は独立に読む（順番・話者は使わない）。記憶は書き換えない。正解札は入力に入れない（入っていたら止まる）。採点は `score`（札を読むのはここだけ）。
乱数なし。結果の行には名前が入るので、リポジトリには採点の数だけを出す。
"""
from __future__ import annotations

import hashlib
import json

import i49zzzzz_attach as A
import i49zzzzz_demo_log as D
import i49zzzzz_p0b34 as B
import i49zzzzz_task_reference as R

VERSION = "栞・会話段 v0.2"
KIND = "物と動作と組の和"
HOLD = "保留"
SKIP = "未測定"
NONE = "該当なし"
SCORE_VERSION = "採点 v0.3"
DIARY = "日誌照合"
TASK_METHODS = (DIARY,) + B.WAVES + A.METHODS2
REC_METHODS = A.METHODS2
CUE = A.METHODS2[2]
ALLOWED = dict(会話={"ID", "用件", "記録", "発話"}, 用件={"名", "問い", "日誌"}, 記録={"名", "文"}, 発話={"番号", "話者", "文", "返答"}, 返答={"番号", "文"})
BASELINES = ("いつも保留", "いつも候補1")


def check_input(item):
    """正解札などの余分な欄が入力に無い事を確かめる（有れば止まる）。"""
    def only(d, kind):
        extra = set(d) - ALLOWED[kind]
        assert not extra, f"入力に許していない欄が有る（{kind}）: {sorted(extra)}"
    only(item, "会話")
    for t in item["用件"]:
        only(t, "用件")
    for r in item.get("記録", []):
        only(r, "記録")
    nums = []
    for u in item["発話"]:
        only(u, "発話")
        nums.append(u["番号"])
        for a in u.get("返答", []):
            only(a, "返答")
            nums.append(a["番号"])
    assert len(nums) == len(set(nums)), "発話・返答の番号が重なっている"


def fingerprint(item):
    """資料 1 本の指紋（欄の順に依らない）。同じ ID でも資料の版が違えば別の物として扱う為。"""
    return hashlib.sha256(json.dumps(item, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def is_done(item, results):
    """結果の中に、この資料（ID・指紋・計測器の版）の行が有るか。同じ ID で指紋か版の違う行が有れば止まる（出力先を分ける事）。"""
    for r in results:
        if r["ID"] != item["ID"]:
            continue
        assert r.get("資料の指紋") == fingerprint(item) and r.get("版") == VERSION, \
            f"同じ ID で、資料の版か計測器の版が違う結果が有る（出力先を分ける）: {item['ID']}"
        return True
    return False


def _pick(got):
    return HOLD if got is None else got


def _attach(cands, text):
    out = {}
    for m in A.METHODS2:
        got, why = A.attach2(dict(記録=cands, 照会=text), m)
        out[m] = dict(選んだ=_pick(got), 点=[len(why[c]) if isinstance(why[c], (list, set)) else why[c] for c in cands])
    return out


def read_task(item, text, parse=None, mem=None):
    """用件の欄。→ {方式: dict(選んだ, 点)}。parse = 文 → 語の並び（無ければ日誌照合は未測定）。波は候補 2 つの時だけ。"""
    names = [t["名"] for t in item["用件"]]
    out = {}
    if parse is None or mem is None:
        out[DIARY] = dict(選んだ=SKIP, 点=None)
    elif len(names) != 2:
        out[DIARY] = dict(選んだ=SKIP, 点=None)
    else:
        toks = parse(text)
        t, _, _ = D.read(dict(候補=names, 発話=[("", text, toks)]), mem, KIND)
        rk = D.keys(toks)
        out[DIARY] = dict(選んだ=HOLD if t == R.UNDECIDABLE else t, 点=[D.points(rk, mem, c, KIND) for c in names])
    if len(names) == 2:
        tw = B.task_waves([dict(作業=t["名"], 本文=t["日誌"]) for t in item["用件"]])
        for how in B.WAVES:
            a, sc = B.wave_answer(text, names, tw, how)
            out[how] = dict(選んだ=a, 点=[round(sc[c], 4) for c in names])
    else:
        for how in B.WAVES:
            out[how] = dict(選んだ=SKIP, 点=None)
    out.update(_attach({t["名"]: (t["問い"], t["日誌"]) for t in item["用件"]}, text))
    return out


def read_record(item, text):
    """宛先の欄。→ {方式: dict(選んだ, 点)}。記録の候補が無ければ空。"""
    if not item.get("記録"):
        return {}
    return _attach({r["名"]: (r["文"], r["文"]) for r in item["記録"]}, text)


def journal_memory(item, parse):
    """用件ごとの日誌の文から、日誌照合の記憶を作る。parse_sents = 文 → [語の並び（文ごと）]。"""
    return D.memory([dict(作業=t["名"], 語の並びたち=parse(t["日誌"], sents=True)) for t in item["用件"]])


def run_item(item, parse=None):
    """会話 1 本。→ dict(ID, 版, 行=[dict(番号, 用件, 宛先, 聞き返し)])。"""
    check_input(item)
    mem = journal_memory(item, parse) if parse is not None and len(item["用件"]) == 2 else None
    rows = []
    for u in item["発話"]:
        task = read_task(item, u["文"], parse, mem)
        rec = read_record(item, u["文"])
        ask = None
        if rec:
            asked = rec[CUE]["選んだ"] == HOLD
            ask = dict(聞き返した=asked, 発生元="既存の入口の決まり（固有の手掛かりが未確認）", 返答=[])
            if asked:
                for a in u.get("返答", []):
                    ask["返答"].append(dict(番号=a["番号"], 宛先=read_record(item, a["文"]), 用件の再推定=read_task(item, a["文"], parse, mem)))
        rows.append(dict(番号=u["番号"], 用件=task, 宛先=rec, 聞き返し=ask))
    return dict(ID=item["ID"], 版=VERSION, 資料の指紋=fingerprint(item), 行=rows)


def dedup(results):
    """同じ ID の結果を 1 つにする（中身が違えば止まる）。→ (ID の順の結果, 重なりの数)。"""
    seen, out, dup = {}, [], 0
    for r in results:
        if r["ID"] in seen:
            assert seen[r["ID"]] == r, f"同じ ID で中身の違う結果が有る: {r['ID']}"
            dup += 1
            continue
        seen[r["ID"]] = r
        out.append(r)
    return out, dup


def _grade(ans, want, first):
    """→ (分母の名, 欄の名)。want = 名前 か 保留（根拠不足で特定不能）か 該当なし（候補に該当なし、掲示板 #424 (c)）。
    該当なしで保留したのは「結ばなかった」と数え、新規案件を識別した成功にはしない。札に該当なしが無ければ v0.2 と同じ数になる。"""
    if ans == SKIP:
        return None
    if want == NONE:
        return NONE, ("結ばなかった" if ans == HOLD else "誤確定")
    if want == HOLD:
        return "決められない", ("保留" if ans == HOLD else "誤確定")
    if ans == HOLD:
        return "決められる", "保留"
    return "決められる", ("正答" if ans == want else "別の候補")


def _empty():
    return {"決められる": dict(正答=0, 別の候補=0, 保留=0), "決められない": dict(保留=0, 誤確定=0)}


def _add(table, method, g):
    if g is None:
        return
    t = table.setdefault(method, _empty())
    _bump(t, g)


def _bump(t, g):
    if g[0] == NONE:
        t.setdefault(NONE, dict(結ばなかった=0, 誤確定=0))
    t[g[0]][g[1]] += 1


def score(results, keys, items):
    """採点（札を読むのはここだけ）。keys = {会話 ID: {番号: dict(用件, 宛先)}}（返答の札は返答の番号で、宛先だけ）。items = {会話 ID: 入力}（候補の並びの為）。
    → dict(会話の数, 重なり, 用件, 宛先, 聞き返し)。札の無い発話・欄は数えない。"""
    results, dup = dedup(results)
    for r in results:
        assert r["ID"] in items, f"結果に有って資料に無い会話: {r['ID']}"
        assert r.get("資料の指紋") == fingerprint(items[r["ID"]]), f"結果と資料の版が合わない: {r['ID']}"
    out = dict(会話の数=len(results), 重なって捨てた数=dup, 用件={}, 宛先={},
               聞き返し=dict(必要だった件=0, 聞いた件=0, 聞かずに確定した件=0, 返答の後={"決められる": dict(正答=0, 別の候補=0, 保留=0), "決められない": dict(保留=0, 誤確定=0)},
                          必要でないのに聞いた件=0))
    for r in results:
        key = keys.get(r["ID"], {})
        item = items[r["ID"]]
        first = dict(用件=item["用件"][0]["名"], 宛先=item["記録"][0]["名"] if item.get("記録") else None)
        for row in r["行"]:
            k = key.get(row["番号"])
            if k is None:
                continue
            for col in ("用件", "宛先"):
                want = k.get(col)
                if want is None or not row[col]:
                    continue
                for m, v in row[col].items():
                    _add(out[col], m, _grade(v["選んだ"], want, first[col]))
                _add(out[col], BASELINES[0], _grade(HOLD, want, first[col]))
                _add(out[col], BASELINES[1], _grade(first[col], want, first[col]))
            want = k.get("宛先")
            ask = row["聞き返し"]
            if want is None or ask is None:
                continue
            a = out["聞き返し"]
            if want == NONE:
                for name in ("該当なしの件", "該当なしで聞いた件"):
                    a.setdefault(name, 0)
                a["該当なしの件"] += 1
                a["該当なしで聞いた件"] += int(bool(ask["聞き返した"]))
            elif want == HOLD:
                a["必要だった件"] += 1
                a["聞いた件" if ask["聞き返した"] else "聞かずに確定した件"] += 1
            elif ask["聞き返した"]:
                a["必要でないのに聞いた件"] += 1
            for rep in ask["返答"]:
                kk = key.get(rep["番号"], {}).get("宛先")
                if kk is None:
                    continue
                g = _grade(rep["宛先"][CUE]["選んだ"], kk, first["宛先"])
                if g is not None:
                    _bump(a["返答の後"], g)
    return out


def tail_group(item):
    """記録の文型の機械的な指標（#424 (a)、人の「同形／異形」とは別）: 記録の文が 2 つ以上で、末尾 2 文字が全部同じなら「末尾一致」、違えば「末尾不一致」、記録が 1 つ以下なら None。"""
    recs = [r["文"].rstrip() for r in item.get("記録", [])]
    if len(recs) < 2:
        return None
    return "末尾一致" if len({t[-2:] for t in recs}) == 1 else "末尾不一致"


def score_split(results, keys, items, groups=None):
    """全体と、群ごとの採点。groups = {会話 ID: 人の付けた群の名}（無ければ人の群は出さない）。機械の末尾の群は常に出す。"""
    results, _ = dedup(results)
    out = dict(採点の版=SCORE_VERSION, 全体=score(results, keys, items), 機械の末尾={})
    def part(pick):
        ids = {}
        for r in results:
            name = pick(r["ID"])
            if name is not None:
                ids.setdefault(name, []).append(r)
        return {name: score(rs, keys, items) for name, rs in sorted(ids.items())}
    out["機械の末尾"] = part(lambda i: tail_group(items[i]))
    if groups is not None:
        out["人の判定"] = part(lambda i: groups.get(i))
    return out


REPLY_REF_VERSION = "栞・返答の参考条件 v0.1"
REPLY_METHODS = (DIARY,) + REC_METHODS
REPLY_BASELINES = ("いつも保留", "いつも候補1")


def record_memory(item, parse):
    """日誌照合を宛先に当てる時の対応（掲示板 #434）: 記録 1 本の文を、その記録の名を候補とする日誌 1 本として記憶を作る。"""
    return D.memory([dict(作業=r["名"], 語の並びたち=parse(r["文"], sents=True)) for r in item["記録"]])


def read_record_diary(item, text, parse, mem):
    """返答の文 1 つを、記録の候補へ日誌照合で当てる。→ dict(選んだ, 点)。点差の向き・同点の扱いは 117・118 節の read のまま（決めかねたら保留）。"""
    names = [r["名"] for r in item["記録"]]
    if parse is None or mem is None or len(names) != 2:
        return dict(選んだ=SKIP, 点=None)
    toks = parse(text)
    t, _, _ = D.read(dict(候補=names, 発話=[("", text, toks)]), mem, KIND)
    rk = D.keys(toks)
    return dict(選んだ=HOLD if t == R.UNDECIDABLE else t, 点=[D.points(rk, mem, c, KIND) for c in names])


def reply_reference(item, parse=None):
    """返答を直接与える参考条件（#433・#434）: 聞き返したかに関係なく、各返答の文を 1 文ずつ独立に、同じ記録の候補へ当てる。
    A/B の番号・順・札は使わない。→ dict(ID, 版, 資料の指紋, 行=[dict(発話, 返答, 宛先={方式: dict(選んだ, 点)})])。"""
    check_input(item)
    mem = record_memory(item, parse) if parse is not None and len(item.get("記録", [])) == 2 else None
    rows = []
    for u in item["発話"]:
        for a in u.get("返答", []):
            rec = {DIARY: read_record_diary(item, a["文"], parse, mem)}
            rec.update(read_record(item, a["文"]))
            rows.append(dict(発話=u["番号"], 返答=a["番号"], 宛先=rec))
    return dict(ID=item["ID"], 版=REPLY_REF_VERSION, 資料の指紋=fingerprint(item), 行=rows)


def score_reply_reference(results, keys, items):
    """参考条件の採点（札を読むのはここだけ）。決まる返答（札が名前）: 正答・逆側・保留。決まらない返答（札が保留）: 保留・誤確定。
    対: 同じ発話で、決まる返答が正答し、決まらない返答が保留できた発話の数 / 両方そろった発話の数。"""
    results, _ = dedup(results)
    for r in results:
        assert r["ID"] in items and r.get("資料の指紋") == fingerprint(items[r["ID"]]), f"結果と資料の版が合わない: {r['ID']}"
    meths = REPLY_METHODS + REPLY_BASELINES
    out = {m: dict(決まる=dict(正答=0, 逆側=0, 保留=0, 未測定=0), 決まらない=dict(保留=0, 誤確定=0, 未測定=0), 対=0) for m in meths}
    pairs = 0
    for r in results:
        key = keys.get(r["ID"], {})
        first = items[r["ID"]]["記録"][0]["名"]
        by = {}
        for row in r["行"]:
            want = key.get(row["返答"], {}).get("宛先")
            if want is None:
                continue
            got = {m: row["宛先"][m]["選んだ"] for m in REPLY_METHODS}
            got.update({REPLY_BASELINES[0]: HOLD, REPLY_BASELINES[1]: first})
            by.setdefault(row["発話"], []).append((want, got))
        for rows in by.values():
            dec = [g for w, g in rows if w not in (HOLD, NONE)]
            non = [g for w, g in rows if w == HOLD]
            wants = [w for w, g in rows if w not in (HOLD, NONE)]
            for m in meths:
                ok_dec, ok_non = False, False
                for w, g in zip(wants, dec):
                    v = g[m]
                    k = "未測定" if v == SKIP else "保留" if v == HOLD else "正答" if v == w else "逆側"
                    out[m]["決まる"][k] += 1
                    ok_dec = k == "正答"
                for g in non:
                    v = g[m]
                    k = "未測定" if v == SKIP else "保留" if v == HOLD else "誤確定"
                    out[m]["決まらない"][k] += 1
                    ok_non = k == "保留"
                if len(dec) == 1 and len(non) == 1 and ok_dec and ok_non:
                    out[m]["対"] += 1
            if len(dec) == 1 and len(non) == 1:
                pairs += 1
    return dict(版=REPLY_REF_VERSION, 会話の数=len(results), 対の分母=pairs, 方式=out)
