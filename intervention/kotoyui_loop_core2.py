"""小さな認知循環 v0.2 の核（道 5 で直した版 v0.2.1、道 10 で直した版 v0.2.2。完成の道。docs/completion_track.md の 4 節と 道 10）。BOT の入口（kotoyui_bot）の核として差し替えて使う。

v0.1（i49zzzzz_small_loop）と同じ 6 つの段を、読み取りと決着の所だけ作り直して通す。v0.1 の部品と既定の核は変えない。
  読む            = 報告の読み v0.4（kotoyui_report_reader）。行ごとに、物・在ると言った場所・無いと言った場所と、述語の札（有・無・取）を読む。
  覚える          = 票。人は、1 つの物に 1 票（言い直せば前の票は取り下げ）。票は、思考の波と同じ器（i49a_inner_vessel）に、
                    「物＋タブ＋場所」の鍵で聞かせる（取り下げは逆向きに聞かせる）。確かめた票は、別の鍵（＋タブ＋確かめ）でもう 1 回聞かせる。
  矛盾に気づく    = 問われた物について、票の生きている場所が 2 つ以上（何人が言ったか、どんな言い方かは見ない）。
  聞き返す        = その物について、その日に 1 度だけ。「（物）の場所について、話が分かれています。自分で確かめた人はいますか？」
  判断する        = 下の決まり。
  経験を残す      = 割れて保留した物が、後の問いで回答に成った時。その物に票を入れた人ごとに、最初に言った場所が回答と同じなら 支持、違えば 反証。
  翌日に使う      = 日ごとに票と器は作り直し、経験だけ持ち越す。割れた時、前の日までの 支持 > 反証 の人が居る場所がちょうど 1 つなら、仮の答え。
判断の決まり（問いの時。生きている場所 = 器から読んだ支持が MARGIN 以上の場所）:
  生きている場所が 0 → 保留（報告が無い）。1 つ → 回答。
  2 つ以上 → 聞き返した後に票が動いていて、確かめた票の生きている場所がちょうど 1 つなら、回答（その場所）。
             それ以外は、経験から候補が 1 つ出れば 仮の答え、出なければ 保留（報告が割れた）。まだ聞き返していなければ、聞き返す。
聞き返しの後の行の読み方（その物について。話者 S）:
  取（引っ込める）の述語が在る → S の票を取り下げる。その行で S が、既に出た別の場所を在ると言えば、そこに入れ直す。
  まだ出ていない場所（v0.2.2、道 10）: 聞き返しの後は、割れている場所についての返事を待っている。まだ出ていない場所の名は、その行が物の名も言っている時だけ、
    新しい場所として票にする（「さあ、みんな席について」の 席 は、票にしない）。取り下げの行では、物の名が在っても作らない（取り下げの返事の中の名詞は、
    そこに在った別の物や、時の事が多い。「棚のは空き缶だった」「そこは去年までの置き場だ」）。開いた 9 束の返事 260 行で、書き手の読みが新しい場所に成る行は 0。
  読みへの期待（v0.2.2）: 聞き返しの後の行は、割れている場所の名と、聞き返している物の名を、読みに渡して読む（その場所の名に当たる句は、物 と読まない）。
  在ると言った場所 → S の票をそこに入れる。有（自分で見た・した）の述語が同じ行に在れば、確かめた票にする。
  無いと言った場所 → S のその場所の票を取り下げる。有か無の述語が同じ行に在れば、その場所のほかの人の票も取り下げる（見に行って無かった）。
  場所を言わない行 → 無の述語が在れば S の票を取り下げる。無が無くて有が在れば、S の今の票を確かめた票にする。
  聞き返しの前の行では、ほかの人の票は動かさない（取り下げと確かめは、聞き返しの後だけ）。
  割れている場所の名が 1 つだけ出て、無 の述語が在り、無い場所の札がどの句にも無い行 → その場所は、無いと言われたと読む（句の札より先に見る）。
札の付かなかった句の読み方（道 5 で足した。読めなかった所を、黙って捨てない為）:
  その物の、既に出た場所の名で、行に 有 か 無 の述語が在る（問いの形の文は除く）→ その場所の話として読む（無 が在れば無いと言った、無ければ在ると言った）。
  既に出た物の名で、その行から場所を何も読めず、話者の票もまだ無い（問いの形の文は除く）→ その人の「読めなかった報告」として覚える。物の札が付いた句と同じ扱い。
場所の名: 片方の中身がもう片方に全部含まれれば同じ場所 → 場所の一部を言い足した言い方 → 表の形の片方がもう片方の中に在る（R.inside_text。v0.2.2）。2 つ以上に当たれば、決めない。
物の名: 片方の中身がもう片方に全部含まれれば同じ物。物の札が付いた句と問いの物は、無ければ、縮めた言い方の間柄（R.akin、R.akin_text）の物も同じと読む。
省いた言い方: 物を言わない行は、聞き返し中の物（無ければ、直前に話していた物）の話として読む。
手で置いた値: 上の決まり、聞き返しの文、返事の言い回し（「たぶん」「分かりません」）、票の幅（思考の波の MARGIN をそのまま使う）。新しいしきい値は無い。
乱数なし。
"""
from __future__ import annotations

