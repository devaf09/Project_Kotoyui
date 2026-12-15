"""宛先の無い返事の結び先の道具の形のテスト（解析器なし。選んだ値は確かめない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_unaddressed_run as T  # noqa: E402


def test_material():
    assert list(T.CASES) == ["① 1 件・ボタンだよ", "② 2 件・ボタンだよ", "③ 2 件・缶の方は", "④ 2 件・順を逆に・缶の方は"]
    assert T.CASES["④ 2 件・順を逆に・缶の方は"][0] == list(reversed(T.CASES["③ 2 件・缶の方は"][0]))


def test_shapes_with_empty_parse():
    r = T.run(lambda s: [])
    assert set(r["例"]) == set(T.CASES)
    for v in r["例"].values():
        assert list(v["方式"]) == list(T.METHODS)
        for y in v["方式"].values():
            assert y["選択"] in (None, "缶", "籠") and "X3" in y["後"]
