"""習慣と報告の選び方の上限診断の道具の形のテスト（解析は使わない。586 節の結果と読みは手で組む。材料の文は持たない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_ask_habit_source_run as S  # noqa: E402


def res(item, habit=None, stated=None, fails=()):
    return {"問いの品の読みの物": item, "候補": {S.HN.COLS[0]: [dict(場所=habit, 習慣の行=1)] if habit else [], S.HN.COLS[1]: []},
            "明示の場所": [dict(場所=stated, 行=3)] if stated else [], "習慣の行": [dict(行=1)] if habit else [], "取得失敗": list(fails)}


EX, EV = res("品一", "場所一", "場所二"), res("品二", "場所三", "場所四")
ENDS = {"報告通り": dict(物="品一", 先="場所二"), "習慣通り": dict(物="品一", 先="場所一")}
CONFIRM = dict(物="品二", 先="場所三")


def test_fixed_names_and_adapter_shape():
    assert S.ARMS == ("経験なし", "報告通り", "習慣通り") and (S.SRC_HABIT, S.SRC_STATED) == ("習慣の行", "明示の行") and len(S.HANDED) == 5
    h = S.hold_answer(EX, 1)
    assert h["保留の内訳"] == [dict(場所="場所一", 出どころ=["習慣の行"]), dict(場所="場所二", 出どころ=["明示の行"])] and h["物の場所"]["問いの物"] == ["品一"]
    assert S.missing(EX, h) == [] and S.sources(h) == ["明示の行", "習慣の行"]
    same = S.hold_answer(res("品一", "場所一", "場所一"), 1)
    assert same["保留の内訳"] == [dict(場所="場所一", 出どころ=["習慣の行", "明示の行"])] and "2 つの場所に割れない" in S.missing(res("品一", "場所一", "場所一"), same)


def test_three_arms_follow_the_counts_only():
    """既に決まっている分の確かめ: 経験 1 件で支持の在る側が出て、直接確認も 1 件の支持・反証に成るだけ。"""
    r = {a: S.arm(a, EX, ENDS, EV, CONFIRM) for a in S.ARMS}
    assert r["経験なし"]["評価"]["経験からの候補"] is None and r["経験なし"]["評価"]["理由"] == "経験なし"
    assert r["報告通り"]["評価"]["経験からの候補"] == "場所四" and r["習慣通り"]["評価"]["経験からの候補"] == "場所三"
    assert r["報告通り"]["経験の後"]["数え"] == {"習慣の行": dict(支持=0, 反証=1), "明示の行": dict(支持=1, 反証=0)}
    assert r["経験なし"]["直接確認の後"]["評価"]["経験からの候補"] == "場所三" and r["習慣通り"]["直接確認の後"]["評価"]["経験からの候補"] == "場所三"
    assert r["報告通り"]["直接確認の後"]["評価"]["経験からの候補"] is None and r["報告通り"]["直接確認の後"]["評価"]["理由"] == "支持の多い出どころが無い"
    assert all(x["取得不能"] == [] for x in r.values())


def test_unreadable_parts_become_unmeasured_not_fixed():
    no_stated = S.arm("報告通り", EX, ENDS, res("品二", "場所三"), CONFIRM)
    assert no_stated["評価"] == S.UNMEASURED and no_stated["直接確認の後"] == S.UNMEASURED and "評価章: 明示の場所が取れない" in no_stated["取得不能"]
    bad_end = S.arm("報告通り", EX, {"報告通り": dict(物="品一", 先=None)}, EV, CONFIRM)
    assert bad_end["評価"] == S.UNMEASURED and "経験章: 結末: 場所が読めない" in bad_end["取得不能"] and "経験の後" not in bad_end
    other = S.arm("経験なし", None, ENDS, EV, dict(物="別の品", 先="場所三"))
    assert other["評価"]["理由"] == "経験なし" and other["直接確認の後"] == S.UNMEASURED and other["取得不能"] == ["直接確認: 品が章の品と合わない"]
    there = S.arm("報告通り", EX, ENDS, EV, dict(物="品二", 先="そこ"))
    assert there["評価"]["経験からの候補"] == "場所四" and there["直接確認の後"] == S.UNMEASURED and there["取得不能"] == ["直接確認: 場所が候補と合わない（読めた先: そこ）"]
    off = S.arm("報告通り", EX, {"報告通り": dict(物="品一", 先="そこ")}, EV, CONFIRM)
    assert off["評価"] == S.UNMEASURED and "経験の後" not in off


def test_confirm_as_plain_row_lands_in_stated_column_is_unmeasured():
    assert S.landed(dict(明示の場所=[dict(場所="場所三", 行=4)], 習慣の行=[]), 4)["報告と区別"] == S.UNMEASURED
    assert S.landed(dict(明示の場所=[dict(場所="場所四", 行=3)], 習慣の行=[]), 4)["入った欄"] == []


def test_item_phrase_comes_from_main_predicate_through_real_note_and_read():
    """述語が 2 つの語の並び（人が見ると、品は場所にあった の形）を実際の控えと読みに通す。品は主な述語の側から取る。"""
    import i49_ledger_entry as LE
    import i49zzzzz_event_note as EN
    toks = [(1, "職人", "NOUN", 3, "nsubj", "職人"), (2, "が", "ADP", 1, "case", "が"), (3, "見る", "VERB", 9, "advcl", "見る"), (4, "と", "SCONJ", 3, "mark", "と"),
            (5, "鉢", "NOUN", 9, "nsubj", "鉢"), (6, "は", "ADP", 5, "case", "は"), (7, "縁側", "NOUN", 9, "obl", "縁側"), (8, "に", "ADP", 7, "case", "に"),
            (9, "ある", "VERB", 0, "ROOT", "あっ"), (10, "た", "AUX", 9, "aux", "た"), (11, "。", "PUNCT", 9, "punct", "。")]
    parse = lambda s, sents=False: toks  # noqa: E731
    note, read = EN.note(0, "手で組んだ行", parse), LE.read(toks)
    assert read["主な述語"] == "ある" and read["物"] == "鉢" and read["先"] == "縁側"
    assert S.main_phrase(note, read["主な述語"]) == "鉢" and S.main_phrase(note, "無い述語") is None
