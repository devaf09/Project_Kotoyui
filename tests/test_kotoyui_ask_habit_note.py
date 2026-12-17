"""習慣の当てはめの候補の診断の道具の形のテスト（解析は使わない。控えと読みは手で組む。材料の文は持たない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_habit_note_run as G  # noqa: E402


def pred(verb, noun, how="obj"):
    return dict(位置=1, 原形=verb, 名詞=[dict(位置=0, 句=noun, 係り方=how, 助詞="を")])


def habit(row, verb, place):
    return dict(行=row, 述語=[pred("置く", "総称")], 言及=[dict(位置=2, 句="総称", 修飾=[dict(位置=1, 原形=verb)])]), dict(物="総称", 先=place)


def plain(row, preds, thing=None, place=None):
    return dict(行=row, 述語=preds, 言及=[]), dict(物=thing, 先=place)


def build(*pairs):
    return [p[0] for p in pairs], [p[1] for p in pairs]


BASE = (habit(1, "干す", "場所一"), habit(2, "送る", "場所二"), plain(3, [pred("拭く", "台")]))


def test_split_and_fixed():
    assert G.split_rows("あ。い。 う。") == ["あ。", "い。", "う。"] and G.COLS == ("控えを使う", "品を見ない（対照）") and G.OBJ == "obj"


def test_pairing_flips_candidates_only_with_note():
    a = G.one(*build(*BASE, plain(4, [pred("干す", "品一")]), plain(5, [pred("送る", "品二")])), "品一", "色の品一")
    b = G.one(*build(*BASE, plain(4, [pred("送る", "品一")]), plain(5, [pred("干す", "品二")])), "品一", "色の品一")
    assert G.places(a, G.COLS[0]) == ["場所一"] and G.places(b, G.COLS[0]) == ["場所二"]
    assert G.places(a, G.COLS[1]) == G.places(b, G.COLS[1]) == ["場所一", "場所二"]
    assert [h["行"] for h in a["習慣の行"]] == [1, 2] and a["取得失敗"] == []


def test_no_borrowing_and_stated_place_kept_apart():
    d = G.one(*build(*BASE, plain(4, [pred("受け取る", "品一")]), plain(5, [pred("干す", "品二")])), "品一", "色の品一")
    assert G.places(d, G.COLS[0]) == [] and G.places(d, G.COLS[1]) == ["場所一"] and d["明示の場所"] == []
    c = G.one(*build(*BASE, plain(4, [pred("干す", "品一")]), plain(5, [pred("置く", "品一")], thing="色の品一", place="場所三")), "品一", "色の品一")
    assert G.places(c, G.COLS[0]) == ["場所一"] and c["明示の場所"] == [dict(場所="場所三", 行=5)]


def test_failures_are_reported_not_fixed():
    r = G.one(*build(*BASE, plain(4, [pred("干す", "品一", "nsubj")])), "品一", "色の品一")
    assert r["品に付いた動作"] == [] and r["目的語でない付き方"] == [[4, "干す", "品一", "nsubj"]] and "問いの品に付いた動作が 1 つも取れない" in r["取得失敗"]
    n = G.one(*build(plain(1, [pred("干す", "品一")])), None)
    assert "問いの品の控えの句が取れない" in n["取得失敗"] and "問いの品の読みの物が取れない" in n["取得失敗"] and "習慣の行が 1 つも取れない" in n["取得失敗"] and n["候補"][G.COLS[0]] == []


def test_real_note_and_read_differ_on_adjective_and_tool_pairs_like_with_like():
    """実際の控えと読みを、手で組んだ語の並びに通す（形容詞つきの品）。控えの句は形容詞を落とし、読みの物は残す。"""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
    import i49_ledger_entry as LE
    import i49zzzzz_event_note as EN
    toks = [(1, "丸い", "ADJ", 2, "acl", "丸い"), (2, "鉢", "NOUN", 4, "obj", "鉢"), (3, "を", "ADP", 2, "case", "を"), (4, "乾かす", "VERB", 0, "ROOT", "乾かす"), (5, "。", "PUNCT", 4, "punct", "。")]
    parse = lambda s, sents=False: toks  # noqa: E731
    note = EN.note(4, "手で組んだ行", parse)
    read = LE.read(toks)
    assert G.item_phrase(note) == "鉢" and read["物"] == "丸い鉢"
    hab_note, hab_read = habit(1, "乾かす", "場所一")
    r = G.one([hab_note, note], [hab_read, dict(物=read["物"], 先=read["先"])], G.item_phrase(note), read["物"])
    assert r["品に付いた動作"] == [[4, "乾かす", "鉢"]] and G.places(r, G.COLS[0]) == ["場所一"] and r["取得失敗"] == []
    assert G.item_phrase(dict(述語=[dict(原形="在る", 名詞=[dict(句="鉢", 係り方="nsubj")])])) == "鉢" and G.item_phrase(dict(述語=[])) is None