import numpy as np

import i49a_inner_vessel as V
import i49zzzzz_think_wave as T
import kotoyui_report_reader as R

VERSION = "小さな認知循環 v0.2.2"
ANSWER, LEAN, HOLD = "回答", "仮の答え", "保留"
MAYBE, DUNNO = "たぶん ", "分かりません"
SPLIT_WHY, NONE_WHY, NOT_WHERE, UNREAD_WHY = "報告が割れた", "報告が無い", "場所の問いでない", "場所を読めなかった"
ASK_BACK = "{物}の場所について、話が分かれています。自分で確かめた人はいますか？"
ASK_AGAIN = "{物}の場所を、うまく読み取れませんでした。もう一度教えてください。"
UNREAD = "（読めなかった場所）"
SURE = "確かめ"
GOOD, BAD = "支持", "反証"


def new():
    """持ち越す物は、経験だけ。"""
    return dict(版=VERSION, 日=0, 経験=[])


class _Day:
    """1 日分の状態（票・器・話している物）。日が替われば捨てる。"""

    def __init__(self, reader):
        self.reader = reader
        self.ves = V.Vessel(T.RC.DIMS)
        self.keys = []                     # 器に聞かせた鍵（物の名, 場所の名, 確かめか）
        self.things = []                   # {名, 句, 鍵, 場所: [{名, 句, 鍵}], 票: [..], 聞き返した, 変わった, 控え, 決着}
        self.topic = None
        self.pending = None
        self.orphans = []                  # 物がまだ出ていない時に聞いた、在ると言った場所（人, 句）。次に出た物に付ける
        self.line_no = 0
        self.log = []

    # ---- 器 ----
    def _key(self, thing, place, sure):
        return T.key_of(thing["名"], place["名"] + ("\t" + SURE if sure else ""), dims=self.ves.D)

    def _hear(self, thing, place, sure, sign):
        k = (thing["名"], place["名"], bool(sure))
        if k not in self.keys:
            self.keys.append(k)
        self.ves.hear(sign * self._key(thing, place, sure))

    def support(self, thing):
        """器から読む: 場所ごとの (支持, 確かめの支持)。"""
        mine = [k for k in self.keys]
        if not mine:
            return {}
        K = np.stack([T.key_of(k[0], k[1] + ("\t" + SURE if k[2] else ""), dims=self.ves.D) for k in mine]).astype(np.complex128)
        sol = np.linalg.lstsq(K.T, self.ves.S.astype(np.complex128).T, rcond=None)[0]
        amp = {k: float(np.real(sol[i][-1])) / float(self.ves.a[-1]) for i, k in enumerate(mine)}
        return {p["名"]: (amp.get((thing["名"], p["名"], False), 0.0), amp.get((thing["名"], p["名"], True), 0.0)) for p in thing["場所"]}

    # ---- 物と場所 ----
    def find_thing(self, key, make=None, loose=False, text=None):
        """その日に出た物のうち、この言い方が指す物。同じ物 = 片方の中身がもう片方に全部含まれる。
        loose の時（物の札が付いた句と、問いの物）は、無ければ、縮めた言い方の間柄（R.akin。「札」と「下足札の束」）も同じと読む。
        text（句の表の形）が在れば、表の形の頭か尾が同じ物（R.akin_text。語の切り方を誤った「ゴムべらなら」）も同じと読む。"""
        hit = [t for t in self.things if R.same(t["鍵"], key)]
        if not hit and loose:
            hit = [t for t in self.things if R.akin(t["鍵"], key) or (text is not None and R.akin_text(t["句"], text))]
        if hit:
            exact = [t for t in hit if set(t["鍵"]) == set(key)]
            return exact[0] if exact else (self.things[self.topic] if self.topic is not None and self.things[self.topic] in hit else hit[-1])
        if make is None:
            return None
        t = dict(名=make, 句=make, 鍵=list(key), 場所=[], 票=[], 聞き返した=False, 変わった=False, 控え=None, 決着=False)
        self.things.append(t)
        return t

    def find_place(self, thing, key, head=None, text=None):
        """その物の、既に出た場所のうち、この言い方が指す物。同じ場所 = 片方の中身がもう片方に全部含まれる。
        無ければ、場所の一部を言う言い方（その場所の頭の語を含み、足した語が自分の頭の語だけ。「車庫の棚」に対する「棚の二段目」）。
        それも無く、text（句の表の形）が在れば、表の形の片方がもう片方の中に在る場所（R.inside_text。語の切り方が行ごとに違った時。
        「トイレの掃除用具入れ」の後の「掃除用具入れ」が「掃除用｜具」と切れた）。
        2 つ以上に当たる言い方は、どれとも決めない。"""
        known = [p for p in thing["場所"] if not p.get("不明")]
        hit = [p for p in known if R.same(p["鍵"], key)]
        if not hit and head is not None:
            hit = [p for p in known if p["頭"] in key and head != p["頭"] and set(key) - set(p["鍵"]) <= {head}]
        if not hit and text is not None:
            hit = [p for p in known if R.inside_text(p["句"], text)]
        return hit[0] if len(hit) == 1 else None

    def make_place(self, thing, text, key, head):
        p = dict(名=text, 句=text, 鍵=list(key), 頭=head)
        thing["場所"].append(p)
        return p

    def unknown_place(self, thing, who):
        """場所を読めなかった報告の、仮の場所（人ごとに 1 つ）。"""
        name = UNREAD + "\t" + str(who)
        hit = [p for p in thing["場所"] if p["名"] == name]
        if hit:
            return hit[0]
        p = dict(名=name, 句=UNREAD, 鍵=[], 頭="", 不明=True)
        thing["場所"].append(p)
        return p

    # ---- 票 ----
    def live(self, thing, who=None, place=None):
        return [v for v in thing["票"] if v["生きている"] and (who is None or v["人"] == who) and (place is None or v["場所"] is place)]

    def cast(self, thing, who, place, sure, after):
        old = self.live(thing, who, place)
        if old:
            v = old[0]
            if sure and not v["確かめ"]:
                v["確かめ"] = True
                self._hear(thing, place, True, +1)
                return True
            return False
        v = dict(人=who, 場所=place, 行=self.line_no, 確かめ=bool(sure), 生きている=True, 取り下げ=None, 聞き返しの後=bool(after))
        thing["票"].append(v)
        self._hear(thing, place, False, +1)
        if sure:
            self._hear(thing, place, True, +1)
        return True

    def drop(self, thing, vote, why):
        if not vote["生きている"]:
            return False
        vote["生きている"], vote["取り下げ"] = False, dict(行=self.line_no, 理由=why)
        self._hear(thing, vote["場所"], False, -1)
        if vote["確かめ"]:
            self._hear(thing, vote["場所"], True, -1)
        return True

    # ---- 行 ----
    def hear_line(self, line):
        self.line_no += 1
        pend = self.things[self.pending] if self.pending is not None else None
        if pend is not None and pend["聞き返した"] and not pend["決着"]:   # 聞き返しの後: 割れている場所の名を、読みに渡す（期待。その名に当たる句は、物 と読まない）
            rd = self.reader.read_line(line, [p["鍵"] for p in pend["場所"] if not p.get("不明")], pend["鍵"])
        else:
            rd = self.reader.read_line(line)
        who = rd["話者"]
        preds = {p["札"] for p in rd["述語"]}
        saw, gone, take = R.DID in preds, R.NONE_THERE in preds, R.BACK in preds
        nps = [r for r in rd["句"] if r["品詞"] != "PRON"]
        for r in nps:
            r["頭の鍵"] = R.fold(r["頭の語"])
        asks = rd.get("問い") or []

        def asked(r):
            """その句の在る文が、問いの形か。"""
            return r["文"] < len(asks) and bool(asks[r["文"]])
        base = pend if pend is not None else (self.things[self.topic] if self.topic is not None else None)
        # 1) 物の名: 物の札の句と、既に知っている物に当たる句。聞き返し中は、その物と、割れている場所の名を先に見る
        named, marks, rest = [], [], []                                   # marks = (物, 句, 在る True / 無い False, 既に出た場所 か None)
        def is_pend(r):
            return R.same(pend["鍵"], r["鍵"]) or (r["札"] == R.THING and (R.akin(pend["鍵"], r["鍵"]) or R.akin_text(pend["句"], r["句"])))
        other = any(r["札"] == R.THING and not (pend is not None and (is_pend(r) or self.find_place(pend, r["鍵"], r["頭の鍵"], r["句"])))
                    for r in nps)                                         # 聞き返し中の物でない、別の物の話が入っている行
        split = []                                                        # この行に出た、割れている場所の名（句, 場所）
        if pend is not None and not other:
            for r in nps:
                if not is_pend(r):
                    p = self.find_place(pend, r["鍵"], r["頭の鍵"], r["句"])
                    if p is not None:
                        split.append((r, p))
        # 割れている場所が 1 つだけ出て、無 の述語が在り、無い場所の札がどの句にも無い行: その場所は、無いと言われたと読む（札より先）
        deny = gone and len({id(p) for _, p in split}) == 1 and not any(r["札"] == R.NOPLACE for r in nps)
        for r in nps:
            if pend is not None and not other:
                if is_pend(r):
                    named.append((r, pend, False))
                    continue
                p = next((p for x, p in split if x is r), None)
                if p is not None:                                         # 割れている場所の名。札が付いていなければ、述語から読む
                    yes = False if deny else True if r["札"] == R.PLACE else False if r["札"] == R.NOPLACE else (False if gone else True if saw else None)
                    if yes is not None:
                        marks.append((pend, r, yes, p))
                    continue
            known = self.find_thing(r["鍵"], loose=(r["札"] == R.THING), text=r["句"])
            if r["札"] == R.THING or (known is not None and r["札"] == R.OTHER):
                named.append((r, known or self.find_thing(r["鍵"], make=r["句"], loose=True, text=r["句"]), r["札"] == R.THING))
            else:
                rest.append(r)

        def thing_of(r):
            """場所の句が、どの物の話か: 同じ文で前に在る物 → 行で前に在る物 → 行の中の物 → 聞き返し中の物・直前の物。"""
            same_sent = [t for x, t, _ in named if x["文"] == r["文"] and x["頭"] < r["頭"]]
            before = [t for x, t, _ in named if (x["文"], x["頭"]) < (r["文"], r["頭"])]
            return same_sent[-1] if same_sent else before[-1] if before else named[0][1] if named else base

        if named and self.orphans:                                        # 物が出た: 待たせていた場所を、その物の報告として入れる
            self.adopt(named[0][1])
        for r in rest:
            if r["札"] in (R.PLACE, R.NOPLACE):
                t = thing_of(r)
                if t is not None:
                    marks.append((t, r, r["札"] == R.PLACE, self.find_place(t, r["鍵"], r["頭の鍵"], r["句"])))
                elif r["札"] == R.PLACE and who:
                    self.orphans.append((who, r, self.line_no))
            elif (saw or gone) and not asked(r):
                # 札の付かなかった句が、その物の既に出た場所の名で、行に 有 か 無 の述語が在る: その場所の話として読む（「はかり、レジ横の台で見たぞ」）
                t = thing_of(r)
                p = self.find_place(t, r["鍵"], r["頭の鍵"], r["句"]) if t is not None else None
                if p is not None:
                    marks.append((t, r, not gone, p))
        marks.sort(key=lambda m: (m[1]["文"], m[1]["頭"]))
        targets = []
        for t, _, _, _ in marks:
            if not any(t is x for x in targets):
                targets.append(t)
        if not targets and base is not None and (saw or gone or take) and not [x for x in named if x[1] is not base]:
            targets = [base]
        changed, did = False, []
        for t in targets:
            after = t["聞き返した"] and not t["決着"]
            mine = [m for m in marks if m[0] is t]
            # 2) 同じ場所に 在る と 無い が両方付いたら、後の方を取る
            last = {}
            for _, r, yes, p in mine:
                if p is not None:
                    last[id(p)] = yes
            plus = [(r, p) for _, r, yes, p in mine if yes and (p is None or last[id(p)])]
            minus = []
            for _, r, yes, p in mine:
                if p is not None and not last[id(p)] and not any(p is x for x in minus):
                    minus.append(p)
            # 3) 在ると言った場所は、行で 1 つにまとめる（「車庫へ運んだ。棚の二段目に積んである」）
            yp = None
            if plus:
                old = []
                for _, p in plus:
                    if p is not None and not any(p is x for x in old):
                        old.append(p)
                if old:
                    yp = old[-1]                                          # 既に出た場所を 2 つ言ったら、後の方
                else:
                    key = sorted({k for r, _ in plus for k in r["鍵"]})
                    head = plus[-1][0]["頭の鍵"]
                    yp = self.find_place(t, key, head)
                    if yp is None:
                        own = [v["場所"] for v in self.live(t, who) if not v["場所"].get("不明")]
                        part = [p for p in own if p["頭"] in key and head != p["頭"]]          # 自分の言った場所の、一部を言い足した
                        text = "の".join(dict.fromkeys(r["句"] for r, _ in plus))             # 1 行に 2 つ言えば、つないで 1 つの場所（「車庫」「棚の二段目」→「車庫の棚の二段目」）
                        if part:
                            yp = part[0]
                        elif after and (take or not any(x[1] is t for x in named)):
                            # 聞き返しの後は、物の名を言わない行からは、新しい場所を作らない（「さあ、みんな席について」の 席）。取り下げの行からは、物の名が在っても作らない
                            did.append(("新しい場所は作らない", t["句"], text))
                        else:
                            yp = self.make_place(t, text, key, head)
            ch = False
            if take and after:
                had = [v["場所"] for v in self.live(t, who)]
                for v in self.live(t, who):
                    ch |= self.drop(t, v, "取り下げ")
                    did.append(("取り下げ", t["句"], v["場所"]["句"]))
                if yp is not None and not any(yp is h for h in had):
                    ch |= self.cast(t, who, yp, saw, after)
                    did.append(("入れ直し", t["句"], yp["句"]))
            else:
                if yp is not None:
                    for v in self.live(t, who):
                        if v["場所"] is not yp:
                            ch |= self.drop(t, v, "言い直し")
                            did.append(("言い直し", t["句"], v["場所"]["句"]))
                    if self.cast(t, who, yp, saw and after, after):
                        ch = True
                        did.append(("確かめた票" if saw and after else "票", t["句"], yp["句"]))
                for p in minus:
                    for v in self.live(t, who, p):
                        ch |= self.drop(t, v, "無いと言った")
                        did.append(("自分の票を取り下げ", t["句"], p["句"]))
                    if after and (saw or gone):
                        for v in self.live(t, None, p):
                            ch |= self.drop(t, v, "見に行って無かったと言われた")
                            did.append(("ほかの人の票を取り下げ", t["句"], p["句"]))
                if yp is None and not minus and after:
                    if gone:
                        for v in self.live(t, who):
                            ch |= self.drop(t, v, "見に行って無かった")
                            did.append(("自分の票を取り下げ", t["句"], v["場所"]["句"]))
                    elif saw:
                        for v in self.live(t, who):
                            if not v["確かめ"] and not v["場所"].get("不明"):
                                v["確かめ"] = True
                                self._hear(t, v["場所"], True, +1)
                                ch = True
                                did.append(("今の票を確かめた票に", t["句"], v["場所"]["句"]))
            if ch and after:
                t["変わった"] = True
            changed |= ch
        # 4) 物の名が出たのに場所を読めなかった行: その人の「読めなかった報告」として覚える（黙って片方を答えない為）。
        #    物の札が付いた句と、既に出た物の名（問いの形の文の中の物は除く。「空気入れ？」）。
        for r, t, labelled in named:
            claim = labelled or not asked(r)
            if claim and not take and not gone and who and not t["決着"] and not any(m[0] is t for m in marks) and not self.live(t, who):
                if self.cast(t, who, self.unknown_place(t, who), False, t["聞き返した"]):
                    changed = True
                    did.append(("読めなかった報告", t["句"], UNREAD))
        if not changed:
            self.ves.tick()
        if named:
            self.topic = self.things.index(named[-1][1])
        self.log.append(dict(行=self.line_no, 話者=who, 発話=rd["発話"], 有=saw, 無=gone, 取=take,
                             句=[dict(句=r["句"], 札=r["札"]) for r in nps if r["札"] != R.OTHER],
                             述語=[dict(語=p["語"], 札=p["札"]) for p in rd["述語"] if p["札"] != R.OTHER], した事=did))

    def adopt(self, thing):
        """物がまだ出ていない時に聞いた場所を、今出た物の報告として入れる（人ごとに、後の方を取る）。"""
        for who, r, no in self.orphans:
            p = self.find_place(thing, r["鍵"], r["頭の鍵"], r["句"]) or self.make_place(thing, r["句"], r["鍵"], r["頭の鍵"])
            for v in self.live(thing, who):
                if v["場所"] is not p:
                    self.drop(thing, v, "言い直し")
            self.cast(thing, who, p, False, False)
            self.log.append(dict(行=no, 話者=who, 発話="", 有=False, 無=False, 取=False, 句=[], 述語=[], した事=[("後から物に付けた票", thing["句"], p["句"])]))
        self.orphans = []

    # ---- 問い ----
    def ask(self, question, mind, today):
        q = self.reader.read_question(question)
        row = dict(日=today, 問い=question, 物=None, 種類=HOLD, 場所=None, 理由=None, 報告={}, 確かめ={}, 聞き返し=None, 経験の読み=None,
                   候補=[], 見張り=None, 行ごと=list(self.log))
        if not q["場所の問い"] or q["物"] is None:
            row["理由"] = NOT_WHERE
            return row
        t = self.find_thing(q["物"]["鍵"], loose=True, text=q["物"]["句"])
        row["物"] = q["物"]["句"]
        if t is None and self.orphans:                                    # 物の名を読めなかった報告が在る: 問われた物の話として読む
            t = self.find_thing(q["物"]["鍵"], make=q["物"]["句"], loose=True, text=q["物"]["句"])
        if t is not None and self.orphans:
            self.adopt(t)
            row["行ごと"] = list(self.log)
        if t is None:
            row["理由"] = NONE_WHY
            return row
        if len(q["物"]["鍵"]) >= len(t["鍵"]):
            t["句"] = q["物"]["句"]
        self.topic = self.things.index(t)
        sup = self.support(t)
        live = [p for p in t["場所"] if sup[p["名"]][0] >= T.MARGIN]
        sure = [p for p in t["場所"] if sup[p["名"]][1] >= T.MARGIN]
        book_live = [p for p in t["場所"] if self.live(t, None, p)]
        book_sure = [p for p in t["場所"] if any(v["確かめ"] for v in self.live(t, None, p))]
        if [p["名"] for p in live] != [p["名"] for p in book_live] or [p["名"] for p in sure] != [p["名"] for p in book_sure]:
            row["見張り"] = "器の読みと票の控えが食い違った（控えで判断した）"
            live, sure = book_live, book_sure

        def table(places, only_sure=False):
            out = {}
            for p in places:
                out.setdefault(p["句"], [])
                out[p["句"]] += [v["人"] for v in self.live(t, None, p) if v["確かめ"] or not only_sure]
            return out
        row["報告"], row["確かめ"] = table(live), table(sure, True)
        row["候補"] = [dict(場所=p["句"], 支持=round(sup[p["名"]][0], 4), 確かめの支持=round(sup[p["名"]][1], 4)) for p in t["場所"]]
        answer, ask_back = None, None
        if not live:
            row["理由"] = NONE_WHY
        elif len(live) == 1:
            if live[0].get("不明"):
                row["理由"], ask_back = UNREAD_WHY, ASK_AGAIN
            else:
                answer = live[0]
        elif t["聞き返した"] and t["変わった"] and len(sure) == 1 and not sure[0].get("不明"):
            answer = sure[0]
        else:
            row["理由"], ask_back = SPLIT_WHY, ASK_BACK
            lean = self.lean(t, live, mind, today)
            row["経験の読み"] = lean
            if lean["経験からの候補"] is not None:
                row["種類"], row["場所"] = LEAN, lean["経験からの候補"]
        if ask_back is not None and not t["聞き返した"]:
            t["聞き返した"], t["変わった"] = True, False
            t["控え"] = table(live)
            self.pending = self.things.index(t)
            row["聞き返し"] = ask_back.format(物=t["句"])
        if answer is not None:
            row["種類"], row["場所"], row["理由"] = ANSWER, answer["句"], None
            if t["控え"] is not None and not t["決着"]:
                t["決着"] = True
                row["決着"] = self.settle(t, answer, mind, today)
            if self.pending is not None and self.things[self.pending] is t:
                self.pending = None
        return row

    def lean(self, thing, live, mind, today):
        """前の日までの経験で、片方に傾くか。→ {候補ごと, 経験からの候補, 理由}。読めなかった場所には傾かない。"""
        def count(s):
            hit = [e["結果"] for e in mind["経験"] if e["出どころ"] == s and e["出典"]["日"] < today]
            return dict(支持=hit.count(GOOD), 反証=hit.count(BAD))
        rows = [dict(場所=p["句"], 不明=bool(p.get("不明")), 出どころ={v["人"]: count(v["人"]) for v in self.live(thing, None, p) if v["人"]}) for p in live]
        good = [r for r in rows if any(c["支持"] > c["反証"] for c in r["出どころ"].values())]
        known = any(c["支持"] + c["反証"] for r in rows for c in r["出どころ"].values())
        why = ("経験なし" if not known else "競合" if len(good) > 1 else "支持の多い出どころが無い" if not good
               else UNREAD_WHY if good[0]["不明"] else None)
        return dict(候補ごと=rows, 経験からの候補=good[0]["場所"] if why is None else None, 理由=why)

    def settle(self, thing, answer, mind, today):
        """決着: その物に票を入れた人ごとに、最初に言った場所が回答と同じなら 支持、違えば 反証。場所を読めなかった人は、残さない。"""
        first, add = {}, []
        for v in thing["票"]:
            if v["人"] and v["人"] not in first:
                first[v["人"]] = v["場所"]
        for s, p in first.items():
            if p.get("不明"):
                continue
            add.append(dict(出どころ=s, 結果=GOOD if p is answer else BAD,
                            出典=dict(物=thing["句"], 言った場所=p["句"], 決着した場所=answer["句"], 日=today)))
        mind["経験"] = mind["経験"] + add
        return dict(物=thing["句"], 場所=answer["句"], 支持=[e["出どころ"] for e in add if e["結果"] == GOOD], 反証=[e["出どころ"] for e in add if e["結果"] == BAD])


