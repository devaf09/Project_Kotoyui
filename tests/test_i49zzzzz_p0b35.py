"""I49zzzzz P0-B の続き（掲示板 #361: 波が断定した会話に聞き返しを繋ぐ）の確かめ。文はリポジトリに無いので、自分で作った日誌と会話で確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b35 as P  # noqa: E402

LOGS = [dict(作業="草取り", 本文="鎌を研いで畑の草取りをした。"), dict(作業="草取り", 本文="軍手で草取りを続けた。"),
        dict(作業="棚拭き", 本文="雑巾で棚拭きをした。"), dict(作業="棚拭き", 本文="乾いた布で棚拭きを終えた。")]


def row(ID, reply, gold):
    return dict(ID=ID, 候補=["草取り", "棚拭き"], 正解対象=gold,
                発話=[("甲", "草取りはどう？", []), ("甲", "棚拭きはどう？", []), ("乙", reply, [])])


def test_ambiguous_reply_starts_askback_and_named_answers_return():
    t = P.talk(row("Xc", "終わりました。", "特定不能"), LOGS)
    assert t["最初の付け"] is None and t["聞き返しの開始"] == "部品"
    assert [x["部品が付けた作業"] for x in t["答え"]] == ["草取り", "棚拭き"]
    assert all(x["戻れた"] for x in t["答え"])
    assert t["元の問い"]["草取り"] == "草取りはどう？"


def test_attached_reply_is_marked_as_human_start_and_labels_hide_names():
    m, first = P.measure([row("Xa", "草取りは終わりました。", "草取り"), row("Xc", "草取りの件、終わりました。", "特定不能")], LOGS)
    lab = m["最初の1件"]
    assert lab["ID"] == "Xc" and lab["最初の付け"] == "作業1" and lab["記録"] == "聞き返した後の復帰だけを確認"
    assert "草取り" not in str(m) and "棚拭き" not in str(m)
    assert m["両方に通る版の全部"]["集計"]["会話"] == 1 and first["ID"] == "Xc"


def test_clear_rows_count_direct_wrong_and_askback():
    rows = [row("Xa", "草取りは終わりました。", "草取り"), row("Xb", "草取りは終わりました。", "棚拭き"),
            row("Xd", "終わりました。", "棚拭き"), row("Xc", "終わりました。", "特定不能")]
    m, notes = P.measure_clear(rows, LOGS, show=("Xd",))
    assert m["会話"] == 3 and m["集計"] == {"正しい用件に直接付いた": 1, "別の用件に付いた": 1, "聞き返した": 1}
    assert "草取り" not in str(m) and "棚拭き" not in str(m)
    assert notes[0]["ID"] == "Xd" and notes[0]["出力"] == "どちらの用件のこと？"


def test_replies_after_ask_stop_without_reasking():
    r = row("Xc", "終わりました。", "特定不能")
    out = P.replies_after_ask(r, LOGS, ["草取りの方だよ。", "畑の方だよ。"])
    assert out[0]["部品が付けた作業"] == "草取り"
    assert out[1]["部品が付けた作業"] is None and out[1]["次の出力"] == P.STOP and out[1]["質問を再び出した"] is False
