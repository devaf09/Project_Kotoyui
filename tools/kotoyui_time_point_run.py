"""時刻の核の診断口: 外から与えた時点で、刻みの波と整数の所在を比べる（328 節、掲示板 #789。329 節で 虚部 を足した、#792。330 節で (C) を足した、#795）。既定は変えない。
python tools/kotoyui_time_point_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_bot as B  # noqa: E402
import kotoyui_time_core as T  # noqa: E402

CASES = {
    "(A) 続けて動かす": ["丙は表にある。", "丙を裏に移した。", "丙を横に移した。"],
    "(B) 間に無関係な行": ["丙は表にある。", "丁は裏にある。", "戊は裏にある。", "庚は裏にある。", "辛は裏にある。",
                       "壬は裏にある。", "丙を横に移した。", "丁は表にある。", "戊は表にある。", "庚は表にある。"],
    "(C) 同じ場所への再訪": ["丙は表にある。", "丁は裏にある。", "丙を裏に移した。", "戊は裏にある。", "丙を表に移した。",
                         "庚は裏にある。", "丙を横に移した。"],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    parse = B._real_parse()
    res = {}
    for name, lines in CASES.items():
        reports = [(it, pl, i + 1) for i, ln in enumerate(lines) for it, pl in T._pairs(ln, parse)]
        res[name] = dict(報告=reports, 時点={})
        for at in range(0, len(lines) + 1):
            res[name]["時点"][at] = {rd: T.point(reports, "丙", at, rd) for rd in ("整数", "波")}
            res[name]["時点"][at]["虚部"] = T.point_sign(reports, "丙", at)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    for name, v in res.items():
        print(name, "丙の報告", [r for r in v["報告"] if r[0] == "丙"], "報告の総数", len(v["報告"]))
        for at, rr in v["時点"].items():
            i, w = rr["整数"], rr["波"]
            g = rr["虚部"]
            print(" ", at, "整数", i["答え"], i["根拠の行"], "波", w["答え"], w["根拠の行"], [(p, round(s, 3)) for p, s in w["並び"]],
                  "虚部", g["答え"], g["根拠の行"], "除いた", g.get("除いた"), [(x["場所"], x["向き"], x["虚部"]) for x in g["向き"]])


if __name__ == "__main__":
    main()
