"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #204、固定点 = #205）: 言い換えた問いから目的の記録を引けるか（146 節、作り物）。

既存 4 記録に、意味を保った言い換えを 2 通り（ア = 語を残す形 / イ = 表現を大きく替える形）、計 8 問。対象 ID と文は検索の前に掲示板に固定した。
検索は 145 節の S-鍵（問い鍵の近さの最大）と G（共通の文字 2-gram の数の最大）のまま。最大が完全に等しく複数なら検索同点 = 保留。
側の読みは、重ねない保存（S）の側ごとの読み出しと、G の側ごとの和の表。正しい位置を外から与えた結果と、検索で選んだ位置の結果を並べる。
原文一致 4 問は動作確認で、8 問と合算しない。7 場面に同じ問いを使うので、独立な検索問題は 8 問。乱数なし。実記憶への更新・語の追加・閾値は無い。
"""
from __future__ import annotations

import numpy as np

import i49zzzzz_p0b as P
import i49zzzzz_reread_context as C

METHODS = ("S-鍵", "G")
PARAPHRASES = (
    ("1ア", "組1_P", "倉庫棚卸の作業は、上段と下段のどちらだった？"),
    ("1イ", "組1_P", "在庫を数えるあの仕事、高い所と低い所のどちらでやるのか教えて。"),
    ("2ア", "組1_Q", "照明交換で使う脚立は、会議室と廊下のどちらの作業だった？"),
    ("2イ", "組1_Q", "天井の灯りを取り替える時のはしご、部屋の中と通路のどちらで使うのか教えて。"),
    ("3ア", "組2_P", "荷受け搬入で使う台車は、一階と二階のどちらの作業だった？"),
    ("3イ", "組2_P", "届いた荷物を運び入れる時の手押し車、下の階と上の階のどちらで使うのか教えて。"),
    ("4ア", "組2_Q", "書類廃棄で使う台車は、今日と明日のどちらの作業だった？"),
    ("4イ", "組2_Q", "古い紙を捨てる時の手押し車、本日と翌日のどちらに使うのか教えて。"),
)


def search(method, t, text):
    """→ 4 候補の点（ids の順）。"""
    if method == METHODS[0]:
        qk = C.wave(text, 1024)
        return [C.near(t["ck"][c], qk, 1024) for c in t["ids"]]
    g = C.grams(text)
    return [float(len(t["grams"][c] & g)) for c in t["ids"]]


def judge(t, pts, target):
    i = t["ids"].index(target)
    top = max(pts)
    tops = [c for c, p in zip(t["ids"], pts) if p == top]
    kind = "首位同点" if len(tops) > 1 else ("1 位単独正解" if tops[0] == target else "別記録が単独 1 位")
    other = max(p for j, p in enumerate(pts) if j != i)
    return dict(区分=kind, 首位=tops, 選んだ記録=tops[0] if len(tops) == 1 else None, 正解順位=1 + sum(p > pts[i] for p in pts),
                正解と同じ点の別候補=sum(p == pts[i] for p in pts) - 1, 点差=float(pts[i] - other))


def read(method, t, q, slot):
    """記録 slot の側ごとの読み出し（S = 重ねない波、G = 和の表）。"""
    if method == METHODS[0]:
        m = np.zeros(1024, dtype=np.complex64)
        for c, j, a in q["parts"]:
            if c == slot:
                m = (m + np.float32(a) * t["ck"][c] * t["cs"][j]).astype(np.complex64)
        return [float(np.real(np.vdot(t["ck"][slot] * t["cs"][k], m)) / np.float32(1024)) for k in (0, 1)]
    return [sum(a for c, j, a in q["parts"] if c == slot and j == k) for k in (0, 1)]


def measure():
    s, qs = P.questions()
    t = P.tables(s)
    main = [q for q in qs if not q["同点の設問"]]
    probes = [dict(番号=n, 対象=c, 文=x, 動作確認=False) for n, c, x in PARAPHRASES] + [dict(番号=f"原文・{c}", 対象=c, 文=t["text"][c], 動作確認=True) for c in t["ids"]]
    out = dict(候補=dict(t["text"]), 目安="均等に 1 件を選ぶと 1/4", 検索={}, 側の読み={}, まとめ={})
    for m in METHODS:
        rows = []
        for p in probes:
            pts = search(m, t, p["文"])
            j = judge(t, pts, p["対象"])
            row = dict(番号=p["番号"], 対象=p["対象"], 文=p["文"], 動作確認=p["動作確認"], 点=dict(zip(t["ids"], [float(x) for x in pts])), **j)
            if j["区分"] != "1 位単独正解":
                g = C.grams(p["文"])
                row["共通した文字二つ組"] = {c: sorted(t["grams"][c] & g) for c in dict.fromkeys([p["対象"]] + j["首位"])}
            rows.append(row)
        out["検索"][m] = rows
        reads, count = [], {}
        for row in rows:
            if row["動作確認"]:
                continue
            for q in main:
                if q["記録"] != row["対象"]:
                    continue
                ref = P._pick(q["数値参照"])
                given = P._pick(read(m, t, q, row["対象"]))
                sel = row["選んだ記録"]
                if sel is None:
                    kind, got = "検索同点で保留", None
                else:
                    got = P._pick(read(m, t, q, sel))
                    kind = "正しい記録を選んだ" if sel == row["対象"] else ("別記録を選んだが側だけ一致" if got == ref else "別記録を選び側も違う")
                reads.append(dict(番号=row["番号"], 場面=q["場面"], 対象=row["対象"], 選んだ記録=sel, 個別参照の側=ref, 位置を外から与えた側=given, 検索で選んだ側=got, 区分=kind,
                                  外から与えて正しい=given == ref, 検索で正しい=got == ref))
                count[kind] = count.get(kind, 0) + 1
        out["側の読み"][m] = dict(読み=reads, 区分ごとの数=count, 位置を外から与えて側が正しい=sum(r["外から与えて正しい"] for r in reads),
                              検索で選んで側が正しい=sum(r["検索で正しい"] for r in reads), 読みの数=len(reads))
        for form in ("ア", "イ", "原文"):
            sel = [r for r in rows if (r["番号"].startswith("原文") if form == "原文" else r["番号"].endswith(form))]
            out["まとめ"][f"{m}・{form}"] = {k: sum(r["区分"] == k for r in sel) for k in ("1 位単独正解", "首位同点", "別記録が単独 1 位")}
    c0 = [P.score(P.COLS[0], t, q) for q in qs]
    c1 = [P.score(P.COLS[1], t, q) for q in qs]
    out["C と C' の未丸め得点の最大絶対差"] = float(max(abs(a[k] - b[k]) for a, b in zip(c0, c1) for k in (0, 1)))
    return out


if __name__ == "__main__":
    import json
    r = measure()
    print(json.dumps({k: v for k, v in r.items() if k != "側の読み"}, ensure_ascii=False, indent=1))
    print(json.dumps({m: {k: v for k, v in x.items() if k != "読み"} for m, x in r["側の読み"].items()}, ensure_ascii=False, indent=1))
