"""解析の口 v0.1（責任者 12/13「先に GiNZA の互換、成長して追い越す部品を作ってほしい」「1 と 2 はどんどん進めていい」）。

GiNZA をいずれ置き換える為の、互換の口と控え。この版では動きを何も変えない（中身は GiNZA のまま）。
  parse = make()                  # 既定の中身は「GiNZA」。parse(文, sents=False) → [(番号, 見出し語, UPOS, 掛かる先, 掛かり方, 表の形)]
                                  # sents=True なら文ごとの並びの並び。形は tools/i49zzzzz_shiori_run.py の make_parse と同じ。
  parse = make("名")              # register(名, 作り方) で足した中身を選ぶ。作り方() → parse。
  parse = make(YOMI)              # 「GiNZA＋読み」。上の 6 欄の後ろに、読みの欄を 2 つ足す（表の形の読み, 見出し語の読み。平仮名）。完成の道 10 の読みが使う。
  parse = make(log="控え.jsonl")  # 読んだ文と出力の組を 1 行ずつ足す（同じ文・同じ分け方は 1 回の実行で 1 度だけ）。
環境の札（引数が無い時だけ見る。どちらも無ければ今まで通り）:
  KOTOYUI_PARSER      中身の名（既定「GiNZA」）
  KOTOYUI_PARSE_LOG   控えの置き場。文の本文が入るので、リポジトリの外に置く（git に入れない）。
控えの 1 行 = {"口": 中身の名, "文": 本文, "分け": 文ごとに分けたか, "語": 出力}。これが「寄せる段階」の教材に成る。
採点（責任者 12/13: 最初は GiNZA の出力と照らして採点する形）: compare(先生の並び, 生徒の並び) → 欄ごとの一致の数。
  語の数が違えば切れ目が違うので、欄は比べずに「切れ目の違い」として数える。score(組の並び) でまとめる。
  点が上がった後で、点が下がった・離れた所は、どちらの出力が良いかを人か別の読み手（研究担当）に見てもらう。
  その食い違いが或る量から減らなくなったら「追い越しつつある」と見る（責任者の見方。まだ測っていない）。
解析の形だけでは読めなかった所の控え（MISSES）: 節の番号と型だけ（本文は入れない）。追い越す段階の的の候補。
  GiNZA の間違いと、こちらの読み方の足りなさが混ざっている。どちらかは節を見る。
確認の約束（責任者 12/13「30 コミットくらいの間隔でチェックして、忘れなければいい」）:
  CHECK_EVERY コミットごとに、控えの量・採点・食い違いを見直す。前回見た時のコミット数は LAST_CHECK。
  見直したら LAST_CHECK を書き換える。コミット数は履歴が全部有る所（PC）で数える。浅い写しでは数が合わないので、道具は数えずに断る。道具 tools/kotoyui_parser_run.py の due で、過ぎたかどうかが出る。
今できない事: 波による解析は入っていない（中身は GiNZA だけ）。候補をやわらかく持つ事も、違和感で決める事もまだ無い。
手で置いた値: CHECK_EVERY = 30。しきい値は無い。
"""
from __future__ import annotations

import json
import os

VERSION = "解析の口 v0.1"
DEFAULT = "GiNZA"
ENV_NAME, ENV_LOG = "KOTOYUI_PARSER", "KOTOYUI_PARSE_LOG"
COLUMNS = ("見出し語", "品詞", "掛かる先", "掛かり方", "表の形")
CHECK_EVERY, LAST_CHECK = 30, 1573
MISSES = [
    dict(節=265, 型="行から物の名詞が取り出せない"),
    dict(節=339, 型="時の名詞が物として取られる"),
    dict(節=341, 型="時間の「前」を場所と取り違える"),
    dict(節=342, 型="基準が省かれた位置の語と時の語が、形だけでは分けられない"),
    dict(節=353, 型="並列の文で、片方の述語に名詞が付かない"),
]

_MAKERS = {}


def register(name, make_fn):
    """中身を足す。make_fn() → parse(文, sents=False)。"""
    _MAKERS[name] = make_fn


def names():
    return sorted(_MAKERS)


def _ginza():
    import spacy
    nlp = spacy.load("ja_ginza")

    def toks(span):
        out = []
        for i, t in enumerate(span, 1):
            head = 0 if t.head.i == t.i else t.head.i - span[0].i + 1
            out.append((i, t.lemma_, t.pos_, head, t.dep_, t.text))
        return out

    def parse(text, sents=False):
        doc = nlp(text)
        return [toks(s) for s in doc.sents] if sents else toks(doc)
    return parse


