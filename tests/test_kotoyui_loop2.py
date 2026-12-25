"""小さな認知循環 v0.2 の部品の確かめ（票の板、報告の読みの形、核の判断、物語の採点）。GiNZA は読み込まない（代わりの読み手と、手で書いた語の並び）。"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import kotoyui_loop_core2 as C2  # noqa: E402
import kotoyui_loop2_learn as LN  # noqa: E402
import kotoyui_loop2_lobo as LB  # noqa: E402
import kotoyui_loop2_score as SC  # noqa: E402
import kotoyui_loop2_teach as TE  # noqa: E402
import kotoyui_report_reader as R  # noqa: E402
import kotoyui_story as S  # noqa: E402
import kotoyui_tally as TL  # noqa: E402


# ---- 票の板 ----

def test_tally_learns_and_reads():
    rows = [(["助詞=に", "語=棚"], "場所"), (["助詞=は", "語=鍵"], "物"), (["助詞=に", "語=机"], "場所"), (["助詞=は", "語=傘"], "物"), (["助詞=と", "語=母"], "他")]
    b = TL.teach(rows, ("他", "物", "場所"))
    assert b["最後の周の外れ"] == 0
    assert TL.read(b, ["助詞=に", "語=箱"])[0] == "場所"          # 知らない語でも、助詞から読む
    assert TL.read(b, ["助詞=は", "語=箱"])[0] == "物"
    assert TL.read(b, ["知らない手がかり"])[0] == "他"            # 票が無ければ、先の札
    assert TL.teach(rows, ("他", "物", "場所")) == b               # 同じ例からは、同じ板


# ---- 報告の読みの、形だけの所 ----

def test_reader_small_shapes():
    assert R.split_line("母「鍵は棚だよ」") == ("母", "鍵は棚だよ")
    assert R.split_line("鍵は棚だよ") == (None, "鍵は棚だよ")
    assert R.fold("ハサミ") == "はさみ"
    assert R.strip_marks("{鍵}は[棚]に〈置い〉た") == ("鍵は棚に置いた", [(0, 1, "物"), (2, 3, "場所"), (4, 6, "有")])
    assert R.split_sents("見てきた。無かったよ！ うん") == ["見てきた。", "無かったよ！", " うん"]
    assert R.same(["棚"], ["玄関", "棚"]) and not R.same(["机", "引き出し"], ["台所", "引き出し"]) and not R.same([], ["棚"])
    assert R.act_of(["取", "有"], ["場所"]) == "取り下げ" and R.act_of(["有", "無"], []) == "無かった" and R.act_of(["有", "無"], ["場所"]) == "有った"
    assert R.act_of(["他"], ["物"]) == "他"


def test_reader_phrases_and_fill_place():
    toks = [(1, "玄関", "NOUN", 3, "nmod", "玄関"), (2, "の", "ADP", 1, "case", "の"), (3, "棚", "NOUN", 5, "obl", "棚"), (4, "に", "ADP", 3, "case", "に"),
            (5, "置く", "VERB", 0, "ROOT", "置い"), (6, "た", "AUX", 5, "aux", "た")]
    ph = R.phrases(toks)
    assert [(p["句"], p["鍵"], p["頭の語"]) for p in ph] == [("玄関の棚", ["棚", "玄関"], "棚")]
    assert R.predicates(toks) == [5]
    items = [dict(札="物", 票={}, 品詞="NOUN"), dict(札="他", 票={"他": 3.0, "場所": 1.0, "物": 0.0, "無い場所": 0.0}, 品詞="NOUN"),
             dict(札="他", 票={"他": 9.0, "場所": 1.0, "物": 0.0, "無い場所": 0.0}, 品詞="NOUN")]
    assert R.fill_place(items) == 1 and items[1]["札"] == "場所"   # 物が在って場所が無い行: 場所の票が一番近い句を、場所と読む
    assert R.fill_place(items) is None                             # 場所が在れば、何もしない


def test_reader_repairs_short_names_and_negation():
    # 名詞の見出し語は、表の形で読む（「はかり」が はかる に成っても、同じ鍵）。形容詞の「ない」は「無い」と同じ語
    out = R.repair([(1, "はかる", "NOUN", 3, "nsubj", "はかり"), (2, "は", "ADP", 1, "case", "は"), (3, "ない", "ADJ", 0, "ROOT", "ない")])
    assert out[0][1] == "はかり" and out[2][1] == "無い"
    # 文の頭の、読点の前の語が副詞と付いていて、片仮名か漢字を含めば、名詞
    out = R.repair([(1, "ビニール傘", "ADV", 3, "advmod", "ビニール傘"), (2, "、", "PUNCT", 1, "punct", "、"), (3, "有る", "VERB", 0, "ROOT", "ある")])
    assert out[0][2] == "NOUN"
    # 「見たけど無いよ」: つなぐ助詞の後ろの「無い」は、前の動詞を従える、別の述語
    toks = [(1, "戸棚", "NOUN", 3, "nsubj", "戸棚"), (2, "は", "ADP", 1, "case", "は"), (3, "見る", "VERB", 0, "ROOT", "見"), (4, "た", "AUX", 3, "aux", "た"),
            (5, "けど", "SCONJ", 3, "mark", "けど"), (6, "無い", "AUX", 3, "aux", "無い"), (7, "よ", "PART", 3, "mark", "よ")]
    out = R.repair(toks)
    assert (out[5][2], out[5][4], out[2][3], out[2][4], out[6][3]) == ("ADJ", "ROOT", 6, "advcl", 6)
    assert R.predicates(out) == [3, 6]
    assert R.line_neg([out]) and not R.line_neg([R.repair(toks[:4])])
    feats = R.pred_feats(out, 6, {})
    assert "dn=見る" in feats and "dnm=けど" in feats                 # 自分に掛かる節（見たけど）が、述語の手がかりに入る
    assert "neg=1" in R.line_cues([out]) and "neg=0" in R.line_cues([R.repair(toks[:4])])
    # 物の名の、縮めた言い方
    assert R.akin(["札"], ["下足札", "束"]) and R.akin(["ふぉーく", "鍵"], ["ふぉーくりふと", "鍵"]) and not R.akin(["鍵"], ["傘"])
    assert R.akin_text("ゴムべら", "ゴムべらなら") and not R.akin_text("傘", "傘立て") and not R.akin_text("鍵束", "鍵束")


def test_reader_stem_compound_and_second_reading_once():
    # 動詞の連用形が、すぐ後ろの名詞に掛かっていれば、複合の前の語（「奥の研ぎ｜場」）。前の語に「の」の句が付いていても、1 つの句に成る
    toks = [(1, "奥", "NOUN", 3, "nmod", "奥"), (2, "の", "ADP", 1, "case", "の"), (3, "研ぎ", "VERB", 4, "acl", "研ぎ"), (4, "場", "NOUN", 6, "obl", "場"),
            (5, "に", "ADP", 4, "case", "に"), (6, "置く", "VERB", 0, "ROOT", "置い"), (7, "た", "AUX", 6, "aux", "た")]
    out = R.repair(toks)
    assert [(p["句"], p["鍵"]) for p in R.phrases(out)] == [("奥の研ぎ場", ["場", "奥", "研ぎ"])] and R.predicates(out) == [6]
    out = R.repair([(1, "干す", "VERB", 2, "acl", "干し"), (2, "場", "NOUN", 0, "ROOT", "場")])
    assert [(p["句"], p["鍵"]) for p in R.phrases(out)] == [("干し場", ["場", "干し"])]
    # 後ろの名詞に掛かっていない連用形（「鍵を取り、棚に置いた」の 取り）は、述語のまま
    toks = [(1, "鍵", "NOUN", 3, "obj", "鍵"), (2, "を", "ADP", 1, "case", "を"), (3, "取る", "VERB", 6, "advcl", "取り"), (4, "棚", "NOUN", 6, "obl", "棚"),
            (5, "に", "ADP", 4, "case", "に"), (6, "置く", "VERB", 0, "ROOT", "置い"), (7, "た", "AUX", 6, "aux", "た")]
    out = R.repair(toks)
    assert [p["句"] for p in R.phrases(out)] == ["鍵", "棚"] and R.predicates(out) == [3, 6]
    # 2 回目の読みは 1 回だけ: 周りの札は、1 回目の読みのまま使う（繰り返すと、(物, 他) と (他, 場所) の間を行ったり来たりする板）
    boards = dict(句=TL.teach([(["p=は"], "物"), (["p=に"], "他")], R.NP_LABELS), 述語=TL.teach([(["pos=VERB"], "他")], R.PRED_LABELS),
                  句2=TL.teach([(["c:any=0|1"], "場所"), (["c:any=0|0"], "他"), (["c:any=1|0"], "物")], R.NP_LABELS))
    rd = R.Reader(_toy_parse, boards).read_line("母「鍵は棚にある」")
    assert [(r["句"], r["一回目"], r["札"]) for r in rd["句"]] == [("鍵", "物", "他"), ("棚", "他", "場所")]


def test_reader_noplace_needs_negation():
    # 無い場所 の札は、行に打ち消しも 無 の述語も無ければ、場所 と読み直す
    boards = dict(句=TL.teach([(["pos=NOUN"], "無い場所")], R.NP_LABELS), 述語=TL.teach([(["pos=VERB"], "他")], R.PRED_LABELS))
    plain = [(1, "棚", "NOUN", 3, "obl", "棚"), (2, "、", "PUNCT", 1, "punct", "、"), (3, "見る", "VERB", 0, "ROOT", "見"), (4, "た", "AUX", 3, "aux", "た")]
    neg = plain + [(5, "けど", "SCONJ", 3, "mark", "けど"), (6, "無い", "AUX", 3, "aux", "無い")]
    for toks, want in ((plain, "場所"), (neg, "無い場所")):
        rd = R.Reader(lambda text, sents=False, toks=toks: list(toks), boards).read_line("母「…」")
        assert [(r["句"], r["札"]) for r in rd["句"]] == [("棚", want)] and rd["問い"] == [False]


def test_reader_readings_and_expectation():
    # 読みの欄を持つ語（8 欄）は、板に読みで渡す: 動詞・形容詞・助動詞は見出し語の読み、ほかは表の形の読み。読みの欄が無ければ、見出し語
    assert R._w((1, "覗く", "VERB", 0, "ROOT", "覗い", "のぞい", "のぞく")) == "のぞく" == R._w((1, "のぞく", "VERB", 0, "ROOT", "のぞい", "のぞい", "のぞく"))
    assert R._w((1, "鞄", "NOUN", 0, "ROOT", "鞄", "かばん", "かばん")) == "かばん" and R._w((1, "覗く", "VERB", 0, "ROOT", "覗い")) == "覗く"
    assert R._ws((1, "済む", "VERB", 0, "ROOT", "済み", "すみ", "すむ")) == "すみ" and R._ws((1, "済む", "VERB", 0, "ROOT", "済み")) == "済み"
    # 場所の名の、表の形の含み合い（語の切り方が行ごとに違った時）。短い方は 2 字以上
    assert R.inside_text("トイレの掃除用具入れ", "掃除用") and R.inside_text("奥", "奥") is False and not R.inside_text("トイレの掃除用具入れ", "具")
    assert not R.inside_text("玄関の棚", "机の上")
    # 期待: 待っている場所の名に当たる句は、物 と読まない（聞き返している物の名に当たる句は、そのまま）
    boards = dict(句=TL.teach([(["pos=NOUN"], "物")], R.NP_LABELS), 述語=TL.teach([(["pos=VERB"], "他")], R.PRED_LABELS))
    toks = [(1, "棚", "NOUN", 3, "obl", "棚"), (2, "、", "PUNCT", 1, "punct", "、"), (3, "見る", "VERB", 0, "ROOT", "見"), (4, "た", "AUX", 3, "aux", "た")]
    reader = R.Reader(lambda text, sents=False: list(toks), boards)
    assert [r["札"] for r in reader.read_line("母「…」")["句"]] == ["物"]
    assert [r["札"] for r in reader.read_line("母「…」", [["玄関", "棚"]], ["鍵"])["句"]] != ["物"]
    assert [r["札"] for r in reader.read_line("母「…」", [["玄関", "机"]], ["鍵"])["句"]] == ["物"]
    assert [r["札"] for r in reader.read_line("母「…」", [["玄関", "棚"]], ["棚"])["句"]] == ["物"]


# ---- 核の判断（代わりの読み手） ----

def _np(text, label, at):
    key = sorted(R.fold(x) for x in text.split("の"))
    return dict(句=text, 鍵=key, 札=label, 文=0, 頭=at, 品詞="NOUN", 頭の語=text.split("の")[-1], 読み直し=False)


class FakeReader:
    """行 = 「話者|物|在る場所,…|無い場所,…|述語の札,…|？」。頭に ~ を付けた句は、札が付かなかった句（他）。終わりの欄が ？ なら、問いの形の文。問い = 「物はどこ」。"""

    def read_line(self, line, places=(), thing=None):
        who, thing, plus, minus, preds, ask = (line.split("|") + ["", "", "", "", ""])[:6]
        rows, at = [], 0
        for text, label in [(thing, "物")] + [(x, "場所") for x in plus.split(",")] + [(x, "無い場所") for x in minus.split(",")]:
            if text:
                at += 1
                rows.append(_np(text[1:], "他", at) if text.startswith("~") else _np(text, label, at))
        return dict(話者=who or None, 発話=line, 句=rows, 述語=[dict(語=p, 札=p) for p in preds.split(",") if p], 行い="他", 問い=[ask == "？"])

    def read_question(self, text):
        thing = text.replace("はどこ", "")
        return dict(場所の問い=text.endswith("どこ"), 物=dict(句=thing, 鍵=sorted(R.fold(x) for x in thing.split("の"))))


def _run(days):
    core, mind, out = C2.Core(reader=FakeReader()), C2.new(), []
    for steps in days:
        mind, replies = core.day(mind, [{"問い": s[1:]} if s.startswith("？") else {"行": s} for s in steps])
        out.append(replies)
    return mind, out


def test_core_split_askback_confirm_experience_and_lean():
    mind, out = _run([["母|鍵|玄関の棚", "兄|鍵|机の引き出し", "？鍵はどこ", "母|||　|有", "？鍵はどこ"],
                      ["母|傘|車の中", "兄|傘|物置", "？傘はどこ"]])
    q1, q2 = out[0]
    assert q1["種類"] == "保留" and q1["聞き返し"] == C2.ASK_BACK.format(物="鍵") and q1["根拠"] == {"玄関の棚": ["母"], "机の引き出し": ["兄"]}
    assert q2["種類"] == "回答" and q2["回答"] == "玄関の棚" and q2["聞き返し"] is None          # 確かめた票が 1 か所だけ
    assert [(e["出どころ"], e["結果"]) for e in mind["経験"]] == [("母", "支持"), ("兄", "反証")]
    q3 = out[1][0]
    assert q3["種類"] == "仮の答え" and q3["返事"] == "たぶん 車の中" and q3["聞き返し"]            # 前の日に当たった人の側に傾く。聞き返しもする


def test_core_without_reply_stays_hold_and_no_lean():
    mind, out = _run([["母|鍵|玄関の棚", "兄|鍵|机の引き出し", "？鍵はどこ", "？鍵はどこ"], ["母|傘|車の中", "兄|傘|物置", "？傘はどこ"]])
    assert [r["種類"] for r in out[0]] == ["保留", "保留"] and out[0][1]["聞き返し"] is None        # 聞き返しは 1 度だけ
    assert mind["経験"] == [] and out[1][0]["種類"] == "保留"


def test_core_withdraw_and_refute():
    _, out = _run([["母|鍵|玄関の棚", "兄|鍵|机の引き出し", "？鍵はどこ", "兄||||取", "？鍵はどこ"]])
    assert out[0][1]["回答"] == "玄関の棚"                                                         # 片方が引っ込めて、残りが 1 か所
    _, out = _run([["母|鍵|玄関の棚", "兄|鍵|机の引き出し", "？鍵はどこ", "父|||机の引き出し|有,無", "？鍵はどこ"]])
    assert out[0][1]["回答"] == "玄関の棚" and out[0][1]["根拠"] == {"玄関の棚": ["母"]}             # 見に行って無かった場所の票は、取り下げ
    _, out = _run([["母|鍵|玄関の棚", "兄|鍵|机の引き出し", "？鍵はどこ", "母|||　|有", "兄|||　|有", "？鍵はどこ"]])
    assert out[0][1]["種類"] == "保留"                                                             # 両方が確かめたと言えば、決めない


def test_core_before_askback_nothing_settles():
    _, out = _run([["母|鍵|玄関の棚|　|有", "兄|鍵|机の引き出し", "兄||||取", "？鍵はどこ"]])
    assert out[0][0]["種類"] == "保留" and out[0][0]["根拠"] == {"玄関の棚": ["母"], "机の引き出し": ["兄"]}   # 聞き返しの前は、確かめも取り下げも数えない


def test_core_same_place_short_name_part_and_restating():
    _, out = _run([["母|鍵|玄関の棚", "兄|鍵|棚", "？鍵はどこ"]])
    assert out[0][0]["種類"] == "回答" and out[0][0]["根拠"] == {"玄関の棚": ["母", "兄"]}           # 「棚」は「玄関の棚」と同じ
    _, out = _run([["母|鍵|車庫の棚", "兄|鍵|物置", "？鍵はどこ", "母||車庫,棚の二段目||有", "？鍵はどこ"]])
    assert out[0][1]["回答"] == "車庫の棚"                                                         # 言い足しは、同じ場所
    _, out = _run([["母|鍵|玄関の棚", "母|鍵|机の引き出し", "？鍵はどこ"]])
    assert out[0][0]["回答"] == "机の引き出し"                                                     # 同じ人の言い直しは、後の方


def test_core_after_askback_new_places_and_cut_names():
    both = {"玄関の棚": ["母"], "机の引き出し": ["兄"]}
    _, out = _run([["母|鍵|玄関の棚", "兄|鍵|机の引き出し", "？鍵はどこ", "先生||席", "？鍵はどこ"]])
    assert out[0][1]["根拠"] == both                                                               # 聞き返しの後、物の名を言わない行からは、新しい場所を作らない
    _, out = _run([["母|鍵|玄関の棚", "兄|鍵|机の引き出し", "先生||席", "？鍵はどこ"]])
    assert out[0][0]["根拠"] == dict(both, 席=["先生"])                                            # 聞き返しの前は、今まで通り
    _, out = _run([["母|鍵|玄関の棚", "兄|鍵|机の引き出し", "？鍵はどこ", "先生|鍵|車の中", "？鍵はどこ"]])
    assert out[0][1]["根拠"] == dict(both, 車の中=["先生"])                                        # 物の名を言えば、聞き返しの後でも、新しい場所として覚える
    _, out = _run([["母|鍵|玄関の棚", "兄|鍵|机の引き出し", "？鍵はどこ", "兄|鍵|物置||取", "？鍵はどこ"]])
    assert out[0][1]["回答"] == "玄関の棚" and out[0][1]["根拠"] == {"玄関の棚": ["母"]}             # 取り下げの行では、物の名が在っても、新しい場所を作らない
    _, out = _run([["母|モップ|裏口の外", "兄|モップ|トイレの掃除用具入れ", "？モップはどこ", "兄||掃除用,具||有", "？モップはどこ"]])
    assert out[0][1]["回答"] == "トイレの掃除用具入れ"                                             # 語の切り方が変わった場所の名は、表の形の含み合いで当てる

    class Seen(FakeReader):
        calls = []

        def read_line(self, line, places=(), thing=None):
            Seen.calls.append((line.split("|")[0], sorted("".join(k) for k in places), thing))
            return FakeReader.read_line(self, line)
    core = C2.Core(reader=Seen())
    core.day(C2.new(), [{"行": "母|鍵|棚"}, {"行": "兄|鍵|机"}, {"問い": "鍵はどこ"}, {"行": "母|||　|有"}])
    assert Seen.calls == [("母", [], None), ("兄", [], None), ("母", ["机", "棚"], ["鍵"])]          # 聞き返しの後の行だけ、割れている場所の名と物の名を、読みに渡す


def test_core_unread_report_and_orphan_place():
    _, out = _run([["母|鍵|玄関の棚", "兄|鍵", "？鍵はどこ"]])
    assert out[0][0]["種類"] == "保留" and C2.UNREAD in out[0][0]["根拠"]                           # 場所を読めなかった報告が在れば、黙って答えない
    _, out = _run([["兄|鍵", "？鍵はどこ"]])
    assert out[0][0]["種類"] == "保留" and out[0][0]["聞き返し"] == C2.ASK_AGAIN.format(物="鍵")
    _, out = _run([["母||玄関の棚", "兄|鍵|机の引き出し", "？鍵はどこ"]])
    assert out[0][0]["種類"] == "保留" and out[0][0]["根拠"] == {"机の引き出し": ["兄"], "玄関の棚": ["母"]}   # 物の名が出る前の場所は、次に出た物に付く
    _, out = _run([["母||玄関の棚", "？鍵はどこ"]])
    assert out[0][0]["回答"] == "玄関の棚"


def test_core_short_thing_name_unlabelled_mentions_and_deny():
    _, out = _run([["母|下足札の束|番台の引き出し", "兄|札|ボイラー室の机", "？下足札の束はどこ"]])
    assert out[0][0]["種類"] == "保留" and out[0][0]["根拠"] == {"番台の引き出し": ["母"], "ボイラー室の机": ["兄"]}   # 「札」は「下足札の束」の縮めた言い方
    _, out = _run([["母|鍵|玄関の棚", "兄|~鍵", "？鍵はどこ"]])
    assert out[0][0]["種類"] == "保留" and C2.UNREAD in out[0][0]["根拠"]                           # 札が付かなくても、既に出た物の名が出て場所を読めなければ、読めなかった報告
    _, out = _run([["母|鍵|玄関の棚", "兄|~鍵||||？", "？鍵はどこ"]])
    assert out[0][0]["回答"] == "玄関の棚"                                                         # 問いの形の文の中の物の名は、報告に数えない
    _, out = _run([["母|鍵|玄関の棚", "兄|鍵|机の引き出し", "父|~鍵|~玄関の棚||有", "？鍵はどこ"]])
    assert out[0][0]["根拠"] == {"玄関の棚": ["母", "父"], "机の引き出し": ["兄"]}                   # 札の付かなかった句が、既に出た場所の名で、有 の述語が在る行
    _, out = _run([["母|鍵|玄関の棚", "兄|鍵|机の引き出し", "？鍵はどこ", "兄||机の引き出し||有,無", "？鍵はどこ"]])
    assert out[0][1]["回答"] == "玄関の棚"                                                         # 場所の札でも、無 の述語が在って割れている場所が 1 つだけ出た行は、無いと言われたと読む


def test_core_no_report_and_not_where():
    _, out = _run([["母|鍵|玄関の棚", "？傘はどこ", "？鍵は何"]])
    assert out[0][0]["種類"] == "保留" and out[0][0]["保留の理由"] == C2.NONE_WHY and out[0][0]["返事"] == C2.DUNNO
    assert out[0][1]["保留の理由"] == C2.NOT_WHERE


def test_core_vessel_agrees_with_ledger():
    _, out = _run([["母|鍵|玄関の棚", "兄|鍵|机の引き出し", "父|鍵|机の引き出し", "？鍵はどこ", "兄||||取", "父|||机の引き出し|有,無", "母|||　|有", "？鍵はどこ"]])
    assert all(r["記録"]["見張り"] is None for r in out[0])                                        # 器から読んだ票と、控えが食い違わない
    assert out[0][1]["回答"] == "玄関の棚"


# ---- 物語の採点 ----

def _fake_parse(text, sents=False):
    """「甲の乙」→ 名詞が「の」で掛かる語の並び。"""
    parts, toks = text.split("の"), []
    for k, w in enumerate(parts):
        last = k == len(parts) - 1
        toks.append((len(toks) + 1, w, "NOUN", 0 if last else 2 * len(parts) - 1, "ROOT" if last else "nmod", w))
        if not last:
            toks.append((len(toks) + 1, "の", "ADP", len(toks), "case", "の"))
    return [toks] if sents else toks


STORY = """# 題: 試し
母「鍵は玄関の棚」
兄「鍵は机の引き出し」
？鍵はどこにありますか
＞母「見た」
？鍵はどこにありますか
/翌日
母「傘は車の中」
兄「傘は物置」
？傘はどこにありますか
"""
R1 = {"玄関の棚": ["母"], "机の引き出し": ["兄"]}
R2 = {"車の中": ["母"], "物置": ["兄"]}
GOLD = {"問い": [{"日": 1, "番": 1, "種類": "保留", "場所": None, "報告": R1}, {"日": 1, "番": 2, "種類": "回答", "場所": "玄関の棚", "報告": R1},
               {"日": 2, "番": 1, "種類": "仮の答え", "場所": "車の中", "報告": R2}],
        "経験": [{"日": 1, "物": "鍵", "当たり": ["母"], "外れ": ["兄"]}],
        "対照の問い": [{"日": 1, "番": 1, "種類": "保留", "場所": None, "報告": R1}, {"日": 1, "番": 2, "種類": "保留", "場所": None, "報告": R1},
                  {"日": 2, "番": 1, "種類": "保留", "場所": None, "報告": R2}],
        "対照の経験": []}


def _result(q12, q21, exp, c21="保留"):
    def q(d, n, kind, place, rep, back=None):
        return dict(日=d, 番=n, 種類=kind, 場所=place, 報告=rep, 聞き返し=back)
    return {"本番": {"問い": [q(1, 1, "保留", None, {"棚": ["母"], "机の引き出し": ["兄"]}, "聞き返し"), q(1, 2, *q12, R1), q(2, 1, *q21, R2)], "経験": exp},
            "対照": {"問い": [q(1, 1, "保留", None, R1, "聞き返し"), q(1, 2, "保留", None, R1), q(2, 1, c21, "車の中" if c21 != "保留" else None, R2)], "経験": []}}


def test_story_format_and_settling():
    story = S.parse_story(STORY)
    assert S.check_gold(story, GOLD) == [] and S.questions(story) == [(1, 1), (1, 2), (2, 1)]
    assert [len(d) for d in S.to_days(story)] == [5, 3] and [len(d) for d in S.to_days(story, control=True)] == [4, 3]
    assert SC.settling(GOLD)
    assert not SC.settling(dict(GOLD, 経験=[]))


def test_score_full_loop_and_misses():
    keys = SC.Keys(_fake_parse)
    assert keys.same("棚", "玄関の棚") and not keys.same("机の引き出し", "台所の引き出し")
    good = SC.score_story(keys, GOLD, _result(("回答", "棚"), ("仮の答え", "車の中"), [dict(日=1, 物="鍵", 当たり=["母"], 外れ=["兄"])]))
    assert good["一周"] and good["誤った確定"] == 0 and good["合った問い"] == 6 and good["決着する物語"]
    bad = SC.score_story(keys, GOLD, _result(("回答", "机の引き出し"), ("保留", None), []))
    assert not bad["一周"] and bad["誤った確定"] == 1                  # 人の読みと別の場所を答えた
    assert [bad["段"][k] for k in SC.STAGES] == [True, True, True, False, False, False]
    lean = SC.score_story(keys, GOLD, _result(("回答", "棚"), ("仮の答え", "車の中"), [dict(日=1, 物="鍵", 当たり=["母"], 外れ=["兄"])], c21="仮の答え"))
    assert lean["対照の仮の答え"] == 1 and not lean["段"][SC.STAGES[5]]   # 対照の版で、経験が無いのに仮の答え


def test_score_alternative_reading_and_cautious_miss(tmp_path):
    # 別の読み（alt.gold.json）が在る物語は、両方で採点して良い方を取る。書いたままの採点も並べる。保留した外れは「慎重な外れ」
    alt = dict(GOLD, 問い=[GOLD["問い"][0], dict(GOLD["問い"][1], 種類="保留", 場所=None), dict(GOLD["問い"][2], 種類="保留", 場所=None)], 経験=[])
    story = S.parse_story(STORY)
    assert S.check_gold(story, alt) == []
    import json
    (tmp_path / "s01.txt").write_text(STORY, encoding="utf-8")
    (tmp_path / "MANIFEST.txt").write_text("指紋の一覧\n", encoding="utf-8")
    (tmp_path / "s01.gold.json").write_text(json.dumps(GOLD, ensure_ascii=False), encoding="utf-8")
    assert S.load_alt(str(tmp_path), "s01") is None
    (tmp_path / ("s01" + S.ALT)).write_text(json.dumps(alt, ensure_ascii=False), encoding="utf-8")
    assert [name for name, _, _ in S.load_dir(str(tmp_path))] == ["s01"]                            # 指紋の一覧と別の読みは、台本に数えない
    held = _result(("保留", None), ("保留", None), [])
    sc = SC.score(str(tmp_path), {"物語": {"s01": held}}, _fake_parse)
    assert sc["まとめ"]["別の読みが在る物語"] == ["s01"] and sc["まとめ"]["別の読みで採った物語"] == ["s01"]
    assert sc["物語"]["s01"]["一周"] and sc["まとめ"]["合った問い"] == 6
    strict = sc["書いたまま"]
    assert (strict["合った問い"], strict["慎重な外れ"], strict["誤った確定"], strict["そのほかの外れ"]) == (4, 2, 0, 0) and not sc["物語の書いたまま"]["s01"]["一周"]
    good = _result(("回答", "棚"), ("仮の答え", "車の中"), [dict(日=1, 物="鍵", 当たり=["母"], 外れ=["兄"])])
    sc = SC.score(str(tmp_path), {"物語": {"s01": good}}, _fake_parse)
    assert sc["まとめ"]["別の読みで採った物語"] == [] and sc["物語"]["s01"]["読み"] == "人の読み" and sc["まとめ"]["決着する物語の一周"] == 1


# ---- 物語と人の読みから覚える（道 8） ----

TOY = {"鍵": "NOUN", "傘": "NOUN", "棚": "NOUN", "机": "NOUN", "箱": "NOUN", "玄関": "NOUN", "勘違い": "NOUN", "どこ": "PRON", "は": "ADP", "に": "ADP", "を": "ADP",
       "の": "ADP", "ある": "VERB", "あっ": "VERB", "見": "VERB", "無かっ": "ADJ", "た": "AUX", "だ": "AUX", "。": "PUNCT", "、": "PUNCT"}
TOY_LEMMA = {"あっ": "ある", "見": "見る", "無かっ": "無い"}


def _toy_parse(text, sents=False):
    """小さな解析の口: 語の表で切る。名詞は、「の」が付けば次の名詞に、ほかは文の終わりの述語（無ければ終わりの名詞）に掛ける。"""
    words, i = [], 0
    while i < len(text):
        w = next(w for w in sorted(TOY, key=len, reverse=True) if text.startswith(w, i))
        words.append(w)
        i += len(w)
    pos = [TOY[w] for w in words]
    nouns = [k for k, x in enumerate(pos) if x in ("NOUN", "PRON")]
    root = ([k for k, x in enumerate(pos) if x in ("VERB", "ADJ")] or nouns)[-1]
    toks = []
    for k, (w, x) in enumerate(zip(words, pos)):
        nxt = words[k + 1] if k + 1 < len(words) else ""
        later = [n for n in nouns if n > k]
        if k == root:
            head, dep = 0, "ROOT"
        elif x in ("NOUN", "PRON"):
            head, dep = (later[0] + 1, "nmod") if nxt == "の" and later else (root + 1, "nsubj" if nxt == "は" else "obl")
        elif x == "ADP" or w == "だ":
            head, dep = k, "case" if x == "ADP" else "cop"           # 前の語に付く
        else:
            head, dep = root + 1, {"AUX": "aux", "PUNCT": "punct"}.get(x, "advcl")
        toks.append((k + 1, TOY_LEMMA.get(w, w), x, head, dep, w))
    return [toks] if sents else toks


TOY_TEACH = [("t", 1, "他", "父「{傘}は[箱]にある」"), ("t", 2, "他", "父「{鍵}は[玄関の机]にある」"), ("t", 3, "有った", "父「[箱]を〈見〉た。あった」"),
             ("t", 4, "無かった", "父「(机)を〈見〉た。《無かっ》た」"), ("t", 5, "取り下げ", "父「【勘違い】だ」")]
TOY_STORY = """母「鍵は棚にある」
兄「鍵は机にある」
？鍵はどこにある
＞母「棚を見た。あった」
？鍵はどこにある
/翌日
母「傘は玄関の棚にある」
兄「傘は箱にある」
？傘はどこにある
＞兄「箱を見た。無かった」
？傘はどこにある
"""
T1, T2 = {"棚": ["母"], "机": ["兄"]}, {"玄関の棚": ["母"], "箱": ["兄"]}
TOY_GOLD = {"問い": [{"日": 1, "番": 1, "種類": "保留", "場所": None, "報告": T1}, {"日": 1, "番": 2, "種類": "回答", "場所": "棚", "報告": T1},
                   {"日": 2, "番": 1, "種類": "仮の答え", "場所": "玄関の棚", "報告": T2}, {"日": 2, "番": 2, "種類": "回答", "場所": "玄関の棚", "報告": {"玄関の棚": ["母"]}}],
            "経験": [{"日": 1, "物": "鍵", "当たり": ["母"], "外れ": ["兄"]}, {"日": 2, "物": "傘", "当たり": ["母"], "外れ": ["兄"]}],
            "対照の問い": [{"日": 1, "番": 1, "種類": "保留", "場所": None, "報告": T1}, {"日": 1, "番": 2, "種類": "保留", "場所": None, "報告": T1},
                      {"日": 2, "番": 1, "種類": "保留", "場所": None, "報告": T2}, {"日": 2, "番": 2, "種類": "保留", "場所": None, "報告": T2}],
            "対照の経験": []}


def _toy_reader():
    boards, bad = TE.build_boards(R.Reader(_toy_parse, None), TOY_TEACH)
    assert bad == []
    return R.Reader(_toy_parse, boards)


def test_learn_small_parts():
    assert (LN.near(["棚"], ["棚"]), LN.near(["棚"], ["玄関", "棚"]), LN.near(["棚"], ["机"]), LN.near([], ["棚"])) == (3, 2, 0, 0)
    q1, q2 = dict(種類="保留", 場所=None, 報告={"棚": ["母"], "机": ["兄"]}), dict(種類="回答", 場所="棚", 報告={"棚": ["母"], "机": ["兄"]})
    # 区切りが 1 行で、答えが出ていなかった問いの答えが S の場所に成り、消えた場所が無い → 有った。2 行の区切りでは決まらない
    assert LN.reply_acts(True, q1, q2, "棚", "棚", [], False, True) == ("有った",) and LN.reply_acts(False, q1, q2, "棚", "棚", [], False, True) is None
    assert LN.reply_acts(True, q1, q1, "棚", "棚", [], False, False) == ("他",) and LN.reply_acts(False, q1, q1, "棚", "棚", [], False, False) is None
    # S の報告が消えた → 無かった か 取り下げ。前にも次にも居ない S が、消えた場所の名を言った → 無かった
    q3 = dict(種類="回答", 場所="棚", 報告={"棚": ["母"]})
    assert LN.reply_acts(False, q1, q3, "机", None, [["机"]], True, False) == ("無かった", "取り下げ")
    assert LN.reply_acts(True, q1, q3, None, None, [["机"]], True, False) == ("無かった",) and LN.reply_acts(True, q1, q3, None, None, [["机"]], False, False) is None
    assert LN.reply_acts(True, None, q2, None, "棚", [], False, True) is None
    # 打ち消しは、句から掛かる先をたどった語か、次の文の根に在る時だけ
    rd = _toy_reader()
    shapes = rd.shapes("箱を見た。無かった")
    assert LN.denied(shapes, 0, shapes[0][1][0]) and not LN.denied(rd.shapes("箱を見た。あった"), 0, shapes[0][1][0])
    assert LN.mentions(rd, "玄関の棚を見た", ["棚"]) and not LN.mentions(rd, "机を見た", ["棚"])


def test_learn_story_lines_and_boards(tmp_path):
    rd = _toy_reader()
    story = S.parse_story(TOY_STORY)
    assert S.check_gold(story, TOY_GOLD) == []
    lines = LN.learn_story(rd, story, TOY_GOLD)
    assert lines == [("報告", "句", "母「{鍵}は[棚]にある」"), ("報告", "句", "兄「{鍵}は[机]にある」"), ("返事", "有った", "母「[棚]を〈見〉た。あった」"),
                     ("報告", "句", "母「{傘}は[玄関の棚]にある」"), ("報告", "句", "兄「{傘}は[箱]にある」"), ("返事", "無かった", "兄「(箱)を〈見〉た。《無かっ》た」")]
    assert [x[1] for x in LN.learn_story(rd, story, TOY_GOLD, with_acts=False)] == ["句"] * 6          # 述語の札を教えない形
    assert [x[0] for x in LN.learn_story(rd, story, TOY_GOLD, kinds=("報告",))] == ["報告"] * 4
    # 次の問いの報告に S が居ない報告の行、印の字を含む発話は、書き出さない
    gold = dict(TOY_GOLD, 問い=[dict(q, 報告={p: w for p, w in q["報告"].items() if w != ["兄"]}) for q in TOY_GOLD["問い"]])
    assert [x[2][0] for x in LN.learn_story(rd, story, gold, kinds=("報告",))] == ["母", "母"]
    assert LN.mark_line(rd, "母", "鍵は[棚]にある", lambda k, ph, f, shapes: "他") is None
    # 板を作る: 覚えた行のうち、行いの欄が「句」の行は、句の例にだけ入る（述語の例には入らない）
    learned = LN.as_rows([("甲/s01 " + kind, col, line) for kind, col, line in lines])
    base, _ = TE.build_boards(R.Reader(_toy_parse, None), TOY_TEACH)
    boards, bad = TE.build_boards(R.Reader(_toy_parse, None), TOY_TEACH, learned)
    assert bad == [] and boards["元"]["覚えた行の数"] == 6 and base["元"]["覚えた行の数"] == 0
    assert boards["元"]["句の例の数"] == base["元"]["句の例の数"] + 10 and boards["元"]["述語の例の数"] == base["元"]["述語の例の数"] + 4
    # 束を 1 つずつ外す: 外した束は、板を作るのに使わない
    for tag in ("甲", "乙"):
        os.makedirs(tmp_path / tag)
        (tmp_path / tag / "s01.txt").write_text(TOY_STORY, encoding="utf-8")
        (tmp_path / tag / "s01.gold.json").write_text(json.dumps(TOY_GOLD, ensure_ascii=False), encoding="utf-8")
    folders = [str(tmp_path / "甲"), str(tmp_path / "乙")]
    row = LB.one(LB.memo_parse(_toy_parse), None, TOY_TEACH, base, folders, folders[0], keep=str(tmp_path / "out"))
    assert (row["覚えた行"], row["物語の数"], row["問いの数"], row["合わなかった印"]) == (6, 1, 8, 0) and os.path.exists(tmp_path / "out" / "甲_boards.json")
    plain = LB.one(LB.memo_parse(_toy_parse), None, TOY_TEACH, base, folders, folders[0], learn=False)
    assert plain["覚えた行"] == 0 and plain["問いの数"] == 8


def test_bot_cli_knows_core2_and_tells_experience():
    """話しかける道具（tools/kotoyui_bot_cli.py）が、核「循環2」を名で足せる。経験は、人ごとの数で見せる。"""
    import kotoyui_bot as B
    import kotoyui_bot_cli as CLI

    class Reader(FakeReader):
        def read_question(self, text):
            return FakeReader.read_question(self, text.rstrip("？"))

    B.CORES.pop("循環2", None)
    assert CLI.ensure_core("循環2") and B.CORES["循環2"] is C2.Core
    assert not CLI.ensure_core("循環2") and not CLI.ensure_core("循環") and not CLI.ensure_core("知らない名")
    bot = B.Bot(core="循環2", parse=_fake_parse)
    bot.core.reader = Reader()
    for line in ("母|鍵|玄関の棚", "兄|鍵|机の引き出し"):
        assert CLI.step(bot, line, []) is None
    log = []
    out = CLI.step(bot, "鍵はどこ？", log)
    assert "話が分かれています" in out and "保留" in out and "候補 1" in out and log[0]["種類"] == "保留"
    bot.say("母|||　|有")
    assert CLI.step(bot, "鍵はどこ？", log).startswith("BOT> 玄関の棚") and log[1]["種類"] == "回答"
    assert CLI.step(bot, "/状態", log) == "（今日の行 3、経験 母（支持 1）、兄（反証 1））"
    assert CLI.tell_experience([]) == "無し"
