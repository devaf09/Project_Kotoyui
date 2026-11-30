"""I49zzzk: 文だけで場面の 2 択を選ぶ比べ役（作り物の文で確かめる）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzj_scene as S  # noqa: E402
import i49zzzk_text_scene as K  # noqa: E402


def _line(text):
    return {"人物": "-", "場所": "-", "物": "-", "目標": "-", "切れ目": False, "文": text}


def _q(i, hist, good, bad, cond="寄り道"):
    flip = i % 2 == 1
    A, B = (_line(bad), _line(good)) if flip else (_line(good), _line(bad))
    return dict(問=str(i), 条件=cond, 履歴=[_line(t) for t in hist], 候補=dict(A=A, B=B), 正解="B" if flip else "A")


def _world(n=20):
    qs = []
    for i in range(n):
        a, b = f"あか{i}いろの部屋で本{i}を読む", f"みど{i}りの庭で花{i}を植える"
        qs.append(_q(i, [a, a, b, b, f"あか{i}いろの部屋へ戻ろう"], a + "続き", b + "続き"))
    return qs


def test_cos_and_grams():
    g = K.grams("あいう えお")
    assert g["あい"] == 1 and g["うえ"] == 1                  # 空白は詰める
    assert K.cos(g, g) == 1.0 and K.cos(g, K.grams("かきく")) == 0.0 and K.cos(g, {}) == 0.0


def test_pull_prefers_newer_on_tie():
    L = [K.grams("あいう"), K.grams("かきく"), K.grams("あいう")]
    assert K.pull(K.grams("あいう"), L) == 2 and K.pull(K.grams("あいう"), []) is None


def test_detour_world():
    r = K.measure(_world())
    assert r["読み方"]["束を引く（文）"]["当たり"] == 1.0       # 合図の行から、前の同じ場面の行を引ける
    assert r["読み方"]["前の行だけ（文）"]["当たり"] == 1.0


def test_swapped_world_is_chance():
    r = K.measure(K.swapped(_world(40)))
    for n in K.NAMES:
        assert abs(r["読み方"][n]["当たり"] - 0.5) <= 0.2, n


def test_table_keeps_text(tmp_path):
    p = str(tmp_path / "t.tsv")
    S.write_items(p, _world(4))
    qs = S.read_items(p)
    assert qs[0]["履歴"][0]["文"].startswith("あか0") and qs[0]["候補"]["A"]["文"]
    assert K.measure(qs)["問の数"] == 4
