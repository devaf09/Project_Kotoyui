"""先に固定した未見の文で規則 1〜3 を比べる道具の形のテスト（解析器なし）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_unseen3_run as T  # noqa: E402


def test_shapes_with_empty_parse():
    r = T.run(lambda s: [])
    assert list(r["組"]) == ["規則1〜2", "規則1〜3"]
    t = r["組"]["規則1〜3"]["合計"]
    assert t["問い"] == 8 and t["開くべき"] == 2 and t["退行"] == 0
    assert r["規則が働いた行"] == dict(規則1=[], 規則2=[], 規則3_記録=[])
    held = r["組"]["規則1〜2"]["保留の欄"]
    assert {"行": 4, "欄": "物", "分け方": "聞き返しが要る"} in held
    assert {"行": 1, "欄": "先", "分け方": "読み直しで解ける"} in held
