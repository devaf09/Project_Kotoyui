"""品名を尋ねて補う所までの続き方の道具の形のテスト（解析器なし）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_followup_run as T  # noqa: E402


def test_texts():
    assert T.TEXT["X3"] == "13日に缶に何を入れましたか"
    assert T.ASKED_TEXT == "13日に缶に何を入れましたか。品名まで知りたいです。"


def test_shapes_with_empty_parse():
    r = T.run(lambda s: [])
    assert list(r["自力"]) == ["要求なし", "文で要求", "手で要求（別枠）"]
    assert set(r["別枠"]) == set(T.REPLIES)
    b = r["別枠"]
    assert b["返事 2 無応答"]["仮の経験"] == 0 and b["返事 2 無応答"]["外に持つ"] == []
    assert b["返事 3 別の件に宛てた"]["外に持つ"][0]["理由"] == "宛先の問いが開いていない"
    # 解析器なしでは行 2 が表に無いので、訂正の対象が無く保留の訂正に成る（形だけ確かめる）
    assert b["返事 1 宛先あり・訂正"]["仮の経験"] == 1
