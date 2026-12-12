"""時点の札の取り違えを短い対照で数える（341 節、掲示板 #843）。340 節の読み方（副詞可能の札で物の欄から時点の欄へ移す）をそのまま使う。観測だけ。
python tools/kotoyui_time_mark2_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kotoyui_bot as B  # noqa: E402
import i49zzzzz_shiori_observe as O  # noqa: E402
import kotoyui_time_mark_run as M  # noqa: E402

# 行 → 正しい読み（研究担当 #843 の候補。物と場所は記号に置き換えた）: 時点の語（無ければ None）
CASES = {"昨日": ("昨日、丙は裏にあった。", "昨日"), "今朝": ("今朝、丙は裏にあった。", "今朝"),
         "から": ("さっきから丙は裏にある。", "さっき"), "前・場所": ("丙は入口の前にある。", None),
         "前・時間": ("前に、丙は裏にあった。", "前"), "中・対象": ("丁の中を調べた。", None)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import spacy
    nlp = spacy.load("ja_ginza")
    parse = B._real_parse()
    res = dict(設定=dict(版=B.VERSION, 手で置いた値=dict(MARK=M.MARK), 行=CASES), 行={}, 数={})
    miss, wrong = [], []
    for name, (line, gold) in CASES.items():
        r = M.read_line(nlp, parse, line)
        r["語の係り"] = [dict(原形=w["原形"], UPOS=w["UPOS"], 依存=w["依存ラベル"], 係り先=w["係り先の原形"], 付いた助詞=w["付いた助詞"])
                      for w in O.word_table(parse(line))]
        got = sorted({x for row in r["保存の行"] for x in row["時点"]})
        places = sorted({x for row in r["保存の行"] for x in row["場所"]})
        r["正しい時点"], r["時点の欄"], r["場所の欄"] = gold, got, places
        if gold and gold not in got:
            miss.append(name)
        wrong += [f"{name}:{x}" for x in got if x != gold]
        res["行"][name] = r
    res["数"] = dict(時点の取りこぼし=miss, 時点への誤分類=wrong)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    for name, r in res["行"].items():
        print(name, r["行"], "正しい時点", r["正しい時点"], "時点の欄", r["時点の欄"], "場所の欄", r["場所の欄"],
              "保存の行", [(x["物"], x["場所"], x["時点"]) for x in r["保存の行"]], "札", r["時点の札が付いた語"])
        print("   係り", [(w["原形"], w["依存"], w["係り先"], w["付いた助詞"]) for w in r["語の係り"]])
        print("   品詞", [(w["表層"], w["細品詞"]) for w in r["語"]])
    print("数", res["数"])


if __name__ == "__main__":
    main()
