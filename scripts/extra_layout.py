#!/usr/bin/env python3
"""Pretendard에는 있고 Allo에는 없는 배열 규칙(OpenType 기능 · 커닝 · 결합 기호의 자리)을 우리 글꼴로 옮긴다. 빌드(build_allo.py)가 부른다.
규칙은 Pretendard의 GSUB · GPOS 표에서 읽는다. 글리프 이름 · 글자를 손으로 적지 않는다.

규칙
1. Allo가 하는 일은 그대로 둔다. Allo의 글리프끼리의 결과(모양 바꿈 · 커닝 · 표식의 자리)는 바꾸지 않고, Allo가 다루지 않는 입력에만 규칙을 더한다.
2. 두 글꼴이 같은 번호를 다른 뜻으로 쓰는 기능(cv01-cv05 · ss01-ss03 · ss05)은 Allo의 뜻이 이긴다. Pretendard의 그 기능은 빈 번호에 둔다(FRESH).
   ss05만은 번호를 주지 않는다: Pretendard의 ss05(한글 높이의 부호)는 늘 켜져 있고(build_allo.apply_ss05), 우리 ss05는 Allo의 둥근 점이다(RoundDots).
   같은 구실의 기능(Pretendard cv11 = Allo ss01)은 Allo의 것을 새 글자(ǎ · İ …)까지 넓힌다(GROW).
3. 규칙이 내는 모양이 Allo에 있으면 Allo의 글리프를 쓰고, 새로 넣은 글자면 그 글리프를 쓴다. 둘 다 아니면 원본의 그림을 더한다(extra_glyphs.Plan.want).
4. Allo의 문맥 규칙(calt · clig)은 새 글자에서도 돈다: Allo의 대문자가 모두 든 무리에는 새 대문자를, 글자 · 숫자가 모두 든 무리에는 새 글자를 넣는다(grow_calt).
   친 글을 알맞은 글자로 바꾸는 규칙 가운데 Allo에 없는 것(==> · —> · 3x4 · 한글 사이의 전각 빈칸)은 Pretendard의 calt에서 옮긴다(add_typed).
5. 커닝: 한쪽이라도 새 글자인 짝만 Pretendard의 값(× 라틴 크기 비율)을 쓴다. Allo의 글자를 바탕으로 짠 글자(ǎ)는 바탕의 커닝을 물려받는다(heirs, build_allo.extend_kern).
   물려주는 것은 그림이 아니라 글(라틴 · 그리스 · 키릴)이 같은 글자다: ӑ는 라틴 a가 아니라 키릴 а에게서 받는다. 같은 글의 바탕이 Allo에 없는 것(Α · Γ), 원본에서 폭이 바탕과 다른 것(ѹ · ʩ · ₨),
   바탕이 Allo의 커닝 표의 앞이나 뒤 한쪽에라도 없는 것(ɑ: 우리 α의 그림)은 원본의 커닝을 쓴다.
   물려받은 커닝은 바탕 글자의 그림에 맞춘 것이라 기호나 꼬리가 옆 글자에 부딪힐 수 있다. 그런 짝은 Allo가 표식과 옆 글자 사이에 두는 만큼 띄운다(class Gaps).
6. 결합 기호의 자리: Allo의 약속(소문자 위 기호의 기준 높이 · 위로 쌓을 때는 앞 기호의 위 끝)을 따른다. 붙는 쪽은 유니코드의 결합 등급으로 정한다:
   Pretendard는 아래에 붙는 기호 몇(U+0316 · 0317 · 0325)을 위쪽 무리에, 위에 붙는 윗줄(U+0305)을 아래쪽 무리에, 글자를 가로지르는 물결표(U+0334)를 위쪽 무리에
   두어 자리가 어긋난다(class Marks). 붙임점이 없던 모든 글자(숫자 · 한글 · 한자 · 가나 · 부호 · 빈칸, Allo의 ŋ · ß)에도 자리를 둔다: 없으면 기호가 다음 글자 위에 찍힌다.
"""
from __future__ import annotations

import copy
import itertools
import statistics
import unicodedata as U
from collections import defaultdict

from fontTools import unicodedata as ud
from fontTools.otlLib import builder as otl
from fontTools.varLib.builder import buildVarDevTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables.otBase import ValueRecord
from fontTools.varLib.models import normalizeValue
from fontTools.varLib.varStore import VarStoreInstancer

import extra_glyphs as X
from measure import outline, scan

# 우리 기능 ← (Pretendard의 기능, 이름). Allo에 없는 기능 번호만 쓴다(번호가 겹치면 빌드가 멈춘다)
FRESH = {
    "cv07": ("cv07", "Alternate German double s"),
    "cv08": ("cv08", "Upper-case i with serif"),
    "cv09": ("cv09", "Flat-top three"),
    "cv10": ("cv10", "Capital G with spur"),
    "cv11": ("cv11", "Single-story a"),
    "cv12": ("cv12", "Vertically centered ellipsis"),
    "cv13": ("cv13", "Footed 1"),
    "cv14": ("cv01", "Flat-flag 1"),
    "cv15": ("ss03", "Vertically centered colon"),
    "cv16": ("cv02", "Open 4"),
    "cv17": ("cv03", "Open 6"),
    "cv18": ("cv04", "Open 9"),
    "ss06": ("ss06", "High legibility"),
    "ss07": ("ss07", "Single-story a"),
    "ss08": ("ss08", "Flat-top three"),
    "ss10": ("ss10", "Medium symbols"),
    "ss11": ("ss11", "Outlined symbols"),
    "ss12": ("ss12", "Circle symbols"),
    "ss13": ("ss13", "Square symbols"),
    "ss14": ("ss14", "Filled symbols"),
    "ss15": ("ss15", "Small symbols"),
    "ss16": ("ss16", "Large symbols"),
    "salt": ("salt", None),
    "fwid": ("fwid", None),
    "pwid": ("pwid", None),
}
LOW = "ss20"                                         # 한글 높이로 올린 부호를 제자리로 되돌리는 기능(add_late_rules). 두 원본에 없는 우리 것이라 번호가 겹치지 않는 맨 끝에 둔다
LATE = ("pwid",)                                     # 친 글을 바꾸는 규칙(add_typed) 뒤에 도는 새 기능. 원본에서도 맨 뒤다: 전각으로 친 1ｘ1의 ｘ는 반각이 되어도 곱하기가 되지 않는다
# Allo의 기능 ← 넓힐 때 규칙을 가져올 Pretendard의 기능(같은 구실)
GROW = {"case": ("case",), "sups": ("sups",), "subs": ("subs",), "numr": ("numr",), "dnom": ("dnom",),
        "tnum": ("tnum",), "zero": ("zero",), "ss01": ("cv11",), "ss02": ("cv05", "cv08"), "ss03": ("cv02", "cv03", "cv04"), "cv01": ("cv13",), "cv03": ("cv05",), "cv04": ("cv08",)}
OWN = ("tnum", "zero")                              # Allo의 글자에는 더하지 않는 기능(Allo는 쉼표 · 마침표 · 쌍점의 폭이 본래 같아 tnum에 넣지 않았다). 나머지 기능은 Allo의 글자라도 Allo가 다루지 않는 것이면 더한다
SAME_USE = tuple((p, a) for a, ps in GROW.items() for p in ps)
SPACED = ("cv07", "cv08", "cv09", "cv10", "cv11", "cv13", "cv14", "cv16", "cv17", "cv18", "ss06", "ss07", "ss08", "salt")   # 글자의 구실이 그대로인 다른 모양: 폭 · 커닝 · 시각 크기를 바탕 글자에서 물려받는다
SEATS = ("sups", "subs", "sinf", "numr", "dnom", "fwid")      # 글자의 크기 · 자리 · 폭을 정하는 기능: 앞의 기능이 낸 다른 모양(ss01의 홑겹 a · tnum의 숫자)도 받는다. 받지 않으면 둘을 함께 켰을 때 이 기능이 사라진다
ROUND_TAG = X.ROUND[1:]                             # Allo의 '둥근 점' 기능(RoundDots)
RAISED = ".hang"                                    # 한글 높이로 옮긴 부호의 꼬리표(build_allo.add_shifted): 두 글꼴이 같은 꼬리표를 쓴다
UNMARKED = 8                                        # 조회의 표시: 결합 기호를 없는 것으로 보고 앞뒤를 견준다(а́ 뒤의 쌍점도 а 뒤의 쌍점이다)


# ── 표 읽기 ──
def _subtables(lk):
    for st in lk.SubTable:
        yield getattr(st, "ExtSubTable", st)


def raised(font):
    """{한글 높이로 옮긴 부호: 옮기기 전의 글리프}. 이름에서 꼬리표만 떼면 안 된다(uni2192.hang ← rightArrow: extra_glyphs.readable)."""
    names, codes = set(font.getGlyphOrder()), defaultdict(list)
    for c, g in font.getBestCmap().items():
        codes[g].append(c)
    return {n: g for g in font.getGlyphOrder() for n in [X.readable(g, codes.get(g)) + RAISED] if n in names}


def singles(font):
    """{기능: [{글리프: 바꾼 글리프} …]}: 하나를 하나로 바꾸는 조회만, 도는 순서대로."""
    t, out = font["GSUB"].table, {}
    for r in t.FeatureList.FeatureRecord:
        maps = [{g: h for st in _subtables(t.LookupList.Lookup[i]) for g, h in getattr(st, "mapping", {}).items() if isinstance(h, str)} for i in r.Feature.LookupListIndex]
        out.setdefault(r.FeatureTag, [m for m in maps if m])
    return out


def step(maps, g):
    """글리프 g에 조회들을 차례로 돌린 결과."""
    for m in maps:
        g = m.get(g, g)
    return g


def looks(font, high=False):
    """글자의 다른 모양을 내는 기능들(ss · cv · tnum · pnum · zero · salt)로 갈 수 있는 모양 {글리프: {다른 모양 …}}. 여러 기능을 함께 켠 것(1 → 받침 있는 1 → 그 숫자 폭)까지 따라간다.
    high: 대문자 높이의 부호('.case')처럼 case와 Allo의 calt가 내는 모양까지. 코드가 있는 글자(3x4의 ×)가 되는 것은 다른 모양이 아니다."""
    step_, out = defaultdict(set), {}
    if high:
        t, coded = font["GSUB"].table, {g for c, g in font.getBestCmap().items() if not X.private(c)}
        maps = singles(font).get("case", []) + [getattr(st, "mapping", {}) for i in sorted(_called(t, lookups_of(font, "calt"))) for st in _subtables(t.LookupList.Lookup[i])]
        for g, h in sorted((g, h) for m in maps for g, h in m.items() if isinstance(h, str) and h not in coded and not h.endswith(RAISED)):
            step_[g].add(h)
    for tag, maps in singles(font).items():
        if tag[:2] in ("ss", "cv") or tag in ("tnum", "pnum", "zero", "salt"):
            for g in sorted({g for m in maps for g in m}):      # 집합의 차례는 파이썬을 켤 때마다 다르다. 뒤에서 이 차례로 표를 짠다
                step_[g].add(step(maps, g))
    for g in step_:
        seen, todo = {g}, [g]
        while todo:
            for h in sorted(step_.get(todo.pop(), ())):
                if h not in seen:
                    seen.add(h)
                    todo.append(h)
        out[g] = sorted(seen - {g})
    return out


def lookups_of(font, tag):
    """기능이 쓰는 GSUB 조회 번호(스크립트 · 언어에 따라 다르면 모두)."""
    return sorted({i for r in font["GSUB"].table.FeatureList.FeatureRecord if r.FeatureTag == tag for i in r.Feature.LookupListIndex})


def twins(kr, allo, known):
    """같은 구실의 기능(SAME_USE)을 두 글꼴에서 맞대어 '다른 모양'의 짝을 배운다: {Pretendard 글리프: Allo 글리프}.
    known: 이미 아는 짝(글자 · 표식). 배운 것에서 다시 배운다(four → four.tf → four.tf.ss01)."""
    P, A, out = singles(kr), singles(allo), {}
    todo = list(known.items())
    while todo:
        g, a = todo.pop(0)
        for p, q in SAME_USE:
            h, b = step(P.get(p, ()), g), step(A.get(q, ()), a)
            if h != g and b != a and h not in known and h not in out:
                out[h] = b
                todo.append((h, b))
    return out


