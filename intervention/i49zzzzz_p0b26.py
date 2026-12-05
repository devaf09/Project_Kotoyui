"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #314・#316）: run147（111 節）の既存の抜き出し器 B で、2 つの候補それぞれから掛かる先の節の頭を引き、問いの述語に届く候補を見る（170 節、外側の診断）。

文は 4 つ（原文、色の交換、原文の節の順を逆、交換の節の順を逆）。照会は各文で 2 つの候補の文字列それぞれ（計 8 照会）。
抜き出し器は `i49zzzz_target_verb.extract` をそのまま使う（文の語と照会対象の文字列だけを渡す。正しい節・候補と述語の対応は渡さない）。
語は GiNZA（ja_ginza）で切る。出力は照会ごとの節の頭の表の形・見出し語・節の順（未取得も）をそのまま。
外側の読み取り（測る前に固定）: 節の頭の見出し語が問いの述語の見出し語と同じ候補が 1 つならその候補、0 か 2 なら「選択保留」。
二節の色名に合わせた規則や辞書は足さない。文は研究担当の物で、リポジトリには入れない（文・候補の名札と数だけ）。乱数なし。
"""
from __future__ import annotations

import json

import i49zzzz_target_verb as T

HOLD = "選択保留"


def to_conllu(nlp, sents):
    """sents = {sent_id: 文} → conllu の文字列（T.read_conllu で読める形）。"""
    out = []
    for sid, text in sents.items():
        out.append(f"# sent_id = {sid}")
        out.append(f"# text = {text}")
        for t in nlp(text):
            head = 0 if t.head.i == t.i else t.head.i - t.sent.start + 1
            out.append("\t".join([str(t.i - t.sent.start + 1), t.text, t.lemma_, t.pos_, t.tag_, "_", str(head), t.dep_, "_", "_"]))
        out.append("")
    return "\n".join(out) + "\n"


def query(toks, target):
    """→ dict(節の頭=表の形 か None, 見出し語, 節の順, 対象が見つかった, 述語に着いた)。"""
    x = T.extract(toks, target)
    lemma = None
    if x["述語に着いた"]:
        heads = [t for t in toks if T.is_head(t)]
        lemma = heads[x["節の順"] - 1][1]
    return dict(節の頭=x["述語"], 見出し語=lemma, 節の順=x["節の順"], 対象が見つかった=x["対象が見つかった"], 述語に着いた=x["述語に着いた"])


def read_out(per_cand, pred_lemma):
    hit = [c for c, q in per_cand.items() if q["見出し語"] == pred_lemma]
    return hit[0] if len(hit) == 1 else HOLD


def measure(toks_by_sid, cands, pred_lemma, answers):
    """cands = {名札: 文字列}。answers は採点の後で並べるだけ。"""
    out = {}
    for sid, toks in toks_by_sid.items():
        per = {c: query(toks, s) for c, s in cands.items()}
        got = read_out(per, pred_lemma)
        out[sid] = dict(照会=per, 外側の読み取り=got, 事前の正答=answers[sid], 合う=got == answers[sid])
    return dict(問いの述語=pred_lemma, 文=out, 合った数=sum(v["合う"] for v in out.values()), 保留の数=sum(v["外側の読み取り"] == HOLD for v in out.values()))


if __name__ == "__main__":
    import sys
    mat = json.load(open(sys.argv[1], encoding="utf-8"))
    if "--parse" in sys.argv:
        import spacy
        nlp = spacy.load("ja_ginza")
        open(sys.argv[2], "w", encoding="utf-8").write(to_conllu(nlp, mat["文"]))
    else:
        print(json.dumps(measure(T.read_conllu(sys.argv[2]), mat["候補"], mat["問いの述語"], mat["正答"]), ensure_ascii=False, indent=1))
