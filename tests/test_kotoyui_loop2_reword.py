"""言い直しの道具（tools/kotoyui_loop2_reword.py）の確かめ。言語モデルは使わない（偽の答えで、形と名の確かめだけを見る）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import kotoyui_loop2_reword as RW  # noqa: E402

STORY = """# 題: 確かめ
星野「清掃用のトングは、売店の裏に置きました」
黒木「トングは、三番シアターの入口に立てかけてあるよ」
？清掃用のトングはどこにありますか
＞黒木「三番の入口、今通ったらあったよ」
＞星野「すみません、川村さんから聞いただけです」
？清掃用のトングはどこにありますか
"""
GOLD = {"問い": [{"日": 1, "番": 1, "種類": "保留", "場所": None, "報告": {"売店の裏": ["星野"], "三番シアターの入口": ["黒木"]}},
               {"日": 1, "番": 2, "種類": "回答", "場所": "三番シアターの入口", "報告": {"三番シアターの入口": ["黒木"]}}]}


def test_names_and_check():
    names = RW.names_of(STORY, [GOLD])
    assert {"清掃用のトング", "トング", "売店の裏", "売店", "三番シアターの入口", "三番シアター", "入口", "星野", "黒木"} <= set(names)
    assert names == sorted(names, key=lambda x: (-len(x), x))                       # 長い名が先
    old = "清掃用のトングは、売店の裏に置きました"
    assert RW.check("星野", old, "星野「売店の裏に、清掃用のトングを置いたんです」", names)[0] == "売店の裏に、清掃用のトングを置いたんです"
    new, bad, lost = RW.check("星野", old, "星野「掃除の道具は、店の裏に置いたよ」", names)
    assert new is None and bad == ["名が残っていない"] and "売店の裏" in lost and "トング" in lost
    assert RW.check("星野", old, "黒木「売店の裏に、清掃用のトングを置いたんです」", names)[1] == ["話者が違う"]
    assert RW.check("星野", old, "売店の裏に、清掃用のトングを置いたんです", names)[1] == ["形が違う"]
    assert RW.check("星野", old, "＞星野「売店の裏に、清掃用のトングを置いたんです」", names)[1] == ["形が違う"]   # 返事の印は、道具が付ける
    assert "英字が入った" in RW.check("星野", old, "星野「清掃用のトングは、売店の裏に put しました」", names)[1]
    assert "括弧が入った" in RW.check("星野", old, "星野「清掃用のトングは、売店の裏に置きました（自分で）」", names)[1]


def test_reword_story_retry_fallback_and_layout():
    asked = []

    def say(messages):
        text = messages[-1]["content"]
        asked.append(text)
        who, old = RW.UTTER.match(text.split(RW.ASK)[1].split("\n")[0]).group(2, 3)
        if "置きました" in old:                                   # 1 回目は名を落とす。2 回目（注意つき）は守る
            return f"{who}「売店の裏に、清掃用のトングを置いたんです」" if "注意" in text else f"{who}「道具は裏に置いたんです」"
        if "立てかけてあるよ" in old:                             # 2 回とも話者が違う → 元の行のまま
            return f"星野「{old}」"
        if "今通ったら" in old:                                   # 考える欄と空の行を飛ばして、最初の行を使う
            return f"<think>\n考え\n</think>\n\n{who}「今、三番の入口を通ったらあったよ」\n説明の行"
        return f"{who}「{old}」"                                   # 元と同じ文

    new, log = RW.reword_story(STORY, [GOLD], say)
    lines = new.splitlines()
    assert lines[0] == "# 題: 確かめ" and lines[3] == "？清掃用のトングはどこにありますか" and lines[6] == lines[3]   # 写すだけの行
    assert lines[1] == "星野「売店の裏に、清掃用のトングを置いたんです」"
    assert lines[2] == "黒木「トングは、三番シアターの入口に立てかけてあるよ」"
    assert lines[4] == "＞黒木「今、三番の入口を通ったらあったよ」"                                               # 返事の印は残る
    assert lines[5] == "＞星野「すみません、川村さんから聞いただけです」"
    assert [r["結果"] for r in log] == ["言い直した", "元のまま（確かめに 2 回外れた）", "言い直した", "元と同じ文"]
    assert [len(r["試み"]) for r in log] == [2, 2, 1, 1] and [r["返事の行"] for r in log] == [False, False, True, True]
    assert "＞" not in asked[0].split(RW.ASK)[0] and "# 題" not in asked[0]                                      # 台本を見せる時は、印と覚え書きを外す
    assert "注意: 話者は「星野」のまま" in asked[1] and "清掃用のトング" in asked[1].split("注意")[1]