# ── 글꼴을 만들기 전: 무엇을 옮기는가 ──
class Layout:
    """옮길 규칙과 거기에 쓰이는 글리프의 짝. 만들 때 모자란 글리프를 계획(extra_glyphs.Plan)에 더한다.
    ours: {Pretendard 글리프: [우리 글리프 …]}: 첫째가 대표. means: {Pretendard 글리프: 대신하는 글자}. twin: {새 모양의 우리 이름: 바탕이 되는 Allo 글리프}."""

    def __init__(self, plan, allo, coded):
        """coded: {코드 포인트: 우리 글리프}: 한글 · CJK 괄호 · 한자. Allo와 새 글자는 계획에서 읽는다."""
        self.plan, self.kr = plan, plan.kr
        self.old, self._new = set(allo.getGlyphOrder()), []
        self.P, self.A = singles(plan.kr), singles(allo)
        clash = set(FRESH) & set(self.A)
        assert not clash, f"Allo에 이미 있는 기능 번호다: FRESH의 번호를 바꾼다: {sorted(clash)}"
        code = {**coded, **{c: plan.part[g, "wide" if X.wide(c) else "latin", False] for c, g in plan.chars.items()}, **plan.equal, **plan.acm}
        self.fresh = {plan.part[g, "wide" if X.wide(c) else "latin", False]: c for c, g in sorted(plan.chars.items(), reverse=True)}      # {새 글리프: 글자}
        self.ours, self.means, self.twin, self.late = {}, {}, {}, set()
        self.paired, self.released = defaultdict(dict), set()      # 여닫는 짝을 채운 것(pair_up) · 원본의 calt가 도로 내리는 부호(eased)
        for c, g in sorted(plan.kcm.items()):
            if c in code and not X.private(c):
                self.ours.setdefault(g, [])
                self.means.setdefault(g, []).append(c)
                if code[c] not in self.ours[g]:
                    self.ours[g].append(code[c])
        for g, a in plan.marks.items():
            self.ours.setdefault(g, [a])
        self._close()
        self.also = self._also()
        self.kindred = self._kindred()

    def _close(self):
        """규칙이 내는 글리프 가운데 없는 것을 계획에 더한다. 더한 글리프에서 다시 시작하는 규칙(₁ → …)까지 끝까지 따라간다."""
        todo = list(self.ours)
        tags = [(t, p) for t, ps in GROW.items() for p in ps] + [(t, p) for t, (p, _) in FRESH.items()]
        nested = self._nested()
        ligs = [(tag, *r) for tag in ("ccmp", "ordn", "dlig") for r in self._ligs(tag)]
        while todo:
            for g in todo:
                allo_only = all(o in self.old for o in self.ours[g])
                for tag, src in tags:
                    h = step(self.P.get(src, ()), g)
                    if h != g:
                        self._need(h, g, tag, draw=not (allo_only and tag in OWN))
                if g in nested:
                    self._need(nested[g], g, "dotless")
            todo = [h for h in self._new]
            self._new = []
            for tag, parts, h in ligs:
                if tag == "ccmp" and all(self.ours.get(p, (None,))[0] in self.old for p in parts) and not self.plan.in_allo(h):
                    continue                         # Allo의 글자에 Allo의 기호를 얹은 것(y̨)이고 글자로도 없는 것: Allo의 그림과 붙임점이 맡는다
                if h not in self.ours and all(p in self.ours for p in parts):
                    name = "_".join(self.ours[p][0].split(".")[0] for p in parts)
                    self._need(h, parts[0], None, name, [c for p in parts for c in self.means.get(p, ())])
            todo += self._new
            self._new = []

    def _need(self, h, g, tag, name=None, means=None, draw=True):
        """규칙이 내는 글리프 h의 우리 글리프를 정한다. g: 바뀌기 전 글리프. draw가 거짓이면 Allo에 있는 것만 잇는다."""
        base, plan = self.ours[g][0], self.plan
        a = plan.in_allo(h)
        if h in self.ours or not (a or draw):
            return
        self.means[h] = means if means is not None else self.means.get(g, [])
        if a:
            self.ours[h] = [a]
        elif h.endswith(RAISED) and self.kr["glyf"][h].isComposite():
            self.ours[h], _ = [X.readable(base, self.means[h]) + RAISED], self.late.add(h)      # 한글 높이로 옮긴 부호: 빌드가 나중에 만든다(apply_ss05)
        else:
            grp = "wide" if tag == "fwid" or self.means[h] and all(map(X.wide, self.means[h])) else "latin"
            o = plan.want(h, name or f"{X.readable(base, self.means[h])}.{'tf' if tag == 'tnum' else tag}", self.means[h], grp)
            self.ours[h] = [o]
            if tag in SPACED and (base in self.old or base in self.twin):
                self.twin[o] = self.twin.get(base, base)
        self._new.append(h)

    def late_pairs(self):
        """빌드가 나중에 만들 옮긴 글리프 [(원본의 부호, 옮긴 글리프) …]: 새 기능이 쓰는 것(cv12의 ․ · ‥ · …)."""
        return sorted({(g, h) for src, _ in FRESH.values() for m in self.P.get(src, ()) for g, h in m.items() if h in self.late})

    def _also(self):
        """같은 Pretendard 글리프로 볼 수 있는 Allo의 다른 글리프 {Pretendard 글리프: [Allo 글리프 …]}.
        두 글꼴에서 같은 기능이 다른 모양을 내는 곳이다: Allo의 tnum은 1을 받침 있는 one.foot.tf로 바꾸므로, tnum을 켠 채 1의 모양을 바꾸는 기능이 그것도 알아야 한다."""
        out = defaultdict(list)
        for p, q in SAME_USE:
            for g, os_ in list(self.ours.items()):
                h = step(self.P.get(p, ()), g)
                for o in os_:
                    b = step(self.A.get(q, ()), o)
                    if h != g and b != o and h in self.ours and b not in self.ours[h] and b not in out[h]:
                        out[h].append(b)
        return out

    def _kindred(self):
        """Allo의 다른 모양(홑겹 a)이 바탕인 합성 글자를 그 모양으로도 짠다 [(합성 글자, 새 모양, 바탕의 원본 글리프, {원본에서 그 바탕의 다른 모양 …})]. 원본에는 없는 것이다(ӑ · ӓ).
        Allo만 쓰면 이 글자들은 글꼴에 없어 셰이퍼가 바탕과 기호로 풀고, 그러면 홑겹 а에 기호가 얹힌다: 한 글자로 넣은 우리 것이 그보다 못해서는 안 된다.
        유니코드가 'Allo의 글자 + 결합 기호'로 푸는 글자만이다: 그리스 문자 Ϊ의 바탕은 Allo에 없으므로 원본이 정한 대로 둔다.
        두 글자를 이은 것(ǉ)과 l · I를 닮은 다른 글자(ⅼ · Ӏ · ӏ)도 원본의 기능이 바꾸지 않으므로 cv03 · cv04 · ss02에서 그대로 둔다."""
        plan, back, out = self.plan, self.back(), []

        def marked(cs):
            rows = [U.normalize("NFD", chr(c)) for c in cs]
            return all(ord(d[0]) in plan.acm and all(map(U.combining, d[1:])) for d in rows) and any(U.combining(d[-1]) for d in rows)

        for tag in GROW:
            if tag[:2] not in ("ss", "cv"):
                continue
            done = {g for g in self.pairs(GROW[tag])} | {n for n, *_ in out}
            for n, (g, cps, grp, parts, turn) in list(plan.comps.items()):
                b = step(self.A[tag], parts[0])
                if b == parts[0] or n in done or grp != "latin" or turn or not marked({*cps, *plan.stands.get(n, ())}):
                    continue
                new, k = f"{n}.{tag}", back[parts[0]]
                assert new not in plan.taken, new
                plan.taken.add(new)
                plan.comps[new] = (g, [], grp, [b, *parts[1:]], None)
                plan.stands[new] = {*cps, *plan.stands.get(n, ())}
                out.append((n, new, k, {step(self.P.get(p, ()), k) for p in GROW[tag]} - {k}))
        return out

    def _nested(self):
        """ccmp의 문맥 규칙(위에 기호가 붙으면 점 없는 i · j로)이 부르는 바꿈 {글리프: 바꾼 글리프}."""
        t, out = self.kr["GSUB"].table, {}
        for i in lookups_of(self.kr, "ccmp"):
            for st in _subtables(t.LookupList.Lookup[i]):
                for r in getattr(st, "SubstLookupRecord", None) or []:
                    for s in _subtables(t.LookupList.Lookup[r.LookupListIndex]):
                        out.update({g: h for g, h in getattr(s, "mapping", {}).items() if isinstance(h, str)})
        return out

    def _ligs(self, tag):
        """기능이 쓰는 이음 규칙 [((글리프 …), 결과)]."""
        t = self.kr["GSUB"].table
        return [((g, *l.Component), l.LigGlyph) for i in lookups_of(self.kr, tag) for st in _subtables(t.LookupList.Lookup[i])
                for g, ls in getattr(st, "ligatures", {}).items() for l in ls]

    def spacing(self):
        """폭을 바탕 글자와 같게 둘 새 모양 {우리 이름: Allo 글리프}: 원본에서 두 모양의 폭이 세 마스터 모두에서 같은 것."""
        def widths(g):
            out = []
            for gs in self.plan.sets:
                q = gs[g]
                q.draw(X.BoundsPen(gs))
                out.append(q.width)
            return out

        back = self.back()
        return {n: a for n, a in self.twin.items() if widths(back[n]) == widths(back[a])}

    def small(self):
        """첨자와 분수의 작은 글자 {원본 글리프: (기능, 바탕 글자)}: 유니코드가 한 글자의 첨자로 적은 것(ʰ · ᶿ · ₔ)과, 원본의 기능이 내는 것."""
        out = {}
        for c, g in sorted(self.plan.kcm.items()):
            of = X.small_of(c)
            if of:
                out.setdefault(g, of)
        for tag in ("sups", "subs", "numr", "dnom"):
            for g, cs in self.means.items():
                h = step(self.P.get(tag, ()), g)
                if h != g and cs:
                    out.setdefault(h, (tag, chr(cs[0])))
        return out

    def back(self):
        """{우리 글리프: 그것을 대표하는 Pretendard 글리프}: 글자로 이어진 짝이 먼저다."""
        out = {}
        for g, os_ in self.ours.items():
            for o in os_:
                out.setdefault(o, g)
        return out

    # ── 규칙 모으기 ──
    def pairs(self, sources):
        """Pretendard 기능들의 바꿈을 우리 글리프로 {글리프: 바꾼 글리프}. 바꾼 글리프의 짝이 여럿이면(a와 а가 원본에서는 한 글리프다) Allo가 그 글자를 바꾸는 것을 고른다."""
        out = {}
        for table in (self.ours, self.also):
            for g, os_ in table.items():
                for src in sources:
                    h = step(self.P.get(src, ()), g)
                    if h != g and h in self.ours:
                        for o in os_:
                            to = next((b for b in (self.ours[h][0], *getattr(self, "also", {}).get(h, ())) if any(step(self.A.get(a, ()), o) == b for _, a in SAME_USE)), self.ours[h][0])
                            if o != to:
                                out.setdefault(o, to)
        for n, new, k, forms in getattr(self, "kindred", ()):
            if any(step(self.P.get(src, ()), k) in forms for src in sources):
                out.setdefault(n, new)
        for src in sources:
            for g, h in self.paired.get(src, {}).items():
                out.setdefault(g, h)
        return out

    def eased(self, src):
        """기능 src가 올리는 부호 가운데 원본의 calt가 소문자 옆에서 도로 내리는 것 {우리 글리프: 바꾼 글리프}(ss03의 쌍점). self.released: {(부호, 올린 부호) …}(build_allo.extra_plan이 채운다)."""
        back = {o for table in self.P.get(src, ()) for v in table.items() if v in self.released for o in self.ours.get(v[0], ())}
        return {g: h for g, h in self.pairs((src,)).items() if g in back}

    def grown(self, tag):
        """Allo의 기능 tag에 더할 바꿈: Allo가 이미 다루는 글리프는 빼고, OWN이면 새 글자만."""
        done = {g for m in self.A.get(tag, ()) for g in m}
        return {g: h for g, h in self.pairs(GROW[tag]).items() if g not in done and (tag not in OWN or g not in self.old)}


# ── 글꼴에 싣기: 모양 바꿈(GSUB) ──
def alike(font, twins, acts=True):
    """글리프 n이 지금까지 실린 GSUB의 모든 조회에서 g와 똑같이 다뤄지게 한다. twins: [(g, n) …]. acts가 거짓이면 앞뒤를 보는 무리에만 넣는다: 옆 글자는 g 옆에서처럼 바뀌지만 n은 바뀌지 않는다."""
    rank = font.getReverseGlyphMap(rebuild=True)
    for st in (st for lk in font["GSUB"].table.LookupList.Lookup for st in _subtables(lk)):
        for g, n in twins:
            covs = [c for k in ("Backtrack", "LookAhead", *(("Input",) if acts else ())) for c in getattr(st, k + "Coverage", None) or ()]
            of = [getattr(getattr(st, k + "ClassDef", None), "classDefs", {}) for k in ("Backtrack", "LookAhead", *(("Input",) if acts else ()))]
            if acts:
                whole, ligs = getattr(st, "Coverage", None), getattr(st, "ligatures", {})
                assert not whole or g not in whole.glyphs or st.Format == 2, "글리프를 하나씩 적은 문맥 규칙은 다루지 않는다"
                covs += [whole] if whole else []
                of += [getattr(st, "mapping", {}), getattr(st, "alternates", {})]
                for a, ls in ligs.items():         # 둘째부터의 글자가 g인 이음은 n으로도
                    ligs[a] = [q for l in ls for q in [l, *(_joining(l, r) for r in itertools.product(*((c, n) if c == g else (c,) for c in l.Component)) if list(r) != list(l.Component))]]
                if g in ligs:
                    ligs[n] = [_joining(l, l.Component) for l in ligs[g]]
            for c in covs:
                c.glyphs = sorted({*c.glyphs, n}, key=rank.get) if g in c.glyphs else c.glyphs
            for m in of:
                if m.get(g):
                    m[n] = m[g]


def _joining(l, rest):
    """이음 규칙 l에서 둘째부터의 글자를 rest로 바꾼 사본."""
    q = copy.copy(l)
    q.Component = list(rest)
    return q


def add_feature(font, table, tag, lookups, params=None, langs=None):
    """GSUB · GPOS의 기능 tag에 조회를 단다. 없는 기능이면 만들어 모든 스크립트 · 언어에(langs를 주면 그 (스크립트, 언어)에만) 단다.
    있는 기능이면 그 기능이 달려 있지 않던 스크립트 · 언어에도 기본 칸의 것을 단다: Allo의 GPOS에서 그리스 문자(grek)에는 kern만 있어, 그대로 두면 β̂의 기호가 글자에 붙지 않는다.
    기능 목록은 꼬리표의 알파벳 순서여야 하므로 가운데에 끼우고 번호를 옮긴다."""
    t = font[table].table
    recs = t.FeatureList.FeatureRecord
    if getattr(t, "FeatureVariations", None):
        raise RuntimeError(f"{table}에 FeatureVariations가 있다: 기능 번호를 옮기는 처리를 더해야 한다")
    if langs is None and any(r.FeatureTag == tag for r in recs):
        for r in recs:
            if r.FeatureTag == tag:
                r.Feature.LookupListIndex = list(r.Feature.LookupListIndex) + [i for i in lookups if i not in r.Feature.LookupListIndex]
                r.Feature.LookupCount = len(r.Feature.LookupListIndex)
        spots = [ls for s in t.ScriptList.ScriptRecord for ls in [s.Script.DefaultLangSys] + [r.LangSys for r in s.Script.LangSysRecord] if ls is not None]
        usual = next(i for ls in spots for i in ls.FeatureIndex if recs[i].FeatureTag == tag)
        for ls in spots:
            if all(recs[i].FeatureTag != tag for i in ls.FeatureIndex):
                ls.FeatureIndex = sorted([*ls.FeatureIndex, usual])
                ls.FeatureCount = len(ls.FeatureIndex)
        return
    at = next((i for i, r in enumerate(recs) if r.FeatureTag > tag), len(recs))
    new = ot.FeatureRecord()
    new.FeatureTag, new.Feature = tag, ot.Feature()
    new.Feature.FeatureParams, new.Feature.LookupListIndex, new.Feature.LookupCount = params, list(lookups), len(lookups)
    recs.insert(at, new)
    t.FeatureList.FeatureCount = len(recs)
    for s in t.ScriptList.ScriptRecord:
        for lt, ls in [("dflt", s.Script.DefaultLangSys)] + [(r.LangSysTag, r.LangSys) for r in s.Script.LangSysRecord]:
            if ls is None:
                continue
            on = langs is None or (s.ScriptTag, lt) in langs
            ls.FeatureIndex = sorted([i + (i >= at) for i in ls.FeatureIndex] + ([at] if on else []))
            ls.FeatureCount = len(ls.FeatureIndex)
            if ls.ReqFeatureIndex != 0xFFFF and ls.ReqFeatureIndex >= at:
                ls.ReqFeatureIndex += 1


def always_on(font, lookups):
    """덧붙인 GSUB 조회를 늘 켜져 있게 단다: calt와 rclt에 함께.

    calt에만 달면 한글 문장에서 돌지 않는 곳이 있다(2026-12-24에 발견). HarfBuzz는 한글을 배열할 때 calt를 끄고(14.2 · Chrome 145에서 확인),
    크롬은 자간(letter-spacing)을 준 문장에서도 끈다(159에서 확인). rclt는 끌 수 없는 문맥 바꿈이라 두 경우 모두 돈다. calt는 rclt를 모르는 프로그램을 위해 남긴다.
    조회는 번호 순서로 돌고 바꾼 글리프는 다시 바뀌지 않으므로 두 곳에 달아도 결과가 같다. CoreText(맥 · iOS)의 결과도 calt만일 때와 같다."""
    for tag in ("calt", "rclt"):
        add_feature(font, "GSUB", tag, lookups)


def add_language(font, table, script, lang):
    """스크립트에 언어 칸이 없으면 기본 칸을 베껴 만든다(언어 칸은 기본 칸의 기능을 물려받지 않으므로 모두 옮겨 적는다)."""
    for s in font[table].table.ScriptList.ScriptRecord:
        if s.ScriptTag == script and all(r.LangSysTag != lang for r in s.Script.LangSysRecord):
            r = ot.LangSysRecord()
            r.LangSysTag, r.LangSys = lang, copy.deepcopy(s.Script.DefaultLangSys)
            s.Script.LangSysRecord = sorted(s.Script.LangSysRecord + [r], key=lambda r: r.LangSysTag)
            s.Script.LangSysCount = len(s.Script.LangSysRecord)


def _params(font, tag, label):
    """기능의 이름(앱의 기능 목록에 보인다)을 이름표에 넣고 그 번호를 가리키는 표를 만든다."""
    if not label:
        return None
    nid = font["name"].addMultilingualName({"en": label}, ttFont=font, mac=False, minNameID=256)
    if tag.startswith("cv"):
        p = ot.FeatureParamsCharacterVariants()
        p.Format, p.FeatUILabelNameID, p.FeatUITooltipTextNameID, p.SampleTextNameID = 0, nid, 0, 0
        p.NumNamedParameters, p.FirstParamUILabelNameID, p.CharCount, p.Character = 0, 0, 0, []
        return p
    p = ot.FeatureParamsStylisticSet()
    p.Version, p.UINameID = 0, nid
    return p


