"""開いていない名指しを足した結び先の道具の形のテスト（選んだ値は確かめない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_unaddressed2_run as T  # noqa: E402


def test_glue_shapes():
    g = T.glue(None, ["缶"], True)
    assert g["保留"] == "選択の段の保留" and g["変わった行"] == []
    g = T.glue("籠", ["缶"], True)
    assert g["保留"].startswith("開いた問いに無い名") and g["変わった行"] == []
    g = T.glue("籠", ["缶"], False)
    assert g["保留"] is None and g["変わった行"] == ["S-籠"]


def test_run_shapes():
    r = T.run()
    assert list(r["例"]) == list(T.CASES)
    for v in r["例"].values():
        for y in v["方式"].values():
            assert y["本欄の更新"].startswith("未接続") and set(T.GLUES) <= set(y)
