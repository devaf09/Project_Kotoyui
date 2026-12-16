"""短い返事から時刻の語を取り戻す診断の道具の形のテスト（空の解析と、手で組んだ語だけ。本物の解析器は使わない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_reply_time_run as T  # noqa: E402


class Tok:
    def __init__(self, text, pos, tag, dep):
        self.text, self.pos_, self.tag_, self.dep_, self.children, self.head = text, pos, tag, dep, [], self


class Doc(list):
    ents = []


def fake(table):
    """手で組んだ語: {文: [(語, 品詞, 札, 掛かり方, 掛かり先の番号)]}。無い文は語 1 つ。"""
    def nlp(text):
        rows = table.get(text, [(text, "NOUN", "名詞-普通名詞-一般", "ROOT", 0)])
        toks = [Tok(*r[:4]) for r in rows]
        for t, r in zip(toks, rows):
            t.head = toks[r[4]]
            if t.head is not t:
                t.head.children.append(t)
        return Doc(toks)
    return nlp


def empty(text, sents=False):
    return []


MARKED = "名詞-普通名詞-" + T.M.MARK
HAND = {"x": [("a", "NOUN", MARKED, "ROOT", 0)],
        "y": [("a", "NOUN", MARKED, "obl", 1), ("v", "VERB", "動詞-一般", "ROOT", 1)],
        "z": [("k", "NOUN", "名詞-普通名詞-一般", "nmod", 1), ("a", "NOUN", MARKED, "ROOT", 1)]}


def test_material_fixed():
    assert len(T.REPLIES) == 8 and sum(v[3] for v in T.REPLIES.values()) == 3 and set(T.SEEN) < set(T.REPLIES)


def test_columns_on_hand_made_tokens():
    nlp = fake(HAND)
    x = T.one(nlp, empty, "x")["候補"]
    assert x["時の欄"] == [] and x["根（札を見ない）"] == ["a"] and x["根＋札"] == ["a"] and x["全部の語＋札"] == ["a"]
    y = T.one(nlp, empty, "y")["候補"]                  # 根が動詞で、札の語は句の中
    assert y["根（札を見ない）"] == ["v"] and y["根＋札"] == [] and y["全部の語＋札"] == ["a"]
    z = T.one(nlp, empty, "z")["候補"]                  # の で係る語を持つ語は、札が在っても通さない
    assert z["根（札を見ない）"] == ["a"] and z["根＋札"] == [] and z["全部の語＋札"] == []


def test_grade_separates_recover_from_risk():
    v = dict(候補={c: ["朝"] for c in T.COLS}, 宛先の板=dict(対象="籠"), 記録の読み=dict(先="朝"))
    ok = T.grade("うん、朝だよ", v)
    no = T.grade("朝じゃないよ", v)
    assert all(x["取り戻し"] and not x["誤採用のおそれ"] for x in ok["列"].values()) and ok["先が時の語に化けた"]
    assert all(x["誤採用のおそれ"] and not x["取り戻し"] for x in no["列"].values())
    assert T.grade("鉢の方は朝だよ", v)["宛先が期待と合う"] is False


def test_run_with_fake_parse_keeps_shape():
    res = T.run(fake({}), empty)
    assert set(res["返事"]) == set(T.REPLIES) and res["数え"]["止まった"] == [] and T.lines_of(res)
    assert res["数え"]["列"]["根（札を見ない）"]["数"][0] == 8 and res["数え"]["列"]["時の欄"]["数"] == [0, 0, 0]