class Rules:
    """GSUB에 조회를 덧붙이는 손. 같은 바꿈 표는 하나만 둔다."""

    def __init__(self, font, layout):
        self.font, self.l = font, layout
        self.list = font["GSUB"].table.LookupList
        self.rank = font.getReverseGlyphMap(rebuild=True)
        self.have = set(font.getGlyphOrder())
        self._single = {}

    def push(self, lk):
        self.list.Lookup.append(lk)
        self.list.LookupCount = len(self.list.Lookup)
        return self.list.LookupCount - 1

    def single(self, mapping):
        mapping = {g: h for g, h in mapping.items() if g in self.have and h in self.have}
        if not mapping:
            return None
        key = tuple(sorted(mapping.items()))
        if key not in self._single:
            self._single[key] = self.push(otl.buildLookup([otl.buildSingleSubstSubtable(dict(sorted(mapping.items(), key=lambda t: self.rank[t[0]])))]))
        return self._single[key]

    def alternates(self, mapping):
        return self.push(otl.buildLookup([otl.buildAlternateSubstSubtable(dict(sorted(mapping.items(), key=lambda t: self.rank[t[0]])))]))

    def ligatures(self, rules, own=True):
        """rules: [((Pretendard 글리프 …), 결과)] → 우리 글리프의 이음 조회. 없는 글리프가 낀 규칙은 뺀다. own=False면 Allo의 글자끼리의 규칙 가운데 결과가 Allo의 글자이거나(ı + ́),
        유니코드가 그 글자와 같다고 하지 않은 것(ı + ̌)도 뺀다: Allo의 붙임점이 같은 모양을 낸다."""
        out, chars = {}, lambda parts: {U.normalize("NFC", "".join(map(chr, cs))) for cs in itertools.product(*(self.l.means.get(p) or (0,) for p in parts))}
        for parts, h in rules:
            if h in self.l.ours and all(p in self.l.ours for p in parts) and self.l.ours[h][0] in self.have:
                for combo in itertools.product(*(self.l.ours[p] for p in parts)):
                    if all(g in self.have for g in combo) and (own or not set(combo) <= self.l.old or self.l.ours[h][0] not in self.l.old and chars(parts) & chars((h,))):
                        out.setdefault(combo, self.l.ours[h][0])
        if not out:
            return None
        return self.push(otl.buildLookup([otl.buildLigatureSubstSubtable(out)]))

    def coverage(self, glyphs, kin=None):
        """Pretendard 글리프 묶음 → 우리 글리프 묶음. kin: {글리프: 함께 넣을 다른 모양들}(looks)."""
        gl = {o for g in glyphs for o in self.l.ours.get(g, ()) if o in self.have}
        gl |= {h for g in gl for h in (kin or {}).get(g, ())}
        return otl.buildCoverage(sorted(gl, key=self.rank.get), self.rank) if gl else None

    def called(self, i, now, kin=None):
        """문맥 규칙이 부르는 조회 i를 옮긴다. now: 그 자리에 올 수 있는 우리 글리프. kin: coverage를 보라."""
        sts = list(_subtables(self.l.kr["GSUB"].table.LookupList.Lookup[i]))
        if {type(st).__name__ for st in sts} == {"SingleSubst"}:
            m = {o: self.l.ours[h][0] for st in sts for g, h in st.mapping.items() if h in self.l.ours for o in self.l.ours.get(g, ())}
            for g, h in list(m.items()):
                for k in (kin or {}).get(g, ()):
                    m.setdefault(k, h)
            return self.single({o: h for o, h in m.items() if o in now})
        return self.moved(i)

    def contexts(self, i, kin=None):
        """Pretendard의 문맥 조회 i를 옮긴다(형식 1 · 3). kin: coverage를 보라."""
        t, out = self.l.kr["GSUB"].table, []
        for st in _subtables(t.LookupList.Lookup[i]):
            if type(st).__name__ != "ChainContextSubst":
                continue
            if st.Format == 3:
                rules = [([c.glyphs for c in st.BacktrackCoverage], [c.glyphs for c in st.InputCoverage], [c.glyphs for c in st.LookAheadCoverage], st.SubstLookupRecord)]
            else:
                assert st.Format == 1, "옮기지 못하는 문맥 형식"
                rules = [([[g] for g in r.Backtrack], [[first]] + [[g] for g in r.Input], [[g] for g in r.LookAhead], r.SubstLookupRecord)
                         for first, rs in zip(st.Coverage.glyphs, st.ChainSubRuleSet) for r in rs.ChainSubRule]
            for back, now, ahead, recs in rules:
                bt, inp, la = ([self.coverage(gs, kin) for gs in side] for side in (back, now, ahead))
                if any(c is None for c in bt + inp + la):
                    continue
                cst = ot.ChainContextSubst()
                cst.Format, cst.BacktrackCoverage, cst.InputCoverage, cst.LookAheadCoverage, cst.SubstLookupRecord = 3, bt, inp, la, []
                for r in recs:
                    k = self.called(r.LookupListIndex, inp[r.SequenceIndex].glyphs, kin)
                    if k is not None:
                        x = ot.SubstLookupRecord()
                        x.SequenceIndex, x.LookupListIndex = r.SequenceIndex, k
                        cst.SubstLookupRecord.append(x)
                if not cst.SubstLookupRecord:
                    continue
                cst.BacktrackGlyphCount, cst.InputGlyphCount, cst.LookAheadGlyphCount, cst.SubstCount = len(bt), len(inp), len(la), len(cst.SubstLookupRecord)
                out.append(cst)
        if not out:
            return None
        lk = ot.Lookup()
        lk.LookupType, lk.LookupFlag, lk.SubTable, lk.SubTableCount = 6, 0, out, len(out)
        return self.push(lk)

    def cased(self, m):
        """글자를 글자로 바꾸는 표 m에 대소문자의 짝을 채운 것: 원본의 루마니아어 규칙에는 ţ → ț만 있고 Ţ → Ț가 없다."""
        cm = self.font.getBestCmap()
        code = {g: c for c, g in sorted(cm.items(), reverse=True)}
        other = lambda g: cm.get(ord(chr(code[g]).swapcase())) if g in code and len(chr(code[g]).swapcase()) == 1 else None
        return {**{other(g): other(h) for g, h in m.items() if None not in (other(g), other(h))}, **m}

    def moved(self, i, own=True, kin=None, cased=False):
        """Pretendard의 조회 i를 종류에 맞게 옮긴다. 옮길 것이 없으면 None. own: ligatures를, kin: coverage를, cased: 그 이름의 것을 보라."""
        lk = self.l.kr["GSUB"].table.LookupList.Lookup[i]
        kinds = {type(st).__name__ for st in _subtables(lk)}
        if kinds == {"SingleSubst"}:
            m = {g: h for st in _subtables(lk) for g, h in st.mapping.items()}
            m = {o: self.l.ours[h][0] for g, h in m.items() if h in self.l.ours for o in self.l.ours.get(g, ())}
            return self.single(self.cased(m) if cased else m)
        if kinds == {"LigatureSubst"}:
            return self.ligatures([((g, *l.Component), l.LigGlyph) for st in _subtables(lk) for g, ls in st.ligatures.items() for l in ls], own)
        if kinds == {"ChainContextSubst"}:
            return self.contexts(i, kin)
        raise SystemExit(f"옮기지 못하는 조회 종류: {kinds}")


def add_fresh(font, layout, tags):
    """Allo에 없는 기능(FRESH) 가운데 tags를 싣는다. 한글 높이로 옮긴 글리프를 내는 것은 그 글리프를 만든 뒤에 싣는다(add_late_rules). 반환: {기능: 규칙 수}."""
    r, count = Rules(font, layout), {}
    for tag in tags:
        src, label = FRESH[tag]
        k = r.single({g: h for g, h in layout.pairs((src,)).items() if not h.endswith(RAISED) and g not in layout.eased(src)})
        if k is not None:
            add_feature(font, "GSUB", tag, [k], _params(font, tag, label))
            count[tag] = _size(r.list.Lookup[k])
    return count


def one_sided(font, maps):
    """기능의 표 maps가 여닫는 짝의 한쪽만 바꾸는 부호 [(빠진 쪽의 글자, 짝의 글자) …]."""
    cm = font.getBestCmap()
    named = {U.name(chr(c), ""): c for c in cm if U.category(chr(c)) in ("Ps", "Pe", "Pi", "Pf")}
    other = {c: named.get(n.replace("LEFT", "RIGHT") if "LEFT" in n else n.replace("RIGHT", "LEFT")) for n, c in named.items()}
    return sorted((c, o) for c, o in other.items() if o not in (None, c) and cm[c] not in maps and cm[o] in maps and cm[c] != cm[o])


def pair_up(font, layout, rounds):
    """여닫는 짝의 한쪽만 바꾸는 기능을 채운다: 원본의 전각(fwid)에는 ”만 없어 “가”의 여는 쪽만 전각이 된다. 한 겹의 따옴표(’)가 그 기능에서 칸에 놓인 대로 두 겹의 것을 놓는다. add_rules보다 먼저 부른다. 반환: 새 글리프."""
    cm, out = font.getBestCmap(), []
    named = {U.name(chr(c), ""): g for c, g in cm.items()}
    for tag, src in [(t, p) for t, ps in GROW.items() for p in ps] + [(t, p) for t, (p, _) in FRESH.items()]:
        maps = layout.pairs((src,))
        for c, _ in one_sided(font, maps):
            like, new = maps.get(named.get(U.name(chr(c)).replace("DOUBLE", "SINGLE"))), X.tagged(font, cm[c], "." + tag)
            parts = font["glyf"][like].components if like and font["glyf"][like].isComposite() else ()
            assert len(parts) == 1, f"기능 {tag}가 {chr(c)}의 짝만 바꾼다: 본뜰 글리프가 없다"
            X.copied(font, like, new)
            font["glyf"][new].components[0].glyphName = cm[c]
            font["glyf"][new].recalcBounds(font["glyf"])
            layout.paired[src][cm[c]] = new
            out.append(new)
    rounds.twins(out)
    return out


def add_rules(font, layout):
    """모양을 바꾸는 규칙을 싣는다. 한글 높이로 옮기는 규칙(늘 켜져 있다)보다 앞에 두어야 하므로 그 전에 부른다. 반환: {기능: 규칙 수}."""
    r, kr, count = Rules(font, layout), layout.kr, {}
    # 1) 글자를 짜 맞추는 규칙 · 언어에 따른 모양이 먼저다. Allo의 글자끼리 짜 맞추는 것(ı + ́ → í)은 넣지 않는다: Allo는 붙임점으로 같은 모양을 낸다
    ks = [k for k in (r.moved(i, own=False) for i in lookups_of(kr, "ccmp")) if k is not None]
    add_feature(font, "GSUB", "ccmp", ks)
    count["ccmp"] = sum(_size(r.list.Lookup[k]) for k in ks)
    for s in kr["GSUB"].table.ScriptList.ScriptRecord:
        for rec in s.Script.LangSysRecord:
            fs = [kr["GSUB"].table.FeatureList.FeatureRecord[i] for i in rec.LangSys.FeatureIndex]
            ks = [k for f in fs if f.FeatureTag == "locl" for k in (r.moved(i, cased=True) for i in f.Feature.LookupListIndex) if k is not None]
            if ks and any(q.ScriptTag == s.ScriptTag for q in font["GSUB"].table.ScriptList.ScriptRecord):
                add_language(font, "GSUB", s.ScriptTag, rec.LangSysTag)
                add_feature(font, "GSUB", "locl", ks, langs={(s.ScriptTag, rec.LangSysTag)})
                count[f"locl {rec.LangSysTag.strip()}"] = sum(_size(r.list.Lookup[k]) for k in ks)
    # 2) Allo의 기능을 새 글자까지 넓힌다
    grown = {}
    for tag in GROW:
        k = r.single(layout.grown(tag))
        if k is not None:
            grown[tag] = k
            add_feature(font, "GSUB", tag, [k])
            count[tag] = _size(r.list.Lookup[k])
    # 3) 새 기능
    count.update(add_fresh(font, layout, [tag for tag in FRESH if tag not in LATE]))
    subs = [i for q in font["GSUB"].table.FeatureList.FeatureRecord if q.FeatureTag == "subs" for i in q.Feature.LookupListIndex]
    add_feature(font, "GSUB", "sinf", sorted(set(subs)))
    wide_of, tab = {g: h for m in singles(font)["tnum"] for g, h in m.items()}, {}      # pnum은 tnum을 거꾸로 한 것이다
    for g, h in wide_of.items():
        tab.setdefault(h, g)
    for g, h in layout.pairs(("pnum",)).items():
        if h in r.have and (g not in tab or wide_of.get(h) == g):        # 같은 숫자 폭 글리프로 가는 것이 둘이면(1과 받침 있는 1) 원본이 되돌리는 쪽
            tab[g] = h
    add_feature(font, "GSUB", "pnum", [r.single(tab)])
    count["pnum"] = len(tab)
    kin = looks(font)                        # 1a · 2o의 숫자와 글자가 다른 모양(숫자 폭 · 홑겹 a)으로 바뀐 뒤에도 서수가 된다
    for tag in ("ordn", "dlig"):
        ks = [k for k in (r.moved(i, kin=kin) for i in lookups_of(kr, tag)) if k is not None]
        if ks:
            add_feature(font, "GSUB", tag, ks)
            count[tag] = sum(_size(r.list.Lookup[k]) for k in ks)
    return count


def add_late_rules(font, layout, more=None):
    """한글 높이로 옮긴 글리프를 쓰는 기능(가운데 말줄임표), 다른 모양에서도 도는 첨자 · 전각(SEATS), 모든 다른 모양을 한데 모은 aalt. 옮긴 글리프를 만든 뒤에 부른다.
    소문자 옆에서는 올리지 않는 부호(Layout.eased: 쌍점)는 늘 켜진 규칙이 올린 것만 받는다: 어디서 올릴지는 그 규칙이 이미 정했다.
    LOW는 늘 켜진 규칙(always_on)이 올린 부호를 모두 올리기 전의 글리프로 되돌린다. 끌 수 없는 규칙을 끄는 길이다: 사파리는 calt · rclt를 CSS로 끄지 못하고, 앱에는 rclt를 끄는 단추가 없다.
    Allo의 규칙(화살표 · 대문자 옆의 괄호)은 앞에서 이미 돌았으므로 그대로다. 높이를 따로 고른 것(cv15의 쌍점 · cv12의 말줄임표)은 되돌리지 않는다: 하나는 앞에서 다른 글리프로 바꾸고, 하나는 뒤에서 돈다.
    more: 맨 끝에 실으려고 떼어 둔 기능 {기능: [{글리프: 바꾼 글리프} …]}(RoundDots): aalt에는 넣는다."""
    r, count, up = Rules(font, layout), {}, {g: h for h, g in raised(font).items()}
    rows = [(tag, {up[g]: h for g, h in layout.eased(src).items()}, label) for tag, (src, label) in FRESH.items()]
    rows += [(LOW, {h: g for g, h in up.items()}, "Latin-height punctuation")]
    rows += [(tag, {g: h for g, h in layout.pairs((src,)).items() if h.endswith(RAISED)}, label) for tag, (src, label) in FRESH.items()]
    for tag, mapping, label in rows:
        k = r.single(mapping)
        if k is not None:
            has = any(q.FeatureTag == tag for q in font["GSUB"].table.FeatureList.FeatureRecord)
            add_feature(font, "GSUB", tag, [k], None if has else _params(font, tag, label))
            count[tag] = _size(r.list.Lookup[k])
    count["함께 켠 기능"] = 0
    kin = looks(font, high=True)                 # Allo의 calt는 대문자 · 숫자 옆의 괄호를 먼저 '.case'로 바꾼다: (A)에서도 전각 · 분수의 괄호가 되어야 한다
    for tag in SEATS:
        maps = singles(font).get(tag, ())
        done = {g for m in maps for g in m}
        add = {h: step(maps, g) for g in sorted(done, key=r.rank.get) for h in kin.get(g, ()) if h not in done and h != step(maps, g)}
        k = r.single(add)
        if k is not None:
            add_feature(font, "GSUB", tag, [k])
            count["함께 켠 기능"] += len(add)
    every = defaultdict(list)
    for tag, maps in sorted({**singles(font), **(more or {})}.items()):
        if tag in ("aalt", "calt", "rclt", "ccmp", "locl"):
            continue
        for g in sorted({g for m in maps for g in m}):
            h = step(maps, g)
            if h != g and h not in every[g]:
                every[g].append(h)
    add_feature(font, "GSUB", "aalt", [r.alternates({g: v for g, v in every.items() if v})])
    count["aalt"] = sum(1 for v in every.values() if v)
    return count


def _size(lk):
    return sum(len(getattr(st, "mapping", ())) or sum(map(len, getattr(st, "ligatures", {}).values())) or 1 for st in _subtables(lk))


def grow_calt(font, layout):
    """Allo의 문맥 규칙(calt · clig)이 새 글자에서도 돌게 한다. Allo의 대문자가 모두 든 무리에는 새 대문자를, 소문자가 모두 든 무리에는 새 소문자를,
    둘 다 모두 든 무리에는 라틴 크기의 새 글자를 모두 넣는다. 그 무리가 '바꾸는 글리프(괄호)만 빼고 전부'이면 괄호의 짝을 찾아가는 규칙이므로 한글 · 한자 · 가나도 넣는다:
    빠지면 '(TV 프로그램)'의 두 괄호가 다른 높이에 놓인다. Allo의 글리프는 빼지도 더하지도 않는다. 반환: 넓힌 무리 수."""
    cat = lambda c: U.category(chr(c))
    fresh = {g: c for g, c in layout.fresh.items() if not X.wide(c)}
    upper, lower = ({g for c, g in layout.plan.acm.items() if cat(c) == k and not X.private(c)} for k in ("Lu", "Ll"))
    new_upper, new_lower = {g for g, c in fresh.items() if cat(c) in ("Lu", "Lt")}, {g for g, c in fresh.items() if cat(c) == "Ll"}
    new_any = {g for g, c in fresh.items() if cat(c)[0] not in "ZC" and cat(c) not in ("Ps", "Pe")}
    wide = {g for c, g in font.getBestCmap().items() if X.wide(c) and cat(c)[0] not in "ZC" and cat(c) not in ("Ps", "Pe")}
    rank, n = font.getReverseGlyphMap(rebuild=True), 0

    def more(s, now):
        """무리 s에 더할 글리프. now: 그 규칙이 바꾸는 자리에 오는 글리프."""
        for of in (upper, lower):                # 한두 글자가 빠진 무리를 말없이 지나치면 새 글자 · 한글이 그 규칙에서 빠진다(Allo의 판을 올릴 때)
            assert of <= s or len(of - s) * 10 > len(of), f"Allo의 문맥 규칙에서 글자의 무리에 몇 자가 빠져 있다: grow_calt의 조건을 다시 본다: {sorted(of - s)}"
        if upper | lower <= s:
            return (new_any | (set() if s & now else wide)) - s
        return (new_upper if upper <= s else new_lower if lower <= s else set()) - s

    for i in sorted({*lookups_of(font, "calt"), *lookups_of(font, "clig")}):
        for st in _subtables(font["GSUB"].table.LookupList.Lookup[i]):
            if getattr(st, "Format", 0) == 2:                        # 무리를 갈래표로 적은 규칙. 한 글리프는 한 갈래에만 든다
                now = {g for g, k in st.InputClassDef.classDefs.items() if k}
                for of in (st.BacktrackClassDef.classDefs, st.LookAheadClassDef.classDefs):
                    for k in sorted({*of.values()} - {0}):
                        add = {g for g in more({g for g, q in of.items() if q == k}, now) if not of.get(g)}
                        of.update((g, k) for g in sorted(add, key=rank.get))
                        n += bool(add)
                continue
            now = {g for c in getattr(st, "InputCoverage", None) or [] for g in c.glyphs}
            for c in [c for k in ("BacktrackCoverage", "LookAheadCoverage") for c in getattr(st, k, None) or []]:
                add = more(set(c.glyphs), now)
                if add:
                    c.glyphs = sorted({*c.glyphs, *add}, key=rank.get)
                    n += 1
    return n


