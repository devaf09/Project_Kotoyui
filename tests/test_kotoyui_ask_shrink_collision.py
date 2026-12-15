"""先の縮みの衝突の道具の形のテスト（解析器なし）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_shrink_collision_run as T  # noqa: E402


def test_things():
    assert T.things(["本", None]) == ["本"]
    assert T.things(dict(有無="有り", 物=["本", "皿"])) == ["本", "皿"]
    assert T.things("表に無い") == []


def test_shapes_with_empty_parse():
    r = T.run(lambda s: [])
    assert list(r["例"]) == ["中の対", "中を除いた対", "中の対・逆順", "中の対・物の名が不明"]
    assert r["合計"]["手"]["問い"] == 12 and r["合計"]["手"]["開くべき"] == 2
    assert r["合計"]["問いの読み"]["取りこぼし"] == 10
