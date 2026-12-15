"""欠けた欄の聞き返しの台本の形のテスト。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_field_script_run as T  # noqa: E402


def test_shapes():
    r = T.run()["例"]
    assert r["A"]["前"]["物A"] == r["A"]["後"]["物A"]
    assert r["A"]["後"]["物N"]["答え"] == "入れ物A" and r["A"]["後"]["仮の経験"] == 1
    assert r["A・再送"]["後"]["件数"]["再提示"] == 1 and r["A・再送"]["後"]["仮の経験"] == 1
    assert r["対照・返事なし"]["後"]["物N"]["結果"] == "不明" and r["対照・返事なし"]["後"]["仮の経験"] == 0
    assert r["対照・再読だけで閉じる"]["後"]["仮の経験"] == 0 and r["対照・再読だけで閉じる"]["後"]["物N"]["答え"] == "入れ物A"
    b = r["B"]
    assert b["食い違いの後"]["物A"] == b["前"]["物A"]
    assert b["訂正の後"]["物A"]["答え"] == "鞄" and b["訂正の後"]["物A"]["言い方"] == "最後の確認"
    assert r["B・訂正の再送"]["訂正の後"]["件数"]["再提示"] == 1