def reorder(font, order):
    """GSUB의 조회를 order(지금 번호의 차례)대로 다시 늘어놓고, 조회를 번호로 가리키는 기능과 문맥 규칙을 모두 고친다. 조회는 어느 기능의 것이든 늘어놓은 차례로 돈다."""
    t = font["GSUB"].table
    look, at = t.LookupList.Lookup, {i: k for k, i in enumerate(order)}
    assert len(at) == len(look) and not getattr(t, "FeatureVariations", None) and all(type(st).__name__ != "ContextSubst" for lk in look for st in _subtables(lk)), "번호를 옮길 줄 모르는 표가 있다"
    for f in {id(r.Feature): r.Feature for r in t.FeatureList.FeatureRecord}.values():      # 여러 곳이 함께 쓰는 것을 두 번 옮기지 않는다
        f.LookupListIndex = sorted(at[i] for i in f.LookupListIndex)
    for q in {id(q): q for lk in look for q in _records(lk)}.values():
        q.LookupListIndex = at[q.LookupListIndex]
    t.LookupList.Lookup = [look[i] for i in order]


def over_marks(font):
    """Allo가 대문자 · 숫자 · 괄호 곁의 부호를 대문자 높이의 것(case)으로 바꾸는 문맥 조회(calt)마다, 결합 기호를 건너뛰고 보는 사본을 바로 뒤에 하나씩 둔다.
    Allo의 조회는 결합 기호도 글자로 세어, 강세를 적은 'А́-Б'의 붙임표가 'А-Б'와 다른 높이에 온다. Allo처럼 calt에만 단다. 반환: 사본의 수.
    바로 뒤여야 사본이 보는 글이 그 조회가 본 글과 같다: 글자는 아직 이은 글자(f_t)나 다른 모양(ss01의 a.1)이 되지 않았고, 언어에 따른 모양(불가리아어의 Д)은 이미 되어 있다. 달라진 것은 그 조회가 바꾼 부호뿐이다 →
    앞을 내다보는 무리에 바꾼 부호도 넣는다(뒤돌아보는 자리에는 그 조회가 볼 때에도 바꾼 부호가 있었다). 그래서 결합 기호가 없는 글에서는 사본이 아무 일도 하지 않는다."""
    t, rank = font["GSUB"].table, font.getReverseGlyphMap(rebuild=True)
    look, high, new = t.LookupList.Lookup, {p for m in singles(font).get("case", []) for p in m.items()}, {}
    for i in lookups_of(font, "calt"):
        pairs = {p for k in _called(t, {i}) for st in _subtables(look[k]) for p in getattr(st, "mapping", {}).items()}
        if pairs and pairs <= high and not look[i].LookupFlag:
            new[i] = len(look)
            look.append(copy.deepcopy(look[i]))
            look[-1].LookupFlag = UNMARKED
            for st in _subtables(look[-1]):
                for cover in getattr(st, "LookAheadCoverage", None) or ():
                    cover.glyphs = sorted({*cover.glyphs} | {h for g, h in pairs if g in cover.glyphs}, key=rank.get)
                of = getattr(getattr(st, "LookAheadClassDef", None), "classDefs", {})
                of.update({h: of[g] for g, h in pairs if g in of})
    t.LookupList.LookupCount = len(look)
    add_feature(font, "GSUB", "calt", [*new.values()])
    reorder(font, [k for i in range(len(look) - len(new)) for k in (i, new.get(i)) if k is not None])
    return len(new)


def chain(back, now, ahead, use, rank):
    """문맥 규칙 하나(형식 3). back · now · ahead: 자리마다 글리프의 모음(back은 가까운 것부터). use: 첫 자리에 돌릴 조회: None이면 '이런 자리에서는 바꾸지 않는다'가 된다."""
    st = ot.ChainContextSubst()
    st.Format, st.SubstLookupRecord = 3, []
    st.BacktrackCoverage, st.InputCoverage, st.LookAheadCoverage = ([otl.buildCoverage(sorted(g, key=rank.get), rank) for g in side] for side in (back, now, ahead))
    st.BacktrackGlyphCount, st.InputGlyphCount, st.LookAheadGlyphCount = len(back), len(now), len(ahead)
    if use is not None:
        r = ot.SubstLookupRecord()
        r.SequenceIndex, r.LookupListIndex = 0, use
        st.SubstLookupRecord = [r]
    st.SubstCount = len(st.SubstLookupRecord)
    return st


def chain_lookup(subtables, flag=0):
    """문맥 규칙을 묶은 조회. 앞의 것부터 견주어 처음 맞는 것 하나만 쓰인다. flag: UNMARKED면 결합 기호를 건너뛰고 본다."""
    lk = ot.Lookup()
    lk.LookupType, lk.LookupFlag, lk.SubTable, lk.SubTableCount = 6, flag, subtables, len(subtables)
    return lk


def _barred(font, tag):
    """기능 tag의 문맥 규칙이 '바로 옆에 있으면 바꾸지 않는다'고 적은 글리프 (앞, 뒤)."""
    out = set(), set()
    for i in lookups_of(font, tag):
        for st in _subtables(font["GSUB"].table.LookupList.Lookup[i]):
            if getattr(st, "Format", 0) == 2:
                still = [r for s in st.ChainSubClassSet if s for r in s.ChainSubClassRule if not r.SubstLookupRecord]
                for side, of, name in ((0, st.BacktrackClassDef.classDefs, "Backtrack"), (1, st.LookAheadClassDef.classDefs, "LookAhead")):
                    ks = {getattr(r, name)[0] for r in still if getattr(r, name)}
                    out[side].update(g for g, k in of.items() if k in ks)
            elif getattr(st, "Format", 0) == 3 and not st.SubstLookupRecord:
                for side, cs in enumerate((st.BacktrackCoverage, st.LookAheadCoverage)):
                    out[side].update(cs[0].glyphs if cs else ())
    return out


def _joined(font, tag):
    """기능 tag의 문맥 규칙이 부르는 이음 {(글리프 …): 결과}."""
    look, out = font["GSUB"].table.LookupList.Lookup, {}
    for i in lookups_of(font, tag):
        for st in _subtables(look[i]):
            recs = list(getattr(st, "SubstLookupRecord", None) or []) + [q for s in getattr(st, "ChainSubClassSet", None) or [] if s for r in s.ChainSubClassRule for q in r.SubstLookupRecord]
            for k in sorted({q.LookupListIndex for q in recs}):
                out.update({(g, *l.Component): l.LigGlyph for s in _subtables(look[k]) for g, ls in getattr(s, "ligatures", {}).items() for l in ls})
    return out


def add_typed(font, layout):
    """친 글을 알맞은 글자로 바꾸는 규칙 가운데 Allo가 다루지 않는 것을 Pretendard의 calt에서 옮긴다. grow_calt 다음에 부른다. 반환: {무엇: 규칙 수}.
    - 화살표: Allo의 clig에 없는 차례(==> · <== · <==> · ---> · <---, 줄표가 낀 —>)만 넣는다. 켜고 끄는 기능(clig)과 바꾸지 않는 자리(앞뒤에 글자 · 숫자 · 부호가 붙어 있을 때)는 Allo를 따른다.
    - 숫자 사이의 x → ×(calt), 한글 사이의 전각 빈칸 → 한글 폭의 빈칸(늘 켜진다). 16진수(0x10)의 x는 그대로 둔다: Pretendard는 이것도 바꾸어 뜻이 달라진다.
    맨 끝에는 다른 기능의 뒤에 돌아야 하는 기능(LATE)을 싣고 그 규칙 수도 함께 돌려준다."""
    r, kr, cm, count = Rules(font, layout), layout.kr, font.getBestCmap(), {}
    look, coded, mine = kr["GSUB"].table.LookupList.Lookup, set(kr.getBestCmap().values()), lambda g: layout.ours.get(g, [None])[0]
    theirs = _joined(font, "clig")
    rows = {}
    for i in lookups_of(kr, "calt"):
        for g, ls in [t for st in _subtables(look[i]) for t in getattr(st, "ligatures", {}).items()]:
            for l in ls:
                if {g, *l.Component, l.LigGlyph} <= coded:           # 높이를 옮긴 부호로 적은 같은 규칙은 뺀다: 여기서는 부호를 옮기기 앞이다
                    rows[tuple(map(mine, (g, *l.Component)))] = mine(l.LigGlyph)
    arrows = {*rows.values(), *theirs.values()}
    rows = {seq: h for seq, h in rows.items() if seq not in theirs and not arrows & {*seq} and {*seq, h} <= r.have}
    before, after = _barred(font, "clig")
    assert {g for seq in rows for g in seq} <= before & after, "Allo의 화살표 규칙이 달라졌다: 바꾸지 않는 자리를 다시 본다"
    join, sts = r.push(otl.buildLookup([otl.buildLigatureSubstSubtable(rows)])), []
    for n, h in sorted({(len(seq), h) for seq, h in rows.items()}, key=lambda t: (-t[0], t[1])):      # 긴 것부터
        now = [set(v) for v in zip(*(seq for seq, k in rows.items() if len(seq) == n and k == h))]
        sts += [chain([before], now, [], None, r.rank), chain([], now, [after], None, r.rank), chain([], now, [], join, r.rank)]
    add_feature(font, "GSUB", "clig", [r.push(chain_lookup(sts))])
    count["화살표"] = len(rows)
    marks = {g for tag in ("ss05", "case") for m in layout.P[tag] for t in m.items() for g in t}      # 부호의 높이를 바꾸는 규칙은 Allo의 calt와 build_allo.apply_ss05가 맡는다
    small = {h for tag in ("numr", "dnom", "sups", "subs") for m in singles(font).get(tag, ()) for h in m.values()}
    figure = {k: {g for g in font.getGlyphOrder() if g.split(".")[0] == cm[0x30 + k] and g not in small} for k in range(10)}      # 숫자와 그 다른 모양(four.ss01 · zero.dot)
    figures = set().union(*figure.values())
    for i in lookups_of(kr, "calt"):
        seats = {g for st in _subtables(look[i]) for c in getattr(st, "InputCoverage", None) or [] for g in c.glyphs}
        if not seats or seats & marks:
            continue
        k = r.contexts(i)
        lk = r.list.Lookup[k]
        near = [c for st in lk.SubTable for c in st.BacktrackCoverage + st.LookAheadCoverage if figures & {*c.glyphs}]
        if near:
            for c in near:
                c.glyphs = sorted({*c.glyphs, *figures}, key=r.rank.get)
            now, use = [{g for st in lk.SubTable for g in st.InputCoverage[0].glyphs}], lk.SubTable[0].SubstLookupRecord[0].LookupListIndex
            lk.SubTable = [chain([figure[0], figures | {cm[0x2C], cm[0x2E]}], now, [figures], use, r.rank), chain([figure[0]], now, [figures], None, r.rank)] + lk.SubTable      # 10x20 · 1.0x2는 곱하기, 0x10은 16진수
            lk.SubTableCount = len(lk.SubTable)
        add_feature(font, "GSUB", "calt", [k]) if near else always_on(font, [k])      # 숫자 사이의 x는 라틴 문장의 일이라 calt에만 달고 끌 수 있게 둔다
        count[" · ".join(f"U+{c:04X}" for g in sorted(seats) for c in layout.means.get(g, ()))] = lk.SubTableCount
    return {**count, **add_fresh(font, layout, LATE)}


# ── 둥근 점(ss05) ──
class RoundDots:
    """Allo의 ss05(둥근 점: 둥근 정도가 50보다 낮아도 점 · 쉼표 · 따옴표를 동그랗게 둔다)를 새 글자까지 넓혀 맨 끝에 싣는다.
    - Allo에서 이 조회는 모든 조회의 끝이다. 그 뒤에 우리 조회를 덧붙이면 글리프가 먼저 '이름.ss05'로 바뀌어, 따옴표를 한글 높이로 올리는 규칙도 cv11 · ss06도 그 글자를 알아보지 못한다 →
      떼어 두었다가(만들 때) 다른 것을 다 실은 뒤 새 짝을 더해 다시 맨 끝에 싣는다(write).
    - 새 짝은 셋이다: 그린 글자(ʝ · ‽: extra_glyphs.dot_twins), 부품으로 짠 글자(ṁ · ϊ: extra_glyphs.round_twins), 한글 높이로 옮긴 부호(raised).
    - 짝의 폭은 본디 글리프와 같고 모양도 둥근 정도 50부터는 같다 → 커닝 · 붙임점 · 대문자 자간도 본디 글리프의 것이다.
    allo · ours: {글리프: 점이 둥근 짝}: Allo의 것과 새것."""

    def __init__(self, font):
        t, self.font, self.ours = font["GSUB"].table, font, {}
        end, recs = len(t.LookupList.Lookup) - 1, t.FeatureList.FeatureRecord
        users = {r.FeatureTag for r in recs if end in r.Feature.LookupListIndex}
        assert users == {ROUND_TAG} and lookups_of(font, ROUND_TAG) == [end] and end not in _called(t), "Allo의 둥근 점 조회가 맨 끝에 따로 있지 않다: 떼었다 붙이는 방법을 다시 본다"
        self.allo, lk = X.round_map(font), t.LookupList.Lookup.pop()
        t.LookupList.LookupCount, self.flag = end, lk.LookupFlag
        self._point([])
        sets = getattr(font["GDEF"].table, "MarkGlyphSetsDef", None)
        self.first = len(font["GPOS"].table.LookupList.Lookup), len(sets.Coverage) if sets else 0      # 여기부터가 우리가 더하는 조회 · 표식 무리다

    def _point(self, lookups):
        """기능 ss05가 쓰는 조회를 적는다(Allo의 이름 · 설명은 그대로 둔다)."""
        for r in self.font["GSUB"].table.FeatureList.FeatureRecord:
            if r.FeatureTag == ROUND_TAG:
                r.Feature.LookupListIndex, r.Feature.LookupCount = list(lookups), len(lookups)

    @property
    def known(self):
        return {**self.allo, **self.ours}

    def twins(self, names):
        """부품으로 짠 새 글리프 names의 짝을 만든다."""
        self.ours.update(X.round_twins(self.font, names, {}, self.known))

    def raised(self):
        """한글 높이로 옮긴 부호의 짝을 만든다. 옮긴 글리프를 다 만든 뒤에 부른다."""
        self.twins([g for g in self.font.getGlyphOrder() if g.endswith(RAISED)])

    def write(self):
        """조회를 맨 끝에 싣고, 짝에 본디 글리프의 붙임점 · 자간을 준다. 커닝은 build_allo.extend_kern이 준다. 반환: 새 짝의 수."""
        t, known, rank = self.font["GSUB"].table, self.known, self.font.getReverseGlyphMap(rebuild=True)
        t.LookupList.Lookup.append(otl.buildLookup([otl.buildSingleSubstSubtable({g: known[g] for g in sorted(known, key=rank.get)})], flags=self.flag))
        t.LookupList.LookupCount = len(t.LookupList.Lookup)
        self._point([t.LookupList.LookupCount - 1])
        done = set()

        def grow(cov, rows, pairs):
            """무리 cov와, 그 차례를 따르는 줄 rows에 짝을 넣는다. 이미 있는 짝은 그대로 둔다."""
            have = dict(zip(cov.glyphs, rows))
            have.update({pairs[g]: v for g, v in list(have.items()) if g in pairs and pairs[g] not in have})
            cov.glyphs = sorted(have, key=rank.get)
            return [have[g] for g in cov.glyphs]

        for i, lk in enumerate(self.font["GPOS"].table.LookupList.Lookup):
            pairs = known if i >= self.first[0] else self.ours      # Allo의 조회에는 새 짝만 넣는다
            for st in _subtables(lk):
                if id(st) in done:                 # 되풀이하는 조회(class Marks)는 표를 함께 쓴다
                    continue
                done.add(id(st))
                kind = type(st).__name__
                if kind == "MarkBasePos":
                    st.MarkArray.MarkRecord = grow(st.MarkCoverage, st.MarkArray.MarkRecord, pairs)
                    st.BaseArray.BaseRecord = grow(st.BaseCoverage, st.BaseArray.BaseRecord, pairs)
                    st.MarkArray.MarkCount, st.BaseArray.BaseCount = len(st.MarkArray.MarkRecord), len(st.BaseArray.BaseRecord)
                elif kind == "MarkMarkPos":
                    st.Mark1Array.MarkRecord = grow(st.Mark1Coverage, st.Mark1Array.MarkRecord, pairs)
                    st.Mark2Array.Mark2Record = grow(st.Mark2Coverage, st.Mark2Array.Mark2Record, pairs)
                    st.Mark1Array.MarkCount, st.Mark2Array.Mark2Count = len(st.Mark1Array.MarkRecord), len(st.Mark2Array.Mark2Record)
                elif kind == "SinglePos":
                    assert st.Format == 1, "글리프마다 값이 다른 자리 조회는 다루지 않는다"
                    grow(st.Coverage, [None] * len(st.Coverage.glyphs), pairs)
                else:
                    assert kind == "PairPos", kind
        sets = getattr(self.font["GDEF"].table, "MarkGlyphSetsDef", None)
        for i, cov in enumerate(sets.Coverage if sets else ()):
            grow(cov, [None] * len(cov.glyphs), known if i >= self.first[1] else self.ours)
        return len(self.ours)