register(DEFAULT, _ginza)


def _ginza_yomi():
    """GiNZA の出力に、読みの欄を 2 つ足した口（完成の道 10）。parse(文) → [(番号, 見出し語, UPOS, 掛かる先, 掛かり方, 表の形, 表の形の読み, 見出し語の読み)]。
    読みは平仮名。漢字で書いた語と、かなで書いた語（覗く・のぞく、鞄・かばん）を、同じ語として見る為の欄。初めの 6 欄は、既定の口と同じ。
    表の形の読み = GiNZA（SudachiPy）がその文の中で付けた読み。見出し語の読み = 見出し語を、同じ辞書で 1 語として引いた読み（同じ見出し語は 1 度だけ引く）。"""
    import spacy
    nlp = spacy.load("ja_ginza")
    sudachi = nlp.tokenizer.tokenizer
    memo = {}

    def hira(s):
        return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)

    def yomi(word):
        if word not in memo:
            memo[word] = hira("".join(m.reading_form() for m in sudachi.tokenize(word))) if word.strip() else word
        return memo[word]

    def toks(span):
        out = []
        for i, t in enumerate(span, 1):
            head = 0 if t.head.i == t.i else t.head.i - span[0].i + 1
            out.append((i, t.lemma_, t.pos_, head, t.dep_, t.text, hira("".join(t.morph.get("Reading")) or t.text), yomi(t.lemma_)))
        return out

    def parse(text, sents=False):
        doc = nlp(text)
        return [toks(s) for s in doc.sents] if sents else toks(doc)
    return parse


YOMI = "GiNZA＋読み"
register(YOMI, _ginza_yomi)


def logged(parse, path, name):
    """parse を包み、文と出力の組を path に足す。出力は変えない。"""
    seen = set()

    def wrapped(text, sents=False):
        out = parse(text, sents=sents) if sents else parse(text)
        if (text, bool(sents)) not in seen:
            seen.add((text, bool(sents)))
            with open(path, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps({"口": name, "文": text, "分け": bool(sents), "語": out}, ensure_ascii=False) + "\n")
        return out
    return wrapped


def make(name=None, log=None):
    """互換の口。name と log が無ければ環境の札を見る。札も無ければ GiNZA、控え無し（今まで通り）。log="" なら札が有っても控えない。"""
    name = name or os.environ.get(ENV_NAME) or DEFAULT
    assert name in _MAKERS, "知らない中身: %s（有る物: %s）" % (name, "、".join(names()))
    parse = _MAKERS[name]()
    if log is None:
        log = os.environ.get(ENV_LOG)
    return logged(parse, log, name) if log else parse


def read_log(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def compare(teacher, student):
    """1 文の並びどうしを比べる。→ {語, 切れ目の違い, 一致: {欄: 数}, 全欄: 全部の欄が合った語の数}。"""
    teacher, student = [tuple(x) for x in teacher], [tuple(x) for x in student]
    if len(teacher) != len(student) or any(a[5] != b[5] for a, b in zip(teacher, student)):
        return dict(語=len(teacher), 切れ目の違い=True, 一致={c: 0 for c in COLUMNS}, 全欄=0)
    hit = {c: sum(a[k] == b[k] for a, b in zip(teacher, student)) for k, c in enumerate(COLUMNS, 1)}
    return dict(語=len(teacher), 切れ目の違い=False, 一致=hit, 全欄=sum(a[1:] == b[1:] for a, b in zip(teacher, student)))


def score(pairs):
    """[(先生の並び, 生徒の並び)] → 合計。割合は出さない（数だけ。読むのは人）。"""
    tot = dict(文=0, 語=0, 切れ目の違う文=0, 一致={c: 0 for c in COLUMNS}, 全欄=0, 全部合った文=0)
    for t, s in pairs:
        r = compare(t, s)
        tot["文"] += 1
        tot["語"] += r["語"]
        tot["切れ目の違う文"] += r["切れ目の違い"]
        tot["全欄"] += r["全欄"]
        tot["全部合った文"] += (not r["切れ目の違い"]) and r["全欄"] == r["語"]
        for c in COLUMNS:
            tot["一致"][c] += r["一致"][c]
    return tot


def due(commits):
    """今のコミット数 → 見直しの時期か。"""
    return dict(今=commits, 前回=LAST_CHECK, 間隔=CHECK_EVERY, 過ぎた=commits - LAST_CHECK >= CHECK_EVERY)
