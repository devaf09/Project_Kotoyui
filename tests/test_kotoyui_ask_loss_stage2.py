"""崩れた形の新しい文を物差しで数える道具の形のテスト（解析器なし）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_loss_stage2_run as T  # noqa: E402


def test_material():
    assert len(T.LEDGER) == len(T.ROWS) == 6
    assert len(T.ASKS) == 8 and len(T.HAND) == 10
    assert all(a[0][0] in T.HAND for a in T.ASKS)


def test_shapes_with_empty_parse():
    r = T.run(lambda s: [])
    assert r["合計"]["分母"] == 8 and r["合計"]["段0_物の名が無い"] == 1 and r["合計"]["原文で足りる分母"] == 7
    assert set(r["模擬"]) == {"模擬 段2", "模擬 4b"}
    assert r["照合"]["件数"] == 10
    assert r["特徴"][0]["行"] == 2 and r["特徴"][0]["物の名が不明として持てた"] is True


def test_hide():
    class L:
        def table(self):
            return [dict(ID="S-1"), dict(ID="S-4")]
    assert T._Hide(L(), ["S-4"]).table() == [dict(ID="S-1")]