def _records(lk):
    """조회 lk의 문맥 규칙들이 다른 조회를 부르는 줄."""
    for st in _subtables(lk):
        rules = [st] + [r for s in getattr(st, "ChainSubClassSet", None) or [] if s for r in s.ChainSubClassRule] + [r for s in getattr(st, "ChainSubRuleSet", None) or [] if s for r in s.ChainSubRule]
        yield from (q for r in rules for q in getattr(r, "SubstLookupRecord", None) or [])


def _called(t, among=None):
    """문맥 규칙이 부르는 조회 번호. among: 이 번호의 조회만 본다."""
    return {q.LookupListIndex for i, lk in enumerate(t.LookupList.Lookup) if among is None or i in among for q in _records(lk)}


def forms_of(font, known, theirs):
    """Allo에만 있는 다른 모양을, 커닝 · 대문자 자간을 물려줄 글자에 맡긴다 {글자: [모양 …]}: 언어에 따른 모양(locl) · ss · cv · zero, 그리고 known(둥근 점의 짝). 우리 규칙을 싣기 전에 부른다.
    Pretendard에는 없는 모양이라(불가리아어의 Ж · 둥근 마침표) 옮긴 커닝 · 대문자 자간에 저절로 들지 않는다.
    맡는 글자는 원본에도 짝이 있는 것(theirs) 가운데 가장 적은 걸음으로 닿는 하나다: 홑겹 ä의 둥근 점은 ä가 아니라 홑겹 ä의 것이다. 둘에 맡기면 한 표에 두 번 실린다."""
    t, step_ = font["GSUB"].table, defaultdict(set)
    maps = [getattr(st, "mapping", {}) for i in lookups_of(font, "locl") for st in _subtables(t.LookupList.Lookup[i])]
    maps += [m for tag, ms in singles(font).items() if tag[:2] in ("ss", "cv") or tag == "zero" for m in ms] + [known]
    for m in maps:
        for g, h in m.items():
            if isinstance(h, str):
                step_[g].add(h)
    out, home = defaultdict(list), {g: g for g in font.getGlyphOrder() if g in theirs}
    row = list(home)                                # 글꼴에 실린 차례: 걸음 수가 같으면 앞의 것(0과 빗금 친 0 가운데 0)
    while row:
        row = [(g, h) for g in row for h in sorted(step_.get(g, ()))]
        fresh = []
        for g, h in row:
            if h not in home:
                home[h] = home[g]
                out[home[g]].append(h)
                fresh.append(h)
        row = fresh
    return dict(out)


def kerned(font):
    """커닝 표에 0이 아닌 값이 있는 글리프: (앞에 올 때, 뒤에 올 때)."""
    first, second = set(), set()
    for lk in font["GPOS"].table.LookupList.Lookup:
        for st in _subtables(lk):
            if type(st).__name__ != "PairPos":
                continue
            moves = lambda v: v is not None and (getattr(v, "XAdvance", 0) or getattr(v, "XAdvDevice", None) is not None)
            if st.Format == 1:
                rows = [(g, r.SecondGlyph) for g, ps in zip(st.Coverage.glyphs, st.PairSet) for r in ps.PairValueRecord if moves(r.Value1)]
                first |= {g for g, _ in rows}
                second |= {g for _, g in rows}
            else:
                busy = [(i, j) for i, r in enumerate(st.Class1Record) for j, c in enumerate(r.Class2Record) if moves(c.Value1)]
                a, b = {i for i, _ in busy}, {j for _, j in busy} - {0}
                first |= {g for g in st.Coverage.glyphs if st.ClassDef1.classDefs.get(g, 0) in a}
                second |= {g for g, j in st.ClassDef2.classDefs.items() if j in b}
    return first, second


def script_of(c):
    """글자 c의 글(스크립트): 유니코드 이름의 첫 낱말. 로마 숫자 · 첨자 · 기호처럼 어느 글에나 쓰는 것은 None."""
    word = (U.name(chr(c), "") or "-").split()[0]
    return word if word in ("LATIN", "GREEK", "CYRILLIC") else None


def heirs(font, plan, made, bench):
    """커닝을 물려받을 글자 {짠 글리프: Allo의 글리프}. made: {짠 글리프: (방식, 바탕이 된 Allo 글리프 | None)}. 우리 커닝을 싣기 전에 부른다.
    - 같은 글의 글자에게서만 물려받는다. ӑ의 그림은 라틴 a이지만 이웃은 키릴 문자이고, Allo는 두 글의 글자 사이를 거의 좁히지 않는다 → 키릴 а의 커닝을 받는다.
      그림이 같은 글자 가운데 같은 글의 것(Ң ← Н)을, 없으면 유니코드가 푸는 바탕(Ӓ ← А)을 고른다. 그것도 없으면(그리스 문자 Α · Γ, 키릴 ԝ) 원본의 커닝을 쓴다.
    - Allo의 커닝이 앞이나 뒤 한쪽에만 있는 글자(ʃ)는 다른 쪽에 줄 것이 없으므로, 그것을 바탕으로 짠 글자(ʄ)도 원본의 커닝을 쓴다.
    - 기호를 얹은 글자는, 같은 바탕에 기호를 얹은 Allo의 글자 가운데 기호가 옆으로 나온 자리가 바탕보다 비슷한 것이 있으면 그것을 따른다(ḯ ← ï, ȫ ← ö, ǐ ← î). Allo는 To를 221, Tö를 103만 당기고 ïl은 119 띄운다."""
    glyf, acm, A = font["glyf"], plan.acm, plan.layout.A

    def picture(g):
        q = glyf[g]
        return picture(q.components[0].glyphName) if q.isComposite() and len(q.components) == 1 and not hasattr(q.components[0], "transform") else g

    alike = defaultdict(list)
    for c, g in sorted(acm.items()):
        if not X.private(c):
            for h in [g] + [step(ms, g) for tag, ms in sorted(A.items()) if tag[:2] in ("ss", "cv") or tag == "zero"]:
                alike[picture(h), script_of(c)] += [h] if h not in alike[picture(h), script_of(c)] else []
    first, second = kerned(font)
    tags = {new: new.rsplit(".", 1)[1] for _, new, *_ in plan.layout.kindred}
    kin, out = defaultdict(list), {}
    for c in sorted(acm):
        d = U.normalize("NFD", chr(c))
        if len(d) > 1:
            kin[d[0], script_of(c)].append(acm[c])

    def wings(g, box):
        """바탕의 상자 box보다 위와 아래에 있는 그림의 (왼쪽 여백, 오른쪽 여백) 둘. 그림이 없으면 None."""
        R, Q, w, *_ = bench.edge(g, X.HOME)
        rows = [i for i in range(len(Q)) if Q[i] < 9e3]
        return [(min(Q[i] for i in q), w - max(R[i] for i in q)) if q else None
                for q in ([i for i in rows if X.DEEP + i * X.ROW > box[3] + X.ROW], [i for i in rows if X.DEEP + (i + 1) * X.ROW < box[1] - X.ROW])]

    def apart(p, q):
        return sum(2 * X.FAR if (a is None) != (b is None) else abs(a[0] - b[0]) + abs(a[1] - b[1]) if a else 0 for a, b in zip(p, q))

    for n, (_, base) in made.items():
        if not base:
            continue
        c = min(plan.comps[n][1] or plan.stands.get(n) or (0,))
        kind, root = script_of(c), ord(U.normalize("NFD", chr(c))[0])
        up = base if kind is None else next(iter(alike[picture(base), kind]), None)
        if up is None and root != c and root in acm and script_of(root) == kind:
            up = step(A.get(tags.get(n), ()), acm[root])
        if up is not None:
            box, own = bench.box(base, X.HOME), [step(A.get(tags.get(n), ()), g) for g in kin.get((chr(root), kind), ())] if root != c else []
            mine = wings(n, box)
            up = min([up] + [g for g in own if g in first and g in second], key=lambda g: apart(mine, wings(g, box)))
        if up in first and up in second:
            out[n] = up
    return out


# ── 글꼴에 싣기: 자리(GPOS) ──
class Deltas:
    """GDEF의 변화 자료에 줄을 더한다: 자리(굵기 × 시각 크기)마다 다른 값 → (기본 값, 그 줄을 가리키는 표 | None)."""

    def __init__(self, font, bench):
        self.bench = bench
        self.rows = X.VarRows(font["GDEF"].table.VarStore, [a.axisTag for a in font["fvar"].axes])

    def add(self, values):
        """values: {자리: 값}(16곳, 또는 둥근 정도의 두 끝까지 48곳) 또는 {굵기: 값}(시각 크기와 무관한 값)."""
        spots = self.bench.spots
        if not isinstance(next(iter(values)), tuple):
            values = {s: values[s[0]] for s in spots}
        if len(values) > len(spots):                # 둥근 정도의 두 끝까지 잰 것
            spots = spots + self.bench.bent
        (base,), tvs = self.bench.tuples({s: [values[s]] for s in spots})
        return base, buildVarDevTable(self.rows.add(tvs)) if tvs else None

    def anchor(self, x, y):
        a = ot.Anchor()
        (a.XCoordinate, dx), (a.YCoordinate, dy) = self.add(x), self.add(y)
        a.Format = 1
        if dx is not None or dy is not None:
            a.Format, a.XDeviceTable, a.YDeviceTable = 3, dx, dy
        return a

    def value(self, v):
        """가로 폭 변화의 ValueRecord."""
        base, dev = self.add(v)
        r = ValueRecord(0x0044 if dev is not None else 0x0004)
        r.XAdvance = base
        if dev is not None:
            r.XAdvDevice = dev
        return r


class Source:
    """Pretendard의 GPOS 값을 우리 굵기 네 곳에서 읽는다(라틴 크기 비율을 곱한 값)."""

    def __init__(self, kr, weights, scale):
        """weights: {우리 굵기: Pretendard 굵기}."""
        self.t, self.scale, self.ws = kr["GPOS"].table, scale, list(weights)
        ax = kr["fvar"].axes
        lim = next((a.minValue, a.defaultValue, a.maxValue) for a in ax if a.axisTag == "wght")
        self.weights = {w: min(p, lim[2]) for w, p in weights.items()}
        assert "avar" not in kr, "원본에 avar가 있으면 굵기를 한 번 더 옮겨야 한다"
        self.inst = {w: VarStoreInstancer(kr["GDEF"].table.VarStore, ax, {"wght": normalizeValue(p, lim)}) for w, p in self.weights.items()}

    def at(self, base, dev, k=None):
        """{굵기: 값}. k: 곱할 비율(없으면 크기 비율)."""
        k = self.scale if k is None else k
        moving = dev is not None and dev.DeltaFormat == 0x8000
        return {w: ((base or 0) + (self.inst[w][(dev.StartSize << 16) + dev.EndSize] if moving else 0)) * k for w in self.ws}

    def lookups(self, tag):
        return sorted({i for r in self.t.FeatureList.FeatureRecord if r.FeatureTag == tag for i in r.Feature.LookupListIndex})


def add_kern(font, layout, src, deltas, skip):
    """한쪽이라도 새 글자인 짝의 커닝을 Pretendard에서 옮긴다. Pretendard의 조회마다 조회 하나, 그 안의 표 순서도 그대로다(앞의 표가 맞으면 뒤의 표는 보지 않는다).
    skip: 바탕 글자의 커닝을 물려받을 글리프(여기서는 다루지 않는다). 반환: (낱짝 수, 무리 표의 칸 수)."""
    have, old, rank = set(font.getGlyphOrder()), layout.old, font.getReverseGlyphMap(rebuild=True)
    mine = {g: [o for o in os_ if o in have and o not in skip] for g, os_ in layout.ours.items()}
    t, new, npair, ncell = font["GPOS"].table, [], 0, 0

    def zero():
        r = ValueRecord(0x0004)
        r.XAdvance = 0
        return r

    for i in src.lookups("kern"):
        lk, tables = src.t.LookupList.Lookup[i], []
        for st in _subtables(lk):
            read = lambda v: src.at(getattr(v, "XAdvance", 0), getattr(v, "XAdvDevice", None)) if v is not None else dict.fromkeys(src.ws, 0)
            if st.Format == 1:
                rows = defaultdict(dict)
                for g, ps in zip(st.Coverage.glyphs, st.PairSet):
                    for r in ps.PairValueRecord:
                        fresh = [(a, b) for a in mine.get(g, ()) for b in mine.get(r.SecondGlyph, ()) if a not in old or b not in old]
                        if fresh:
                            v = deltas.value(read(r.Value1))
                            for a, b in fresh:
                                rows[a].setdefault(b, v)
                if rows:
                    pp = ot.PairPos()
                    pp.Format, pp.ValueFormat1, pp.ValueFormat2, pp.PairSet = 1, 0x0044, 0, []
                    pp.Coverage = otl.buildCoverage(sorted(rows, key=rank.get), rank)
                    for a in pp.Coverage.glyphs:
                        ps = ot.PairSet()
                        ps.PairValueRecord = []
                        for b in sorted(rows[a], key=rank.get):
                            r = ot.PairValueRecord()
                            r.SecondGlyph, r.Value1, r.Value2 = b, rows[a][b], None
                            ps.PairValueRecord.append(r)
                        ps.PairValueCount = len(ps.PairValueRecord)
                        npair += ps.PairValueCount
                        pp.PairSet.append(ps)
                    pp.PairSetCount = len(pp.PairSet)
                    tables.append(pp)
                continue
            first = {o: st.ClassDef1.classDefs.get(g, 0) for g in st.Coverage.glyphs for o in mine.get(g, ())}
            second = {o: c for g, c in st.ClassDef2.classDefs.items() for o in mine.get(g, ())}
            cell = {}
            for part1, part2 in (({o: c for o, c in first.items() if o not in old}, second), ({o: c for o, c in first.items() if o in old}, {o: c for o, c in second.items() if o not in old})):
                if not part1 or not part2:
                    continue
                c1, c2 = sorted(set(part1.values())), [0] + sorted(set(part2.values()) - {0})
                pp = ot.PairPos()
                pp.Format, pp.ValueFormat1, pp.ValueFormat2 = 2, 0x0044, 0
                pp.Coverage = otl.buildCoverage(sorted(part1, key=rank.get), rank)
                pp.ClassDef1, pp.ClassDef2 = ot.ClassDef(), ot.ClassDef()
                pp.ClassDef1.classDefs = {o: c1.index(c) for o, c in part1.items() if c1.index(c)}
                pp.ClassDef2.classDefs = {o: c2.index(c) for o, c in part2.items() if c}
                pp.Class1Record, pp.Class1Count, pp.Class2Count = [], len(c1), len(c2)
                for x in c1:
                    rec = ot.Class1Record()
                    rec.Class2Record = []
                    for y in c2:
                        if (x, y) not in cell:
                            cell[x, y] = deltas.value(read(st.Class1Record[x].Class2Record[y].Value1)) if y else zero()
                        q = ot.Class2Record()
                        q.Value1, q.Value2 = cell[x, y], None
                        rec.Class2Record.append(q)
                        ncell += bool(cell[x, y].XAdvance)
                    pp.Class1Record.append(rec)
                tables.append(pp)
        if tables:
            q = ot.Lookup()
            q.LookupType, q.LookupFlag, q.SubTable, q.SubTableCount = 2, lk.LookupFlag, tables, len(tables)
            if lk.LookupFlag & 0x10:
                raise SystemExit("표식 무리를 거르는 커닝 조회는 옮기지 못한다")
            new.append(len(t.LookupList.Lookup))
            t.LookupList.Lookup.append(q)
    t.LookupList.LookupCount = len(t.LookupList.Lookup)
    add_feature(font, "GPOS", "kern", new)
    return npair, ncell


# ── 부딪히는 짝 ──
class PairKern:
    """커닝 표를 읽는다: 짝마다 조회들의 값을 더한 것. 한 조회에서는 먼저 맞는 표 하나만 듣는다(무리 표는 앞 글리프가 들어 있기만 하면 맞은 것이다)."""

    def __init__(self, table, read):
        """read: ValueRecord → 자리마다의 값 [ … ], 모두 0이면 None."""
        self.read, self.looks, self.memo = read, [], {}
        for i in sorted({i for r in table.FeatureList.FeatureRecord if r.FeatureTag == "kern" for i in r.Feature.LookupListIndex}):
            rows, seen = [], {}
            for st in _subtables(table.LookupList.Lookup[i]):
                if st.Format == 1:
                    rows.append(({g: seen.setdefault(id(ps), {r.SecondGlyph: r.Value1 for r in ps.PairValueRecord}) for g, ps in zip(st.Coverage.glyphs, st.PairSet)},))
                else:
                    rows.append((set(st.Coverage.glyphs), st.ClassDef1.classDefs, st.ClassDef2.classDefs, st.Class1Record))
            self.looks.append(rows)

    def __call__(self, a, b):
        out = None
        for rows in self.looks:
            for t in rows:
                if len(t) == 1:
                    q = t[0].get(a)
                    if q is None or b not in q:
                        continue
                    v = q[b]
                elif a in t[0]:
                    v = t[3][t[1].get(a, 0)].Class2Record[t[2].get(b, 0)].Value1
                else:
                    continue
                if v is not None:
                    if id(v) not in self.memo:
                        self.memo[id(v)] = self.read(v)
                    x = self.memo[id(v)]
                    if x:
                        out = x if out is None else [p + q for p, q in zip(out, x)]
                break
        return out