def day(mind, steps, reader):
    """1 日分の台本（{"行": …} か {"問い": …} の並び）を通す。→ (新しい持ち越し, 問いごとの記録)。"""
    today = mind["日"] + 1
    mind = dict(mind, 日=today, 経験=list(mind["経験"]))
    st, rows = _Day(reader), []
    for step in steps:
        assert len(step) == 1 and set(step) <= {"行", "問い", "待つ"}, step
        if "行" in step:
            st.hear_line(step["行"])
        elif "待つ" in step:
            for _ in range(int(step["待つ"])):
                st.ves.tick()
        else:
            rows.append(st.ask(step["問い"], mind, today))
    return mind, rows


class Core:
    """BOT の入口の核。new() と day(持ち越し, 台本) を持つ。"""

    def __init__(self, parse=None, reader=None, **flags):
        assert not flags, "この核に切り替えは無い: %s" % sorted(flags)
        self.reader = reader or R.make(parse)

    def new(self):
        return new()

    def day(self, mind, steps):
        mind, rows = day(mind, steps, self.reader)
        return mind, [self._reply(r) for r in rows]

    @staticmethod
    def _reply(row):
        kind, back = row["種類"], row["聞き返し"]
        reply = row["場所"] if kind == ANSWER else MAYBE + row["場所"] if kind == LEAN else back if back else DUNNO
        total = sum(c["支持"] for c in row["候補"] if c["支持"] > 0)
        cands = [dict(場所=c["場所"], 支持=c["支持"], 割合=round(c["支持"] / total, 4)) for c in sorted(row["候補"], key=lambda c: -c["支持"]) if c["支持"] > 0]
        return dict(返事=reply, 種類=kind, 回答=row["場所"] if kind == ANSWER else None, 聞き返し=back, 保留の理由=row["理由"],
                    根拠=row["報告"], 候補=cands, 記録=row)

    def experience(self, mind):
        return mind["経験"]


def register(name="循環2"):
    """BOT の入口に、この核を足す。"""
    import kotoyui_bot as B
    B.register(name, Core)
    return name
