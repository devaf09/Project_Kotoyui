"""I49zzzzz 段 6（run156）: 本人が一度説明した呼び名を、後の返事の読みに使えるか（研究担当の案 = 掲示板 #114）。読み方は `intervention/i49zzzzz_demo_log.py` の `measure_alias` の上に書いた。

2 つの使い方:
  語に切る:  python tools/i49zzzzz_alias_note_run.py --notes <説明の表> --parse <出す conllu>
             出典の発言（説|対|正）、対応先だけを替えた発言（説|対|換。発言の中の「日誌の呼び名」を「交換先」に機械的に置き換える）、4 つの名前（名|対|呼・元・換・別）を GiNZA で解析する。
  数える:    python tools/i49zzzzz_alias_note_run.py --notes <説明の表> --notes_conllu <上の conllu> --log <日誌の表 …> --log_conllu <日誌の conllu>
             --writers <会話の表 …> --cards <場面の表> --conllu <会話の conllu> --out <数.json>
表: 説明 = 対 / 話者 / 呼び名 / 日誌の呼び名 / 交換先 / 別の物 / 出典の発言（任意で 型。集計を分けるだけ）。話者は会話の表の印と同じ字。日誌・会話・場面の表は run153 と同じ形（版は A = 呼び名を再使用、B = 同じ動作で別の物）。
説明を会話から見付ける（#121、開発用）: 数える時の引数に --gold <正解の表> を足す。会話の中の同じ話者の前の発話から説明を探す読み方 2 つを数える。説明の表は採点（意図した対応先）にだけ使う。
予測に使うのは、会話の最終発話とその話者・候補・日誌・条件ごとの説明の記録だけ。版・正解・「別の物」は採点と資料の確かめにだけ使う。出すのは数だけ。conllu と表は材料と同じ扱い。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i49zzzz_target_verb as T  # noqa: E402
import i49zzzzz_demo_log as D  # noqa: E402
import i49zzzzz_demo_log_run as DR  # noqa: E402
import i49zzzzz_writer_reference_run as RUN  # noqa: E402
from i49zzzz_target_verb_run import read_tsv  # noqa: E402

NAMES = (("呼", "呼び名"), ("元", "日誌の呼び名"), ("換", "交換先"), ("別", "別の物"))


def sentences(notes):
    """→ [(sent_id, 文)]。交換した発言は、出典の発言の中の日誌の呼び名を交換先に置き換えた物。"""
    out = []
    for r in notes:
        assert r["日誌の呼び名"] in r["出典の発言"], "出典の発言に、日誌の呼び名がその表記で入っていない"
        out.append((f"説|{r['対']}|正", r["出典の発言"]))
        out.append((f"説|{r['対']}|換", r["出典の発言"].replace(r["日誌の呼び名"], r["交換先"])))
        out += [(f"名|{r['対']}|{k}", r[col]) for k, col in NAMES]
    return out


def parse(notes, path):
    import spacy
    nlp = spacy.load("ja_ginza")
    ss = sentences(notes)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for (s, _), doc in zip(ss, nlp.pipe([t for _, t in ss])):
            f.write(f"# sent_id = {s}\n")
            for i, t in enumerate(doc, 1):
                head = 0 if t.head.i == t.i else t.head.i + 1
                f.write("\t".join([str(i), t.text, t.lemma_, t.pos_, t.tag_, "_", str(head), t.dep_, "_", "_"]) + "\n")
            f.write("\n")
    return len(ss)


NAME_POS = ("NOUN", "PROPN", "ADJ")   # 案（run164 の原因の確認、掲示板 #144 の後）: 名前を単独で切ると形容詞に成る事が有る。見出し語は会話の中と同じ字なので、品詞を問わず取る時の品詞（手で置いた値）


def parse_places(rows, path):
    """場所の表の名前を語に切る（文の印 = 場|場面|甲 / 場|場面|乙）。"""
    import spacy
    nlp = spacy.load("ja_ginza")
    ss = [(f"場|{r['場面'].strip()}|{role}", r[f"{role}の場所"].strip()) for r in rows for role in ("甲", "乙")]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for (s, _), doc in zip(ss, nlp.pipe([t for _, t in ss])):
            f.write(f"# sent_id = {s}\n")
            for i, t in enumerate(doc, 1):
                head = 0 if t.head.i == t.i else t.head.i + 1
                f.write("\t".join([str(i), t.text, t.lemma_, t.pos_, t.tag_, "_", str(head), t.dep_, "_", "_"]) + "\n")
            f.write("\n")
    return len(ss)


def build(notes, sents, name_pos=None):
    """→ ({条件: {対: 記録}}, {対: {名前の種類: 名詞の見出し語の集まり}}, conllu に無い文の数)。
    name_pos（既定 None = 今まで通り名詞だけ）を渡すと、名前の見出し語をその品詞から取る（研究担当と決めるまで使わない）。"""
    nouns = (lambda sid: D.keys(sents.get(sid, []))["物"]) if name_pos is None else (lambda sid: {t[1] for t in sents.get(sid, []) if t[2] in name_pos})
    out, names, missing = {D.NOTE_TRUE: {}, D.NOTE_SWAP: {}}, {}, 0
    for r in notes:
        k = r["対"]
        missing += sum(f"{h}|{k}|{x}" not in sents for h, x in (("説", "正"), ("説", "換"), ("名", "呼"), ("名", "元"), ("名", "換"), ("名", "別")))
        names[k] = {col: nouns(f"名|{k}|{x}") for x, col in NAMES}
        out[D.NOTE_TRUE][k] = dict(話者=r["話者"].strip(), 呼び名=names[k]["呼び名"], 対応先=names[k]["日誌の呼び名"], 発言=sents.get(f"説|{k}|正", []))
        out[D.NOTE_SWAP][k] = dict(話者=r["話者"].strip(), 呼び名=names[k]["呼び名"], 対応先=names[k]["交換先"], 発言=sents.get(f"説|{k}|換", []))
    return out, names, missing


def material(evals, mem, notes, names):
    """資料の確かめ（数だけ）。甲 = 版 A の正解の作業、乙 = 版 B の正解の作業。"""
    by = {(r["対"], r["版"]): r for r in evals}
    pairs = sorted(names)
    has = lambda task, ws: bool(ws) and all(mem.get(task, {"物": {}})["物"].get(w, 0) > 0 for w in ws)
    anyw = lambda ws: any(m["物"].get(w, 0) > 0 for m in mem.values() for w in ws)
    c = dict.fromkeys(("名前から名詞が取れた対", "日誌の呼び名が甲の日誌に在る", "呼び名がどの日誌にも無い", "交換先が乙の日誌に在る", "交換先が甲の日誌に無い", "別の物が乙の日誌に在る",
                       "再使用の版の一言に呼び名が在る", "再使用の版の一言に日誌の呼び名が無い", "別の物の版の一言に別の物が在る", "別の物の版の一言に呼び名が無い",
                       "最後の話者が記録の話者と同じ（再使用の版）", "最後の話者が記録の話者と同じ（別の物の版）", "説明の発言に呼び名と日誌の呼び名が両方在る", "交換した発言に呼び名と交換先が両方在る"), 0)
    for k in pairs:
        if (k, "A") not in by or (k, "B") not in by:
            continue
        a, b, n = by[(k, "A")], by[(k, "B")], names[k]
        ka, kb = D.keys(a["発話"][-1][2])["物"], D.keys(b["発話"][-1][2])["物"]
        who = notes[D.NOTE_TRUE][k]["話者"]
        st, ss = D.keys(notes[D.NOTE_TRUE][k]["発言"])["物"], D.keys(notes[D.NOTE_SWAP][k]["発言"])["物"]
        c["名前から名詞が取れた対"] += all(n.values())
        c["日誌の呼び名が甲の日誌に在る"] += has(a["正解対象"], n["日誌の呼び名"])
        c["呼び名がどの日誌にも無い"] += bool(n["呼び名"]) and not anyw(n["呼び名"])
        c["交換先が乙の日誌に在る"] += has(b["正解対象"], n["交換先"])
        c["交換先が甲の日誌に無い"] += bool(n["交換先"]) and not any(mem.get(a["正解対象"], {"物": {}})["物"].get(w, 0) > 0 for w in n["交換先"])
        c["別の物が乙の日誌に在る"] += has(b["正解対象"], n["別の物"])
        c["再使用の版の一言に呼び名が在る"] += bool(n["呼び名"]) and n["呼び名"] <= ka
        c["再使用の版の一言に日誌の呼び名が無い"] += not (n["日誌の呼び名"] and n["日誌の呼び名"] <= ka)
        c["別の物の版の一言に別の物が在る"] += bool(n["別の物"]) and n["別の物"] <= kb
        c["別の物の版の一言に呼び名が無い"] += not (n["呼び名"] and n["呼び名"] <= kb)
        c["最後の話者が記録の話者と同じ（再使用の版）"] += a["発話"][-1][0] == who
        c["最後の話者が記録の話者と同じ（別の物の版）"] += b["発話"][-1][0] == who
        c["説明の発言に呼び名と日誌の呼び名が両方在る"] += bool(n["呼び名"]) and bool(n["日誌の呼び名"]) and (n["呼び名"] | n["日誌の呼び名"]) <= st
        c["交換した発言に呼び名と交換先が両方在る"] += bool(n["呼び名"]) and bool(n["交換先"]) and (n["呼び名"] | n["交換先"]) <= ss
    return dict(対=len(pairs), **c)


def diagnose(ev, mem, gold, names, paths, ids, path, want_by_id=None):
    """原因を見る表（#127。語が入るので PC・掲示板の中だけ）。読み方・資料・見本は変えない。→ {ID: 最初に外れた条件と数}（語は入れない）。"""
    out, lines = {}, ["ID\t段\t発話\t番号\t表の形\t見出し語\t品詞\t掛かる先\t掛かり方\t印"]
    for r in ev:
        if r["ID"] not in ids:
            continue
        g = gold[r["ID"]]
        who, _, toks = r["発話"][-1]
        rk = D.keys(toks)["物"]
        ms = [mem.get(c) for c in r["候補"]]
        known = lambda n: any(m is not None and m["物"].get(n, 0) > 0 for m in ms)
        info = D.find_note(r, mem, D.FIND_MODES[2], paths)
        hit = set(info["拾った語"])
        want = set(want_by_id[r["ID"]]) if want_by_id else set(names[r["対"]]["日誌の呼び名"])
        real = r["発話"][g["本物"] - 1][2] if g["本物"] else []
        state = info.get("該当発言の様子", {})
        if not hit:
            why = "返事の物が全部、候補の日誌に在る語として除かれた" if all(known(n) for n in rk) else "日誌に無い返事の物が、同じ話者の前の発話に名詞の見出し語として出ていない"
        elif g["本物"] not in info["該当発言"]:
            why = "本物の説明に、拾った語が名詞の見出し語として出ていない"
        elif state[g["本物"]][2] is None:
            why = "本物の説明から物を選べない（同点・道が無い・日誌の物が無い）"
        elif state[g["本物"]][1]:
            why = "本物の説明の道が見本に無い"
        elif info["選んだ発言"] is None:
            why = "本物も言及も通って、選ぶ物が食い違う"
        else:
            why = "通った"
        out[r["ID"]] = {"最初に外れた条件": why, "返事の名詞の数": len(rk), "その内、候補の日誌に無い数": sum(not known(n) for n in rk), "拾った語の数": len(hit),
                        "該当発言": info["該当発言"], "本物の発言": g["本物"], "言及の発言": g["言及"],
                        "本物の説明で選んだ物が意図どおり": (state[g["本物"]][2] in want) if g["本物"] in state else None,
                        "本物の説明に、意図した物が名詞の見出し語として出ている": bool(want & D.keys(real)["物"]) if real else None}
        for stage, k in (("返事", len(r["発話"])), ("本物の説明", g["本物"]), ("単なる言及", g["言及"])):
            if not k:
                continue
            for t in r["発話"][k - 1][2]:
                mark = "拾った語" if (t[2] in D.NOUNS and t[1] in hit) else ("意図した物" if (t[2] in D.NOUNS and t[1] in want) else ("日誌の物" if (t[2] in D.NOUNS and known(t[1])) else ""))
                lines.append("\t".join(str(v) for v in (r["ID"], stage, k, t[0], t[5], t[1], t[2], t[3], t[4], mark)))
        if real:
            lines.append("\t".join(str(v) for v in (r["ID"], "道", g["本物"], "", "拾った語 → 選んだ物", state.get(g["本物"], ([None],))[0][0], "", "", "", "")))
            lines.append("\t".join(str(v) for v in (r["ID"], "道", g["本物"], "", "拾った語 → 意図した物", D.dep_path(real, hit, want), "", "", "", "")))
        lines.append("\t".join(str(v) for v in (r["ID"], "まとめ", "", "", why, "・".join(sorted(hit)), "", "", "", "")))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--notes", required=True)
    ap.add_argument("--parse")
    ap.add_argument("--notes_conllu")
    ap.add_argument("--log", nargs="+")
    ap.add_argument("--log_conllu")
    ap.add_argument("--writers", nargs="+")
    ap.add_argument("--cards")
    ap.add_argument("--conllu")
    ap.add_argument("--out")
    ap.add_argument("--gold", help="説明を会話から見付ける開発用（#121）。表 = ID / 条件 / 本物の発言番号 / 言及の発言番号（番号は 1 始まり、無ければ空）。採点にだけ使う")
    ap.add_argument("--samples", help="見本にする説明の表（#124。別の資料の説明の表。--gold と一緒に使う）")
    ap.add_argument("--samples_conllu", help="見本の説明の conllu")
    ap.add_argument("--speakers", help="話者を区別できるかの試し（#129）。表 = ID / 場面 / 順 / 役（甲・乙・第三者）。説明の表は 対 = 場面、日誌の呼び名 = 甲の物、交換先 = 乙の物。--samples と一緒に使う")
    ap.add_argument("--diagnose", help="原因を見る会話の ID（「,」区切り。--gold・--samples と一緒に使う）。語の表を --evidence の先に書き、標準出力には最初に外れた条件だけを出す")
    ap.add_argument("--name_pos", action="store_true", help="名前（呼び名・物）の見出し語を、名詞に限らず NAME_POS の品詞から取る（案。研究担当と決めるまで使わない）")
    ap.add_argument("--places", help="段 2（案）: 場所の表（場面 / 甲の場所 / 乙の場所）。--speakers と一緒に使う。--parse と一緒なら場所の名前を語に切る")
    ap.add_argument("--places_conllu", help="場所の名前の conllu（文の印 = 場|場面|甲 / 場|場面|乙）")
    ap.add_argument("--skip_notes", action="store_true", help="--places の照会の範囲を、説明の発話を除く全部にする（案。研究担当と決めるまで使わない）")
    ap.add_argument("--wave", action="store_true", help="段 0（#138）: 正しい経験を渡したまま、話者限定 / 限定だけ外す / 話者と呼び名を波で結んで読み出す / 波と経験の物を入れ替えた対照 を比べる。--speakers と一緒に使う")
    ap.add_argument("--evidence", help="件ごとの候補語と選んだ語の表を書き出す先（tsv。語が入るので材料と同じ扱い。標準出力には出さない）")
    a = ap.parse_args()
    notes = read_tsv(a.notes)
    assert len({r["対"] for r in notes}) == len(notes), "説明の表の対が重なっている"
    if a.parse and a.places:
        print(json.dumps({"語に切った文": parse_places(read_tsv(a.places), a.parse)}, ensure_ascii=False))
        return
    if a.parse:
        print(json.dumps({"語に切った文": parse(notes, a.parse)}, ensure_ascii=False))
        return
    logs = [r for p in a.log for r in read_tsv(p)]
    ev = RUN.load(a.writers, read_tsv(a.cards))
    sents = T.read_conllu(a.conllu)
    missing = 0
    for r in ev:
        us = []
        for k, (who, text, _) in enumerate(r["発話"], 1):
            sid = f"発|{r['ID']}|{k}"
            missing += sid not in sents
            us.append((who, text, sents.get(sid, [])))
        r["発話"] = us
    _, auto, m2 = DR.entries(logs, T.read_conllu(a.log_conllu))
    mem = D.memory(auto)
    nt, names, m3 = build(notes, T.read_conllu(a.notes_conllu), NAME_POS if a.name_pos else None)
    if a.speakers:
        meta = {r["ID"]: dict(場面=r["場面"].strip(), 順=r["順"].strip(), 役=r["役"].strip()) for r in read_tsv(a.speakers)}
        assert set(meta) == {r["ID"] for r in ev}, "会話の ID と、話者の表の ID が合わない"
        snt, _, sm = build(read_tsv(a.samples), T.read_conllu(a.samples_conllu))
        paths, n_ok = D.learn_paths(list(snt[D.NOTE_TRUE].values()))
        want = {k: {"甲": sorted(v["日誌の呼び名"]), "乙": sorted(v["交換先"])} for k, v in names.items()}
        if a.diagnose:                                                             # 本人の説明が通らなかった原因を見る（数え直しではない）。本人の説明 = 同じ話者の最初の発話
            ids = {x.strip() for x in a.diagnose.split(",") if x.strip()} or set(meta)
            first = lambda r: next((k for k, u in enumerate(r["発話"][:-1], 1) if u[0] == r["発話"][-1][0]), None)
            gold = {r["ID"]: dict(条件=meta[r["ID"]]["役"], 本物=first(r), 言及=None) for r in ev}
            wid = {r["ID"]: want[meta[r["ID"]]["場面"]].get(meta[r["ID"]]["役"], []) for r in ev}
            res = diagnose([r for r in ev if gold[r["ID"]]["本物"]], mem, gold, names, paths, ids, a.evidence, wid)
            print(json.dumps(res, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
            return
        if a.places:
            ps = T.read_conllu(a.places_conllu)
            places = {r["場面"].strip(): {role: D.keys(ps.get(f"場|{r['場面'].strip()}|{role}", []))["物"] for role in ("甲", "乙")} for r in read_tsv(a.places)}
            got, _ = D.measure_place(ev, mem, meta, want, {k: sorted(v["呼び名"]) for k, v in names.items()}, places, skip_notes=a.skip_notes)
            chk = {"名前から名詞が取れた場面": sum(all(v[c] for c in ("呼び名", "日誌の呼び名", "交換先")) for v in names.values()),
                   "場所の名前から名詞が取れた場面": sum(all(places.get(k, {}).get(x) for x in ("甲", "乙")) for k in names)}
            res = dict(conllu_に無い文=missing + m2 + m3, 会話=len(ev), 日誌=len(logs), 場面=len(names), 資料の確かめ=chk, **got)
            text = json.dumps(res, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
            if a.out:
                with open(a.out, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
            print(text)
            return
        if a.wave:
            got, _ = D.measure_wave(ev, mem, meta, want, {k: sorted(v["呼び名"]) for k, v in names.items()})
            chk = {"名前から名詞が取れた場面": sum(all(v[c] for c in ("呼び名", "日誌の呼び名", "交換先")) for v in names.values()),
                   "最後の一言に呼び名の名詞が在る会話": sum(bool(names[meta[r["ID"]]["場面"]]["呼び名"]) and names[meta[r["ID"]]["場面"]]["呼び名"] <= D.keys(r["発話"][-1][2])["物"] for r in ev)}
            res = dict(conllu_に無い文=missing + m2 + m3, 会話=len(ev), 日誌=len(logs), 場面=len(names), 資料の確かめ=chk, **got)
            text = json.dumps(res, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
            if a.out:
                with open(a.out, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
            print(text)
            return
        got, recs = D.measure_speakers(ev, mem, meta, want, {k: sorted(v["呼び名"]) for k, v in names.items()}, paths)
        last = {r["ID"]: r["発話"][-1] for r in ev}
        same = sum(len({last[i][1] for i in meta if meta[i]["場面"] == s and meta[i]["順"] == o}) == 1 for s in names for o in sorted({m["順"] for m in meta.values()}))
        res = dict(conllu_に無い文=missing + m2 + m3, 会話=len(ev), 日誌=len(logs), 発話の数=sorted({len(r["発話"]) for r in ev}),
                   資料の確かめ={"場面": len(names), "名前から名詞が取れた場面": sum(all(v[c] for c in ("呼び名", "日誌の呼び名", "交換先")) for v in names.values()),
                            "最後の一言の文面が 3 つの版で同じ（場面 × 順）": same, "最後の一言に呼び名の名詞が在る会話": sum(bool(names[meta[r["ID"]]["場面"]]["呼び名"]) and names[meta[r["ID"]]["場面"]]["呼び名"] <= D.keys(r["発話"][-1][2])["物"] for r in ev),
                            "呼び名がどの日誌にも無い場面": sum(bool(v["呼び名"]) and not any(m["物"].get(w, 0) > 0 for m in mem.values() for w in v["呼び名"]) for v in names.values())},
                   見本={"道が取れた説明": n_ok, "道の種類": sorted(paths)}, **got)
        if a.evidence:
            with open(a.evidence, "w", encoding="utf-8", newline="\n") as f:
                f.write("読み方\tID\t場面\t順\t役\t正解\t選んだ作業\t点差\t拾った語\t該当発言\t選んだ発言\t選んだ物\t該当発言の様子\n")
                for name, rd in recs.items():
                    for r in ev:
                        t, d, info = rd[r["ID"]]
                        m = meta[r["ID"]]
                        f.write("\t".join(str(v) for v in (name, r["ID"], m["場面"], m["順"], m["役"], r["正解対象"], t, d, "・".join(info["拾った語"]), "・".join(map(str, info["該当発言"])), info["選んだ発言"], info["選んだ物"],
                                                             " ／ ".join(f"{k}:{'・'.join(str(x) for x in v[0])}:{v[1]}:{v[2]}" for k, v in info.get("該当発言の様子", {}).items()))) + "\n")
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        print(json.dumps(res, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
        return
    if a.gold:                                                                     # 説明の発言を会話の中から見付ける（説明の表は、意図した対応先の採点にだけ使う）
        num = lambda v: int(v) if (v or "").strip().isdigit() else None
        gold = {r["ID"]: dict(条件=r["条件"].strip(), 本物=num(r["本物の発言番号"]), 言及=num(r["言及の発言番号"])) for r in read_tsv(a.gold)}
        assert set(gold) == {r["ID"] for r in ev}, "会話の ID と、正解の表の ID が合わない"
        paths, extra = None, {}
        if a.samples:                                                              # 見本の説明から、呼び名と指す物の間の道（掛かり方と向きの並び）だけを覚える
            snt, _, sm = build(read_tsv(a.samples), T.read_conllu(a.samples_conllu))
            paths, n_ok = D.learn_paths(list(snt[D.NOTE_TRUE].values()))
            mention = sum(1 for r in ev if r["版"] == "A" and gold[r["ID"]]["言及"] is not None
                          for t in [r["発話"][gold[r["ID"]]["言及"] - 1][2]] for k in [r["対"]]
                          if D.dep_path(t, names[k]["呼び名"], names[k]["交換先"]) in paths)
            extra = {"見本": {"説明の数": len(snt[D.NOTE_TRUE]), "道が取れた説明": n_ok, "道の種類": sorted(paths), "見本の conllu に無い文": sm,
                              "単なる言及で、呼び名と一緒に出る物までの道が見本と同じ会話（再使用の版、2 条件の延べ）": mention}}
        if a.diagnose:
            res = diagnose(ev, mem, gold, names, paths, {x.strip() for x in a.diagnose.split(",") if x.strip()}, a.evidence)
            print(json.dumps(res, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
            return
        got, recs = D.measure_found(ev, mem, gold, {k: sorted(v["日誌の呼び名"]) for k, v in names.items()}, paths)
        got.update(extra)
        res = dict(conllu_に無い文=missing + m2 + m3, 会話=len(ev), 日誌=len(logs), 条件ごとの会話={c: sum(g["条件"] == c for g in gold.values()) for c in sorted({g["条件"] for g in gold.values()})},
                   発話の数=sorted({len(r["発話"]) for r in ev}), **got)
        if a.evidence:
            with open(a.evidence, "w", encoding="utf-8", newline="\n") as f:
                f.write("読み方\tID\t対\t版\t条件\t正解\t選んだ作業\t点差\t拾った語\t該当発言\t選んだ発言\t本物の発言\t言及の発言\t選んだ物\t該当発言の様子（番号:治める述語:外したか:選べる物）\n")
                for name, rd in recs.items():
                    for r in ev:
                        t, d, info = rd[r["ID"]]
                        g = gold[r["ID"]]
                        f.write("\t".join(str(v) for v in (name, r["ID"], r["対"], r["版"], g["条件"], r["正解対象"], t, d, "・".join(info["拾った語"]), "・".join(map(str, info["該当発言"])), info["選んだ発言"], g["本物"], g["言及"], info["選んだ物"],
                                                             " ／ ".join(f"{k}:{'・'.join(str(x) for x in v[0])}:{v[1]}:{v[2]}" for k, v in info.get("該当発言の様子", {}).items()))) + "\n")
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        print(json.dumps(res, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
        return
    groups = {r["対"]: r["型"].strip() for r in notes if (r.get("型") or "").strip()}                  # 説明の型（任意の列。集計を分けるだけで、読みには使わない）
    got, recs = D.measure_alias(ev, mem, nt, groups or None)
    first = {}
    for r in ev:
        first.setdefault(r["対"], r["候補"][0])                                  # 候補の並びの 1 番目が甲（版 A の正解）か
    gold_a = {r["対"]: r["正解対象"] for r in ev if r["版"] == "A"}
    res = dict(conllu_に無い文=missing + m2 + m3, 会話=len(ev), 日誌=len(logs), 版ごとの会話={v: sum(r["版"] == v for r in ev) for v in sorted({r["版"] for r in ev})},
               作業ごとの日誌の数=sorted({m["日誌"] for m in mem.values()}), 候補の並びの先頭が甲の対=sum(first[k] == gold_a.get(k) for k in first),
               資料の確かめ=material(ev, mem, nt, names), **got)
    if a.evidence:
        with open(a.evidence, "w", encoding="utf-8", newline="\n") as f:
            f.write("読み方\tID\t対\t版\t正解\t選んだ作業\t点差\t置き換えた\t候補語\t選んだ語\n")
            for name, rd in recs.items():
                for r in ev:
                    t, d, used, info = rd[r["ID"]]
                    f.write("\t".join(str(v) for v in (name, r["ID"], r["対"], r["版"], r["正解対象"], t, d, used, "・".join(info["候補語"]), "・".join(info["選んだ語"]))) + "\n")
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    main()