class Gaps:
    """커닝까지 넣고 나란히 놓으면 옆 글자에 부딪히는 짝을 띄우는 커닝 조회 하나. 다른 커닝을 다 실은 뒤에 부른다: 값은 그 커닝에 더해진다. Allo의 글자끼리는 건드리지 않는다.
    - 물려받은 커닝(heirs)은 바탕 글자의 그림에 맞춘 것이라 위에 얹은 기호와 아래에 단 꼬리를 모른다. Т가 о를 당기는 만큼 ӧ를 당기면 두 점이 Т의 팔에 닿고, Ҭ의 꼬리는 Д의 발에 닿는다.
      Allo도 이런 짝은 덜 당긴다(To −221 · Tö −103). i처럼 좁은 글자에 얹은 넓은 기호(ȉ)와 옆으로 나온 갈고리(ƈ)가 b · l의 기둥에 닿는 짝도 띄운다.
    - 언제: 16곳(굵기 × 시각 크기) 가운데 한 곳에서라도 닿거나 닿을 듯한 짝(틈이 LEAST의 1/4이나 TOUCH보다 좁다). Allo의 글자끼리도 жъ · уъ는 그보다 조금 넓을 뿐이다.
    - 얼마나: 틈이 NARROWEST(extra_glyphs: Allo가 기호를 얹은 글자와 당긴 짝에 두는 틈)가 될 때까지. 커닝을 뺐을 때의 틈이나 원본의 틈이 그보다 좁으면 거기까지만 띄우고(그래도 LEAST의 반은 둔다),
      바탕이 되는 Allo의 글자끼리를 Allo가 이어 두었으면(tt · ff: 기본 자리에서도 닿는다) 그만큼만 둔다. 가장 굵고 큰 자리에서만 겹치는 것(Гθ)은 일부러 이은 것이 아니다.
    - 글에서 나란히 쓰일 만한 짝만: 한쪽이 기본 글자(ASCII · 그리스 문자 스물넷 · Allo의 키릴 글자)나 부호 · 숫자인 짝과, 기호를 얹지 않은 글자끼리(ʃʧ). 소문자 뒤의 대문자는 뺀다.
      나머지(ḯȋ · aɎ)는 원본이 어느 굵기에서나 떼어 놓은 것만 띄운다. 모두 띄우면 짝이 세 배가 되어, 라틴 확장 묶음을 받는 웹 페이지가 25% 무거워진다."""
    WITH = set(range(0x21, 0x7F)) | set(map(ord, "‘’“”–—«»‹›…·¿¡"))      # 글자와 나란히 놓아 볼 부호와 숫자
    GREEK = set("αβγδεζηθικλμνξοπρσςτυφχψω")                             # Allo에는 그리스 문자가 θ · π뿐이라 따로 적는다
    TOUCH, LEAP, PACK = 12, 8, 40000                                     # 값은 8단위(em의 0.4%)로 올린다. 표 하나에 담는 바이트의 어림

    def __init__(self, font, kr, plan, bench, src):
        self.font, self.old, self.bench, self.src, self.plan = font, plan.olds, bench, src, plan
        ax, gdef = font["fvar"].axes, font["GDEF"].table
        self.kern = PairKern(font["GPOS"].table, self._reader([VarStoreInstancer(gdef.VarStore, ax, bench.norm[s]) for s in bench.spots]))
        self.kin = PairKern(src.t, self._reader(list(src.inst.values()), src.scale))
        self.ksets = {w: kr.getGlyphSet(location={"wght": p}, normalized=False) for w, p in src.weights.items()}
        self.codes, self.kind, cm = defaultdict(list), {}, font.getBestCmap()
        near = lambda c: X.is_letter(c) and script_of(c) is not None or c in self.WITH      # 한 글리프를 여러 글자가 쓰면(’와 ʼ) 옆 글자를 볼 수 있는 것으로 안다
        for c, g in sorted(cm.items(), key=lambda r: (not near(r[0]), r[0])):
            if not X.private(c):             # 다른 모양(a.1)은 그것이 대신하는 글자로 본다. Allo는 거기에 사용자 영역의 코드를 달아 두었다
                self.codes[g].append(c)
        for g, hs in looks(font).items():
            for h in hs if g in self.codes else ():
                self.codes.setdefault(h, self.codes[g])
        self.char = {g: cs[0] for g, cs in self.codes.items()}
        for g, cs in self.codes.items():
            of = frozenset(script_of(c) for c in cs if X.is_letter(c)) - {None}      # 한 글리프를 두 글의 글자가 쓰면(ɩ와 ι) 두 글 모두에 든다
            if of and bench.adv(g, X.HOME) > X.TINY:
                self.kind[g] = of
            elif cs[0] in self.WITH and U.category(chr(cs[0]))[0] != "L":
                self.kind[g] = frozenset((None,))
        self._theirs = {}

    @staticmethod
    def _reader(insts, k=1.0):
        def read(v):
            dev = getattr(v, "XAdvDevice", None)
            row = (dev.StartSize << 16) + dev.EndSize if dev is not None and dev.DeltaFormat == 0x8000 else None
            x = [((getattr(v, "XAdvance", 0) or 0) + (i[row] if row is not None else 0)) * k for i in insts]
            return x if any(x) else None
        return read

    def theirs(self, g, w):
        if (g, w) not in self._theirs:
            self._theirs[g, w] = X.edges(*X.Gauge.contours(self.ksets[w], g), self.src.scale)
        return self._theirs[g, w]

    def root(self, g):
        """글리프의 바탕이 되는 Allo의 글리프(첫 부품을 따라 내려간다). 없으면 None."""
        while g not in self.old:
            q = self.font["glyf"][g]
            if not q.isComposite():
                return None
            g = q.components[0].glyphName
        return g

    def find(self):
        """{(앞, 뒤): (자리마다 더할 값 …)}."""
        spots, least, out, mine = self.bench.spots, [X.NARROWEST[s] for s in self.bench.spots], {}, self.bench.edge
        side = {g: ([mine(g, s)[3] for s in spots], [mine(g, s)[4] for s in spots]) for g in self.kind}
        near = [max(self.TOUCH, v / 4) for v in least]
        # 커닝이 없는 짝은 상자의 여백만으로 거른다: 두 여백의 합이 어느 자리에서나 문턱보다 넓으면 부딪히지 않는다
        room = {g: [min(m - v / 2 for m, v in zip(ms, near)) for ms in side[g]] for g in side}
        shrink = X.closer(self.bench)
        kcm, at_w, sign = self.plan.kcm, {w: i for i, w in enumerate(self.src.ws)}, {g: chr(self.char[g]) for g in self.kind}
        bare = {g for g, c in sign.items() if len(U.normalize("NFD", c)) == 1}      # 기호를 얹지 않은 글자(와 부호)
        base = {g for g in bare if None in self.kind[g] or any(chr(c).isascii() or chr(c).lower() in self.GREEK or script_of(c) == "CYRILLIC" and c in self.plan.acm for c in self.codes[g])}
        low, up = ({g for g, c in sign.items() if U.category(c) == k} for k in ("Ll", "Lu"))
        plain = [g for g, k in self.kind.items() if None in k]
        for kind in ("LATIN", "GREEK", "CYRILLIC"):
            both = [g for g, k in self.kind.items() if kind in k]
            for a, b in itertools.chain(itertools.product(both, both + plain), itertools.product(plain, both)):
                if a in self.old and b in self.old:
                    continue
                v = self.kern(a, b)
                if v is None and room[a][0] + room[b][1] >= 0:
                    continue
                v = v or [0] * len(spots)
                box = [p + q + k for p, q, k in zip(side[a][0], side[b][1], v)]
                if not any(u < m and X.between(mine(a, s), mine(b, s), k) < m for u, m, s, k in zip(box, near, spots, v)):
                    continue
                ka, kb, ra, rb = kcm.get(self.char[a]), kcm.get(self.char[b]), self.root(a), self.root(b)
                kv = self.kin(ka, kb) if ka and kb else None
                was = {w: X.between(self.theirs(ka, w), self.theirs(kb, w), kv[i] if kv else 0) for w, i in at_w.items()} if ka and kb else {}      # 원본의 틈
                if not ((a in base or b in base or a in bare and b in bare) and not (a in low and b in up) or was and all(u >= X.NARROWEST[w, X.HOME[1]] / 2 for w, u in was.items())):
                    continue
                rv, row, home = self.kern(ra, rb) if ra and rb else None, [], spots.index(X.HOME)
                tied = ra and rb and X.between(mine(ra, X.HOME), mine(rb, X.HOME), rv[home] if rv else 0) < self.TOUCH      # Allo가 일부러 이은 짝(tt · ff)
                for i, s in enumerate(spots):
                    u = X.between(mine(a, s), mine(b, s), v[i]) if box[i] < least[i] else least[i]
                    if u >= least[i]:
                        row.append(0)
                        continue
                    want = min(least[i], max([least[i] / 2] + ([u - v[i]] if v[i] < 0 else []) + ([was[s[0]] - shrink[s]] if was else [])))
                    if tied:
                        want = min(want, X.between(mine(ra, s), mine(rb, s), rv[i] if rv else 0))
                    row.append(max(0, -int(-(want - u) // self.LEAP)) * self.LEAP)
                if any(row):
                    out[a, b] = tuple(row)
        return out

    def write(self, deltas, twins):
        """조회를 싣는다. twins: {글리프: [그림이 같은 다른 글리프 …]}(한글 높이로 옮긴 부호 · 둥근 점): 같은 값을 받는다. 그래서 사본은 짝을 따로 찾지 않는다(cv12는 말줄임표를 한글 높이로 옮긴 사본으로 바꾼다). 반환: (짝의 수, 값의 가짓수, 앞에 오는 글리프의 수)."""
        copies = {t for ts in twins.values() for t in ts}
        self.kind = {g: k for g, k in self.kind.items() if g not in copies}
        need, rank, value, rows = self.find(), self.font.getReverseGlyphMap(rebuild=True), {}, defaultdict(dict)
        for (a, b), d in need.items():
            if d not in value:
                value[d] = deltas.value(dict(zip(self.bench.spots, d)))
            for h in (b, *twins.get(b, ())):
                rows[a][h] = value[d]
        sets = {}
        for a, row in rows.items():
            ps = ot.PairSet()
            ps.PairValueRecord = []
            for b in sorted(row, key=rank.get):
                r = ot.PairValueRecord()
                r.SecondGlyph, r.Value1, r.Value2 = b, row[b], None
                ps.PairValueRecord.append(r)
            ps.PairValueCount = len(ps.PairValueRecord)
            sets.update({g: ps for g in (a, *twins.get(a, ()))})
        tables, now, size = [], [], 0
        for a in sorted(sets, key=rank.get) + [None]:
            more = 12 * sets[a].PairValueCount if a else 0
            if now and (a is None or size + more > self.PACK):
                pp = ot.PairPos()
                pp.Format, pp.ValueFormat1, pp.ValueFormat2 = 1, 0x0044, 0
                pp.Coverage, pp.PairSet, pp.PairSetCount = otl.buildCoverage(now, rank), [sets[g] for g in now], len(now)
                tables.append(pp)
                now, size = [], 0
            now, size = now + [a], size + more
        if tables:
            t = self.font["GPOS"].table
            q = ot.Lookup()
            q.LookupType, q.LookupFlag, q.SubTable, q.SubTableCount = 2, 8, tables, len(tables)      # 결합 기호는 건너뛴다: 다른 커닝과 같다
            t.LookupList.Lookup.append(q)
            t.LookupList.LookupCount = len(t.LookupList.Lookup)
            add_feature(self.font, "GPOS", "kern", [t.LookupList.LookupCount - 1])
        return sum(ps.PairValueCount for ps in sets.values()), len(value), len(sets)


def add_caps_spacing(font, layout, src, forms):
    """대문자끼리 쓸 때의 자간(cpsp: 켜야 돈다)을 우리 대문자와 그 다른 모양(forms_of)에. 반환: 글리프 수."""
    have, rank, new, n = set(font.getGlyphOrder()), font.getReverseGlyphMap(rebuild=True), [], 0
    t = font["GPOS"].table
    for i in src.lookups("cpsp"):
        for st in _subtables(src.t.LookupList.Lookup[i]):
            gl = {o for g in st.Coverage.glyphs for o in layout.ours.get(g, ()) if o in have}
            gl = sorted(gl | {h for g in gl for h in forms.get(g, ())}, key=rank.get)
            assert st.Format == 1 and gl
            v = ValueRecord(0x0005)
            v.XPlacement, v.XAdvance = round(st.Value.XPlacement * src.scale), round(st.Value.XAdvance * src.scale)
            sp = ot.SinglePos()
            sp.Format, sp.Coverage, sp.ValueFormat, sp.Value = 1, otl.buildCoverage(gl, rank), 0x0005, v
            new.append(len(t.LookupList.Lookup))
            t.LookupList.Lookup.append(otl.buildLookup([sp]))
            n += len(gl)
    t.LookupList.LookupCount = len(t.LookupList.Lookup)
    add_feature(font, "GPOS", "cpsp", new)
    return n


# 유니코드 결합 등급 → 붙는 쪽. 나머지(두 글자에 걸친 것 · 오른쪽 어깨에 붙는 것 · 가나의 탁점)는 원본처럼 그려진 자리에 둔다
ABOVE, BELOW, OVER, RIGHT = 230, 220, 1, 232
TIED = {234: ABOVE, 233: BELOW}                     # 두 글자에 걸치는 기호(t͡s · o͜e)의 결합 등급
DRAWN, KANA = "그린 자리", "가나"                   # 원본이 그린 자리에 두는 기호의 무리: 라틴 크기의 글자 뒤 · 가나 뒤(class Marks._place_drawn)
SIDE = {230: ABOVE, 220: BELOW, 240: BELOW, 1: OVER, 232: RIGHT}
REACH = 60                  # 글자의 끝이 기준 높이에서 이만큼 안이면 그 높이의 글자로 본다(Allo: 소문자 6-14, 대문자 8-20, 위로 뻗은 글자 56)
MANY = 24                   # 가장 높은 · 낮은 글자를 찾을 때 재어 보는 글자 수
FOOT = 60                   # 글자의 발이 어디까지인지 재는 높이(아래 끝에서): 둥근 모서리를 지난 자리



def as_extension(font, tag="GPOS"):
    """조회의 표를 모두 32비트 자리로 가리키게 한다(확장 조회). Allo 1.2.5의 GPOS가 그렇게 실려 있고, 더한 커닝 · 기호의 자리는 16비트 자리(65,535바이트)에 담기지 않는다.
    fontTools는 넘친 조회의 앞 조회를 바꾸어 보는데, 앞의 것이 모두 확장 조회이면 넘친 채로 멈춘다."""
    kind = {"GSUB": 7, "GPOS": 9}[tag]
    make, looks = ot.lookupTypes[tag][kind], font[tag].table.LookupList.Lookup
    for lk in looks:
        if lk.LookupType == kind:
            continue
        lk.LookupType = kind
        for i, st in enumerate(lk.SubTable):
            lk.SubTable[i] = box = make()
            box.Format, box.ExtSubTable = 1, st


def half(c):
    """두 글자에 걸치는 기호의 반쪽(U+FE20 …)인가."""
    return 0xFE20 <= c <= 0xFE2F


class Marks:
    """새 결합 기호와 새 바탕 글자의 붙임점. Allo의 글자에 Allo의 기호를 붙이는 자리는 건드리지 않는다.
    - 무리: Allo의 무리(위 · 아래 · 세디유 · 오고네크)를 그대로 쓴다. 새 기호는 결합 등급이 정하는 쪽의 무리에 들어간다.
    - 글자를 가로지르는 기호(U+0334-0338)의 무리는 새로 만든다. 가로는 글자의 가운데에 맞추고 높이는 그려진 그대로 둔다: 글자마다 취소선을 넣은 글줄에서 줄의 높이가 한결같다.
    - 기호의 붙임점: 가로는 원본의 붙임점(없으면 상자의 가운데), 세로는 그 무리의 기준 높이. 글자에 너무 가까이 그려진 기호는 Allo에서 글자에 가장 가까운 기호만큼 떼어 놓는다.
      두 글자에 걸치는 기호와 그 반쪽, 갈고리처럼 글자의 끝에 맞추어 그린 것은 가로를 그린 자리에 둔다(_place_drawn).
    - 오른쪽 위의 기호(결합 등급 232: 타이완어의 o͘): 글자의 오른쪽 끝 위에 가운데를 맞춘다. 원본은 자리가 없거나 잘못되어 다음 글자 위에 찍히거나 글자 밑에 붙는다.
      원본이 글자의 가운데 위에 그린 것(음성 기호의 p̚)은 위의 기호로 다룬다: k · t의 기둥과 겹치지 않게 그 위로 올라간다.
    - 바탕의 붙임점: Allo의 무리마다 같은 기호가 든 Pretendard의 무리에서 읽는다. 가로는 상자에서의 비율이다. 세로는 Allo의 약속을 따른다: 위는 소문자 높이의 글자 · 대문자와
      위로 뻗은 글자의 두 높이 가운데 하나, 그보다 높은 글자와 위에 기호를 얹은 글자는 그 위 끝. Allo의 글리프를 그대로 쓴 글자(ο = o)는 그 글리프의 붙임점과 같다.
      Pretendard에 붙임점이 없는 글자는 상자의 가운데에 같은 높이로 둔다.
    - Allo의 세디유와 오고네크는 붙임점이 없는 글자 뒤에서 글자 옆으로 떨어진다(o̧ · x̧: Pretendard는 글자 아래에 그려진다). 두 글꼴에 모두 붙임점이 없는 글자에는 새로 둔다(hung).
    - 그 밖에 붙임점이 없는 모든 것에도 자리를 둔다. 없으면 기호가 다음 글자 위에 찍힌다: 숫자 · 부호(한글 높이로 옮긴 것까지) · 기호와 Allo의 글자(ŋ · ß)는 상자의 가운데에(Allo가 그 글자로 짠 합성 글자가 있으면
      그것과 같은 자리에: C는 Ć), 빈칸은 폭의 가운데에. 한글 · 한자 · 가나는 글자마다 높이가 달라도 한 줄로 놓인다(가̇나̇다̇: 강조점): 가장 높은 · 낮은 글자에 맞춘 높이 하나, 폭의 가운데(_place_wide).
    - 이음 글자(tt · ff) 뒤의 기호는 끝 글자의 자리에 붙는다(_place_joined). 위로 올려 쓴 작은 글자(ⁿ) 밑의 기호는 Allo가 제 작은 글자(ᵃ)에 둔 높이에 붙는다(foot).
    - Allo의 기호에 Allo의 기호를 쌓는 조회는 새 바탕의 조회 뒤에 한 번 더 돈다: 새 바탕에서는 둘째 기호도 글자에 붙은 뒤라, 다시 돌지 않으면 두 기호가 한자리에 겹친다(ɛ̃́).
      Allo가 그 위에 쌓을 자리를 두지 않은 기호(◌̊ · ◌̉)에도 자리를 둔다."""

    def __init__(self, font, layout, src, seats, made):
        """seats: extra_glyphs.Seats(Allo의 붙임점), made: {짠 글리프: (방식, 바탕이 된 Allo 글리프 | None)}."""
        self.font, self.l, self.src, self.seats, self.made = font, layout, src, seats, made
        self.b, self.spots, self.kr = seats.b, seats.b.spots, layout.kr
        self.have, self.back, self._kbox = set(font.getGlyphOrder()), layout.back(), {}
        acm = layout.plan.acm
        coded = defaultdict(list)
        for c, g in acm.items():
            if g in seats.own[X.HOME] and U.combining(chr(c)):
                coded[seats.own[X.HOME][g][0]].append(c)
        self.classes = {k: (U.combining(chr(cs[0])), cs) for k, cs in coded.items()}      # {Allo의 무리: (결합 등급, 그 무리의 글자들)}
        self.main = seats.main
        self._read()
        self._place_marks()
        self._place_bases()
        self._place_wide()
        self._place_drawn()
        self._place_joined()

    # 원본 읽기
    def _read(self):
        """Pretendard의 기호 자리와, 무리(함께 다니는 기호 묶음)마다 바탕 글자의 자리."""
        src, at = self.src, lambda a, k: self.src.at(getattr(a, k + "Coordinate"), getattr(a, k + "DeviceTable", None), 1)
        self.kbase = defaultdict(dict)
        for i in src.lookups("mark"):
            for st in _subtables(src.t.LookupList.Lookup[i]):
                who = defaultdict(set)
                for m, r in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord):
                    who[r.Class].add(m)
                for b, r in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord):
                    for k, a in enumerate(r.BaseAnchor):
                        if a is not None:
                            self.kbase[frozenset(who[k])].setdefault(b, (at(a, "X"), at(a, "Y")))

    def _like(self, codes):
        """글자 codes(기호)가 가장 많이 든 Pretendard 무리의 바탕 자리 {바탕: (x, y)}."""
        gl = {self.l.plan.kcm[c] for c in codes if c in self.l.plan.kcm}
        k = max(self.kbase, key=lambda ms: len(ms & gl))
        return self.kbase[k] if k & gl else {}

    def kbox(self, g, w):
        """원본 글리프의 상자(원본 단위)."""
        if (g, w) not in self._kbox:
            if w not in self._kbox:
                self._kbox[w] = self.kr.getGlyphSet(location={"wght": self.src.weights[w]}, normalized=False)
            bp = X.BoundsPen(self._kbox[w])
            self._kbox[w][g].draw(bp)
            self._kbox[g, w] = bp.bounds or (0, 0, 0, 0)
        return self._kbox[g, w]

    def across(self, o, g, at, axis=0):
        """원본 글리프 g의 상자에서 at({굵기: 값})이 있는 비율만큼, 우리 글리프 o의 상자에서의 자리 {자리: 값}. axis: 0 가로 · 1 세로."""
        out = {}
        for s in self.spots:
            k, b = self.kbox(g, s[0]), self.b.box(o, s)
            out[s] = b[axis] + (at[s[0]] - k[axis]) / max(1, k[axis + 2] - k[axis]) * (b[axis + 2] - b[axis])
        return out

    # 기호
    def _place_marks(self):
        seats, b, spots, HOME = self.seats, self.b, self.spots, X.HOME
        self.marks = {ABOVE: {}, BELOW: {}, OVER: {}, RIGHT: {}}
        home = self.l.plan.acm[ord("o")]
        middle, edge = ((v[0] + v[2]) / 2 - b.adv(home, HOME) for v in [b.box(home, HOME)]), b.box(home, HOME)[2] - b.adv(home, HOME)
        turn = (next(middle) + edge) / 2             # o 뒤에 그렸을 때 글자의 가운데와 오른쪽 끝의 중간
        for o, c in self.l.fresh.items():
            q, side = b.box(o, HOME), SIDE.get(U.combining(chr(c)))
            if U.combining(chr(c)) == 202 and any(q) and q[3] < 0:      # 글자 밑에 이어 붙는 갈래지만 글자에서 떼어 그린 것(◌᷐)은 아래의 기호다
                side = BELOW
            if side is None or b.adv(o, HOME) or half(c):
                continue
            if side == RIGHT and (q[0] + q[2]) / 2 < turn:
                side = ABOVE
            g, glyph = self.back[o], self.font["glyf"][o]
            first = glyph.components[0].glyphName if glyph.isComposite() else None
            if seats.own[HOME].get(first, (None,))[0] == self.main.get(side, ()) and not hasattr(glyph.components[0], "transform"):      # Allo의 기호로 짠 것: 그 기호의 붙임점을 따라간다(뒤집은 것은 아니다)
                at = {}
                for s in spots:
                    t, (x, y) = next(t for q, t in b.parts(o, s) if q == first), seats.own[s][first][1]
                    at[s] = x + t[4], y + t[5]
                self.marks[side][o] = at
                continue
            box = {s: b.box(o, s) for s in spots}
            if side == RIGHT:
                self.marks[side][o] = {s: ((box[s][0] + box[s][2]) / 2, seats.mark_y(o, ABOVE, s)) for s in spots}
                continue
            self.marks[side][o] = {s: ((box[s][0] + box[s][2]) / 2, 0) if side == OVER else (seats.grip(o, g, s, side == BELOW), seats.mark_y(o, side, s)) for s in spots}      # 한 글자로 짠 것(ȁ · ṳ)과 같은 식이다

    # 바탕 글자
    def _place_bases(self):
        """self.bases: {Allo의 무리 | OVER | RIGHT: {바탕: {자리: (x, y)}}}: 가로지르는 기호(OVER) · 오른쪽 위의 기호(RIGHT)의 무리와 세디유 · 오고네크에는 Allo의 글자도 넣는다."""
        l, seats, b, spots, S = self.l, self.seats, self.b, self.spots, self.src.scale
        glyf, kg, up = self.font["glyf"], self.kr["glyf"], self.main[ABOVE]
        small = [o for c, o in sorted(self.font.getBestCmap().items()) if X.small_of(c) and X.small_of(c)[0] == "sups" and (self.main[BELOW], o) in seats.att[X.HOME]]
        self.perch = {s: statistics.median(seats.att[s][self.main[BELOW], h][1] for h in small) for s in spots}      # Allo가 위로 올려 쓴 작은 글자(ᵃ) 밑에 기호를 두는 높이

        def over(o, g, s):
            """위 붙임점의 높이."""
            if glyf[o].isComposite() and any(SIDE.get(U.combining(chr(c))) == ABOVE for q in (kg[g].components[1:] if kg[g].isComposite() else ()) for c in self._mark_codes(q.glyphName)):
                return b.box(o, s)[3]            # 위에 기호를 얹은 글자
            return level(b.box(o, s)[3], s)

        def level(top, s):
            """위 끝이 top인 글자의 붙임점 높이: 소문자 · 대문자의 두 높이 가운데 하나, 그보다 높은 글자는 위 끝."""
            low, high = seats.refs[s]
            return low if top <= low + REACH else high if abs(top - high) <= REACH + 15 else top

        def corner(o):
            """오른쪽 위 귀 {자리: (x, y)}. 기호를 얹거나 획을 더한 글자(ó · ɨ)는 맨 안쪽의 글자만 본다."""
            g, moved = (list(self._inner(o)) or [(o, dict.fromkeys(spots, 0))])[-1]
            return {s: (q[2] + moved[s], level(q[3], s)) for s in spots for q in [b.box(g, s)]}

        # 라틴 크기의 글자 · 숫자 · 부호 · 기호 {글리프: 일반 범주의 첫 글자들}. 코드가 없는 다른 모양은 그것이 대신하는 글자의 범주를 따른다
        kinds, coded, self.wide = defaultdict(set), defaultdict(list), set()
        for c, o in self.font.getBestCmap().items():
            if not X.private(c):                 # 사설 영역의 코드는 글자의 갈래를 말해 주지 않는다(받침 있는 І)
                coded[o].append(c)
        meant = [(o, cs) for g, cs in l.means.items() for o in l.ours.get(g, ())]
        meant += [(new, coded.get(n) or dict(meant).get(n, ())) for n, new, *_ in l.kindred]
        for o, cs in [*coded.items()] + meant + [(o, coded[o.split(".")[0]]) for o in sorted(l.old) if "." in o and o not in coded and o.split(".")[0] in coded]:
            if o in self.have and cs and b.adv(o, X.HOME):
                if any(map(X.wide, cs)):
                    self.wide |= {o} if {U.category(chr(c))[0] for c in cs} & set("LNPSZ") else set()
                else:
                    kinds[o] |= {U.category(chr(c)) for c in cs}
        for o, g in sorted(raised(self.font).items()):      # 한글 높이로 옮긴 글리프는 원래 글리프와 같은 갈래다
            if g in kinds:
                kinds[o] |= kinds[g]
            elif g in self.wide:
                self.wide.add(o)
        self.kinds = kinds
        self.letters = {o for o, ks in kinds.items() if {k[0] for k in ks} & set("LN") and "Lm" not in ks}      # 문자 꼴의 부호(ˊ · ˇ)는 결합 기호의 그림을 쓴다. 글자로 세면 ó가 글자 둘을 늘어놓은 것이 된다
        self.letters |= {glyf[o].components[0].glyphName for o in self.letters if glyf[o].isComposite()}      # 코드 없이 바탕으로만 쓰는 글자(점 없는 j)까지
        middle = lambda o, s: (lambda q: (q[0] + q[2]) / 2 if any(q) else b.adv(o, s) / 2)(b.box(o, s))       # 빈칸은 폭의 가운데
        self.bases = {OVER: {o: {s: (middle(o, s), 0) for s in spots + (b.bent if b.follows(o) else [])} for o, ks in kinds.items() if {k[0] for k in ks} <= set("LNPSZ")},      # 폭이 둥근 정도를 따르는 글자(Ж)는 가운데도 따라간다
                      RIGHT: {o: corner(o) for o, ks in kinds.items() if {k[0] for k in ks} <= {"L", "N"} and "Lm" not in ks}}
        for cls, codes in [(k, cs) for k, (_, cs) in self.classes.items()]:
            at, out = self._like(codes), {}
            for g, (ax, ay) in at.items():
                for o in l.ours.get(g, ()):
                    if o not in self.have or o in l.old or not b.adv(o, X.HOME):
                        continue
                    how, allo = self.made.get(o, (None, None))
                    aside = seats.aside.get(o, {})          # 글자 안에서 바탕이 옆으로 옮겨져 있는 만큼(ɨ의 i · Ἂ의 Α)
                    if allo and (how == "같은 그림" or cls != up) and (cls, allo) in seats.att[X.HOME]:
                        out[o] = {s: (seats.att[s][cls, allo][0] + aside.get(s, 0), seats.att[s][cls, allo][1]) for s in spots}
                        continue
                    r = seats.root(o, {up: "above", self.main[BELOW]: "below"}.get(cls))
                    if r != o and (cls, r) in seats.att[X.HOME]:      # Allo의 글자에 획을 더한 것(Қ · Ӿ): 그 글자의 붙임점
                        out[o] = {s: (seats.att[s][cls, r][0] + aside.get(s, 0), seats.att[s][cls, r][1]) for s in spots}
                        continue
                    x = self.across(o, g, ax)
                    if cls != up:
                        y = {s: ay[s[0]] * S for s in spots}
                    else:
                        y = {s: over(o, g, s) for s in spots}
                    out[o] = {s: (x[s], y[s]) for s in spots}
            if cls in self.main.values():                 # Pretendard에 붙임점이 없는 새 글자
                for o, c in l.fresh.items():
                    if o in out or o in l.old or X.wide(c) or U.category(chr(c))[0] != "L" or U.category(chr(c)) == "Lm" or not b.adv(o, X.HOME):
                        continue
                    boxes = {s: b.box(o, s) for s in spots}
                    out[o] = {s: ((q[0] + q[2]) / 2, over(o, self.back[o], s) if cls == up else 0 if q[1] > -REACH else q[1]) for s, q in boxes.items()}
                built = self._built_on(cls)
                for o, ks in kinds.items():               # 숫자 · 부호 · 기호 · 빈칸, Allo의 글자
                    if o in out or (cls, o) in seats.att[X.HOME] or not {k[0] for k in ks} & set("LNPSZ"):
                        continue
                    if o in built:
                        out[o] = built[o]
                        continue
                    out[o] = {s: (middle(o, s), level(b.box(o, s)[3], s) if cls == up else self.foot(o, s)) for s in spots}      # 빈칸의 높이는 소문자의 것
            else:
                out.update(self._hung(cls, [o for o, ks in kinds.items() if o not in out and (cls, o) not in seats.att[X.HOME] and {k[0] for k in ks} & set("LNPSZ")]))
            # 획을 더했거나 반대쪽에 기호를 얹은 글자(ң · ғ · ӫ)는 바탕 글자와 같은 자리다. 바탕의 자리가 Allo의 것이든 위에서 정한 것이든 같다
            held = {o: self._under(o, cls, out) for o in out if o in kinds and {k[0] for k in kinds[o]} <= {"L"}}
            out.update({o: {s: (p[s][0] + d[s], p[s][1]) for s in spots} for o, (p, d) in held.items() if p})
            self.bases[cls] = out

    def foot(self, o, s):
        """아래 붙임점의 높이: 밑줄, 아래로 뻗은 글자는 그 끝. 위로 올려 쓴 작은 글자 · 숫자(ⁿ)는 Allo의 작은 글자(ᵃ)와 같은 높이이고, 그보다 내려온 것(ᵖ)은 그 끝이다."""
        low = self.b.box(o, s)[1]
        if low > self.seats.refs[s][0] / 2 and {k[0] for k in self.kinds.get(o, ())} & set("LN"):
            return min(low, self.perch[s])
        return low if low < -REACH else 0

    def _inner(self, o):
        """o의 맨 앞 부품을 (부품의 부품까지) 따라 내려가며 (글자, 그 글자가 o 안에서 옆으로 옮겨진 만큼 {자리: 값})을 차례로 낸다. 글자를 늘어놓은 것(ǆ · Allo의 ы)은 바탕이 없다."""
        comps, glyf, aside, g, moved = self.l.plan.comps, self.font["glyf"], self.seats.aside, o, dict.fromkeys(self.spots, 0)
        while True:
            if g in comps:                       # 짠 글자. 맞닿은 부품을 이은 것(ң)은 이미 윤곽으로 풀려 있어 적어 둔 것을 본다
                p, at = comps[g][3][0], aside.get(g)
                if at is None or self.made[g][0] == "나열":
                    return
                inner = aside.get(p, {})
                step_ = {s: at[s] - inner.get(s, 0) for s in self.spots}
            elif g in self.l.old and glyf[g].isComposite() and not hasattr(glyf[g].components[0], "transform") and not any(c.glyphName in self.letters for c in glyf[g].components[1:]):
                p = glyf[g].components[0].glyphName
                step_ = {s: self.b.parts(g, s)[0][1][4] for s in self.spots}
            else:
                return
            g, moved = p, {s: v + step_[s] for s, v in moved.items()}
            yield g, moved

    def _under(self, o, cls, out):
        """기호를 o에 얹을 때 자리를 따를 글자의 자리와, 그 글자가 o 안에서 옆으로 옮겨진 만큼 ({자리: (x, y)} | None, {자리: 값}). 안쪽의 글자(_inner) 가운데 기호를 얹는 쪽의 끝이
        o와 같은 것을 찾는다: Allo의 붙임점이 있는 글자를 만나면 그것이고, 없으면 자리를 정해 둔(out) 맨 안쪽 글자다."""
        att, end, got = self.seats.att, 1 if self.classes[cls][0] in (202, 220) else 3, (None, {})      # 아래에 놓는 것 · 아래에 이어 붙는 것은 아래 끝
        for g, moved in self._inner(o):
            if abs(self.b.box(g, X.HOME)[end] - self.b.box(o, X.HOME)[end]) > 2:
                break
            if (cls, g) in att[X.HOME]:
                return {s: att[s][cls, g] for s in self.spots}, moved
            if g in out:
                got = out[g], moved
        return got

    def _built_on(self, cls):
        """붙임점이 없는 Allo의 글자로 짠 합성 글자에서 거꾸로 푼 자리 {글자: {자리: (x, y)}}: 여러 개면 가운뎃값이다. Allo가 짠 것(Ć)에서 배우고, 없으면 우리가 짠 것(ǯ)에서:
        나누어 친 것이 한 글자로 짠 것과 같은 자리에 온다."""
        glyf, b, own, seen, solved = self.font["glyf"], self.b, self.seats.own, defaultdict(lambda: defaultdict(list)), self.seats.solved
        theirs = {a: {s: solved[s][c, a] for s in self.spots} for c, a in solved[X.HOME] if c == cls}
        for g in sorted(set(self.made) - set(self.l.old)):
            q = glyf[g]
            if not q.isComposite() or len(q.components) != 2 or any(hasattr(c, "transform") for c in q.components):
                continue
            a, m = (c.glyphName for c in q.components)
            if a not in self.l.old or own[X.HOME].get(m, (None,))[0] != cls or m in self.seats.taught or (cls, a) in self.seats.att[X.HOME]:
                continue
            if cls == self.main[ABOVE] and self.seats._side(a, m, b.parts(g, X.HOME)[1][1], X.HOME) == "below":
                continue                         # 위의 점을 내려 쓴 것(ṭ)은 위의 자리를 말해 주지 않는다
            if a in theirs or self.made[g][0] != "얹음":
                continue
            for s in self.spots:
                (_, t0), (_, t) = b.parts(g, s)
                seen[a][s].append((t[4] - t0[4] + own[s][m][1][0], t[5] - t0[5] + own[s][m][1][1]))
        return {**theirs, **{a: {s: tuple(statistics.median(v) for v in zip(*rows)) for s, rows in at.items()} for a, at in seen.items()}}

    def _place_wide(self):
        """한글과 나란히 서는 글자(한글 · 한자 · 가나 · 전각)의 자리 {무리: {바탕: {자리: (x, y)}}}: 폭의 가운데. 위 · 아래의 높이는 글자(Lo) 가운데 가장 높은 · 낮은 것에 맞춘 하나다."""
        b, spots, glyf, main = self.b, self.spots, self.font["glyf"], self.main
        ys = {o: [y for _, y in glyf[o].getCoordinates(glyf)[0]] for o in {o for c, o in self.font.getBestCmap().items() if o in self.wide and U.category(chr(c)) == "Lo"}}
        letters = sorted(o for o, v in ys.items() if v)
        tall = sorted(letters, key=lambda o: -max(ys[o]))[:MANY] + sorted(letters, key=lambda o: min(ys[o]))[:MANY]      # 기본 굵기에서 가장 높은 · 낮은 것들만 자리마다 잰다
        ends = {s: (max(b.box(o, s)[3] for o in tall), min(b.box(o, s)[1] for o in tall)) for s in spots}
        y = {OVER: dict.fromkeys(spots, 0), **{cls: {s: v[0 if cls == main[ABOVE] else 1] for s, v in ends.items()} for cls in self.classes}}
        self.wides = {cls: {o: {s: (b.adv(o, s) / 2, h[s]) for s in spots} for o in sorted(self.wide)} for cls, h in y.items()}
        side = {s: statistics.median(b.adv(o, s) - b.box(o, s)[2] for o in tall) for s in spots}      # 오른쪽 위의 기호는 글자의 오른쪽 끝에
        self.wides[RIGHT] = {o: {s: (b.adv(o, s) - side[s], ends[s][0]) for s in spots} for o in sorted(self.wide)}

    def _hung(self, cls, letters):
        """글자 밑에 이어 붙는 기호(세디유 · 오고네크)의 자리 {바탕: {자리: (x, y)}}. 가로는 Allo가 다른 글자에 둔 자리의 가운뎃값을 따른다: 세디유는 상자의 가운데,
        오고네크는 밑줄에 닿은 잉크의 오른쪽 끝. 세로는 밑줄이고, 아래로 뻗은 글자(p · y)는 그 끝이다."""
        b, spots, HOME = self.b, self.spots, X.HOME
        put = [(a[0] - q[0]) / (q[2] - q[0]) for (c, o), a in self.seats.att[HOME].items() if c == cls for q in [b.box(o, HOME)] if q[2] > q[0]]
        across, right = statistics.median(put), statistics.median(put) > 0.8
        assert right and across > 0.9 or 0.4 < across < 0.6, f"Allo가 글자 밑에 이어 붙이는 기호의 자리가 달라졌다({across:.2f})"
        out = {}
        for o in letters:
            q = b.box(o, HOME)
            if q[2] <= q[0]:                     # 빈칸
                out[o] = {s: (b.adv(o, s) / 2, 0) for s in spots}
                continue
            if right:
                foot = scan(outline(b.sets[HOME], o), q[1] + FOOT)
                across = ((foot[-1][1] if foot else q[2]) - q[0]) / (q[2] - q[0])
            out[o] = {s: (p[0] + across * (p[2] - p[0]), self.foot(o, s)) for s in spots for p in [b.box(o, s)]}
        return out

    def _place_drawn(self):
        """글자의 가운데에 맞추지 않고, 가로를 원본이 그린 자리에 두는 기호. 붙임점이 없으면 맥의 배열기(CoreText)가 제 나름의 자리로 옮겨 같은 글이 환경마다 달라진다(く゚ · o̢ · о҈).
        - 두 글자에 걸치는 것(t͡s · o͜e)과 그 반쪽(U+FE20 …): 가로는 앞 글자의 끝에서 그린 그대로이고, 높이는 위 · 아래의 다른 기호처럼 글자를 따른다: d͡ʒ의 이음줄이 d의 기둥을 가로지르지 않는다.
          뒤 글자의 위에 그린 반쪽(◌︡)은 원점이 글자의 앞이다.
        - 나머지(갈고리 ◌̢, 둘러싸는 ◌҈, 가나의 ◌゙): 원점이 글자의 끝이다."""
        b, spots, seats, HOME = self.b, self.spots, self.seats, X.HOME
        put, order = {m for ms in self.marks.values() for m in ms}, self.font.getReverseGlyphMap()
        for o, c in sorted(self.l.fresh.items(), key=lambda v: order[v[0]]):
            q = b.box(o, HOME)
            if o in put or not U.combining(chr(c)) and U.category(chr(c))[0] != "M" or b.adv(o, HOME) or not any(q):
                continue
            side = SIDE.get(U.combining(chr(c))) if half(c) else TIED.get(U.combining(chr(c)))
            if side:
                self.marks.setdefault((side, half(c) and q[0] + q[2] > 0), {})[o] = {s: (0, seats.mark_y(o, side, s)) for s in spots}
            else:
                self.marks.setdefault(KANA if X.wide(c) else DRAWN, {})[o] = dict.fromkeys(spots, (0, 0))
        everywhere = lambda o: spots + (b.bent if b.follows(o) else [])      # 폭이 둥근 정도를 따르는 글자는 끝도 따라간다
        cm = self.font.getBestCmap()
        letters = sorted({cm.get(0x25CC), *(o for o, ks in self.kinds.items() if {k[0] for k in ks} <= {"L", "N"})} - {None}, key=order.get)      # ◌는 기호를 홀로 보일 때 쓰는 바탕이다
        for key in self.marks:
            if isinstance(key, tuple):
                cls, front = self.main[key[0]], key[1]
                high = lambda o, s: (seats.att[s][cls, o] if (cls, o) in seats.att[HOME] else self.bases[cls][o][s])[1]      # noqa: B023
                self.bases[key] = {o: {s: (0 if front else b.adv(o, s), high(o, s[:2])) for s in everywhere(o)} for o in letters if (cls, o) in seats.att[HOME] or o in self.bases[cls]}
            elif key == DRAWN:
                self.bases[key] = {o: {s: (b.adv(o, s), 0) for s in everywhere(o)} for o in letters}
        kana = {o for c, o in cm.items() if o in self.wide and U.category(chr(c))[0] == "L" and {"Hira", "Kana"} & set(ud.script_extension(chr(c)))}      # 긴소리표 ー도 든다(만화의 あ゙ー゙)
        self.bases[KANA], self.wides[KANA] = {}, {o: {s: (b.adv(o, s), 0) for s in spots} for o in sorted(kana, key=order.get)}

    def _place_joined(self):
        """이음 글자(tt · ff)의 자리: 끝 글자의 자리에, 이음 글자 안에서 그 글자가 서 있는 만큼을 더한다. 사이에 기호가 낀 것(t̪t)은 이어지지 않으므로 기호는 언제나 끝 글자의 것이다."""
        b, att = self.b, self.seats.att
        t = self.font["GSUB"].table.LookupList.Lookup
        last = {l.LigGlyph: l.Component[-1] for i in lookups_of(self.font, "liga") for st in _subtables(t[i]) for ls in getattr(st, "ligatures", {}).values() for l in ls}
        assert last, "Allo의 이음 글자를 찾지 못했다"
        for cls, bases in self.bases.items():
            for o, end in last.items():
                at = {s: att[s][cls, end] for s in self.spots} if (cls, end) in att[X.HOME] else bases.get(end)
                if at and (cls, o) not in att[X.HOME]:
                    bases[o] = {s: (x + b.adv(o, s) - b.adv(end, s), y) for s, (x, y) in at.items()}

    def _mark_codes(self, g):
        """원본의 부품 g가 기호라면 그 글자(들): 부품이 Allo의 기호이거나 코드가 있는 기호일 때."""
        a, acm = self.l.plan.marks.get(g), self.l.plan.acm
        return [c for c, q in acm.items() if q == a and U.combining(chr(c))] or [c for c in self.l.means.get(g, ()) if U.combining(chr(c))]

    # 싣기
    def write(self, deltas):
        """조회로 만든다: 무리마다 (새 기호 × 모든 바탕)과 (Allo의 기호 × 새 바탕), 그리고 기호 위에 기호를 쌓는 자리. 반환: 적을 말."""
        font, seats, spots, HOME = self.font, self.seats, self.spots, X.HOME
        rank, t = font.getReverseGlyphMap(rebuild=True), font["GPOS"].table
        made = {}

        def anchor(at):
            key = tuple(round(v, 3) for s in (spots + self.b.bent if len(at) > len(spots) else spots) for v in at[s])
            if key not in made:
                made[key] = deltas.anchor({s: v[0] for s, v in at.items()}, {s: v[1] for s, v in at.items()})
            return made[key]

        def along(o, at):
            """폭이 둥근 정도를 따르는 바탕(Қ · Ж)에서는 획이 옆으로 밀린 만큼 붙임점도 함께 간다. Allo의 합성 글자(Á)에서 기호가 꼭 그만큼 옮겨 간다."""
            return at if len(at) > len(spots) or not self.b.follows(o) else {**at, **{s: (at[s[:2]][0] + self.b.slide(o, s), at[s[:2]][1]) for s in self.b.bent}}

        in_order = lambda d: sorted(d.items(), key=lambda v: rank[v[0]])

        def lookup(kind, tables, flag=0, filt=None):
            q = ot.Lookup()
            q.LookupType, q.LookupFlag, q.SubTable, q.SubTableCount = kind, flag, tables, len(tables)
            if filt is not None:
                q.MarkFilteringSet = filt
            t.LookupList.Lookup.append(q)
            t.LookupList.LookupCount = len(t.LookupList.Lookup)
            return t.LookupList.LookupCount - 1

        new, side_of = [], {**{k: k for k in self.marks}, self.main[ABOVE]: ABOVE, self.main[BELOW]: BELOW}
        for cls, bases in self.bases.items():
            fresh = self.marks.get(side_of.get(cls), {})
            old_marks = {m: {s: seats.own[s][m][1] for s in spots} for m, (c, _) in seats.own[HOME].items() if c == cls and m not in seats.taught}
            old_bases = {b: {s: seats.att[s][c, b] for s in spots} for c, b in seats.att[HOME] if c == cls}
            tables = [otl.buildMarkBasePosSubtable({m: (0, anchor(a)) for m, a in in_order(ms)}, {b: {0: anchor(along(b, a))} for b, a in in_order(bs)}, rank)
                      for ms, bs in ((fresh, {**old_bases, **bases}), (old_marks, bases), ({**fresh, **old_marks}, self.wides.get(cls, {}))) if ms and bs]      # 넓은 글자는 만 자가 넘어 표를 따로 둔다(한 표의 주소는 65,535까지다)
            if tables:
                new.append(lookup(4, tables))
        add_feature(font, "GPOS", "mark", new)
        again = []
        for i in sorted({i for r in t.FeatureList.FeatureRecord if r.FeatureTag == "mkmk" for i in r.Feature.LookupListIndex}):      # Allo의 기호에 Allo의 기호를 쌓는 조회
            t.LookupList.Lookup.append(copy.copy(t.LookupList.Lookup[i]))
            t.LookupList.LookupCount = len(t.LookupList.Lookup)
            again.append(t.LookupList.LookupCount - 1)
        add_feature(font, "GPOS", "mkmk", again)
        stack, held = [], {m for i in again for st in _subtables(t.LookupList.Lookup[i]) for m in st.Mark2Coverage.glyphs}      # held: Allo가 그 위에 기호를 쌓는 기호
        for side, edge in ((ABOVE, 3), (BELOW, 1)):      # 위로 쌓을 때는 앞 기호의 위 끝, 아래로 쌓을 때는 아래 끝에 다음 기호의 기준 높이를 맞춘다(Allo의 약속)
            old = {m: {s: seats.own[s][m][1] for s in spots} for m, (c, _) in seats.own[HOME].items() if c == self.main[side] and m not in seats.taught}
            fresh = self.marks[side]
            over = {m: {s: (a[s][0], self.b.box(m, s)[edge]) for s in spots} for m, a in {**old, **fresh}.items()}
            sets = font["GDEF"].table.MarkGlyphSetsDef
            sets.Coverage.append(otl.buildCoverage(sorted(over, key=rank.get), rank))
            sets.MarkSetCount = len(sets.Coverage)
            tables = [self._stack(one, two, anchor, rank) for one, two in ((fresh, over), (old, {m: v for m, v in over.items() if m not in held})) if one and two]
            stack.append(lookup(6, tables, 0x10, len(sets.Coverage) - 1))
        add_feature(font, "GPOS", "mkmk", stack)
        drawn = [k for k in self.marks if k in (DRAWN, KANA)]
        return f"결합 기호 {sum(map(len, self.marks.values()))}개(위 {len(self.marks[ABOVE])} · 아래 {len(self.marks[BELOW])} · 겹침 {len(self.marks[OVER])} · 오른쪽 위 {len(self.marks[RIGHT])} · 두 글자에 걸침 {sum(len(v) for k, v in self.marks.items() if isinstance(k, tuple))} · 그린 자리 {sum(len(self.marks[k]) for k in drawn)}), 바탕 글자 {len({o for d in self.bases.values() for o in d}):,}개와 한글 · 한자 · 가나 {len(self.wide):,}개"

    @staticmethod
    def _stack(one, two, anchor, rank):
        """기호 one을 기호 two에 붙이는 표(무리 하나)."""
        st = ot.MarkMarkPos()
        st.Format, st.ClassCount = 1, 1
        st.Mark1Coverage, st.Mark2Coverage = (otl.buildCoverage(sorted(m, key=rank.get), rank) for m in (one, two))
        st.Mark1Array, st.Mark2Array = ot.Mark1Array(), ot.Mark2Array()
        st.Mark1Array.MarkRecord, st.Mark2Array.Mark2Record = [], []
        for m in st.Mark1Coverage.glyphs:
            r = ot.MarkRecord()
            r.Class, r.MarkAnchor = 0, anchor(one[m])
            st.Mark1Array.MarkRecord.append(r)
        for m in st.Mark2Coverage.glyphs:
            r = ot.Mark2Record()
            r.Mark2Anchor = [anchor(two[m])]
            st.Mark2Array.Mark2Record.append(r)
        st.Mark1Array.MarkCount, st.Mark2Array.Mark2Count = len(st.Mark1Array.MarkRecord), len(st.Mark2Array.Mark2Record)
        return st
