"""否定や複数の名の返事の結び先の道具の形のテスト（選んだ値は確かめない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_unaddressed3_run as T  # noqa: E402


def test_cases():
    assert len(T.CASES) == 6
    assert T.CASES["① 缶じゃない方"][:2] == ("缶じゃない方はボタンだよ", "籠")
    assert T.CASES["② 缶はボタンで、籠は知らない"][:2] == ("缶はボタンで、籠は知らない", "缶")
    assert T.CASES["③ 籠は知らないけど、缶はボタン"][:2] == ("籠は知らないけど、缶はボタンだよ", "缶")


def test_run_shapes():
    r = T.run()
    assert set(r["対"]) == set(r["語順"]) == set(r["他方が変わる"])
    for v in r["対"].values():
        assert set(v) == {"①", "②", "③"}
