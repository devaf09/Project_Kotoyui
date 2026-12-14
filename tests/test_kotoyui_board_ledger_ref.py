"""保存した語板と所在の表の参考欄の形のテスト（手作りの小さい語板。材料と保存は通さない）。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "past"), os.path.join(HERE, "..", "intervention", "past"),
                os.path.join(HERE, "..", "intervention"), os.path.join(HERE, "..", "tools")]
import kotoyui_board_ledger_ref_run as R  # noqa: E402
from i48ak_teach import made_items  # noqa: E402
from test_i48ap_ar import model  # noqa: E402


def test_board_ref_scores_two_sentences_and_ledger_rows_stay_apart():
    m = model()
    m.refresh()
    ref = R.board_ref(m, m.S, made_items, {"物": "先生", "入れ物A": "散歩"})
    assert set(ref["文"]) == {"入れ物A", "鞄"} and len(ref["文"]["鞄"]["間"]) == 3
    assert ref["収録"]["物A"] and not ref["収録"]["鞄"]
    rows = R.ledger_rows()
    assert [r["答え"] for r in rows["移動→3日目戻し"]] == ["入れ物A", None, "入れ物A", "鞄", "入れ物A"]
    assert rows["訂正→3日目戻し"][1]["結果"] == "不明"
