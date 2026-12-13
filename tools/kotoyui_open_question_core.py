"""開いた問い v0.1（研究担当 #919、責任者の「開いた問い」の案に対応。道具の中だけ、通常入口は変えない）。

BOT の核。中身は核「語の性質」（語の性質の経験 v0.1）をそのまま通し、その上に「今日の開いた問い」を足す。
今日の台本を頭から通し直すたびに作り直す（持ち越しには入れない。翌日には残らない）。
  置く: 行を受けた時、問いの時と同じ読み（覚えている「基準を要る語」が「の」で係る語なしで出た）で不足が読めたら、
        開いた問い = {対象（その行の主語）、行、語、候補（1 つ前の行から、357 節の並べ方）、尋ねた（まだ）、解消（まだ）} を置く。
  当てる: 開いた問いが未解決の間に、同じ語が基準つきで出た行が来たら、その基準で解消する。尋ねた後でも、尋ねる前でもよい。
        ただし、その行に別の主語が書かれていれば、その行自身の報告と読み、当てない（主語が無いか、対象と同じ時だけ当てる）。
  機会: 台本の {"機会": true}（外から与えられた発話の機会。本文ではない）で、未解決でまだ尋ねていない開いた問いが在れば、
        聞き返しを 1 つ出して「尋ねた」にする（文は 358 節の形）。尋ね済みで未解決なら、繰り返さずに待つ。無ければ黙る。
  問い: 所在を問われて同じ不足に当たった時、解消済みなら「（基準）の◯◯」と答える（回答）。
        未解決でまだ尋ねていなければ、聞き返して「尋ねた」にする。尋ね済みで未解決なら、繰り返さずに「分かりません」（保留）。
基準が来なかった理由（分からないと言われた・関係ない一言だった）は読まない。どちらも「尋ねた後、まだ基準が来ていない」とだけ持つ。
手で置いた値: 当てない条件（別の主語が在る行）、機会で出す聞き返しは 1 つ、尋ねるのは 1 度、候補は 1 つ前の行から一段まで、
  返事の言い回し（358 節の 4 つと「分かりません」）。しきい値・語の表は無い。
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
import kotoyui_bot as B  # noqa: E402
import kotoyui_base_candidate_run as C  # noqa: E402
import kotoyui_prev_base_core as PB  # noqa: E402
import kotoyui_word_base_core as W  # noqa: E402

VERSION = "開いた問い v0.1"
NAME = "語の性質＋開いた問い"
CHANCE = "機会"
SPEAK, WAIT, QUIET = "発話", "待つ", "黙る"
SUBJ = "nsubj"


def subjects(toks):
    return [t[1] for t in toks if t[4] == SUBJ]


class OpenCore(W.WordBaseCore):
    def _walk(self, mind, steps, replies):
        """今日の台本を頭から通し、開いた問いの移り変わりと、機会・問いごとの出力を作る。"""
        words = sorted(mind.get("基準を要る語", {}))
        lines, opens, out, qi = [], [], [], 0

        def unresolved(word=None):
            return [o for o in opens if o["解消"] is None and (word is None or o["語"] == word)]

        ask_text = self._ask

        for st in steps:
            if "行" in st:
                lines.append(st["行"])
                n, toks = len(lines), self.parse(st["行"])
                subs = subjects(toks)
                for w in words:
                    bases = self._bases(toks, w)
                    given = [b for b in bases if b]
                    if given:
                        for o in reversed(unresolved(w)):
                            if self._attach(o, subs, lines):
                                o["解消"] = dict(基準=given[0], 行=n, 尋ねた後=o["尋ねた"] is not None)
                                break
                    if None in bases:
                        d, s = C.line_candidates(n - 1, lines[n - 2], self.parse) if n >= 2 else ([], [])
                        opens.append(dict(対象=subs[0] if subs else None, 行=n, 語=w, 候補=d + s, 尋ねた=None, 解消=None))
            elif CHANCE in st:
                todo = [o for o in unresolved() if o["尋ねた"] is None]
                if todo:
                    o = todo[0]
                    o["尋ねた"] = dict(時="機会", 行の後=len(lines))
                    out.append(dict(機会=True, 動き=SPEAK, 返事=ask_text(o), 対象=o["対象"], 開いた問い=_copy(opens)))
                else:
                    out.append(dict(機会=True, 動き=WAIT if unresolved() else QUIET, 返事=None, 開いた問い=_copy(opens)))
            elif W.ASK not in st:
                r = dict(replies[qi])
                qi += 1
                use = r.get("語の性質の使用")
                o = next((x for x in opens if use and x["行"] == use["行"] and x["語"] == use["語"]), None)
                self._gate = None
                gate = self._may_answer(o, st) if o and o["解消"] else True
                if o and o["解消"] and not gate:
                    pass  # 照合を通らない解消は答え直しの根拠にしない（語の性質の核の返事のまま）。
                elif o and o["解消"]:
                    ans = f"{o['解消']['基準']}の{o['語']}"
                    r.update(返事=ans, 種類="回答", 聞き返し=None, 保留の理由=None, 答え直し=dict(o["解消"], 元の行=o["行"]))
                elif o and o["尋ねた"] is None:
                    q = ask_text(o)
                    o["尋ねた"] = dict(時="問い", 行の後=len(lines))
                    r.update(返事=q, 聞き返し=q)
                elif o:
                    r.update(返事=B.DUNNO, 聞き返し=None, 保留の理由="開いた問いが未解決（尋ね済み）")
                if self._gate:
                    r["答え直しの照合"] = self._gate
                r.update(開いた問い=_copy(opens))
                out.append(r)
        return opens, out

    def _may_answer(self, o, st):
        """解消済みの開いた問い o を、この問い st の答え直しの根拠にしてよいか。v0.1〜C: いつでもよい。"""
        return True

    def _attach(self, o, subs, lines):
        """未解決の開いた問い o に、今の行（lines の最後）の基準を当てるか。v0.1〜v0.3: 主語が無いか、対象と同じ時だけ当てる。"""
        return not subs or o["対象"] in subs

    def _bases(self, toks, word):
        """行の中の word の出方 → [基準の名 か None, ...]。v0.1・v0.2 は係る語 1 つ（語の性質の based のまま）。"""
        return W.based(toks, word)

    def _ask(self, o):
        names = []
        for c in o["候補"]:
            if c["句"] not in names:
                names.append(c["句"])
        return PB.question(names, o["語"])

    def day(self, mind, steps):
        new, replies = super().day(mind, [s for s in steps if CHANCE not in s])
        return new, self._walk(mind, steps, replies)[1]

    def open_state(self, mind, steps):
        """今の開いた問い（読むだけ。台本も持ち越しも変えない）。"""
        _, replies = super().day(mind, [s for s in steps if CHANCE not in s])
        return _copy(self._walk(mind, steps, replies)[0])


def _copy(opens):
    return [dict(o, 候補=[c["句"] for c in o["候補"]]) for o in opens]


def chance(bot):
    """外から発話の機会を与える（本文ではない）。→ その機会の出力。"""
    bot.today.append({CHANCE: True})
    return bot._run()[1][-1]


B.register(NAME, OpenCore)


# ---- v0.2: 解消した開いた問いを、候補の形の経験（359 節）の入口へ渡す（研究担当 #922、道具の中だけ） ----
VERSION2 = "開いた問い v0.2"
NAME2 = "語の性質＋開いた問い＋関係の経験"


def same(phrase, base):
    """候補の句と、返事の基準（係る語の見出し語）が同じ物か。句が複合語なら、終わりの語で比べる。"""
    return phrase == base or phrase.endswith(base)


class OpenCore2(OpenCore):
    """v0.1 に 3 つ足す。
      聞き返しに対象を入れる: 開いた問いの「対象」をそのまま頭に付ける（「（対象）は、…の◯◯？」。対象が無ければ v0.1 のまま）。
      残す（keep=True の時だけ）: 日の終わりに、「尋ねた後に解消した」開いた問いごとに、置いた時の候補の形（述語・係り方・助詞・経路）を、
        選ばれた形と選ばれなかった形に分けて持ち越す（359 節と同じ欄「基準の選ばれ方」、同じ形。名詞の語は残さない）。
        尋ねる前に解消した物・候補が無かった物・未解決の物は残さない。
      読み出す: 開いた問いの候補ごとに支持（359 節の support）を付けて記録する。聞き返しの文は候補を全部挙げる（支持で選ばない・並べ替えない）。
    手で置いた値: v0.1 と 359 節の物に加えて、残すのは「尋ねた後に解消」だけ、句と基準の突き合わせ（同じか、句の終わりが基準）、対象を頭に付ける言い回し。
    """

    def __init__(self, parse=None, keep=True, **flags):
        super().__init__(parse=parse, **flags)
        self.keep = keep

    def new(self):
        return dict(super().new(), **{PB.KEEP: []})

    def _ask(self, o):
        q = super()._ask(o)
        return f"{o['対象']}は、{q}" if o["対象"] else q

    def _opens(self, mind, steps):
        new, replies = W.WordBaseCore.day(self, mind, [s for s in steps if CHANCE not in s])
        opens, out = self._walk(mind, steps, replies)
        return new, opens, out

    def day(self, mind, steps):
        new, opens, out = self._opens(mind, steps)
        records = list(mind.get(PB.KEEP, []))
        today = mind["循環"]["日"] + 1
        learned = []
        for o in opens:
            if o["解消"] and o["解消"]["尋ねた後"] and o["候補"]:
                hit = [c for c in o["候補"] if same(c["句"], o["解消"]["基準"])]
                learned.append(dict(日=today, 語=o["語"], 選ばれた=PB.shape(hit[0]) if hit else None,
                                    選ばれなかった=[PB.shape(c) for c in o["候補"] if not same(c["句"], o["解消"]["基準"])]))
        return dict(new, **{PB.KEEP: records + (learned if self.keep else [])}), out

    def open_state(self, mind, steps):
        """今の開いた問い（読むだけ）。候補ごとに形と支持を付ける。"""
        records = list(mind.get(PB.KEEP, []))
        _, opens, _ = self._opens(mind, steps)
        return [dict(o, 候補=[c["句"] for c in o["候補"]],
                     候補と支持=[dict(句=c["句"], 形=PB.shape(c), 支持=PB.support(c, records)) for c in o["候補"]]) for o in opens]

    def experience(self, mind):
        return dict(super().experience(mind), **{PB.KEEP: mind.get(PB.KEEP, [])})


B.register(NAME2, OpenCore2)


# ---- v0.3: 基準の名に、357 節の句の取り方を使う（研究担当 #931、道具の中だけ。結び先の判断は変えない） ----
VERSION3 = "開いた問い v0.3"
NAME3 = "語の性質＋開いた問い＋関係の経験＋句の名"


class OpenCore3(OpenCore2):
    """v0.2 の、基準の名の取り方だけ変える: 係る語 1 つではなく、357 節の句（複合で掛かる語を前に付けた形、Y.phrase）を使う。
    どの行に当てるか・当てないか、尋ねる時、経験の残し方は v0.2 のまま。句の取り方は 357 節のまま（複合 compound だけを付ける。
    形容詞などの修飾 acl・amod は付けない）。手で置いた値: v0.2 の物のまま（足していない）。
    """

    def _bases(self, toks, word):
        table = C.O.word_table(toks)
        out = []
        for t in toks:
            if t[1] == word:
                kid = next((c for c in toks if c[3] == t[0] and c[4] == W.BASE_DEP), None)
                out.append(C.Y.phrase(table, kid[0]) if kid else None)
        return out


B.register(NAME3, OpenCore3)


# ---- 368 節: 結び先の対照 B・C（研究担当 #937、道具の中だけ。v0.2 の当てる所だけを替える。支持の式・経験の残し方は v0.2 のまま） ----
NAME_B = "語の性質＋開いた問い＋関係の経験＋最後の名詞"
NAME_C = "語の性質＋開いた問い＋関係の経験＋話題の控え"


def _between(o, lines):
    """開いた問いを置いた行の次から、今の行の前まで（今の行 = 返事の行は含めない）。→ [(行の番号, 文)]。"""
    return [(n, lines[n - 1]) for n in range(o["行"] + 1, len(lines))]


class OpenCoreB(OpenCore2):
    """単純な対照 B: 主語が書かれていれば v0.2 と同じ（同じなら当て、違えば当てない）。
    主語が無い時だけ、問いを置いた後から返事の行の前までに最後に現れた名詞（品詞 NOUN・PROPN、出た順で最後）を見る。
      そのような名詞が無ければ当てる。在れば、それが対象と同じ時だけ当てる。返事の行の名詞（入れ物の名など）は混ぜない。
    判断の根拠は開いた問いの欄「結びの判断」に残す。手で置いた値: 見る範囲（問いの後から返事の前まで）、名詞の品詞、最後の 1 つだけを見る事。
    """

    def _attach(self, o, subs, lines):
        if subs:
            ok, why = o["対象"] in subs, dict(主語=subs)
        else:
            last = None
            for n, text in _between(o, lines):
                for t in self.parse(text):
                    if t[2] in C.W.NOUNS:
                        last = (n, t[1])
            ok = last is None or same(last[1], o["対象"])
            why = dict(最後の名詞=last and dict(行=last[0], 語=last[1]))
        o.setdefault("結びの判断", []).append(dict(行=len(lines), 当てる=ok, **why))
        return ok


class OpenCoreC(OpenCore2):
    """案 C: 主語が書かれていれば v0.2 と同じ（明示を優先）。
    主語が無い時だけ、問いを置いた後から返事の行の前までの行について、既存の控え（357 節の候補の並べ方: 出来事の控えの
    述語に直接付いた名詞と、その一段先の名詞）を「話題の候補」として根拠の行と一緒に持ち、いちばん後の、候補が取れた行だけを見る。
      候補が取れた行が無ければ当てる（話題が変わった証拠が無い）。在れば、その行の候補に対象と同じ物が在る時だけ当てる。
    返事の行の候補は混ぜない。語の表・新しい重みは足さない。判断の根拠は開いた問いの欄「結びの判断」に残す。
    手で置いた値: 見る範囲（問いの後から返事の前まで）、見るのは候補が取れた最後の行だけ、候補は 357 節の一段まで、同じ物の突き合わせ（same）。
    """

    def _attach(self, o, subs, lines):
        if subs:
            ok, why = o["対象"] in subs, dict(主語=subs)
        else:
            topics = []
            for n, text in _between(o, lines):
                d, s = C.line_candidates(n, text, self.parse)
                if d + s:
                    topics.append(dict(行=n, 候補=[c["句"] for c in d + s]))
            last = topics[-1] if topics else None
            ok = last is None or any(same(x, o["対象"]) for x in last["候補"])
            why = dict(話題の候補=topics, 見た行=last and last["行"])
        o.setdefault("結びの判断", []).append(dict(行=len(lines), 当てる=ok, **why))
        return ok


B.register(NAME_B, OpenCoreB)
B.register(NAME_C, OpenCoreC)


# ---- C＋答え直しの照合（研究担当 #956、道具の中だけ、比較用。本体には採らない） ----
NAME_CG = "語の性質＋開いた問い＋関係の経験＋話題の控え＋答え直しの照合"


class OpenCoreCG(OpenCoreC):
    """C と同じ。違いは答え直しの時だけ: 問いの主語（nsubj）が取れれば、開いた問いの対象と同じ時だけ、その解消を答え直しの根拠にする。
    違えば答え直さず、語の性質の核の返事のままにする。主語が取れない時は C と同じに答え直し、「対象なし」と記して別に数える。
    判断は問いの返事の欄「答え直しの照合」に残す。読み取り・当て方・経験の保存は C のまま。
    手で置いた値: 照合に問いの主語（nsubj）を使う事、主語が取れない時は C と同じにする事（どちらも手書きの判断）。
    """

    def _may_answer(self, o, st):
        subs = subjects(self.parse(st["問い"]))
        if not subs:
            self._gate = dict(照合="対象なし", 問いの主語=[], 対象=o["対象"])
            return True
        ok = o["対象"] in subs
        self._gate = dict(照合="通った" if ok else "外れた", 問いの主語=subs, 対象=o["対象"])
        return ok


B.register(NAME_CG, OpenCoreCG)
