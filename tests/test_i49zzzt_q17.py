"""I49zzzt: 研究担当の問い（Q17・Q18）を測る道具（作り物の行と問いで確かめる）。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "intervention"), os.path.join(HERE, "..", "tools")]
import i49zzzt_books as B  # noqa: E402
import i49zzzt_q17_run as Q  # noqa: E402

ROWS = [("000001", 0, 0, "学校から図書館へ歩いて、手紙を出した。"), ("000001", 0, 1, "図書館から学校へ戻って、灯台を見た。"), ("000001", 1, 2, "台所で朝顔に水をやった。"),
        ("000002", 0, 0, "汽車が裏山を越えて、港に着いた。"), ("000002", 0, 1, "港から汽車が出て、裏山へ向かった。"), ("000002", 1, 2, "雨傘を持って散歩に出た。")]


def test_extra_baselines():
    idf, words = B.FlatIdf(ROWS), B.FlatWords(ROWS)
    assert int(idf.scores(["朝顔に水"]).argmax()) == 2 and int(words.scores(["雨傘と散歩の話は？"]).argmax()) == 5
    assert words.scores(["学校と図書館"]).tolist() == [2, 2, 0, 0, 0, 0]


def test_q17_ranks_and_bands():
    table = [dict(問ID="S1", 作品ID="000001", 正解行="2", 問い="朝顔に水をやるのは？"), dict(問ID="S2", 作品ID="000002", 正解行="2", 問い="雨の道具を手に外を歩くのは？"),
             dict(問ID="S3", 作品ID="000002", 正解行="0", 問い="汽車が港に着くのは？")]
    r = Q.run_q17(ROWS, table, (512,))
    assert r["問いの数"] == 3 and len(r["検索"]) == 4 and r["検索"][0]["全体"]["問い"] == 3
    rec = r["問いごと"][0]
    assert rec["順位"]["平ら・文字 2 つ組の数え"] == 1 and rec["上位"]["平ら・文字 2 つ組の数え"][0] == "000001:2"
    assert r["問いごと"][1]["重なり"] < r["問いごと"][0]["重なり"]
    assert r["検索"][0]["重なりが少ない側"]["問い"] + r["検索"][0]["重なりが多い側"]["問い"] == 3


def test_q18_pairs_switch_only_with_order():
    table = [dict(対ID="1", 作品ID="000001", 正解行="0", 紛らわしい行="1", 型="向き", 問い="学校を出て図書館へ行くのは？"), dict(対ID="1", 作品ID="000001", 正解行="1", 紛らわしい行="0", 型="向き", 問い="図書館を出て学校へ行くのは？")]
    r = Q.run_q18(ROWS, table, (1024,))
    by = {m["検索"]: m for m in r["検索"]}
    assert by["語の順・隣の組・1024 次元"]["切り替わった対"] == 1 and by["語の順・隣の組・1024 次元"]["上"] == 2
    assert by["平ら・同じ語の数"]["同点"] == 2 and by["平ら・同じ語の数"]["切り替わった対"] == 0
    assert r["問いごと"][0]["正解"] == "000001:0" and r["対の数"] == 1
