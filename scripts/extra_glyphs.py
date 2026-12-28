#!/usr/bin/env python3
"""Pretendard에는 있고 Allo와 우리 한글 · 한자에는 없는 글자(기호 · 원문자 · 단위 · 가나 · 전각 · 그리스 · 키릴 · 라틴 확장 …)를 더한다.
빌드(build_allo.py)가 부른다. 이 파일은 '무엇을 어떻게 더하는가'만 정하고, 둥글리기는 빌드가 한글과 같은 엔진으로 한다.

규칙
1. 범위: Pretendard의 cmap에 있고 Allo와 우리 글꼴에 없는 글자 전부. 사설 영역(뜻이 정해지지 않은 코드)은 넣지 않는다.
2. 크기 · 굵기: 유니코드 동아시아 폭이 W · F · H인 글자(가나 · 전각 · 단위 · CJK 부호)는 한글과 나란히 서므로 한글과 같은 크기 · 굵기로 둔다(wide).
   나머지는 라틴과 나란히 서므로 대문자 높이 비율을 그대로 쓰고(줄이지 않는다) 굵기는 'l'의 두께가 Allo와 같아지게 둔다(latin).
3. 그림이 있는 글자(낱그림)만 엔진으로 둥글린다. 여러 그림을 모아 만든 글자(ǎ · ㎝ · Ａ)는 부품으로 짠다: 부품이 Allo에 있는 글자나 표식이면
   Allo의 글리프를 그대로 쓴다 → 라틴 · 숫자와 모양 · 굵기 · 둥근 정도 · 시각 크기(opsz)가 언제나 같다.
   그렇게 짠 전각 글자가 칸을 넘으면(￦ · ＠: SPILL) 한글 크기로 줄인 원본의 그림을 쓴다. 분수 ⅚은 Allo의 ⅝을 본떠 짠다(Plan.frac).
4. 부품의 자리: Allo의 글자에 Allo의 표식을 얹을 때는 Allo가 é를 짤 때 쓴 자리(GPOS 붙임점 + 그 글자의 형제 합성 글자에서 잰 어긋남)를 따른다.
   한쪽이 새 것이어도 원본이 그 표식을 o · O에 얹을 때와 같은 높이에 얹었으면 높이는 Allo의 약속대로다(Ӫ의 두 점 = Ö의 두 점, 결합 기호로 나누어 적은 것과도 같다).
   그 밖에는 Pretendard에서 바탕 글자와의 관계(가운데 · 위아래 틈)를 크기 비율대로 옮긴다. 이때 글자의 위아래 끝은 소문자 높이 · 대문자 높이 · 밑줄에서 잰다(둥근 글자가 넘친 만큼은 빼고 본다). 글자를 나란히 늘어놓은 것(㎝ · ǆ · ₨)은 밑줄에 앉혀 Allo의 폭으로 다시 늘어놓고, 틈은 원본의 틈을 따른다.
   굵기 4곳 × 시각 크기 4곳에서 자리를 정해 가변 자료로 싣는다(Allo의 마스터 자리와 같다). Allo의 글자 몇(A · K · V · W · X · Y · k · v · w · x · y와 모양이 비슷한 키릴 문자 Ж · К · У …)은 둥근 정도에 따라 폭도 바뀐다:
   그것을 쓰는 글자(Ǎ · Ａ · Ǩ)는 둥근 정도 3곳에서도 자리를 정해 폭과 기호의 자리가 함께 바뀐다(Bench.bent).
   놓은 뒤의 틈과 이음은 extra_space가 다듬는다: 떨어져 있어야 할 기호가 닿지 않고(ḟ · Ἁ), 이어져 있어야 할 꼬리가 떨어지지 않는다(ң · ӻ).
5. 라틴 크기의 낱글자(β · ε …)는 시각 크기에도 Allo와 같이 움직인다: 잉크 폭 · 옆 여백은 Allo의 o(대문자는 O)가, 소문자의 평평한 위 끝은 z가, 둥글게 넘친 만큼은 o가 바뀌는 만큼
   바뀐다. 그 양은 점이 그 둥근 정도에서 있는 자리로 정한다 → 한자리에 모인 점들이 갈라져 가시나 턱이 돋지 않는다(follow_opsz).
6. 검은 도형 속의 흰 글자(❶ · 🅐)는 도형과 글자를 따로 둥글린다 → 안의 글자가 검은 글자일 때와 같은 모양이 된다.
7. 원본에서 Allo에도 있는 그림을 뒤집거나 돌린 것과 똑같은 그림(Ƨ = 뒤집은 S, ↳ = 뒤집은 ↵)은 Allo의 그림을 뒤집거나 돌려 쓴다.
   곧은 획의 길이만 다른 것(↰ · ↱ · ↴와 ↵)도 그렇다(kin_of) → 화살표의 머리가 ↵ · ↳ · ⇥과 같다(원본의 머리는 속을 채운 세모, Allo의 머리는 열린 꺾쇠다).
8. 원본에서 바깥 크기가 Allo에도 있는 도형과 똑같은 도형(△ = ▲, ◇ = ◆)은 Allo의 그 도형에 크기를 맞춘다(shape_fits). Allo는 ▲ · ◆를 원본의
   0.8-0.86배로 그리므로, 라틴 크기 그대로 두면 △가 ▲보다 커진다. 글자를 둘러싼 것(Ⓐ · ①)은 안의 글자가 작아지므로 맞추지 않는다.
   유니코드 이름이 흑백 짝인 것(☆ = ★)도 그렇고, 가로로만 늘인 화살표(⟵ = ←)는 높이만 짝에 맞춘다.
9. 첨자와 분수의 작은 글자(ᵇ · ⁿ · ⁺ · ₙ)는 Allo에 있는 작은 글자(숫자, ᵃ · ᵉ · ᵒ …)의 크기 · 굵기 · 자리를 따른다(Small). Allo는 ᵃ를 원본의 0.84배로
   더 높이 그리므로, 원본대로 두면 1ˢᵗ 2ⁿᵈ의 글자마다 크기와 높이가 다르다.
10. 속을 채운 곧은 도형(▪ · ❖ · ⬆ · ⏏의 세모)은 획이 아니다. Allo가 ■ · ▲ · ◆ · ⇧를 둥글린 모양을 같은 꼴의 면에 그대로 쓴다(Solids).
    테두리로 그린 도형(△ · ◇ · ☆ · ⇪)은 바깥 모서리를 Allo의 같은 꼴(▲ · ◆ · ★ · ⇧)만큼, 구멍의 모서리를 그보다 두께만큼 덜 둥글린다: Allo의 □ · ⇧가 그렇다.
    곧은 표식(ѯ 위의 ˇ)은 Allo의 표식(ˇ · ˆ)을 상자에 맞춰 쓴다. 통째로 그린 글자 속의 점(ʲ · ΐ · ṻ)은 Allo의 점으로 바꾼다: 둥근 정도 0에서 Allo의 점은 네모다.
    Allo의 기능 '둥근 점'(ss05: 둥근 정도가 낮아도 점을 동그랗게 둔다)이 내는 짝은 새 글자에도 만든다(Solids.fill · dot_twins · round_twins).
11. 뒤집거나 돌리거나 줄인 부품은 제 윤곽으로 푼다(unfold). 좌우를 뒤집은 부품은 윤곽의 방향이 거꾸로라, 바른 윤곽과 한 글리프에 섞이면 macOS가 가늘게 그린다(ȃ).
12. 원본이 Allo에도 있는 글자를 다른 글자의 그림 하나로 적은 것이면(ʒ = ӡ, ə = ǝ) 그 다른 글자도 Allo의 그 글자다(Plan.same).
    두 글꼴이 그 글자를 달리 본 것은 아니다(Plan.apart): 음성 기호 ɑ를 원본은 그리스 문자 α의 그림으로, Allo는 한 층짜리 a로 적는다. α는 원본의 그림을 둥글린다.
    원본에서 그림까지 다른 글자 하나와 똑같은 글자(K = U+212A)는 그 글자의 글리프를 함께 쓴다(Plan.equal). 폭이 전각의 몇 분의 일로 정해진 빈칸은 줄이지 않는다(EM_SPACES).
13. 원본이 라틴 크기의 글자를 어긋나게 그린 것(기본 굵기에서만 세로획이 굵은 σ, 다른 첨자보다 큰 ʱ, 기본 굵기에서만 거꾸로 기운 ◌̋, 꼬리가 반대쪽에 달린 Ӌ)은 먼저 바로잡고(mends) 그것을 원본으로 삼는다.
"""
from __future__ import annotations

import copy
import functools
import math
import operator
import statistics
import unicodedata as U
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from graphlib import TopologicalSorter

from fontTools import agl
from fontTools.misc.fixedTools import fixedToFloat, floatToFixed
from fontTools.misc.roundTools import otRound
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPointPen, RecordingPen
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent, GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.iup import iup_delta
from fontTools.varLib.models import VariationModel, normalizeValue, piecewiseLinearMap, supportScalar
from fontTools.varLib.varStore import VarStoreInstancer

from extra_space import OUT, SLIT, Space, far, meets, move, placed
from measure import outline, scan
from rounding import _flatten, _winding, join_contours, split_contours

WEIGHTS = (100, 400, 600, 900)   # Allo의 굵기 마스터 자리
OPSZ = (9, 14, 20, 32)           # Allo의 시각 크기 마스터 자리
HOME = (400, 14)
MARK_CATS = ("Mn", "Me")
FAR = 150                        # 부품의 제자리가 원본의 부품과 이보다(단위) 다르면 옮긴 만큼이 아니라 놓인 자리를 옮긴다
LOOSE = 90                       # 나란히 늘어놓은 두 글자의 틈이 원본보다 이만큼(단위) 넓으면 원본의 틈을 쓴다(㎡: Allo의 ²는 옆 여백이 원본의 세 배다)
TINY = 20                        # 앞 글자에 붙는 표식에 남은 이보다 좁은 폭은 0으로 본다(원본의 U+0488 · U+FE20 …: 2 · 8단위)
NEAR = 40                        # 원본에서 글자의 끝이 소문자 · 대문자 높이나 밑줄에서 이만큼 안이면 그 높이의 글자로 본다(둥근 글자가 넘친 만큼)
ONE = (1, 0, 0, 1)
TURNS = (ONE, (-1, 0, 0, 1), (1, 0, 0, -1), (-1, 0, 0, -1), (0, 1, -1, 0), (0, -1, 1, 0), (0, 1, 1, 0), (0, -1, -1, 0))   # 그대로 · 좌우 · 상하 · 반 바퀴 · 직각 둘 · 대각 둘
SAME = 4.0                       # 두 그림의 점이 모두 이 거리(원본 단위) 안에서 맞으면 같은 그림으로 본다
SMALLER = 0.15                   # 쌓은 두 기호의 앞 기호가 홑 기호보다 이보다 더 낮으면 일부러 작게 그린 것으로 본다(ǻ의 고리 0.20, ṥ의 ´ 0.12, ǚ의 두 점 0.05)
STRETCH = 1.4                    # 곧은 획의 길이가 이 배까지 다른 것은 같은 짜임으로 본다(↰의 기둥은 ↵의 1.29배다)
OFF = 0.1                        # 그림의 가운데에서 벗어난 쪽: 상자의 반을 1로 놓고 이보다 가까우면 가운데로 친다
SPILL = 40                       # 전각 글자의 그림이 칸보다 이만큼(단위) 넘게 넓으면 한글 크기로 줄인 원본의 그림을 쓴다(￦ · ＠: 134 넘는다. 원본에서도 칸을 채우거나 넘는 ＿ · Ｗ는 아니다)
ROUND = ".ss05"                  # Allo의 '둥근 점' 기능과, 그것이 내는 모양의 꼬리표
EM_SPACES = {0x2004: 1 / 3, 0x2005: 1 / 4, 0x2006: 1 / 6, 0x205F: 4 / 18}      # 유니코드가 폭을 em의 분수로 정한 빈칸(크기 비율을 곱하지 않는다). U+2000-2003은 Allo의 것이다


def private(c):
    return U.category(chr(c)) == "Co"


def wide(c):
    """한글과 나란히 서는 글자인가(동아시아 폭이 넓음 · 전각 · 반각)."""
    return U.east_asian_width(chr(c)) in "WFH"


def is_mark(cps):
    """앞 글자에 붙는 표식인가(유니코드 일반 범주 Mn · Me)."""
    return bool(cps) and all(U.category(chr(c)) in MARK_CATS for c in cps)


def white(cps):
    """검은 도형 속의 흰 글자인가(❶ · 🅐 · 🅰: 유니코드 이름의 NEGATIVE)."""
    return bool(cps) and all("NEGATIVE" in U.name(chr(c), "") for c in cps)


def glyph_name(c):
    return f"uni{c:04X}" if c <= 0xFFFF else f"u{c:05X}"


def readable(name, cps):
    """글리프 name에서 새 글리프를 지을 때 쓸 이름. cps: 그 글리프의 글자들. 맥에서 만든 PDF는 글자표에 없는 글리프(한글 높이로 옮긴 →)의 글자를 이름에서 읽는다:
    이름의 첫 점 앞이 어도비 글리프 목록에 있어야 하는데 Allo의 rightArrow는 없다: 글자의 번호로 짓는다(uni2192 + .hang)."""
    head, dot, tail = name.partition(".")
    return name if not cps or agl.toUnicode(head) else glyph_name(min(cps)) + dot + tail


def tagged(font, name, tag):
    """글꼴에 있는 글리프 name에 꼬리표를 붙인 새 글리프의 이름."""
    return readable(name, [c for c, g in font.getBestCmap().items() if g == name]) + tag


def one_for(c, compat=True):
    """유니코드가 '다른 글자 하나와 같다'고 적은 글자면 그 글자(없으면 None). 정준 분해(K ← U+212A)와, compat이면 쓰임만 다른 것(U+2011 = 줄 바꿈 없는 U+2010)까지."""
    to = U.decomposition(chr(c)).split()
    n = int(bool(to) and to[0][0] == "<")
    return int(to[-1], 16) if len(to) == n + 1 and (compat or not n) else None


def round_map(allo):
    """Allo의 '둥근 점'(ss05)이 바꾸는 것 {글리프: 점이 둥근 짝}."""
    t = allo["GSUB"].table
    at = sorted({i for r in t.FeatureList.FeatureRecord if r.FeatureTag == ROUND[1:] for i in r.Feature.LookupListIndex})
    return {g: h for i in at for st in t.LookupList.Lookup[i].SubTable for g, h in getattr(st, "ExtSubTable", st).mapping.items()}


# ── 통째로 그린 글자를 부품으로 ──
def splits(kr, acm):
    """원본이 통째로 그린 라틴 크기의 글자 가운데, 원본에 있는 다른 글리프를 옮기기만 해서 그대로 짤 수 있는 것
    {글리프: ([(부품, (마스터 셋에서 옮긴 만큼 (가로, 세로)))] …, 마스터 셋의 폭, {새로 뗄 획의 이름: 마스터 셋의 윤곽})}.
    나누면 Allo에 있는 글자와 기호는 Allo의 것이 되고, 자리 · 시각 크기 · 붙임점 · 커닝도 원본이 부품으로 짠 자매 글자(Ά · đ)와 같은 길로 정해진다.
    - 기호를 얹은 글자(Ό · ᾐ, 코드가 없는 다른 모양 ḹ): 유니코드가 푸는 바탕 글자와, 같은 기호를 얹은 자매 글자(Ά · ᾀ)가 쓰는 기호가 윤곽까지 그대로 들어 있을 때.
      바탕과 기호가 모두 Allo에 있고 위아래 끝도 같으면 바탕의 폭이 조금 다른 것(ẛ)도 나눈다.
    - 기호를 위에 둘 쌓은 글자(ǚ · Ḗ): 기호가 둘 다 Allo에 있으면 두 기호의 그림을 홑 기호 둘로 나눈다(stacked).
    - 글자 밑에 앉는 결합 기호(◌̥): 위 기호의 그림을 그대로 내려 쓴 것이고 같은 기호를 단 글자(ḁ)는 다른 그림을 쓰면, 그 그림으로 바꾼다(lowered).
    - 획이 가로지르는 글자(Ⱥ · ɏ · Θ): Allo에도 있는 글자가 제자리에 그대로 들어 있고, 나머지가 두 끝이 모두 글자의 획 밖에 있는 곧은 획일 때. 그 획은 새 글리프(….bar)로 뗀다.
      글자의 획에 이어 그린 것(ɖ의 꼬리 · Ƈ의 갈고리 · ҡ의 가로줄)은 글자와 한 몸이라 그대로 둔다."""
    kg, kcm, rev, alts = kr["glyf"], kr.getBestCmap(), {}, {}
    lo, md, hi = next((a.minValue, a.defaultValue, a.maxValue) for a in kr["fvar"].axes if a.axisTag == "wght")
    sets = [kr.getGlyphSet(location={"wght": v}, normalized=False) for v in (lo, md, hi)]
    for c, g in sorted(kcm.items()):
        rev.setdefault(g, c)
    for lk in kr["GSUB"].table.LookupList.Lookup:
        for st in (getattr(x, "ExtSubTable", x) for x in lk.SubTable):
            for g, h in getattr(st, "mapping", {}).items():
                if isinstance(h, str):
                    alts.setdefault(h, g)
    memo, three = {}, range(3)

    def drawn(g):
        if g not in memo:
            memo[g] = [Gauge.contours(gs, g) for gs in sets]
        return [m[0] for m in memo[g]], [m[1] for m in memo[g]]

    def moved(c, d):
        x0, y0, *_ = Gauge.box([d])
        a, b, *_ = Gauge.box([c])
        return x0 - a, y0 - b

    def alike(c, d, t):
        return len(c) == len(d) and all(any(abs(x + t[0] - u) <= SAME and abs(y + t[1] - v) <= SAME for u, v, _ in d) for x, y, _ in c)

    def found(P, T, used=()):
        """글리프 P의 윤곽이 모두 윤곽 묶음 T에 (마스터마다 한 번 옮기기만 해서) 들어 있으면 (T에서 쓴 윤곽의 번호, 마스터마다 옮긴 만큼), 아니면 None."""
        for j in range(len(T[1])) if P[1] else ():
            if j in used or len(T[1][j]) != len(P[1][0]):
                continue
            t, hit = [moved(P[w][0], T[w][j]) for w in three], []
            for i in range(len(P[1])):
                k = next((k for k in range(len(T[1])) if k not in used and k not in hit and all(alike(P[w][i], T[w][k], t[w]) for w in three)), None)
                if k is None:
                    break
                hit.append(k)
            else:
                return hit, t
        return None

    kind = lambda c: (U.category(chr(c)), U.name(chr(c), "?").split()[0])
    apart = lambda c: U.normalize("NFD", chr(c))
    kin = defaultdict(list)                  # {(기호들, 범주, 문자): [부품으로 짠 자매 글자 …]}
    for c, g in sorted(kcm.items()):
        if len(apart(c)) > 1 and kg[g].isComposite() and len(kg[g].components) > 1:
            kin[apart(c)[1:], kind(c)].append(g)

    def with_marks(g, c, plain):
        """기호를 얹은 글자를 나눈 것(나눌 수 없으면 None). plain: g가 다른 모양이면 그 본디 글리프."""
        T, adv = drawn(g)
        base = kcm.get(ord(apart(c)[0]))
        if plain:
            base = next((h for h, a in sorted(alts.items()) if a == base and found(drawn(h)[0], T)), base)
        for h in ([plain] if plain and kg[plain].isComposite() else []) + kin[apart(c)[1:], kind(c)]:
            used, parts = [], []
            for q in kg[h].components[1:]:
                r = found(drawn(q.glyphName)[0], T, used)
                if not r:
                    break
                used += r[0]
                parts.append((q.glyphName, r[1]))
            else:
                b = found(drawn(base)[0], T, used) if base else None
                if b and len(b[0]) + len(used) == len(T[1]):
                    return [(base, b[1])] + parts, adv, {}
                rest, own = [[p for i, p in enumerate(t) if i not in used] for t in T], drawn(base)[0] if base else [[]]
                if ord(apart(c)[0]) in acm and all(ord(m) in acm for m in apart(c)[1:]) and len(rest[1]) == len(own[1]) and all(abs(Gauge.box(a)[i] - Gauge.box(b)[i]) <= SAME for a, b in zip(rest, own) for i in (1, 3)):
                    left = [Gauge.box(a)[0] - Gauge.box(b)[0] for a, b in zip(rest, own)]
                    return [(base, [(0, 0)] * 3)] + [(p, [(x - d, y) for (x, y), d in zip(t, left)]) for p, t in parts], drawn(base)[1], {}
        return None

    letters = [(c, g) for c, g in sorted(kcm.items()) if c in acm and U.category(chr(c)) in ("Lu", "Ll", "Lo") and not private(c) and not wide(c)]

    def with_bar(g):
        """획이 가로지르는 글자를 나눈 것(나눌 수 없으면 None)."""
        T, adv = drawn(g)
        best = None
        for c, h in letters:
            P = drawn(h)[0]
            r = found(P, T) if 0 < len(P[1]) < len(T[1]) else None
            if r and all(abs(y) <= 2 for _, y in r[1]) and abs(r[1][1][0]) <= 2 and (best is None or len(r[0]) > len(best[1][0])):
                best = h, r
        if not best:
            return None
        h, (used, t) = best
        bars, new = [i for i in range(len(T[1])) if i not in used], {}
        for w in three:
            ink = [[(x + t[w][0], y + t[w][1]) for x, y in c] for c in outline(sets[w], h)]
            for i in bars:
                p = T[w][i]
                if len(p) != 4 or not all(q[2] for q in p):
                    return None
                ends = [((p[k][0] + p[k - 1][0]) / 2, (p[k][1] + p[k - 1][1]) / 2) for k in range(4)]
                k = min(range(4), key=lambda k: math.dist(p[k][:2], p[k - 1][:2]))      # 짧은 변이 획의 끝이다
                one, two = ends[k], ends[k - 2]
                for (x, y), (u, v) in ((one, two), (two, one)):
                    far = math.dist((x, y), (u, v))
                    x, y = x + (u - x) * SAME / far, y + (v - y) * SAME / far
                    if any(q[0] <= x <= q[1] for q in scan(ink, y + 0.01)):
                        return None                      # 끝이 글자의 획에 묻혀 있다: 그 획에 이어 그린 것이다
        for n, i in enumerate(bars):
            new[f"{g}.bar{n + 1 if n else ''}"] = [T[w][i] for w in three]
        return [(h, t)] + [(b, [(0, 0)] * 3) for b in new], adv, new

    mid = lambda b: (b[0] + b[2]) / 2

    def seats(g):
        """글자 g의 두 부품 [(부품, 마스터마다 옮긴 만큼) …]."""
        at = []
        for gs in sets:
            rp = RecordingPen()
            gs[g].draw(rp)
            at.append([v for op, v in rp.value if op == "addComponent"])
        return [(at[1][i][0], [v[i][1][4:] for v in at]) for i in (0, 1)]

    def lowered(g, m):
        """글자 밑에 앉는 결합 기호 m의 글리프 g를, 같은 기호를 단 글자가 쓰는 그림으로 바꾼 것. 두 그림이 같거나 그런 글자가 없으면 None. 원본의 ◌̥는 å의 고리를 그대로 내린 것이라 밑줄을 넘고, ḁ의 고리는 그것보다 작다.
        높이는 그 글자에서, 가로는 본디 그림의 가운데에서 가져온다."""
        use = [seats(h)[1] for c, h in sorted(kcm.items()) if apart(c)[1:] == chr(m) and kg[h].isComposite() and len(kg[h].components) == 2]
        if len({p for p, _ in use}) != 1 or use[0][0] in (g, kg[g].components[0].glyphName):
            return None
        p, t = use[-1]
        a, b = ([Gauge.box(q) for q in drawn(n)[0]] for n in (g, p))
        return [(p, [(mid(u) - mid(v), y) for u, v, (_, y) in zip(a, b, t)])], drawn(g)[1], {}

    def stacked(rows):
        """기호를 위에 둘 쌓은 글자의 기호를 홑 기호 둘로 나눈 것 {글리프: 나눈 것}. rows: [(글자, 글리프) …].
        원본은 ǘ · ǖ의 기호를 홑 기호 둘로 짰지만 ǚ · ḗ의 것은 홑 기호와 거의 같은 크기로 따로 그렸다. 그대로 두면 홑 기호만 Allo의 것이 되어 ü와 ǚ의 점, ē와 ḗ의 줄이 서로 다르다.
        앞 기호는 그린 자리(가로 가운데 · 아래 끝)에, 뒤 기호는 그린 것과 같은 틈을 두고 놓는다. 대문자는 소문자의 그림을 쓴다: Allo의 Ấ · ấ가 그렇고, 원본이 대문자에 얹으려고 납작하게 누른 기호는 홑 기호와 닮지 않았다.
        두 기호가 맞물린 것(ΐ의 두 점 사이에 선 ´)과 앞 기호를 SMALLER보다 더 줄여 그린 것(ǻ의 고리)은 그대로 둔다."""
        got, own = {}, {}                        # own: {두 기호: 소문자가 쓰는 그림}

        def halves(g, n):
            """그림 g의 윤곽을 아래쪽 n개(앞 기호)와 나머지(뒤 기호)로 나눈 상자: 마스터마다."""
            cs = drawn(g)[0]
            order = sorted(range(len(cs[1])), key=lambda i: Gauge.box([cs[1][i]])[1])
            return [(Gauge.box([c[i] for i in order[:n]]), Gauge.box([c[i] for i in order[n:]])) for c in cs]

        for c, g in sorted(rows, key=lambda r: (U.category(chr(r[0])) != "Ll", r)):
            (base, t0), (x, t1) = seats(g)
            one, two = (kcm[ord(m)] for m in apart(c)[1:])
            n, inner, low = len(drawn(one)[0][1]), x, U.category(chr(c)) == "Ll"
            while kg[inner].isComposite() and len(kg[inner].components) == 1:
                inner = kg[inner].components[0].glyphName
            if kg[inner].isComposite():
                own.setdefault(apart(c)[1:], x) if low else None
            elif low and inner not in got and len(drawn(inner)[0][1]) == n + len(drawn(two)[0][1]):
                parts, (a, b) = halves(inner, n), ([Gauge.box(q) for q in drawn(m)[0]] for m in (one, two))
                if parts[1][0][3] - parts[1][0][1] >= (1 - SMALLER) * (a[1][3] - a[1][1]) and parts[1][1][1] >= parts[1][0][3]:
                    front = [(mid(p) - mid(s), p[1] - s[1]) for (p, _), s in zip(parts, a)]
                    back = [(mid(q) - mid(s), p[1] + r[3] - r[1] + q[1] - p[3] - s[1]) for (p, q), r, s in zip(parts, a, b)]
                    got[inner] = [(one, front), (two, back)], drawn(inner)[1], {}
                    own.setdefault(apart(c)[1:], x)
            elif not low and inner not in got and apart(c)[1:] in own:
                y = own[apart(c)[1:]]
                got[g] = [(base, t0), (y, [(t[0] + mid(p) - mid(q), t[1] + p[1] - q[1]) for t, (p, _), (q, _) in zip(t1, halves(x, n), halves(y, n))])], drawn(g)[1], {}
        return got

    out, stacks = {}, []                          # stacks: [(글자, 글리프) …] 기호를 위에 둘 쌓은 것
    for g in kr.getGlyphOrder():
        coded = g in rev and not private(rev[g])
        c = rev[g] if coded else rev.get(alts.get(g))
        if c is None or private(c) or wide(c) or U.category(chr(c))[0] != "L" or 0xAC00 <= c <= 0xD7A3 or coded and c in acm:
            continue
        if kg[g].isComposite():
            if len(kg[g].components) == 2 and len(apart(c)) == 3 and all(U.combining(m) == 230 and ord(m) in acm and ord(m) in kcm for m in apart(c)[1:]):
                stacks.append((c, g))
            continue
        if kg[g].numberOfContours < 2:
            continue
        got = with_marks(g, c, None if coded else alts[g]) if len(apart(c)) > 1 else with_bar(g) if coded else None
        if got:
            (base, t), *rest = got[0]
            if abs(t[1][0]) <= 2 and abs(t[1][1]) <= 2:      # 바탕의 자리가 기본 굵기에서 끝수만큼만 다르다: 제자리에 둔다
                t = [t[0], (0, 0), t[2]]
            out[g] = [(base, t)] + rest, *got[1:]
    out.update(stacked(stacks))
    for m, g in sorted(kcm.items()):
        if m not in acm and U.combining(chr(m)) == 220 and kg[g].isComposite() and len(kg[g].components) == 1:
            got = lowered(g, m)
            out.update({g: got} if got else {})
    return out


def unpack(kr, todo):
    """splits · mends가 찾은 대로 글꼴 kr의 글리프를 부품으로 바꾸거나, 부품이 None이면 그림을 바꾼다. 반환: kr."""
    glyf, hmtx, var, order = kr["glyf"], kr["hmtx"].metrics, kr["gvar"].variations, list(kr.getGlyphOrder())
    regions = ({"wght": (-1.0, -1.0, 0.0)}, {"wght": (0.0, 1.0, 1.0)})

    def put(name, g, rows, adv):
        """글리프와 두 끝 마스터의 변화를 싣는다. rows: 마스터 셋의 점(부품은 옮긴 만큼)."""
        glyf.glyphs[name] = g
        g.recalcBounds(glyf)
        hmtx[name] = (otRound(adv[1]), g.xMin)
        var[name] = [TupleVariation(dict(r), [(otRound(a[0]) - otRound(b[0]), otRound(a[1]) - otRound(b[1])) for a, b in zip(rows[k], rows[1])] + [(0, 0), (otRound(adv[k]) - otRound(adv[1]), 0), (0, 0), (0, 0)])
                     for r, k in zip(regions, (0, 2))]

    order += [n for *_, new in todo.values() for n in new if n not in glyf.glyphs]
    kr.setGlyphOrder(order)
    glyf.glyphOrder = order
    for name, (parts, adv, new) in todo.items():
        for n, cs in new.items():                    # 획 하나(윤곽 하나)이거나, 다시 그린 글자(윤곽의 묶음)
            cs = cs if parts is None else [[c] for c in cs]
            flat = [[p for c in m for p in c] for m in cs]
            g = Glyph()
            g.numberOfContours, g.endPtsOfContours, g.flags = len(cs[1]), [sum(map(len, cs[1][:i + 1])) - 1 for i in range(len(cs[1]))], bytearray(int(on) for *_, on in flat[1])
            g.coordinates, g.program = GlyphCoordinates([(otRound(x), otRound(y)) for x, y, _ in flat[1]]), ttProgram.Program()
            g.program.fromBytecode(b"")
            put(n, g, flat, adv)
        if parts is None:
            continue
        g = Glyph()
        g.numberOfContours, g.components = -1, []
        for p, t in parts:
            c = GlyphComponent()
            c.glyphName, c.x, c.y, c.flags = p, otRound(t[1][0]), otRound(t[1][1]), 0x0002 | 0x0004
            g.components.append(c)
        put(name, g, [[t[k] for _, t in parts] for k in range(3)], adv)
    return kr


# ── 원본이 어긋나게 그린 것을 바로잡기 ──
STOUT = 1.07         # 기본 굵기의 기둥이 같은 무리의 보통 글자(l · I)보다 이 배 넘게 굵으면 원본이 어긋난 것이다. 보통 글자는 1.06배(ε)까지이고, 어긋난 글자는 1.09배(Ϟ)부터 1.2배까지다
PART = 0.8           # 기둥의 두께를 볼 때 굵은 쪽에서 5분의 1째 값을 본다: 획의 일부만 굵은 글자(ω의 양옆, ѭ에서 ѫ인 쪽)가 있다. 더 굵은 쪽을 보면 획이 겹친 자리(ệ)가 걸린다
LONG = 1.6           # 안쪽으로 잰 길이가 기둥의 이 배를 넘는 세로 변은 기둥의 옆이 아니라 가로획의 끝이다
FLUSH = 1.5          # 두 윤곽의 변이 이만큼(원본 단위) 안에 있으면 한자리에 맞춰 그린 것이다(귀퉁이는 CLASP)
MISFIT = 0.03        # 첨자의 크기가 같은 무리의 비율에서 이만큼 넘게 벗어나면 원본이 다른 크기로 그린 것이다(보통 첨자는 0.015까지, 벗어난 것은 0.08부터)
SCRIPT = {"<super>": "sups", "<sub>": "subs"}
# 유니코드 이름이 서로 뒤집거나 돌린 것이라고 말하는 부호: (이름의 말, 짝의 이름에서 그 자리에 오는 말, 짝의 그림에 하는 변형)
MIRRORED = (("REVERSED COMMA", "TURNED COMMA", (1, 0, 0, -1)), ("DOUBLE ACUTE", "DOUBLE GRAVE", (-1, 0, 0, 1)), ("LEFT HALF RING", "RIGHT HALF RING", (-1, 0, 0, 1)),
            ("LETTER LEFT ARROWHEAD", "LETTER UP ARROWHEAD", (0, 1, -1, 0)), ("LETTER RIGHT ARROWHEAD", "LETTER UP ARROWHEAD", (0, -1, 1, 0)))


def small_of(c):
    """코드 포인트 c가 글자 하나의 첨자이면 ("sups" | "subs", 바탕 글자), 아니면 None. 유니코드가 풀이를 적지 않은 ˀ · ˁ는 이름으로 안다: 이름에 SMALL만 더 붙은 첨자(ˤ)의 바탕이거나,
    MODIFIER LETTER 자리에 LATIN LETTER가 오는 글자(ʔ)다."""
    d = U.decomposition(chr(c)).split()
    if len(d) == 2 and d[0] in SCRIPT:
        return SCRIPT[d[0]], chr(int(d[1], 16))
    head, said = "MODIFIER LETTER ", U.name(chr(c), "")
    for name in (f"{head}SMALL {said[len(head):]}", f"LATIN LETTER {said[len(head):]}") if said.startswith(head) else ():
        try:
            x = U.lookup(name)
        except KeyError:
            continue
        return small_of(ord(x)) if name.startswith(head) else ("sups", x)
    return None


def is_script(c):
    """위나 아래에 작게 쓰는 글자인가(ʰ · ₂ · ℠ · ˀ)."""
    return U.decomposition(chr(c)).startswith(tuple(SCRIPT)) or small_of(c) is not None


def pillars(cs, still=12, slack=1.6):
    """그림을 still 간격으로 가로로 훑어, 위아래 이웃 줄에서도 두 변이 제자리인(곧게 선) 획의 두께들."""
    P, (_, y0, _, y1) = [_flatten(c) for c in cs], Gauge.box(cs)
    rows = [scan(P, y0 + 5.31 + still * k) for k in range(int((y1 - y0 - 10) / still))]
    return [e - s for low, now, high in zip(rows, rows[1:], rows[2:]) for s, e in now if all(any(abs(u - s) < slack and abs(v - e) < slack for u, v in r) for r in (low, high))]


def pillar(cs, most=math.inf, part=0.5):
    """그림의 기둥 두께: pillars를 늘어놓았을 때 part째 값(0.5는 가운데 값). most보다 긴 것은 가로획을 가로로 잰 것이라 뺀다. 곧은 기둥이 없으면 0."""
    v = sorted(t for t in pillars(cs) if t < most)
    return v[int(len(v) * part)] if v else 0.0


def slimmed(cs, flat, bowl):
    """윤곽 묶음 cs에서 보통 글자의 곧은 기둥(flat) · 둥근 배(bowl)보다 굵은 세로획만 그 두께로 줄인 것.
    글자의 겉은 그대로 두고 속공간 쪽을 넓힌다: 맨 왼쪽 획은 오른쪽 변만, 맨 오른쪽 획은 왼쪽 변만, 그 사이의 획은 놓인 자리에 비례하여 두 변을 나누어 옮긴다. 원본은 이 글자들의 겉너비와 옆 여백은 보통 글자와 같은 비율로 그렸고 획의 속쪽만
    두껍다(가는 마스터에서 굵은 마스터까지 겉너비가 기본 굵기에서 0.40째에 온다. 보통 글자는 0.39이고, 두 변을 똑같이 옮기면 0.33이 되어 기본 굵기만 옆 여백이 14단위까지 넓어진다).
    가로획의 두께와 위아래 끝도 그대로다. 비스듬한 변은 기운 만큼 덜 옮기고, 가로획의 끝과 점은 옮기지 않는다. 점은 물러난 두 변이 만나는 곳으로 가므로 곧던 변은 곧고, 획을 자른 변은 돌지 않는다.
    원본이 두 윤곽을 한자리에 맞춰 그린 곳(고리의 끝과 기둥의 옆: ʔ, 두 획이 나눠 가진 귀퉁이: ͷ, 가로로 끊긴 기둥의 토막: Ʀ)은 함께 옮긴다."""
    P = [_flatten(c) for c in cs]
    ccw = 1 if _turning(max(P, key=lambda p: abs(_turning(p)))) > 0 else -1
    west, _, east, _ = Gauge.box(cs)

    def run(i, x, y, nx):
        """윤곽 i의 변 위의 점 (x, y)에서 잉크 속으로 가로로 잰 길이. 다른 획에 묻힌 변은 제 윤곽에서만 잰다. 잴 수 없으면 None."""
        for rows in (scan(P, y), scan([P[i]], y)):
            hit = next((e - s for s, e in rows if abs((e if nx > 0 else s) - x) <= 1), None)
            if hit is not None:
                return hit
        return None

    def cut(c, k):
        """점 k에서 시작하는 곧은 변이 획의 끝을 자른 변인가: 두께만큼 짧고, 양 끝에서 같은 쪽으로 꺾여 두 옆 변이 서로 마주 본다."""
        n, p, q = len(c), c[k], c[(k + 1) % len(c)]
        before = next((c[k - d] for d in range(1, n) if math.dist(c[k - d][:2], p[:2]) > 0.5), None)
        after = next((c[(k + 1 + d) % n] for d in range(1, n) if math.dist(c[(k + 1 + d) % n][:2], q[:2]) > 0.5), None)
        if not p[2] or not q[2] or before is None or after is None or math.dist(p[:2], q[:2]) > LONG * flat:
            return False
        a, b = (math.degrees(_turn(u, v)) * ccw for u, v in ((_side(before, p), _side(p, q)), (_side(p, q), _side(q, after))))
        return a > 45 and b > 45 and a + b > 140

    edges, seen = [], []                     # edges: 윤곽마다 [(시작 점의 번호, 끝 점의 번호, 밖을 보는 방향, 무리의 번호, 옮길 변인가, 획을 자른 변인가)], seen: 무리마다 [(두께, 곧은 변인가)]
    for i, c in enumerate(cs):
        n, row, last, (left, foot, right, head) = len(c), [], None, Gauge.box([c])
        dot = max(right - left, head - foot) <= LONG * flat
        long = {k: math.dist(c[k][:2], c[(k + 1) % n][:2]) for k in range(n)}
        long = {k: v for k, v in long.items() if v >= 0.5}
        face = {k: (ccw * (c[(k + 1) % n][1] - c[k][1]) / v, ccw * (c[k][0] - c[(k + 1) % n][0]) / v) for k, v in long.items()}      # 변마다 밖을 보는 방향
        cuts, order = {k for k in long if not dot and cut(c, k)}, list(long)
        for m, k in enumerate(order):        # 자른 변에 붙은 짧은 토막은 그 너머의 변과 한 변으로 본다(ƭ의 갈고리 끝에는 45도로 누운 3단위짜리 토막이 있다)
            before, after = order[m - 1], order[(m + 1) % len(order)]
            if long[k] < CLASP and k not in cuts and (before in cuts) != (after in cuts):
                face[k] = face[after if before in cuts else before]
        for k in order:
            (x0, y0, on0), (x1, y1, on1), (nx, ny) = c[k], c[(k + 1) % n], face[k]
            side = 0 if dot or abs(nx) <= 0.05 or k in cuts else 1 if nx > 0 else -1
            if last is None or side != last[0] or on0 and last[1] * nx + last[2] * ny < math.cos(math.radians(20)):
                seen.append([])
            last = side, nx, ny
            row.append((k, (k + 1) % n, nx, ny, len(seen) - 1, bool(side), k in cuts))
            if not side:
                continue
            at = []                          # 두께를 잴 자리: 곧게 선 변이나, 조절점이 하나인 곡선에서 곧게 선 부분
            if on0 and on1:
                if abs(nx) >= 0.97 and abs(y1 - y0) > 16:
                    at = [(x0 + (x1 - x0) * t / 16, y0 + (y1 - y0) * t / 16, nx) for t in range(1, 16)]
            else:
                j = k if not on0 else (k + 1) % n
                a, q, b = (c[(j + d) % n] for d in (-1, 0, 1))
                a, b = (v if v[2] else ((v[0] + q[0]) / 2, (v[1] + q[1]) / 2) for v in (a, b))
                for t in (v / 16 for v in (range(9) if j != k else range(8, 17))):
                    dx, dy = ((1 - t) * (q[m] - a[m]) + t * (b[m] - q[m]) for m in (0, 1))
                    if math.hypot(dx, dy) > 0.5 and abs(dy) / math.hypot(dx, dy) >= 0.985:
                        at.append((*((1 - t) ** 2 * a[m] + 2 * t * (1 - t) * q[m] + t * t * b[m] for m in (0, 1)), ccw * dy))
            seen[-1] += [(r, on0 and on1) for x, y, m in at for r in [run(i, x, y + 0.013, m)] if r is not None]
        if row:                              # 윤곽의 첫 점에서 갈라진 한 무리를 잇는다
            (k, _, nx, ny, g, free, _), (_, _, u, v, h, also, _) = row[0], row[-1]
            if g != h and free and also and nx * u > 0 and (not c[k][2] or nx * u + ny * v >= math.cos(math.radians(20))):
                seen[g], seen[h] = seen[g] + seen[h], []
                row = [(*r[:4], g if r[4] == h else r[4], *r[5:]) for r in row]
        edges.append(row)
    less = []                                # 무리마다 획에서 줄일 만큼의 절반. 잴 자리가 없는 무리(비스듬한 획)는 None
    for v in seen:
        thin = [r for r, _ in v if r <= LONG * flat]
        want = flat if 2 * sum(s for _, s in v) > len(v) else bowl
        less.append(None if not v else max(0.0, (statistics.median(thin) - want) / 2) if len(thin) > 1 else 0.0)
    most = [d for v, d in zip(seen, less) for _ in v if d]
    usual = statistics.median(most) if most else 0.0
    less = [usual if d is None else 0.0 if d < 0.015 * flat else d for d in less]

    def share(g, x, nx):
        """무리 g의 변에서 가로 자리가 x인 곳을 옮길 만큼. 획에서 줄일 만큼을 두 변이 나누어 진다: 글자의 왼쪽 끝에 선 변과 오른쪽 끝에 선 변은 움직이지 않고, 그 사이는 자리에 비례한다."""
        room = east - west - flat - 2 * less[g]
        return less[g] * (2 * min(1.0, max(0.0, (east - x if nx > 0 else x - west) / room)) if room > 1 else 1.0)

    fall = lambda nx: max(0.0, nx * nx - 0.12) / 0.88      # 변이 기운 만큼 덜 옮긴다. 가로에서 20도 안쪽으로 누운 변(가로획, 갈고리의 끝)은 그대로다
    lined, go = [], []                       # lined: 옮기는 곧은 세로 변 [(윤곽, x, 아래, 위, 방향, 가로로 옮길 만큼)], go: 윤곽마다 점을 옮길 만큼 (가로, 세로)
    for i, (c, row) in enumerate(zip(cs, edges)):
        for a, b, nx, _, g, free, _ in row:
            if free and less[g] and abs(nx) >= 0.97:
                x = (c[a][0] + c[b][0]) / 2
                lined.append((i, x, *sorted((c[a][1], c[b][1])), nx > 0, share(g, x, nx) * nx))
    over = {i: j for i, c in enumerate(cs) for left, _, right, _ in [Gauge.box([c])] for j in {j for j, *_ in lined} - {i} if all(any(k == j and way == east_ and abs(u - x) <= FLUSH for k, u, _, _, way, _ in lined) for x, east_ in ((left, False), (right, True)))}      # {기둥을 가로로 끊은 토막(Ʀ의 왼쪽 위): 그 기둥}: 좌우의 변이 모두 기둥과 한 줄이다
    for i, (c, row) in enumerate(zip(cs, edges)):
        back, shift = [], {}                 # back: 변마다 (밖을 보는 방향, 그 자리의 x에서 변이 물러날 거리)
        for a, b, nx, ny, g, free, _ in row:
            d = 0.0
            if not free and abs(nx) >= 0.97:     # 다른 윤곽의 옮긴 변과 한자리에 있는 변은 함께 간다
                x, (y0, y1) = (c[a][0] + c[b][0]) / 2, sorted((c[a][1], c[b][1]))
                d = next((d * nx for j, u, v0, v1, way, d in lined if j != i and abs(u - x) <= FLUSH and way == (nx > 0) and (over.get(i) == j or v0 <= y1 + FLUSH and y0 <= v1 + FLUSH)), 0.0)
            back.append((nx, ny, (lambda x, g=g, nx=nx: share(g, x, nx) * fall(nx)) if free else (lambda x, d=d: d)))
        for (nx, ny, d), (u, v, e), (k, *_) in zip(back[-1:] + back[:-1], back, row):      # 점은 앞뒤의 물러난 두 변이 만나는 곳으로 간다. 두 변이 거의 나란하면 변에서 곧바로 물러난다
            d, e, cross = d(c[k][0]), e(c[k][0]), nx * v - ny * u
            if abs(cross) > 0.2:
                shift[k] = (d * v - e * ny) / cross, (nx * e - u * d) / cross
            else:
                far = math.hypot(nx + u, ny + v)
                shift[k] = tuple((d + e) / 2 * m / far for m in (nx + u, ny + v))
        go.append([next((shift[(k + j) % len(c)] for j in range(len(c)) if (k + j) % len(c) in shift), (0.0, 0.0)) for k in range(len(c))])      # 뒤의 점과 겹친 점은 함께 간다
    for i, c in enumerate(cs):
        for k, p in enumerate(c):
            for j, m in ((j, m) for j in range(i) for m, q in enumerate(cs[j]) if p[2] and q[2] and math.dist(p[:2], q[:2]) <= CLASP):
                go[i][k] = go[j][m] = (go[i][k][0] + go[j][m][0]) / 2, 0.0
    return [[(x - d, y - e, on) for (x, y, on), (d, e) in zip(c, g)] for c, g in zip(cs, go)]


def mends(kr):
    """원본이 어긋나게 그린 글리프를 바로잡은 것 {글리프: splits와 같은 꼴(부품이 없으면 None)}. kr: 통째로 그린 글자를 나눈 원본(unpack).
    고친 것이 곧 '원본'이 된다: 크기 맞춤 · 둥글리기 · 검사가 모두 이 그림을 본다. 한글 · 한자 · 가나 · 전각 글자는 손대지 않는다.
    - 기본 굵기만 굵은 글자(σ · ω · ξ · Ɛ · Ə …): 원본은 이 무리의 세로획만 기본 마스터에서 16% 굵게 그렸다(가로획과 가는 마스터는 같고, 굵은 마스터는 오히려 6% 가늘다). 그 마스터의 세로획을 보통 글자의
      두께로 줄인다(slimmed). Allo에도 있는 글자(ɔ · ſ)까지 함께 고쳐, 원본에서 같은 그림이던 글자(ͻ = ɔ)는 여전히 같다.
    - 첨자(ʱ · ʴ · ˤ · ₔ · ˀ …): 원본은 이들만 다른 첨자(ʰ · ₑ)보다 크고 굵게, 다른 높이에 그렸다. 바탕 글자를 다른 첨자와 같은 비율 · 굵기 · 높이로 줄여 다시 그린다.
    - 뒤집은 짝(MIRRORED: ʽ와 ʻ, ◌̋와 ◌̏, ◌͑와 ◌͗, ˂와 ˄): 짝의 그림을 뒤집거나 돌려 쓴다 → 한쪽이 Allo의 그림이면 다른 쪽도 그렇다. 가로 가운데와 폭은 원본대로다. 뒤집은 그림이 원본에 이미 있으면(ʽ = ‛) 그것을 쓴다.
      원본의 ◌̋는 기본 마스터만 ◌̏로 그려져 있다(Pretendard Regular의 n̋가 n̏로 보인다): 그 사이의 굵기에서는 두 획이 겹친다. ◌͑는 가는 마스터에서 ◌͗보다 24% 작다.
    - 꼬리의 쪽: 소문자는 기둥의 왼쪽에 단 꼬리를 대문자는 오른쪽에 단 것(Ӌ가 Ҷ와 똑같다)은 소문자처럼 단다.
    - 꼬리의 옆 변(Ҵ · ҵ, 원본의 Ц · Щ도): 밑줄 아래로 내려온 평평한 꼬리의 바깥 변만 비스듬해서 굵기 100에서는 아래로 갈수록 44 → 30으로 가늘어진다. 바깥 변은 바깥쪽 끝에 곧게 세우고, 안쪽 변은 기둥(l)의
      두께가 되게 옮긴다. Allo의 Ц · ц도 그렇다. 글자의 상자와 폭은 그대로다.
    - 한 줄의 점(⁝ · ˸): 기본 굵기에서 세로로 한 줄인 같은 부품은 모든 굵기에서 한 줄에 둔다."""
    glyf, kcm, rev, alts, now, out, three = kr["glyf"], kr.getBestCmap(), {}, {}, {}, {}, range(3)
    lo, md, hi = next((a.minValue, a.defaultValue, a.maxValue) for a in kr["fvar"].axes if a.axisTag == "wght")
    sets = [kr.getGlyphSet(location={"wght": v}, normalized=False) for v in (lo, md, hi)]
    for c, g in sorted(kcm.items()):
        rev.setdefault(g, c)
    for lk in kr["GSUB"].table.LookupList.Lookup:
        for st in (getattr(x, "ExtSubTable", x) for x in lk.SubTable):
            for g, h in getattr(st, "mapping", {}).items():
                if isinstance(h, str):
                    alts.setdefault(h, g)

    def seats(g):
        """합성 글리프 g의 부품 [(부품, 마스터마다의 변형 (a, b, c, d, 가로, 세로))]."""
        at = []
        for gs in sets:
            rp = RecordingPen()
            gs[g].draw(rp)
            at.append([v for op, v in rp.value if op == "addComponent"])
        return [(at[1][i][0], [v[i][1] for v in at]) for i in range(len(at[1]))]

    def drawn(g):
        """글리프 g의 (마스터 셋의 윤곽, 마스터 셋의 폭). 이미 고친 것이면 고친 그림이고, 고친 부품을 쓰는 것도 그렇다."""
        if g not in now:
            cs, adv = zip(*(Gauge.contours(gs, g) for gs in sets))
            if glyf[g].isComposite():
                cs = [[[(t[k][0] * x + t[k][2] * y + t[k][4], t[k][1] * x + t[k][3] * y + t[k][5], on) for x, y, on in c] for p, t in seats(g) for c in drawn(p)[0][k]] for k in three]
            now[g] = list(cs), list(adv)
        return now[g]

    def redraw(g, cs, adv):
        now[g] = cs, adv
        out[g] = None, adv, {g: cs}

    def at(g, p):
        """글리프 g의 원본 굵기 p: (윤곽, 폭)."""
        cs, adv = drawn(g)
        i, t = (0, (p - lo) / (md - lo)) if p <= md else (1, (p - md) / (hi - md))
        return [[(x + (u - x) * t, y + (v - y) * t, on) for (x, y, on), (u, v, _) in zip(a, b)] for a, b in zip(cs[i], cs[i + 1])], adv[i] + (adv[i + 1] - adv[i]) * t

    mid = lambda b: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    letters = {}                             # {라틴 크기의 낱그림: 그것이 나타내는 글자}
    for g in kr.getGlyphOrder():
        c = rev[g] if g in rev and not private(rev[g]) else rev.get(alts.get(g))
        if c is not None and not private(c) and not wide(c) and not 0x1100 <= c <= 0x11FF and glyf[g].numberOfContours > 0:
            letters[g] = c

    # 기본 굵기만 굵은 글자
    stem = lambda ch, most=math.inf: pillar(drawn(kcm[ord(ch)])[0][1], most)
    high = lambda cs: Gauge.box(cs)[3] - Gauge.box(cs)[1]
    ref = {small: (f, stem(o, LONG * f)) for small, i, o in ((True, "l", "o"), (False, "I", "O")) for f in [stem(i)]}
    ends = [pillar(m) for m in drawn(kcm[ord("I")])[0]]
    for g, c in letters.items():
        kind = U.category(chr(c))
        if kind in ("Ll", "Lu", "Lt", "Lo"):
            cs, adv = drawn(g)
            thin, _, bold = (pillar(m, LONG * v) for m, v in zip(cs, ends))
            fair = thin + (bold - thin) * (md - lo) / (hi - lo)      # 가는 · 굵은 마스터를 곧게 이은 두께
            f, b = ref[kind == "Ll" or kind == "Lo" and abs(fair - ref[True][0]) < abs(fair - ref[False][0])]      # 대소문자가 없는 글자는 그 두께가 가까운 쪽(ʔ는 l, ꟿ는 I)
            if pillar(cs[1], LONG * f, PART) > STOUT * f:
                redraw(g, [cs[0], slimmed(cs[1], f, b), cs[2]], adv)

    # 첨자
    pairs = [(g, kcm[ord(s[1])], s[0]) for c, g in sorted(kcm.items()) if not wide(c) and not private(c) for s in [small_of(c)] if s and ord(s[1]) in kcm and U.category(s[1])[0] == "L"]
    bar, rule = [pillar(m) for m in drawn(kcm[ord("l")])[0]], []
    thick = {b: [pillar(m, LONG * f) for m, f in zip(drawn(b)[0], bar)] for b in {b: 0 for _, b, _ in pairs}}      # 바탕 글자의 기둥 두께
    for k in three:
        size = statistics.median(high(drawn(g)[0][k]) / high(drawn(b)[0][k]) for g, b, _ in pairs)
        heavy = []                           # 첨자의 기둥 두께가 되는 바탕 글자의 굵기
        for g, b, _ in pairs:
            t, own = pillar(drawn(g)[0][k], 2 * size * bar[k]) / size, thick[b]
            if t and all(own) and own[0] < own[1] < own[2]:
                i = 0 if t <= own[1] else 1
                heavy.append((lo, md)[i] + (t - own[i]) / (own[i + 1] - own[i]) * (md - lo, hi - md)[i])
        p = min(hi, max(lo, statistics.median(heavy)))
        rows = [(g, tag, Gauge.box(drawn(g)[0][k]), drawn(g)[1][k], Gauge.box(q), a) for g, b, tag in pairs for q, a in [at(b, p)]]
        low = {tag: statistics.median(u[1] - size * v[1] for _, t, u, _, v, _ in rows if t == tag) for tag in SCRIPT.values()}
        rule.append((p, size, statistics.median(u[0] - size * v[0] for _, _, u, _, v, _ in rows), statistics.median(a - size * b for *_, a, _, b in rows), low))
    for g, b, tag in pairs:
        if glyf[g].numberOfContours > 0 and abs(high(drawn(g)[0][1]) / high(drawn(b)[0][1]) / rule[1][1] - 1) > MISFIT:
            rows = [([[(size * x + left, size * y + low[tag], on) for x, y, on in c] for c in q], size * a + more) for p, size, left, more, low in rule for q, a in [at(b, p)]]
            redraw(g, [r[0] for r in rows], [r[1] for r in rows])

    # 뒤집은 짝
    def root(g):
        """부품 하나를 옮기거나 뒤집어 쓴 글리프를 거슬러 올라간 낱그림."""
        while glyf[g].isComposite() and len(glyf[g].components) == 1:
            g = glyf[g].components[0].glyphName
        return g

    def alike(p, q):
        """두 그림이 옮기면 포개지는가: 상자의 왼쪽 아래에서 잰 점들이 1단위 안에서 같다."""
        a, b = (sorted((x - o[0], y - o[1]) for c in m for x, y, _ in c) for m in (p, q) for o in [Gauge.box(m)])
        return len(a) == len(b) and all(abs(x - u) <= 1 and abs(y - v) <= 1 for (x, y), (u, v) in zip(a, b))

    for c, g in sorted(kcm.items(), key=lambda r: (glyf[r[1]].isComposite(), r)):      # 낱그림을 고치면 그것으로 짠 것(˶ = 옮긴 ◌̋)은 따라온다
        said = U.name(chr(c), "")
        for word, other, t in MIRRORED if U.category(chr(c)) in ("Mn", "Lm", "Sk") else ():
            try:
                mate = kcm.get(ord(U.lookup(said.replace(word, other)))) if word in said else None
            except KeyError:
                mate = None
            if mate is None:
                continue
            cs, adv = drawn(g)
            new = []
            for m, q in zip(cs, drawn(mate)[0]):
                q = [[(t[0] * x + t[2] * y, t[1] * x + t[3] * y, on) for x, y, on in c] for c in q]
                (x, _), (_, y), (u, v) = mid(Gauge.box(m)), mid(Gauge.box(drawn(mate)[0][len(new)])), mid(Gauge.box(q))
                q = [[(a + x - u, b + y - v, on) for a, b, on in c] for c in q]
                new.append([[c[0]] + c[:0:-1] for c in q] if t[0] * t[3] - t[1] * t[2] < 0 else q)              # 뒤집으면 윤곽의 방향이 거꾸로가 된다
            if any(max(abs(a - b) for a, b in zip(Gauge.box(m), Gauge.box(q))) > SAME for m, q in zip(cs, new)):
                twin = next((h for h in sorted(set(kcm.values())) if h not in (g, mate) and root(h) == root(mate) and all(alike(p, q) for p, q in zip(new, drawn(h)[0]))), None)
                if twin:                     # 뒤집은 그림이 이미 있다(ʽ는 ‛와 같은 그림이다): ʻ가 ‘를, ʼ가 ’를 옮긴 것이듯 그것을 옆으로만 옮겨 쓴다 → 높이도 그 부호와 같다
                    row = [(mid(Gauge.box(q))[0] - mid(Gauge.box(p))[0], 0) for p, q in zip(drawn(twin)[0], new)]
                    out[g] = [(twin, row)], adv, {}
                    now[g] = [[[(x + d, y, on) for x, y, on in c] for c in p] for p, (d, _) in zip(drawn(twin)[0], row)], adv
                else:
                    redraw(g, new, adv)

    # 꼬리의 쪽
    for c, g in sorted(kcm.items()):
        h = kcm.get(ord(chr(c).lower())) if U.category(chr(c)) == "Lu" and len(chr(c).lower()) == 1 and not U.decomposition(chr(c)) else None
        if h is None or not glyf[g].isComposite() or not glyf[h].isComposite() or len(seats(g)) != 2 or [p for p, _ in seats(g)][1:] != [p for p, _ in seats(h)][1:]:
            continue
        tail, t = seats(g)[1]
        foot = Gauge.box(drawn(tail)[0][1])
        if foot[1] + t[1][5] > -NEAR or foot[3] + t[1][5] > high(drawn(g)[0][1]) / 2:       # 밑줄 아래로 내려간 것만이 꼬리다(Ƚ의 가로획은 아니다)
            continue
        spots = []                           # 대문자 · 소문자: (바탕, 마스터마다 (꼬리의 상자, 꼬리가 달린 기둥의 두 변))
        for q in (g, h):
            (base, _), (tail, t) = seats(q)
            legs = []
            for k in three:
                b = Gauge.box(drawn(tail)[0][k])
                x0, x1 = b[0] + t[k][4], b[2] + t[k][4]
                feet = scan([_flatten(c) for c in drawn(base)[0][k]], 20.31)
                legs.append((x0, x1, *min(feet, key=lambda r: abs(r[0] + r[1] - x0 - x1))) if feet else None)
            spots.append((base, t, legs))
        (base, t, big), (small, _, less) = spots
        side = lambda v: v[0] + v[1] > v[2] + v[3]
        if None not in big + less and side(big[1]) != side(less[1]):
            edge = 2 if side(big[1]) else 3      # 대문자의 꼬리가 오른쪽이면 소문자의 꼬리는 기둥의 왼쪽 변에 붙어 있다
            shift = [(b[edge] - a[edge]) - (b[0] - a[0]) for a, b in zip(less, big)]
            adv = [drawn(base)[1][k] + drawn(h)[1][k] - drawn(small)[1][k] for k in three]
            out[g] = [(base, [(0, 0)] * 3), (seats(g)[1][0], [(m[4] + d, m[5]) for m, d in zip(t, shift)])], adv, {}

    # 꼬리의 옆 변
    bar = [pillar(m) for m in drawn(kcm[ord("l")])[0]]
    for g, c in letters.items():
        (cs, adv), new = drawn(g), None
        for i, q in enumerate(cs[1]):
            n = len(q)
            foot = [j for j in range(n) if all(p[2] for p in q) and q[j][1] < -NEAR]
            if n != 6 or len(foot) != 2 or (foot[1] - foot[0]) % n not in (1, n - 1):
                continue
            a, b = foot if (foot[1] - foot[0]) % n == 1 else foot[::-1]
            up, down = (a - 1) % n, (b + 1) % n      # 꼬리의 두 옆 변: up → a, b → down
            lean = [[abs(m[i][j][0] - m[i][k][0]) for m in cs] for j, k in ((up, a), (b, down))]
            if not any(max(v) <= 1 and SAME < min(w) and max(w) <= NEAR for v, w in (lean, lean[::-1])):
                continue
            new = new or [[list(c_) for c_ in m] for m in cs]
            slant, plumb = ((up, a), (b, down)) if max(lean[1]) <= 1 else ((b, down), (up, a))
            for k in three:
                m = new[k][i]
                way = 1 if m[slant[0]][0] > m[plumb[0]][0] else -1
                x = max((m[j][0] for j in slant), key=lambda v: v * way)      # noqa: B023 이 자리에서만 부른다
                for j, u in [(j, x) for j in slant] + [(j, x - way * bar[k]) for j in plumb]:
                    m[j] = u, *m[j][1:]
        if new:
            redraw(g, new, adv)

    # 한 줄의 점
    for g in kr.getGlyphOrder():
        ps = seats(g) if glyf[g].isComposite() and g not in out and len(glyf[g].components) > 1 and len({q.glyphName for q in glyf[g].components}) == 1 else ()
        xs = [[t[k][4] for _, t in ps] for k in three]
        if ps and max(xs[1]) - min(xs[1]) <= SAME < max(max(v) - min(v) for v in xs) and all(t[1][:4] == ONE for _, t in ps):
            out[g] = [(p, [(statistics.median(xs[k]), t[k][5]) for k in three]) for p, t in ps], drawn(g)[1], {}
    return out


class Plan:
    """더할 글자의 계획.
    items: 엔진으로 둥글릴 낱그림 [(우리 이름, "kr" | "la" | "lk", Pretendard 글리프, [코드 포인트], "wide" | "latin")]: 둘째 값은 원본 자료의 이름(build_allo.SOURCES)
    comps: 부품으로 짤 글리프 {우리 이름: (Pretendard 글리프, [코드 포인트], 묶음, [부품의 우리 이름], 돌린 것)}: 부품이 앞에 오는 순서.
           돌린 것은 Allo의 그림 하나를 그대로 · 뒤집어 · 돌려 쓰는 글자면 (바탕 Pretendard 글리프, 변형), 여러 부품을 원본대로 모은 것이면 None
    equal: 새로 그리지 않고 글자표에서 Allo의 글리프로 잇는 글자 {코드 포인트: Allo 글리프}: chars에는 없다
    frac: Allo의 분수를 본떠 짜는 글자 {우리 이름: 본뜬 Allo 글리프}(⅚ ← ⅝)
    raised: 높이만 Allo의 짝에 맞춘 기호의 Pretendard 글리프(긴 화살표: shape_fits가 채운다)
    part: {(Pretendard 글리프, 묶음, 원본의 그림을 지키는가): 우리 이름}: 부품의 이름을 푼 것"""

    def __init__(self, kr, allo, have, twins=None, size=None):
        """kr: Pretendard 가변 글꼴, allo: Allo 가변 글꼴, have: 이미 넣기로 한 글자 {코드 포인트: 우리 글리프}(한글 · 괄호 · 한자).
        twins: 코드가 없는 다른 모양의 짝을 배우는 함수(kr, allo, {아는 짝}) → {Pretendard 글리프: Allo 글리프} (extra_layout.twins).
        size: 한글과 나란히 서는 글자의 크기 비율(칸을 넘는 전각 글자를 찾는다)."""
        self.kr, self.kg, self.kcm, self.acm = kr, kr["glyf"], kr.getBestCmap(), allo.getBestCmap()
        self.rev, self._forms = {}, None
        for c, g in self.kcm.items():
            self.rev.setdefault(g, c)
        self.marks = self._learn_marks(allo)
        if twins:
            self.marks.update(twins(kr, allo, {**{g: self.acm[c] for g, c in self.rev.items() if c in self.acm and self.shared(g)}, **self.marks}))
        self.lent = self._learn_lent(allo)
        self.olds = frozenset(allo.getGlyphOrder())
        self.taken = {*self.olds, *have.values()}
        self.same_wide = {self.kcm[c]: n for c, n in have.items() if c in self.kcm and U.category(chr(c)) in ("Ps", "Pe")}     # 한글과 같은 크기로 이미 넣는 괄호: 부품으로 그대로 쓴다
        self.chars = {c: g for c, g in self.kcm.items() if c not in self.acm and c not in have and not private(c)}
        self.items, self.comps, self.part, self.wish, self.stands, self.role = [], {}, {}, {}, {}, {}      # role: {코드가 없는 원본 글리프: 그것이 대신하는 글자}
        self.kin, self.raised, self.frac = set(), set(), {}         # kin: 곧은 획의 길이만 다른 Allo의 그림을 돌려 쓰는 것(우리 이름)
        self.pair = {}                                              # {상자를 Allo의 짝에 맞춘 도형(원본 글리프): 그 짝(Allo 글리프)}(shape_fits)
        self.sets = [kr.getGlyphSet(location={"wght": v}, normalized=False) for v in next((a.minValue, a.defaultValue, a.maxValue) for a in kr["fvar"].axes if a.axisTag == "wght")]
        self._pts, self._in_allo = {}, None
        self.apart = self._apart(allo["glyf"])
        self.same = self._same_picture()
        self.own = self._own_picture()
        self.carved = self._carved(allo)
        self.equal = {c: self.acm[d] for c, g in self.chars.items() for d in [one_for(c, compat=False)] if d in self.acm and d in self.kcm
                      and (self.points(g), self.widths(g)) == (self.points(self.kcm[d]), self.widths(self.kcm[d]))}      # 유니코드도 원본도 Allo에 있는 글자와 같다고 한 것(U+212A = K, U+2000 = U+2002)
        self.chars = {c: g for c, g in self.chars.items() if c not in self.equal}
        self.models = self._fractions(allo)
        self.spill = self._spilling(allo, size) if size else set()
        by = defaultdict(list)
        for c, g in sorted(self.chars.items()):
            by[g, "wide" if wide(c) else "latin"].append(c)
        self.cps = dict(by)
        for g, grp in by:
            self._add(g, grp)

    def settle(self):
        """다 더한 뒤 낱그림의 차례를 정한다: 한글 크기, 라틴 크기, 코드 순. 코드가 없는 다른 모양은 뒤에 이름 순으로."""
        self.items.sort(key=lambda it: (it[4] != "wide", it[3] or [0x10FFFF], it[0]))
        return self

    def _learn_marks(self, allo):
        """두 글꼴에 다 있는 합성 글자(é …)를 맞대어 Pretendard의 표식 글리프가 Allo에서 무엇인지 배운다: {'acute': 'acutecomb', …}."""
        ag, votes = allo["glyf"], defaultdict(Counter)
        for c in set(self.kcm) & set(self.acm):
            x, y = self.kg[self.kcm[c]], ag[self.acm[c]]
            if x.isComposite() and y.isComposite() and len(x.components) == len(y.components) > 1:
                for p, q in list(zip(x.components, y.components))[1:]:
                    votes[p.glyphName][q.glyphName] += 1
        return {p: v.most_common(1)[0][0] for p, v in votes.items() if v.most_common(1)[0][1] * 2 > sum(v.values())}

    def _apart(self, ag):
        """두 글꼴이 달리 본 글자의 원본 글리프: Allo는 다른 글자 하나의 그림을 옮기지 않고 그대로 적었는데(ɑ = 한 층짜리 a) 원본에서는 두 그림이 다른 것. ag: Allo의 glyf."""
        known = {}                                   # {Allo의 글리프: 같은 구실을 하는 원본의 글리프}
        for g in self.rev:
            known.setdefault(self.in_allo(g), g)
        out = set()
        for g in self.rev:
            a = self.in_allo(g)
            q = ag[a].components if a and ag[a].isComposite() else ()
            if len(q) == 1 and (q[0].x, q[0].y) == (0, 0) and not hasattr(q[0], "transform") and q[0].glyphName in known and self.points(known[q[0].glyphName]) != self.points(g):
                out.add(g)
        return out

    def _same_picture(self):
        """원본이 Allo에도 있는 글자를 다른 글리프 하나로, 손대지 않고 적은 것 {그 글리프: 그 글자의 글리프}: ʒ를 적은 ӡ의 그림. Allo에 있는 글리프와 두 글꼴이 달리 본 글자(apart)는 뺀다."""
        out = {}
        for c, g in sorted(self.kcm.items()):
            q = self.kg[g]
            if c in self.acm and not private(c) and g not in self.apart and q.isComposite() and len(q.components) == 1:
                p = q.components[0]
                if (p.x, p.y) == (0, 0) and not hasattr(p, "transform") and not self.in_allo(p.glyphName) and self.widths(g) == self.widths(p.glyphName):
                    out.setdefault(p.glyphName, g)
        return out

    def _own_picture(self):
        """원본이 다른 문자의 그림 하나를 그대로 빌려 적었는데 제 그림으로 그려야 하는 소문자 {그 글리프: 빌린 글리프}: ү ← γ, ƞ ← η. 라틴 · 키릴 문자의 다리는 Allo의 p · р의 길이를 따르고
        본이 없는 그리스 문자는 원본의 길이 그대로라(reach_fits), 한 그림을 함께 쓰면 р · у와 나란히 선 ү만 길다. 다리가 없는 글자(ɛ ← ε)는 달라질 것이 없어 함께 쓴다."""
        script, out = lambda c: U.name(chr(c), "?").split()[0], {}
        leg = [min(y for _, y in P) for P in self.points(self.kcm[ord("p")])]
        for c, g in sorted(self.kcm.items()):
            q = self.kg[g]
            if c in self.acm or U.category(chr(c)) != "Ll" or script(c) not in ("LATIN", "CYRILLIC") or not q.isComposite() or len(q.components) != 1:
                continue
            p = q.components[0]
            if (p.x, p.y) == (0, 0) and not hasattr(p, "transform") and p.glyphName in self.rev and script(self.rev[p.glyphName]) == "GREEK" \
                    and all(abs(min(y for _, y in P) - v) <= SAME for P, v in zip(self.points(g), leg)):
                out[g] = p.glyphName
        return out

    def _carved(self, allo):
        """원본에서 다른 글자의 윤곽 몇 개만 남긴 글자 {그 글리프: (그 다른 글자의 Allo 글리프, [남길 윤곽의 번호 …])}: ˑ는 ː의 위쪽 세모다: 윤곽의 자리도 폭도 똑같다.
        Allo의 그 글자도 윤곽이 원본과 하나씩 짝지어질 때만이다(원본의 Λ는 A에서 가로줄을 뺀 것이지만, Allo의 A는 바깥 테두리와 속공간이라 덜어 낼 수 없다)."""
        letter, theirs, whole, out = lambda c: U.category(chr(c))[0] == "L", allo.getGlyphSet(), defaultdict(list), {}
        draw = lambda gs, g: [tuple(c) for c in Gauge.contours(gs, g)[0]]

        def places(cs):
            """윤곽마다 (바깥 테두리인가, 글자의 상자 안에서의 자리)."""
            x0, y0, x1, y1 = Gauge.box(cs)
            turns = [_turning(_flatten(list(c))) for c in cs]
            return [(t * max(turns, key=abs) > 0, [(a - x0) / (x1 - x0), (b - y0) / (y1 - y0), (c - x0) / (x1 - x0), (d - y0) / (y1 - y0)]) for t, (a, b, c, d) in zip(turns, (Gauge.box([c]) for c in cs))]

        for c, g in sorted(self.kcm.items()):
            if c in self.acm and letter(c) and self.kg[g].numberOfContours > 1:
                for i, q in enumerate(draw(self.sets[1], g)):
                    whole[q].append((g, i))
        for c, g in sorted(self.kcm.items()):
            mine = draw(self.sets[1], g) if c not in self.acm and letter(c) and self.kg[g].numberOfContours > 0 else []
            hits = [dict(whole.get(q, ())) for q in mine]
            for h in sorted(set.intersection(*map(set, hits))) if hits else ():
                order, a = [d[h] for d in hits], self.in_allo(h)
                if not a or allo["glyf"][a].numberOfContours != self.kg[h].numberOfContours or self.widths(g) != self.widths(h) or any(draw(gs, g) != [draw(gs, h)[i] for i in order] for gs in self.sets):
                    continue
                A, B = places(draw(self.sets[1], h)), places(draw(theirs, a))
                pairs = [[j for j, (o, q) in enumerate(B) if o == out_ and max(abs(u - v) for u, v in zip(p, q)) <= 0.15] for out_, p in A]
                if sorted(j for js in pairs for j in js) == list(range(len(B))):
                    out[g] = a, sorted(pairs[i][0] for i in order)
        return out

    def _learn_lent(self, allo):
        """Allo가 합성 글자에만 그려 넣고 결합 기호로는 싣지 않은 기호 {글자: Allo 글리프}. 합성 글자를 유니코드가 푸는 대로(ő = o + U+030B) 맞대어 배운다."""
        ag, votes = allo["glyf"], defaultdict(Counter)
        for c, g in self.acm.items():
            to = U.decomposition(chr(c)).split()
            if len(to) == 2 and to[0][0] != "<" and ag[g].isComposite() and len(ag[g].components) == 2:
                votes[int(to[1], 16)][ag[g].components[1].glyphName] += 1
        return {c: v.most_common(1)[0][0] for c, v in votes.items() if c not in self.acm and v.most_common(1)[0][1] * 2 > sum(v.values())}

    def in_allo(self, g):
        """Pretendard의 글리프 g와 같은 구실을 하는 Allo의 글리프(없으면 None)."""
        return self.marks.get(g) or (self.acm.get(self.rev.get(g)) if self.shared(g) else None)

    def shared(self, g):
        """글리프 g의 코드가 두 글꼴에서 같은 뜻인가. 사설 영역의 코드는 기능이 내는 다른 모양(받침 있는 I · 표의 숫자)일 때만 그렇다:
        글자의 부품으로만 쓰는 그림에 붙은 것은 아니다(U+E10F는 원본에서 Ҕ의 갈고리이고, Allo에서는 어디에도 쓰지 않는 둥근 배다)."""
        if self._forms is None:
            self._forms = set()
            for lk in self.kr["GSUB"].table.LookupList.Lookup:
                for st in (getattr(x, "ExtSubTable", x) for x in lk.SubTable):
                    for v in getattr(st, "mapping", {}).values():
                        self._forms.update([v] if isinstance(v, str) else v)
                    for v in getattr(st, "ligatures", {}).values():
                        self._forms.update(x.LigGlyph for x in v)
                    for v in getattr(st, "alternates", {}).values():
                        self._forms.update(v)
        c = self.rev.get(g)
        return c is not None and (not private(c) or g in self._forms)

    def means(self, g):
        """원본의 글리프 g가 적는 글자(코드 포인트). 사설 영역의 코드가 붙은 다른 모양(받침 있는 I)은 그것이 대신하는 글자이고, 아무 글자도 아니면 빈칸이다."""
        c = self.rev.get(g)
        return c if c is not None and not private(c) else min(self.role.get(g) or (0x20 if c is None else c,))

    def alias(self, o):
        """우리 글리프 o가 Allo의 글리프 하나를 옮기지도 돌리지도 않고 그대로 적은 것(Γ = 키릴 Г, Ο = O)이면 그 글리프, 아니면 None. 부품으로는 Allo의 것을 바로 쓴다 →
        Ғ · Ϋ의 기호가 Allo가 Г · Y에 둔 붙임점을 따르고, 커닝도 그 글자에서 물려받을 수 있다."""
        v = self.comps.get(o)
        if not v or v[2] != "latin" or len(v[3]) != 1 or v[3][0] not in self.olds or o in self.kin:
            return None
        c = self.kg[v[0]].components[0] if not v[4] else None
        still = tuple(v[4][1]) == ONE if v[4] else (c.x, c.y) == (0, 0) and not hasattr(c, "transform")
        return v[3][0] if still and self.widths(v[0]) == self.widths(v[4][0] if v[4] else c.glyphName) else None

    def points(self, g):
        """원본의 세 마스터에서 글리프 g의 점(부품은 푼다)."""
        if g not in self._pts:
            self._pts[g] = []
            for gs in self.sets:
                pen = DecomposingRecordingPointPen(gs)
                gs[g].drawPoints(pen)
                self._pts[g].append([a[0] for op, a, _ in pen.value if op == "addPoint"])
        return self._pts[g]

    def widths(self, g):
        """원본의 세 마스터에서 글리프 g의 폭. 그린 뒤에야 그 굵기의 폭이 나온다(HVAR 표가 없는 글꼴)."""
        out = []
        for gs in self.sets:
            q = gs[g]
            q.draw(BoundsPen(gs))
            out.append(q.width)
        return out

    def _fractions(self, allo):
        """Allo에 없는 분수 글자를 Allo의 분수처럼 짜는 법 {코드 포인트: (본뜰 Allo 글리프, [부품 …])}: 분자가 같은 분수에서 분모만 그 숫자의 첨자 글리프로 바꾼다. 분모가 없는 ⅟은 ½의 분자와 빗금이다."""
        ag, cut = allo["glyf"], lambda c: U.decomposition(chr(c)).split()
        small = {d[1]: g for c, g in self.acm.items() for d in [cut(c)] if len(d) == 2 and d[0] == "<super>"}
        known = {}
        for c, g in sorted(self.acm.items()):
            d = cut(c)
            if len(d) == 4 and d[0] == "<fraction>" and ag[g].isComposite() and len(ag[g].components) == 3 and ag[g].components[2].glyphName == small.get(d[3]):
                known.setdefault(d[1], g)
        out = {}
        for c in self.chars:
            d = cut(c)
            if d[:1] == ["<fraction>"] and d[1] in known and len(d) in (3, 4) and all(n in small for n in d[3:]):
                out[c] = known[d[1]], [q.glyphName for q in ag[known[d[1]]].components[:2]] + [small[n] for n in d[3:]]
        return out

    def _spilling(self, allo, size):
        """부품 하나로 된 전각 글자 가운데, 원본의 그림은 제 칸 안에 드는데 Allo의 그림(라틴 크기)은 칸보다 넓은 것의 원본 글리프."""
        axes, sets, out = {a.axisTag: a for a in allo["fvar"].axes}, None, set()
        for c, g in self.chars.items():
            a = self.in_allo(self.kg[g].components[0].glyphName) if U.east_asian_width(chr(c)) == "F" and self.kg[g].isComposite() and len(self.kg[g].components) == 1 else None
            if not a:
                continue
            fits = all(max(x for x, _ in P) - min(x for x, _ in P) < w - SAME for P, w in zip(self.points(g), self.widths(g)))
            sets = sets or [allo.getGlyphSet(location={"wght": axes["wght"].maxValue, "opsz": o, "ROND": r}, normalized=False) for o in OPSZ for r in (0, axes["ROND"].defaultValue, 100)]      # 가장 굵을 때 가장 넓다
            for gs in sets if fits else ():
                bp = BoundsPen(gs)
                gs[a].draw(bp)
                if bp.bounds[2] - bp.bounds[0] > min(self.widths(g)) * size + SPILL:
                    out.add(g)
                    break
        return out

    def turn_of(self, g, cps):
        """원본에서 g가 'Allo에도 있는 그림'을 그대로 옮기거나 뒤집거나 돌린 것과 똑같으면 (그 그림, 변형), 아니면 None.
        기호(범주 S)가 코드만 다르고 그림이 같은 것(▢ = □)은 치지 않는다: Allo의 □는 모서리가 각져 '모서리가 둥근 네모'가 아니게 된다.
        소문자의 그림을 소문자가 아닌 것(위가 평평한 숫자 3 = ʒ를 올린 것)에, 또는 거꾸로도 쓰지 않는다: 소문자의 높이만 시각 크기를 따른다."""
        def shift(P):
            x0, y0 = min(x for x, _ in P), min(y for _, y in P)
            return [(x - x0, y - y0) for x, y in P]

        def same(A, B):
            left = list(B)
            for x, y in A:
                k = next((i for i, (u, v) in enumerate(left) if abs(x - u) <= SAME and abs(y - v) <= SAME), None)
                if k is None:
                    return False
                left.pop(k)
            return True

        mine = self.points(g)
        if not mine[0]:
            return None
        if self._in_allo is None:
            self._in_allo = [h for h in dict.fromkeys(list(self.rev) + list(self.marks)) if self.in_allo(h) and h not in self.apart and not private(self.rev.get(h, 0x20)) and self.points(h)[0]]
        M = [shift(P) for P in mine]
        for h in self._in_allo:
            theirs = self.points(h)
            if h == g or len(theirs[0]) != len(mine[0]) or not self._level(g, cps, h):
                continue
            for t in TURNS:
                if all(same(shift([(t[0] * x + t[2] * y, t[1] * x + t[3] * y) for x, y in P]), Q) for P, Q in zip(theirs, M)):
                    if t == ONE and cps and all(U.category(chr(c))[0] == "S" and U.category(chr(c)) != "Sk" for c in cps):
                        return None
                    return h, t
        return None

    def _level(self, g, cps, h):
        """글자 cps(없으면 g가 대신하는 글자)와 글리프 h의 글자가 둘 다 소문자이거나 둘 다 아닌가. 어느 쪽이든 글자를 모르면 참이다."""
        use, small = cps or self.role.get(g, ()), lambda cs: any(U.category(chr(c)) == "Ll" for c in cs)
        return not use or h not in self.rev or small(use) == small([self.rev[h]])

    def _built(self, g):
        """기본 굵기에서 윤곽마다 (곧은 획이면 두께 · 길이, 아니면 가운데에서 잰 꼭짓점, 그림의 상자에서 가운데의 자리 −1 … 1). 곡선이 있거나 윤곽이 하나면 None."""
        pen, cs = DecomposingRecordingPointPen(self.sets[1]), []
        self.sets[1][g].drawPoints(pen)
        for op, a, _ in pen.value:
            if op == "beginPath":
                cs.append([])
            elif op == "addPoint":
                if a[1] is None:
                    return None
                cs[-1].append(a[0])
        if len(cs) < 2:
            return None
        x0, y0, x1, y1 = Gauge.box(cs)
        out = []
        for c in cs:
            a, b, u, v = Gauge.box([c])
            mx, my, w, h = (a + u) / 2, (b + v) / 2, u - a, v - b
            bar = len(c) == 4 and all(min(abs(x - a), abs(x - u)) <= SAME and min(abs(y - b), abs(y - v)) <= SAME for x, y in c)
            out.append(((w, h) if bar else None, None if bar else [(x - mx, y - my) for x, y in c],
                        ((2 * mx - x0 - x1) / max(1, x1 - x0), (2 * my - y0 - y1) / max(1, y1 - y0))))
        return out

    def kin_of(self, g):
        """원본에서 g가 'Allo에도 있는 그림'을 뒤집거나 돌린 것과 곧은 획의 길이만 다르면 (그 그림, 변형), 아니면 None.
        윤곽이 하나씩 짝이 맞고(두께가 같은 획끼리, 똑같은 세모끼리) 그림 안에서 놓인 쪽이 모두 같아야 한다."""
        mine = self._built(g)
        if not mine or len({bar is None for bar, _, _ in mine}) < 2:      # 곧은 획만으로 된 것(⊢)은 길이가 곧 뜻이고, 곧은 획이 없는 것(˂)은 달라질 길이가 없다
            return None

        def turned(t, v):
            return t[0] * v[0] + t[2] * v[1], t[1] * v[0] + t[3] * v[1]

        def fits(p, q, t):
            (bar, pts, at), (bar2, pts2, at2) = p, q
            if (bar is None) != (bar2 is None) or any((a > OFF) - (a < -OFF) != (b > OFF) - (b < -OFF) for a, b in zip(at, turned(t, at2))):
                return False
            if bar:
                w, h = map(abs, turned(t, bar2))
                return (w < h) == (bar[0] < bar[1]) and abs(min(w, h) - min(bar)) <= SAME and max(max(w, h) / max(bar), max(bar) / max(w, h)) <= STRETCH
            return len(pts) == len(pts2) and all(any(math.dist(a, turned(t, b)) <= SAME for b in pts2) for a in pts)

        for h in self._in_allo or ():
            theirs = self._built(h) if h != g and len(self.points(h)[0]) == len(self.points(g)[0]) else None
            for t in TURNS if theirs and len(theirs) == len(mine) else ():
                left = list(theirs)
                for p in mine:
                    q = next((q for q in left if fits(p, q, t)), None)
                    if q is None:
                        break
                    left.remove(q)
                else:
                    return h, t
        return None

    def _name(self, g, grp):
        cps = self.cps.get((g, grp))
        c = cps[0] if cps else None
        base = glyph_name(c) if c is not None else self.wish.get((g, grp)) or f"{g}.{grp}"
        name = base
        while name in self.taken:
            name += ".kr"
        self.taken.add(name)
        return name

    def want(self, g, name, cps=(), grp="latin"):
        """코드 포인트가 없는 원본의 글리프 g(OpenType 기능이 내는 다른 모양)를 계획에 더하고 우리 이름을 낸다.
        name: 쓸 이름('a.cv11'처럼 바탕 글자 이름 + 점 + 꼬리표: PDF에서 글자를 되찾을 수 있다), cps: 그 모양이 대신하는 글자(시각 크기를 따를지 정한다)."""
        old = self.part.get((g, grp, False))
        if old is None:
            self.wish[g, grp], self.role[g] = name, tuple(cps)
        elif old == f"{g}.{grp}":           # 다른 글자의 부품으로 먼저 들어온 것: 이름을 바꾼다
            self._rename(old, name)
        ours = self._add(g, grp)
        self.stands.setdefault(ours, set()).update(cps)
        return ours

    def _rename(self, old, new):
        while new in self.taken:
            new += ".kr"
        self.taken = self.taken - {old} | {new}
        turn = lambda n: new if n == old else n
        self.items = [(turn(it[0]), *it[1:]) for it in self.items]
        self.comps = {turn(n): (*v[:3], [turn(o) for o in v[3]], *v[4:]) for n, v in self.comps.items()}
        self.part = {k: turn(n) for k, n in self.part.items()}
        self.stands = {turn(n): v for n, v in self.stands.items()}
        self.kin = {turn(n) for n in self.kin}

    def _add(self, g, grp, keep=False):
        """글리프 g(와 그 부품)를 계획에 넣고 우리 이름을 낸다. keep이면 Allo에 같은 구실의 글리프가 있어도 원본의 그림을 쓴다."""
        key = (g, grp, keep)
        if key in self.part:
            return self.part[key]
        own = (g, grp) in self.cps and not keep      # 이 글리프를 그대로 쓰는 새 글자가 있는가
        if not own and not keep and (self.in_allo(g) or grp == "wide" and g in self.same_wide):
            self.part[key] = self.in_allo(g) or self.same_wide[g]
            return self.part[key]
        q, cps = self.kg[g], self.cps.get((g, grp), []) if own else []
        if q.isComposite() and g not in self.own and (cps or g in self.role):      # 바탕이 되는 부품은 그 글자의 구실을 물려받는다(표의 숫자 폭인 3 ← 3)
            self.role.setdefault(q.components[0].glyphName, tuple(cps or self.role[g]))
        model = next((self.models[c] for c in cps if c in self.models), None)
        if model:                                    # ⅚: Allo의 ⅝에서 분모만 바꾼다
            name = self.part[key] = self._name(g, grp)
            self.frac[name], parts = model
            self.comps[name] = (g, cps, grp, parts, None)
            return name
        # 코드만 다르고 그림은 Allo에 있는 글자(µ와 μ), Allo의 그림을 뒤집거나 돌린 글자: 새로 그리지 않고 그 글리프를 부품 하나로 쓴다
        # Allo가 합성 글자에만 그려 넣은 결합 기호(˝ · ș의 쉼표): 나누어 적은 글자(o + ˝)가 합성 글자(ő)와 같은 모양이 된다
        lent = next((h for c in cps if c in self.lent for h, a in self.marks.items() if a == self.lent[c]), None)
        pic = self.same.get(g) if g in self.same and self._level(g, cps, self.same[g]) else None
        turn = None if keep else (lent or pic or g, ONE) if lent or pic or self.in_allo(g) else None if q.isComposite() else self.turn_of(g, cps)
        kin = None if keep or turn or q.isComposite() else self.kin_of(g)
        turn = turn or kin
        around = is_mark(cps) and all(U.category(chr(c)) == "Me" for c in cps)     # 글자를 둘러싸는 표식(⃝): Allo의 ○는 작아서 글자가 들어가지 않는다 → 원본의 그림
        around = around or bool(own) and g in self.spill                           # 칸을 넘는 전각 글자(￦ · ＠)도 원본의 그림

        def part(p):
            """부품 p의 우리 글리프. 글자에 얹은 부호(ӂ의 ˘)는 띄어 쓰는 부호의 글리프가 아니라 Allo의 표식을 바로 쓴다 → 높이가 ă와, 결합 기호로 나누어 적은 것과 같다.
            같은 문자의 글자가 제 그림으로 그리는 것(ұ의 γ = ү)은 그 글자의 그림이다."""
            use = cps or self.role.get(g, ())
            p = next((h for h, x in self.own.items() if x == p and use and U.name(chr(use[0]), "?").split()[0] == U.name(chr(self.rev[h]), "?").split()[0]), p)
            if p in self.marks and not (around or keep):
                return self.marks[p]
            o = self._add(p, grp, around or keep)
            return self.alias(o) or o

        parts = [self.in_allo(turn[0])] if turn else [part(x.glyphName) for x in q.components] if q.isComposite() and g not in self.own else None
        name = self.part[key] = self._name(g, grp)
        if kin:
            self.kin.add(name)
        if own and g in self.spill:                  # 코드가 없는 부품이 무슨 글자인지(＠는 문장 부호라 전체가 한 획이다)
            o = parts[0]
            while o in self.comps:
                o = self.comps[o][3][0]
            self.stands.setdefault(o, set()).update(cps)
        if parts:
            self.comps[name] = (g, cps, grp, parts, turn)
        else:
            self.items.append((name, "kr" if grp == "wide" else "lk" if keep or around else "la", g, cps, grp))
        return name

    def letters(self, twin=None, skip=()):
        """시각 크기를 따라야 하는 낱그림 [(우리 이름, 소문자인가, 따라갈 Allo 글리프 | None, None)]: 라틴 크기의 글자(유니코드 일반 범주 L)가 쓰는 그림.
        기호와 함께 쓰는 그림(Δ = ∆ · ͺ)도 글자다. twin: {다른 모양: 바탕이 되는 Allo 글리프}: 글자 · 숫자의 다른 모양은 그 바탕 글자를 따라간다. skip: 따로 다루는 원본 글리프(작은 글자)."""
        use = defaultdict(set)
        for name, _, _, cps, grp in self.items:
            use[name].update(cps, self.stands.get(name, ()))
        for name, (_, cps, _, ours, _) in reversed(self.comps.items()):   # 뒤의 것이 앞의 것을 부품으로 쓴다
            use[name].update(cps, self.stands.get(name, ()))
            for o in ours[:1]:                                            # 바탕만. 얹는 부품은 자리를 정할 때 바탕을 따라간다
                use[o].update(use[name])
        out = []
        for name, _, g, _, grp in self.items:
            cats, base = {U.category(chr(c)) for c in use[name]}, (twin or {}).get(name)
            if grp == "latin" and g not in skip and (base and cats or cats & {"Lu", "Ll", "Lt", "Lo"}):
                out.append((name, "Ll" in cats, base, None))
        return out


def weights_of(wmap, pick):
    """굵기 대응표(WeightMap)에서 WEIGHTS 네 곳의 원본 굵기. 표에 없는 굵기는 이웃 둘을 잇는다."""
    out, ws = {}, sorted(wmap)
    for w in WEIGHTS:
        lo, hi = max(x for x in ws if x <= w), min(x for x in ws if x >= w)
        a, b = pick(wmap[lo]), pick(wmap[hi])
        out[w] = a if lo == hi else a + (b - a) * (w - lo) / (hi - lo)
    return out


# ── Allo의 도형과 짝이 되는 새 도형의 크기 ──
def around_letter(c):
    """글자나 숫자를 둘러싼 도형인가(Ⓐ · 🄰 · ① · ❶: 유니코드 호환 분해의 <circle> · <square>, 이름의 NEGATIVE)."""
    return U.decomposition(chr(c)).startswith(("<circle>", "<square>")) or white([c])


class Gauge:
    """새 그림의 크기를 Allo의 짝에 맞출 때 두 글꼴의 윤곽을 재는 도구. 원본은 원본 단위, Allo는 글꼴 단위(시각 크기는 기본, 둥근 정도 0)다."""

    def __init__(self, plan, allo):
        self.sets, self.allo = plan.sets, allo
        self.lo, self.md, self.hi = next((a.minValue, a.defaultValue, a.maxValue) for a in plan.kr["fvar"].axes if a.axisTag == "wght")
        self.home = {a.axisTag: a.defaultValue for a in allo["fvar"].axes}
        self.masters, self.asets, self.acs = {}, {}, {}

    @staticmethod
    def contours(gs, g):
        """글리프의 (윤곽, 폭). 폭은 그린 뒤에 같은 글리프에서 읽는다: HVAR 표가 없는 원본은 그리기 전의 폭이 기본 굵기의 것이다."""
        q, out, pen = gs[g], [], DecomposingRecordingPointPen(gs)
        q.drawPoints(pen)
        for op, a, k in pen.value:
            if op == "beginPath":
                out.append([])
            elif op == "addPoint":
                out[-1].append((*a[0], a[1] is not None))
        return out, q.width

    def _ends(self, g, p):
        """원본 굵기 p를 끼는 두 마스터와 그 사이 비율."""
        if g not in self.masters:
            self.masters[g] = [self.contours(gs, g) for gs in self.sets]
        A, M, C = self.masters[g]
        return (A, M, (p - self.lo) / (self.md - self.lo)) if p <= self.md else (M, C, (p - self.md) / (self.hi - self.md))

    def at(self, g, p):
        """원본 굵기 p의 윤곽(세 마스터의 직선 보간)."""
        (X, _), (Y, _), t = self._ends(g, p)
        return [[(x + (u - x) * t, y + (v - y) * t, on) for (x, y, on), (u, v, _) in zip(a, c)] for a, c in zip(X, Y)]

    def adv(self, g, p):
        """원본 굵기 p의 폭."""
        (_, a), (_, c), t = self._ends(g, p)
        return a + (c - a) * t

    def mine(self, name, w):
        """굵기 w에서 Allo의 글리프 (윤곽, 폭)."""
        if w not in self.asets:
            self.asets[w] = self.allo.getGlyphSet(location={**self.home, "wght": w, "ROND": 0}, normalized=False)
        if (name, w) not in self.acs:
            self.acs[name, w] = self.contours(self.asets[w], name)
        return self.acs[name, w]

    @staticmethod
    def box(cs):
        xs, ys = [q[0] for c in cs for q in c], [q[1] for c in cs for q in c]
        return min(xs), min(ys), max(xs), max(ys)

    @staticmethod
    def bounds(cs):
        """그림의 상자: 곡선 밖의 조절점은 세지 않는다(♡는 조절점이 그림보다 멀리 있어 box로는 폭이 2% 크다)."""
        from shapecheck import SC, union_of

        ps = union_of(cs)
        xs, ys = [q[0] for p in ps for q in p], [q[1] for p in ps for q in p]
        return min(xs) / SC, min(ys) / SC, max(xs) / SC, max(ys) / SC

    @staticmethod
    def thick(cs):
        """획의 두께: 두께가 고른 획이라면 2 × 넓이 ÷ 둘레 합이 그 두께다."""
        from shapecheck import _area, union_of

        ps = union_of(cs)
        return 2 * abs(sum(_area([q]) for q in ps)) / sum(math.dist(a, b) for q in ps for a, b in zip(q, q[1:] + q[:1]))


def shape_fits(plan, gauge, lmap, weights):
    """원본에서 바깥 상자가 Allo에도 있는 도형과 똑같거나(▢ = □ · △ = ▲) 유니코드 이름이 흑백 짝인(☆ · ★) 새 도형의 자리
    {Pretendard 글리프: {굵기: (원본 굵기, 가로 비율, 세로 비율, 가로 옮김, 세로 옮김, 폭)}}: 원본 단위(라틴 크기 비율을 곱하기 전).
    상자 · 폭은 Allo의 짝과 똑같고(△와 ▲를 나란히 두어도 가로세로가 어긋나지 않는다), 테두리만 그린 도형의 두께는 Allo의 □(짝도 테두리만 그린 것이면 그 짝)와 같아지는 원본 굵기를 쓴다.
    가로로만 늘인 기호(⟵ · ⟹: 원본에서 점들의 높이가 세 마스터 모두 ← · ⇒와 같다)는 높이만 Allo의 짝에 맞춘다(plan.raised): Allo는 화살표를 원본보다 높이 그린다."""
    S, lo, md, hi = lmap.scale, gauge.lo, gauge.md, gauge.hi
    at, box, thick = gauge.at, gauge.bounds, gauge.thick
    mine = lambda d, w: gauge.mine(plan.acm[d], w)
    sym = lambda c: U.category(chr(c)) in ("So", "Sm")
    known = [c for c in plan.acm if c in plan.kcm and sym(c) and plan.points(plan.kcm[c])[0]]
    square = ord("□")
    line = {w: thick(at(plan.kcm[square], lmap[w][0])) for w in weights}
    level = lambda g: [sorted(round(y) for _, y in P) for P in plan.points(g)]
    levels_ = {d: level(plan.kcm[d]) for d in known}
    boxes = {d: [box(at(plan.kcm[d], p)) for p in (lo, md, hi)] for d in known}
    fits = {}
    for _, key, g, cps, _ in plan.items:
        if key != "la" or not cps or not all(sym(c) for c in cps) or any(around_letter(c) for c in cps) or not plan.points(g)[0]:
            continue
        b = [box(at(g, p)) for p in (lo, md, hi)]
        pair = next((d for d in known if all(max(abs(x - y) for x, y in zip(u, v)) <= 2 for u, v in zip(b, boxes[d]))), None)
        if pair is None:
            other = {U.name(chr(c), "").replace("WHITE", "BLACK") for c in cps if "WHITE" in U.name(chr(c), "")}
            pair = next((d for d in known if U.name(chr(d), "") in other), None)
        if pair is None:
            pair = next((d for d in known if levels_[d] == level(g)), None)
            if pair is not None:
                mid = lambda cs: (box(cs)[1] + box(cs)[3]) / 2
                rows = {w: (lmap[w][0], 1.0, 1.0, 0, mid(mine(pair, w)[0]) / S - mid(at(g, lmap[w][0])), gauge.adv(g, lmap[w][0])) for w in weights}
                if any(abs(r[4]) > SAME for r in rows.values()):
                    fits[g] = rows
                    plan.raised.add(g)
            continue
        rows, near = {}, True
        for w in weights:
            (ac, adv), p0 = mine(pair, w), lmap[w][0]
            ab, kb = box(ac), box(at(plan.kcm[pair], p0))
            fx, fy = (ab[2] - ab[0]) / ((kb[2] - kb[0]) * S), (ab[3] - ab[1]) / ((kb[3] - kb[1]) * S)
            near = near and 0.9 < fx / fy < 1.11                       # Allo가 비율까지 바꿔 그린 것(⇧)은 짝으로 보지 않는다
            size = math.sqrt((ab[2] - ab[0]) * (ab[3] - ab[1]))

            def ratio(p):
                u = box(at(g, p))
                return size / (math.sqrt((u[2] - u[0]) * (u[3] - u[1])) * S)

            p = p0
            if 0.75 < thick(at(g, p0)) / line[w] < 1.33:               # 테두리만 그린 도형
                want = thick(ac) if 0.75 < thick(at(plan.kcm[pair], p0)) / line[w] < 1.33 else thick(mine(square, w)[0])
                a, c = lo, hi
                for _ in range(24):
                    p = (a + c) / 2
                    if thick(at(g, p)) * ratio(p) * S < want:
                        a = p
                    else:
                        c = p
                p = round(p, 1)
            u = box(at(g, p))
            kx, ky = (ab[2] - ab[0]) / ((u[2] - u[0]) * S), (ab[3] - ab[1]) / ((u[3] - u[1]) * S)
            if abs(kx / ky - 1) < 0.005:                               # 셈의 끝수만큼만 다르다: 그림을 찌그러뜨리지 않는다
                kx = ky = ratio(p)
            rows[w] = (p, kx, ky, (ab[0] + ab[2]) / 2 / S - kx * (u[0] + u[2]) / 2, (ab[1] + ab[3]) / 2 / S - ky * (u[1] + u[3]) / 2, adv / S)
        if near and any(abs(k - 1) > 0.03 for r in rows.values() for k in r[1:3]):
            fits[g], plan.pair[g] = rows, plan.acm[pair]
    return fits


def width_fits(plan, allo, lmap, weights, same):
    """원본에서 바탕 글자와 폭이 같은 다른 모양(3의 위가 평평한 모양)은 우리 글꼴에서도 Allo의 바탕 글자와 폭이 같게 한다. 그림은 폭의 가운데에 둔다.
    same: {우리 이름: Allo 글리프}. 반환은 shape_fits와 같은 꼴."""
    ax, fits, gsets = {a.axisTag: a.defaultValue for a in allo["fvar"].axes}, {}, {}
    for name, key, g, _, _ in plan.items:
        if key != "la" or name not in same:
            continue
        rows = {}
        for w in weights:
            p = lmap[w][0]
            if w not in gsets:
                gsets[w] = plan.kr.getGlyphSet(location={"wght": p}, normalized=False), allo.getGlyphSet(location={**ax, "wght": w}, normalized=False)
            q = gsets[w][0][g]
            q.draw(BoundsPen(gsets[w][0]))          # 그린 뒤에야 그 굵기의 폭이 나온다(HVAR 표가 없는 글꼴)
            adv = gsets[w][1][same[name]].width / lmap.scale
            rows[w] = (p, 1.0, 1.0, (adv - q.width) / 2, 0, adv)
        fits[g] = rows
    return fits


def tail_fits(plan, gauge, lmap, weights):
    """원본이 Allo에도 있는 글자(ц)를 짤 때 붙인 꼬리는, 다른 글자(ң · қ · җ …)에서도 Allo의 그 글자의 꼬리만큼 내려온다: Allo는 ц · щ의 꼬리를 원본보다 짧게 그린다(굵기 400에 320, 원본은 362단위).
    그대로 두면 새 글자의 꼬리만 길다. 위 끝과 가로는 그대로다. 반환은 shape_fits와 같은 꼴.
    ц와 다른 꼴의 곧은 꼬리(Ӊ · Ҋ의 비스듬한 꼬리: p의 다리보다 얕다)도 같은 비율로 짧아진다. 휜 갈고리(Ҕ · Ӻ)는 그렇게 휜 글자(Ҧ · ӈ)가 모두 원본의 깊이라 그대로 둔다."""
    S, fits, box, rate = lmap.scale, {}, gauge.box, {}
    for _, key, g, cps, _ in plan.items:
        if key != "la" or cps:
            continue
        for c, h in sorted(plan.kcm.items()):
            q = plan.kg[h]
            t = next((x for x in q.components[1:] if x.glyphName == g), None) if c in plan.acm and not private(c) and q.isComposite() else None
            if t is None or U.category(chr(c))[0] != "L":
                continue
            rows, less = {}, {}
            for w in weights:
                p = lmap[w][0]
                u, whole, theirs = box(gauge.at(g, p)), box(gauge.at(h, p)), box(gauge.mine(plan.acm[c], w)[0])
                if not whole[1] < -NEAR or abs(u[1] + t.y - whole[1]) > SAME:      # 이 부품이 글자의 가장 낮은 데까지 내려온 꼬리일 때만
                    break
                k = (u[3] + t.y - theirs[1] / S) / (u[3] - u[1])
                rows[w], less[w] = (p, 1.0, k, 0, u[3] * (1 - k), gauge.adv(g, p)), theirs[1] / S / whole[1]
            if len(rows) == len(weights) and any(abs(r[2] - 1) > 0.01 for r in rows.values()):
                fits[g], rate = rows, rate or less
                break
    for _, key, g, cps, _ in plan.items if rate else ():
        cs = gauge.at(g, lmap[400][0]) if key == "la" and not cps and g not in fits else []
        if len(cs) != 1 or len(cs[0]) != 4 or not all(q[2] for q in cs[0]):       # 곧은 조각 하나
            continue
        t = next((x for c, h in sorted(plan.kcm.items()) if U.category(chr(c))[0] == "L" and plan.kg[h].isComposite() for x in plan.kg[h].components[1:] if x.glyphName == g), None)
        rows = {}
        for w in weights if t is not None else ():
            p = lmap[w][0]
            u = box(gauge.at(g, p))
            low = u[1] + t.y
            letter = box(gauge.at(plan.kcm[ord("p")], p))
            if not letter[1] < low < -NEAR or not 0 <= u[3] + t.y < letter[3] / 2:      # 밑줄 언저리에서 내려온 것(글자를 가로지르는 Ⱥ의 빗금은 아니다)
                break
            k = (u[3] + t.y - low * rate[w]) / (u[3] - u[1])
            rows[w] = (p, 1.0, k, 0, u[3] * (1 - k), gauge.adv(g, p))
        if len(rows) == len(weights):
            fits[g] = rows
    return fits


# ── 위아래로 뻗은 획의 끝 ──
SWELL = 40       # 굵기 100에서 900까지 옆 여백이 이만큼(원본 단위) 넘게 넓어지면 원본의 잘못으로 본다
HEAVY = 35       # 기본 굵기보다 굵은 글자에서만 그림이 폭 밖으로 이만큼(원본 단위) 넘게 더 나오면 원본의 잘못으로 본다. 기둥을 가로지르는 줄(Ғ · Ɨ)은 32까지 더 나온다
STEEP = math.radians(12)         # 뻗은 획의 두 변이 이만큼 안에서 나란해야 곧은 획이다


def trunk(cs, adv, top):
    """그림 cs의 몸통과 폭의 양 끝 사이 (왼쪽, 오른쪽): 기준선과 높이 top 사이를 가로로 훑은 줄마다의 여백에서 좁은 쪽 4분의 1째 값. 몇 줄에만 있는 삐친 끝은 들지 않는다."""
    P = [_flatten(c) for c in cs]
    rows = [(s[0][0], adv - s[-1][1]) for k in range(1, 40) for s in [scan(P, top * k / 40 + 0.31)] if s]
    return tuple(sorted(r[i] for r in rows)[(len(rows) - 1) // 4] for i in (0, 1))


def side_faults(sides, trend, both=False, body=None):
    """원본의 옆 여백 {굵기: (왼쪽, 오른쪽)}이 굵기에 따라 어긋난 쪽과 고칠 방법 [왼쪽, 오른쪽](mend). 멀쩡한 쪽은 None.
    - "비율" 굵어질수록 넓어지는 것: 글자의 여백은 굵어질수록 좁아지는데(o 104 → 60), 원본의 ω · Σ · ∑ 들은 거꾸로다(ω 22 → 205). 가는 글자는 옆 글자에 닿을 듯하고 굵은 글자는
      뚝 떨어진다. 커닝으로 메우지도 않았다. 한쪽이 넓어지는 만큼 다른 쪽이 좁아진 것(ȴ: 그림이 폭 안에서 밀렸다)은 두 쪽 다이고, 양 끝의 굵기에서만 더 나온 것(ɫ의 물결줄)도 그렇다.
    - "사이" 기본 굵기만 넓은 것(ϙ · ѥ).
    - "굵은 쪽" 굵은 글자에서만 폭 밖으로 더 나온 것: Ҷ의 꼬리는 기본 굵기에서 15단위, 굵기 900에서 278단위 나온다(꼬리만 달고 폭을 넓히지 않았다). 다음 글자의 꼬리와 부딪친다.
    폭 밖으로 내민 쪽(음수)도 굵어질수록 덜 내민다: 옆 글자의 여백이 좁아지는 만큼이다. 원본의 갈고리들이 그렇고(ƴ −110 → −37 · ɳ −85 → −59 · Ɠ −33 → −1) 여백의 비율(trend)과 거의 같으므로,
    그보다 뚜렷이 넓어진 것(ʛ −23 → 167)만 잘못으로 본다. 다만 몸통의 여백(body {굵기: trunk의 값})이 비율대로면 내민 획이 짧아진 것이므로 그대로 둔다(ɕ의 왼쪽: 끝 −30 → 66, 몸통 82 → 78).
    한쪽이 어긋났으면 다른 쪽도 본다. 기호(both)는 다른 쪽도 여백의 비율(trend)에서 벗어나 있으면 같은 방법으로 고친다. 글자는 비율보다 넓어질 때, 기본 굵기만 움푹할 때, 폭 밖으로 나온 만큼이
    달라질 때만이다: ƴ의 왼쪽처럼 비스듬해서 o보다 빨리 좁아지는 쪽은 y와 같으므로 그대로다."""
    lo, hi, mid = min(sides), max(sides), HOME[0]
    abc = [[sides[w][i] for w in (lo, mid, hi)] for i in (0, 1)]
    grow = [c - a for a, _, c in abc]
    slid = [g - b * (trend[hi] - trend[lo]) for g, (_, b, _) in zip(grow, abc)]      # 여백이 비율대로 변할 때보다 더 넓어진 만큼
    how = [None, None]
    for i, (a, b, c) in enumerate(abc):
        if b > max(a, c, 0) + SWELL and c - a <= SWELL:
            how[i] = "사이"
        elif (grow[i] > SWELL if b > 0 else c - b * trend[hi] > SWELL - b / 4 and not (body and body[hi][i] - body[mid][i] * trend[hi] <= SWELL)) or grow[1 - i] > SWELL and slid[i] < -2 * SWELL or b <= 0 and max(a, c) < b - SWELL / 2:
            how[i] = "비율"
        elif c < min(b, 0) - HEAVY:
            how[i] = "굵은 쪽"
    for i, (a, b, c) in enumerate(abc):
        other = how[1 - i]
        if how[i] or not other or other == "굵은 쪽" and not both:
            continue
        dip = a + (c - a) * (mid - lo) / (hi - lo) - b
        away = max(abs(v - b * trend[w]) for w, v in ((lo, a), (hi, c)))
        if other == "사이":
            how[i] = "사이" if dip > SWELL or both and abs(dip) > SWELL / 2 else None
        elif both and away > SWELL / 2 or slid[i] > SWELL or b < min(a, c) - SWELL / 2 or b <= 0 and abs(slid[i]) > SWELL:
            how[i] = other
    return how


def mend(how, side, trend):
    """한쪽의 여백 {굵기: 값}을 how대로 고친 것. "비율": 기본 굵기의 여백만 맞다고 보고 다른 굵기는 o의 여백이 변하는 비율(trend)을 따른다. "굵은 쪽": 기본 굵기보다 굵은 쪽만 그렇게 한다.
    "사이": 양 끝 굵기의 사이값."""
    lo, hi, mid = min(side), max(side), HOME[0]
    if how == "사이":
        return {w: side[lo] + (side[hi] - side[lo]) * (w - lo) / (hi - lo) for w in side}
    want = {w: side[mid] * trend[w] for w in side}
    return want if how == "비율" else {w: want[w] if w > mid else v for w, v in side.items()} if how else dict(side)


def symmetric(cs):
    """그림이 좌우로 대칭인가."""
    from shapecheck import _and, _area, union_of

    P = union_of(cs)
    m = min(x for p in P for x, _ in p) + max(x for p in P for x, _ in p)
    Q = [[(m - x, y) for x, y in reversed(p)] for p in P]
    return abs(_area(_and(P, Q))) > 0.98 * abs(_area(P))


def side_trend(plan, gauge, lmap, weights):
    """o의 옆 여백이 굵기에 따라 변하는 비율 {굵기: 기본 굵기의 몇 배}."""
    o = plan.kcm[ord("o")]
    left = {w: gauge.bounds(gauge.at(o, lmap[w][0]))[0] for w in weights}
    return {w: v / left[HOME[0]] for w, v in left.items()}


def side_fits(plan, gauge, lmap, weights, small=None):
    """원본의 여백이 굵기에 따라 어긋난 낱그림의 자리와 폭(side_faults). 그림은 그대로다. 반환은 shape_fits와 같은 꼴.
    작은 글자(ˤ · ₔ)는 줄인 자리에서 줄인 만큼 작은 눈금으로 본다. 좌우가 대칭인 기호인데 기본 굵기에서도 폭의 가운데에서 벗어나 있는 것(⁑)은 가운데로 옮긴다.
    제 코드가 없는 그림(΄에 쓰는 것)은 그것 하나로 짠 글자를 본다."""
    out, trend, alone = {}, side_trend(plan, gauge, lmap, weights), defaultdict(set)
    flat = {w: gauge.box(gauge.at(plan.kcm[ord("x")], lmap[w][0]))[3] for w in weights}
    for n, (_, cps, _, ours, _) in plan.comps.items():
        if len(ours) == 1:
            alone[ours[0]].update(cps or plan.stands.get(n, ()))
    for name, key, g, cps, _ in plan.items:
        use, was = cps or plan.stands.get(name) or alone.get(name) or (), lmap.fit.get(g)
        if key != "la" or was and not (small and g in small.kind) or not use or is_mark(cps) or any(U.category(chr(c))[0] == "M" for c in use) or not plan.points(g)[0]:
            continue
        rows = was or {w: (lmap[w][0], 1.0, 1.0, 0.0, 0.0, gauge.adv(g, lmap[w][0])) for w in weights}
        if min(r[5] for r in rows.values()) < TINY:
            continue
        ink = {}
        for w, (p, kx, _, dx, _, _) in rows.items():
            b = gauge.bounds(gauge.at(g, p))
            ink[w] = kx * b[0] + dx, kx * b[2] + dx
        unit, letter = rows[HOME[0]][1], all(U.category(chr(c))[0] in "LN" and U.category(chr(c)) != "Lm" for c in use)
        side = {w: (ink[w][0] / unit, (rows[w][5] - ink[w][1]) / unit) for w in weights}
        put = side
        if not letter and abs(side[HOME[0]][0] - side[HOME[0]][1]) > SWELL and symmetric(gauge.at(g, rows[HOME[0]][0])):
            put = {w: (sum(v) / 2,) * 2 for w, v in side.items()}
        body = {w: trunk(cs, r[5], min(flat[w], gauge.box(cs)[3])) for w, r in rows.items() for cs in [gauge.at(g, r[0])]} if letter and not was and min(side[HOME[0]]) <= 0 else None
        how = side_faults(put, trend, not letter, body)
        new = [mend(h, {w: v[i] for w, v in put.items()}, trend) for i, h in enumerate(how)]
        if any(how) or put is not side:
            out[g] = {w: (p, kx, ky, dx + new[0][w] * unit - ink[w][0], dy, ink[w][1] - ink[w][0] + (new[0][w] + new[1][w]) * unit) for w, (p, kx, ky, dx, dy, _) in rows.items()}
    return out


def stretches(c, y, up=True):
    """윤곽 c([(x, y, on) …])에서 높이 y의 위(up) 또는 아래에 이어져 있는 점들 [([번호 …], 획의 방향 | None) …]. 방향은 y를 가로지르는 두 변이 모두 곧고 나란할 때의 위쪽 단위 벡터이고,
    한쪽이라도 휘었으면 None이다. 윤곽 전체가 넘어가 있으면 [(모든 번호, None)]이다. 각진 모양에서는 모서리의 점들이 한자리에 모여 있다."""
    n, over = len(c), [(p[1] > y) == up for p in c]
    if all(over):
        return [(list(range(n)), None)]
    out = []
    for a in (i for i in range(n) if over[i] and not over[i - 1]):
        run = [a]
        while over[(run[-1] + 1) % n]:
            run.append((run[-1] + 1) % n)
        sides = []
        for q, p in ((c[a - 1], c[a]), (c[(run[-1] + 1) % n], c[run[-1]])):      # (넘기 전의 점, 넘은 점)
            far = math.dist(q[:2], p[:2])
            sides.append(((p[0] - q[0]) / far, (p[1] - q[1]) / far) if q[2] and p[2] and far > 1 else None)
        if None in sides or math.acos(max(-1.0, min(1.0, sides[0][0] * sides[1][0] + sides[0][1] * sides[1][1]))) > STEEP:
            out.append((run, None))
            continue
        dx, dy = ((a + b) / 2 for a, b in zip(*sides))
        out.append((run, (dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)) if up else (-dx / math.hypot(dx, dy), -dy / math.hypot(dx, dy))))
    return out


def reach_fits(plan, gauge, lmap, weights):
    """통째로 그린 소문자의 위아래로 뻗은 획의 끝을 Allo의 높이로 맞출 만큼 {Pretendard 글리프: {굵기: [점마다 (가로, 세로): 원본 단위]}}.
    Allo는 소문자의 기둥을 원본보다 길게 그리고(b d l은 굵기와 상관없이 42단위) 꼬리는 짧게 그린다(p q y는 32단위). 크기만 맞추면 ɓ가 b보다, ɗ이 d보다 낮다.
    위: 원본에서 l · t · f와 같은 높이에서 끝나는 곧은 기둥(그 위에 갈고리가 있으면 갈고리째)을, Allo가 그 글자의 위 끝을 원본과 달리 둔 만큼 옮긴다. 아래: 원본에서 p의 다리와 같은 데까지
    내려온 평평한 기둥(대문자 Ƿ도)과, 이름이 가리키는 바탕 글자(ƴ의 y)와 같은 데까지 내려온 곧은 꼬리를 그 글자만큼 옮긴다. ц · щ처럼 밑줄에서 내려온 짧은 꼬리(Ҵ · ҵ)도 원본에서 깊이가 같은
    그 글자만큼이다. Allo에 없는 꼴의 갈고리(ɖ · ɳ)는 그대로다: Allo도 ŋ · ʃ는 원본의 깊이로 둔다.
    기울어진 획은 그 기울기를 따라 옮긴다. 두 글꼴에 다 있는 글자가 본이므로 그런 글자가 없는 그리스 문자는 그대로다(Allo의 θ · µ도 원본의 높이다)."""
    S, out = lmap.scale, {}
    names = {U.name(chr(c), ""): c for c in plan.kcm if c in plan.acm and U.category(chr(c)) in ("Ll", "Lo") and not private(c)}
    end = lambda cs, i: Gauge.box(cs)[i]
    ref = {}

    def rise(c, i):
        """글자 c의 위(i = 3) · 아래(1) 끝 {굵기: (원본, Allo에서 옮겨진 만큼)}(원본 단위)."""
        if (c, i) not in ref:
            ref[c, i] = {w: (a, end(gauge.mine(plan.acm[c], w)[0], i) / S - a) for w in weights for a in [end(gauge.at(plan.kcm[c], lmap[w][0]), i)]}
        return ref[c, i]

    tall = {"LATIN": "ltf", "CYRILLIC": "\u0452"}      # 위로 뻗은 본: 라틴 l · t · f, 키릴 ђ
    legs = {"LATIN": "p", "CYRILLIC": "\u0440\u0446\u0426\u0449\u0429"}        # 아래로 뻗은 본: 라틴 p, 키릴 р와 꼬리가 달린 ц · Ц · щ · Щ
    for name, key, g, cps, _ in plan.items:
        use = {c for c in cps or plan.stands.get(name, ()) if U.category(chr(c)) in ("Ll", "Lo", "Lu")}
        if key != "la" or g in lmap.fit or not use or not plan.points(g)[0]:
            continue
        said, cap = U.name(chr(min(use)), "?"), all(U.category(chr(c)) == "Lu" for c in use)
        script, base = said.split()[0], names.get(said.split(" WITH ")[0]) if " WITH " in said else None
        if script not in tall:
            continue
        cs, move = {w: gauge.at(g, lmap[w][0]) for w in weights}, {w: {} for w in weights}
        flat = {w: end(gauge.at(plan.kcm[ord("x")], lmap[w][0]), 3) for w in weights}

        def level(i, k, run, top, c, slack):
            """점들 run의 끝이 모든 굵기에서 본 c의 끝과 같은 높이인가. slack: 바깥쪽으로 더 나가도 되는 만큼(갈고리는 기둥보다 조금 높다)."""
            for w in weights:
                v = (max if top else min)(cs[w][i][j][1] for j in run)
                d = (v - rise(c, k)[w][0]) * (1 if top else -1)
                if not -SAME <= d <= slack:
                    return False
            return True

        whole = []
        for i, c in enumerate(cs[HOME[0]]):
            for run, way in stretches(c, flat[HOME[0]] + NEAR):
                to = next((ord(q) for q in tall[script] if ord(q) in plan.acm and level(i, 3, run, True, ord(q), NEAR)), None)
                if to is None or cap:                          # 대문자의 위 끝은 대문자 높이다
                    continue
                if way is None and len(run) == len(c):
                    whole.append((i, to))                      # 통째로 위에 있는 획(ƃ의 가로줄): 함께 옮겨지는 기둥에 닿아 있을 때만
                elif way:
                    for w in weights:
                        d = rise(to, 3)[w][1]
                        move[w].update({(i, j): (d * way[0] / way[1], d) for j in run})
            for run, way in stretches(c, -NEAR, up=False):
                if way is None or len(run) == len(c):
                    continue
                flat_end = len({(round(c[j][0]), round(c[j][1])) for j in run}) == 2 and abs(c[run[0]][1] - c[run[-1]][1]) <= SAME
                leg = next((ord(q) for q in legs[script] if ord(q) in plan.acm and level(i, 1, run, False, ord(q), SAME)), None) if flat_end else None
                to = leg or (base if base and level(i, 1, run, False, base, SAME) else None)
                if to is not None:
                    for w in weights:
                        d = rise(to, 1)[w][1]
                        move[w].update({(i, j): (d * way[0] / way[1], d) for j in run})
        for i, to in whole:
            box = Gauge.box([cs[HOME[0]][i]])
            if any(k[0] != i and box[0] - TINY <= cs[HOME[0]][k[0]][k[1]][0] <= box[2] + TINY and abs(cs[HOME[0]][k[0]][k[1]][1] - box[3]) <= NEAR for k in move[HOME[0]]):
                for w in weights:
                    move[w].update({(i, j): (0.0, rise(to, 3)[w][1]) for j in range(len(cs[w][i]))})
        if move[HOME[0]]:
            out[g] = {w: [move[w].get((i, j), (0.0, 0.0)) for i, c in enumerate(cs[w]) for j in range(len(c))] for w in weights}
    return out


# ── 첨자 · 분수의 작은 글자 ──
class Small:
    """작은 글자의 크기 · 굵기 · 자리. 두 글꼴에 다 있는 작은 글자(숫자, ᵃ · ᵉ · ᵒ …)에서 Allo가 원본보다 얼마나 작게, 어디에, 여백을 얼마나 두고 그리는지 배운다.
    글자와 숫자(기호)를 따로 배운다. Allo에 짝이 없는 무리는 자매 기능의 같은 무리에서 옮겨 온다(ₙ은 ᵃ의 크기로, 숫자가 ¹에서 ₁로 내려간 만큼 내린다).
    그것도 없으면 같은 기능의 숫자를 따른다(분수의 n)."""
    SISTER = {"sups": "subs", "subs": "sups", "numr": "dnom", "dnom": "numr"}

    def __init__(self, plan, members):
        """members: {원본 글리프: (기능, 바탕 글자)} (extra_layout.Layout.small)."""
        self.kind, self.pairs = members, defaultdict(dict)       # {(기능, 글자인가): {바탕 글자: (원본 글리프, Allo 글리프)}}
        for g, (tag, c) in members.items():
            a = plan.in_allo(g)
            if a:
                self.pairs[tag, self.letter(g)].setdefault(c, (g, a))
        self.known = {}

    def letter(self, g):
        return U.category(self.kind[g][1])[0] == "L"

    def group(self, g):
        """글리프 g가 따를 무리와, 그 무리의 기능(자매 기능의 것이면 g의 기능과 다르다)."""
        tag, low = self.kind[g][0], self.letter(g)
        return next((k for k in ((tag, low), (self.SISTER[tag], low), (tag, False), (self.SISTER[tag], False)) if self.pairs.get(k)), None)

    def drop(self, a, b):
        """기능 a와 b에 다 있는 숫자의 짝 [((원본, Allo), (원본, Allo)) …]: 두 기능 사이에서 옮긴 만큼을 잴 것."""
        A, B = self.pairs[a, False], self.pairs[b, False]
        return [(A[c], B[c]) for c in A if c in B]

    def learn(self, key, w, gauge, S):
        """무리 key의 굵기 w: (원본 굵기, 크기 비율, 왼 여백에 더할 것, 오른 여백에 더할 것, 세로 옮김): 비율은 라틴 크기에 대한 것, 나머지는 글꼴 단위."""
        if (key, w) not in self.known:
            ps = list(self.pairs[key].values())
            A = [(gauge.box(cs), gauge.thick(cs), adv) for cs, adv in (gauge.mine(a, w) for _, a in ps)]

            def ratio(p):
                return statistics.median((b[3] - b[1]) / (u[3] - u[1]) for (b, _, _), u in zip(A, (gauge.box(gauge.at(g, p)) for g, _ in ps))) / S

            lo, hi = gauge.lo, gauge.hi
            for _ in range(14):
                p = (lo + hi) / 2
                k = ratio(p) * S
                if statistics.median(k * gauge.thick(gauge.at(g, p)) / t for (g, _), (_, t, _) in zip(ps, A)) < 1:
                    lo = p
                else:
                    hi = p
            p = round(p, 1)
            k = ratio(p)
            K = [(gauge.box(gauge.at(g, p)), gauge.adv(g, p)) for g, _ in ps]
            med = lambda f: statistics.median(f(b, adv, u, ka) for (b, _, adv), (u, ka) in zip(A, K))
            self.known[key, w] = (p, k, med(lambda b, adv, u, ka: b[0] - k * S * u[0]), med(lambda b, adv, u, ka: adv - b[2] - k * S * (ka - u[2])),
                                  med(lambda b, adv, u, ka: (b[1] + b[3] - k * S * (u[1] + u[3])) / 2))
        return self.known[key, w]

    def fits(self, plan, gauge, lmap, weights):
        """낱그림으로 그릴 작은 글자의 자리. 반환은 shape_fits와 같은 꼴."""
        S, out = lmap.scale, {}
        mid = lambda b: (b[1] + b[3]) / 2
        for _, key, g, _, _ in plan.items:
            to = self.group(g) if key == "la" and g in self.kind else None
            if to is None:
                continue
            rows, tag = {}, self.kind[g][0]
            for w in weights:
                p, k, left, right, dy = self.learn(to, w, gauge, S)
                if to[0] != tag:
                    ps = self.drop(tag, to[0])
                    dy += statistics.median(mid(gauge.box(gauge.mine(a, w)[0])) - mid(gauge.box(gauge.mine(b, w)[0])) for (_, a), (_, b) in ps)
                    dy -= k * S * statistics.median(mid(gauge.box(gauge.at(a, p))) - mid(gauge.box(gauge.at(b, p))) for (a, _), (b, _) in ps)
                rows[w] = p, k, k, left / S, dy / S, k * gauge.adv(g, p) + (left + right) / S
            out[g] = rows
        return out

    def opsz(self, plan, bench):
        """follow_opsz에 넘길 작은 글자 [(우리 이름, 소문자인가, 따라갈 Allo 글리프, 밑줄과 소문자 높이를 재는 (Allo 글리프, 옮김))]."""
        out = []
        for name, key, g, _, _ in plan.items:
            to = self.group(g) if key == "la" and g in self.kind else None
            if to is None:
                continue
            mates, low = self.pairs[to], to[1]
            ref = (mates.get("o") or mates.get("0") or next(iter(mates.values())))[1]
            flat = min((a for _, a in mates.values()), key=lambda a: bench.box(a, HOME)[3] - bench.box(a, HOME)[1])     # 위아래로 넘친 만큼이 없는 글자(ᵘ)
            fall = self.shift(self.kind[g][0], to[0], bench, HOME)[1] if to[0] != self.kind[g][0] else 0
            out.append((name, low, ref, (flat, fall)))
        return out

    def shift(self, a, b, bench, s):
        """Allo의 숫자가 기능 b에서 a로 옮겨 간 만큼 (가로, 세로, 폭)."""
        rows = [[x - y for x, y in zip((*bench.box(p, s)[:2], bench.adv(p, s)), (*bench.box(q, s)[:2], bench.adv(q, s)))] for (_, p), (_, q) in self.drop(a, b)]
        return tuple(statistics.median(v) for v in zip(*rows))


# ── 검은 도형 속의 흰 글자 ──
PARTS = ("#out", "#in")          # 따로 둥글리는 도형과 안쪽 글자의 일감 이름 꼬리
WHITE_HOLE = 0.25                # 흰 글자의 획 하나는 도형 넓이의 이만큼을 넘지 않는다(실측 0.23까지. 흰 글자가 아닌 것은 ℮의 0.32부터다)
WHITE_FILL = 0.75                # 도형은 제 상자의 이만큼 넘게 채운다(원 0.79, 모서리가 둥근 네모 0.9 넘게. ℮는 0.54)


def on_black(cs):
    """윤곽들이 검은 도형 속의 흰 글자인가(❶ · 🅰, 코드가 없는 검은 동그라미 속의 #). 가장 가는 굵기의 윤곽을 받는다:
    가장 넓은 윤곽이 나머지를 모두 품고 제 상자를 거의 채우며(원 · 네모), 그 속에 뚫은 구멍이 모두 작다(①의 안쪽 원은 크다)."""
    if len(cs) < 2:
        return False
    boxes = [Gauge.box([c]) for c in cs]
    big = max(range(len(cs)), key=lambda i: (boxes[i][2] - boxes[i][0]) * (boxes[i][3] - boxes[i][1]))
    x0, y0, x1, y1 = boxes[big]
    if not all(x0 <= a and y0 <= b and c <= x1 and d <= y1 for a, b, c, d in boxes):
        return False
    areas = [_turning([q[:2] for q in _flatten(c)]) for c in cs]
    holes = [abs(a) for a in areas if (a > 0) != (areas[big] > 0)]
    return bool(holes) and max(holes) < WHITE_HOLE * abs(areas[big]) and abs(areas[big]) > WHITE_FILL * (x1 - x0) * (y1 - y0)


def split_white(raw):
    """{굵기: (점, 끝, on)} → (도형, 안쪽 글자). 도형은 가장 넓은 윤곽이다."""
    cs = {w: split_contours(*r) for w, r in raw.items()}
    span = [max(p[0] for p in c) - min(p[0] for p in c) for c in cs[HOME[0]]]
    big = span.index(max(span))
    return tuple({w: join_contours([c for i, c in enumerate(v) if (i == big) == outer]) for w, v in cs.items()} for outer in (True, False))


# ── 일감을 나누고 잇기 ──
CLASP = 8            # 두 윤곽이 한 귀퉁이를 나눠 가진 것으로 보는 거리(원본 단위). 같은 자리의 점을 굵기에 따라 4-6단위씩 어긋나게 찍은 곳이 있다(ꟿ)
SHARE = math.radians(70)     # 나눠 가진 귀퉁이에서 획의 끝 변과 다른 윤곽의 변이 벌어지는 각. ㄱ자로 꺾인 획(マ)은 거의 곧고, 기둥에 붙은 대각선(ͷ)은 가는 굵기에서 68°다
VOICE = ("#base", "#mark")   # 탁점 · 반탁점이 붙은 가나의 일감 둘: 글자, 부호
BUTT = 40            # 맞댄 두 획의 끝이 서로 이만큼까지 겹쳐 있어도 맞댄 것으로 본다(원본 단위). 적어도 한 굵기에서는 SAME 안에서 딱 맞닿아 있어야 한다
FLARE = 60           # 획의 끝 귀퉁이에 붙은 짧은 휜 토막의 길이(원본 단위)
SNIP = 24            # 뾰족한 끝을 잘라 낸 짧은 변의 길이(원본 단위)
CROP = 12            # 이보다 긴 변(굵은 글자의 ´ · `는 34단위)도, 되돌린 꼭짓점의 옆 변에서 버린 점이 이만큼 안에 있으면 잘라 낸 것이다(획의 끝이나 붓끝은 30단위 넘게 벗어난다)
GAPE = 22            # 벌어진 두 꼭짓점을 모을 때 바깥으로 내미는 만큼의 한도(원본 단위). 크기 비율을 곱해도 다듬기의 한도(build_allo.CLEAN_MAX) 안이다
TIP = "#tip"         # 흰 글자의 속공간에 든 획 끝(🅠의 꼬리)만 떼어 낸 일감


def _side(p, q):
    """점 p에서 q로 가는 벡터."""
    return q[0] - p[0], q[1] - p[1]


def _turn(a, b):
    """벡터 a에서 b로 꺾이는 각(라디안, 시계 반대 방향이 양수)."""
    return math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1])


def _pack(cs):
    """윤곽들 → (점, 끝, on). join_contours와 달리 좌표를 반올림하지 않는다: 굵기 사이에서 낸 원본 좌표를 그대로 둔다."""
    return [(x, y) for c in cs for x, y, _ in c], [sum(map(len, cs[:i + 1])) - 1 for i in range(len(cs))], [int(on) for c in cs for *_, on in c]


def join_folds(raw, log=None):
    """한 획이 꺾이는 자리에서 원본이 획을 두 윤곽으로 나눠 그리고 귀퉁이 하나를 함께 쓴 것(マ · セ의 ㄱ자 꺾임, ͷ · ꟿ의 기둥 끝에 붙은 대각선)을 한 윤곽으로 잇는다.
    따로 두면 윤곽마다 제 끝이 둥글어져, 한 획인 자리에 홈이 파이거나 머리가 둘 선다.
    찾는 꼴(모든 굵기에서): 곧은 획 끝의 귀퉁이가 다른 윤곽의 꼭짓점과 CLASP 안에 있고, 끝 변이 그 윤곽의 변으로 이어지며(SHARE 안), 두 윤곽이 같은 쪽으로 돈다.
    이은 윤곽은 꺾인 자리의 안쪽에서 제 몸과 겹친다 → 그림은 그대로다. raw: {굵기: (점, 끝, on)}. 이을 것이 없으면 받은 것을 그대로 돌려준다. log에는 이은 자리를 적는다."""
    cs = {w: split_contours(*r) for w, r in raw.items()}
    ref = cs[HOME[0]]
    way = {(w, i): _turning([p[:2] for p in _flatten(c)]) > 0 for w, v in cs.items() for i, c in enumerate(v)}

    def away(i, k, z):
        """윤곽 i의 점 k에서 z 쪽으로 처음 떨어진(어느 굵기에서도 2단위 넘게) 점."""
        n = len(ref[i])
        return next(((k + z * d) % n for d in range(1, n) if min(math.dist(v[i][(k + z * d) % n][:2], v[i][k][:2]) for v in cs.values()) > 2), None)

    def end(i, k, q, b, m):
        """b → k → q → m이 모든 굵기에서 곧은 획의 끝(끝 변 k → q)인가."""
        for v in cs.values():
            B_, K, Q, M = (v[i][x][:2] for x in (b, k, q, m))
            long, one, two = math.dist(K, Q), _turn(_side(B_, K), _side(K, Q)), _turn(_side(K, Q), _side(Q, M))
            if long < 10 or math.dist(B_, K) < 0.6 * long or math.dist(Q, M) < long or one * two <= 0 or not all(math.radians(35) < abs(t) < math.radians(145) for t in (one, two)):
                return False
        return True

    def reach(v, i, q, m, j):
        """획의 옆 변 q → m이 윤곽 j에서 나오는 곳까지의 거리. 들어가는 곳은 세지 않는다: 두 귀퉁이가 몇 단위 어긋나 있으면(ꟿ) 옆 변이 귀퉁이 바로 옆에서 윤곽에 들어간다."""
        Q, M, P = v[i][q], v[i][m], _flatten(v[j])
        d, long, hit, left = _side(Q, M), math.dist(Q[:2], M[:2]), [], _turning([p[:2] for p in P]) > 0
        for A, E in zip(P, P[1:] + P[:1]):
            f, g = (d[0] * (p[1] - Q[1]) - d[1] * (p[0] - Q[0]) for p in (A, E))
            if (f > 0) != (g > 0) and (g > 0) == left:
                t = f / (f - g)
                hit.append(((A[0] + t * (E[0] - A[0]) - Q[0]) * d[0] + (A[1] + t * (E[1] - A[1]) - Q[1]) * d[1]) / long)
        return min((t for t in hit if t > 5), default=None)

    def spot():
        for i, a in enumerate(ref):
            for z in (1, -1):
                for k in range(len(a)):
                    q = (k + z) % len(a)
                    b, m = away(i, k, -z), away(i, q, z)
                    if b is None or m is None or b == m or not all(a[x][2] for x in (k, q, b, m)) or not end(i, k, q, b, m):
                        continue
                    for j, c in enumerate(ref):
                        for h in range(len(c) if j != i else 0):
                            x, u = away(j, h, z), (h - z) % len(c)
                            if not c[h][2] or not c[u][2] or x is None or any(math.dist(v[j][h][:2], v[i][q][:2]) > CLASP or way[w, i] != way[w, j] for w, v in cs.items()):
                                continue
                            if all(abs(_turn(_side(v[i][k], v[i][q]), _side(v[j][h], v[j][x]))) <= SHARE and
                                   _turn(_side(v[i][k], v[i][q]), _side(v[j][h], v[j][u])) * _turn(_side(v[i][b], v[i][k]), _side(v[i][k], v[i][q])) > 0 for v in cs.values()):
                                far = {w: reach(v, i, q, m, j) for w, v in cs.items()}
                                if None not in far.values():
                                    return i, k, q, m, z, j, h, far
        return None

    joined = False
    while True:
        found = spot()
        if not found:
            return {w: _pack(v) for w, v in cs.items()} if joined else raw
        i, k, q, m, z, j, h, far = found
        joined = True
        if log is not None:
            log.append((i, q, j, h))
        for w, v in cs.items():
            a, c, d = v[i], v[j], _side(v[i][q], v[i][m])
            t = 0.6 * far[w] / math.hypot(*d)      # 다른 윤곽의 속: 거기서 획의 옆 변으로 돌아온다
            row = [a[(m + z * s) % len(a)] for s in range((k - m) * z % len(a) + 1)] + [a[q]] + [c[(h + z * s) % len(c)] for s in range(1, len(c))] + [(a[q][0] + t * d[0], a[q][1] + t * d[1], True)]
            cs[w] = [(row if z == 1 else row[::-1]) if s == i else x for s, x in enumerate(v) if s != j]
        ref = cs[HOME[0]]
        way = {(w, s): _turning([p[:2] for p in _flatten(c)]) > 0 for w, v in cs.items() for s, c in enumerate(v)}


def join_ends(raw, log=None):
    """한 획(기둥에서 이어지는 갈고리: ƥ · ɦ · ɧ · Ӈ)을 원본이 두 윤곽으로 나눠 끝과 끝을 맞대 놓은 것을 한 윤곽으로 잇는다.
    따로 두면 맞댄 자리의 두 끝이 제각기 둥글어지거나(ƥ의 가는 굵기), 굵기 사이에서 실금이 벌어진다(ɧ).
    찾는 꼴: 두 윤곽의 곧은 끝 변이 모든 굵기에서 같은 자리에 마주 보고(가로로 CLASP, 획의 방향으로 BUTT 안), 두 윤곽이 같은 쪽으로 돈다. 곡선이 시작하는 쪽의 점을 남기고 곧은 변 위의 점을 버린다 → 그림은 그대로다."""
    cs = {w: split_contours(*r) for w, r in raw.items()}

    def ends(i):
        """윤곽 i의 곧은 획 끝 [(끝 변의 앞 점, 뒤 점) …]: 모든 굵기에서 두 귀퉁이가 60-120°로 꺾인다."""
        n, out = len(cs[HOME[0]][i]), []
        for k in range(n):
            q = (k + 1) % n
            for v in cs.values():
                c = v[i]
                if not c[k][2] or not c[q][2] or math.dist(c[k][:2], c[q][:2]) < 10:
                    break
                a = next((c[(k - t) % n] for t in range(1, n) if math.dist(c[(k - t) % n][:2], c[k][:2]) > 2), None)
                b = next((c[(q + t) % n] for t in range(1, n) if math.dist(c[(q + t) % n][:2], c[q][:2]) > 2), None)
                one, two = _turn(_side(a, c[k]), _side(c[k], c[q])), _turn(_side(c[k], c[q]), _side(c[q], b))
                if one * two <= 0 or one * _turning([p[:2] for p in _flatten(c)]) <= 0 or not all(math.radians(60) <= abs(t) <= math.radians(120) for t in (one, two)):
                    break
            else:
                out.append((k, q))
        return out

    joined = False
    while True:
        spots, found = [(i, *e) for i in range(len(cs[HOME[0]])) for e in ends(i)], None
        for i, k, q in spots:
            for j, h, u in spots:
                if j <= i:
                    continue
                gaps = []
                for v in cs.values():
                    P, Q, P2, Q2 = v[i][k], v[i][q], v[j][u], v[j][h]      # P와 P2, Q와 Q2가 마주 본다
                    e = _side(P, Q)
                    long = math.hypot(*e)
                    if max(abs(_side(a, b)[0] * e[0] + _side(a, b)[1] * e[1]) / long for a, b in ((P, P2), (Q, Q2))) > CLASP or (_turning([p[:2] for p in _flatten(v[i])]) > 0) != (_turning([p[:2] for p in _flatten(v[j])]) > 0):
                        break
                    way = 1 if _turning([p[:2] for p in _flatten(v[i])]) > 0 else -1
                    gaps.append([way * (_side(a, b)[0] * e[1] - _side(a, b)[1] * e[0]) / long for a, b in ((P, P2), (Q, Q2))])      # 획 i의 끝에서 바깥으로 얼마나 떨어졌나(음수면 겹친 길이)
                else:
                    flat = [g for row in gaps for g in row]
                    if max(flat) <= SAME and min(flat) >= -BUTT and max(min(row) for row in gaps) >= -SAME:
                        found = i, k, q, j, h, u, gaps
        if not found:
            return {w: _pack(v) for w, v in cs.items()} if joined else raw
        i, k, q, j, h, u, gaps = found
        joined = True
        if log is not None:
            log.append((i, k, j, h, [[round(g, 1) for g in row] for row in gaps]))
        n, m = len(cs[HOME[0]][i]), len(cs[HOME[0]][j])
        ref = cs[HOME[0]]
        # i: … a → P → Q → b …, j: … c → Q2 → P2 → d … ⇒ … a → (P나 P2) → d … c → (Q2나 Q) → b …
        keep = [("i", k) if not ref[i][(k - 1) % n][2] else ("j", u), ("i", q) if not ref[i][(q + 1) % n][2] else ("j", h)]
        for w, v in cs.items():
            a, c = v[i], v[j]
            get = lambda s: a[s[1]] if s[0] == "i" else c[s[1]]      # noqa: B023
            row = [a[(q + t) % n] for t in range(1, n - 1)] + [get(keep[0])] + [c[(u + t) % m] for t in range(1, m - 1)] + [get(keep[1])]
            cs[w] = [row if s == i else x for s, x in enumerate(v) if s != j]


def voiced(cps):
    """탁점 · 반탁점이 붙은 가나이면 그 부호(が는 U+3099 · パ는 U+309A: 유니코드 정준 분해의 뒤), 아니면 빈 글."""
    mark = U.normalize("NFD", chr(cps[0]))[1:] if len(cps) == 1 else ""
    return mark if mark in ("\u3099", "\u309a") else ""


def split_voiced(raw, mark):
    """부호 mark(voiced)가 붙은 가나의 {굵기: (점, 끝, on)} → (글자, 부호). 부호는 이어지는 두 윤곽이다: 반탁점은 고리(방향이 반대인 윤곽이 다른 윤곽 속에 든 것),
    탁점은 점의 수와 크기가 같은 두 획이 옆으로 나란한 것 가운데 맨 오른쪽 위의 것. 부호가 몇 번째 윤곽인지는 글자마다 다르다(ド는 맨 앞, ば는 가운데)."""
    cs = {w: split_contours(*r) for w, r in raw.items()}
    ref, at = cs[HOME[0]], None
    box, way = [Gauge.box([c]) for c in ref], [_turning([p[:2] for p in _flatten(c)]) > 0 for c in ref]
    for i, (a, b) in enumerate(zip(box, box[1:])):
        big, tiny = (a, b) if a[2] - a[0] > b[2] - b[0] else (b, a)
        ring = mark == "\u309a" and way[i] != way[i + 1] and big[0] < tiny[0] and big[1] < tiny[1] and big[2] > tiny[2] and big[3] > tiny[3]
        dx, dy = (b[0] + b[2] - a[0] - a[2]) / 2, (b[1] + b[3] - a[1] - a[3]) / 2
        two = mark == "\u3099" and len({(len(c), sum(p[2] for p in c)) for c in ref[i:i + 2]}) == 1 and all(abs((b[k + 2] - b[k]) / (a[k + 2] - a[k]) - 1) < 0.2 for k in (0, 1)) and abs(dx) > abs(dy) and dx * dy >= 0
        if ring or two:
            at = max(at or (0,), (a[2] + b[2] + a[3] + b[3], i))
    assert at, "탁점을 찾지 못했다"
    pick = {at[1], at[1] + 1}
    return tuple({w: _pack([c for i, c in enumerate(v) if (i in pick) == sign]) for w, v in cs.items()} for sign in (False, True))


def part_corners(raw, log=None):
    """비스듬히 자른 귀퉁이(ズ · ゴ · ポ: 탁점을 피해 자른 자리)의 자른 변이 한 굵기에서 닫힌 것을 다룬다. 원본은 그 굵기에서 두 점을 한자리에 겹쳐 찍거나 몇 단위 엇갈리게 찍었다.
    그대로 두면 두 귀퉁이 사이의 변에 길이가 없어 모서리가 둥글어질 자리가 없다(각진 채 남거나 비스듬히 잘린다). 두 옆 변이 만나는 점을 귀퉁이로 삼고, 덜 꺾이는 쪽 점을 제 옆 변을 따라 조금 옮긴다:
    곧은 변 위의 점이라 그림은 그대로다(엇갈린 몇 단위만 펴진다). raw: {굵기: (점, 끝, on)}. log에는 고친 자리를 적는다."""
    cs = {w: split_contours(*r) for w, r in raw.items()}
    hit = False
    for i, c in enumerate(cs[HOME[0]]):
        n = len(c)
        for k in range(n if n > 4 else 0):
            quad = [(k + z) % n for z in (-1, 0, 1, 2)]
            if not all(c[s][2] for s in quad):
                continue
            rows = {w: [v[i][s][:2] for s in quad] for w, v in cs.items()}
            long = {w: math.dist(q[1], q[2]) for w, q in rows.items()}
            most = _side(*rows[max(long, key=long.get)][1:3])
            shut = [w for w, q in rows.items() if long[w] < 0.5 or long[w] <= 2 * SAME and _side(*q[1:3])[0] * most[0] + _side(*q[1:3])[1] * most[1] < 0]
            wide = [w for w in rows if w not in shut]
            if not shut or not wide or max(long.values()) <= 2 * SAME or min(math.dist(*rows[w][z:z + 2]) for w in shut for z in (0, 2)) < 4 * SAME:
                continue
            bends = {w: (_turn(_side(*rows[w][:2]), _side(*rows[w][1:3])), _turn(_side(*rows[w][1:3]), _side(*rows[w][2:]))) for w in wide}
            whole = [abs(_turn(_side(*q[:2]), _side(*q[2:]))) for q in rows.values()]
            if any(a * b <= 0 for a, b in bends.values()) or not all(math.radians(35) < t < math.radians(145) for t in whole):
                continue
            first = sum(abs(a) - abs(b) for a, b in bends.values()) < 0      # 앞의 점이 덜 꺾이는가
            for w in shut:
                a, p, q, b = rows[w]
                d, e = _side(a, p), _side(q, b)
                t = ((q[0] - a[0]) * e[1] - (q[1] - a[1]) * e[0]) / (d[0] * e[1] - d[1] * e[0])
                V, far = (a[0] + t * d[0], a[1] + t * d[1]), a if first else b
                s = min(max(2 * SAME, min(long[z] for z in wide)) / math.dist(V, far), 1 / 3)
                U_ = V[0] + s * (far[0] - V[0]), V[1] + s * (far[1] - V[1])
                for z, v in zip(quad[1:3], (U_, V) if first else (V, U_)):
                    cs[w][i][z] = (*v, True)
            hit = True
            if log is not None:
                log.append((i, k, {w: round(long[w], 1) for w in long}, shut, [round(math.degrees(t)) for t in whole]))
    return {w: _pack(v) for w, v in cs.items()} if hit else raw


def flat_tips(raw, log=None):
    """획의 끝 귀퉁이 바로 앞에서 옆 변이 몇 단위 벌어지는 것(ϒ · ͷ의 갈고리 끝, ᷊)을 편다. 원본이 그린 짧은 휜 토막 때문에 귀퉁이가 둥글어질 자리가 없어 작은 가시가 남는다.
    찾는 꼴: 모든 굵기에서 귀퉁이(45° 넘게 꺾임) 옆의 휜 토막이 FLARE보다 짧고 그 너머로 매끄럽게 이어지며, 어느 굵기에서 바깥으로 25° 넘게 벌어진다. 옆 변을 그대로 늘여 끝 변과 만나는 점을 귀퉁이로 삼는다."""
    cs = {w: split_contours(*r) for w, r in raw.items()}
    hit = False
    for i, c in enumerate(cs[HOME[0]]):
        n = len(c)
        for k in range(n if n > 4 else 0):
            for z in (1, -1):
                m = next((t for t in range(1, n) if c[(k + z * t) % n][2]), 0)      # 휜 토막의 다른 끝
                if m < 2 or not c[k][2]:
                    continue
                new, open_ = {}, False
                for w, v in cs.items():
                    at = lambda t: v[i][(k + z * t) % n][:2]      # noqa: B023 이 자리에서만 부른다
                    near = lambda t0, ts: next((at(t) for t in ts if math.dist(at(t), at(t0)) > 1), None)      # noqa: B023
                    P, Q = at(0), at(m)
                    b, a, d, e = near(0, range(-1, -n, -1)), near(0, range(1, m + 1)), near(m, range(m - 1, -1, -1)), near(m, range(m + 1, n))
                    if None in (b, a, d, e) or math.dist(P, Q) > FLARE:
                        break
                    bend, flare, on = _turn(_side(b, P), _side(P, a)), _turn(_side(P, a), _side(d, Q)), _turn(_side(d, Q), _side(Q, e))
                    if abs(bend) < math.radians(45) or abs(on) > math.radians(25):
                        break
                    open_ = open_ or flare * bend < 0 and abs(flare) > math.radians(25)
                    u, s = _side(e, Q), _side(b, P)
                    cross = u[0] * s[1] - u[1] * s[0]
                    if abs(cross) < 1:
                        break
                    t = ((b[0] - Q[0]) * s[1] - (b[1] - Q[1]) * s[0]) / cross
                    V = Q[0] + t * u[0], Q[1] + t * u[1]
                    if t <= 0 or math.dist(V, P) > 3 * SAME:
                        break
                    new[w] = V, Q
                else:
                    if open_:
                        hit = True
                        if log is not None:
                            log.append((i, k, z, {w: round(math.dist(V, cs[w][i][k][:2]), 1) for w, (V, _) in new.items()}))
                        for w, (V, Q) in new.items():
                            for t in range(m):
                                cs[w][i][(k + z * t) % n] = (V[0] + (Q[0] - V[0]) * t / m, V[1] + (Q[1] - V[1]) * t / m, cs[w][i][(k + z * t) % n][2])
    return {w: _pack(v) for w, v in cs.items()} if hit else raw


def whole_tips(raw, log=None):
    """뾰족한 획 끝을 몇 단위만 잘라 둔 자리(´ U+1FFD · ῍의 악센트, ᷢ의 다리 끝)를 자르지 않은 꼭짓점 하나로 되돌린다. 잘린 변이 너무 짧아 그 양 끝의 두 귀퉁이 모두 둥글릴 자리가 없으므로, 그대로 두면 끝이 뾰족하게 남는다.
    찾는 꼴: 모든 굵기에서 짧은 변(SNIP: 두 배까지는 135° 안으로 꺾이고 버릴 점이 CROP 안에 있을 때)의 양쪽이 바깥으로 꺾이고 합쳐서 100° 넘게 돌며, 양쪽의 변이 그 변보다 두 배 넘게 길다. 획의 끝 변(가로나 세로)에 붙은 점을 남긴다 → 글자의 상자는 그대로이고 옆 변만 몇 단위 기운다. 구멍은 건드리지 않는다(둥글리지 않는 귀퉁이다)."""
    cs = {w: split_contours(*r) for w, r in raw.items()}
    area = lambda c: _turning([t[:2] for t in _flatten(c)])
    ink = area(max(cs[HOME[0]], key=lambda c: abs(area(c)), default=[])) > 0 if cs[HOME[0]] else True
    hit = False
    for i in range(len(cs[HOME[0]])):
        c, k = cs[HOME[0]][i], 0
        if all(p[2] for p in c) and any((_turn(_side(c[z - 2], c[z - 1]), _side(c[z - 1], c[z])) > 0) != ink for z in range(len(c))):
            continue                                                          # 꺾인 표식(ˬ · Ѯ의 표)은 Allo의 ˇ로 바꾼다(Solids.signs)
        while k < len(cs[HOME[0]][i]) and len(cs[HOME[0]][i]) > 4:
            c, n = cs[HOME[0]][i], len(cs[HOME[0]][i])
            p, q = k, (k + 1) % n
            k += 1
            if not c[p][2] or not c[q][2]:
                continue
            before = [(p - t) % n for t in range(next(t for t in range(1, n) if c[(p - t) % n][2]) + 1)]      # 짧은 변의 앞 토막과 뒤 토막(다음 on 점까지)
            after = [(q + t) % n for t in range(next(t for t in range(1, n) if c[(q + t) % n][2]) + 1)]
            flat, cuts, blunt = {-1: 0, 1: 0}, {}, {-1: False, 1: False}      # blunt: 앞 · 뒤의 점을 버릴 때 잘라 낸 끝이라고 볼 수 없는 굵기가 있는가
            for w, v in cs.items():
                x = v[i]
                A, C = [x[s][:2] for s in before], [x[s][:2] for s in after]
                cut = math.dist(A[0], C[0])
                a, b = next((s for s in A if math.dist(s, A[0]) > 1), None), next((s for s in C if math.dist(s, C[0]) > 1), None)
                if cut > 2 * SNIP or cut < 0.5 or not a or not b or min(sum(map(math.dist, s, s[1:])) for s in (A, C)) < 2 * cut or (area(x) > 0) != ink:
                    break
                one, two = _turn(_side(a, A[0]), _side(A[0], C[0])), _turn(_side(A[0], C[0]), _side(C[0], b))
                if not (one > 0) == (two > 0) == ink or abs(one + two) < math.radians(100):
                    break
                for z, d in ((-1, _side(a, A[0])), (1, _side(C[0], b))):
                    flat[z] += min(map(abs, d)) / math.hypot(*d)
                for z, drop, keep, to in ((-1, A[0], C[0], a), (1, C[0], A[0], b)):
                    u, v = _side(keep, to), _side(keep, drop)
                    blunt[z] |= cut > SNIP and (abs(one + two) > math.radians(135) or abs(u[0] * v[1] - u[1] * v[0]) / math.hypot(*u) > CROP)
                cuts[w] = round(cut, 1)
            else:
                drop = q if flat[-1] <= flat[1] else p
                if blunt[1 if drop == q else -1]:
                    continue
                if log is not None:
                    log.append((i, p, "뒤" if drop == q else "앞", cuts))
                for v in cs.values():
                    v[i] = v[i][:drop] + v[i][drop + 1:]
                hit = True
    return {w: _pack(v) for w, v in cs.items()} if hit else raw


def meet_tips(raw, log=None):
    """두 획이 바깥 꼭짓점 하나를 나눠 가진 화살촉(͢)이 한 굵기에서만 벌어진 것을 그 굵기에서도 한 점으로 모은다. 원본은 굵기 100에서만 두 획을 세로로 잘라 꼭짓점이 54단위 떨어져 있고, 그대로 두면 머리가 둘 서고 사이에 홈이 파인다.
    찾는 꼴: 서로 다른 두 윤곽의 볼록한 꼭짓점이 굵기 둘에서는 CLASP 안에 있고 하나에서만 FLARE 안으로 떨어져 있다. 떨어진 두 점의 가운데에서, 두 획의 바깥 변이 만나는 쪽으로 GAPE까지 나간 점에 둘을 모은다. raw: {굵기: (점, 끝, on)}. log에는 고친 자리를 적는다."""
    cs = {w: split_contours(*r) for w, r in raw.items()}
    ref, hit = cs[HOME[0]], False
    bends = lambda v, i, k: _turn(_side(v[i][k - 1], v[i][k]), _side(v[i][k], v[i][(k + 1) % len(v[i])]))
    ways = {w: [_turning([p[:2] for p in _flatten(c)]) > 0 for c in v] for w, v in cs.items()}
    for i, j in ((i, j) for i in range(len(ref)) for j in range(i + 1, len(ref))):
        for k, h in ((k, h) for k in range(len(ref[i])) for h in range(len(ref[j])) if ref[i][k][2] and ref[j][h][2]):
            far = {w: math.dist(v[i][k][:2], v[j][h][:2]) for w, v in cs.items()}
            wide = [w for w, d in far.items() if d > CLASP]
            if len(wide) != 1 or far[wide[0]] > FLARE or not all(v[s][(t + z) % len(v[s])][2] and (bends(v, s, t) > 0) == ways[w][s] and abs(bends(v, s, t)) > BENT for w, v in cs.items() for s, t in ((i, k), (j, h)) for z in (-1, 1)):
                continue
            v = cs[wide[0]]
            P, Q = v[i][k], v[j][h]
            if any(_close(_flatten(v[o]), *q[:2], SAME) for q, o in ((P, j), (Q, i))):      # 다른 획에 덮였거나 그 변에 얹힌 꼭짓점(Ɍ · ˤ)은 보이는 끝이 아니다
                continue
            # 각 획의 두 변 가운데 다른 획의 꼭짓점에서 먼 쪽이 바깥 변이다
            outer = [max((v[s][t - 1], v[s][(t + 1) % len(v[s])]), key=lambda q: math.dist(q[:2], o[:2]) - math.dist(q[:2], v[s][t][:2])) for s, t, o in ((i, k, Q), (j, h, P))]      # noqa: B023 이 자리에서만 부른다
            (dx, dy), (ex, ey) = (_side(q, p) for q, p in zip(outer, (P, Q)))
            cross = dx * ey - dy * ex
            if abs(cross) < 0.1 * math.hypot(dx, dy) * math.hypot(ex, ey):
                continue
            t = ((Q[0] - P[0]) * ey - (Q[1] - P[1]) * ex) / cross
            mx, my = (P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2
            x, y = P[0] + t * dx - mx, P[1] + t * dy - my      # 가운데에서 두 바깥 변이 만나는 점까지
            if t <= 0 or math.hypot(x, y) < 1:
                continue
            s = min(1.0, GAPE / math.hypot(x, y))
            tip = v[i][k] = v[j][h] = (mx + s * x, my + s * y, True)
            for (s_, t_), own, other in zip(((i, k), (j, h)), outer, outer[::-1]):      # 끝 변의 안쪽 귀퉁이가 다른 획의 바깥 변 밖으로 나와 있으면(2단위) 제 옆 변을 따라 그 속으로 물린다
                c, z = v[s_], -1 if own == v[s_][(t_ + 1) % len(v[s_])] else 1
                q, r = (t_ + z) % len(c), c[(t_ + 2 * z) % len(c)]
                away = lambda p: (tip[0] - other[0]) * (p[1] - other[1]) - (tip[1] - other[1]) * (p[0] - other[0])      # noqa: B023
                far_, at_ = (away(p) / math.dist(tip[:2], other[:2]) * (1 if away(r) > 0 else -1) for p in (r, c[q]))
                if at_ < SAME < far_:
                    m = (SAME - at_) / (far_ - at_)
                    c[q] = c[q][0] + m * (r[0] - c[q][0]), c[q][1] + m * (r[1] - c[q][1]), True
            hit = True
            if log is not None:
                log.append((i, k, j, h, wide[0], {w: round(d, 1) for w, d in far.items()}))
    return {w: _pack(v) for w, v in cs.items()} if hit else raw


TIDY = (("맞댄 끝을 이은 것", join_ends), ("꺾임을 이은 것", join_folds), ("닫힌 귀퉁이를 벌린 것", part_corners), ("벌어진 끝을 편 것", flat_tips), ("잘린 끝을 되돌린 것", whole_tips), ("벌어진 꼭짓점을 모은 것", meet_tips))


def tidy(raw, log=None):
    """둥글리기 전에 원본의 윤곽을 획 단위로 다듬는다(TIDY의 차례대로). 엔진은 윤곽 하나를 획 하나로 보고 귀퉁이마다 둥글릴 자리를 찾는데, 원본이 한 획을 두 윤곽으로 나눠 그렸거나
    귀퉁이 옆에 몇 단위짜리 변을 둔 자리에서는 홈 · 두 머리 · 뾰족한 끝이 남는다. log에는 {규칙의 이름: 고친 자리}를 적는다. 고칠 것이 없으면 받은 것을 그대로 돌려준다."""
    for name, rule in TIDY:
        at = []
        raw = rule(raw, at)
        if at and log is not None:
            log[name] = at
    return raw


def inner_tip(letter):
    """검은 도형 속 흰 글자의 속공간 윤곽에 곧은 획의 끝이 들어와 있으면(🅠 · 🆀의 꼬리) (그 끝을 뺀 글자, 그 획만 길게 떼어 낸 네모), 없으면 None.
    엔진은 구멍의 윤곽에 든 획 끝을 둥글리지 않는다. 그 획을 따로 둥글려 머리만 끼운다(graft). letter: {굵기: (점, 끝, on)}."""
    cs = {w: split_contours(*r) for w, r in letter.items()}
    ref = cs[HOME[0]]
    for i, c in enumerate(ref):
        n = len(c)
        if n < 6 or not any(j != i and _holds([p[:2] for p in _flatten(q)], c) for j, q in enumerate(ref)):
            continue
        for k in range(n):
            quad = [(k + s) % n for s in (-1, 0, 1, 2)]
            if not all(c[s][2] for s in quad):
                continue
            rows, long = {}, 0
            for w, v in cs.items():
                a, p, q, b = (v[i][s][:2] for s in quad)
                one, two, way = _turn(_side(a, p), _side(p, q)), _turn(_side(p, q), _side(q, b)), _turning([t[:2] for t in _flatten(v[i])])
                if min(math.dist(p, q), math.dist(a, p), math.dist(q, b)) < 10 or not all(t * way < 0 and math.radians(35) < abs(t) < math.radians(145) for t in (one, two)):
                    break
                rows[w], long = (a, p, q, b), max(long, 4 * math.dist(p, q))
            else:
                far = lambda p, a: (p[0] + (a[0] - p[0]) * long / math.dist(a, p), p[1] + (a[1] - p[1]) * long / math.dist(a, p))      # noqa: B023 이 자리에서만 부른다
                return ({w: _pack([[t for s, t in enumerate(x) if j != i or s not in quad[1:3]] for j, x in enumerate(v)]) for w, v in cs.items()},
                        {w: _pack([[(*far(p, a), True), (*p, True), (*q, True), (*far(q, b), True)]]) for w, (a, p, q, b) in rows.items()})
    return None


def graft(letter, tip):
    """따로 둥글린 획 끝(inner_tip의 네모)의 머리를 흰 글자의 속공간 윤곽에 끼운다. 둘 다 make_glyph의 결과이고, 글자의 그 윤곽에는 꼬리 자리가 변 하나(a → b)로 메워져 있다.
    머리는 그 변과 만나는 데서 자른다: 굵은 굵기에서는 둥근 머리가 반쯤 고리에 묻혀, 만나는 자리가 머리의 호 위에 온다. 머리의 꼭대기는 각진 끝 변에 맞춘다(Allo의 획 끝은 정한 높이에서만 나간다: follow_ends)."""
    shape = lambda r, w, d: split_contours(result_at(r, {"wght": (w > 400) - (w < 400), "ROND": (d - 50) / 50}), r["ends"], [f & 1 for f in r["flags"]])
    mix, unit = lambda p, q, t: tuple(p[z] + (q[z] - p[z]) * t for z in (0, 1)), lambda p, q: tuple((q[z] - p[z]) / math.dist(p[:2], q[:2]) for z in (0, 1))
    assert not letter["knots"] and not tip["knots"], "마디가 있는 획 끝은 끼울 줄 모른다"
    form = {s: (shape(letter, *s), *shape(tip, *s)) for s in NODES}
    sharp, quad = form[HOME[0], 0]
    spots = [ks for _, ks in Solids._corners(quad)]
    assert len(spots) == 4, "네모가 아니다"

    def seat(ks, ls):
        """획의 끝 ks → ls의 두 옆 변이 지나는 속공간의 변: (윤곽, 앞 점의 번호)."""
        away = lambda x, p, f: abs((f[0] - p[0]) * (x[1] - p[1]) - (f[1] - p[1]) * (x[0] - p[0])) / math.dist(p[:2], f[:2])      # x에서 변 p-f까지
        n, sides = len(quad), [(quad[ks[0]], quad[ks[0] - 1]), (quad[ls[-1]], quad[(ls[-1] + 1) % len(quad)])]
        return next(((i, k) for i, c in enumerate(sharp) if (_turning(_flatten(c)) > 0) != (_turning(_flatten(quad)) > 0)
                     for k in range(len(c)) if all(away(c[(k + z) % len(c)], *s) < 2 for z, s in enumerate(sides))), None)

    (ks, ls), (i, k) = next(((e, seat(*e)) for e in zip(spots, spots[1:] + spots[:1]) if seat(*e)))
    n, size, pts = len(quad), len(sharp[i]), {}
    idx = [(ks[0] + z) % n for z in range((ls[-1] - ks[0]) % n + 1)]
    for s, (cs, c) in form.items():
        p, q, base = c[idx[0]], c[idx[-1]], form[s[0], 0][1]
        foot, along = (base[ks[0]], base[ls[-1]]), [unit(base[ks[0] - 1], base[ks[0]]), unit(base[(ls[-1] + 1) % n], base[ls[-1]])]
        e, d = unit(*foot), unit((0, 0), (along[0][0] + along[1][0], along[0][1] + along[1][1]))
        out = (e[1], -e[0]) if _turning(_flatten(quad)) > 0 else (-e[1], e[0])
        more = max(0.0, max((x - foot[0][0]) * out[0] + (y - foot[0][1]) * out[1] for x, y, *_ in _flatten([c[j] for j in idx]))) / (d[0] * out[0] + d[1] * out[1])
        head = [(c[j][0] - more * d[0], c[j][1] - more * d[1], c[j][2]) for j in idx]
        run = [c[idx[0] - 1]]
        for x in [*head, c[(idx[-1] + 1) % n]]:      # 잇단 조절점 사이에 숨은 점을 드러낸다
            run += [(*mix(run[-1], x, 0.5), True)] * (not x[2] and not run[-1][2]) + [x]
        a, b = cs[i][k], cs[i][(k + 1) % size]
        high = lambda x: (b[0] - a[0]) * (x[1] - a[1]) - (b[1] - a[1]) * (x[0] - a[0])      # noqa: B023 변 a → b에서 속공간 쪽으로 얼마나 들어왔나(그 변의 길이배)
        way = math.copysign(1, high(max(run[1:-1], key=lambda x: abs(high(x)) * x[2])))      # noqa: B023
        for _ in range(2):                           # 앞쪽 옆 변에서 한 번, 뒤집어 뒤쪽에서 한 번
            top = max((j for j, x in enumerate(run) if x[2]), key=lambda j: way * high(run[j]))      # noqa: B023
            j = max(j for j in range(top) if run[j][2] and way * high(run[j]) <= 0)      # noqa: B023 여기서 다음 곡선 위의 점까지의 토막이 변 a → b를 넘는다
            bent = not run[j + 1][2]
            line = run[j], run[j + 1], run[j + 1 + bent]
            at = (lambda t: mix(mix(line[0], line[1], t), mix(line[1], line[2], t), t)) if bent else (lambda t: mix(line[0], line[1], t))      # noqa: B023
            lo, hi = 0.0, 1.0
            for _ in range(40):
                half = (lo + hi) / 2
                lo, hi = (half, hi) if way * high(at(half)) <= 0 else (lo, half)      # noqa: B023
            cut = at(hi)
            run = [(*cut, x[2]) for x in run[:j + 1]] + ([(*mix(line[1], line[2], hi), False)] if bent else []) + run[j + 1 + bent:]
            run.reverse()
        pts[s] = [(otRound(x), otRound(y)) for x, y, _ in [cs[i][(k + 2 + z) % size] for z in range(size - 2)] + run]
    on, first = [int(x[2]) for x in [sharp[i][(k + 2 + z) % size] for z in range(size - 2)] + run], sum(map(len, sharp[:i]))
    return swapped(letter, first, first + size, pts, on)


def back(seq, ends):
    """점마다의 값 seq를 윤곽마다 거꾸로 돌린 것."""
    out, a = [], 0
    for e in ends:
        out += seq[a:e + 1][::-1]
        a = e + 1
    return out


def join_two(name, disc, letter, white):
    """따로 둥글린 둘(make_glyph의 결과: 도형과 글자, 가나와 탁점)을 하나로. white: 글자의 윤곽을 거꾸로 돌려 도형의 구멍으로 만든다."""
    n, m, le, turn = len(disc["coords"]), len(letter["coords"]), letter["ends"], back if white else (lambda seq, _: list(seq))
    out = {**disc, "name": name, "coords": disc["coords"] + turn(letter["coords"], le), "ends": disc["ends"] + [e + n for e in le], "flags": disc["flags"] + turn(letter["flags"], le)}
    td, tl = ({tuple(sorted(a.items())): (a, c) for a, c in r["tuples"]} for r in (disc, letter))
    out["tuples"] = []
    for k in dict.fromkeys(list(td) + list(tl)):
        a = (td.get(k) or tl[k])[0]
        d, l = td[k][1] if k in td else [None] * n + [(0, 0)] * 4, tl[k][1] if k in tl else [None] * m + [(0, 0)] * 4
        out["tuples"].append((a, d[:n] + turn(l[:m], le) + d[n:]))   # 폭의 변화는 앞의 것 하나만 싣는다
    for k in ("corners", "terms", "bad"):
        out[k] = disc[k] + letter[k]
    out["ymin"], out["ymax"] = min(disc["ymin"], letter["ymin"]), max(disc["ymax"], letter["ymax"])
    out["low"] = {k: disc["low"].get(k, 0) + letter["low"].get(k, 0) for k in {**disc["low"], **letter["low"]}}
    out["knots"] = sorted({*disc["knots"], *letter["knots"]})
    out["qa"] = {w: {r: q if q else letter["qa"].get(w, {}).get(r, q) for r, q in by.items()} for w, by in disc["qa"].items()}
    return out


# ── 속을 채운 도형 ──
SOLID_STILL = 2.0    # 두께(2 × 넓이 ÷ 둘레)가 가장 가는 마스터에서 가장 굵은 마스터까지 이 배보다 덜 늘고
SOLID_THICK = 2.0    # 가장 가는 마스터에서 기준 획의 이 배보다 두꺼우면 면이다. 새로 그리는 그림의 윤곽에서 면은 2.5-8.9배, 획은 1.4배까지다
ALIKE = 0.02         # 바깥 상자를 1로 놓고 모서리의 자리가 이만큼 안에서 맞으면 같은 꼴로 본다
SIGN = 0.15          # 곧은 표식(ˇ · ˆ)은 이만큼 안에서 맞으면 같은 꼴로 본다. 굵은 마스터에서 꺾인 자리의 높이가 0.12까지 다르다
SQUARE = 5.0         # 내각의 차가 이만큼(도) 안이면 같은 모서리로 본다
LEAST = 1 / 3        # 테두리의 오목한 쪽 모서리는 적어도 볼록한 쪽의 이만큼 둥글린다(Allo의 ⇧ · ⌫의 구멍이 바깥의 1/3이다)
NODES = [(w, r) for w in (400, 100, 900) for r in (50, 0, 100)]      # 낱그림의 마스터(굵기, 둥근 정도): 기본 자리가 맨 앞


DOTS = (0x0308, 0x0307, 0x2E)    # 점의 본: 두 점 · 윗점 · 마침표
DOT = 1.6            # 지름이 원본의 마침표 점의 이 배까지인, 속이 찬 동그라미가 점이다. 점은 1.45배(・)까지이고, 글자의 속공간과 ● 같은 도형은 2.25배부터다(실측)
OVAL = {100: 1.1, 400: 1.1, 900: 1.35}      # 점의 가로세로 비율. 가장 굵은 마스터에서는 이웃한 점에 닿지 않게 눌러 그린 것이 있다(ṻ: 1.27까지)
FILL = 0.04          # 점이 제 상자를 채우는 비율이 원(π/4)에서 벗어나는 만큼(실측 0.76-0.82)


def _pivots(c):
    """한자리에 겹친 점을 하나로 센 것. 각진 모양에서는 꼭짓점이다."""
    out = []
    for x, y, *_ in c:
        if not out or max(abs(x - out[-1][0]), abs(y - out[-1][1])) > 1:
            out.append((x, y))
    if len(out) > 1 and max(abs(out[0][0] - out[-1][0]), abs(out[0][1] - out[-1][1])) <= 1:
        out.pop()
    return out


def _straight(c):
    """곧은 변만으로 된 윤곽인가. 한 꼭짓점에 모여 있는 점(Allo의 각진 마스터)은 휘는 점이 있어도 꼭짓점으로 본다."""
    if all(on for *_, on in c):
        return True
    a, b = abs(_turning(_pivots(c))), abs(_turning([q[:2] for q in _flatten(c)]))
    return abs(a - b) <= 0.005 * b


def _turning(P):
    """부호 있는 넓이(방향)."""
    return sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P))) / 2


def _holds(P, Q):
    """다각형 P가 윤곽 Q를 통째로 품는가(걸친 것은 아니다: 화살촉과 대)."""
    def has(x, y):
        r = False
        for (ax, ay, *_), (bx, by, *_) in zip(P, P[1:] + P[:1]):
            if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                r = not r
        return r

    return all(has(x, y) for x, y, *_ in Q)


def _centred(P, Q):
    """윤곽 Q가 저를 품은 윤곽 P의 한가운데에 있는가. 고리의 속은 가운데의 차가 지름의 1 % 아래이고, 검은 도형 속의 흰 점(❗ · ➗)과 숫자의 속공간은 6 %를 넘는다(실측)."""
    a, b = Gauge.box([P]), Gauge.box([Q])
    return math.dist(((a[0] + a[2]) / 2, (a[1] + a[3]) / 2), ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)) < 0.03 * (a[2] - a[0])


def swapped(r, a, b, pts, on):
    """결과 r(make_glyph)의 점 a-b를 윤곽 하나 {(굵기, 둥근 정도): 점}로 바꾼 것(on: 점마다 곡선 위인가). pts의 맨 앞이 기본 자리다."""
    r, n, more = dict(r), len(r["coords"]), len(on) - (b - a)
    model = Solids._model(tuple(pts))
    deltas = model.getDeltas([GlyphCoordinates(p) for p in pts.values()])
    new = {tuple(sorted(sup.items())): (sup, [(otRound(x), otRound(y)) for x, y in d]) for sup, d in zip(model.supports[1:], deltas[1:])}
    old = {tuple(sorted(sup.items())): (sup, list(d)) for sup, d in r["tuples"]}
    r["coords"] = list(r["coords"][:a]) + pts[NODES[0]] + list(r["coords"][b:])
    r["flags"] = list(r["flags"][:a]) + on + list(r["flags"][b:])
    r["ends"] = [e if e < a else e + more for e in r["ends"]]
    r["tuples"] = []
    for k in dict.fromkeys(list(old) + list(new)):
        sup, d = old.get(k) or (new[k][0], [None] * n + [(0, 0)] * 4)
        d = d[:a] + (new[k][1] if k in new else [(0, 0)] * len(on)) + d[b:]
        if any(v is not None and tuple(v) != (0, 0) for v in d):
            r["tuples"].append((sup, d))
    ys = [y for c in pts.values() for _, y in c]
    r["ymin"], r["ymax"] = min(r["ymin"], *ys), max(r["ymax"], *ys)
    return r


class Solids:
    """속을 채운 곧은 도형은 획이 아니라 면이다. 획으로 보고 둥글리면 작은 면이 통째로 획 끝처럼 둥글어져 ▪는 알약이, 세모는 반원이 된다.
    Allo가 ■ · ▲ · ◆ · ⇧를 둥글린 모양을 같은 꼴의 면에 상자만 맞춰 쓴다 → 둥근 정도가 바뀔 때 Allo의 도형과 똑같이 달라진다(■ · ▲ · ◆는 바깥 상자가 거의 그대로이고, ⇧는 어깨가 깎인 만큼 좁아진다)."""

    def __init__(self, allo, plan):
        home, sets = {a.axisTag: a.defaultValue for a in allo["fvar"].axes}, {}

        def forms(g, i):
            """Allo의 글리프 g의 i번째 윤곽 {마스터: 점}. 둥근 정도 0과 50 사이에도 그림이 있으면(ˇ는 10과 30) 그 자리까지 담는다."""
            own = [g] + [c.glyphName for c in (allo["glyf"][g].components if allo["glyf"][g].isComposite() else ())]
            mids = {otRound(50 + 50 * p) for n in own for tv in allo["gvar"].variations.get(n, ()) for p in [tv.axes.get("ROND", (0, 0, 0))[1]] if p not in (-1, 0, 1)}
            nodes = NODES + [(w, r) for r in sorted(mids) for w in (400, 100, 900)]
            for w, r in nodes:
                if (w, r) not in sets:
                    sets[w, r] = allo.getGlyphSet(location={**home, "wght": w, "ROND": r}, normalized=False)
            return {k: Gauge.contours(sets[k], g)[0][i] for k in nodes}

        self.gauge, self.sets, self.pair = Gauge(plan, allo), sets, plan.pair
        soft, first = round_map(allo), lambda g: forms(g, 0)
        self.dots = [(chr(c), plan.kcm[c], first(g), first(soft.get(g, g))) for c in DOTS for g in [allo.getBestCmap()[c]]]      # [(글자, 원본 글리프, {마스터: Allo의 점}, {마스터: 그 둥근 짝})]
        i = allo.getBestCmap()[ord("i")]
        self.i = plan.kcm[ord("i")], *(forms(g, self._upper(Gauge.contours(sets[400, 0], g)[0])) for g in (i, soft.get(i, i)))      # i의 점: (원본의 글리프, {마스터: Allo의 점}, {마스터: 그 둥근 짝})
        self.shapes = []         # [(안에 다른 윤곽이 있는가, 넓이, {굵기: 꼭짓점}, {마스터: 윤곽}, 이름, 꼭짓점 수가 같은 구멍 {마스터: 윤곽} | None)]
        self.signs = []          # 곧은 변으로 꺾인 표식(ˇ · ˆ): 꼴은 위와 같다
        for c, g in sorted(allo.getBestCmap().items()):
            sign = U.category(chr(c)) == "Mn"
            if not sign and U.category(chr(c)) not in ("So", "Sm"):
                continue
            sharp = {w: Gauge.contours(sets[w, 0], g)[0] for w in (100, 400, 900)}      # 점(self.dots)을 읽을 때 만들어 둔 자리다
            for i in range(len(sharp[400])):
                P = {w: _pivots(sharp[w][i]) for w in sharp}
                if sign:
                    bent = [self._angle(P[400], k) for k in range(len(P[400]))]          # 꺾인 자리가 있는 것만: 곧은 획 하나인 표식(´ · ˙)은 엔진이 Allo의 획 끝처럼 둥글린다
                    if len(sharp[400]) == 1 and len({len(p) for p in P.values()}) == 1 and all(_straight(sharp[w][i]) for w in sharp) and any(not c and t < math.radians(170) for t, c in bent):
                        self.signs.append((False, abs(_turning(P[400])), P, forms(g, i), chr(c), None))
                elif self._still(P) and not any(j != i and _holds(q, sharp[400][i]) for j, q in enumerate(sharp[400])):
                    inner = [j for j, q in enumerate(sharp[400]) if j != i and _holds(P[400], q)]
                    twin = [j for j in inner if len(_pivots(sharp[400][j])) == len(P[400]) and (_turning(_pivots(sharp[400][j])) > 0) != (_turning(P[400]) > 0)]
                    self.shapes.append((bool(inner), abs(_turning(P[400])), P, forms(g, i), chr(c), forms(g, twin[0]) if len(twin) == 1 else None))

    @staticmethod
    @functools.lru_cache(maxsize=None)
    def _model(nodes):
        """마스터 [(굵기, 둥근 정도) …]의 보간 모형."""
        return VariationModel([{t: v for t, v in (("wght", (w > 400) - (w < 400)), ("ROND", (r - 50) / 50)) if v} for w, r in nodes])

    @staticmethod
    def _still(P):
        """꼭짓점 셋에서 열(★)의 곧은 도형이고 두께가 굵기를 거의 따르지 않는가."""
        n = {len(p) for p in P.values()}
        if len(n) != 1 or not 3 <= min(n) <= 10:
            return False
        a, b = (2 * abs(_turning(P[w])) / sum(math.dist(p, q) for p, q in zip(P[w], P[w][1:] + P[w][:1])) for w in (100, 900))
        return b < SOLID_STILL * a

    @staticmethod
    def _unit(P):
        x0, y0, x1, y1 = Gauge.box([P])
        return [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in P]

    def _like(self, P, among=None, near=ALIKE):
        """꼭짓점 {굵기: 다각형}과 꼴이 같은 Allo의 도형(없으면 None): 안이 빈 도형보다 속을 채운 것, 그다음 크기가 가까운 것."""
        def same(A, B):
            return len(A) == len(B) and all(any(abs(x - u) <= near and abs(y - v) <= near for u, v in B) for x, y in A)

        hits = [s for s in (self.shapes if among is None else among) if all(same(self._unit(P[w]), self._unit(s[2][w])) for w in P)]
        return min(hits, key=lambda s: (s[0], abs(math.log(s[1] / abs(_turning(P[400]))))), default=None)

    def find(self, items, raw, maps):
        """{우리 이름: [({굵기: 다각형(글꼴 단위)}, 이름, {마스터: 점}, on/off, 바꿀 윤곽의 상자 | None, 둥근 짝 ({마스터: 점}, on/off) | None) …]}:
        Allo의 모양으로 바꿀 윤곽: 홀로 있는 곧은 면과 표식, 기호의 테두리, 점. 뒤의 둘은 점일 때만 있다(다른 것은 다각형으로 찾는다)."""
        out = {}
        for name, key, g, cps, _ in items:
            m = maps[key]
            cs = {w: [[(x * m.scale, y * m.scale, on) for x, y, on in c] for c in split_contours(*raw[key][g][w])] for w in (100, 400, 900)}
            polys = {i: {w: _pivots(cs[w][i]) for w in cs} for i, c in enumerate(cs[400]) if _straight(c)}
            rings = []
            for i, P in polys.items():
                if len({len(p) for p in P.values()}) != 1 or any(j != i and _holds(q, cs[400][i]) for j, q in enumerate(cs[400])):
                    continue
                inner = [j for j, q in enumerate(cs[400]) if j != i and _holds(P[400], q)]
                if inner:
                    twin = [j for j in inner if j in polys and len(polys[j][400]) == len(P[400]) and (_turning(polys[j][400]) > 0) != (_turning(P[400]) > 0)]
                    if len(twin) == 1 and cps and all(U.category(chr(c)) in ("So", "Sm") for c in cps):
                        rings.append((P, polys[twin[0]]))
                    continue
                s = self._like(P, self.signs, SIGN)
                if not s and self._still(P) and 2 * abs(_turning(P[100])) / sum(math.dist(p, q) for p, q in zip(P[100], P[100][1:] + P[100][:1])) >= SOLID_THICK * m.stems[100]:
                    s = self._like(P)
                if s:
                    out.setdefault(name, []).append((P, s[4], *self.points(P, s), None, None))
            if rings:
                out.setdefault(name, []).extend(self.outline(sorted(rings, key=lambda r: -abs(_turning(r[0][400])))))
            dots = self._dotted(cs, m)
            if dots:
                out.setdefault(name, []).extend(dots)
            if key == "la" and g in self.pair and len(cs[400]) == 2 and not any(map(_straight, cs[400])) and not _straight(Gauge.contours(self.sets[400, 0], self.pair[g])[0][0]):
                out.setdefault(name, []).extend(self.hollow(self.pair[g], cs))
        return out

    # ── 점 ──
    @staticmethod
    def _upper(cs):
        """맨 위 윤곽의 번호."""
        return max(range(len(cs)), key=lambda k: Gauge.box([cs[k]])[1])

    @staticmethod
    def _round(c, w):
        """굵기 w에서 모서리 없이 그린 동그라미인가: 가로세로가 거의 같고 제 상자를 원(0.785)만큼 채운다."""
        if all(on for *_, on in c):
            return False
        x0, y0, x1, y1 = Gauge.box([c])
        a, b = max(1, x1 - x0), max(1, y1 - y0)
        return max(a / b, b / a) < OVAL[w] and abs(abs(_turning([q[:2] for q in _flatten(c)])) / a / b - math.pi / 4) < FILL

    def _dotted(self, cs, m):
        """그림 속의 점들: 둥근 정도 0의 Allo에서 네모인 점이, 통째로 그린 글자(ʲ · ΐ · ṻ의 기호)에서만 동그랗게 남지 않게 Allo의 점으로 바꾼다. 가운데는 원본의 자리이고, 크기는 원본의
        점(두 점 · 윗점 · 마침표 가운데 크기의 비율이 굵기마다 가장 고른 것)에 견준 만큼 Allo의 그 점을 늘이거나 줄인 것이다. 고리(◦)와 글자의 속공간(⑥의 6)은 점이 아니다.
        라틴 크기의 글자에서 원본의 i의 점과 같은 높이인 점(ʝ)은 Allo의 i의 점을 쓰고 높이도 그대로 둔다: Allo는 i · j의 점을 원본보다 높이 둔다."""
        ws, out, tight = (100, 400, 900), [], {w: 1.0 for w in (100, 400, 900)}      # tight: 둥근 정도 0의 네모난 점을 줄일 비율(_room)
        size = lambda c: (lambda b: (b[2] - b[0], b[3] - b[1]))(Gauge.box([c]))
        src = [{w: tuple(v * m.scale for v in size(self.gauge.at(g, m[w][0])[0])) for w in ws} for _, g, *_ in self.dots]
        tittle = {w: [v * m.scale for v in Gauge.box([own[self._upper(own)]])] for w in ws for own in [self.gauge.at(self.i[0], m[w][0])]}
        flat = [[q[:2] for q in _flatten(c)] for c in cs[400]]
        for i in range(len(cs[400])):
            if not all(self._round(cs[w][i], w) and max(size(cs[w][i])) <= DOT * max(src[-1][w]) for w in ws) or any(j != i and _holds(flat[i], c) for j, c in enumerate(cs[400])):
                continue
            around = [P for j, P in enumerate(flat) if j != i and _holds(P, cs[400][i])]
            if len(around) % 2 != on_black(cs[100]):      # 속공간(검은 도형 속의 흰 글자에서는 거꾸로다)
                continue
            if len(around) % 2 and any(_centred(P, flat[i]) for P in around):      # 작은 고리(◦)의 속공간
                continue
            rate = [{w: tuple(a / b for a, b in zip(size(cs[w][i]), t[w])) for w in ws} for t in src]
            k = min(range(len(src)), key=lambda k: max(map(max, rate[k].values())) / min(map(min, rate[k].values())))
            (name, _, form, soft), wide_ = self.dots[k], rate[k]
            level = not m.lift and all(max(abs(p - q) for p, q in zip(Gauge.box([cs[w][i]])[1::2], tittle[w][1::2])) <= 2 for w in ws)
            if level:
                name, form, soft = "i", *self.i[1:]
                wide_ = {w: tuple(a / b for a, b in zip(size(cs[w][i]), (tittle[w][2] - tittle[w][0], tittle[w][3] - tittle[w][1]))) for w in ws}

            def put(w, c):
                """Allo의 점(굵기 w)에 있는 점들을 원본의 점이 있던 자리 · 크기로."""
                a, b, (kx, ky) = Gauge.box([form[w, 0]]), Gauge.box([cs[w][i]]), wide_[w]      # noqa: B023 이 자리에서만 부른다
                y0 = sum((a if level else b)[1::2]) / 2      # noqa: B023
                return [(otRound((b[0] + b[2]) / 2 + (x - (a[0] + a[2]) / 2) * kx), otRound(y0 + (y - (a[1] + a[3]) / 2) * ky)) for x, y, *_ in c]

            box = {w: Gauge.box([form[w, 0]]) for w in ws}
            pts, soft_ = ({(w, r): put(w, c) for (w, r), c in f.items()} for f in (form, soft))
            if not around and len(cs[400]) > 1:
                tight = {w: min(tight[w], self._room(cs[w], i, [(*p, o) for p, (*_, o) in zip(pts[w, 0], form[w, 0])])) for w in ws}
            out.append(({w: put(w, [(a[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3])]) for w, a in box.items()}, name, pts, [int(o) for *_, o in form[NODES[0]]],
                        Gauge.box([cs[400][i]]), (soft_, [int(o) for *_, o in soft[NODES[0]]])))
        for P, _, pts, *_ in out if min(tight.values()) < 1 else ():      # 한 글자의 점은 크기가 같아야 하므로 함께 줄인다
            for w, k in tight.items():
                (x0, y0, x1, y1) = Gauge.box([P[w]])
                small = lambda c: [(otRound((x0 + x1) / 2 + (x - (x0 + x1) / 2) * k), otRound((y0 + y1) / 2 + (y - (y0 + y1) / 2) * k)) for x, y in c]      # noqa: B023 이 자리에서만 부른다
                P[w], pts[w, 0] = small(P[w]), small(pts[w, 0])
        return out

    @staticmethod
    def _room(cs, i, dot):
        """그림 cs의 점 i를 네모(dot)로 바꿀 때, 이웃한 획과의 틈이 원본의 동그란 점만큼(SLIT이면 넉넉하다) 되려면 네모를 몇 배로 줄여야 하는가. 네모의 귀퉁이는 동그라미보다 멀리 나가
        굵은 글자의 ※에서는 빗금에 닿는다(틈 33 → 3단위)."""
        from shapecheck import SC, union_of

        rest, (one, new) = union_of([c for j, c in enumerate(cs) if j != i]), (union_of([c]) for c in (cs[i], dot))
        want = min(SLIT, far(rest, one))
        x0, y0, x1, y1 = (v * SC for v in Gauge.box([dot]))
        small = lambda k: [[(round((x0 + x1) / 2 + (x - (x0 + x1) / 2) * k), round((y0 + y1) / 2 + (y - (y0 + y1) / 2) * k)) for x, y in p] for p in new]
        if far(rest, new) >= want - 1:
            return 1.0
        lo, hi = 0.5, 1.0
        while hi - lo > 0.005:
            k = (lo + hi) / 2
            lo, hi = (k, hi) if far(rest, small(k)) >= want else (lo, k)
        return lo

    # ── 테두리로 그린 도형 ──
    @staticmethod
    def _corners(sharp):
        """각진 윤곽의 꼭짓점마다 [자리, [거기 모인 점의 번호]]. 둥글린 윤곽도 점의 짝이 같다."""
        groups = []
        for i, (x, y, _) in enumerate(sharp):
            if groups and math.dist((x, y), groups[-1][0]) <= 1.5:
                groups[-1][1].append(i)
            else:
                groups.append([(x, y), [i]])
        if len(groups) > 1 and math.dist(groups[0][0], groups[-1][0]) <= 1.5:
            groups[0][1] = groups.pop()[1] + groups[0][1]
        return groups

    @staticmethod
    def _bends(sharp, bent):
        """각진 윤곽과 그것을 둥글린 윤곽 → 꼭짓점마다 앞 변 · 뒤 변의 접점까지 거리."""
        groups, out = Solids._corners(sharp), []
        for V, idx in groups:
            on = [bent[i][:2] for i in idx if bent[i][2]] or [bent[i][:2] for i in idx]
            out.append((math.dist(V, on[0]), math.dist(V, on[-1])))
        return [g[0] for g in groups], out

    @staticmethod
    def _pair(P, Q):
        """다각형 P의 꼭짓점마다 Q의 짝 번호와, Q를 거꾸로 도는가. 상자를 1로 놓고 가장 잘 맞는 짝이다."""
        A, B, n = Solids._unit(P), Solids._unit(Q), len(P)
        turn = min(((s, k) for s in (1, -1) for k in range(n)), key=lambda t: sum(math.dist(A[i], B[(t[1] + t[0] * i) % n]) for i in range(n)))
        return [(turn[1] + turn[0] * i) % n for i in range(n)], turn[0] < 0

    @staticmethod
    def _far(P, Q):
        """상자를 1로 놓고 짝지은 꼭짓점 사이의 거리의 합: 작을수록 닮은 꼴이다."""
        A, B = Solids._unit(P), Solids._unit(Q)
        return sum(math.dist(a, B[j]) for a, j in zip(A, Solids._pair(P, Q)[0]))

    def _reach(self, P, form, w, r, k):
        """Allo의 윤곽 form이 마스터 (w, r)에서 모서리를 둥글린 거리를 다각형 P의 꼭짓점 차례로 옮긴 것(k배)."""
        Q, d = self._bends(form[w, 0], form[w, r])
        idx, back_ = self._pair(P, Q)
        return [tuple(k * x for x in (d[i][::-1] if back_ else d[i])) for i in idx]

    @staticmethod
    def _angle(P, i):
        """다각형의 i번째 꼭짓점의 두 변 사이 각(라디안, 0 … π)과 볼록한가."""
        a, v, b = P[i - 1], P[i], P[(i + 1) % len(P)]
        cross = (v[0] - a[0]) * (b[1] - v[1]) - (v[1] - a[1]) * (b[0] - v[0])
        dot = (a[0] - v[0]) * (b[0] - v[0]) + (a[1] - v[1]) * (b[1] - v[1])
        return math.acos(max(-1.0, min(1.0, dot / math.dist(a, v) / math.dist(b, v)))), (cross > 0) == (_turning(P) > 0)

    def _swell(self, p, h, form, w, r, k):
        """구멍이 없는 Allo의 도형 form(▲ · ◆ · ★)이 마스터 (w, r)에서 둥글어지는 대로 테두리를 둥글린다: p는 바깥, h는 구멍의 다각형, k는 크기의 비율.
        Allo는 이런 도형의 모서리를 깎는 대신 변을 밖으로 부풀려 바깥 크기를 지킨다. 깎기만 하면 △가 ▲보다 작아진다.
        모서리의 점들은 두 변의 방향으로 적은 자리를 그대로 옮긴다 → 바깥은 Allo의 도형과 같은 꼴로 둥글고, 구멍의 변도 바깥의 변을 따라 나가 두께가 한결같다.
        반환: (모서리마다 바깥의 점 [(x, y, on) …], 부푼 구멍의 다각형, 모서리마다 바깥 · 구멍의 (앞, 뒤) 거리)."""
        n, groups = len(p), self._corners(form[w, 0])
        Q, (idx, back_), seat = [g[0] for g in groups], self._pair(p, [g[0] for g in groups]), self._pair(h, p)[0]
        unit = lambda a, b: ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))
        spots = []
        for j, i in enumerate(idx):
            V, ks = groups[i]
            u, v, a, b = unit(V, Q[i - 1]), unit(V, Q[(i + 1) % n]), unit(p[j], p[j - 1]), unit(p[j], p[(j + 1) % n])
            if back_:
                u, v, ks = v, u, ks[::-1]
            det, row = u[0] * v[1] - u[1] * v[0], []
            for m in ks:
                x, y, on = form[w, r][m]
                dx, dy = (x - V[0], y - V[1]) if r else (0, 0)
                s, t = k * (dx * v[1] - dy * v[0]) / det, k * (u[0] * dy - u[1] * dx) / det      # 두 변의 방향으로 나눈 것
                row.append((p[j][0] + s * a[0] + t * b[0], p[j][1] + s * a[1] + t * b[1], on))
            spots.append(row)
        ends = [(lambda on: (on[0][:2], on[-1][:2]))([q for q in row if q[2]] or row) for row in spots]
        sides, inner = [], []                       # 변마다 (지나는 점, 방향): 바깥, 구멍
        for j in range(n):
            q = (j + 1) % n
            a, e, f = ends[j][1], unit(ends[j][1], ends[q][0]), unit(p[j], p[q])
            A, C = h[seat.index(j)], h[seat.index(q)]
            t = ((A[1] + C[1]) / 2 - p[j][1]) * f[0] - ((A[0] + C[0]) / 2 - p[j][0]) * f[1]      # 바깥 변에서 구멍의 변까지(법선 쪽을 +로)
            sides.append((a, e))
            inner.append(((a[0] - t * e[1], a[1] + t * e[0]), e))

        def meet(one, two):
            (a, e), (b, f) = one, two
            t = ((b[0] - a[0]) * f[1] - (b[1] - a[1]) * f[0]) / (e[0] * f[1] - e[1] * f[0])
            return a[0] + t * e[0], a[1] + t * e[1]

        out, cut = [], []
        for j in range(n):
            V = meet(sides[j - 1], sides[j])
            out.append(tuple(math.dist(V, q) for q in ends[j]))
            (t, convex), a, v, q = self._angle(p, j), p[j - 1], p[j], h[seat.index(j)]
            far = abs((a[0] - v[0]) * (q[1] - v[1]) - (a[1] - v[1]) * (q[0] - v[0])) / math.dist(a, v) / math.tan(t / 2)      # 두께 ÷ tan(각의 반)
            cut.append(tuple(max(x - far, x * LEAST) if convex else x + far * r / 100 for x in out[-1]))
        return spots, [meet(inner[j - 1], inner[j]) for j in seat] if r else h, out, cut

    def _curve(self, P, d):
        """꼭짓점마다 (앞, 뒤) 거리 d에서 휘기 시작하는 윤곽의 점: 꼭짓점 하나에 on · off · off · on. 한 변을 나눠 쓰는 두 거리의 합이 변보다 길면 줄인다."""
        n, d = len(P), [list(x) for x in d]
        for i in range(n):
            j, long = (i + 1) % n, math.dist(P[i], P[(i + 1) % n])
            if d[i][1] + d[j][0] > long:
                k = long / (d[i][1] + d[j][0])
                d[i][1], d[j][0] = d[i][1] * k, d[j][0] * k
        out = []
        for i, V in enumerate(P):
            turn = math.pi - self._angle(P, i)[0]
            h = 4 / 3 * math.tan(turn / 4) / math.tan(turn / 2)          # 원에 가장 가까운 손잡이의 길이: Allo의 모서리도 이 비율이다(90°에서 0.5523)
            to = lambda q, x: (otRound(V[0] + (q[0] - V[0]) * x / math.dist(q, V)), otRound(V[1] + (q[1] - V[1]) * x / math.dist(q, V)))  # noqa: B023
            a, b, (p, q) = P[i - 1], P[(i + 1) % n], d[i]
            out += [to(a, p), to(a, p * (1 - h)), to(b, q * (1 - h)), to(b, q)]
        return out

    def outline(self, rings):
        """한 글자의 테두리들 [(바깥 다각형, 구멍 다각형)](넓은 것부터) → [(다각형, 이름, {마스터: 점}, on/off)].
        바깥: 같은 꼴의 Allo 도형(△ ← ▲), 없으면 꺾이는 차례가 같은 도형 가운데 가장 닮은 것(⇪의 화살 ← ⇧, ☆ ← ★)만큼. 같은 글자의 다음 테두리(⇪의 밑대)는 첫 테두리의 같은 각만큼.
        구멍: 그 Allo 도형에 구멍이 있으면(⇧) 그만큼. 없으면 변이 부푼 만큼 함께 부풀리고(_swell), 모서리에서도 두께가 같도록 볼록한 모서리는 바깥보다 두께만큼 덜, ☆의 오목한 자리는 두께만큼 더 둥글린다."""
        out, first = [], None
        for P, H in rings:
            n = len(P[400])
            turns = [self._angle(P[400], i) for i in range(n)]
            s = self._like(P) or min((s for s in self.shapes if len(s[2][400]) == n and all(self._angle(s[2][400], j)[1] == turns[i][1] for i, j in enumerate(self._pair(P[400], s[2][400])[0]))),
                                     key=lambda s: (s[5] is None, self._far(P[400], s[2][400])), default=None)
            if not s:
                continue
            kin = first and [max((k for k, (t, c) in enumerate(first["turns"]) if c == turns[i][1] and abs(t - turns[i][0]) <= math.radians(SQUARE)),
                                 key=lambda k: sum(first[400, 100][0][k]), default=None) for i in range(n)]
            pts, holes, own, flags = {}, {}, {"turns": turns}, [1, 0, 0, 1] * n
            for w, r in NODES:
                p, h, k = P[w], H[w], (lambda a, b: (a[2] - a[0]) / (b[2] - b[0]))(Gauge.box([P[w]]), Gauge.box([s[2][w]]))
                seat, back_ = self._pair(h, p)                  # 구멍의 꼭짓점마다 바깥의 짝
                flip, spots = (lambda v: v[::-1] if back_ else v), None        # noqa: B023
                if kin and None not in kin:
                    outer, inner = ([first[w, r][m][j] for j in kin] for m in (0, 1))
                elif s[5]:
                    outer, got = self._reach(p, s[3], w, r, k), self._reach(h, s[5], w, r, k)
                    inner = [flip(got[seat.index(i)]) for i in range(n)]
                else:
                    spots, h, outer, inner = self._swell(p, h, s[3], w, r, k)
                    flags = [int(on) for row in spots for *_, on in row]
                own[w, r] = outer, inner
                pts[w, r] = self._curve(p, outer) if spots is None else [(otRound(x), otRound(y)) for row in spots for x, y, _ in row]
                holes[w, r] = self._curve(h, [flip(inner[i]) for i in seat])
            first = first or own
            out += [(P, s[4], pts, flags, None, None), (H, s[4], holes, [1, 0, 0, 1] * n, None, None)]
        return out

    def hollow(self, pair, cs):
        """속을 채운 Allo의 도형 pair(♥)를 테두리로 그린 도형(♡: 휜 변이 있어 outline의 다각형 규칙으로 옮길 수 없는 것). 바깥은 Allo의 윤곽 그대로이고, 구멍은 그 윤곽을 원본의 두께만큼 안으로 들인 것이다.
        볼록한 끝의 안쪽은 바깥보다 두께만큼 덜(적어도 LEAST만큼), 파인 자리의 안쪽은 두께만큼 더 둥글다: △ · ☆와 같은 규칙이다(_swell). cs: {굵기: 원본의 두 윤곽}."""
        form = {k: Gauge.contours(self.sets[k], pair)[0][0] for k in NODES}
        ref, n = form[400, 0], len(form[400, 0])
        way = 1 if _turning([q[:2] for q in _flatten(ref)]) > 0 else -1

        def inward(a, b, t):
            """변 a → b를 안으로 t만큼 옮긴 (지나는 점, 방향)."""
            d, long = _side(a, b), math.dist(a[:2], b[:2])
            d = d[0] / long, d[1] / long
            return (a[0] - way * d[1] * t, a[1] + way * d[0] * t), d

        def meet(one, two):
            (a, e), (b, f) = one, two
            s = ((b[0] - a[0]) * f[1] - (b[1] - a[1]) * f[0]) / (e[0] * f[1] - e[1] * f[0])
            return a[0] + s * e[0], a[1] + s * e[1]

        spots = self._corners(ref)
        bends = [way * _turn(_side(spots[i - 1][0], v), _side(v, spots[(i + 1) % len(spots)][0])) for i, (v, _) in enumerate(spots)]
        tips = [(ks, t > 0) for (_, ks), t in zip(spots, bends) if abs(t) > BENT and any(ref[k][2] for k in ks)]      # [(그 모서리에 모인 점의 번호, 볼록한가)]
        lines = {w: [[q[:2] for q in _flatten(c)] for c in v] for w, v in cs.items()}
        thick = {w: 2 * abs(abs(_turning(v[0])) - abs(_turning(v[1]))) / sum(math.dist(p, q) for c in v for p, q in zip(c, c[1:] + c[:1])) for w, v in lines.items()}
        holes = {}
        for (w, r), c in form.items():
            t, row = thick[w], []
            for (tip, convex), (after, _) in zip(tips, tips[1:] + tips[:1]):
                chain = [c[(tip[-1] + i) % n] for i in range((after[0] - tip[-1]) % n + 1)]      # 이 모서리의 끝 점에서 다음 모서리의 첫 점까지
                before = c[(tip[0] - 1) % n]
                one, two = inward(before, c[tip[0]], t), inward(chain[0], chain[1], t)
                V, bend = meet(one, two), abs(_turn(one[1], two[1]))
                if convex:
                    O = meet((before[:2], one[1]), (chain[0][:2], two[1]))
                    x = math.dist(O, c[tip[0]][:2])
                    k = max(x - t * math.tan(bend / 2), x * LEAST) / x if r else 0      # 두께 ÷ tan(내각의 반)만큼 덜 둥글다
                    row += [(V[0] + (c[i][0] - O[0]) * k, V[1] + (c[i][1] - O[1]) * k, c[i][2]) for i in tip]
                else:                # 파인 점에서 두께만큼 떨어진 호가 된다(각진 마스터에서는 V에 모인다)
                    long, h = math.dist(before[:2], c[tip[0]][:2]), 4 / 3 * math.tan(bend / 4) / math.tan(bend / 2)
                    ends = (one[0][0] + long * one[1][0], one[0][1] + long * one[1][1]), two[0]
                    a, b = ((V[0] + (q[0] - V[0]) * r / 100, V[1] + (q[1] - V[1]) * r / 100) for q in ends)
                    p, q = ((e[0] + (V[0] - e[0]) * h, e[1] + (V[1] - e[1]) * h) for e in (a, b))
                    row += [(*ends[0], True), (*a, True), (*p, False), (*q, False), (*b, True), (*ends[1], True)]
                edges = [inward(p, q, t) for p, q in zip(chain, chain[1:])]
                row += [(*(f[0] if abs(_turn(e[1], f[1])) < math.radians(2) else meet(e, f)), q[2]) for e, f, q in zip(edges, edges[1:], chain[1:-1])]
            holes[w, r] = row[::-1]
        pts = [{k: [(otRound(x), otRound(y)) for x, y, _ in c] for k, c in f.items()} for f in (form, holes)]
        on, name = [[int(o) for *_, o in f[NODES[0]]] for f in (form, holes)], next(chr(c) for c, g in sorted(self.gauge.allo.getBestCmap().items()) if g == pair)
        big = sorted(range(2), key=lambda i: -abs(_turning(lines[400][i])))
        return [({w: lines[w][i] for w in lines}, name, p, o, Gauge.box([cs[400][i]]), None) for i, p, o in zip(big, pts, on)]

    def points(self, P, shape):
        """Allo의 도형을 다각형 P의 상자에 맞춘 점 {마스터: [(x, y) …]}와 on/off. 윤곽의 방향은 P를 따른다."""
        Q, forms = shape[2:4]
        out, flip = {}, (_turning(P[400]) > 0) != (_turning(Q[400]) > 0)
        for (w, r), c in forms.items():
            (x0, y0, x1, y1), (u0, v0, u1, v1) = Gauge.box([Q[w]]), Gauge.box([P[w]])
            pts = [(otRound(u0 + (x - x0) * (u1 - u0) / (x1 - x0)), otRound(v0 + (y - y0) * (v1 - v0) / (y1 - y0))) for x, y, _ in c]
            out[w, r] = pts[::-1] if flip else pts
        on = [int(o) for *_, o in forms[NODES[0]]]
        return out, on[::-1] if flip else on

    def fill(self, found, results):
        """results(make_glyph의 결과)에서 면의 윤곽을 Allo의 도형으로 바꾼다. 반환: {점이 있는 그림의 이름: 그 점을 둥근 짝으로 둔 결과}(dot_twins)."""
        soft = {}
        for name, solids in found.items():
            r, results[name] = results[name], self._swap(results[name], solids, name)
            if any(s[5] for s in solids):
                soft[name] = self._swap(r, [(*s[:2], *(s[5] or s[2:4]), *s[4:]) for s in solids], name)
        return soft

    def _swap(self, r, solids, name):
        """결과 하나의 윤곽을 바꾼 것. 어느 윤곽이 그 면인지는 둥근 정도 0의 모양으로 안다."""
        for P, _, pts, on, dot, _ in solids:
            box = dot or Gauge.box([P[400]])
            a, hit = 0, []
            sharp = result_at(r, {"ROND": -1})
            for i, e in enumerate(r["ends"]):
                c = sharp[a:e + 1]
                if (dot or len(_pivots(c)) == len(P[400])) and max(abs(x - y) for x, y in zip(Gauge.box([c]), box)) <= 2:
                    hit.append((a, e + 1))
                a = e + 1
            assert len(hit) == 1, (name, box, hit)
            a, b = hit[0]
            if dot and (_turning(sharp[a:b]) > 0) != (_turning(pts[NODES[0]]) > 0):      # 검은 도형 속의 흰 점은 거꾸로 돈다
                pts, on = {q: v[::-1] for q, v in pts.items()}, on[::-1]
            r = swapped(r, a, b, pts, on)
        return r

    def settle(self, plan, items, results, least=0.005):
        """상자를 Allo의 짝에 맞춘 도형(plan.pair)이 둥글린 뒤에도 짝과 같은 상자에 들게 한다. 각진 모양에서만 맞추면, 모서리를 깎는 비율이 짝과 다른 도형(♡의 아래 끝)은
        둥글수록 짝보다 짧아진다. 마스터마다 상자를 짝의 상자로 늘인다(least보다 적게 다르면 그대로). 반환: [(이름, 가장 크게 늘인 비율) …]."""
        out, model, nodes = [], self._model(tuple(NODES)), NODES
        key = lambda sup: tuple(sorted(sup.items()))
        for name, src, g, *_ in items:
            if src != "la" or g not in plan.pair or name not in results:      # 원본의 크기를 지키는 그림(lk: 글자를 둘러싸는 ⃞)은 짝에 맞춘 것이 아니다
                continue
            r, moves, most = dict(results[name]), [], 1.0
            for w, d in nodes:
                pts, start, cs = result_at(r, {"wght": (w > 400) - (w < 400), "ROND": (d - 50) / 50}), 0, []
                for e in r["ends"]:
                    cs.append([(*p, on & 1) for p, on in zip(pts[start:e + 1], r["flags"][start:e + 1])])
                    start = e + 1
                u, b = Gauge.bounds(cs), Gauge.bounds(Gauge.contours(self.sets[w, d], plan.pair[g])[0])
                kx, ky = ((b[i + 2] - b[i]) / (u[i + 2] - u[i]) if d else 1.0 for i in (0, 1))
                most = max(most, kx, ky, key=lambda v: abs(v - 1))
                moves.append(GlyphCoordinates([((b[0] + b[2]) / 2 + (x - (u[0] + u[2]) / 2) * kx - x, (b[1] + b[3]) / 2 + (y - (u[1] + u[3]) / 2) * ky - y) if d else (0, 0) for x, y in pts]))
            if abs(most - 1) <= least:
                continue
            assert abs(most - 1) < 0.1, (name, most)                          # 모서리를 깎아 줄어드는 몫은 몇 %를 넘지 않는다
            deltas, base = model.getDeltas(moves), [tuple(p) for p in r["coords"]] + [(0, 0)] * 4
            rows = {key(sup): (sup, iup_delta(list(v), base, list(r["ends"])) if None in v else list(v)) for sup, v in r["tuples"]}
            for sup, v in zip(model.supports[1:], deltas[1:]):
                old = rows.get(key(sup), (sup, [(0, 0)] * len(base)))[1]
                rows[key(sup)] = sup, [(otRound(a[0] + b[0]), otRound(a[1] + b[1])) for a, b in zip(old, [*v, *[(0, 0)] * 4])]
            r["coords"] = [(otRound(p[0] + q[0]), otRound(p[1] + q[1])) for p, q in zip(r["coords"], deltas[0])]
            r["tuples"] = [t for t in rows.values() if any(tuple(p) != (0, 0) for p in t[1])]
            ys = [y for w, d in nodes for _, y in result_at(r, {"wght": (w > 400) - (w < 400), "ROND": (d - 50) / 50})]
            r["ymin"], r["ymax"], results[name] = min(r["ymin"], *ys), max(r["ymax"], *ys), r
            out.append((name, most))
        return out


# ── 둥근 점의 짝(ss05) ──
def copied(font, name, new):
    """글리프 name과 모양 · 폭 · 갈래가 같은 글리프 new를 글꼴의 끝에 더한다. 반환: 그 이름."""
    order, glyf, hvar, gdef = font.getGlyphOrder(), font["glyf"], font["HVAR"].table.AdvWidthMap.mapping, font["GDEF"].table.GlyphClassDef.classDefs
    assert new not in glyf.glyphs, new
    order.append(new)
    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    glyf.glyphs[new], font["hmtx"].metrics[new], hvar[new] = copy.deepcopy(glyf[name]), font["hmtx"].metrics[name], hvar[name]
    font["gvar"].variations[new] = copy.deepcopy(font["gvar"].variations.get(name, []))
    if name in gdef:
        gdef[new] = gdef[name]
    return new


def carve(font, plan):
    """Plan.carved의 글자를 Allo의 그 글자에서 윤곽만 덜어 낸 것으로 바꾼다: 모든 축에서 그림 · 자리 · 폭이 Allo의 그 글자와 같다. 반환: [(우리 이름, Allo 글리프) …]."""
    glyf, var, hmtx, wide_, out = font["glyf"], font["gvar"].variations, font["hmtx"].metrics, font["HVAR"].table.AdvWidthMap.mapping, []
    for name, _, g, _, _ in plan.items:
        if g not in plan.carved:
            continue
        a, order = plan.carved[g]
        q, start = glyf[a], [0] + [e + 1 for e in glyf[a].endPtsOfContours]
        idx = [j for i in order for j in range(start[i], start[i + 1])]
        new = copy.deepcopy(q)
        new.numberOfContours, new.endPtsOfContours = len(order), [sum(start[k + 1] - start[k] for k in order[:n + 1]) - 1 for n in range(len(order))]
        new.coordinates, new.flags = GlyphCoordinates([q.coordinates[j] for j in idx]), type(q.flags)(q.flags[j] for j in idx)
        new.recalcBounds(glyf)
        glyf[name] = new
        var[name] = [TupleVariation(dict(v.axes), [v.coordinates[j] for j in idx] + list(v.coordinates[-4:])) for v in var.get(a, ())]
        hmtx[name], wide_[name] = (hmtx[a][0], new.xMin), wide_[a]
        out.append((name, a))
    return out


def dot_twins(font, soft):
    """점을 Allo의 점으로 바꾼 그림(ʝ · ‽)마다 그 점이 둥근 짝을 더한다. 둥근 정도 50부터는 본디 글리프와 똑같다. 그 뒤에 하는 일(follow_ends · follow_opsz · follow_ronds)은 짝에도 한다.
    soft: Solids.fill의 결과. 반환: {글리프: 짝}."""
    out, var = {}, font["gvar"].variations
    for name, r in soft.items():
        g = font["glyf"][name]
        here = [(x, y, f & 1) for (x, y), f in zip(g.coordinates, g.flags)], list(g.endPtsOfContours)
        assert here == ([(x, y, f & 1) for (x, y), f in zip(r["coords"], r["flags"])], list(r["ends"])), f"{name}: Allo의 둥근 점이 기본 둥근 정도에서 보통 점과 다르다"
        new = out[name] = copied(font, name, name + ROUND)
        var[new] = [TupleVariation(sup, list(d)) for sup, d in r["tuples"]]
    return out


def round_twins(font, names, joins, known):
    """names(만든 차례) 가운데 둥근 짝이 있는 부품을 쓰는 합성 글자(ṁ · ： · 한글 높이로 옮긴 부호)마다 부품만 그 짝으로 바꾼 글리프를 더한다. 자리 · 폭은 그대로다.
    joins: add_composites의 결과: 짝에도 같은 것을 적는다. known: {글리프: 짝}(Allo의 것과 앞서 만든 것). 반환: {글리프: 짝}."""
    out, glyf = {}, font["glyf"]
    for name in names:
        parts = [c.glyphName for c in glyf[name].components] if glyf[name].isComposite() and name not in known else []
        to = [known.get(p) or out.get(p) or p for p in parts]
        if to == parts:
            continue
        new = out[name] = copied(font, name, name + ROUND)
        for c, o in zip(glyf[new].components, to):
            c.glyphName = o
        if name in joins:
            joins[new] = joins[name]
    return out


def result_at(r, loc):
    """make_glyph 결과 r의 점을 정규화 좌표 loc에서 낸 것."""
    base = [tuple(p) for p in r["coords"]] + [(0, 0)] * 4
    out = [list(p) for p in base]
    for sup, d in r["tuples"]:
        k = supportScalar(loc, sup)
        if k:
            for p, (dx, dy) in zip(out, iup_delta(list(d), base, list(r["ends"])) if None in d else d):
                p[0] += k * dx
                p[1] += k * dy
    return [tuple(p) for p in out[:-4]]


# ── 글꼴의 여러 자리에서 재기 ──
class VarRows:
    """변화 자료(ItemVariationStore)에 줄을 더한다. 같은 영역들을 쓰는 줄끼리 한 묶음에 담고 같은 줄은 하나만 둔다."""

    def __init__(self, store, tags):
        """store: HVAR · GDEF의 VarStore, tags: 축의 차례."""
        self.store, self.tags, self._region, self._data = store, tags, {}, {}

    def region(self, sup):
        key = tuple(sorted(sup.items()))
        if key not in self._region:
            reg = ot.VarRegion()
            reg.VarRegionAxis = []
            for t in self.tags:
                ra = ot.VarRegionAxis()
                ra.StartCoord, ra.PeakCoord, ra.EndCoord = sup.get(t, (0, 0, 0))
                reg.VarRegionAxis.append(ra)
            regs = self.store.VarRegionList
            regs.Region.append(reg)
            regs.RegionCount = len(regs.Region)
            self._region[key] = regs.RegionCount - 1
        return self._region[key]

    def add(self, tvs):
        """tvs: [(영역, (델타,)) …]: 비면 안 된다. 반환: 줄 번호(묶음 번호 × 65536 + 묶음 안의 차례)."""
        regs, row = tuple(self.region(sup) for sup, _ in tvs), tuple(d[0] for _, d in tvs)
        if regs not in self._data:
            vd = ot.VarData()
            vd.VarRegionIndex, vd.VarRegionCount, vd.Item, vd.ItemCount, vd.NumShorts = list(regs), len(regs), [], 0, 0
            self.store.VarData.append(vd)
            self.store.VarDataCount = len(self.store.VarData)
            self._data[regs] = self.store.VarDataCount - 1, {}
        outer, seen = self._data[regs]
        if row not in seen:
            vd = self.store.VarData[outer]
            seen[row] = len(vd.Item)
            vd.Item.append(list(row))
            vd.ItemCount = len(vd.Item)
            assert all(abs(v) < 0x8000 for v in row)
            vd.NumShorts = max(vd.NumShorts, 1 + max((i for i, v in enumerate(row) if not -128 <= v < 128), default=-1))      # calculateNumShorts와 같은 값: 줄마다 묶음 전체를 다시 훑지 않는다
        return (outer << 16) | seen[row]


class Filled(dict):
    """없는 열쇠를 처음 찾을 때 make(열쇠)로 채우는 사전."""

    def __init__(self, make):
        super().__init__()
        self.make = make

    def __missing__(self, k):
        self[k] = self.make(k)
        return self[k]

    def __bool__(self):
        raise TypeError("찾을 때 채우는 사전이다. 비었는지로 묻지 않고 있는지(None이 아닌지)로 묻는다")


class Bench:
    """가변 글꼴을 Allo의 마스터 자리 16곳(굵기 × 시각 크기)에서 잰다. 자리에 따라 달라지는 값을 가변 자료로 바꾼다.
    Allo의 글자 가운데 89개(A · V · k · Ж …)는 폭이 둥근 정도도 따른다. 그런 글자가 든 것은 둥근 정도의 두 끝(bent)에서도 잰다. 그 자리는 (굵기, 시각 크기, 둥근 정도)로 적는다."""

    def __init__(self, font):
        self.font = font
        self.spots = [(w, o) for w in WEIGHTS for o in OPSZ]
        self.spots.sort(key=lambda s: s != HOME)
        self.bent = [(*s, r) for s in self.spots for r in (0, 100)]
        axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes}
        assert (axes["wght"][1], axes["opsz"][1]) == HOME and axes["ROND"] == (0, 50, 100)
        seg = font["avar"].segments if "avar" in font else {}
        self._wght, self._bend = axes["wght"], seg.get("wght") or {-1: -1, 0: 0, 1: 1}

        def norm(tag, v):
            n = piecewiseLinearMap(normalizeValue(v, axes[tag]), seg.get(tag) or {-1: -1, 0: 0, 1: 1})
            return fixedToFloat(floatToFixed(n, 14), 14)

        self.norm = {s: {t: norm(t, v) for t, v in zip(("wght", "opsz", "ROND"), s)} for s in self.spots + self.bent}
        self.model, self.round = (VariationModel([{t: v for t, v in self.norm[s].items() if v} for s in at], axisOrder=["wght", "opsz", "ROND"]) for at in (self.spots, self.spots + self.bent))
        self.sets = Filled(lambda s: font.getGlyphSet(location=dict(zip(("wght", "opsz", "ROND"), (*s, axes["ROND"][1]))), normalized=False))      # 자리마다의 글리프 묶음. 마스터가 아닌 굵기도 찾을 때 만든다
        self._box, self._bends, self._slide, self._edge = {}, {}, {}, {}
        self._rows = VarRows(font["HVAR"].table.VarStore, [a.axisTag for a in font["fvar"].axes])

    def box(self, g, s):
        if (g, s) not in self._box:
            bp = BoundsPen(self.sets[s])
            self.sets[s][g].draw(bp)
            self._box[g, s] = bp.bounds or (0, 0, 0, 0)
        return self._box[g, s]

    def adv(self, g, s):
        return self.sets[s][g].width

    def edge(self, g, s):
        """글리프의 테두리(edges)."""
        if (g, s) not in self._edge:
            self._edge[g, s] = edges(*Gauge.contours(self.sets[s], g))
        return self._edge[g, s]

    def parts(self, g, s):
        rp = RecordingPen()
        self.sets[s][g].draw(rp)
        return [(v[0], v[1]) for op, v in rp.value if op == "addComponent"]

    def follows(self, g):
        """글리프 g의 폭이 둥근 정도를 따르는가."""
        if g not in self._bends:
            self._bends[g] = any(abs(self.adv(g, (w, HOME[1], r)) - self.adv(g, (w, HOME[1]))) > 0.5 for w in WEIGHTS for r in (0, 100))
        return self._bends[g]

    def slide(self, g, s):
        """둥근 정도가 기본값에서 자리 s의 값으로 바뀔 때 글리프 g의 획이 옆으로 밀리는 만큼. 가로로 훑은 선이 윤곽과 만나는 자리들이 옮겨 간 것의 가운데 값이다.
        Allo가 제 합성 글자(Á · Ý …)의 표식을 옮긴 만큼과 같다."""
        if len(s) < 3 or not self.follows(g):
            return 0
        if (g, s) not in self._slide:
            self._slide[g, s] = slid(outline(self.sets[s[:2]], g), outline(self.sets[s], g))
        return self._slide[g, s]

    def forget(self, name):
        """그림 name의 점을 옮긴 뒤에, 재어 둔 값을 버린다."""
        for memo in (self._box, self._edge, self._slide):
            for k in [k for k in memo if k[0] == name]:
                del memo[k]

    def knots(self, name):
        """그림 name의 변화량이 굵기 축에서 따로 가진 마디(엔진이 사이 굵기의 모양을 지키려고 둔 것)들 [(정규화한 값, 굵기) …]."""
        known, out = {self.norm[s]["wght"] for s in self.spots}, []
        for v in sorted({t.axes["wght"][1] for t in self.font["gvar"].variations.get(name, ()) if "wght" in t.axes}):
            if min(abs(v - k) for k in known) > 1e-3:
                lo, mid, hi, back = *self._wght, {b: a for a, b in self._bend.items()}
                u = piecewiseLinearMap(v, back)
                out.append((v, round(mid + u * (hi - mid if u > 0 else mid - lo), 4)))
        return out

    def knot(self, w):
        """굵기 w에 마디를 둘 때의 (정규화한 값, 굵기)."""
        return fixedToFloat(floatToFixed(piecewiseLinearMap(normalizeValue(w, self._wght), self._bend), 14), 14), w

    def between(self, own):
        """굵기 넷 말고 따로 둔 마디(knots)마다 (굵기, 이웃한 마디 사이의 영역, 그 앞뒤의 굵기: 넷 가운데 둘, 그 둘 사이의 비율). 마디에서 잰 것과 네 굵기에서 섞인 것의 차이는 이 영역에만 싣는다."""
        line, out = sorted([(self.norm[w, HOME[1]]["wght"], w) for w in WEIGHTS] + own), []
        for (lo, _), (v, w), (hi, _) in zip(line, line[1:], line[2:]):
            if (v, w) in own:
                (a, wa), (b, wb) = max(q for q in line if q[0] < v and q not in own), min(q for q in line if q[0] > v and q not in own)
                out.append((w, (lo, v, hi), wa, wb, (v - a) / (b - a)))
        return out

    def tuples(self, values):
        """values: {자리: [값 …]}(16곳, 또는 둥근 정도의 두 끝까지 48곳) → (기본 자리의 정수 값, [(영역, 정수 델타 …)]). 델타가 모두 0인 영역은 뺀다."""
        spots, model = (self.spots, self.model) if len(values) == len(self.spots) else (self.spots + self.bent, self.round)
        cols = [model.getDeltas([values[s][i] for s in spots], round=otRound) for i in range(len(values[HOME]))]
        order = model.supports
        base = [c[0] for c in cols]
        return base, [(order[k], [c[k] for c in cols]) for k in range(1, len(order)) if any(c[k] for c in cols)]

    def width(self, name, advs):
        """폭을 hmtx · HVAR에 싣고 gvar의 폭 점에 넣을 델타 {영역: 델타}를 낸다. advs: {자리: 폭}."""
        assert min(advs.values()) > -0.5, f"{name}: 폭이 음수다 {min(advs.values())}"
        (base,), tvs = self.tuples({s: [v] for s, v in advs.items()})
        self.font["HVAR"].table.AdvWidthMap.mapping[name] = self._rows.add(tvs or [(self.model.supports[1], (0,))])
        return base, tvs


def slid(a, b):
    """같은 글리프의 두 윤곽 a → b([[(x, y) …] …], 곡선을 편 것)에서 획이 통째로 옆으로 옮겨진 만큼. 가로로 훑은 선이 윤곽과 만나는 자리들이 옮겨 간 것의 가운데 값이라, 끝이 둥글어진 것은 세지 않는다."""
    ys, moved = [y for c in a for _, y in c], []
    for k in range(15, 90, 5) if ys else ():
        y = min(ys) + (max(ys) - min(ys)) * k / 100 + 0.37
        p, q = ([x for span in scan(c, y) for x in span] for c in (a, b))
        if len(p) == len(q):
            moved += [v - u for u, v in zip(p, q)]
    return statistics.median(moved) if moved else 0


# ── 라틴 크기의 낱글자가 시각 크기(opsz)를 따르게 ──
DIP = 24             # Allo의 o가 밑줄 아래로 넘치는 만큼
STILL = 24           # 소문자 높이의 봉우리는 마스터 셋에서 이만큼(단위) 안의 같은 높이에 있다(실측 22까지. 그런 봉우리가 아닌 ƛ은 26)


def crests(c, least=0):
    """윤곽 c([(x, y, …) …])에서 위로 볼록한 끝과 평평한 위 변의 높이들. least를 주면 가로로 그만큼 긴 평평한 위 변만."""
    P = _pivots(c)
    n, out = len(P), []
    for i in range(n):
        if P[i][1] > P[i - 1][1]:
            j = i
            while j - i < n and P[(j + 1) % n][1] == P[i][1]:
                j += 1
            if P[(j + 1) % n][1] < P[i][1] and abs(P[j % n][0] - P[i][0]) >= least:
                out.append(P[i][1])
    return out


def follow_opsz(font, bench, items, flat, seats, same=None, twins=None):
    """latin 묶음의 낱그림 가운데 글자(유니코드 일반 범주 L)가 쓰는 그림을 Allo의 o · O(다른 모양이면 그 바탕 글자)가 바뀌는 만큼 바꾼다.
    굵기: Allo의 대문자는 시각 크기가 커지면 기둥이 가늘어진다. 새 대문자는 폭을 맞춘 뒤의 기둥이 그 자리의 H와 같아지는 굵기의 그림을 쓴다(lighter). 소문자는 폭이 줄며(o) 기둥도 Allo의 n만큼 가늘어진다.
    가로: 잉크 폭은 비율로, 옆 여백은 같은 양만큼. 여백이 줄 때 그 글자(o · O)보다 여백이 좁은 쪽은 좁은 만큼 덜 줄인다: Allo의 π · x · A도 그렇고, 같은 양을 빼면 옆 글자와 겹친다.
    세로: 소문자의 평평한 위 끝(flat, 글꼴 단위)은 Allo의 z의 위 끝이 내려가는 만큼 내리고 그 아래는 비율로 줄인다. 그 위로 둥글게 넘친 만큼(ε)은 Allo의 o가 넘치는 만큼 커진다.
    밑줄 · p의 다리 · 대문자 높이에서 넘친 만큼도 o(대문자는 O)가 넘치는 비율로 달라진다. 획의 끝이 둥글어지며 나간 만큼도 넘친 것이다: Allo의 l의 밑은 굵기 100에서 20 → 11단위로 줄고, H의 위는 굵기 400에서 17 → 21단위로 는다.
    소문자 높이에 맞춘 데(봉우리)도 없고 위 끝도 그 언저리가 아닌 글자(λ · δ · ɭ)는 세로로 바꾸지 않는다: Allo의 θ · ß · ð도 그렇다.
    소문자 높이보다 위에서 곧은 기둥을 지나는 가로줄(ẝ · ѣ · ỻ)은 통째로 옮긴다: 소문자 높이가 옮겨지는 만큼과 기둥 끝이 옮겨지는 만큼의 사이로. Allo의 đ · ħ의 줄이 그렇다.
    위로 뻗은 획은 두께와 갈고리의 모양이 달라지지 않게 끝을 통째로 옮긴다: Allo의 l · t · f와 같은 높이에서 끝나는 것은 그 글자의 끝이 옮겨지는 만큼, 다른 것은 소문자 높이와 대문자 높이 사이의
    자리만큼. 글자 위에 떨어져 있는 점과 기호는 Allo의 i의 점이 달라지는 대로, 또는 소문자 위의 붙임점이 옮겨지는 만큼 모양 그대로 옮긴다.
    얼마나 바뀌는지는 점이 그 둥근 정도에서 있는 자리로 정한다: 각진 글자에서는 모서리에 모인 점들이, 둥근 글자에서는 둥근 머리가 시작되는 자리에 모인 점들이 함께 움직여 가시도 턱도 돋지 않는다.
    가로로 잘린 획의 끝(ε의 팔)은 둥근 머리를 통째로 옮긴다: 높이마다 비율로 줄이면 머리가 납작해진다. 엔진이 따로 둔 굵기의 마디(ʂ의 700)에서도 재어, 네 굵기에서 섞인 것과의 차이를 따로 싣는다.
    어느 획에 드는 점인지와 획의 높이는 각진 모양에서 본다. 그래서 획의 끝을 줄이는 일(follow_ends)보다 뒤에 부른다.
    items: Plan.letters와 Small.opsz의 결과(넷째 값은 밑줄과 소문자 높이를 재는 (Allo 글리프, 옮김): 없으면 밑줄 0과 flat). seats: Allo의 붙임점(Seats).
    same: {우리 이름: Allo 글리프}: 폭을 바탕 글자와 똑같이 둘 것(그림은 폭의 가운데에서 벗어난 만큼을 지킨다). twins: {글리프: 점이 둥근 짝}: 짝도 같은 식으로 옮긴다."""
    from shapecheck import fatten, union_of

    cm, glyf, gvar = font.getBestCmap(), font["glyf"], font["gvar"]
    lo, up = cm[ord("o")], cm[ord("O")]
    tops = Filled(lambda s: {c: bench.box(cm[ord(c)], (*s, 0))[3] for c in "zoltfHO"})      # 소문자의 평평한 위 끝과 둥근 위 끝, 위로 뻗은 본, 대문자
    usual = Filled(lambda s: (0, flat + tops[s]["z"] - tops[s[0], HOME[1]]["z"]))
    width = lambda g, s: (lambda b: b[2] - b[0])(bench.box(g, (*s, 0)))
    stem = Filled(lambda s: (lambda q: q[1] - q[0])(scan(outline(bench.sets[(*s, 0)], cm[ord("H")]), tops[s]["H"] / 4 + 0.37)[0]))      # H의 기둥
    dots = [cm[ord("i")], round_map(font).get(cm[ord("i")], cm[ord("i")])]      # Allo의 i와, 점이 둥근 짝
    tittle = Filled(lambda k: (lambda cs: Gauge.box([cs[Solids._upper(cs)]]))(Gauge.contours(bench.sets[k[1] if k[2] == 50 else (*k[1], k[2])], dots[k[0]])[0]))      # {(점이 둥근 짝인가, 자리, 둥근 정도): 점의 상자}: 둥근 점은 시각 크기에 따라 달라지는 만큼이 네모난 점과 다르다
    near = sorted({bench.norm[HOME[0], o]["opsz"] for o in OPSZ})
    region = {o: tuple(near[max(0, min(len(near) - 1, near.index(bench.norm[HOME[0], o]["opsz"]) + k))] for k in (-1, 0, 1)) for o in OPSZ}      # 시각 크기 하나에서만 온전히 실리는 영역
    done = []

    def lighter(k):
        """대문자(숫자)의 그림을 자리 s에서 어느 굵기의 것으로 쓸지. k: (폭의 본, s). Allo의 대문자는 시각 크기가 커지면 기둥이 가늘어진다(굵기 400의 H는 시각 크기 14 → 32에서 188 → 175단위). 폭만 O를 따라 3% 늘리면
        굵기 400에서 옆의 H보다 10% 굵어진다. 폭을 맞춘 뒤의 기둥이 그 자리의 H와 같아지는 굵기다. 가장 가늘고 굵은 글자에서는 더 갈 데가 없어 그대로다(굵기 900의 H는 416, 새 글자는 400)."""
        ref, s = k
        rows = [(w, stem[w, HOME[1]] * width(ref, s) - stem[s] * width(ref, (w, HOME[1]))) for w in range(100, 901, 100)]      # 굵기 축은 100마다 꺾인다(avar): 그 사이에서는 기둥도 폭도 곧게 바뀐다
        w = next((a + 100 * p / (p - q) for (a, p), (_, q) in zip(rows, rows[1:]) if p <= 0 < q), rows[0][0] if rows[0][1] > 0 else rows[-1][0])
        return s[0] if abs(w - s[0]) < 1 else round(w, 1)

    lighter = Filled(lighter)

    def buried(name, idx, ring):
        """획의 끝(flat_ends의 앞 두 값)의 두 귀퉁이가 네 굵기에서 모두 다른 획에 덮여 있는가: 획의 끝이 아니라 이음매다(ɖ의 꼬리와 ɠ의 갈고리가 기둥에 붙은 자리). 옆 변이 늘거나 줄 뿐이라 통째로 옮길 것이 없다."""
        g, starts = glyf[name], [0] + [e + 1 for e in glyf[name].endPtsOfContours]
        for w in WEIGHTS:
            co = _coords(bench.sets[w, HOME[1], 0], name)
            rest = [_flatten([(*co[i], g.flags[i] & 1) for i in range(a, b)]) for a, b in zip(starts, starts[1:]) if a != ring[0] and b - a > 2]
            p, q = co[idx[0]], co[idx[-1]]
            t = min(0.5, 2 / max(1, math.dist(p, q)))
            if any(sum(_winding(P, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for P in rest) == 0 for a, b in ((p, q), (q, p))):
                return False
        return True

    def like(top):
        """위 끝의 높이가 top({굵기: 높이}: 기본 시각 크기)인 획이 Allo의 l · t · f 가운데 무엇과 같은가(갈고리는 l보다 조금 높다). 없으면 None."""
        return next((c for c, more in (("l", NEAR), ("t", SAME), ("f", SAME)) if all(-SAME <= top[w] - tops[w, HOME[1]][c] <= more for w in WEIGHTS)), None)

    def along(y, s, roof=None):
        """높이 y가 자리 s에서 옮겨질 만큼: 소문자 높이는 z의 위 끝만큼, 위 끝(roof: (높이, 옮겨질 만큼): 없으면 대문자 높이와 0)은 그만큼 옮기고 사이는 비례로 정한다."""
        a, (b, t) = usual[s[0], HOME[1]][1], roof or (tops[s[0], HOME[1]]["H"], 0.0)
        u = usual[s][1] - a
        return t + (u - t) * max(0.0, min(1.0, (b - y) / (b - a)))

    def climb(top, s, r=0):
        """그 획의 끝이 자리 s에서 옮겨질 만큼. 평평한 끝이면 r에 둥근 정도를 준다: 둥글어지며 나가는 길이가 시각 크기에 따라 다르다(굵기 400의 l은 둥근 정도 100에서 12 → 23단위)."""
        c, at = like(top), lambda q: q if r == 50 else (*q, r)
        return bench.box(cm[ord(c)], at(s))[3] - bench.box(cm[ord(c)], at((s[0], HOME[1])))[3] if c else along(top[s[0]], s)

    def arcs(name, co, w, v, way, half):
        """굵기 w의 각진 모양(점 co)에서 기준선 v를 조금(2 × DIP까지) 넘는 둥근 획들 [(넘친 만큼, 왼쪽 끝, 오른쪽 끝, 기준선에서 안쪽 변까지, 어디까지 서서히 함께 옮기는가, 가장 깊은 데의 가로, 평평한 밑변으로 이어지는 쪽들)]과
        움직이지 않을 점의 번호: 기준선에서 평평하게 끝나는 획의 끝과 곧은 밑변 위에 선 점(ɶ의 e). way: 넘는 쪽(−1 아래 · 1 위), half: 글자 높이의 반."""
        ink, got, still, on = outline(bench.sets[w, HOME[1], 0], name), [], set(), glyf[name].flags
        post = width(cm[ord("l")], (w, HOME[1]))
        for a, b in zip([0] + [e + 1 for e in glyf[name].endPtsOfContours], glyf[name].endPtsOfContours):
            for i in range(a, b + 1):
                j = i + 1 if i < b else a
                if max(abs(co[i][1] - v), abs(co[j][1] - v)) <= SAME and abs(co[i][0] - co[j][0]) >= TINY:
                    left, right = sorted((co[i][0], co[j][0]))
                    still |= {k for k in range(a, b + 1) if min(math.dist(co[k], co[i]), math.dist(co[k], co[j])) <= 1 or on[i] & on[j] & 1 and left - 1 <= co[k][0] <= right + 1}
        for P in ink:
            past = [way * (y - v) > 1 for _, y in P]
            for k in (k for k in range(len(P)) if past[k] and not past[k - 1]):
                run = [P[k]]
                while past[(k + len(run)) % len(P)]:
                    run.append(P[(k + len(run)) % len(P)])
                deep, x0, x1 = max(way * (y - v) for _, y in run), min(x for x, _ in run), max(x for x, _ in run)
                if deep > 2 * DIP or x1 - x0 < TINY:
                    continue
                bands = [way * (v - (b[1] if way < 0 else b[0])) for t in (0.25, 0.4, 0.5, 0.6, 0.75) for b in scan(ink, x0 + (x1 - x0) * t + 0.37, vertical=True) if way * ((b[0] if way < 0 else b[1]) - v) > 0]
                edge, fade = max(0.0, min(bands, default=half)), half      # 기준선에서 획의 안쪽 변까지
                if edge >= half or edge > 1.5 * post:      # 기둥의 끝이 기준선을 조금 넘은 것(Ƙ · Ɣ)이나 둥근 밑에 기둥이 붙은 것(ϙ): 획의 두께가 아니라 기둥의 길이다. 넘친 끝만 옮긴다: 기둥의 다른 끝까지 옮기면 밑이 2단위 내려간다
                    edge, fade = 0.0, 2 * DIP
                low_, flat_, n = [x for x, y in run if way * (y - v) >= deep - 0.5], set(), len(P)
                for i, z in ((k - 1, -1), (k + len(run), 1)):      # 둥근 밑이 그대로 평평한 밑변으로 이어지는가(ɶ의 오른쪽)
                    for p, q in ((P[(i + z * j) % n], P[(i + z * (j + 1)) % n]) for j in range(8)):
                        if max(abs(p[1] - v), abs(q[1] - v)) > SAME:
                            break
                        if abs(q[0] - p[0]) >= TINY:
                            flat_.add(1 if q[0] > (x0 + x1) / 2 else -1)
                            break
                got.append((deep, x0, x1, edge, fade, (min(low_) + max(low_)) / 2, flat_))
        return got, still

    def swells(found, now, v, way):
        """기준선 v를 넘는 둥근 획(arcs)에 드는 점 {번호: (드는 정도 0-1, 넘친 만큼)}. now: 그 둥근 정도에서 점이 있는 자리: 각진 자리로 정하면 둥글어지며 멀리 옮겨진 귀퉁이(ʔ)가 이웃과 따로 움직인다.
        넘친 획은 안쪽 변까지 통째로 옮긴다: 바깥 변만 옮기면 가는 굵기의 둥근 밑이 48 → 36단위로 얇아진다(Allo의 o는 밑이 11단위 오를 때 안쪽 변도 11단위 올라 두께 46이 그대로다).
        옆으로는 기준선을 넘는 너비의 반만큼 더 간 데까지, 위아래로는 안쪽 변에서 글자의 가운데까지 서서히 준다. 평평한 밑변으로 이어지는 쪽의 바깥 변은 깊이에 비례해 옮긴다: 이음매가 꺾이지 않는다."""
        (rows, still), got = found, {}
        for deep, x0, x1, edge, fade, peak, flat_ in rows:
            wide = edge + deep                   # 획의 두께. 옆으로 이만큼은 온전히 함께 옮긴다: 그 획의 끝에 붙은 다른 획의 귀퉁이(ҁ의 기둥)가 덜 옮겨지면 이음매에 4단위 턱이 진다
            for i, (x, y) in enumerate(now):
                far, side = way * (v - y), max(0.0, x0 - x - wide, x - x1 - wide) / (x1 - x0) * 2
                part = max(0.0, 1 - side) * (max(0.0, 1 + (far + deep) / DIP) if far < -deep else 1.0 if far <= edge else max(0.0, (fade - far) / (fade - edge)) if edge < fade else 0.0)
                if far < 0 and any(z * (x - peak) > 0 for z in flat_):
                    part *= min(1.0, -far / deep)
                if part > got.get(i, (0.0,))[0] and i not in still:
                    got[i] = part, deep
        return got

    def together(row, now, rings, lead=()):
        """한자리에 모인 이웃 점(둥근 머리의 꼭대기)은 함께 간다: 그 가운데 위로 뻗은 획의 점(lead)이 있으면(ƈ · ʞ) 그 획을 따르고, 없으면(Ϟ의 밑) 고르게 나눈다. row: 점마다 옮길 만큼(여기서 바꾼다), now: 점이 있는 자리, rings: 윤곽마다 점의 번호."""
        for ring in rings:
            cut = [k for k in range(len(ring)) if math.dist(now[ring[k - 1]], now[ring[k]]) > 1]
            for a, z in zip(cut, cut[1:] + [c + len(ring) for c in cut[:1]]):
                same_ = [ring[k % len(ring)] for k in range(a, z)]
                rule = [row[i] for i in same_ if i in lead] or [row[i] for i in same_]
                if len(same_) > 1 and max(math.dist(row[i], rule[0]) for i in same_) > 0.01:
                    for i in same_:
                        row[i] = sum(x for x, _ in rule) / len(rule), sum(y for _, y in rule) / len(rule)

    def carry(row, now, idx, first, many, wide, d):
        """획의 끝의 머리(점의 번호 idx)를 세로로 d만큼 통째로 옮기고, 끝의 너비(wide)만큼 거슬러 가며 제 몫으로 돌아간다. row: 점마다 옮길 만큼(여기서 바꾼다), now: 점이 있는 자리, first · many: 그 윤곽의 첫 점과 점의 수."""
        for i in idx:
            row[i] = row[i][0], d
        for z, i in ((1, idx[-1]), (-1, idx[0])):
            far = 0.0
            for _ in range(many - len(idx)):
                j = first + (i - first + z) % many
                far += math.dist(now[i], now[j])
                if far >= wide or j in idx:
                    break
                row[j], i = (row[j][0], d + (row[j][1] - d) * far / wide), j

    def sections(name, lines, weights):
        """소문자의 그림을 어떻게 옮길지 (소문자 높이를 따르는가, [(꼴, 점의 번호 …, 획의 방향, {굵기: 위 끝의 높이})], 작은 글자인데 소문자 높이에 맞춘 데가 없는가). lines: 작은 글자의 {자리: (밑줄, 소문자 높이)}. 꼴: "piece" 떨어져 있는 조각 · "tittle" i의 점 · "end" 곧은 획의 끝 · "curl" 휘어 올라간 획 ·
        "bar" 기둥을 지나는 가로줄(셋째 값은 그 기둥의 위 끝, 넷째 값은 줄의 가운데 높이).
        기본 굵기에서 한 번만 정한다: 굵기마다 정하면 경계에 걸린 획이 한 굵기에서만 다르게 움직인다. weights: 높이를 적어 둘 굵기(네 굵기와 따로 둔 마디)."""
        g, at = glyf[name], {w: _coords(bench.sets[w, HOME[1], 0], name) for w in weights}
        cut = lambda co: split_contours(co, list(g.endPtsOfContours), [f & 1 for f in g.flags])
        cs, start = {w: cut(co) for w, co in at.items()}, [0] + [e + 1 for e in g.endPtsOfContours]
        big = max((_turning(_pivots(c)) for c in cs[HOME[0]]), key=abs) > 0
        line, level = None if lines is None else lines[HOME], lambda w: (usual[HOME] if lines is None else lines[w, HOME[1]])[1]
        rows = [[h - level(w) for c in cs[w] if (_turning(_pivots(c)) > 0) == big for h in crests(c) if -NEAR - 10 <= h - level(w) <= NEAR] for w in (100, 400, 900)]
        low = any(max(a, b, c) - min(a, b, c) <= STILL for a in rows[0] for b in rows[1] for c in rows[2])
        tall = bool(line) and not low
        low = low or bool(line)
        low = low or all(abs(max(p[1] for p in at[w]) - usual[HOME][1]) <= 2 * NEAR for w in WEIGHTS)      # 뾰족한 위 끝이 굵어질수록 높아지는 것(ѧ)도 소문자 높이의 글자다
        roofs, boxes = {w: max(p[1] for p in co) for w, co in at.items()}, {w: [Gauge.box([c]) for c in v] for w, v in cs.items()}
        solid = [i for i, c in enumerate(cs[HOME[0]]) if (_turning(_pivots(c)) > 0) == big]
        bars = [i for i in solid if not line and all(boxes[w][i][1] > usual[HOME][1] / 2 and boxes[w][i][3] < roofs[w] - TINY for w in WEIGHTS) and sum(boxes[HOME[0]][i][1::2]) / 2 >= usual[HOME][1]]
        shelf = lambda c, up: any(-NEAR - 10 <= up * h - usual[HOME][1] <= NEAR for h in crests([(p[0], up * p[1]) for p in c], TINY))
        # 원본이 굵기마다 높이를 조금 다르게 그린 것(ƭ · ѿ)도 평평한 위 변이면 소문자 높이에 맞춘 것이고, 가로줄의 평평한 아래 변이 소문자 높이에 얹힌 것(ѣ)도 그렇다
        low = low or any(all(shelf(cs[w][i], up) for w in (100, 400, 900)) for up, some in ((1, solid), (-1, bars)) for i in some)
        y, out, ends = (line or usual[HOME])[1] + NEAR * (0.5 if line else 1), [], []
        for i, c in enumerate(cs[HOME[0]]):
            for run, way in stretches(c, y):
                idx, top = [start[i] + j for j in run], {w: max(cs[w][i][j][1] for j in run) for w in weights}
                if len(run) < len(c):
                    out.append(("end" if way else "curl", idx, way, top))
                    ends.append((i, top)) if way and abs(way[0]) < math.sin(STEEP) else None
                elif any(meets(fatten(union_of([c]), TINY / 4), union_of([d])) for k, d in enumerate(cs[HOME[0]]) if k != i and min(p[1] for p in d) <= y):
                    out.append(("end", idx, (0.0, 1.0), top))      # 기둥 끝에 붙인 가로줄(ƃ)
                else:
                    box = {w: Gauge.box([cs[w][i]]) for w in WEIGHTS}
                    dot = not line and all(max(abs(p - q) for p, q in zip(box[w][1::2], tittle[0, (w, HOME[1]), 0][1::2])) <= 2 for w in WEIGHTS)
                    out.append(("tittle" if dot else "piece", idx, None, top))
        for i in bars:
            here = boxes[HOME[0]]
            top = next((t for k, t in ends if k not in bars and here[i][0] < here[k][2] and here[k][0] < here[i][2] and all(t[w] > boxes[w][i][3] + TINY for w in WEIGHTS)), None)
            if top:
                idx = list(range(start[i], start[i + 1]))
                out = [p for p in out if p[1][0] not in idx] + [("bar", idx, top, {w: sum(b[i][1::2]) / 2 for w, b in boxes.items()})]
        return low, out, tall

    for name, low, base, line in items:
        g = glyf[name]
        if not g.numberOfContours:
            continue
        round_, adv, both = lo if low else up, {}, list(dict.fromkeys((name, (twins or {}).get(name, name))))
        ref, own, cuts = base or round_, bench.between(bench.knots(name)), flat_ends(bench, name)
        sharp = _coords(bench.sets[(*HOME, 0)], name)
        stops = [c for c in cuts if not buried(name, *c[:2]) and math.dist(sharp[c[0][0]], sharp[c[0][-1]]) <= 1.5 * stem[HOME]]      # 보이는 획의 끝. 기둥보다 훨씬 넓은 변은 끝이 아니라 가로줄의 옆면이다(ɘ · Ə의 가로줄은 기둥의 2.8-5.8배, 획의 끝은 1.3배까지)
        weights = (*WEIGHTS, *(w for w, *_ in own))
        lines = Filled(lambda s: tuple(v + line[1] for v in bench.box(line[0], (*s, 0))[1::2])) if line else usual      # noqa: B023 이 글자를 다루는 동안만 쓴다(아래도 같다)
        refs = {**seats.refs, **{(w, o): tuple(p + (q - p) * t for p, q in zip(seats.refs[a, o], seats.refs[b, o])) for w, _, a, b, t in own for o in OPSZ}}
        low, parts, tall = sections(name, lines if line else None, weights) if low else (False, [], False)
        rings = [range(b, e + 1) for b, e in zip([0] + [e + 1 for e in g.endPtsOfContours], g.endPtsOfContours)]      # 윤곽마다 점의 번호
        at = Filled(lambda k: _coords(bench.sets[(k[1], HOME[1]) if k[2] == 50 else (k[1], HOME[1], k[2])], k[0]))      # {(글리프, 굵기, 둥근 정도): 점들}
        pts, ys, leg = {n: {} for n in both}, [y for _, y in at[name, HOME[0], 0]], bench.box(cm[ord("p")], (*HOME, 0))[1]
        feet = () if line else (0,) if -DIP - SAME <= min(ys) <= SAME else (0, leg) if -DIP - SAME <= min(ys) - leg <= SAME else ()      # 아래로 넘치는 것을 볼 기준선. 꼬리나 갈고리로 끝나는 그림은 그대로 둔다
        caps = not line and round_ == up and max(ys) <= tops[HOME]["H"] + NEAR
        zones = () if line else (*((v, -1) for v in {0, *feet}), *([(tops[HOME]["H"], 1)] if caps else ()))
        found = Filled(lambda k: arcs(name, at[name, k[0], 0], *k, (usual[HOME][1] if low else tops[HOME]["H"]) / 2))      # noqa: B023
        rolls = Filled(lambda k: [(way, swells(found[k[1], v, way], at[k], v, way)) for v, way in zones])      # noqa: B023
        span = lambda w: (lambda xs: max(xs) - min(xs))([x for x, _ in at[name, w, 0]])      # noqa: B023
        sole = round_ == up and not line and span(lighter[ref, (HOME[0], OPSZ[-1])]) < 0.97 * span(HOME[0])      # 기둥뿐인 글자(ǀ · ǁ): 너비가 곧 기둥의 굵기라, 너비를 맞추면 가는 그림이 도로 굵어진다
        for s in ((w, o) for w in weights for o in OPSZ):
            home = (s[0], HOME[1])
            h = (lighter[ref, s], HOME[1]) if round_ == up and not line else home      # 이 자리에서 쓸 그림의 굵기
            co, mine = at[name, h[0], 0], at[name, s[0], 0]
            x0, x1 = min(x for x, _ in co), max(x for x, _ in co)
            a, b = bench.box(ref, (*home, 0)), bench.box(ref, (*s, 0))
            kx = (b[2] - b[0]) / (a[2] - a[0])
            q, gone = bench.box(name, (*home, 0)), lambda now, was, mine: (now - was) * (max(0.0, min(1.0, mine / was)) if now < was and was > 0 else 1.0)
            dl, dr = gone(b[0], a[0], q[0]), gone(bench.adv(ref, s) - b[2], bench.adv(ref, home) - a[2], bench.adv(name, home) - q[2])
            (h0, hy), (s0, sy) = lines[h], lines[s]
            if tall:                              # 소문자 높이에 맞춘 데가 없는 작은 글자(ᶿ · ˀ): 위 끝은 그대로이고, 밑과 위 끝 사이는 고르게 나눈다
                hy = sy = max(y for _, y in co)
            over = 1 if line else (tops[s]["o"] - tops[s]["z"]) / (tops[h]["o"] - tops[h]["z"])

            def cover(i):
                """기본 굵기에서는 소문자 높이 아래에 있던 점 i(ƭ · ʧ의 묻힌 기둥 끝)를 이 굵기에서 덮은 획의 (위 끝, 그 끝이 옮겨질 만큼). 없으면 None."""
                for kind, idx, _, top in parts:
                    if kind in ("end", "curl") and i not in idx and min(co[j][0] for j in idx) - TINY <= co[i][0] <= max(co[j][0] for j in idx) + TINY and top[s[0]] >= co[i][1]:      # noqa: B023
                        return top[s[0]], climb(top, s)      # noqa: B023
                return None

            dip, foot = (bench.box(g_, (*s, *r))[1] / bench.box(g_, (*h, *r))[1] for g_, r in ((round_, (0,)), (cm[ord("H")], (100,))))      # 밑줄 아래로 넘치는 만큼의 비율: 둥근 밑 · 둥글어지며 나간 획의 끝
            head = (tops[s]["O"] - tops[s]["H"]) / (tops[h]["O"] - tops[h]["H"])

            def spill(d, k, reach):
                """기준선을 d만큼 넘은 점이 더 넘어갈 만큼: 넘친 만큼의 (k − 1)배. reach까지는 비례하고 그다음 reach에 걸쳐 0으로 준다: 더 멀리 있는 것은 그대로다."""
                return (k - 1) * min(d, reach) * max(0.0, min(1.0, 2 - d / reach)) if d > 0 else 0.0

            def heads(now):
                """획의 끝이 기준선에서 끝나 둥글어지며 그 밖으로 나간 머리 {그 머리에 드는 점의 번호: (쪽 −1 아래 · 1 위, 기준선을 넘은 만큼, 각진 모양에서 넘은 만큼)}. now: 그 둥근 정도의 점.
                각진 모양에서 한 기준선에 잇달아 놓인 점들이 머리 하나다. 두 옆이 기준선 안쪽에서 와야 한다(밑줄 높이에서 위로 끝나는 ƹ의 갈고리는 아니다). 꼬리나 갈고리가 있는 글자(ŋ · ɳ)도 기준선에서 끝나는 기둥은 그렇다.
                원본이 H보다 8단위 높게 그린 것(Λ · Ψ)도 대문자 높이에서 끝난 것이다(follow_ends와 같은 기준 EVEN)."""
                got = {}
                for v, way in () if line else ((0, -1), (leg, -1), (hy if low else tops[h]["H"], 1)):      # noqa: B023
                    for ring in rings:
                        on = [abs(co[i][1] - v) <= EVEN for i in ring]      # noqa: B023
                        k = next((k for k in range(len(ring)) if not on[k]), None)
                        run, from_ = [], None
                        for j in range(k, k + len(ring) + 1) if k is not None and any(on) else ():
                            i = ring[j % len(ring)]
                            if on[j % len(ring)]:
                                run.append(i)
                                continue
                            deep, sharp = (max((way * (q[i_][1] - v) for i_ in run), default=0.0) for q in (now, co))      # noqa: B023
                            if deep - sharp > SAME and max(way * (co[i_][1] - v) for i_ in (from_, i)) < 0:      # noqa: B023
                                got.update(dict.fromkeys(run, (way, deep, max(0.0, sharp))))
                            run, from_ = [], i
                return got

            def f(y, roof=None, end=None):
                """높이 y가 옮겨 갈 높이. end: 그 점이 드는 머리(heads). 획의 끝이 둥글어지며 나간 만큼은 H의 끝의 비율을 따른다(굵기 100에서 시각 크기 14 → 32에 밑은 20 → 11, 위는 17 → 12단위). 둥글게 넘친 획은 lift가 옮긴다.
                Allo는 머리를 모양 그대로 통째로 옮긴다: 나간 데만 줄이면 굵기 100의 둥근 머리가 눌려 밑이 평평해지고 양쪽에 45도짜리 모서리가 선다."""
                way, deep, sharp = end or (0, 0.0, 0.0)
                if way > 0 and low:
                    return y + sy - hy + deep * (over - 1)
                k, reach = (foot, DIP) if way < 0 else (head, NEAR)
                out = way * (spill(deep, k, reach) - spill(sharp, k, reach))
                if not low:
                    return y + out
                if y <= h0:
                    return y + s0 - h0 + out
                if y <= hy:
                    return s0 + (y - h0) * (sy - s0) / (hy - h0) + out
                edge = hy + NEAR
                if line or y <= edge:
                    return sy + (y - hy) * over
                # 기본 굵기에서는 소문자 높이 아래에 있다가 다른 굵기에서만 그 위로 나온 점(ƭ의 기둥 끝)은 위로 뻗은 획의 높이를 따른다. 두 식의 차이는 NEAR에 걸쳐 줄여, 꺾이지도 차례가 뒤집히지도 않는다
                return y + along(y, s, roof) + (sy + NEAR * over - edge - along(edge, s, roof)) * max(0.0, 1 - (y - edge) / NEAR)

            left, right = min(x for x, _ in mine), max(x for x, _ in mine)
            adv[s] = bench.adv(name, home) + dl + dr + (right - left) * (kx - 1)
            more = 0
            if same and name in same:                  # 폭은 바탕 글자의 것, 그림은 늘거나 준 폭의 가운데로
                more = (bench.adv(same[name], s) - adv[s]) / 2
                adv[s] = bench.adv(same[name], s)
            wide_ = ((x1 - x0) if sole else (right - left)) * kx
            aside, go = lambda x: left + dl - x0 + ((right - left) * kx - wide_) / 2 + (x - x0) * (wide_ / (x1 - x0) - 1) + more if h != home else dl + (x - x0) * (kx - 1) + more, {}      # noqa: B023 go: {점의 번호: (그 점의 자리 x, y, 둥근 정도) → 옮겨질 만큼 (가로, 세로)}. 없는 점은 aside와 f를 따른다
            roofs = [cover(i) if low and y > hy + NEAR else None for i, (_, y) in enumerate(co)]
            for kind, idx, way, top in parts:
                if kind == "bar":
                    t = along(top[s[0]], s, (way[s[0]], climb(way, s)))
                    go.update(dict.fromkeys(idx, lambda x, y, r, t=t: (aside(x), t)))      # noqa: B023
                elif kind == "end" and (low or line or like(top)):      # 그 밖의 끝(ϟ의 위 끝)은 f와 heads를 따른다
                    t = {r: 0.0 if line else climb(top, s, r) for r in (0, 50, 100)}
                    go.update(dict.fromkeys(idx, lambda x, y, r, t=t, k=way[0] / way[1]: (aside(x) + t[r] * k, t[r])))      # noqa: B023
                elif kind == "curl" and low:           # 휜 획은 통째로 옮기고, 늘거나 주는 것은 그 밑의 곧은 옆 변이다: 휜 데를 늘이면 획이 두꺼워진다
                    t, ring = 0.0 if line else climb(top, s), next(q for q in rings if idx[0] in q)
                    a, size, run, sharp_ = ring[0], len(ring), list(idx), at[name, HOME[0], 0]
                    ends_ = {frozenset(q) for seq, *_ in cuts for q in zip(seq, seq[1:])}
                    for k in (1, -1):                      # 곧은 옆 변이 시작되는 데까지(획의 끝을 자른 변은 옆 변이 아니다)
                        i = idx[-1 if k > 0 else 0]
                        for _ in range(size):
                            j = a + (i - a + k) % size
                            if j in run or g.flags[i] & g.flags[j] & 1 and math.dist(sharp_[i], sharp_[j]) >= TINY and frozenset((i, j)) not in ends_ or sharp_[j][1] < usual[HOME][1] / 2:
                                break
                            run.append(j)
                            i = j
                    go.update(dict.fromkeys(run, lambda x, y, _, t=t: (aside(x), t)))      # noqa: B023
                elif kind in ("piece", "tittle"):
                    box = Gauge.box([[co[i] for i in idx]])
                    mid = (box[0] + box[2]) / 2
                    if kind == "tittle":
                        for k in range(len(both)):
                            fit = {r: (a[0], a[1], (b[2] - b[0]) / (a[2] - a[0]), (b[3] - b[1]) / (a[3] - a[1]), b[1]) for r in (0, 50, 100) for a, b in [(tittle[k, h, r], tittle[k, s, r])]}
                            go.update(((k, i), lambda x, y, r, mid=mid, fit=fit: (aside(mid) + (x - mid) * (fit[r][2] - 1), fit[r][4] + (y - fit[r][1]) * fit[r][3] - y)) for i in idx)      # noqa: B023
                    else:
                        go.update(dict.fromkeys(idx, lambda x, y, _, to=(aside(mid), sy - hy if line else refs[s][0] - refs[home][0]): to))
            for k, n in enumerate(both):
                for r in (0, 50, 100):               # 굵기와 둥근 정도에 따른 변화는 이미 들어 있다. 시각 크기의 몫만 싣는다
                    there = at[n, h[0], r]
                    tip, lift = heads(there), Counter()      # lift: {점의 번호: 기준선을 둥글게 넘친 획이 덜 넘치는 만큼}
                    for way, got in rolls[n, h[0], r]:
                        for i, (part, deep) in got.items():
                            lift[i] += way * part * (spill(deep, dip, DIP) if way < 0 else spill(deep, head, NEAR))
                    row = [(go[k, i] if (k, i) in go else go[i] if i in go else lambda x, y, _, i=i: (aside(x), f(y, roofs[i], tip.get(i)) - y + lift[i]))(x, y, r) for i, (x, y) in enumerate(there)]      # noqa: B023
                    whole = []                       # 가로로 잘린 획의 끝 [(높이, 너비, 점의 번호, 윤곽의 첫 점, 점의 수, 왼쪽, 오른쪽, 옮길 만큼)]. 기준선에서 끝난 것은 heads가 옮긴다
                    for idx, (first, many), _ in stops:
                        p, q = co[idx[0]], co[idx[-1]]
                        y = (p[1] + q[1]) / 2
                        if abs(p[1] - q[1]) <= SAME and min(abs(y - v) for v in (h0, leg, hy if low or line else tops[h]["H"])) > EVEN and not any(i in go or i in tip for i in idx):
                            whole.append((y, math.dist(p, q), idx, first, many, *sorted((p[0], q[0])), f(y) - y + sum(lift[i] for i in idx) / len(idx)))
                    for y, wide, idx, first, many, a, b, _ in whole:      # 머리의 점은 모두 끝 변만큼 옮기고, 끝의 너비만큼 거슬러 가며 제 몫으로 돌아간다. 한자리에서 끝난 두 획(ʂ의 몸통과 꼬리)은 넓은 쪽과 함께 간다
                        d = max((q for q in whole if abs(q[0] - y) <= EVEN and q[5] < b and a < q[6]), key=lambda q: q[1])[-1]      # noqa: B023
                        carry(row, there, idx, first, many, wide, d)
                        was, now = (_flatten([(there[i][0] + q * row[i][0], there[i][1] + q * row[i][1], g.flags[i] & 1) for i in range(first, first + many)]) for q in (0, 1))
                        for j, ((px, py), (qx, qy)) in enumerate(zip(there, row)):      # 머리에 묻혀 있던 이웃 획의 귀퉁이(ɂ: 기둥의 위 끝 속에 든 둥근 획의 끝)가 머리보다 덜 옮겨 밖으로 드러나면, 도로 묻힐 때까지만 더 옮긴다
                            if g.flags[j] & 1 and not first <= j < first + many and abs(py - there[idx[0]][1]) <= wide and _close(was, px, py, SAME) and not _close(now, px + qx, py + qy, 1.0):
                                row[j] = qx, next((v for v in (*(qy + math.copysign(q, d - qy) for q in range(1, int(abs(d - qy)) + 1)), d) if _close(now, px + qx, py + v, 1.0)), qy)
                    together(row, there, rings, go)
                    if h != home:                    # 다른 굵기의 그림에서 옮긴 것이다: 이 굵기의 제 그림에서 잰 만큼으로 바꾼다
                        row = [(x + dx - u, y + dy - v) for (x, y), (dx, dy), (u, v) in zip(there, row, at[n, s[0], r])]
                        for idx, (first, many), _ in stops:      # 가는 그림을 섞어도 기준선에서 끝난 획은 기준선에서 끝난다: 원본은 Ѿ의 가운데 기둥을 가는 굵기에서만 반으로 줄여 그렸다
                            p, q, y = mine[idx[0]], mine[idx[-1]], sum(mine[i][1] - co[i][1] for i in (idx[0], idx[-1])) / 2
                            if abs(p[1] - q[1]) <= SAME < abs(y) and min(abs(p[1] - v) for v in (0, leg, tops[home]["H"])) <= EVEN:
                                carry(row, at[n, s[0], r], idx, first, many, math.dist(p, q), sum(row[i][1] for i in idx) / len(idx) + y)
                        together(row, at[n, s[0], r], rings)      # 이 굵기에서는 한자리에 있던 점이 가는 그림에서는 갈라져 있다(Ʋ의 갈고리: 5단위). 갈라진 채 두면 갈고리에 턱이 진다
                    pts[n][s if r == 50 else (*s, r)] = [v for q in row for v in q]
        was = {w: bench.adv(name, (w, HOME[1])) for w in WEIGHTS}
        for n in both:
            rows = {tuple(sorted(sup.items())): [sup, d, 0] for sup, d in bench.tuples({s: v for s, v in pts[n].items() if s[0] in WEIGHTS})[1]}
            for sup, (d,) in bench.tuples({s: [adv[s] - was[s[0]]] for s in bench.spots})[1]:
                rows.setdefault(tuple(sorted(sup.items())), [sup, [0] * (2 * len(g.coordinates)), 0])[2] = d
            for sup, d, wide_ in rows.values():
                assert "opsz" in sup or same and name in same, name
                gvar.variations[n].append(TupleVariation(sup, list(zip(d[::2], d[1::2])) + [(0, 0), (wide_, 0), (0, 0), (0, 0)]))
            for w, zone, a, b, t in own:             # 따로 둔 마디: 네 굵기에서 섞인 것과의 차이
                for o in (o for o in OPSZ if o != HOME[1]):
                    d0, d50, d100 = ([otRound(m - p - (q - p) * t) for m, p, q in zip(*(pts[n][(v, o) if r == 50 else (v, o, r)] for v in (w, a, b)))] for r in (0, 50, 100))
                    if max(map(abs, d0 + d50 + d100)) > 1.5:
                        for rond, d in ((None, d50), ((-1.0, -1.0, 0.0), [p - q for p, q in zip(d0, d50)]), ((0.0, 1.0, 1.0), [p - q for p, q in zip(d100, d50)])):
                            gvar.variations[n].append(TupleVariation({"wght": zone, "opsz": region[o], **({"ROND": rond} if rond else {})}, list(zip(d[::2], d[1::2])) + [(0, 0)] * 4))
            bench.width(n, {s: round(adv[s]) for s in bench.spots})
            bench.forget(n)
        done.append(name)
    return done


# ── 옆 글자와의 틈 ──
ROW, DEEP, TALL = 16, -728, 2312      # 테두리를 재는 줄의 높이(단위)와 범위. 밑줄(0)이 줄의 한가운데에 온다: 경계에 놓이면 0.02단위의 계산 오차로 닿고 안 닿고가 바뀐다
# Allo가 기호를 얹은 글자와 당긴 짝(Tö)에 두는 틈의 아래쪽 10% 값 {(굵기, 시각 크기): 단위}(실측: verify_layout.apart가 다시 잰다). 틈이 이 반보다 좁으면 부딪힌 것으로 본다
NARROWEST = {(100, 9): 210, (100, 14): 176, (100, 20): 142, (100, 32): 78, (400, 9): 150, (400, 14): 116, (400, 20): 98, (400, 32): 47,
             (600, 9): 142, (600, 14): 108, (600, 20): 89, (600, 32): 40, (900, 9): 81, (900, 14): 47, (900, 20): 45, (900, 32): 39}


def is_letter(c):
    """옆 글자와의 틈을 볼 글자인가(작은 글자 ᵇ는 뺀다)."""
    return U.category(chr(c)) in ("Lu", "Ll", "Lt", "Lo")


def edges(cs, w, k=1.0):
    """윤곽들의 (오른쪽 테두리: 위아래 두 줄까지 넓힌 것, 왼쪽 테두리, 폭, 오른쪽 여백, 왼쪽 여백). 테두리는 높이 ROW단위마다 하나다.
    두 줄까지 넓히는 것은 높이가 조금 어긋난 가는 가로줄(ŧƚ)이 위아래로 스쳐 지나가는 것도 닿은 것으로 보려는 것이다."""
    n = (TALL - DEEP) // ROW
    R, Q = [-9e3] * n, [9e3] * n
    for c in cs:
        P = [(p[0] * k, p[1] * k) for p in _flatten(c)]
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            a, b = (y0, y1) if y0 < y1 else (y1, y0)
            for i in range(max(0, int((a + 1 - DEEP) // ROW)), min(n - 1, int((b - 1 - DEEP) // ROW)) + 1):      # 경계에 닿기만 한 줄은 세지 않는다(ϼ의 가로줄 끝 −40)
                if y1 != y0:
                    x = x0 + (x1 - x0) * ((min(max(DEEP + (i + 0.5) * ROW, a), b) - y0) / (y1 - y0))
                    R[i], Q[i] = x if x > R[i] else R[i], x if x < Q[i] else Q[i]
                else:
                    R[i], Q[i] = max(R[i], x0, x1), min(Q[i], x0, x1)
    return array("f", [max(R[max(0, i - 2):i + 3]) for i in range(n)]), array("f", Q), w * k, w * k - max(R), min(Q)


def between(p, q, kern=0.0):
    """앞 글자의 테두리 p와 뒤 글자의 테두리 q(edges) 사이에서 가장 좁은 가로 틈."""
    return p[2] + kern - max(map(operator.sub, p[0], q[1]))


def closer(bench):
    """{자리: 시각 크기가 기본일 때보다 글자 사이가 좁아진 만큼}: o의 두 여백이 준 만큼이다."""
    o = bench.font.getBestCmap()[ord("o")]
    return {s: 2 * (bench.edge(o, (s[0], HOME[1]))[4] - bench.edge(o, s)[4]) for s in bench.spots}


def push(font, bench, name, go, more=None):
    """글리프의 점(합성 글자는 부품)을 옆으로 옮기고 폭을 바꾼다. go: {자리: [부품마다 옮길 만큼 …]}: 하나만 있으면 모두 그만큼, more: {자리: 폭에 더할 만큼}. 자리는 16곳이거나 둥근 정도의 두 끝까지 48곳이다."""
    glyf, gvar, hmtx = font["glyf"], font["gvar"], font["hmtx"]
    g, w0 = glyf[name], hmtx.metrics[name][0]
    many = len(g.components) if g.isComposite() else len(g.coordinates)
    base, tvs = bench.tuples(go)
    whole = lambda d: list(d) * many if len(d) == 1 else d
    rows = {tuple(sorted(sup.items())): [sup, whole(d), 0] for sup, d in tvs}
    if g.isComposite():
        for c, x in zip(g.components, whole(base)):
            c.x += x
    else:
        g.coordinates.translate((base[0], 0))
    g.recalcBounds(glyf)
    if more:
        spots = bench.spots + bench.bent if len(more) > len(bench.spots) or bench.follows(name) else bench.spots
        w0, wvs = bench.width(name, {s: round(bench.adv(name, s)) + more[s if s in more else s[:2]] for s in spots})
        for t in gvar.variations[name]:              # 폭의 변화는 HVAR과 똑같은 값으로 새로 적는다
            t.coordinates[-3] = (0, 0)
        for sup, (d,) in wvs:
            rows.setdefault(tuple(sorted(sup.items())), [sup, [0] * many, 0])[2] = d
    hmtx.metrics[name] = w0, g.xMin
    gvar.variations[name] = [t for t in gvar.variations[name] if any(p and p != (0, 0) for p in t.coordinates)] + [
        TupleVariation(sup, [(x, 0) for x in d] + [(0, 0), (wide_, 0), (0, 0), (0, 0)]) for sup, d, wide_ in rows.values()]
    bench._bends.pop(name, None)
    for memo in (bench._box, bench._edge, bench._slide):
        for k in [k for k in memo if k[0] == name]:
            del memo[k]


def afloat(contours):
    """글자의 위나 아래에 떠 있는 표식(ѯ 위의 ˇ)의 윤곽 번호: 가장 키가 큰 윤곽에서 높이가 겹치는 것을 차례로 모으고(ʡ는 둥근 획 → 기둥 → 가로줄) 남은 것."""
    ends = dict(enumerate((min(p[1] for p in c), max(p[1] for p in c)) for c in contours))
    low, high = ends.pop(max(ends, key=lambda k: ends[k][1] - ends[k][0]))
    while True:
        near = [k for k, (a, b) in ends.items() if a <= high and b >= low]
        if not near:
            return set(ends)
        for a, b in map(ends.pop, near):
            low, high = min(low, a), max(high, b)


def _askew(co, g, right, skip=()):
    """각진 모양의 점 co(차례는 글리프 g의 것)에서 글자의 맨 왼쪽(오른쪽) 끝이 대각선으로 뻗은 곧은 획의 모서리인가: 그 꼭짓점의 두 변이 모두 곧고 긴 변이 기울어 있다.
    곧은 기둥(n)은 끝이 세로 변이고, 휘어 든 끝(c · s)은 한 변이 곡선이다. skip: 보지 않을 윤곽의 번호(떠 있는 표식)."""
    rows, a = [], 0
    for k, e in enumerate(g.endPtsOfContours):
        c = []                                    # [x, y, 첫 점이 윤곽 위인가, 끝 점이 윤곽 위인가]: 한자리에 모인 점은 하나로: 원본은 Ʀ의 다리 끝을 6-14단위 깎아 두었다
        for i in range(a, e + 1):
            (x, y), on = co[i], g.flags[i] & 1
            if c and max(abs(x - c[-1][0]), abs(y - c[-1][1])) <= TINY:
                c[-1][3] = on
            else:
                c.append([x, y, on, on])
        if len(c) > 1 and max(abs(c[0][0] - c[-1][0]), abs(c[0][1] - c[-1][1])) <= TINY:
            c[0][2] = c.pop()[2]
        if k not in skip:
            rows.append(c)
        a = e + 1
    c, j = max(((c, j) for c in rows for j in range(len(c))), key=lambda t: t[0][t[1]][0] * (1 if right else -1))
    v, p, q = c[j], c[j - 1], c[(j + 1) % len(c)]
    if len(c) < 3 or min(abs(p[0] - v[0]), abs(q[0] - v[0])) <= 1 or not (p[3] and v[2] and v[3] and q[2]):
        return False
    far = max((p, q), key=lambda d: math.dist(d[:2], v[:2]))
    return STEEP <= math.atan2(abs(far[0] - v[0]), abs(far[1] - v[1])) <= math.pi / 2 - STEEP


def follow_ronds(font, bench, letters, twins, same=None):
    """대각선으로 뻗은 획의 끝(v · A · k)은 둥글어지면 안으로 들어가 옆 여백이 벌어진다. Allo는 그런 글자의 폭을 들어간 만큼 줄인다: 들어간 것의 35 %(굵기 100) · 52 %(400) · 76 %(600) · 전부(900)이고
    V · A · W · Y · v · w · y가 모두 같다(실측). 새 글자(λ · γ · Ʌ · ѧ · ӽ)도 같은 몫만큼 줄이고, 왼쪽이 들어간 만큼은 그림을 함께 옮긴다. 그대로 두면 굵기 900의 λ는 왼쪽 여백이 38 → 112단위가 된다.
    휘어 든 끝(c · s)은 Allo도 그대로 둔다. 다만 끝이 가로로 잘린 것(ε · ɜ · Ɛ)은 동그란 머리가 되며 굵기 900에서 135단위까지 들어간다 → 글자에서는 Allo의 글자가 가장 많이 벌어지는 만큼(같은 자리에서 55)을 넘는 것을 폭에서 뺀다.
    각진 모양(둥근 정도 0)은 바뀌지 않는다.
    letters: Plan.letters와 Small.opsz의 결과, twins: {글리프: 점이 둥근 짝}, same: 폭을 바탕 글자와 똑같이 둘 글자. 반환: [(글리프, 왼쪽이 가장 많이 들어간 만큼, 오른쪽)]."""
    glyf, cm, places, out = font["glyf"], font.getBestCmap(), [(w, r) for w in WEIGHTS for r in (0, 50, 100)], []
    spot = lambda w, r: (w, HOME[1]) if r == 50 else (w, HOME[1], r)
    share = {}
    for c in "vV":
        for w, r in places:
            (a, b), (p, q) = ([(bench.box(cm[ord(c)], s)[2] - bench.box(cm[ord(c)], s)[0], bench.adv(cm[ord(c)], s)) for s in (spot(w, 0), spot(w, r))])
            share[c, w, r] = (b - q) / (a - p) if a - p > 1 else 0.0
    most_ = {}                                  # {(굵기, 둥근 정도): Allo의 글자(A-z)의 한쪽 여백이 가장 많이 벌어지는 만큼}
    for w, r in places:
        rows = [(bench.box(g, s)[0], bench.adv(g, s) - bench.box(g, s)[2]) for c in range(0x41, 0x7B) if chr(c).isalpha() for g in [cm[c]] for s in (spot(w, 0), spot(w, r))]
        most_[w, r] = max(b - a for p, q in zip(rows[::2], rows[1::2]) for a, b in zip(p, q))
    codes = {g: c for c, g in cm.items() if not private(c)}

    def ends(name, s, skip):
        """글자의 왼쪽 · 오른쪽 끝. 떠 있는 표식(skip)은 뺀다."""
        if not skip:
            return bench.box(name, s)[::2]
        xs = [p[0] for k, c in enumerate(outline(bench.sets[s], name)) if k not in skip for p in c]
        return min(xs), max(xs)

    for name, low, *_ in letters:
        g = glyf[name]
        if g.numberOfContours < 1 or same and name in same:
            continue
        shapes, skip = [_coords(bench.sets[spot(w, 0)], name) for w in WEIGHTS], afloat(outline(bench.sets[HOME], name))
        slant = [any(_askew(co, g, right, skip) for co in shapes) for right in (False, True)]      # 한 굵기에서만 정하지 않는다: 가장 굵을 때에야 다리가 맨 끝에 오는 글자(χ)가 있다
        gone, rest = {}, {}
        word = U.category(chr(codes.get(name, codes.get(name.split(".")[0], 0x20))))[0] == "L"      # 숫자(3의 다른 모양)와 괄호는 Allo도 둥근 정도에 따라 폭을 바꾸지 않는다
        for w, r in places:
            a, b = (ends(name, spot(w, v), skip) for v in (0, r))
            gone[w, r] = [max(0.0, v) if ok else 0.0 for v, ok in zip((b[0] - a[0], a[1] - b[1]), slant)]
            rest[w, r] = [0.0 if ok or not word else max(0.0, v - most_[w, r]) for v, ok in zip((b[0] - a[0], a[1] - b[1]), slant)]
        most = [max(v[i] for v in gone.values()) for i in (0, 1)]
        if max(most) <= TINY:
            gone = {k: [0.0, 0.0] for k in gone}
        far = [max(v[i] for v in rest.values()) for i in (0, 1)]
        if max(far) <= SAME:
            rest = {k: [0.0, 0.0] for k in rest}
        if max(most) <= TINY and max(far) <= SAME:
            continue
        go, more = {}, {}
        for s in bench.spots + bench.bent:
            w, r = s[0], s[2] if len(s) > 2 else 50
            k = share["v" if low else "V", w, r]
            go[s], more[s] = [-k * gone[w, r][0] - rest[w, r][0]], -round(k * sum(gone[w, r]) + sum(rest[w, r]))
        for n in dict.fromkeys((name, twins.get(name, name))):
            push(font, bench, n, go, more)
        out.append((name, *map(max, most, far)))
    return out


def clear_sides(font, bench, plan, seats, weights, scale, twins, same):
    """획이 옆으로 나와 옆 글자에 닿는 글자의 여백을 넓힌다. 글자를 가로지르는 줄(ɨ · ƚ · ғ)은 원본에서도 옆의 o에 닿아 있고(굵기 400의 оғ −2단위), 큰 시각 크기에서는 글자 사이가 더 좁아 겹친다.
    커닝으로 띄우면 글자를 묶음으로 나눈 웹 글꼴에서는 듣지 않는다(카자흐어의 ғ와 о는 다른 묶음에 든다) → 여백을 넓힌다.
    - 언제: 커닝을 뺀 o · n과의 틈(대문자의 왼쪽은 O · H, 오른쪽은 O · o · n)이 16곳 × 둥근 정도 셋 가운데 한 곳에서라도 NARROWEST의 반보다 좁은 쪽. n · H는 o가 휘어 비켜난 높이의 줄(ʄ)을 본다.
      부품으로 쓴 Allo의 글자는 Allo의 여백 그대로라 보지 않고, 줄 · 빗금 · 갈고리와 통째로 그린 글자만 잰다.
    - 얼마나: 원본의 틈까지, 적어도 NARROWEST의 반까지. NARROWEST보다 넓히지는 않는다. 원본의 틈이 기본 굵기에서보다 굵은 글자에서 더 넓은 것(ǂ: 굵은 마스터만 폭이 두 배다)은 원본의 잘못이므로 기본 굵기의 틈까지만 본다.
      위아래에 얹은 기호가 나온 것(ȉ · Ἂ)은 보지 않는다: 그런 짝은 extra_layout.Gaps가 띄운다.
    이 글자를 부품으로 쓴 다른 글자의 그림은 그대로 둔다. weights · scale: 원본의 굵기 대응과 크기 비율, twins: {글리프: 점이 둥근 짝}, same: 폭을 바탕 글자와 똑같이 둘 글자.
    반환: [(글리프, 글자, 왼쪽에서 가장 많이 넓힌 만큼, 오른쪽)]."""
    glyf, cm = font["glyf"], font.getBestCmap()
    refs, shrink, letters = {c: cm[ord(c)] for c in "oOnH"}, closer(bench), {g for c, g in cm.items() if is_letter(c)} & seats.names
    ksets = {w: plan.kr.getGlyphSet(location={"wght": p}, normalized=False) for w, p in weights.items()}
    theirs = functools.lru_cache(None)(lambda g, w: edges(*Gauge.contours(ksets[w], g), scale))
    rows = [(n, g, cps, None) for n, key, g, cps, _ in plan.items if key == "la"] + [(n, g, cps, ours) for n, (g, cps, grp, ours, _) in plan.comps.items() if grp == "latin"]
    signs = {n for n, _, cps, _ in rows if cps and all(U.category(chr(c))[0] == "M" or U.category(chr(c)) == "Sk" for c in cps)} | {g for g, k in font["GDEF"].table.GlyphClassDef.classDefs.items() if k == 3}
    users = defaultdict(list)
    for n in [*plan.comps, *(twins[n] for n in plan.comps if n in twins)]:
        for c in {c.glyphName for c in glyf[n].components} if glyf[n].isComposite() else ():
            users[c].append(n)

    def added(name, root, s):
        """글자에서 Allo의 글자 · 위아래에 얹은 표식을 뺀 것(가로줄 · 빗금 · 갈고리, 통째로 그린 글자)의 테두리. root: 바탕이 된 Allo의 글리프."""
        if glyf[name].isComposite():
            ps = [(o, t) for i, (o, t) in enumerate(bench.parts(name, s)) if o not in letters and (o not in seats.names if not i else o not in signs)]
            return edges([[(x * t[0] + y * t[2] + t[4], x * t[1] + y * t[3] + t[5], on) for x, y, on in c] for o, t in ps for c in Gauge.contours(bench.sets[s], o)[0]], bench.adv(name, s))
        R, Q, *rest = bench.edge(name, s)
        if root:                                                       # 부품을 제 윤곽으로 푼 것(ӻ): 바탕 글자의 테두리와 같은 줄은 Allo의 것이다
            (r, q, *_), x = bench.edge(root, s), slid(*([_flatten(c) for c in Gauge.contours(bench.sets[s], n)[0]] for n in (root, name)))
            R, Q = array("f", [a if a > b + x + 2 else -9e3 for a, b in zip(R, r)]), array("f", [a if a < b + x - 2 else 9e3 for a, b in zip(Q, q)])
        return R, Q, *rest

    done = []
    for name, g, cps, ours in rows:
        use = cps or plan.stands.get(name) or ()
        if not use or not all(is_letter(c) for c in use) or same and name in same or bench.adv(name, HOME) <= TINY:
            continue
        up = all(U.category(chr(c)) in ("Lu", "Lt") for c in use)
        need = [{s: 0 for s in bench.spots} for _ in (0, 1)]
        for i, near in enumerate(("OH", "Oon") if up else ("on", "on")):
            room = lambda g, s, j: bench.adv(g, s) - bench.box(g, s)[2] if j else bench.box(g, s)[0]      # 상자의 여백(j = 1이면 오른쪽)
            if all(room(name, s, i) + room(refs[c], s, 1 - i) >= NARROWEST[s[:2]] / 2 - SAME for s in bench.spots + bench.bent for c in near):
                continue
            pics = {s: added(name, ours and ours[0] in seats.names and ours[0], s) for s in bench.spots + bench.bent}
            order = (lambda a, b: (b, a)) if not i else (lambda a, b: (a, b))
            for c in near:
                have = {s: min(between(*order(pics[q], bench.edge(refs[c], q))) for q in (s, (*s, 0), (*s, 100))) for s in bench.spots}
                if all(have[s] >= NARROWEST[s] / 2 - SAME for s in bench.spots):      # 이보다 조금 모자란 것은 둔다: Ɖ는 Allo의 Đ와 같은 그림이다
                    continue
                src = {w: between(*order(theirs(g, w), theirs(plan.kcm[ord(c)], w))) for w in WEIGHTS}
                src = {w: min(v, src[HOME[0]]) if w > HOME[0] else v for w, v in src.items()}
                for s in bench.spots:
                    want = min(NARROWEST[s], max(NARROWEST[s] / 2, src[s[0]] - shrink[s]))
                    need[i][s] = max(need[i][s], math.ceil(want - have[s]))
        if not any(v for side in need for v in side.values()):
            continue
        left, right = need
        for n in dict.fromkeys((name, twins.get(name, name))):
            push(font, bench, n, {s: [left[s]] for s in bench.spots}, {s: left[s] + right[s] for s in bench.spots})
            for u in users[n] if any(left.values()) else ():
                push(font, bench, u, {s: [-left[s] if c.glyphName == n else 0 for c in glyf[u].components] for s in bench.spots})
        at = seats.aside.get(name, {})                                 # 기호를 얹는 자리도 함께 간다(Seats.ground)
        seats.aside[name] = {s: at.get(s, 0) + left[s] for s in bench.spots}
        done.append((name, chr(min(use)), max(left.values()), max(right.values())))
    return done


def settle(font, bench, name, go):
    """그림 name의 점들을 자리마다 go[자리]([가로, 세로, 가로, 세로 …]: 점의 차례대로)만큼 옮긴다.
    변화량에서 비워 둔 점의 값은 이웃 점의 기본 좌표에서 셈해 낸다. 기본 좌표를 옮기면 그 값도 달라지므로 먼저 모두 채운다: 그러지 않으면 옮길 만큼이 0인 자리(둥근 정도 0)의 모양까지 바뀐다."""
    g, var = font["glyf"][name], font["gvar"].variations
    was, ends = [tuple(p) for p in g.coordinates] + [(0, 0)] * 4, list(g.endPtsOfContours)
    for t in var[name]:
        if None in t.coordinates:
            t.coordinates = [(otRound(x), otRound(y)) for x, y in iup_delta(list(t.coordinates), was, ends)]
    base, tvs = bench.tuples(go)
    for i in range(len(g.coordinates)):
        g.coordinates[i] = g.coordinates[i][0] + base[2 * i], g.coordinates[i][1] + base[2 * i + 1]
    g.recalcBounds(font["glyf"])
    font["hmtx"].metrics[name] = font["hmtx"].metrics[name][0], g.xMin
    var[name] += [TupleVariation(sup, list(zip(d[::2], d[1::2])) + [(0, 0)] * 4) for sup, d in tvs]
    bench.forget(name)


ZONES = {True: "uHl", False: "lp"}      # 획의 끝이 둥글어지며 나가는 높이(글줄의 기준선)의 본, Allo의 글자: 위 끝은 소문자(u) · 대문자(H) · l, 아래 끝은 밑줄(l) · p의 다리
EVEN = 12            # 두 글꼴에서 같은 높이로 보는 차이(원본 × 크기 비율의 소문자 1,124 : Allo 1,118, 대문자 1,498 : 1,490)
STUBBY = 0.75        # 네모 · 세모처럼 이웃한 변도 다 '끝'의 꼴인 도형에서, 획의 끝은 이웃한 변보다 이만큼은 짧다(점 ▪ · 세모 ‣는 획이 아니고, 획의 긴 옆면은 끝이 아니다)
BACK = 8             # 끝을 물릴 때 한쪽에서 거슬러 갈 수 있는 점의 수(곧은 변이나 곡선 서너 토막)
BEND = math.radians(35)      # 휜 획에서 끝을 거슬러 물릴 때 획의 방향이 이만큼 돌아가면 멈춘다: 더 가면 머리가 갈고리의 안쪽 굽이로 들어간다
SKEW = math.radians(15)      # 옆 변의 방향이 이만큼 넘게 돌아가면 둥근 머리가 비스듬한 쐐기가 된다(₶의 발 · ᾳ의 ι). 여기까지만 물리고 나머지는 머리를 눌러 줄인다
STOOP = math.radians(60)     # 옆 변이 나가는 쪽에서 이만큼 넘게 누우면 따라가지 않는다: 물러나는 것보다 옆으로 미끄러지는 것이 훨씬 크다(굵기 900의 ƽ는 18단위를 물리는 동안 146단위)
FAIR = 0.6           # 획의 머리의 귀퉁이에서 평평한 쪽이 옆 변 쪽의 이만큼은 된다. 더 짧으면 옆 변에서 곧게 오다가 끝에서 급하게 꺾인 쐐기로 보인다(Allo는 곧은 획에서 1, Є의 벌어진 끝에서 0.6)
LEAN = math.radians(5)       # 끝을 물릴 때 두 옆 변의 방향이 서로 이만큼 넘게 벌어지지 않는다: 한쪽만 누우면(Ω · Ѥ의 안쪽) 둥근 머리가 비스듬히 깎인 듯 보인다. 고르게 휜 획(갈고리)은 두 변이 함께 돌아가므로 걸리지 않는다
BENT = math.radians(20)      # 이만큼 넘게 꺾이면 모서리다
AHEAD = 4            # 획의 끝에서 이만큼(단위) 앞을 다른 획이 덮고 있으면 보이는 끝이 아니다


def _corners(pts, k, e):
    """윤곽(점 k … e−1)에서 한자리에 모인 점들과 거기서 윤곽이 도는 각 [([점의 번호 …], 각) …]: 각진 모양의 모서리."""
    out = [[k]]
    for i in range(k + 1, e):
        if math.dist(pts[i][:2], pts[out[-1][-1]][:2]) <= 1:
            out[-1].append(i)
        else:
            out.append([i])
    if len(out) > 1 and math.dist(pts[k][:2], pts[e - 1][:2]) <= 1:
        out[0] = out.pop() + out[0]
    seq = [pts[q[0]] for q in out]
    return [(q, math.remainder(math.atan2(w[1] - v[1], w[0] - v[0]) - math.atan2(v[1] - u[1], v[0] - u[0]), math.tau)) for q, u, v, w in zip(out, seq[-1:] + seq, seq, seq[1:] + seq[:1])]


def _dot(a, b):
    """각진 윤곽 a가 둥글어져 b가 될 때 네 쪽으로 모두 부푸는가(네모가 동그라미가 되는 점). 획은 끝으로만 나간다."""
    p, q = ([f(v[i] for v in c) for f in (min, max) for i in (0, 1)] for c in (a, b))
    return min(p[0] - q[0], p[1] - q[1], q[2] - p[2], q[3] - p[3]) > 1


def _strokes(bench, name, cs):
    """획의 테두리(속공간이 아닌 윤곽)가 도는 쪽 ±1과, 검은 도형 속의 흰 글자인가(❶ · 🅐: 거기서는 글자의 테두리가 도형과 거꾸로 돈다). cs: 기본 굵기의 각진 윤곽."""
    way = math.copysign(1, max((_turning(_flatten(c)) if len(c) > 2 else 0 for c in cs), key=abs))      # 바깥 윤곽이 도는 쪽
    black = len(cs) > 1 and on_black(Gauge.contours(bench.sets[(WEIGHTS[0], HOME[1], 0)], name)[0])
    return -way if black else way, black


def flat_ends(bench, name):
    """낱그림 name에서 획이 평평하게 끝난 자리 [([점의 번호 …: 차례대로], (윤곽의 첫 점, 점의 수), 윤곽이 도는 쪽)]. 기본 굵기의 각진 모양에서 찾는다: 볼록한 두 모서리 사이의 곧은 변에서 두 옆 변이 모두 안쪽으로
    물러나는 곳이다: 가로획의 옆 끝, 비스듬히 잘린 갈고리의 끝, 벌어진 Λ의 꼭대기까지. 두 변 모두 수직에서 40도 안이거나, 더 곧은 쪽만 그 안이고 다른 쪽은 STOOP 안에서 바깥으로 벌어지는 곳(가로획이 빗금과 만나는 z · 3의 끝, 1의 꼭대기), 두 변이 나란하게 STOOP 안인 곳(ᵏ의 팔)이다.
    뒤의 두 가지는 두 옆 변 가운데 긴 쪽보다 짧을 때만 끝으로 본다: 더 긴 것은 획의 옆면이다(화살촉의 빗변). 옆 변의 방향은 모서리에서 2 × SAME 넘게 떨어진 첫 점으로 잰다: 원본의 갈고리(ɓ · ƙ)에는 모서리 곁에 2-7단위짜리 토막이 남아 있다."""
    g = bench.font["glyf"][name]
    if g.numberOfContours < 1:
        return []
    cs = Gauge.contours(bench.sets[(*HOME, 0)], name)[0]
    start, out, turns = [0] + [e + 1 for e in g.endPtsOfContours], [], [_turning(_flatten(c)) if len(c) > 2 else 0 for c in cs]
    way, _ = _strokes(bench, name, cs)
    for c, first, turn in zip(cs, start, turns):
        if turn * way <= 0:                          # 속공간, 흰 글자를 품은 검은 도형
            continue
        spots, bends = map(list, zip(*_corners(c, 0, len(c))))
        m = len(spots)
        legs = [(c[p[-1]], c[q[0]]) for p, q in zip(spots, spots[1:] + spots[:1])]      # k번째 모서리에서 다음 모서리까지
        line = [p[2] and q[2] for p, q in legs]
        head = [math.atan2(q[1] - p[1], q[0] - p[0]) for p, q in legs]
        bent = [k for k in range(m) if not (line[k - 1] and line[k] and abs(math.remainder(head[k] - head[k - 1], math.tau)) < math.radians(1.5))]      # 곧은 변 위의 점은 모서리가 아니다
        found = []

        def reach(k, z):
            """k번째 모서리에서 z 쪽(−1 · 1)으로 다음 모서리(BENT 넘게 꺾인 곡선 위의 점)까지의 길이."""
            far, i = 0.0, k
            for _ in range(m - 1):                   # noqa: B023 이 자리에서만 부른다
                j = (i + z) % m      # noqa: B023
                far, i = far + math.dist(c[spots[i][0]][:2], c[spots[j][0]][:2]), j      # noqa: B023
                if c[spots[j][0]][2] and abs(bends[j]) > BENT:      # noqa: B023
                    break
            return far

        for k, e in zip(bent, bent[1:] + bent[:1]):
            on = [(k + i) % m for i in range((e - k) % m + 1)]
            if m < 3 or len(on) < 2 or not all(line[i] for i in on[:-1]):
                continue
            idx = [j for i in on for j in spots[i]]
            p, q = c[idx[0]], c[idx[-1]]
            wide, rest = math.dist(p[:2], q[:2]), m - len(on)
            u, v = (next((a for a in (c[spots[(i + z * j) % m][0]] for j in range(1, rest + 1)) if math.dist(a[:2], b[:2]) >= 2 * SAME), None) for i, z, b in ((k, -1, p), (e, 1, q)))
            if wide < TINY or not u or not v:
                continue
            lp, lq = math.dist(p[:2], u[:2]), math.dist(q[:2], v[:2])
            nx, ny = way * (q[1] - p[1]) / wide, way * (p[0] - q[0]) / wide      # 나가는 쪽
            sides = sorted((((a[0] - b[0]) * nx + (a[1] - b[1]) * ny) / l_, ((b[0] - a[0]) * (a[0] - z[0]) + (b[1] - a[1]) * (a[1] - z[1])) > 0) for a, b, z, l_ in ((p, u, q, lp), (q, v, p, lq)))      # (나가는 쪽과 나란한 정도, 바깥으로 벌어지는가): 더 누운 변이 앞이다
            along = ((p[0] - u[0]) * (q[0] - v[0]) + (p[1] - u[1]) * (q[1] - v[1])) / lp / lq      # 두 옆 변이 나란한 정도
            if sides[0][0] < math.cos(math.radians(40)) and (sides[0][0] < math.cos(STOOP) or along < math.cos(BENT) and not (sides[1][0] >= math.cos(math.radians(40)) and sides[0][1]) or wide > max(reach(k, -1), reach(e, 1))):
                continue
            found.append((k, e, wide, ([first + j for j in idx], (first, len(c)), way)))
        for k, e, wide, end in found:
            near = [(w, len(v[0])) for a, b, w, v in found if (b == k or a == e) and (a, b) != (k, e)]
            if len(near) < 2 or wide < STUBBY * min(near)[0] or len(end[0]) > max(n for _, n in near):      # 네모난 토막(ѿ의 т의 밑)은 모서리 둘이 다 둥글어지는 쪽이 끝이다
                out.append(end)
    return out


def pulled(end):
    """flat_ends의 끝 하나의 양쪽 모서리에서 획을 거슬러 가는 점의 번호들 [[모서리, 그 앞의 점 …], [다른 모서리, 그 뒤의 점 …]]: 끝을 물릴 때 움직일 수 있는 점."""
    idx, (first, many), _ = end
    return [[(i - first + z * k) % many + first for k in range(min(BACK, many - len(idx)) + 1)] for i, z in ((idx[0], -1), (idx[-1], 1))]


def movable(bench, name):
    """낱그림 name에서 follow_ends가 움직일 수 있는 점의 번호 모두: 평평한 끝과 그 옆 변의 점(끝 변의 두 배 남짓한 데까지), 그 끝에서 획의 굵기 안에 있는 이웃 획의 점."""
    out, sharp = set(), [_coords(bench.sets[(w, HOME[1], 0)], name) for w in WEIGHTS]
    for end in flat_ends(bench, name):
        idx, (first, many), _ = end
        out.update(idx, *pulled(end))
        for pts in sharp:
            out.update(i for Q in _sides(pts, [f & 1 for f in bench.font["glyf"][name].flags], end) for q in Q for i in q[3] if i is not None)
            p, q = pts[idx[0]], pts[idx[-1]]
            out.update(i for i, xy in enumerate(pts) if not first <= i < first + many and min(math.dist(xy, p), math.dist(xy, q)) <= math.dist(p, q))
    return out


def _draw_back(path, n, d, other, bend=BEND):
    """획 끝의 한쪽 모서리를 나가는 쪽 n의 반대로 d만큼 물린다. path: 그 모서리에서 획을 거슬러 가는 점들 [(x, y, 곡선 위의 점인가) …], other: 그 가운데 다른 끝의 점(함께 다가오므로 변의 반까지만 쓴다).
    곧은 변은 줄이고 곡선은 따라가며 잘라 낸다. 한 토막을 다 쓰면 다음 토막으로 넘어간다(다 쓴 토막의 점들은 한자리에 모인다). 변의 방향이 처음에서 bend 넘게 돌아가거나 나가는 쪽에서 STOOP 넘게 눕는 데서 멈춘다.
    반환: (물린 만큼, {path의 번호: 새 자리}, 변의 방향이 돌아간 각)."""
    dot, mix = lambda p, q: (p[0] - q[0]) * n[0] + (p[1] - q[1]) * n[1], lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    run = []                                         # path의 점들 [(x, y, 곡선 위의 점인가, path의 번호) …]. 조절점이 잇달으면 그 가운데에 숨은 곡선 위의 점까지 적는다(번호는 None)
    for i, q in enumerate(path):
        if i and not (q[2] or path[i - 1][2]):
            run.append((*mix(path[i - 1], q, 0.5), True, None))
        run.append((*q, i))
    far = lambda k: next((q for q in run[k + 1:] if math.dist(q[:2], run[k][:2]) > SAME), None)      # k번째 점에서 거슬러 가며 처음 만나는 떨어진 점. 한자리에 모인 점들 사이의 토막은 방향이 없는 것과 같다
    was = far(0) or run[-1]
    a, b = run[0][0] - was[0], run[0][1] - was[1]
    turn = lambda x, y: math.atan2(a * y - b * x, a * x + b * y) if math.hypot(x, y) > 0.01 else 0.0      # 처음의 방향에서 (x, y)까지
    fits = lambda x, y: abs(turn(x, y)) <= bend and (math.hypot(x, y) <= 0.01 or n[0] * x + n[1] * y >= math.hypot(x, y) * math.cos(STOOP))
    opens = lambda k: far(k) is not None and fits(run[k][0] - far(k)[0], run[k][1] - far(k)[1])      # k번째 점을 지나 더 거슬러 가도 되는가
    moved = lambda k, to: {q[3]: to for q in run[:k + 1] if q[3] is not None}
    left, k = d, 0
    if not fits(a, b):
        return 0.0, moved(0, run[0][:2]), 0.0
    while k + 1 < len(run):
        p, q = run[k], run[k + 1]
        if q[2]:                                     # 곧은 변
            long, last, close = dot(p, q), q[3] in other, math.dist(p[:2], q[:2]) <= SAME
            if long < 0 and not close or last or long >= left or not opens(k + 1):
                use = min(left, max(0.0, long / 2 if last else long if long >= left else long - 2 * SAME))
                return d - left + use, moved(k, mix(p, q, use / long) if long > 0 else p[:2]), 0.0 if close else turn(p[0] - q[0], p[1] - q[1])
            left, k = left - max(0.0, long), k + 1
            continue
        if k + 2 >= len(run):
            break
        e = run[k + 2]
        at = lambda u: mix(mix(p, q, u), mix(q, e, u), u)      # noqa: B023 이 자리에서만 부른다
        out = lambda u: tuple((p[z] - q[z]) * (1 - u) + (q[z] - e[z]) * u for z in (0, 1))      # noqa: B023 그 자리에서 획이 나가는 방향
        tiny = math.dist(p[:2], q[:2]) + math.dist(q[:2], e[:2]) <= SAME
        steps = [i / 20 for i in range(21) if tiny or i == 0 or fits(*out(i / 20))]
        u = next((u for u in steps if dot(p, at(u)) >= left), None)
        if u is None and e[3] not in other and (tiny or dot(p, e) >= 0) and len(steps) == 21 and opens(k + 2):
            left, k = left - max(0.0, dot(p, e)), k + 2
            continue
        if u is None:
            u = max((u for u in steps if u < 0.95), key=lambda u: dot(p, at(u)))      # noqa: B023
        elif u:
            lo = u - 0.05
            for _ in range(20):
                half = (lo + u) / 2
                lo, u = (lo, half) if dot(p, at(half)) >= left else (half, u)
        return d - left + min(left, max(0.0, dot(p, at(u)))), {**moved(k, at(u)), q[3]: mix(q, e, u)}, 0.0 if tiny else turn(*out(u))
    return d - left, moved(k, run[k][:2]), 0.0


def _add(table, i, v):
    """점 i가 움직일 만큼 v를 table에 더한다. 두 끝이 나눠 가진 모서리(ㄱ자로 꺾인 획)는 두 끝을 모두 따르고, 같은 쪽으로 움직이는 것끼리는 큰 쪽 하나만 쓴다."""
    x, y = table.get(i, (0.0, 0.0))
    if x * v[0] + y * v[1] > 0.7 * math.hypot(x, y) * math.hypot(*v):
        table[i] = max((x, y), v, key=lambda q: math.hypot(*q))
    else:
        table[i] = x + v[0], y + v[1]


def _fair(pts):
    """획의 머리 한쪽 귀퉁이의 점들 pts(옆 변의 끝 … 평평한 변의 끝)에서 평평한 쪽의 길이 ÷ 옆 변 쪽의 길이. 두 끝에서 나가는 방향이 만나는 곳까지 잰다. 만나지 않으면 −1, 방향을 정할 수 없으면 None."""
    (a, p, *_), (b, q, *_) = pts, pts[::-1]
    (ux, uy), (vx, vy), dx, dy = (p[0] - a[0], p[1] - a[1]), (q[0] - b[0], q[1] - b[1]), b[0] - a[0], b[1] - a[1]
    lu, lv, cross = math.hypot(ux, uy), math.hypot(vx, vy), ux * vy - uy * vx
    if len(pts) < 4 or min(lu, lv) < 2 or abs(cross) < 0.05 * lu * lv:
        return None
    s, t = (dx * vy - dy * vx) / cross * lu, (dx * uy - dy * ux) / cross * lv
    return t / s if s > 0 and t > 0 else -1.0


def _shift(p, a, b, u, v, rays, n, foot, top, press):
    """획의 끝을 물릴 때 점 p가 움직이는 만큼: 모서리 a는 u, b는 v만큼 가고 그 사이는 섞는다. 두 모서리의 새 높이 foot보다 높이 솟은 점은 꼭대기(top)가 press만큼 눌리도록 비례로 더 내려간다.
    내려가는 쪽은 두 옆 변의 방향 rays(나가는 쪽 n으로 1만큼 가는 길이)를 섞은 것이다: 곧장 n을 거슬러 누르면 벌어진 끝(ҽ)에서 옆 변과 머리가 이어지는 자리가 꺾인다."""
    t = min(1.0, max(0.0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / max(1.0, (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)))
    x, y, base = p[0] + u[0] + (v[0] - u[0]) * t, p[1] + u[1] + (v[1] - u[1]) * t, (1 - t) * foot[0] + t * foot[1]
    k = max(0.0, x * n[0] + y * n[1] - base) / max(1.0, top - base) * press
    return tuple(q - k * (i + (j - i) * t) - o for q, i, j, o in zip((x, y), *rays, p))


def _refit(pts, a, b, room=(0.0, 0.0)):
    """귀퉁이를 깎은 곡선의 점들 pts의 두 끝을 a · b로 옮길 때 그 점들의 새 자리(두 끝까지). 조절점이 둘이면 두 끝에서 나가는 방향을 지킨다: 이웃한 변과 매끄럽게 이어진 채다. 방향을 정할 수 없으면 두 끝의 움직임을 섞는다.
    room: 두 끝이 제 옆 변을 따라 더 물러날 수 있는 길이. 한쪽이 짧아져 거기서 급하게 꺾이면, 두 쪽의 비가 처음과 같아질 때까지 그 끝을 더 물린다."""
    p, q, m = pts[0], pts[-1], len(pts) - 1
    mix = [(z[0] + (a[0] - p[0]) * (1 - i / m) + (b[0] - q[0]) * i / m, z[1] + (a[1] - p[1]) * (1 - i / m) + (b[1] - q[1]) * i / m) for i, z in enumerate(pts)]
    if m != 3:
        return mix
    u, v = (pts[1][0] - p[0], pts[1][1] - p[1]), (pts[2][0] - q[0], pts[2][1] - q[1])
    lu, lv, cross = math.hypot(*u), math.hypot(*v), u[0] * v[1] - u[1] * v[0]
    if min(lu, lv) < 1 or abs(cross) < 0.05 * lu * lv:
        return mix
    meet = lambda p, q: (((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / cross, ((q[0] - p[0]) * u[1] - (q[1] - p[1]) * u[0]) / cross)      # 두 방향의 선이 만나는 곳까지(조절점까지의 길이가 1)
    (s0, t0), (s1, t1) = meet(p, q), meet(a, b)
    if min(s0, t0) < 0.5 or min(s1, t1) <= 0:
        return mix
    more = min(room[0] / lu, max(0.0, t1 * s0 / t0 - s1)), min(room[1] / lv, max(0.0, s1 * t0 / s0 - t1))
    a, b, s1, t1 = (a[0] - u[0] * more[0], a[1] - u[1] * more[0]), (b[0] - v[0] * more[1], b[1] - v[1] * more[1]), s1 + more[0], t1 + more[1]
    return [a, (a[0] + u[0] * s1 / s0, a[1] + u[1] * s1 / s0), (b[0] + v[0] * t1 / t0, b[1] + v[1] * t1 / t0), b]


def _close(P, x, y, d):
    """점 (x, y)가 펴 놓은 윤곽 P의 속이거나 그 테두리에서 d 안인가."""
    if _winding(P, x, y):
        return True
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        dx, dy = x1 - x0, y1 - y0
        t = min(1.0, max(0.0, ((x - x0) * dx + (y - y0) * dy) / max(1e-9, dx * dx + dy * dy)))
        if math.hypot(x - x0 - dx * t, y - y0 - dy * t) <= d:
            return True
    return False


def _pull(ends, rims, more, tall, now, sharp, on, corners, begin, w):
    """한 굵기 · 한 둥근 정도에서 획의 끝들을 물린다. more: 끝마다 물릴 만큼, tall: 끝마다 꼭대기의 높이, now · sharp: 지금의 점들과 각진 모양의 점들, begin: 윤곽마다의 첫 점과 맨 끝, 나머지는 follow_ends의 것.
    두 획이 한 머리를 이루는 끝(Ѧ의 꼭대기 · ω의 가운데 기둥 · ˃의 끝: 나란한 두 변이 한 줄에서 겹친다. ɞ처럼 윤곽 하나가 제 몸을 겹친 것도 있다)은 하나로 묶어 맨 바깥의 두 옆 변을 따라 물린다: 따로 물리면 비스듬한 두 획의 꼭대기가 어긋나 평평해진다.
    그런 머리의 옆 변이 휘었으면(ʛ: 갈고리와 몸통) 물러난 만큼 돌아가는 정도가 획마다 달라 두 획 사이에 턱이 진다 → 물리지 않고 머리 전체를 한 비율로 누른다(머리의 길이의 1/3까지, 나머지만 물린다).
    혼자인 끝도 옆 변의 방향이 SKEW 넘게 돌아가면(짧은 갈고리: ₶의 발 · ᾳ의 ι) 거기까지만 물리고 나머지는 같은 방법으로 누른다.
    모자란 끝(more가 음수)은 두 옆이 모두 트여 있으면 머리를 획의 방향(두 옆 변의 가운데)으로 통째로 내민다.
    그 끝에 걸친 이웃 획의 귀퉁이(ꟿ의 빗금 · ζ)는, 머리에 닿은 쪽은 머리를 따라가고 제 옆 변에 있는 쪽은 그 변을 따라 같은 만큼 물러난다. 사이의 조절점은 두 끝의 방향을 지킨다(_refit).
    반환: ({점의 번호: 움직일 만큼}: 끝의 점들, 같은 것: 이웃 획의 귀퉁이, 가장 많이 물린 만큼, 가장 많이 누른 만큼, 남은 만큼)."""
    go, ride, most, squeezed, rest, near = {}, {}, 0.0, 0.0, 0.0, 1.5 * SAME
    tips, waiting, heads = {i for idx, *_ in ends for i in idx}, [k for k in range(len(ends)) if rims[k]], []

    def seat(k, i):
        """각진 모양에서 점 i의 자리: (끝 k의 변을 따라: 한쪽 모서리가 0, 변에서 획의 속으로 들어간 깊이)."""
        p, (ex, ey), _, (nx, ny) = rims[k][0][w]
        x, y = sharp[i][0] - p[0], sharp[i][1] - p[1]
        return x * ex + y * ey, -x * nx - y * ny

    def level(k, j):
        """끝 j가 끝 k와 한 머리인가."""
        (_, _, wide, n), m = rims[k][0][w], rims[j][0][w][3]
        (a, da), (b, db) = (seat(k, ends[j][0][z]) for z in (0, -1))
        return n[0] * m[0] + n[1] * m[1] > 0.99 and max(abs(da), abs(db)) <= near and min(wide, b) - max(0.0, a) > TINY

    while waiting:
        group = [waiting.pop(0)]
        for k in group:                              # 늘어나는 목록을 그대로 훑는다
            for j in [j for j in waiting if level(k, j)]:
                waiting.remove(j)
                group.append(j)
        heads.append(group)
    for group in heads:
        amount = max(more[k] for k in group)
        if abs(amount) <= 1:                         # 1단위 안쪽은 정수로 맞춘 자국이다
            continue
        lead = max(group, key=lambda k: rims[k][0][w][2])
        n = rims[lead][0][w][3]
        paths = {(k, z): path for k in group for z, path in enumerate(pulled(ends[k]))}
        line, other = {q: [(*now[i], on[i]) for i in path] for q, path in paths.items()}, {q: {j for j, i in enumerate(path) if j and i in tips} for q, path in paths.items()}

        def side(k, z):
            """끝 k의 옆 변 z(0 · 1)가 놓인 자리: (변을 따라 잰 모서리의 자리, 획을 거슬러 가며 벌어지는 정도, 더 거슬러 간 데까지의 가운데). 앞의 것이 비슷하면 뒤의 것으로 바깥쪽을 가린다.
            두 획의 끝 변이 꼭 같은 꼭지(◌̼ · ◌̫)는 첫 변까지 똑같이 서 있다: 벌어지는 정도의 끝자리로 가리면 굵기마다 다른 변이 뽑힌다."""
            i = ends[k][0][-z]
            a, *back = (seat(lead, j) for j in (i, *(j for j in paths[k, z] if math.dist(sharp[j], sharp[i]) > SAME)))      # noqa: B023 이 자리에서만 부른다
            b = back[0] if back else a
            return round(a[0] / near), round((b[0] - a[0]) / max(1.0, abs(b[1] - a[1])), 3), sum(x for x, _ in back) / max(1, len(back))      # noqa: B023

        def heading(path):
            """획의 옆 변이 끝에서 나가는 방향(길이 1). 변이 없으면 (0, 0)."""
            p, *back = path
            x, y = next(((p[0] - q[0], p[1] - q[1]) for q in back if math.dist(q[:2], p[:2]) > SAME), (0.0, 0.0))
            return x / max(1e-9, math.hypot(x, y)), y / max(1e-9, math.hypot(x, y))

        first, last = min(group, key=lambda k: side(k, 0)), max(group, key=lambda k: side(k, 1))      # noqa: B023
        outer = (first, 0), (last, 1)
        if amount < 0:
            if not all(rims[k][4][w][z] for k, z in outer):      # 한쪽 옆이 다른 획에 막힌 끝(ͷ의 모퉁이 · ₥의 가운데 다리)은 그 획과 이어진 채로 둔다
                continue
            two = [heading(line[q]) for q in outer]
            x, y = n if any(u * n[0] + v * n[1] > math.cos(math.radians(2)) for u, v in two) else map(sum, zip(*two))      # 한쪽이 곧은 기둥이면(ɴ의 모퉁이: 기둥과 빗금) 그 기둥이 기울지 않게
            out = x * n[0] + y * n[1]
            if out > math.hypot(x, y) * math.cos(STOOP):
                for i in {i for k in group for i in ends[k][0]}:
                    _add(go, i, (-amount * x / out, -amount * y / out))
                most = max(most, -amount)
            continue
        got = [_draw_back(line[q], n, amount, other[q]) for q in outer]
        d, turned, alone = min(g[0] for g in got), max(abs(g[2]) for g in got), len(group) < 2
        apart = lambda d: abs(math.remainder(_draw_back(line[outer[0]], n, d, other[outer[0]])[2] - _draw_back(line[outer[1]], n, d, other[outer[1]])[2], math.tau))      # noqa: B023 d만큼 물릴 때 두 옆 변의 방향이 벌어지는 각
        if turned > (SKEW if alone else math.radians(5)) or alone and apart(d) > LEAN:      # 짧은 갈고리: SKEW만큼 돌아가는 데까지만 물리고 나머지는 머리를 누른다
            easy = min(min(_draw_back(line[q], n, amount, other[q], SKEW)[0] for q in outer), next((d * k / 20 for k in range(20, 0, -1) if apart(d * k / 20) <= LEAN), 0.0)) if alone else 0.0
            d = min(d, max(easy, amount - (max(tall[k] for k in group) - max(line[q][0][0] * n[0] + line[q][0][1] * n[1] for q in outer)) / 3))
            paths = {q: paths[q] for q in outer}
        a, b = ends[first][0][0], ends[last][0][-1]
        rays = [(x / out, y / out) if out > math.cos(STOOP) else n for x, y in (heading(line[q]) for q in outer) for out in [x * n[0] + y * n[1]]]      # 두 옆 변의 방향. 획이 휜 만큼은 누른 다음에 돌린다

        def drawn(d):
            """획을 d만큼 물리고 나머지는 머리를 누른 모양: ({점의 번호: 새 자리}, 이웃한 점이 움직일 만큼을 내는 함수, 누른 만큼)."""
            new, twist = {}, []
            for (k, z), path in paths.items():       # noqa: B023 이 자리에서만 부른다
                _, to, t = _draw_back(line[k, z], n, d, other[k, z])      # noqa: B023
                new.update((path[j], xy) for j, xy in to.items())
                twist.append((ends[k][0][-z], ends[k][0][(1, -2)[z]], t))
            u, v = ((new[i][0] - now[i][0], new[i][1] - now[i][1]) for i in (a, b))      # noqa: B023
            foot, top = [new[i][0] * n[0] + new[i][1] * n[1] for i in (a, b)], max(tall[k] for k in group) - d      # noqa: B023
            press = min(amount - d, max(0.0, top - max(foot)) / 3)      # noqa: B023
            shift = lambda i: _shift(now[i], now[a], now[b], u, v, rays, n, foot, top, press)      # noqa: B023
            for i in (i for k in group for z, i in enumerate(ends[k][0]) if not (z == 0 and (k, 0) in paths or z == len(ends[k][0]) - 1 and (k, 1) in paths)):      # noqa: B023 둥근 머리를 통째로 옮긴다. 평평한 변의 방향은 그대로다
                new[i] = tuple(p + q for p, q in zip(now[i], shift(i)))
            for i, j, t in twist:
                if not on[j]:                        # 모서리에 이어지는 조절점은 획이 휜 만큼 돌린다: 옆 변과 매끄럽게 이어진다
                    x, y = new[j][0] - new[i][0], new[j][1] - new[i][1]
                    new[j] = new[i][0] + x * math.cos(t) - y * math.sin(t), new[i][1] + x * math.sin(t) + y * math.cos(t)
            return new, shift, press

        new, shift, press = drawn(d)
        if alone:                                    # 옆 변이 휜 끝(Ѥ · λ · ⑤)은 물릴수록 옆 변이 눕는다. 머리의 귀퉁이가 급하게 꺾이기 전까지만 물리고 나머지는 머리를 누른다
            sides = []
            for seq in (ends[lead][0], ends[lead][0][::-1]):
                stop = next((k for k in range(1, len(seq)) if on[seq[k]]), 0)
                was = _fair([now[i] for i in seq[:stop + 1]]) if on[seq[0]] and stop > 2 else None
                sides += [(seq[:stop + 1], min(FAIR, was))] if was and was > 0 else []
            for part in range(9, -1, -1):
                if all((_fair([new[i] for i in seq]) or least) >= least - 0.01 for seq, least in sides):
                    break
                d = d * part / (part + 1)
                new, shift, press = drawn(d)
        for k, z in paths if len(group) > 1 else ():      # 한 머리의 속에 든 안쪽 귀퉁이(④의 꼭대기에서 비스듬한 획의 오른쪽)는 제 옆 변만 따라 물러나, 옆으로 기운 머리 밖으로 드러난다 → 옮겨진 머리의 곡선 밑까지 더 물린다
            i, j = ends[k][0][-z], next((q for q in ends[k][0][::-1 if z else 1] if math.dist(now[q], now[ends[k][0][-z]]) > 1), None)
            if (k, z) in outer or j is None:
                continue
            (x, y), (u, v), (a_, b_) = heading(line[k, z]), (now[j][0] - now[i][0], now[j][1] - now[i][1]), shift(i)
            cross = x * v - y * u
            if abs(cross) < 0.2 * math.hypot(u, v):
                continue
            t = ((new[i][0] - now[i][0] - a_) * v - (new[i][1] - now[i][1] - b_) * u) / cross      # 옆 변을 거슬러 가며 옮겨진 곡선과 만나는 데까지
            if 0.5 < t < 2 * NEAR:
                new[i] = new[i][0] - x * (t + 1), new[i][1] - y * (t + 1)
        for i, (x, y) in new.items():
            _add(go, i, (x - now[i][0], y - now[i][1]))
        most, squeezed, rest = max(most, d + press), max(squeezed, press), max(rest, amount - d - press)
        polys = [_flatten([(*now[i], on[i]) for i in range(s, s + m)]) for s, m in dict.fromkeys(ends[k][1] for k in group)]
        for start, q in corners:
            spots = [(rims[k][0][w][2], *seat(k, i)) for k in group if ends[k][1][0] != start for i in q]
            if all(i in new for i in q) or not any(-near <= x <= wide + near and -near <= y <= amount + near or abs(y) <= near and -TINY <= x <= wide + TINY for wide, x, y in spots):
                continue
            stop, moves, room = next(e for s, e in zip(begin, begin[1:]) if s == start), [], []
            for i, z in ((q[0], -1), (q[-1], 1)):
                j = next((j for j in ((i - start + z * k) % (stop - start) + start for k in range(1, stop - start)) if math.dist(now[j], now[i]) > SAME), i)      # 옆 변의 이웃한 점
                x, y = now[j][0] - now[i][0], now[j][1] - now[i][1]
                back = -(x * n[0] + y * n[1])
                hold = len(q) < 2 or back < 0.2 * math.hypot(x, y) or back < 1.1 * (d + press) or any(_close(P, *now[i], near) for P in polys)
                moves.append(shift(i) if hold else (x * (d + press) / back, y * (d + press) / back))
                room.append(0.0 if hold or not on[j] else max(0.0, math.hypot(x, y) * (0.5 - (d + press) / back)))
            tos = [(now[i][0] + x, now[i][1] + y) for i, (x, y) in zip((q[0], q[-1]), moves)]
            for i, (x, y) in zip(q, _refit([now[i] for i in q], *tos, room) if len(q) > 1 else tos):
                _add(ride, i, (x - now[i][0], y - now[i][1]))
    return go, ride, most, squeezed, rest


def _tuck(now, moved, corners, begin, on):
    """물러난 둥근 머리 밖으로 드러난 이웃 획의 귀퉁이(Ʀ: 기둥 위로 내민 토막의 머리 밑에 R의 왼쪽 위 귀퉁이가 있다)를 다시 그 머리 밑으로 넣는다: 귀퉁이의 두 변을 거슬러 가며 다른 획에 덮이기 시작하는 자리를 찾아 그 둘을
    곧게 잇는다. 이은 선이 머리 속에 있지 않거나 그 귀퉁이가 드러난 만큼보다 많이(NEAR²) 잘려 나가면 넣지 않는다. 점이 하나뿐인 귀퉁이(ᵈ의 몸통)는 두 변 가운데 겉모습이 덜 바뀌는 쪽을 따라 옮긴다. now: 물리기 전의 점들, moved: {점의 번호: 움직인 만큼}, corners: [(윤곽의 첫 점, 귀퉁이의 점들) …], begin: 윤곽마다의 첫 점과 맨 끝, on: 곡선 위의 점인가.
    반환: ({점의 번호: 움직일 만큼: moved까지 더한 것}, 넣지 못한 귀퉁이의 수)."""
    from shapecheck import _area, _diff, union_of

    new = [(x + moved[i][0], y + moved[i][1]) if i in moved else (x, y) for i, (x, y) in enumerate(now)]
    old_, new_ = ({k: _flatten([(*pts[i], on[i]) for i in range(k, e)]) for k, e in zip(begin, begin[1:]) if e - k > 2} for pts in (now, new))
    covered = lambda polys, first, x, y: sum(_winding(P, x, y) for k, P in polys.items() if k != first) != 0
    out, stuck = {}, 0
    for first, group in corners:
        many, half = next(e for k, e in zip(begin, begin[1:]) if k == first) - first, len(group) // 2
        around = lambda pts, i, z: next((pts[j] for j in ((i - first + z * k) % many + first for k in range(1, many)) if math.dist(pts[j], pts[i]) > SAME), None)      # noqa: B023 이 자리에서만 부른다
        u, v = around(new, group[0], -1), around(new, group[-1], 1)
        a, b = new[group[0]], new[group[-1]]
        if u is None or v is None:
            continue
        back, ahead = ((q[0] - p[0], q[1] - p[1]) for p, q in ((a, u), (b, v)))      # 귀퉁이에서 두 변을 따라 나가는 쪽
        (lb, la), cross = (math.hypot(*back), math.hypot(*ahead)), back[0] * ahead[1] - back[1] * ahead[0]
        if min(la, lb) < 1 or abs(cross) < 0.1 * la * lb:
            continue
        back, ahead = (back[0] / lb, back[1] / lb), (ahead[0] / la, ahead[1] / la)
        t = ((b[0] - a[0]) * ahead[1] - (b[1] - a[1]) * ahead[0]) / (cross / la / lb)
        tip = a[0] + back[0] * t, a[1] + back[1] * t      # 깎이지 않았을 때의 귀퉁이: 두 변을 늘인 선이 만나는 곳
        mx, my = back[0] + ahead[0], back[1] + ahead[1]
        m = math.hypot(mx, my)
        mx, my = mx / m, my / m                           # 획의 속으로 들어가는 쪽
        mid = lambda pts: tuple(sum(z) / 2 for z in zip(pts[group[half - (len(group) % 2 == 0)]], pts[group[half]]))      # noqa: B023
        bare = lambda polys, x, y: next((k / 2 for k in range(1, 7) if covered(polys, first, x + k / 2 * mx, y + k / 2 * my)), math.inf)      # noqa: B023 귀퉁이에서 획의 속으로 이만큼 들어가야 다른 획에 덮인다
        was, is_ = bare(old_, *mid(now)), bare(new_, *mid(new))
        if was > 2 or is_ <= (0.5 if was < 1 else was + 0.5):      # 덮여 있던 것은 1-2단위만 드러나도(ᷦ의 가로획) 뾰족한 턱으로 보인다. 처음부터 1단위쯤 나와 있던 것(√의 꺾인 자리)은 그대로면 드러난 것이 아니다
            continue
        cut, rest = [], union_of([[(x, y, True) for x, y in P] for k, P in new_.items() if k != first])
        for (dx, dy), long, end in ((back, lb, a), (ahead, la, b)):
            most = int(long + math.dist(end, tip))
            s = next((s for s in range(most) if covered(new_, first, tip[0] + dx * s + 0.5 * mx, tip[1] + dy * s + 0.5 * my)), None)
            if s is not None:
                s = min(most, s + (2 * SAME if covered(new_, first, tip[0] + dx * (s + 2 * SAME) + 0.5 * mx, tip[1] + dy * (s + 2 * SAME) + 0.5 * my) else 0))      # 사이 굵기에서도 덮이게 조금 더
                cut.append((tip[0] + dx * s, tip[1] + dy * s))
            else:
                cut.append(None)
        if len(group) < 2 and any(cut):              # 귀퉁이가 옮겨지며 바뀌는 세모에서 다른 획이 덮지 않는 넓이
            seen = lambda c, far: abs(_area(_diff(union_of([[(*q, True) for q in (tip, c, far)]]), rest)))      # noqa: B023
            c = min(((seen(c, far), c) for c, far in zip(cut, (v, u)) if c), key=lambda q: q[0])[1]
            out[group[0]] = c[0] - now[group[0]][0], c[1] - now[group[0]][1]
            continue
        if None not in cut and len(group) > 1:
            shut = [(*cut[0], True), *((*new[i], True) for i in group), (*cut[1], True)]
            cut = cut if all(covered(new_, first, *(p + (q - p) * t for p, q in zip(*cut))) for t in (0.25, 0.5, 0.75)) and abs(_area(_diff(union_of([shut]), rest))) <= NEAR * NEAR else [None]
        if None in cut or len(group) < 2:
            stuck += 1
            continue
        for k, i in enumerate(group):
            t = k / (len(group) - 1)
            out[i] = tuple(cut[0][z] + (cut[1][z] - cut[0][z]) * t - now[i][z] for z in (0, 1))
    return out, stuck


ORB = 0.12           # 둥근 정도 100의 머리가 획의 끝에 닿는 동그라미에서 반지름의 이만큼 넘게 삐져나오면 나뭇잎처럼 뾰족해 보인다(Allo의 휜 끝 225곳 가운데 212곳이 0.13배 안이다. 그 밖은 기준선에 선 Л · л과 2 · 5 · g가 0.25-0.34배)
ROOM = 0.33, 0.72, 1.3       # 그 동그라미의 반지름과, 동그라미가 옆 변에 닿는 자리까지의 깊이(끝 변의 길이가 1)의 범위. Allo의 휜 끝은 반지름이 0.34(두 기호가 겹친 ^)에서 0.71(⁵ · s)까지이고 모두 동그라미를 따른다. 이 밖은 획의 끝이 아니다
HALFWAY = 160, 250, 500, 750  # 머리를 동그라미로 바꾼 글자에 따로 두는 굵기의 마디. 둥글리는 점의 자리는 굵기에 따라 곧게 바뀌지 않아, 이것이 없으면 마스터 사이에서 머리가 9단위(반지름의 6%)까지 팬다. 가는 글자는 반지름이 작아 100과 250의 사이에도 둔다(없으면 굵기 150에서 반지름의 17%)
CLOSE = 0.5          # 둥근 머리의 점을 놓는 몫을 고를 때 벗어난 만큼이 이만큼 안이면 같은 것으로 본다
FLOAT = 2.5          # 마스터가 아닌 굵기에서 둥근 점이 각진 변에서 떨어져 있는 거리(실측 1.7까지)


def _quads(run):
    """획의 옆 변 run [(x, y, 곡선 위의 점인가, 점의 번호) …](첫 점은 모서리, 끝 점은 곡선 위)의 토막들 [(시작, 조절점 | None, 끝, (조절점의 번호, 끝의 번호))]. 조절점이 잇달으면 숨은 곡선 위의 점에서 나눈다(그 끝의 번호는 None)."""
    out, a = [], run[0][:2]
    for p, q in zip(run, run[1:]):
        if q[2]:
            out.append((a, None if p[2] else p[:2], q[:2], (None if p[2] else p[3], q[3])))
            a = q[:2]
        elif not p[2]:
            e = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            out.append((a, p[:2], e, (p[3], None)))
            a = e
    return out


def _spot(q, t):
    """토막 q의 자리 t와 거기서 나아가는 방향(길이 1)."""
    a, b, e, _ = q
    if b is None:
        b = (a[0] + e[0]) / 2, (a[1] + e[1]) / 2
    x, y = ((1 - t) * (b[z] - a[z]) + t * (e[z] - b[z]) for z in (0, 1))
    long = math.hypot(x, y)
    return tuple((1 - t) ** 2 * a[z] + 2 * t * (1 - t) * b[z] + t * t * e[z] for z in (0, 1)), (x / long, y / long) if long > 1e-9 else (0.0, 0.0)


def _nearest(Q, p, steps=8):
    """토막들 Q에서 점 p에 가장 가까운 곳 (거리, 토막의 번호, 그 토막의 자리)."""
    best = math.inf, 0, 0.0
    for k, (a, b, e, _) in enumerate(Q):
        if b is None:
            dx, dy = e[0] - a[0], e[1] - a[1]
            t = min(1.0, max(0.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(1e-9, dx * dx + dy * dy)))
        else:
            at = lambda t: tuple((1 - t) ** 2 * a[z] + 2 * t * (1 - t) * b[z] + t * t * e[z] - p[z] for z in (0, 1))      # noqa: B023 이 자리에서만 부른다
            i = min(range(steps + 1), key=lambda i: math.hypot(*at(i / steps)))      # noqa: B023
            t, c, d = i / steps, *(tuple(k_ * (a[z] - 2 * b[z] + e[z]) for z in (0, 1)) for k_ in (2, 1))
            for _ in range(6):                       # 거리의 제곱의 미분이 0이 되는 곳
                (x, y), (u, v) = at(t), (2 * (b[z] - a[z]) + c[z] * t for z in (0, 1))
                slope = u * u + v * v + 2 * (x * d[0] + y * d[1])
                if abs(slope) < 1e-9:
                    break
                t = min((i + 1) / steps, 1.0, max((i - 1) / steps, 0.0, t - (x * u + y * v) / slope))
        far = math.dist(_spot(Q[k], t)[0], p)
        if far < best[0] - 1e-9:
            best = far, k, t
    return best


def _inscribed(A, C, sides, n):
    """끝 변 A-C(나가는 쪽 n)와 두 옆 변 sides(토막들)에 모두 닿는 동그라미 (가운데, 반지름, 두 옆 변에서 닿는 곳 [(거리, 토막의 번호, 자리)] × 2). 없으면 None. Allo는 휜 획의 끝을 이 동그라미로 둥글린다(з처럼 두 옆 변의 길이가 네 배 달라도)."""
    wide = math.dist(A, C)
    ex, ey, m, r = (C[0] - A[0]) / wide, (C[1] - A[1]) / wide, wide / 2, wide / 2.2
    seat = lambda m, r: (A[0] + ex * m - n[0] * r, A[1] + ey * m - n[1] * r)
    sides = [Q[:next((k for k, q in enumerate(Q, 1) if sum(u * v for u, v in zip(_spot(q, 1.0)[1], n)) > 0.05), len(Q))] for Q in sides]      # 나가는 쪽으로 되돌아오는 데부터는 이 끝의 옆 변이 아니다(⑯의 6: 굵기 900에서는 속공간이 얕아 맞은편 획이 더 가깝다)
    for _ in range(40):                              # 가운데의 자리 m과 반지름 r을 뉴턴의 방법으로 찾는다
        c, rows = seat(m, r), []
        for Q, z in zip(sides, (1, -1)):
            _, k, t = _nearest(Q, c)
            (x, y), (u, v) = _spot(Q[k], t)
            u, v = (-v, u) if (-v * ex + u * ey) * z > 0 else (v, -u)      # 옆 변에서 획의 속으로
            rows.append((u * ex + v * ey, -(u * n[0] + v * n[1]) - 1, r - (c[0] - x) * u - (c[1] - y) * v))
        (a, b, f), (g, h, i) = rows
        det = a * h - b * g
        if abs(det) < 1e-6:
            return None
        dm, dr = (f * h - b * i) / det, (a * i - f * g) / det
        k = min(1.0, 0.3 * wide / max(1e-9, abs(dm), abs(dr)))
        m, r = min(1.5 * wide, max(-0.5 * wide, m + dm * k)), min(1.5 * wide, max(0.02 * wide, r + dr * k))
        if max(abs(dm), abs(dr)) < 0.01:
            c = seat(m, r)
            return c, r, [_nearest(Q, c) for Q in sides]
    return None


def _restored(Q, k, t, now, start):
    """옆 변의 토막들 Q에서 k번째 토막(그 자리 t)부터 뒤를 각진 모양대로 되돌린 것: ({점의 번호: 각진 자리}, k번째 토막을 어디까지 그리는가). now: 둥근 정도 100의 점들, start: 이 끝의 지금의 모서리가 시작되는 자리.
    지금의 모서리가 뒤의 토막에서 시작되면 그 앞의 점들은 거기에 모여 있다 → 지금의 모양이 각진 모양과 다시 만나는 토막까지 되돌린다. 마스터 사이의 굵기에서는 점들이 두 마스터의 가운데에 와서 모양 밖에 있을 수도 있다(ʤ · ƴ 600).
    마지막 토막 안에서 이웃한 귀퉁이의 둥근 곡선이 시작되면 거기까지만 그린다. 그 자리를 모르면 None."""
    deep, stop = max(k, _nearest(Q, start)[1]), 1.0
    while True:
        a, b, e, (ib, ie) = Q[deep]
        after = Q[deep + 1] if deep + 1 < len(Q) else None
        if ie is None:
            if not after:
                return None
            if math.dist(now[after[3][0]], after[1]) <= FLOAT:
                break
        elif math.dist(now[ie], e) <= FLOAT:
            break
        else:
            far, _, stop = _nearest([Q[deep]], now[ie])
            if far <= FLOAT and stop >= (t if deep == k else 0.0) + 0.02:
                break
            (_, (x, y)), (_, (u, v)) = _spot(Q[deep], 1.0), _spot(after, 0.0) if after else (None, (0.0, 0.0))
            if abs(math.atan2(x * v - y * u, x * u + y * v)) > BENT or not after:      # 여기가 귀퉁이다
                return None
            stop = 1.0
        deep += 1
    if deep == k:
        return {}, stop
    out = {i: v for q in Q[k:deep] for i, v in zip(q[3], q[1:3]) if i is not None}
    if b is not None:
        out[ib] = tuple(a[z] + (b[z] - a[z]) * stop for z in (0, 1))
    return out, 1.0


def _shorten(Q, k, t, now, start):
    """옆 변의 토막들 Q를 k번째 토막의 자리 t에서 잘라 그 앞을 버릴 때 {점의 번호: 새 자리}. 버린 토막의 점은 자른 자리에 모이고, 남은 곡선은 그대로 그려진다. now: 둥근 정도 100의 점들, start: 이 끝의 지금의 모서리가 시작되는 자리.
    이웃한 귀퉁이의 둥근 곡선이 시작되는 자리를 모르면 None."""
    (p, d), (a, b, e, (ib, ie)), rest = _spot(Q[k], t), Q[k], _restored(Q, k, t, now, start)
    if rest is None:
        return None
    out, stop = {i: p for q in Q[:k] for i in q[3] if i is not None}, rest[1]
    out.update(rest[0])
    if b is None:
        return out
    c = tuple((1 - t) * (1 - stop) * a[z] + ((1 - t) * stop + t * (1 - stop)) * b[z] + t * stop * e[z] for z in (0, 1))      # 자리 t에서 stop까지를 그대로 그리는 조절점
    lead = []                                        # 자른 토막과 숨은 점으로 이어진 앞의 조절점들(가까운 것부터)
    for q in Q[:k][::-1]:
        if q[3][1] is not None or q[1] is None:
            break
        lead.append(q[3][0])
    if ie is not None:
        rest = p, c, _spot(Q[k], stop)[0]
        for i in lead[::-1]:                         # 남은 곡선을 둘로 나누어 조절점 하나를 더 쓴다: 나눈 자리가 두 조절점의 가운데라 모양이 그대로다
            x, y, z = rest
            half = lambda u, v: ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2)
            out[i], rest = half(x, y), (half(half(x, y), half(y, z)), half(y, z), z)
        return {**out, ib: rest[1]}
    after = Q[k + 1][1]                              # 뒤의 조절점과 숨은 점으로 이어졌다: 숨은 점이 원래의 곡선 위에 오도록, 자른 자리의 접선 위에서 조절점을 고른다
    line = [_spot((p, c, e, None), i / 12)[0] for i in range(13)] + [_spot(Q[k + 1], i / 24)[0] for i in range(1, 25)]
    off = lambda s: min(_apart(((p[0] + d[0] * s + after[0]) / 2, (p[1] + d[1] * s + after[1]) / 2), u, v) for u, v in zip(line, line[1:]))
    most = math.dist(p, after)
    s = min((most * i / 60 for i in range(61)), key=off)
    lo, hi = max(0.0, s - most / 60), s + most / 60
    for _ in range(30):
        x, y = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        lo, hi = (lo, y) if off(x) < off(y) else (x, hi)
    return {**out, ib: (p[0] + d[0] * lo, p[1] + d[1] * lo), **dict.fromkeys(lead, p)}


def _spread(rows, four, last):
    """동그라미가 옆 변의 깊은 데에 닿아 그 앞의 점들이 잘려 나갈 때, 꼭대기에서 옆 변의 last번째 토막까지를 있는 점들로 그린 것 [{점의 번호: 새 자리} …](굵기마다). 모양을 따를 수 없으면(SAME) None.
    rows: 굵기마다 (옆 변의 토막들 Q, 동그라미가 닿는 토막의 번호 k와 그 토막의 자리 t, 둥근 정도 100의 점들, 둥근 정도 50의 점들, 동그라미의 가운데 c, 꼭대기 top). four: 모서리의 점 넷(옆 변 쪽부터).
    점들을 닿는 자리에 모으지 않고 동그라미와 옆 변 위에 편다: 모으면 둥근 정도 50에서 모서리 곁에 있던 점이 옆 변을 가로질러 옮겨 가, 사이의 둥근 정도(75)에서 옆 변이 패고 머리가 혹처럼 튀어나온다 → 둥근 정도 50의 자리에서 가장 가까운 데에 놓는다.
    굵기마다 따로 찾는다: 굵어질수록 동그라미가 커져 옆 변 위에 있던 점이 동그라미 위로 넘어가므로, 모든 굵기의 자리를 한 비율로 묶으면 둥근 정도 75가 망가진다. 넘어가는 자리는 닿는 점이라 굵기에 따라 이어지고, 그 사이의 굵기는 마디(HALFWAY)가 받친다.
    점이 몰려 모양을 따를 수 없으면 고르게 편 쪽으로 모든 굵기에서 같은 몫만큼 옮긴다. 벗어난 만큼이 거의 같으면(CLOSE) 적게 옮기는 몫을 쓴다: 0.1-0.4단위를 더 맞추려고 점을 멀리 옮기면 둥근 정도 75의 옆 변이 7단위까지 팬다(⅍).
    점들 사이의 곡선은 모두 이 모양에 두 끝에서 접한다: 숨은 곡선 위의 점은 두 조절점의 가운데가 되는 자리에 둔다."""
    Q0 = rows[0][0]
    flat, lines = Q0[last][1] is None, []            # flat: 동그라미가 곧은 변에 닿는다: 그 변은 그릴 것이 없다
    for Q, k, t, now, _, c, top in rows:
        rest, (p, _) = _restored(Q, last, t if last == k else -1.0, now, now[four[0]]), _spot(Q[k], t)
        if rest is None or last == k and not flat and rest[1] < t + 0.02:
            return None
        back, stop = rest
        a0, a1 = (math.atan2(q[1] - c[1], q[0] - c[0]) for q in (top, p))
        turn, r = math.remainder(a1 - a0, math.tau), math.dist(c, top)
        line = [((c[0] + r * math.cos(a0 + turn * i / 120), c[1] + r * math.sin(a0 + turn * i / 120)), a0 + turn * i / 120 + math.copysign(math.pi / 2, turn)) for i in range(121)]      # 따라 그릴 모양 [(자리, 나아가는 방향) …]
        for m in range(k, last + (not flat)):
            lo, hi = t if m == k else 0.0, stop if m == last else 1.0
            line += [(q, math.atan2(*u[::-1])) for i in range(1, 61) for q, u in [_spot(Q[m], lo + (hi - lo) * i / 60)]]
        far, way = [0.0], [line[0][1]]
        for (a, u), (b, v) in zip(line, line[1:]):
            far.append(far[-1] + math.dist(a, b))
            way.append(way[-1] + math.remainder(v - u, math.tau))
        if sum(max(0.0, -math.copysign(1, turn) * (v - u)) for u, v in zip(way, way[1:])) > math.radians(3):      # 옆 변이 거꾸로 휜다
            return None
        # 되돌릴 점에서 last번째 토막의 것은 아래에서 놓는다
        lines.append(([q for q, _ in line], far, way, {i: q for i, q in back.items() if flat or i not in Q[last][3]}, r))

    nodes, bows = [[four[3]], [], [four[0]]], [four[2], four[1]]      # 곡선 위의 점들(비어 있으면 숨은 점)과 그 사이의 조절점들
    for q in Q0[:last + (not flat)]:
        if q[1] is None:
            nodes[-1].append(q[3][1])
        else:
            bows.append(q[3][0])
            nodes.append([i for i in q[3][1:] if i is not None])
    n = len(bows)

    def at(line, u):
        """꼭대기에서 u만큼 간 자리와 방향."""
        ps, far, way, *_ = line
        i = min(len(far) - 2, max(0, bisect_right(far, u) - 1))
        f = (u - far[i]) / max(1e-9, far[i + 1] - far[i])
        return tuple(ps[i][m] + (ps[i + 1][m] - ps[i][m]) * f for m in (0, 1)), way[i] + (way[i + 1] - way[i]) * f

    def bow(line, u, v):
        """두 자리에서 접하는 곡선의 조절점과, 거기까지의 길이 둘."""
        (p, a), (q, b) = at(line, u), at(line, v)
        d, e, long = (math.cos(a), math.sin(a)), (math.cos(b), math.sin(b)), math.dist(p, q)
        cross = d[0] * e[1] - d[1] * e[0]
        if 0.005 < abs(b - a) < 2.6:
            s, w = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / cross, ((p[0] - q[0]) * d[1] - (p[1] - q[1]) * d[0]) / cross
            if 0 < s < 2 * long and 0 < w < 2 * long:
                return (p[0] + d[0] * s, p[1] + d[1] * s), s, w
        return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), long / 2, long / 2

    def drawn(line, us, free):
        """곡선 위의 점들을 us에 두고(free의 것은 두 팔의 길이가 같은 자리로 옮긴다) 그린 것: ({점의 번호: 자리}, 모양에서 벗어난 만큼). 점의 차례가 뒤집히면 None."""
        ps, far, _, back, *_ = line
        for _ in range(200):
            arms = [bow(line, u, v) for u, v in zip(us, us[1:])]
            go = [0.4 * (b[1] - a[2]) if m in free else 0.0 for m, (a, b) in enumerate(zip(arms, arms[1:]), 1)]
            us = [0.0, *(u + g for u, g in zip(us[1:-1], go)), us[-1]]
            if any(v < u - 1e-6 for u, v in zip(us, us[1:])):
                return None
            if max(map(abs, go), default=0.0) < 0.02:
                break
        arms, spots, off = [bow(line, u, v) for u, v in zip(us, us[1:])], [at(line, u)[0] for u in us], 0.0
        for (q, *_), a, b, u, v in zip(arms, spots, spots[1:], us, us[1:]):
            path = ps[max(0, bisect_right(far, u) - 1):bisect_right(far, v) + 1]
            for f in (0.25, 0.5, 0.75):
                mid = tuple((1 - f) ** 2 * a[m] + 2 * f * (1 - f) * q[m] + f * f * b[m] for m in (0, 1))
                off = max(off, min((_apart(mid, x, y) for x, y in zip(path, path[1:])), default=math.dist(mid, a)))
        return {**back, **{i: q for ids, q in zip(nodes, spots) for i in ids}, **{i: q for i, (q, *_) in zip(bows, arms)}}, off

    near, tries = [], []                             # near: 굵기마다 둥근 정도 50의 자리에서 가장 가까운 데(꼭대기에서 간 길이). 숨은 점은 None
    for (ps, far, *_), (*_, mid, _, _) in zip(lines, rows):
        near.append([far[min(range(len(ps)), key=lambda i: math.dist(ps[i], mid[nodes[m][0]]))] if nodes[m] and 0 < m < n else None for m in range(n + 1)])      # noqa: B023 이 자리에서만 부른다
    for part in (0.0, 0.25, 0.5, 0.75, 1.0):
        spots = []
        for line, own in zip(lines, near):
            step = line[1][-1] / n
            us = [m * step if v is None else (1 - part) * v + part * m * step for m, v in enumerate(own)]
            spots.append([(us[m - 1] + us[m + 1]) / 2 if own[m] is None and 0 < m < n else us[m] for m in range(n + 1)])
        if any(v - u < 0.2 * line[1][-1] / n for line, us in zip(lines, spots) for u, v in zip(us, us[1:])):
            continue
        got = [drawn(line, us, {m for m in range(1, n) if near[0][m] is None}) for line, us in zip(lines, spots)]
        if None in got:
            continue
        off = max(v[1] / max(1.0, 0.012 * line[4]) for v, line in zip(got, lines))      # 동그라미를 45도씩 곡선 하나로 그리면 반지름의 0.003배, 60도씩이면 0.01배 벗어난다
        tries.append((off, got))
        if off <= 1:
            break
    fit = [v for v in tries if max(q[1] for q in v[1]) <= SAME]      # 한도를 넘는 것은 빼고 고른다
    best = next((v for v in fit if v[0] <= min(q[0] for q in fit) + CLOSE), None)
    if best is None:
        return None
    return [{i: now[i] if math.dist(now[i], q) < 0.5 else q for i, q in v.items()} for (v, _), (_, _, _, now, *_) in zip(best[1], rows)]


def _apart(p, a, b):
    """점 p에서 토막 a-b까지의 거리."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = min(1.0, max(0.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(1e-9, dx * dx + dy * dy)))
    return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)


def _arc(p, u, q, v):
    """점 p에서 방향 u로 나가 점 q에 방향 v로 들어오는 원호를 둘로 나눈 곡선의 조절점 둘."""
    cross, dot = u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]
    s = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / cross
    x, turn = (p[0] + u[0] * s, p[1] + u[1] * s), abs(math.atan2(cross, dot))
    k = math.tan(turn / 4) / math.tan(turn / 2)
    return tuple(tuple(a[z] + (x[z] - a[z]) * k for z in (0, 1)) for a in (p, q))


def _sides(pts, on, end, least=0):
    """획의 끝 end(flat_ends)의 두 모서리에서 획을 거슬러 가는 옆 변의 토막들: 끝 변의 두 배 남짓한 길이까지, 적어도 least개."""
    idx, (first, many), _ = end
    out, two = [], (pts[idx[0]], pts[idx[-1]])
    for corner, i, z in zip(two, (idx[0], idx[-1]), (-1, 1)):
        run, long = [(*corner, True, None)], 0.0
        while (long < 2.2 * math.dist(*two) or not run[-1][2] or sum(p[2] or not q[2] for p, q in zip(run, run[1:])) < least) and len(run) <= many - len(idx):
            i = (i - first + z) % many + first
            long += math.dist(pts[i], run[-1][:2])
            run.append((*pts[i], on[i], i))
        out.append(_quads(run if run[-1][2] else [*run, (*two[z < 0], True, None)]))
    return out


def _round_heads(shapes, on, end, tips):
    """둥근 정도 100에서 획의 끝 end를 끝 변과 두 옆 변에 닿는 동그라미로 둥글린 것 {굵기: ({점의 번호: 새 자리}, 지금의 머리가 그 동그라미 밖으로 삐져나온 만큼: 반지름의 몇 배, 두 옆 변에서 동그라미가 닿는 데까지의 바로 바깥 자리들: 다른 획이 있으면 안 되는 곳)}.
    어느 굵기에서든 그럴 수 없는 끝이면 None. shapes: {굵기: (둥근 정도 0 · 50 · 100의 점들)}, tips: 옮기면 안 되는 점(다른 끝의 점, 먼저 둥글린 머리가 옮긴 점). 머리의 꼭대기 높이는 지금과 같다."""
    idx, (first, many), way = end
    if len(idx) != 8:
        return None
    seen, new = {}, {w: {} for w in shapes}
    for w, (sharp, _, now) in shapes.items():
        A, C = sharp[idx[0]], sharp[idx[-1]]
        wide = math.dist(A, C)
        if wide < TINY:
            return None
        n, sides = (way * (C[1] - A[1]) / wide, way * (A[0] - C[0]) / wide), _sides(sharp, on, end)
        out = max((now[i][0] - A[0]) * n[0] + (now[i][1] - A[1]) * n[1] for i in idx)
        got = _inscribed(*((x + n[0] * out, y + n[1] * out) for x, y in (A, C)), sides, n)
        if not got or not ROOM[0] <= got[1] / wide <= ROOM[1]:
            return None
        c, r, touch = got
        spots = [_spot(Q[k], t) for Q, (_, k, t) in zip(sides, touch)]
        if max(math.dist(p, v) for (p, _), v in zip(spots, (A, C))) > ROOM[2] * wide or not any(q[1] for Q, (_, k, _) in zip(sides, touch) for q in Q[:k + 1]):
            return None
        seen[w] = ((C[0] - A[0]) / wide, (C[1] - A[1]) / wide), sides, c, r, touch, spots, (c[0] + n[0] * r, c[1] + n[1] * r)
    for z, four in enumerate((idx[:4], idx[:3:-1])):
        rows = [(sides[z], *touch[z][1:], shapes[w][2], shapes[w][1], c, top) for w, (_, sides, c, _, touch, _, top) in seen.items()]
        kinds = {(k, _nearest(Q, now[four[0]])[1:] < (k, t)) for Q, k, t, now, *_ in rows}      # 닿는 토막, 닿는 자리가 지금 둥글리기 시작한 자리보다 깊은가
        moved, ways = None, []
        last = [k if Q[k][1] is None else next((m for m in range(k, len(Q)) if Q[m][3][1] is not None), None) for Q, k, *_ in rows]
        if None not in last:                     # 옆 변의 토막 수는 굵기마다 다르다(길이로 끊는다) → 모자란 굵기에서는 더 거슬러 간다
            far = [(Q if len(Q) > max(last) else _sides(shapes[w][0], on, end, max(last) + 1)[z], *rest) for w, (Q, *rest) in zip(shapes, rows)]
            if all(len(Q) > max(last) for Q, *_ in far):
                ways.append(lambda: _spread(far, four, max(last)))      # noqa: B023 바로 아래에서만 부른다

        def cut():
            """닿는 자리에서 옆 변을 자르고, 거기서 꼭대기까지를 모서리의 점 넷으로 그린다."""
            out = []
            for (Q, k, t, now, _, _, top), (along, *_, spots, _) in zip(rows, seen.values()):      # noqa: B023
                (p, d), e = spots[z], (along[0] * (-1) ** z, along[1] * (-1) ** z)      # noqa: B023
                one = _shorten(Q, k, t, now, now[four[0]])      # noqa: B023
                if one is None or abs(d[0] * e[1] - d[1] * e[0]) < 0.1:
                    return None
                out.append({**one, **dict(zip(four, (p, *_arc(p, (-d[0], -d[1]), top, e), top)))})      # noqa: B023
            return out

        ways.insert(0 if len(kinds) == 1 and not next(iter(kinds))[1] else len(ways), cut)
        for one in ways:
            moved = moved or one()
        if moved is None or any(i in tips and q != shapes[w][2][i] for w, v in zip(shapes, moved) for i, q in v.items()):
            return None
        for w, v in zip(shapes, moved):
            new[w].update(v)
    for w, (_, sides, c, r, touch, spots, _) in seen.items():
        now = shapes[w][2]
        ring = _flatten([(*now[i], on[i]) for i in range(first, first + many)])
        ring = [q for q, before in zip(ring, ring[-1:] + ring) if math.dist(q, before) > 0.05]
        a, b, mid = (min(range(len(ring)), key=lambda i: math.dist(ring[i], q)) for q in (spots[0][0], spots[1][0], now[idx[3]]))      # noqa: B023 이 자리에서만 부른다
        path = [(a + k) % len(ring) for k in range((b - a) % len(ring) + 1)]
        if mid not in path:
            path = [(b + k) % len(ring) for k in range((a - b) % len(ring) + 1)]
        beside = [(x + z * v * way * AHEAD, y - z * u * way * AHEAD) for Q, (_, k, t), z in zip(sides, touch, (-1, 1)) for j in range(k + 1) for f in (0.5, 1.0) for (x, y), (u, v) in [_spot(Q[j], f * (t if j == k else 1.0))] if u or v]      # 길이가 0인 토막(한자리에 모인 귀퉁이의 점들)에는 바깥이 없다
        new[w] = new[w], max(math.dist(ring[i], c) for i in path) / r - 1, beside
    return new


def _hide(now, moved, ends, begin, on):
    """물러난 끝의 제 귀퉁이가 이웃 획 밖으로 조금(2 × SAME 안) 드러난 것(ʂ: 아래 끝의 왼쪽 귀퉁이가 기둥의 둥근 모서리 밖으로 5단위 나와 뾰족한 턱이 진다)을 끝 변을 따라 이웃 획 속으로 되넣는다. 물러나기 전에 덮여 있던 귀퉁이만 본다.
    now · moved · begin · on은 _tuck의 것. 반환: {점의 번호: 움직일 만큼: moved까지 더한 것}."""
    new, out = [(x + moved[i][0], y + moved[i][1]) if i in moved else (x, y) for i, (x, y) in enumerate(now)], {}
    old_, new_ = ({k: _flatten([(*pts[i], on[i]) for i in range(k, e)]) for k, e in zip(begin, begin[1:]) if e - k > 2} for pts in (now, new))
    covered = lambda polys, first, x, y: sum(_winding(P, x, y) for k, P in polys.items() if k != first) != 0
    for idx, (first, _), _ in ends:
        a, b = new[idx[0]], new[idx[-1]]
        wide = math.dist(a, b)
        if wide < TINY:
            continue
        ex, ey = (b[0] - a[0]) / wide, (b[1] - a[1]) / wide
        for i, z in ((idx[0], 1), (idx[-1], -1)):
            seen = lambda polys, pts, far: not covered(polys, first, pts[i][0] + z * ex * far, pts[i][1] + z * ey * far)      # noqa: B023 귀퉁이에서 끝 변을 따라 far만큼 들어간 자리가 드러나 있는가
            if not seen(new_, new, 0) or seen(old_, now, 1):
                continue
            far = next((k / 2 for k in range(1, int(4 * SAME) + 1) if not seen(new_, new, k / 2)), None)
            if far:
                out[i] = new[i][0] + z * ex * (far + 0.5) - now[i][0], new[i][1] + z * ey * (far + 0.5) - now[i][1]
    return out


def follow_ends(font, bench, plan, scale, twins):
    """라틴 크기의 그림에서 획의 끝이 둥글어지며 밖으로 나가는 길이를 Allo의 규칙대로 줄인다. Allo의 획은 글줄의 기준선(ZONES)에서 끝날 때만 조금 나가고(둥근 정도 50 · 100에서 아래 끝 10 · 20, 굵기 900은 8 · 17단위,
    소문자와 l의 위 끝 6 · 12, 대문자의 위 끝 8 · 17) 옆으로 · 비스듬히 끝나거나 다른 높이에서 끝나면 나가지 않는다(T의 가로획 · t의 위 끝 · c의 갈고리 · ц의 꼬리 · 첨자 · 기호: 글자 전체를 쟀다). 엔진은 깎인 넓이만큼 밀어 굵은 글자일수록 어디서나
    더 나간다(굵기 900에서 21 · 43단위) → ƙ의 발이 k보다 26단위 내려오고 τ의 가로획은 양쪽 여백을 32단위씩 먹는다.
    끝의 점들을 두 옆 변을 따라 함께 옮겨 둥근 머리의 모양은 그대로다(_draw_back). 옆 변이 휜 획에서는 모서리의 조절점만 휜 만큼 돌린다. 옆 변이 모자라면(짧은 줄) 남은 만큼은 머리를 눌러 줄인다: 머리의 길이의 1/3까지.
    기준선에서 덜 나간 끝은 기본 굵기의 둥근 정도 100에서 조금이라도(SAME) 나가는 것만 규칙만큼 내민다: 엔진은 가는 굵기의 비스듬한 획을 2-5단위만 내보내 ƙ의 기둥과 다리가 16단위 어긋나고(Allo의 k는 둘 다 20),
    ν · ϻ의 뾰족한 밑은 기본 굵기에서도 13-15단위에 그친다. 가로획의 변과 Г의 귀퉁이는 0이라 걸리지 않는다. 갈고리의 이음과 다른 획에 덮인 끝은 그대로 둔다.
    비스듬히 잘린 휜 획(ε · ③ · Ⓖ의 끝)은 두 귀퉁이를 따로 둥글리면 굵은 글자의 둥근 정도 100에서 나뭇잎처럼 뾰족해진다. Allo는 휜 획의 끝을 끝 변과 두 옆 변에 닿는 동그라미로 둥글린다 → 그 동그라미보다 ORB 넘게 삐져나오는 굵기가 있는 끝은
    모든 굵기의 둥근 정도 100을 그 동그라미로 바꾼다(_round_heads). 기준선에 선 곧은 획(ν · λ)은 Allo도 두 귀퉁이를 따로 둥글리므로(v · x) 그대로 둔다. 기본 시각 크기에서만 본다: 시각 크기에 맞추는 일(follow_opsz)은 다 된 모양에 한다.
    결합 기호 · 첨자 · 코드 없는 부품(꼬리 · 가로줄)은 기준선에 서는 것이 아니라서 나가지 않는다. 부품은 원본이 짠 글자에서 다른 획에 덮이는 끝(꼬리의 위 끝)도 그대로 둔다. scale: 라틴 크기의 크기 비율, twins: {글리프: 점이 둥근 짝}.
    반환: ([(글리프, 가장 많이 줄인 만큼)], [(글리프, 머리를 누른 만큼)], [(글리프, 그래도 남은 만큼)], [이웃 획의 귀퉁이가 드러난 채인 글리프], [(글리프, 동그란 머리로 바꾼 끝의 수)], [(글리프, 사이의 굵기에서 그럴 수 없어 그대로 둔 끝의 수)])."""
    cm, tiny, done, flatter, left, open_, orbs, lost = font.getBestCmap(), plan.layout.small(), [], [], [], [], [], []
    spot = lambda w, r: (w, HOME[1]) if r == 50 else (w, HOME[1], r)
    tip = lambda up, ch, w, r: bench.box(cm[ord(ch)], spot(w, r))[3 if up else 1]
    src, users = plan.kr.getGlyphSet(location={"wght": HOME[0]}, normalized=False), defaultdict(list)
    for g, _, grp, ours, _ in plan.comps.values():
        rp = RecordingPen()
        src[g].draw(rp)
        ps = [(v[0], v[1]) for op, v in rp.value if op == "addComponent"]
        for i, o in enumerate(ours) if grp == "latin" and len(ps) == len(ours) > 1 else ():
            users[o].append((ps, i))

    def buried(part, spots):
        """원본이 부품 part로 짠 글자의 반 넘게에서, 부품의 좌표로 spots의 자리 셋 가운데 둘 이상을 다른 부품이 덮는가. 한두 글자(Ҿ의 꼬리)에서만 묻히는 끝은 나머지 글자에서 보이는 끝이다."""
        many = 0
        for ps, i in users[part]:
            t, hits = ps[i][1], 0
            for x, y in spots:
                u, v = x / scale * t[0] + y / scale * t[2] + t[4], x / scale * t[1] + y / scale * t[3] + t[5]
                hits += sum(_winding(_flatten([(a * s[0] + b * s[2] + s[4], a * s[1] + b * s[3] + s[5], on) for a, b, on in c]), u, v)
                            for j, (q, s) in enumerate(ps) if j != i for c in Gauge.contours(src, q)[0] if len(c) > 2) != 0
            many += hits > 1
        return 2 * many > len(users[part])

    for first, key, drawn, cps, _ in plan.items:
        use = {*cps, *plan.stands.get(first, ())}
        sits = drawn not in tiny and any(U.category(chr(c))[0] != "M" and not is_script(c) for c in use)      # 글줄의 기준선에 서는 것(℠은 떠 있다)
        names, finer = list(dict.fromkeys((first, twins.get(first, first)))) if key in ("la", "lk") and drawn not in plan.carved else [], {}
        for name in names:                           # 다시 셈할 글자는 뒤에 덧붙는다(finer: 그 글자의 마디)
            ends = flat_ends(bench, name)
            if not ends:
                continue
            own, on = finer[name][0] if name in finer else bench.knots(name), [f & 1 for f in font["glyf"][name].flags]      # 엔진이 따로 둔 굵기의 마디(₥의 736). 거기서도 잰다
            all_ = (*WEIGHTS, *(w for _, w in own))
            at = {(w, r): _coords(bench.sets[spot(w, r)], name) for w in all_ for r in (0, 50, 100)}
            go, ride, most, squeezed, rest, bare = {k: {} for k in at}, {k: {} for k in at}, 0.0, 0.0, 0.0, 0      # {(굵기, 둥근 정도): {점의 번호: 움직일 만큼}}: ride: 물러난 끝을 따라가는 이웃 획의 귀퉁이
            tips = {i for idx, *_ in ends for i in idx}
            begin = [0] + [e + 1 for e in font["glyf"][name].endPtsOfContours]
            corners = [(k, q) for k, e in zip(begin, begin[1:]) if not _dot(*(at[HOME[0], r][k:e] for r in (0, 100))) for q, turn in _corners(at[HOME[0], 0], k, e) if abs(turn) > BENT]      # [(윤곽의 첫 점, 모서리의 점들) …]. 점은 획이 아니다
            polys = {w: [_flatten(c) for c in Gauge.contours(bench.sets[spot(w, 0)], name)[0] if len(c) > 2] for w in all_}
            black = _strokes(bench, name, Gauge.contours(bench.sets[(*HOME, 0)], name)[0])[1]
            rims = []                                # 끝마다 ({굵기: (한쪽 모서리, 변의 방향, 변의 길이, 나가는 쪽)}, {굵기: 앞이 비어 있는가}, 위쪽인가, 기준선의 본, {굵기: 두 옆이 비어 있는가}). 어느 굵기에서 변이 없으면 None

            def solid(w, x, y):
                """굵기 w의 각진 모양에서 그 자리에 획이 있는가. 검은 도형 속의 흰 글자는 거꾸로다."""
                return bool(sum(_winding(P, x, y) for P in polys[w])) != black      # noqa: B023 이 자리에서만 부른다

            def beside(w, rim, path, z):
                """끝의 한쪽 모서리에서 획을 거슬러 가는 변(path: pulled)의 바깥이 비어 있는가."""
                (_, (ex, ey), wide, _), (a, *back) = rim[w], (at[w, 0][i] for i in path)      # noqa: B023
                b = next((q for q in back if math.dist(a, q) > SAME), None)
                if b is None:
                    return True
                far = math.dist(a, b)
                x, y = (b[0] - a[0]) / far, (b[1] - a[1]) / far
                u, v = (-y, x) if (x * ey - y * ex) * (1 if z else -1) > 0 else (y, -x)
                return not any(solid(w, a[0] + x * d + u * AHEAD, a[1] + y * d + v * AHEAD) for d in (AHEAD, min(far, wide / 2)))

            for end in ends:
                idx, _, way = end
                rim = {}
                for w in all_:
                    p, q = at[w, 0][idx[0]], at[w, 0][idx[-1]]
                    wide = math.dist(p, q)
                    if wide > 1:
                        ex, ey = (q[0] - p[0]) / wide, (q[1] - p[1]) / wide
                        rim[w] = p, (ex, ey), wide, (way * ey, -way * ex)
                if len(rim) < len(all_):
                    rims.append(None)
                    continue
                up, ch = rim[HOME[0]][3][1] > 0, None
                if sits and abs(rim[HOME[0]][3][1]) > 0.999:
                    high = {w: (max if up else min)(at[w, 0][i][1] for i in idx) for w in WEIGHTS}
                    ch = next((c for c in ZONES[up] if all(abs(high[w] - tip(up, c, w, 0)) <= EVEN for w in WEIGHTS)), None)
                ahead = {w: [(p[0] + ex * wide * k + nx * AHEAD, p[1] + ey * wide * k + ny * AHEAD) for k in (0.1, 0.5, 0.9)] for w, (p, (ex, ey), wide, (nx, ny)) in rim.items()}
                sunk = not use and buried(first, ahead[HOME[0]])
                rims.append((rim, {w: not sunk and sum(solid(w, *xy) for xy in v) < 2 for w, v in ahead.items()}, up, ch, {w: [beside(w, rim, path, z) for z, path in enumerate(pulled(end))] for w in rim}))
            true = None                              # 끝마다 기본 굵기에서 둥글어질 때 나가는 기준선의 끝인가. Г의 왼쪽 위 귀퉁이는 기준선에 있어도 나가지 않는다
            for w, r in ((w, r) for w in all_ for r in (50, 100)):
                now, sharp, tall, more = at[w, r], at[w, 0], [], []

                def past(w, r, idx, rim):
                    """끝 하나의 (꼭대기의 높이, 규칙보다 더 나간 만큼: 모자라면 음수, 나간 만큼)."""
                    (_, _, _, (nx, ny)), _, up, ch, _ = rim[0][w], *rim[1:]
                    high, flat = (max(q[i][0] * nx + q[i][1] * ny for i in idx) for q in (at[w, r], at[w, 0]))      # noqa: B023 이 자리에서만 부른다
                    return high, high - flat - ((tip(up, ch, w, r) - tip(up, ch, w, 0)) * (1 if up else -1) if ch else 0.0), high - flat

                if true is None:
                    true = [bool(rim and rim[3] and rim[1][HOME[0]] and past(HOME[0], 100, idx, rim)[2] > SAME) for (idx, *_), rim in zip(ends, rims)]
                for (idx, *_), rim, real in zip(ends, rims, true):
                    high, d, _ = past(w, r, idx, rim) if rim else (0.0, 0.0, 0.0)
                    tall.append(high)
                    more.append(d if rim and rim[1][w] and (d > 0 or real) else 0.0)

                go[w, r], ride[w, r], *got = _pull(ends, rims, more, tall, now, sharp, on, corners, begin, w)
                most, squeezed, rest = map(max, zip((most, squeezed, rest), got))
            round_, set_ = 0, set()                  # set_: 먼저 본 끝의 머리가 자리를 정한 점(◌̮는 두 끝이 바깥 변 하나를 함께 쓴다)
            for end, rim in zip(ends, rims):         # 비스듬히 잘린 휜 획의 머리
                if not rim or rim[3] or not all(rim[1].values()):
                    continue
                others = tips - set(end[0])
                side = {i for path in pulled(end) for i in path} - others - set(end[0]) - set_      # 물리느라 옮긴 옆 변의 점: 물린 만큼은 버리고 각진 모양의 옆 변에서 다시 셈한다
                was = {w: (at[w, 0], *([(x + u, y + v) for (x, y), (u, v) in zip(at[w, r], ((0.0, 0.0) if i in side and r == 100 else go[w, r].get(i, (0.0, 0.0)) for i in range(len(on))))] for r in (50, 100))) for w in all_}
                new = _round_heads(was, on, end, others | set_)
                if not new or max(v[1] for v in new.values()) <= ORB or any(solid(w, *q) for w, v in new.items() for q in v[2]):
                    continue
                round_ += 1
                for w, (to, *_) in new.items():
                    for i in side:
                        go[w, 100].pop(i, None)
                    go[w, 100].update((i, (x - at[w, 100][i][0], y - at[w, 100][i][1])) for i, (x, y) in to.items())
                    set_.update(i for i, q in to.items() if q != was[w][2][i])
            fill = [bench.knot(w) for w in HALFWAY if all(abs(w - v) > NEAR for v in all_)] if round_ else []
            if fill:                                 # 동그란 머리로 바꿀 글자다: 그 사이의 굵기에도 마디를 두고 처음부터 다시 셈한다
                finer[name] = sorted(own + fill), round_
                names.append(name)
                continue
            if round_ < finer.get(name, (0, 0))[1]:  # 사이의 굵기에서는 그럴 수 없는 머리가 있다
                lost.append((name, finer[name][1] - round_))
            if round_:
                orbs.append((name, round_))
            for w, r in ((w, r) for w in all_ for r in (50, 100)) if len(begin) > 2 else ():
                if go[w, r]:
                    near = [(k, q) for k, q in corners if not any(i in go[w, r] for i in q)]
                    hidden, stuck = _tuck(at[w, r], {**ride[w, r], **go[w, r]}, near, begin, on)
                    ride[w, r].update(hidden)
                    inside = _hide(at[w, r], {**ride[w, r], **go[w, r]}, ends, begin, on)
                    go[w, r].update(inside)
                    bare += _tuck(at[w, r], {**ride[w, r], **go[w, r]}, near, begin, on)[1] if stuck and inside else stuck      # 제 귀퉁이를 되넣으면 함께 덮이는 것은 뺀다
            if most > 1.5 or round_:                 # 제 힘으로 물러난 점은 제 것을 쓴다
                move = {k: [v for i in range(len(on)) for v in go[k].get(i) or ride[k].get(i, (0.0, 0.0))] for k in at}
                settle(font, bench, name, {s: move[s[0], s[2] if len(s) > 2 else 50] for s in bench.spots + bench.bent})
                for w, zone, a, b, t in bench.between(own):
                    d50, d100 = ([otRound(m - p - (q - p) * t) for m, p, q in zip(*(move[k, r] for k in (w, a, b)))] for r in (50, 100))
                    if max(map(abs, d50 + d100)) > 1.5:
                        for rond, row in ((None, d50), ((-1.0, -1.0, 0.0), [-x for x in d50]), ((0.0, 1.0, 1.0), [q - p for p, q in zip(d50, d100)])):
                            font["gvar"].variations[name].append(TupleVariation({"wght": zone, **({"ROND": rond} if rond else {})}, list(zip(row[::2], row[1::2])) + [(0, 0)] * 4))
                bench.forget(name)
            if most > 1.5:
                done.append((name, round(most)))
            if bare:
                open_.append(name)
            for v, into in ((squeezed, flatter), (rest, left)):
                if v > SAME:
                    into.append((name, round(v)))
    return done, flatter, left, open_, orbs, lost


def odd_corners(at, ends, wide):
    """둥근 정도 100에서는 둥근 머리(벌어진 길이가 wide 이상)가 되는데 50에서만 각진 채인 볼록한 모서리 [[점의 번호 …] …]. at: {둥근 정도: 점들}, ends: 윤곽마다 끝 점의 번호."""
    out, begin = [], [0] + [e + 1 for e in ends]
    way = max((_turning(at[0][k:e]) for k, e in zip(begin, begin[1:])), key=abs)      # 가장 넓은 윤곽(획의 테두리)이 도는 쪽
    for q, turn in (v for k, e in zip(begin, begin[1:]) for v in _corners(at[0], k, e)):
        half, full = (max(math.dist(at[r][i], at[r][q[0]]) for i in q) for r in (50, 100))
        if len(q) > 3 and half <= 2 and full >= wide and turn * way > 0:
            out.append(q)
    return out


def even_corners(font, bench, plan):
    """라틴 크기의 그림에서 둥근 정도 50에서만 각진 채 남은 귀퉁이(엔진은 둥근 정도 두 단계를 따로 판단한다: 굵기 900의 ʂ)를 0과 100의 가운데 모양으로 둔다. 가장 가는 · 굵은 굵기만 본다.
    사이 굵기는 엔진이 따로 계산한 마디가 있으므로, 가장 가까운 마디와 그 굵기 사이에만 싣는다. 둥근 정도 0 · 100의 모양은 그대로다. 반환: [(글리프, 굵기) …]."""
    var, stem, done = font["gvar"].variations, font.getBestCmap()[ord("l")], []
    for name in dict.fromkeys(it[0] for it in plan.items if it[1] in ("la", "lk")):
        g = font["glyf"][name]
        for w, side in ((WEIGHTS[0], -1), (WEIGHTS[-1], 1)) if g.numberOfContours > 1 else ():
            at = {r: _coords(bench.sets[(w, HOME[1]) if r == 50 else (w, HOME[1], r)], name) for r in (0, 50, 100)}
            b = bench.box(stem, (w, HOME[1], 0))
            odd = {i for q in odd_corners(at, g.endPtsOfContours, (b[2] - b[0]) / 2) for i in q}
            if not odd:
                continue
            near = max((t.axes["wght"][1] * side for t in var[name] if "wght" in t.axes and 0 < t.axes["wght"][1] * side < 1), default=0.0) * side
            go = [tuple(otRound((at[0][i][z] + at[100][i][z]) / 2 - at[50][i][z]) if i in odd else 0 for z in (0, 1)) for i in range(len(g.coordinates))] + [(0, 0)] * 4
            for rond, k in ((None, 1), ((-1.0, -1.0, 0.0), -1), ((0.0, 1.0, 1.0), -1)):
                var[name].append(TupleVariation({"wght": (near, 1.0, 1.0) if side > 0 else (-1.0, -1.0, near), **({"ROND": rond} if rond else {})}, [(x * k, y * k) for x, y in go]))
            bench.forget(name)
            done.append((name, w))
    return done


def turned_legs(font, bench, plan, names):
    """names(제 윤곽으로 푼 글리프) 가운데 위로 뻗은 Allo의 글자를 뒤집은 것(ɥ = h, ʞ = k)의 다리를 p의 다리와 같은 깊이까지만 둔다: 그대로는 32단위, 시각 크기 32에서는 115단위 더 길다.
    반환: [(글리프, 가장 많이 줄인 만큼)]."""
    ref, done = font.getBestCmap()[ord("p")], []
    for name in names:
        _, cps, grp, ours, _ = plan.comps.get(name, (None, (), None, (), None))
        if grp != "latin" or len(ours) != 1 or not any(map(is_letter, cps)):
            continue
        g, sharp = font["glyf"][name], (*HOME, 0)
        cs, start = Gauge.contours(bench.sets[sharp], name)[0], [0] + [e + 1 for e in g.endPtsOfContours]
        low = lambda s, idx: min(_coords(bench.sets[s], name)[i][1] for i in idx)      # noqa: B023
        legs = [[start[i] + j for j in run] for i, c in enumerate(cs) for run, way in stretches(c, -NEAR, up=False) if way and abs(way[0]) < math.sin(STEEP)]
        legs = [idx for idx in legs if low(sharp, idx) < bench.box(ref, sharp)[1] - SAME]
        if not legs:
            continue
        go, most = {}, 0.0
        for s in bench.spots + bench.bent:
            row = [0.0] * (2 * len(g.coordinates))
            for idx in legs:
                d = bench.box(ref, s)[1] - low(s, idx)
                most = max(most, abs(d))
                for i in idx:
                    row[2 * i + 1] = d
            go[s] = row
        settle(font, bench, name, go)
        done.append((name, round(most)))
    return done


def follow_bars(font, bench, plan, allo_names):
    """글자의 폭만큼 그은 줄(Ɏ · ɏ의 가로줄)의 두 끝을 바탕 글자의 그림이 둥근 정도에 따라 좁아지는 만큼 안으로 옮긴다: Allo의 Y는 굵기 900에서 1,476 → 1,302 → 1,196단위로 좁아지는데
    줄이 그대로면 폭 밖으로 109단위 나와 옆 글자에 닿는다. 두 끝의 모양은 그대로 옮긴다. 줄이 바탕의 폭과 거의 같은지는 원본의 기본 굵기에서 본다(두 끝의 차가 NEAR × 1.5 안).
    한 글자만 쓰는 그림이어야 한다. 반환: [(글자, 줄)]"""
    glyf, used, done = font["glyf"], Counter(o for v in plan.comps.values() for o in v[3]), []
    src = plan.kr.getGlyphSet(location={"wght": HOME[0]}, normalized=False)

    def ink(g):
        bp = BoundsPen(src)
        src[g].draw(bp)
        return bp.bounds or (0, 0, 0, 0)

    for name, (g, cps, grp, ours, turn) in plan.comps.items():
        if turn or grp != "latin" or len(ours) < 2 or ours[0] not in allo_names or not bench.follows(ours[0]):
            continue
        rp = RecordingPen()
        src[g].draw(rp)
        ps = [(v[0], v[1]) for op, v in rp.value if op == "addComponent"]
        if len(ps) != len(ours):
            continue
        boxes = [placed(t_, ink(q)) for q, t_ in ps]
        for o, b in zip(ours[1:], boxes[1:]):
            if o in allo_names or o in plan.comps or used[o] != 1 or glyf[o].isComposite() or max(abs(b[0] - boxes[0][0]), abs(b[2] - boxes[0][2])) > 1.5 * NEAR:
                continue
            go = {}
            for s in bench.spots + bench.bent:
                sharp, co = (*s[:2], 0), _coords(bench.sets[s], o)
                wide, base = ([v[2] - v[0] for v in (bench.box(q, sharp), bench.box(q, s))] for q in (o, ours[0]))
                d, mid_ = (wide[1] - wide[0] + base[0] - base[1]) / 2, sum(bench.box(o, s)[::2]) / 2
                go[s] = [v for x, _ in co for v in (d if x < mid_ else -d, 0)]
            settle(font, bench, o, go)
            done.append((name, o))
    return done


def _coords(gs, name):
    """그 자리에서의 점(차례는 glyf와 같다)."""
    class P:
        def __init__(self):
            self.pts = []

        def beginPath(self, **k):
            pass

        def endPath(self):
            pass

        def addPoint(self, pt, segmentType=None, **k):
            self.pts.append(pt)

    p = P()
    gs[name].drawPoints(p)
    return p.pts


# ── 부품으로 짜는 글자 ──
def grips(kr, weights, scale):
    """원본의 결합 기호마다 붙임점의 가로가 놓인 자리 {원본의 기호: {굵기: (상자에서의 비율, 가운데에서 벗어난 만큼 × 크기 비율)}}. weights: {우리 굵기: 원본 굵기}."""
    axes, t, store, seen, out = kr["fvar"].axes, kr["GPOS"].table, kr["GDEF"].table.VarStore, {}, defaultdict(dict)
    ax = next(a for a in axes if a.axisTag == "wght")
    for i in sorted({i for r in t.FeatureList.FeatureRecord if r.FeatureTag == "mark" for i in r.Feature.LookupListIndex}):
        for st in (getattr(q, "ExtSubTable", q) for q in t.LookupList.Lookup[i].SubTable):
            for m, r in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord) if type(st).__name__ == "MarkBasePos" else ():
                seen.setdefault(m, r.MarkAnchor)
    for w, p in weights.items():
        p = min(p, ax.maxValue)
        inst = VarStoreInstancer(store, axes, {"wght": normalizeValue(p, (ax.minValue, ax.defaultValue, ax.maxValue))})
        gs = kr.getGlyphSet(location={"wght": p}, normalized=False)
        for m, a in seen.items():
            pen, dev = BoundsPen(gs), getattr(a, "XDeviceTable", None)
            gs[m].draw(pen)
            if pen.bounds:
                x0, _, x1, _ = pen.bounds
                x = a.XCoordinate + (inst[(dev.StartSize << 16) + dev.EndSize] if dev is not None and dev.DeltaFormat == 0x8000 else 0)
                out[m][w] = (x - x0) / max(1, x1 - x0), (x - (x0 + x1) / 2) * scale
    return out


class Seats:
    """Allo의 글자에 Allo의 표식을 얹는 자리. Allo가 é를 짤 때 쓴 값에서 배운다."""

    def __init__(self, allo_names, bench, lent=(), held=None):
        """lent: 붙임점을 배워 둘 Allo의 기호(Plan.lent): 붙임점이 있는 것은 그대로 쓴다. held: 새 기호의 붙임점(grips)."""
        self.held = held or {}
        self.b, self.names, self.based, self.aside, font = bench, frozenset(allo_names), {}, {}, bench.font      # based · aside: ground를 보라
        self.att = {s: {} for s in bench.spots}      # {자리: {(무리, 바탕): 붙임점}} 과 표식의 붙임점
        self.own = {s: {} for s in bench.spots}
        store = font["GDEF"].table.VarStore if getattr(font["GDEF"].table, "VarStore", None) else None
        axes = font["fvar"].axes
        inst = {s: VarStoreInstancer(store, axes, bench.norm[s]) if store else None for s in bench.spots}

        def xy(a, s):
            x, y = a.XCoordinate, a.YCoordinate
            for t, dev in ((0, getattr(a, "XDeviceTable", None)), (1, getattr(a, "YDeviceTable", None))):
                if dev is not None and dev.DeltaFormat == 0x8000:
                    d = inst[s][(dev.StartSize << 16) + dev.EndSize]
                    x, y = (x + d, y) if t == 0 else (x, y + d)
            return x, y

        k = 0
        for lk in font["GPOS"].table.LookupList.Lookup:
            for st in lk.SubTable:
                st = getattr(st, "ExtSubTable", st)
                if type(st).__name__ != "MarkBasePos":
                    continue
                for s in bench.spots:
                    for g, r in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord):
                        self.own[s][g] = (k, r.Class), xy(r.MarkAnchor, s)
                    for g, r in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord):
                        for i, a in enumerate(r.BaseAnchor):
                            if a is not None:
                                self.att[s][(k, i), g] = xy(a, s)
                k += 1
        # 형제 합성 글자에서 배운 것: (바탕, 무리)마다 (표식, 붙임점과의 어긋남, 그 표식을 얹은 글자인가). i · j의 점은 글자의 일부라 같은 점을 얹은 ċ · ė보다 46단위 높다: 바탕이 같은 글자(ɉ)만 따른다
        self.off = {s: defaultdict(list) for s in bench.spots}
        self.under = {s: defaultdict(list) for s in bench.spots}   # 아래에 붙인 표식의 세로 자리(글자마다 같다)
        self.dots = {s: {} for s in bench.spots}                   # {바탕: 그 아래 점의 가운데}(ạ · Ẹ)
        glyf, code = font["glyf"], {g: c for c, g in font.getBestCmap().items() if g in self.names and not private(c)}
        meant = lambda g: code.get(g, code.get(g.split(".")[0]))      # 코드가 없는 다른 모양(å.1)은 바탕 글자의 뜻이다. Allo는 거기에 사용자 영역의 코드를 달아 두었다
        bare = {g: font.getBestCmap().get(ord(U.normalize("NFD", chr(c))[0])) for g, c in code.items()}      # 기호를 따로 칠 때의 바탕 글자
        for g in sorted(allo_names):                               # 집합의 차례는 파이썬을 켤 때마다 다르다
            if not glyf[g].isComposite() or len(glyf[g].components) < 2:
                continue
            for s in bench.spots:
                ps = bench.parts(g, s)
                b, t0 = ps[0]
                for m, t in ps[1:]:
                    if m not in self.own[s]:
                        continue
                    side = self._side(b, m, t, s)
                    cls, a = self.own[s][m]
                    at, own = (self.att[s].get((cls, q)) for q in (b, bare.get(g)))
                    at = own if at and own and abs(own[1] - at[1]) < 1 else at      # Allo는 Ќ를 K의 그림으로 짜면서 자리는 К의 붙임점으로 정했다: K와 견주면 두 붙임점의 차이가 K의 어긋남이 된다
                    if side == "below" and m == "dotaccentcomb":
                        self.under[s][m].append(t[5] - t0[5])
                        if len(ps) == 2:
                            self.dots[s][b] = sum(bench.box(m, s)[::2]) / 2 + t[4] - t0[4]
                        continue
                    off = at and (t[4] - t0[4] - at[0] + a[0], t[5] - t0[5] - at[1] + a[1])
                    if off and max(map(abs, off)) <= FAR:              # 멀리 놓은 것은 다른 뜻의 자리다(Ŀ의 가운뎃점)
                        self.off[s][b, cls].append((m, *off, None not in (meant(g), meant(m)) and chr(meant(m)) in U.normalize("NFD", chr(meant(g)))))

        # 높이의 약속: 소문자 높이의 글자와 대문자의 위 붙임점(refs), 표식의 기준 높이(zero), 표식과 붙임점 사이의 가장 좁은 틈(gap). 새 글자와 새 표식이 이것을 따른다
        cm = font.getBestCmap()
        # Allo가 위 끝이 l과 같은 글자(đ · ħ · ћ)의 소문자 높이보다 위에 걸친 가로줄: {부품: {자리: 가운데 높이}}
        bars, (tall, low) = defaultdict(lambda: {s: [] for s in bench.spots}), (bench.box(cm[ord(c)], HOME)[3] for c in "lz")
        for g in sorted(allo_names):
            if glyf[g].isComposite() and len(glyf[g].components) == 2 and glyf[g].components[1].glyphName not in self.own[HOME]:
                a, b = (placed(t, bench.box(o, HOME)) for o, t in bench.parts(g, HOME))
                if abs(a[3] - tall) <= SAME and low < b[1] and b[3] < a[3] and b[0] < a[2] and a[0] < b[2]:
                    for s in bench.spots:
                        o, t = bench.parts(g, s)[1]
                        bars[o][s].append(sum(placed(t, bench.box(o, s))[1::2]) / 2)
        self.bars = {o: {s: statistics.median(v) for s, v in at.items()} for o, at in bars.items()}
        self.main = {230: self.own[HOME][cm[0x0301]][0], 220: self.own[HOME][cm[0x0323]][0]}
        self.refs = {s: tuple(self.att[s][self.main[230], cm[ord(c)]][1] for c in "oO") for s in bench.spots}
        self.zero, self.gap = {}, {}
        for side, cls in self.main.items():
            ms = [m for m, (c, _) in self.own[HOME].items() if c == cls]
            self.zero[side] = {s: statistics.median(self.own[s][m][1][1] for m in ms) for s in bench.spots}
            ms = [m for m in ms if self.own[HOME][m][1][1] == self.zero[side][HOME]]      # 대문자 전용 고리(Å)는 글자에 닿을 만큼 가까이 그린 것이라 뺀다
            self.gap[side] = {s: min(bench.box(m, s)[1] - self.own[s][m][1][1] if side == 230 else self.own[s][m][1][1] - bench.box(m, s)[3] for m in ms) for s in bench.spots}
        # Allo의 위 기호들이 시각 크기에 따라 붙임점(글자)에 다가가는 만큼의 가운데 값(시각 크기 32에서 굵기 400은 26, 900은 38단위). 그림이 시각 크기를 따르지 않는 새 기호가 이만큼 함께 다가간다
        ms = [cm[c] for c in range(0x300, 0x370) if cm.get(c) in self.names and self.own[HOME].get(cm[c], (None,))[0] == self.main[230]]
        away = lambda m, s: bench.box(m, s)[1] - self.own[s][m][1][1]
        self.lean = {s: statistics.median(away(m, s) - away(m, (s[0], HOME[1])) for m in ms) for s in bench.spots}
        # Allo가 합성 글자에는 얹지만 붙임점은 두지 않은 기호(˝): 얹은 자리들을 거꾸로 풀어 붙임점을 얻는다. Allo의 기호로 GPOS에 싣지는 않는다
        self.taught, seen = set(), defaultdict(lambda: {s: [] for s in bench.spots})
        for g in sorted(allo_names):
            if glyf[g].isComposite() and len(glyf[g].components) == 2 and glyf[g].components[1].glyphName in lent and glyf[g].components[1].glyphName not in self.own[HOME]:
                for s in bench.spots:
                    (b, t0), (m, t) = bench.parts(g, s)
                    at = self.att[s].get((self.main[230], b))
                    if at and self._side(b, m, t, s) == "above":
                        seen[m][s].append((at[0] - t[4] + t0[4], at[1] - t[5] + t0[5]))
        for m, at in seen.items():
            if all(at.values()):
                self.taught.add(m)
                for s in bench.spots:
                    self.own[s][m] = self.main[230], tuple(statistics.median(v) for v in zip(*at[s]))
        # 붙임점이 없는 Allo의 글자로 짠 Allo의 합성 글자(Ć · ț)에서 거꾸로 푼 붙임점 {자리: {(무리, 바탕): (x, y)}}. 여러 개면 가운뎃값이다
        rows = defaultdict(lambda: {s: [] for s in bench.spots})
        for g in sorted(allo_names):
            q = glyf[g]
            if not q.isComposite() or len(q.components) != 2 or any(hasattr(c, "transform") for c in q.components):
                continue
            a, m = (c.glyphName for c in q.components)
            cls = self.own[HOME].get(m, (None,))[0]
            if cls is None or m in self.taught or (cls, a) in self.att[HOME] or cls == self.main[230] and self._side(a, m, bench.parts(g, HOME)[1][1], HOME) == "below":      # 위의 점을 내려 쓴 것은 위의 자리를 말해 주지 않는다
                continue
            for s in bench.spots:
                (_, t0), (_, t) = bench.parts(g, s)
                rows[cls, a][s].append((t[4] - t0[4] + self.own[s][m][1][0], t[5] - t0[5] + self.own[s][m][1][1]))
        self.solved = {s: {k: tuple(statistics.median(v) for v in zip(*at[s])) for k, at in rows.items()} for s in bench.spots}

    def ground(self, name):
        """새로 짠 글리프 name이 Allo의 글자에 획을 더한 것(ɉ = ȷ + 가로줄, Қ = К + 꼬리)이고 위(아래) 끝이 그대로면 그 글자를 적어 둔다:
        기호는 그 글자에서와 같은 자리에 앉는다(ɉ의 점은 j의 점과 같은 높이다).
        aside: 맨 앞 부품이 글리프의 원점에서 옆으로 옮겨진 만큼(Ʉ · Ἂ · 큰 시각 크기의 ɨ: 부품의 부품까지 더한다). 거기서 배운 자리는 그만큼 옆으로 간다."""
        q = self.b.font["glyf"][name].components[0]
        if hasattr(q, "transform"):
            return
        inner = self.aside.get(q.glyphName, {})
        self.aside[name] = {s: self.b.parts(name, s)[0][1][4] + inner.get(s, 0) for s in self.b.spots}
        if q.y:
            return
        for side, i in (("above", 3), ("below", 1)):
            g = self.root(q.glyphName, side)
            if g in self.names and abs(self.b.box(g, HOME)[i] - self.b.box(name, HOME)[i]) <= 2:
                self.based[name, side] = g
        self.b._box.pop((name, HOME), None)          # 맞닿은 부품을 잇기(unfold) 전의 상자다

    def root(self, b, side):
        """기호를 b의 위(아래)에 얹을 때 자리를 배울 글자: Allo의 글자에 획을 더한 것이면 그 글자, 아니면 b."""
        return self.based.get((b, side), b)

    def lead(self, m, s):
        """표식 m의 맨 앞 부품을 끝까지 따라 내려가 만나는 (표식, 거기까지 옮긴 가로, 높이)."""
        x, y, glyf = 0, 0, self.b.font["glyf"]
        while m not in self.own[s] and glyf[m].isComposite() and not hasattr(glyf[m].components[0], "transform"):
            (m, t), *_ = self.b.parts(m, s)
            x, y = x + t[4], y + t[5]
        return m, x, y

    def sole(self, o, side, s):
        """부품 o가 Allo의 표식 하나를 옮겨 놓기만 한 것이고(띄어 쓰는 오고네크 ˛) 그 표식이 글자의 이 쪽에 붙는 것이면 (표식, o 안에서 놓인 가로, 높이). ǫ의 오고네크도 ę · ų처럼 Allo의 붙임점에 앉는다.
        위에 그려진 표식을 내려 아래 기호로 쓴 것(ṉ)은 붙임점의 뜻이 다르다."""
        q = self.b.font["glyf"][o]
        if o not in self.names and q.isComposite() and len(q.components) == 1:
            m, x, y = self.lead(o, s)
            if (self.own[s].get(m, (None,))[0] == self.main[230]) == (side == "above"):
                return m, x, y
        return o, 0, 0

    def low(self, m, s):
        """표식 m을 밑줄에 앉은 글자의 밑에 놓을 때 옮길 높이: Allo가 늘 쓰는 자리(위에 그려진 점: ạ), 아래에 그려진 표식은 0(ç). 위에 그려진 다른 표식은 None."""
        if self.under[s].get(m):
            return statistics.median(self.under[s][m])
        return None if m in self.own[s] and self.own[s][m][0] == self.main[230] else 0

    def mark_y(self, m, side, s):
        """표식 m의 붙임점 높이(side: 230 위 · 220 아래). 새 표식은 기준 높이이고, 글자에 너무 가까이 그려진 것은 Allo에서 글자에 가장 가까운 표식만큼 떼어 놓는다.
        Allo의 표식을 쌓은 것은 글자에 가까운 맨 앞 표식이 홀로 얹힐 때의 자리를 따른다(ǖ의 두 점은 ü와 같은 높이다)."""
        if m in self.own[s]:
            return self.own[s][m][1][1]
        first, _, y = self.lead(m, s)
        if self.own[s].get(first, (None,))[0] == self.main[side]:
            return self.own[s][first][1][1] + y
        h = (s[0], HOME[1])                          # 새 표식의 그림은 시각 크기를 따르지 않는다: 기본 시각 크기에서 정한 틈을, Allo의 기호들이 글자에 다가가는 만큼만 바꾼다
        box = self.b.box(m, h)
        if side != 230:
            return max(self.zero[side][h], box[3] + self.gap[side][h])
        gap = max(box[1] - self.zero[side][h], self.gap[side][h])
        return self.b.box(m, s)[1] - max(gap + self.lean[s], min(gap, self.gap[side][s]))      # Allo에서 글자에 가장 가까운 기호보다 더 다가가지는 않는다

    def _side(self, b, m, t, s):
        bb, mb = self.b.box(b, s), self.b.box(m, s)
        return "below" if (mb[1] + mb[3]) / 2 + t[5] < bb[1] + (bb[3] - bb[1]) * 0.25 else "above"

    def beneath(self, b, m, s):
        """표식 m의 가운데를 Allo의 아래 점이 b의 밑에 앉는 자리(ụ)에 맞출 때의 가로 자리. b에 아래 붙임점이 없으면 None.
        Allo에 점을 얹은 글자가 있으면 그 점의 자리다: 붙임점과 다를 수 있다(굵기 100의 Ẹ는 49단위 왼쪽)."""
        if b in self.dots[s]:
            return self.dots[s][b] - sum(self.b.box(m, s)[::2]) / 2
        x = self.hold(b, s, 220) if "dotbelow" in self.own[s] else None
        return None if x is None else x - self.grip(m, None, s, True)

    def hold(self, b, s, side=230):
        """새 기호를 Allo의 글자 b에 얹을 때 b의 붙임점의 가로(없으면 None). Allo가 b로 짠 글자에서 잰 어긋남을 더한다: W의 붙임점은 굵기와 시각 크기에 따라 가운데에서 −38 … +19단위 벗어나 있지만
        Ŵ · Ẁ · Ẃ의 기호는 늘 가운데다. 그 어긋남은 위 · 아래가 같다(Allo에 둘 다 있는 글자 열셋에서 1단위 안)."""
        k = self.main[side], b
        at = self.att[s].get(k) or self.solved[s].get(k)
        off = self.off[s].get((b, k[0])) or self.off[s].get((b, self.main[230])) or ()
        return at and at[0] + (statistics.median(o[1] for o in off) if off else 0)

    def grip(self, o, g, s, low=False):
        """새 기호 o(원본의 그림 g)의 붙임점의 가로. 우리가 그린 기호는 원본과 모양이 같은 각진 모양에서 잰다: 비스듬한 끝은 둥글어지며 한쪽만 물러나(굵기 900의 ` 꼴은 72단위) 상자의 가운데가 획과 따로 움직인다. 위의 기호는 원본에서 상자의 어디쯤인지를 따른다: 기운 획의 ̏는 글자에 가까운 끝 쪽이다(Allo의 ` · ´도 그렇다).
        아래의 기호(low)는 Allo의 아래 점과 가운데가 맞는 자리다: 원본의 붙임점은 굵기에 따라 어긋난다(굵기 900의 ◌̤는 104단위). 어느 굵기에서나 고르게 벗어난 것(̖ · ̗)만 그만큼 벗어난다."""
        b, at = self.b.box(o, s if o in self.names else (*s[:2], 0)), self.held.get(g)
        middle = (b[0] + b[2]) / 2
        if not low:
            return b[0] + at[s[0]][0] * (b[2] - b[0]) if at else middle
        off, q = [d for _, d in at.values()] if at else [0], self.b.box("dotbelow", s)
        return middle + (at[s[0]][1] if at and max(off) - min(off) <= 2 * SAME else 0) + self.own[s]["dotbelow"][1][0] - (q[0] + q[2]) / 2

    def seat(self, b, m, side, s):
        """바탕 b에 표식 m을 얹는 자리 (x, y). 배운 것이 없으면 None."""
        if m not in self.own[s]:
            return None
        cls, a = self.own[s][m]
        if side == "below" and self.under[s].get(m):           # 아래 점: 가로는 아래 표식의 붙임점, 세로는 Allo가 늘 쓰는 자리
            x = self.beneath(b, m, s)
            return None if x is None else (x, statistics.median(self.under[s][m]))
        at = self.att[s].get((cls, b))
        if at is None:
            return None
        off = self.off[s].get((b, cls), [])
        dx = statistics.median(o[1] for o in off) if off else 0
        # 그 바탕에 얹은 적이 없으면 붙임점의 높이가 같은 형제에서 배운다. 위 끝(아래 끝)까지 같은 것이 먼저다: Allo는 둥글게 넘친 C · G의 점을 E · Z의 것보다 높인다(굵기 900, 시각 크기 32에서 25단위) → Ȯ · Ṡ도 그렇다
        kin, i = [(q, o[2]) for (q, k), v in self.off[s].items() if k == cls and abs(self.att[s][k, q][1] - at[1]) < 1 for o in v if o[0] == m and o[3]], 1 if side == "below" else 3
        like = [y for q, y in kin if abs(self.b.box(q, s)[i] - self.b.box(b, s)[i]) <= SAME]
        dy = [o[2] for o in off if o[0] == m] or like or [y for _, y in kin] or [o[2] for o in off if o[3]] or [0]
        return at[0] - a[0] + dx, at[1] - a[1] + statistics.median(dy)


def levels(kr, box):
    """원본이 기호를 소문자 높이의 글자와 대문자에 얹을 때 옮긴 높이 {원본의 기호: (소문자, 대문자)}. 쓰인 적이 없으면 None. box: 원본 글리프의 상자."""
    cm, glyf = kr.getBestCmap(), kr["glyf"]
    tops, seen = [box(cm[ord(c)])[3] for c in "xH"], defaultdict(lambda: (Counter(), Counter()))
    for g in dict.fromkeys(cm.values()):
        q = glyf[g]
        if q.isComposite() and len(q.components) == 2 and (q.components[0].x, q.components[0].y) == (0, 0):
            top = box(q.components[0].glyphName)[3]
            for i, t in enumerate(tops):
                if abs(top - t) <= NEAR:
                    seen[q.components[1].glyphName][i][q.components[1].y] += 1
    return {m: tuple(c.most_common(1)[0][0] if c else None for c in cs) for m, cs in seen.items()}


def add_composites(font, seats, plan, maps, allo_names, same=None, small=None):
    """plan.comps의 글리프를 부품으로 짜서 글꼴에 더한다(glyf · hmtx · HVAR · gvar · GDEF).
    maps: {"wide" | "latin": (크기 비율, 올림, {굵기: Pretendard 굵기})}. same: {우리 이름: Allo 글리프}: 폭을 그 글리프와 똑같이 둘 것. small: 첨자 · 분수의 작은 글자(Small).
    반환: ({우리 이름: (짠 방식, 커닝을 물려받을 Allo 글리프 | None)}, {우리 이름: [맞닿은 부품을 잇는 네모 (점 넷, [(영역, 변화) …])]}: unfold가 그린다)."""
    kr, kg, glyf, hmtx, gvar, bench = plan.kr, plan.kg, font["glyf"], font["hmtx"], font["gvar"], seats.b
    ksets, kbox = {}, {}
    top = next(a for a in kr["fvar"].axes if a.axisTag == "wght").maxValue

    def kset(grp, w):
        p = min(maps[grp][2][w], top)
        if p not in ksets:
            ksets[p] = kr.getGlyphSet(location={"wght": p}, normalized=False)
        return p, ksets[p]

    def kb(grp, w, g):
        p, gs = kset(grp, w)
        if (p, g) not in kbox:
            bp = BoundsPen(gs)
            gs[g].draw(bp)
            kbox[p, g] = bp.bounds or (0, 0, 0, 0)
        return kbox[p, g]

    def kparts(grp, w, g):
        rp = RecordingPen()
        kset(grp, w)[1][g].draw(rp)
        return [(v[0], v[1]) for op, v in rp.value if op == "addComponent"]

    kadv, hang = {}, {}

    def trunk(gs, g, whole, home):
        """글자의 위아래에 떠 있는 표식(i의 점)을 뺀 몸통의 상자: 그런 것이 없으면 whole이다. 떠 있는지는 기본 자리(home)의 윤곽에서 한 번만 정한다."""
        k = id(home), g
        if k not in hang:
            cs = outline(home, g)
            hang[k] = afloat(cs) if cs else set()
        return Gauge.box([c for i, c in enumerate(outline(gs, g)) if i not in hang[k]]) if hang[k] else whole

    def width_of(grp, w, g):
        k = kset(grp, w)[0], g
        if k not in kadv:
            q = kset(grp, w)[1][g]
            q.draw(BoundsPen(kset(grp, w)[1]))      # 그린 뒤에야 그 굵기의 폭이 나온다(HVAR 표가 없는 글꼴)
            kadv[k] = q.width
        return kadv[k]

    mid = lambda b: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    made, joins, order, cm = {}, {}, font.getGlyphOrder(), font.getBestCmap()
    space = Space(bench, seats, allo_names, lambda gs, g: Gauge.contours(gs, g)[0])
    usual = levels(kr, lambda g: kb("latin", HOME[0], g))
    names = {n for n, v in plan.comps.items() if is_mark(v[1])} | {it[0] for it in plan.items if is_mark(it[3])}
    apart = {n for n, cs in [(n, v[1]) for n, v in plan.comps.items()] + [(it[0], it[3]) for it in plan.items] if any(U.combining(chr(c)) == 220 for c in cs)}      # 글자 밑에 떨어져 앉는 표식

    stroke = lambda o: o not in names and o not in seats.own[HOME]      # 표식이 아니라 글자의 획인 부품. 위로 쌓은 두 기호의 그림(¨´)도 여기 든다
    solid_ = lambda o: stroke(o) and seats.lead(o, HOME)[0] not in seats.own[HOME]      # 쌓은 기호까지 뺀 획(꼬리 · 가로줄 · 갈고리). 부품을 다 짠 뒤에만 부른다

    def lies(b, a, line_):
        """원본에서 바탕(상자 a)에 얹은 부품(상자 b)이 어디에 있는가: "above" · "below" · "over"(가로지른다). 기본 굵기에서 한 번만 정한다: 굵기마다 정하면 경계에 걸린 꼬리(Қ · Ӻ)가 굵은 글자에서만
        가로줄처럼 놓인다. 획(line_)은 바탕의 끝을 넘어 나가야 위 · 아래다: 기둥의 위쪽을 지나는 ƀ의 줄과 다리의 아래쪽을 지나는 ϼ의 줄은 가로지르는 것이다."""
        near = 0.2 * (a[3] - a[1])
        if b[1] > a[3] - near and mid(b)[1] > mid(a)[1] and (b[3] > a[3] or not line_):
            return "above"
        return "below" if b[3] < a[1] + near and mid(b)[1] < mid(a)[1] and (b[1] < a[1] or not line_) else "over"

    def hangs():
        """밑줄에 평평하게 선 글자에 이어 단 꼬리마다, 원본이 글자들에 단 높이의 가운데 값 {원본의 부품: {굵기: 높이}}. 원본은 같은 꼬리를 가는 Қ · ԯ에서만 60단위 위에, 굵은 ԯ에서만 94단위
        아래에 달았다. 밑이 둥근 글자(Ҿ)는 꼬리의 위 끝을 획 속에 묻으려고 굵기마다 내려 단 것이라 넣지 않는다."""
        rows = defaultdict(lambda: defaultdict(list))
        for g_, _, grp_, ours_, turn_ in plan.comps.values():
            ks = kparts("latin", HOME[0], g_) if grp_ == "latin" and not turn_ and len(ours_) > 1 else []
            if len(ks) != len(ours_) or ks[0][1][:4] != ONE:
                continue
            a = kb("latin", HOME[0], ks[0][0])
            for i, ((p, t), o) in enumerate(zip(ks, ours_)):
                b = placed(t, kb("latin", HOME[0], p))
                if i and abs(a[1]) <= SAME and stroke(o) and t[:4] == ONE and b[3] > a[1] and lies(b, a, True) == "below":
                    for w in WEIGHTS:
                        rows[p][w].append(kparts("latin", w, g_)[i][1][5])
        return {p: {w: statistics.median(v) for w, v in at_.items()} for p, at_ in rows.items()}

    hung = hangs()
    lows = defaultdict(lambda: defaultdict(list))      # {아래 기호의 코드: {굵기: [원본이 글자 밑에 둔 그 기호의 위 끝 …]}}
    for g_, cps_, grp_, *_ in plan.comps.values():
        for d in (U.normalize("NFD", chr(c)) for c in cps_ if grp_ == "latin"):
            if len(d) == 2 and U.combining(d[1]) == 220 and len(kparts("latin", HOME[0], g_)) == 2:
                for w in WEIGHTS:
                    p, t = kparts("latin", w, g_)[1]
                    lows[ord(d[1])][w].append(placed(t, kb("latin", w, p))[3])

    def line(grp, s, kt, bt, chars):
        """바탕의 위(아래) 끝 (원본, 저희). 소문자 · 대문자 높이(밑줄)의 글자는 그 높이에서 잰다."""
        for c in chars:
            a, b = (kb(grp, s[0], plan.kcm[ord(c)])[3], bench.box(cm[ord(c)], s)[3]) if c else (0, 0)
            if abs(kt - a) <= NEAR:
                return a, b
        return kt, bt
    gdef, kclass = font["GDEF"].table.GlyphClassDef.classDefs, kr["GDEF"].table.GlyphClassDef.classDefs

    def gaps(sides):
        """늘어놓은 글자의 틈: 맨 왼쪽 여백, 이웃끼리의 틈 …, 맨 오른쪽 여백. sides: 글자마다 (왼 여백, 오른 여백)."""
        return [sides[0][0]] + [a[1] + b[0] for a, b in zip(sides, sides[1:])] + [sides[-1][1]]

    def stacks():
        """Allo가 제 글자(ấ · ẵ)에서 위로 쌓은 두 기호 사이에 두는 틈 {자리: 단위}: 기호의 짝마다 잰 것의 가운데 값. 시각 크기가 커지면 좁아진다(굵기 400에서 85 → 35)."""
        rows = {}
        for c, g in sorted(cm.items()):
            d = U.normalize("NFD", chr(c))
            if g not in allo_names or len(d) != 3 or d[1:] in rows or not glyf[g].isComposite() or any(U.combining(m) != 230 or ord(m) not in cm for m in d[1:]):
                continue
            n, k = (len(Gauge.contours(bench.sets[HOME], q)[0]) for q in (glyf[g].components[0].glyphName, cm[ord(d[1])]))
            rows[d[1:]] = {}
            for s in bench.spots:
                bs = sorted((Gauge.box([q]) for q in Gauge.contours(bench.sets[s], g)[0][n:]), key=lambda b: b[1])
                rows[d[1:]][s] = min(b[1] for b in bs[k:]) - max(b[3] for b in bs[:k])
        return {s: statistics.median(v[s] for v in rows.values()) for s in bench.spots}

    piled = stacks()
    trend = {w: kb("latin", w, plan.kcm[ord("o")])[0] for w in WEIGHTS}
    trend = {w: v / trend[HOME[0]] for w, v in trend.items()}

    def sides(cps, parts0, parts_at, ours, S, spots, pos, adv):
        """부품으로 짠 글자의 옆 여백을 바로잡는다(pos · adv를 고친다).
        글자를 바탕으로 한 것: 다른 부품이 나오지 않은 쪽의 여백은 바탕 글자의 여백 그대로다. 부품이 나온 쪽도 바탕의 여백보다 늘 좁기만 하면(ḹ의 다른 모양) 그대로다:
        꼬리가 굵은 글자에서만 크게 나온 것(Ҷ)은 기본 굵기에서 나온 만큼까지만 내놓는다.
        두 원본 모두 그렇게 짜는데(á = a의 폭) 원본의 Ύ · Ӹ · Ό는 굵기에 따라 90-250단위 모자라거나 남고, ẟ · ⅽ는 바탕이 옆으로 밀려 있다.
        꼬리를 피해 넓힌 쪽(қ)과 옆에 붙인 부품이 나온 쪽(Έ의 왼쪽), 글자가 없는 것(⁖)은 원본의 여백이 굵기에 따라 어긋날 때만 고친다(side_faults). 얼마로 고칠지는 놓은 부품의 여백에서 센다.
        원본의 여백이 어긋났고 그림이 Allo의 띄어 쓰는 부호를 옮긴 것이면(ˊ = ´ · ⁎ = *) 여백은 그 부호의 것이다. 원본의 ˊ는 왼쪽이 414단위 비고 오른쪽은 89단위 밖으로 나간다:
        모든 굵기에서 고르게 그렇더라도, 폭 안에 있던 부호를 옮기다 폭 밖에 걸친 것은 어긋난 것이다.
        폭이 없는 결합 기호를 띄어 쓰는 부호로 만든 것(˛ · ˵)은 원본의 여백을 지킨다: 폭을 지키면 Allo의 기호가 더 넓어 굵은 글자에서 폭을 넘는다. 여백은 각진 모양에서 잰다: 둥글어지며 짧아지는 쪽만 넓어진다.
        반환: (두 쪽 여백이 모두 바탕 글자의 것인가, 두 쪽을 저마다 왜 고쳤는가: 고치지 않은 쪽은 None)."""
        boxes = {w: [placed(t, kb("latin", w, p)) for p, t in parts_at(w)] for w in WEIGHTS}
        p0, kw = parts0[0][0], {w: width_of("latin", w, g) for w in WEIGHTS}
        c0 = plan.means(p0)
        kinds = {U.category(chr(c)) for c in (c0, *cps)}
        letter = {k[0] for k in kinds} <= {"L", "N"} and "Lm" not in kinds and all(abs(parts_at(w)[0][1][5]) <= 0.5 for w in WEIGHTS)
        more = {w: (parts_at(w)[0][1][4], kw[w] - width_of("latin", w, p0) - parts_at(w)[0][1][4]) for w in WEIGHTS}       # 바탕 글자의 여백에 원본이 더한 만큼
        ink = {w: (min(b[0] for b in bs), max(b[2] for b in bs)) for w, bs in boxes.items()}
        out = [any(ink[w][0] < bs[0][0] - SAME for w, bs in boxes.items()), any(ink[w][1] > bs[0][2] + SAME for w, bs in boxes.items())]      # ҏ의 빗금은 가장 가는 굵기에서만 2단위 나와 있다: 나온 것이 아니다
        src, heavy = {w: (ink[w][0], kw[w] - ink[w][1]) for w in WEIGHTS}, boxes[max(WEIGHTS)]
        how = side_faults(src, trend, not letter)
        # 굵은 글자에서만 폭 밖으로 더 나온 것은 획(Ҷ의 꼬리)일 때만 고친다. 글자 위의 부호(Ǐ)는 Allo도 바탕 글자의 폭 밖으로 내놓는다
        solid = [b for b, o in zip(heavy[1:], ours[1:]) if solid_(o)]
        nails = [any(b[0] < heavy[0][0] - 1 for b in solid), any(b[2] > heavy[0][2] + 1 for b in solid)]
        how = [None if letter and h == "굵은 쪽" and not nails[i] else h for i, h in enumerate(how)]
        if letter and "굵은 쪽" not in how and all(abs(v) <= 2 for m in more.values() for v in m):
            return True, [None, None]
        free = [letter and how[i] != "굵은 쪽" and (not out[i] or max(m[i] for m in more.values()) <= 2) for i in (0, 1)]

        def now(s, *rond):
            """놓은 부품의 옆 여백. rond를 주면 그 둥근 정도의 그림에서 잰다."""
            q = (*s, *rond) if (*s, *rond) in pos else s
            bs = [placed((*t[:4], *pos[q][2 * i:2 * i + 2]), bench.box(o, (*s, *rond))) for i, (o, (_, t)) in enumerate(zip(ours, parts0))]
            return min(b[0] for b in bs), adv[q] - max(b[2] for b in bs)

        # 굵기에 따라 고르게 할 여백은 각진 모양에서 잰다: Allo의 ` · ´는 둥글어지며 8-100단위 짧아지고 그 만큼이 굵기마다 달라, 둥근 모양에서 재면 Ὲ · Ὺ의 가는 굵기만 47단위 넓어진다
        was, one = {w: now((w, HOME[1]), 0) for w in WEIGHTS}, len(ours) == 1 and not letter
        bare = one and all(width_of("latin", w, p0) < TINY for w in WEIGHTS)
        own = kb("latin", HOME[0], p0)
        strays = min(src[HOME[0]]) < 0 <= min(own[0], width_of("latin", HOME[0], p0) - own[2])      # 폭 안에 있던 부호가 옮긴 뒤에는 폭 밖에 걸쳤는가
        kin = plan.acm.get(c0) if one and (any(how) or strays) and not bare else None
        if kin and min(bench.box(kin, HOME)[0], bench.adv(kin, HOME) - bench.box(kin, HOME)[2]) <= 0:      # 이어 붙이는 줄(_)의 여백은 본이 아니다
            kin = None
        fix = [mend(h, {w: v[i] * S if bare else was[w][i] for w, v in src.items()}, trend) for i, h in enumerate(how)]
        most = 0.0
        for s in spots if any(free) or any(how) or bare or kin else ():
            if kin or bare:
                b = bench.box(kin, s) if kin else None
                left, right = (a - v for a, v in zip((b[0], bench.adv(kin, s) - b[2]) if kin else (fix[0][s[0]], fix[1][s[0]]), now(s) if kin else now(s[:2], 0)))
            else:
                left = -pos[s][0] if free[0] else fix[0][s[0]] - was[s[0]][0]
                right = pos[s][0] + bench.adv(ours[0], s) - adv[s] if free[1] else fix[1][s[0]] - was[s[0]][1]
            pos[s], adv[s] = [v + (0 if i % 2 else left) for i, v in enumerate(pos[s])], adv[s] + left + right
            most = max(most, abs(left), abs(right))
        if most > TINY:
            evened.append(("".join(map(chr, cps[:1])) or name, round(most)))
        return all(free), [None if f else h for f, h in zip(free, how)]

    # 기호 하나만 얹은 글자 {(바탕의 그림, 기호의 글자): 글리프}
    single, code = {}, {g: c for c, g in cm.items() if not private(c)}
    for n, ps, cs in [(n, [c.glyphName for c in glyf[n].components], [code.get(n, code.get(n.split(".")[0]))]) for n in sorted(allo_names, key=lambda n: (n not in code, n)) if glyf[n].isComposite()] + \
            [(n, v[3], sorted(v[1] or plan.stands.get(n, ()))) for n, v in plan.comps.items()]:
        for d in (U.normalize("NFD", chr(c)) for c in cs if c is not None and len(ps) == 2):
            if len(d) == 2:
                single.setdefault((ps[0], d[1]), n)

    def first(name, base):
        """기호를 둘 넘게 얹은 글자 name의 첫 위 기호만 얹은 글자의 글리프(없으면 None)."""
        cs = plan.comps[name][1] or plan.stands.get(name)
        d = U.normalize("NFD", chr(min(cs))) if cs else ""
        return single.get((base, next((q for q in d[1:] if U.combining(q) == 230), None))) if len(d) > 2 else None

    # 짜는 차례: 부품으로 쓰는 글자와, 두 기호를 한 그림으로 얹는 글자가 자리를 물려받는 홑 기호의 글자를 먼저 짠다
    chain = TopologicalSorter({n: [o for o in v[3] + [first(n, v[3][0])] * (v[2] == "latin" and any(stroke(o) for o in v[3][1:])) if o in plan.comps] for n, v in plan.comps.items()})
    tighter = closer(bench)
    evened, room, firm = [], [], []             # 옆 여백을 바로잡은 글자, 튀어나온 부품의 여백을 큰 시각 크기에서 지킨 글자, 둥근 정도가 바뀔 때 지킨 글자
    for name in chain.static_order():
        g, cps, grp, ours, turn = plan.comps[name]
        S, mark, model = maps[grp][0], is_mark(cps), plan.frac.get(name)
        if mark and all(width_of(grp, w, g) < TINY for w in WEIGHTS):
            kadv.update({(kset(grp, w)[0], g): 0 for w in WEIGHTS})

        def parts_at(w):
            """원본에서의 부품과 자리. Allo의 그림을 돌려 쓰는 글자는 돌린 그림의 가운데가 원본 글리프의 가운데에 오게 놓는다."""
            if not turn:
                return kparts(grp, w, g)
            h, t = turn
            a, b = mid(kb(grp, w, g)), mid(placed((*t, 0, 0), kb(grp, w, h)))
            return [(h, (*t, a[0] - b[0], a[1] - b[1]))]

        def row_gaps(s):
            """(저희 글자의 틈, 원본의 틈 × 크기 비율)."""
            def side(b, a, k):
                return b[0] * k, (a - b[2]) * k
            return (gaps([side(bench.box(o, s), bench.adv(o, s), 1) for o in ours]),
                    gaps([side(kb(grp, s[0], p), width_of(grp, s[0], p), S) for p, _ in parts0]))

        def beside():
            """글자 · 숫자 · 부호를 밑줄에 나란히 놓은 것인가(ǆ · ₨ · ㎏): 부품이 모두 홀로 쓰이는 글자이고, 왼쪽부터 놓여 이웃과 반 넘게 겹치지 않는다. 결합 기호(ˈ 둘로 짠 ̎)는 아니다."""
            if turn or mark or not flat or len(parts0) < 2 or any(p not in plan.rev or U.category(chr(plan.rev[p])) in ("Sk", "Co", *MARK_CATS) for p, _ in parts0):
                return False
            for w in WEIGHTS:
                bs = [placed(t, kb(grp, w, p)) for p, t in parts_at(w)]
                if any(abs(t[5]) > 0.5 for _, t in parts_at(w)) or any(b[0] <= a[0] or b[2] <= a[2] or a[2] - b[0] > min(a[2] - a[0], b[2] - b[0]) / 2 for a, b in zip(bs, bs[1:])):
                    return False
            return True

        parts0 = [(None, (*ONE, 0, 0)) for _ in ours] if model else parts_at(HOME[0])
        flat = all(t[:4] == ONE for _, t in parts0)
        run, seq = 0, flat and not model
        for p, t in parts0 if seq else ():
            a = width_of(grp, HOME[0], p)
            seq = seq and abs(t[4] - run) <= 2 and abs(t[5]) <= (2 if turn else 0) and (a > 0 or bool(turn))
            run += a
        rank = [next((i for i, v in enumerate(usual.get(p, ())) if v is not None and abs(t[5] - v) <= 4), None) if grp == "latin" and flat else None for p, t in parts0]      # 원본의 기본 굵기에서 얹은 높이: 소문자 0 · 대문자 1
        seq = seq and (abs(run - width_of(grp, HOME[0], g)) <= 2 * len(parts0) if not turn else bench.adv(ours[0], HOME) > 0 or width_of(grp, HOME[0], g) == 0)
        kin_ = name in plan.kin or bool(turn) and not turn[1][0] and len(ours) == 1 and ours[0] in allo_names      # 90도 돌린 것(˂ ← ˄)은 높이와 폭이 서로 바뀐다: 원본에서 폭이 다른 만큼을 더하면 여백이 달라진다
        seq = seq and not kin_
        lent = mark and any(c in plan.lent for c in cps) and bool(turn)
        seq = not model and (seq and not lent or beside())
        slashed = grp == "latin" and flat and not turn and not model and len(parts0) == 3 and parts0[1][0] == plan.kcm.get(0x2044)
        fracs = [c for c in plan.acm if c in plan.kcm and U.decomposition(chr(c)).startswith("<fraction>")] if slashed else []
        how = "나열" if model or slashed or seq and len(parts0) > 1 else "같은 그림" if seq else "얹음" if len(parts0) > 1 and parts0[0][1][:4] == ONE and abs(parts0[0][1][4]) <= SAME and abs(parts0[0][1][5]) < 0.5 else "옮김"      # 원본은 Ȉ의 받침 있는 모양에서만 바탕을 4단위 옆으로 옮겨 두었다
        pile = grp == "latin" and flat and not turn and len(ours) == 2 and (mark or not cps) and all(o in allo_names and seats.own[HOME].get(o, (None,))[0] == seats.main[230] for o in ours)      # 위로 쌓은 두 기호의 그림(ǚ의 ¨ˇ).
        pile = pile and placed(parts0[1][1], kb(grp, HOME[0], parts0[1][0]))[1] > mid(placed(parts0[0][1], kb(grp, HOME[0], parts0[0][0])))[1]      # 옆으로 늘어놓은 두 점(◌̤)은 아니다
        how = "옮김" if pile else how
        cut = [a - b > LOOSE for a, b in zip(*row_gaps(HOME))] if seq and len(parts0) > 1 else []
        tiny = [p for p, _ in parts0 if small and p in small.kind]
        fall = (small.kind[g][0], small.kind[tiny[0]][0]) if tiny and len(parts0) == 1 and flat and g in small.kind else None      # 작은 글자를 다른 기능의 자리로 옮긴 것(ₙ = 내린 ⁿ)
        down = statistics.median(mid(kb(grp, HOME[0], a))[1] - mid(kb(grp, HOME[0], b))[1] for (a, _), (b, _) in small.drop(*fall)) if fall else 0
        spots = bench.spots + (bench.bent if any(map(bench.follows, ours)) else [])
        pos, adv, over, even = {}, {}, set(), set()      # over: 바탕을 가로지르는 부품, even: 위 끝이 Allo의 o · O와 같은 높이인 글자에 얹은 표식: Allo의 ö · Ö와 같은 높이에 둔다(spread)
        # 부품의 제자리가 원본의 부품과 다른가(FAR). 기본 자리에서 한 번만 정한다: 굵기마다 정하면 경계에 걸린 부품(↳)이 한 굵기에서만 다른 규칙으로 놓인다
        moved = [] if model else [abs(mid(kb(grp, HOME[0], p))[1] * S + maps[grp][1] - mid(bench.box(o, HOME))[1]) > FAR for (p, _), o in zip(parts0, ours)]

        # 자리마다 (부품의 가로 · 세로 …, 폭)
        def like_model(s):
            """Allo의 분수에서 분모만 바꾼 것(⅚ ← ⅝): 자리는 Allo의 것이고, 분모의 폭이 다른 만큼 폭이 달라진다. 분모가 없는 것(⅟ ← ½)은 빗금의 폭에서 끝난다."""
            ps = bench.parts(model, s)
            end = bench.adv(model, s) - bench.adv(ps[-1][0], s) if len(ps) == len(ours) else ps[len(ours) - 1][1][4]
            return [v for _, t in ps[:len(ours)] for v in t[4:]], end + bench.adv(ours[-1], s)

        def about_slash(s):
            """분수의 빗금 양쪽에 놓은 작은 글자(℀ ℁ ℅ ℆): Allo의 분수처럼 빗금은 제 높이에 두고 셋을 제 폭대로 나란히 놓는다(Allo는 분수의 숫자를 104단위씩 좁혀 놓지만, 작은 글자의 여백은 이미 그만큼 좁다).
            높이: 원본은 위 글자의 위 끝을 분자의 위 끝에, 아래 글자의 밑을 분모의 밑에 맞춘다(5단위 이내) → Allo의 분수의 두 끝에서 그만큼 떨어뜨린다. 원본과 모양이 같은 각진 모양에서 잰다."""
            v, bar, x, row = (*s[:2], 0), mid(placed(parts_at(s[0])[1][1], kb(grp, s[0], parts0[1][0])))[1], 0, []
            for o, (p, t) in zip(ours, parts_at(s[0])):
                q, dy = placed(t, kb(grp, s[0], p)), 0
                if p != parts0[1][0]:
                    i, f = (3, max) if mid(q)[1] > bar else (1, min)
                    dy = f(bench.box(cm[c], v)[i] for c in fracs) + (q[i] - f(kb(grp, s[0], plan.kcm[c])[i] for c in fracs)) * S - bench.box(o, v)[i]
                row += [x, dy]
                x += bench.adv(o, s)
            return row, x

        def in_row(s):
            """나란히 늘어놓은 글자: 원본이 부품 사이를 좁히거나 넓힌 만큼(₨의 R과 s)은 그대로 옮기고, 너무 벌어진 틈(cut)은 원본의 틈으로 좁힌다.
            좁힌 틈은 원본의 실제 틈보다 좁아지지 않는다: Allo의 여백은 원본보다 좁은 데가 있어(‖ · 큰 시각 크기의 ǳ) 같은 만큼 좁히면 두 글자가 붙는다."""
            if len(ours) == 1:
                return [0, 0], bench.adv(ours[0], s)
            mine, src = row_gaps(s[:2])
            run, off = 0, [0]                       # run: 원본에서 앞 부품들의 폭, off: 부품마다(끝은 폭) 제자리에서 옮긴 만큼
            for p, t in parts_at(s[0]):
                off.append((t[4] - run) * S)
                run += width_of(grp, s[0], p)
            off.append((width_of(grp, s[0], g) - run) * S)
            less = [a - b if c else 0 for a, b, c in zip(mine, src, cut)]
            less = [v - max(0, min(a, b + d) - (a - v + d)) for a, b, v, d in zip(mine, src, less, (q - p for p, q in zip(off, off[1:])))]
            x, row = 0, []
            for o, v, d in zip(ours, less, off[1:]):
                x -= v
                row += [x + d, 0]
                x += bench.adv(o, s)
            return row, x - less[-1] + off[-1]

        def like_kin(s):
            """획의 길이가 원본과 다르거나 90도 돌려 높이와 폭이 바뀐 것: 자리도 폭도 Allo의 것을 따른다. 세로 가운데는 그 그림과 같고, 옆 여백의 합도 같다."""
            b = bench.box(ours[0], s)
            ob, side = placed((*turn[1], 0, 0), b), bench.adv(ours[0], s) - b[2] + b[0]
            return [side / 2 - ob[0], mid(b)[1] - mid(ob)[1]], ob[2] - ob[0] + side

        def as_drawn(s):
            """Allo가 합성 글자에만 그려 넣은 결합 기호: 높이는 그린 그대로(소문자의 높이), 가로는 앞 글자(o)의 가운데."""
            return [-bench.adv(cm[ord("o")], s) / 2 - mid(bench.box(ours[0], s))[0], 0], 0

        def fallen(s):
            """Allo의 숫자가 옮겨 간 만큼 옮긴다. 원본이 숫자와 다르게 옮긴 몫은 지킨다."""
            (dx, dy, da), (_, t) = small.shift(*fall, bench, s), parts_at(s[0])[0]
            return [dx + t[4] * S, dy + (t[5] - down) * S], bench.adv(ours[0], s) + da

        def stacked(s):
            """위로 쌓은 두 기호. 높이: 뒤 기호는 Allo가 ấ의 두 기호 사이에 두는 틈만큼 떨어진다: 원본의 틈은 짝과 굵기마다 달라(굵기 100의 ǜ는 −16, ǖ는 208단위) 나란히 쓰는 ǖ ǘ ǚ ǜ의 높이가 들쭉날쭉하다.
            가로: 두 기호의 가운데가 어긋난 만큼은 원본의 것이다."""
            (a, b), (p, q) = (bench.box(o, s) for o in ours), (mid(placed(t, kb(grp, s[0], n))) for n, t in parts_at(s[0]))
            return [0, 0, mid(a)[0] - mid(b)[0] + (q[0] - p[0]) * S, a[3] + piled[s[:2]] - b[1]], 0

        def on_base(s):
            """바탕 글자에 얹은 것."""
            b = ours[0]
            if len(s) > 2:                          # 바탕의 폭이 둥근 정도를 따른다: 얹은 것은 바탕의 획이 옆으로 밀린 만큼 함께 간다
                d = bench.slide(b, s)
                return [v + (d - bench.slide(ours[i // 2], s) if i > 1 and not i % 2 else 0) for i, v in enumerate(pos[s[:2]])], adv[s[:2]] + bench.adv(b, s) - bench.adv(b, s[:2])
            ks = parts_at(s[0])
            aside = ks[0][1][4]                          # 원본이 이 굵기에서 바탕을 옆으로 옮긴 만큼(Ỻ). 얹는 것은 바탕에서 잰 자리에 놓고, 끝에 함께 옮긴다
            ks = [(p, (*t[:4], t[4] - aside, t[5])) for p, t in ks]
            kbb, bb = kb(grp, s[0], ks[0][0]), bench.box(b, s)
            sink = mid(kbb)[1] * S + maps[grp][1] - mid(bb)[1]
            sink = sink if moved[0] else 0                        # 바탕의 제자리가 다르면(Allo의 ᵃ는 290단위 높다) 통째로 원본의 자리로
            bb = (bb[0], bb[1] + sink, bb[2], bb[3] + sink)
            row = [0, sink]
            rx, ry = (bb[2] - bb[0]) / max(1, (kbb[2] - kbb[0]) * S), (bb[3] - bb[1]) / max(1, (kbb[3] - kbb[1]) * S)
            for i, ((p, t), o, level) in list(enumerate(zip(ks, ours, rank)))[1:]:
                kp, side = placed(t, kb(grp, s[0], p)), where[i]
                ob, od = (placed((*t[:4], 0, 0), bench.box(o, v)) for v in (s, (*s, 0)))      # 획의 끝은 둥글어지는 만큼 나간다: 획(꼬리 · 가로줄)의 높이는 원본과 모양이 같은 각진 모양(od)에서 맞춘다
                (kx, ky), (bx, by), (ox, oy) = mid(kp), mid(kbb), mid(ob)
                ox = mid(od)[0] if o not in allo_names else ox      # 우리가 그린 부품은 원본과 모양이 같은 각진 모양에서 잰다(붙임점 grip도 그렇다): 비스듬한 끝은 둥글어지며 한쪽만 물러나 상자의 가운데가 밀린다(굵기 900의 ´ 꼴은 36단위)
                if side == "over":
                    over.add(i)
                r = seats.root(b, side) if side != "over" else b
                m_, ex, ey = seats.sole(o, side, s)
                got = seats.seat(r, m_, side, s) if side != "over" and flat and r in allo_names and m_ in allo_names else None
                within = seats.aside[b][s] if r != b else 0      # 바탕 안에서 r이 옮겨져 있는 만큼(ɉ의 바탕은 ȷ + 가로줄이고, 큰 시각 크기에서 ȷ가 오른쪽으로 가 있다)
                if got:
                    got = got[0] - ex + within, got[1] - ey
                else:
                    if side == "over":                     # 가로지르는 획(ɨ의 가로줄)은 떠 있는 표식을 뺀 몸통의 어디쯤인지로 놓는다. 점의 높이는 두 글꼴이 다르고 시각 크기에 따라 따로 움직인다
                        ka = trunk(kset(grp, s[0])[1], ks[0][0], kbb, kset(grp, HOME[0])[1])
                        ba, bd = (trunk(bench.sets[v], b, bench.box(b, v), bench.sets[HOME]) for v in (s, (*s, 0)))
                        lo, hi, to, up_ = ka[1], ka[3], bd[1], bd[3]
                        if grp == "latin" and not sink and ka[1] < -NEAR and ky > 0:      # 다리의 길이는 두 글꼴이 다르다: 밑줄 위를 지나는 줄(ұ · ɏ)은 밑줄과 위 끝 사이에서 잰다
                            lo, to = 0, 0
                        rx, bx, mx_ = (ba[2] - ba[0]) / max(1, (ka[2] - ka[0]) * S), mid(ka)[0], mid(ba)[0]
                        ry, by, my_, oy = (up_ - to) / max(1, (hi - lo) * S), (lo + hi) / 2, (to + up_) / 2 + sink, mid(od)[1]
                    else:
                        mx_, my_ = mid(bb)
                        mx_ = mid(bench.box(b, (*s, 0)))[0] - bench.slide(b, (*s, 0)) if b not in allo_names else mx_      # 우리가 그린 바탕(ο에 획을 더한 ϙ · 폭이 둥근 정도를 따르는 α)도 그렇다
                        if side == "below" and r != b and r in allo_names:      # 숨 기호까지 얹은 바탕(Ἄ · Ἆ)의 밑에 놓는 것(ᾌ)은 ᾈ에서처럼 그 속의 A의 가운데에서 잰다
                            p_, t_ = kparts(grp, s[0], ks[0][0])[0]
                            bx, mx_ = mid(placed(t_, kb(grp, s[0], p_)))[0], mid(bench.box(r, s))[0] + within
                    dx, dy = (kx - bx) * S, (ky - by) * S
                    x = mx_ + dx * (rx if side == "over" else 1) - ox
                    if side == "above" and level is not None and (seats.lead(o, s)[0] in seats.own[s] or o in names):
                        y = seats.refs[s][level] - seats.mark_y(o, 230, s)
                        if s == HOME and bb[3] <= bench.box(cm[ord("oO"[level])], s)[3] + EVEN:
                            even.add(i)
                        lead_, mx, my = seats.lead(o, s)      # 가로도 높이도 맨 앞 표식이 홀로 얹힐 때의 자리다(ǖ의 두 점은 ü의 두 점, ᾶ는 ã, Ȱ의 점은 둥글게 넘친 위 끝만큼 올린 Ȯ의 점)
                        one = seats.seat(r, lead_, side, s) if flat and r in allo_names else None
                        y = one[1] - my if one else y
                        hold = seats.hold(r, s) if not one and flat and r in allo_names and lead_ not in seats.own[s] else None      # 새 기호(̏): 따로 친 글자와 같은 식이다
                        x = one[0] - mx + within if one else hold - seats.grip(o, p, s) + within if hold is not None else x
                    elif side == "above":
                        kt, bt = line(grp, s, kbb[3], bb[3], "xH" if grp == "latin" and not sink else "")
                        y = bt + (kp[1] - kt) * S - ob[1]
                        if i in pairs:                      # 기본 시각 크기의 틈은 원본의 것이고, 거기서 홑 기호의 글자(ü)의 틈이 달라진 만큼 달라진다. 원래 더 좁은 틈(Ǻ)은 비율대로만 준다: 같은 만큼 주면 글자에 닿는다
                            h = (s[0], HOME[1])
                            (now, theirs), (was, _), top = pairs[i](s), pairs[i](h), bench.box(b, h)[3]
                            free = line(grp, h, kbb[3], top, "xH")[1] + (kp[1] - kt) * S - top
                            by = now[1] - bb[3] - was[1] + top
                            by *= min(1.0, max(0.0, free) / (was[1] - top)) if by < 0 < was[1] - top else 1
                            y = bb[3] + free + by - ob[1]
                            x = mid(now)[0] - mid(theirs)[0] if theirs else x
                    elif side == "below":
                        kt, bt = (0, 0) if i in loose else line(grp, s, kbb[1], bench.box(b, (*s, 0))[1] + sink if i in tails else bb[1], ("",) if grp == "latin" and not sink else "")
                        if (o in apart or below) and grp == "latin" and flat:      # 원본은 이 기호의 가로 자리가 굵기에 따라 어긋난다(굵기 900의 ṳ는 오른쪽으로 177단위) → 아래 점(ụ)과 가운데를 맞춘다
                            under = seats.beneath(r, o, s)
                            x = x if under is None else under + within
                        low = seats.low(o, s) if grp == "latin" and t[:4] == ONE and (o in seats.own[s] or o in names) else None      # 표식: 제자리에서 옮긴 만큼
                        y = bt + (kp[3] - kt) * S - ob[3] if low is None else bt + low + (0 if o in apart and not kt else t[5] - kt) * S
                        if i in tails:                      # 바탕의 획에 이어 단 꼬리
                            y = bt + (kp[3] - t[5] + (tails[i] or {s[0]: t[5]})[s[0]] - kt) * S - od[3]
                        if i in signs_:                     # 따로 친 글자(x̱)와 같은 높이: 원본도 모든 글자에서 같다
                            foot = seats.att[s].get((seats.main[220], r))
                            y = (foot[1] if foot else bt) - seats.mark_y(o, 220, s)
                    else:
                        y = my_ + dy * ry - oy
                    if i in bars:
                        y = seats.bars[o][s] - oy
                    if i in held:                           # 바탕의 옆에 맞닿은 꼬리: 바탕의 폭이 원본과 달라도 그 획에서 떨어지지 않는다. 각진 모양에서 잰 자리를 기본 둥근 정도의 자리로 옮긴다
                        x = space.beside(s, b, o, y - sink, held[i][s[0]]) - bench.slide(b, (*s, 0)) + bench.slide(o, (*s, 0))
                    got = x, y
                row += got
            return [v + (0 if i % 2 else aside * S) for i, v in enumerate(row)], bench.adv(b, s) + (width_of(grp, s[0], g) - width_of(grp, s[0], ks[0][0])) * S

        def shifted(s):
            """부품 하나를 옮기거나 뒤집은 것, 바탕 없이 모은 것: 폭의 가운데에서 잰 자리와 세로로 옮긴 만큼을 그대로 옮긴다.
            뒤집은 글자와 부호(Ǝ · ‛ · ⁋)의 옆 여백은 본디 그림의 여백을 뒤집은 것이다. 원본도 그런데 ‟와 ⁋만 굵기에 따라 폭이 다르다."""
            if len(s) > 2 and len(ours) > 1 and grp == "latin":      # 폭이 둥근 정도를 따르는 글자가 든 것(Ύ): 늘거나 준 만큼 그 오른쪽의 부품과 폭이 함께 간다
                row, grew = list(pos[s[:2]]), [bench.adv(o, s) - bench.adv(o, s[:2]) for o in ours]
                at_ = [mid(placed((*t[:4], *row[2 * i:2 * i + 2]), bench.box(o, s[:2])))[0] for i, (o, (_, t)) in enumerate(zip(ours, parts0))]
                for i, x in enumerate(at_):
                    row[2 * i] += sum(d for d, v in zip(grew, at_) if v < x - 1)
                return row, adv[s[:2]] + sum(grew)
            ks, ka, row = parts_at(s[0]), width_of(grp, s[0], g), []
            one = len(ks) == 1
            kw, ow = width_of(grp, s[0], ks[0][0]), bench.adv(ours[0], s)      # 폭이 0인 표식을 띄어 쓰는 글자로 만든 것(또는 그 반대)은 원본의 폭을 쓴다
            back_ = one and grp == "latin" and ks[0][1][1] == ks[0][1][2] == 0 and ks[0][1][:4] != ONE and ka and kw and ow      # 뒤집거나 반 바퀴 돌린 것
            full = bench.adv(same[name], s) if same and name in same else ow + (0 if back_ else ka - kw) * S if one and grp == "latin" and ka and kw and ow else ka * S
            for (p, t), o, far_ in zip(ks, ours, moved):
                kn, kp = kb(grp, s[0], p), placed(t, kb(grp, s[0], p))
                # 원본의 그림을 그대로 쓴 부품은 원본과 모양이 같은 각진 모양에서 자리를 잰다: 둥글어지면 상자의 가운데가 옮겨져, 돌려 쓴 것(̓)은 그 두 배가 어긋난다. Allo의 그림(〟)은 기본 모양에서 잰다
                nb = bench.box(o, s if o in allo_names else (*s[:2], 0))
                ob = placed((*t[:4], 0, 0), nb)
                # 글자는 제 폭의 가운데에서 조금 벗어나 있다. 그만큼은 Allo의 것을 쓰고(좌우를 뒤집으면 그만큼도 뒤집힌다) 거기서 옮긴 만큼만 원본을 따른다
                flip = t[0] if one and t[1] == t[2] == 0 and kw > 0 and ow > 0 else 0
                own, src = flip * (mid(nb)[0] - ow / 2), flip * (mid(kn)[0] - kw / 2)
                x = full / 2 + own + (0 if back_ else mid(kp)[0] - ka / 2 - src) * S - mid(ob)[0]
                y = (mid(kp)[1] - mid(kn)[1]) * S + mid(nb)[1] - mid(ob)[1]
                stand = next((c for c in "zH" if one and grp == "latin" and t[3] < 0 and t[1] == t[2] == 0 and abs(parts0[0][1][5] - kb(grp, HOME[0], plan.kcm[ord(c)])[3]) <= SAME), None)
                if stand:                           # 위아래를 뒤집은 글자(ɥ · ʎ): 밑줄에 섰던 끝이 소문자(대문자) 높이에 닿는다. 가운데를 맞추면 두 글꼴의 기둥 길이가 다른 만큼 어긋나고, 시각 크기가 커져도 내려가지 않는다
                    y = bench.box(cm[ord(stand)], (*s[:2], 0))[3] if any(map(is_letter, cps or plan.stands.get(name, ()))) else seats.refs[s[:2]][stand == "H"]      # 부호(⸘)는 Allo의 ¿처럼 기호의 높이를 따른다
                if p in tiny or p in plan.raised or far_:      # 제자리가 다른 부품(아래 점으로 쓰는 Allo의 윗점 · 작은 글자 · 긴 화살표): 옮긴 만큼이 아니라 놓인 자리를 옮긴다
                    y = mid(kp)[1] * S + maps[grp][1] - mid(ob)[1]
                if grp == "latin" and mid(kp)[1] < 0 and seats.own[HOME].get(o, (None,))[0] == seats.main[230]:
                    # Allo의 위 기호를 밑줄 아래로 내려 쓴 것(U+0331 · ˍ): 두 글꼴은 위 기호의 높이가 달라 옮긴 만큼만 따르면 글자와의 틈이 달라진다(굵기 100에서 45단위). 위 기호의 그림은 큰 시각 크기에서 내려가기까지 한다
                    # → 글자에 가까운 위 끝을 원본의 위 끝에 맞춘다. 끝이 둥글어지는 것은 보지 않는다. 원본의 U+0325는 굵을수록 올라와 밑줄에 걸친다 → 원본이 그 기호를 얹은 글자(ḁ)가 있으면 거기서의 높이다
                    y = statistics.median([v for c in cps for v in lows[c][s[0]]] or [kp[3]]) * S - placed((*t[:4], 0, 0), bench.box(o, (*s[:2], 0)))[3]
                if grp == "latin" and mid(kp)[1] < 0 and seats.under[s[:2]].get(o):              # 글자 밑의 점을 늘어놓은 표식(ṳ)은 아래 점(ụ)과 같은 높이다
                    y = seats.low(o, s[:2]) + t[5] * S
                row += [x, y]
            return row, full

        below = any(U.combining(d) == 220 for c in cps or plan.stands.get(name, ()) for d in U.normalize("NFD", chr(c)))      # 원본이 띄어 쓰는 기호를 부품으로 쓴 것(ḁ의 고리)까지 알아본다
        put = like_model if model else about_slash if slashed else in_row if seq else like_kin if kin_ else as_drawn if lent else fallen if fall else stacked if pile else on_base if how == "얹음" else shifted
        held = {}                                   # {부품 번호: 원본에서 바탕의 옆에 맞닿은 자리}(extra_space.holds). 표식은 아니다
        seat0 = [placed(t, kb(grp, HOME[0], p)) for p, t in parts0] if put is on_base else []
        where = [lies(b, seat0[0], stroke(o)) for b, o in zip(seat0, ours)]
        # {기호 둘을 한 그림으로 그린 부품(ΐ의 ¨´)의 번호: 자리 → (홑 기호의 글자에서 그 기호가 놓인 상자, 이 그림에서 첫 기호의 상자)}. 가로를 맞추는 것은 홑 기호의 자리가 Allo의 붙임점에서 온 것뿐이고(å),
        #  원본의 자리를 그대로 쓰는 그리스 글자는 두 기호를 함께 가운데에 둔 것이라 가로를 바꾸지 않는다
        pairs = {}
        for i, b_ in enumerate(seat0):
            h = first(name, ours[0]) if i and grp == "latin" and flat and where[i] == "above" and stroke(ours[i]) and seats.lead(ours[i], HOME)[0] not in seats.own[HOME] else None
            if h:
                m_ = bench.parts(h, HOME)[1][0]
                n_, cs = len(Gauge.contours(bench.sets[HOME], m_)[0]), [Gauge.box([c]) for c in Gauge.contours(bench.sets[HOME], ours[i])[0]]
                own_ = sorted(range(len(cs)), key=lambda j: cs[j][1])[:n_] if m_ in allo_names and len(cs) > n_ else []

                def pair(s, h=h, i=i, own_=own_):
                    (_, t0), (m, t) = bench.parts(h, s)
                    return placed((*t[:4], t[4] - t0[4], t[5] - t0[5]), bench.box(m, s)), own_ and Gauge.box([Gauge.contours(bench.sets[s], ours[i])[0][j] for j in own_])      # noqa: B023

                pairs[i] = pair
        # {꼬리의 부품 번호: 원본이 그 꼬리를 다는 높이(hangs) | None: 밑이 평평하지 않은 글자는 제 높이}
        #  바탕에 닿지 않고 밑에 놓인 것(ᾳ · ῃ의 ι)은 꼬리가 아니다(loose): 바탕의 밑이 둥글든 다리가 내려왔든 원본에서처럼 같은 높이에 두려고 밑줄에서 잰다
        down_ = [i for i, b in enumerate(seat0) if i and grp == "latin" and flat and where[i] == "below" and stroke(ours[i])]
        loose = {i for i in down_ if not mark and seat0[0][1] <= SAME and not space.touches(parts0, i, kset(grp, HOME[0]))}      # 바탕이 떠 있는 것(℅의 c)은 아니다
        tails = {i: hung.get(parts0[i][0]) if abs(seat0[0][1]) <= SAME else None for i in down_ if i not in loose and seat0[i][3] > seat0[0][1]}
        # 글자 밑에 떨어져 앉는 새 기호(ṉ · ḁ): 높이는 기호마다 하나다(mark_y)
        signs_ = {i for i, b in enumerate(seat0) if i and grp == "latin" and flat and not mark and where[i] == "below" and (ours[i] in apart or below) and ours[i] not in seats.own[HOME] and parts0[i][1][:4] == ONE and abs(seat0[0][1]) <= NEAR}
        if put is on_base and grp == "latin" and not mark and flat and any(o not in names and o not in seats.own[HOME] for o in ours[1:]):
            olds = {w: ([(p, t, placed(t, kb(grp, w, p))) for p, t in parts_at(w)], kset(grp, w)) for w in WEIGHTS}
            held = {j: v for j, v in space.holds(olds, S).items() if ours[j] not in names and ours[j] not in seats.own[HOME]}
        whole, how_ = False, [None, None]           # 두 쪽 여백이 모두 바탕 글자의 것인가, 두 쪽을 왜 고쳤는가
        # 위 끝이 l과 같은 글자의 가로줄(ƀ)이 원본에서 Allo의 đ · ħ의 가로줄과 비슷한 높이면 그 높이에 둔다. 기본 자리에서 한 번만 정한다
        bars = {i for i, ((p, t), o) in enumerate(zip(parts0, ours)) if i and put is on_base and grp == "latin" and flat and o in seats.bars and abs(bench.box(ours[0], HOME)[3] - bench.box(cm[ord("l")], HOME)[3]) <= SAME
                and abs(mid(placed(t, kb(grp, HOME[0], p)))[1] * S - seats.bars[o][HOME]) <= NEAR}
        for s in spots:
            pos[s], adv[s] = put(s)
        at = lambda s: [(o, (*t[:4], x, y)) for o, (_, t), x, y in zip(ours, parts0, pos.get(s, pos[s[:2]])[::2], pos.get(s, pos[s[:2]])[1::2])]      # noqa: B023
        kind, stood = U.category(chr(min(cps or plan.stands.get(name) or (0x20,)))), {}      # stood: 바탕의 옆에 떨어져 선 기호(Ύ · Ἂ)
        if grp == "latin" and put in (on_base, shifted) and not mark and flat and len(ours) > 1 and kind in ("Lu", "Lt") and not (same and name in same):
            olds = {w: ([(p, t, placed(t, kb(grp, w, p))) for p, t in parts_at(w)], kset(grp, w)) for w in WEIGHTS}
            stood = space.stands(*olds[HOME[0]])
            for s in bench.spots if stood else ():
                go, wide_ = space.stand(at((*s, 0)), (*s, 0), *olds[s[0]], S, stood)
                for v in (v for v in spots if v[:2] == s):
                    pos[v], adv[v] = [a + (0 if i % 2 else go[i // 2]) for i, a in enumerate(pos[v])], adv[v] + wide_
        if grp == "latin" and put in (on_base, shifted) and not mark and flat and not tiny and not (same and name in same) and max(width_of(grp, w, g) for w in WEIGHTS) >= TINY:      # 폭이 없으면 표식을 모은 부품이다(ǖ의 ¨와 ¯)
            whole, how_ = sides(cps or sorted(plan.stands.get(name, ())), parts0, parts_at, ours, S, spots, pos, adv)

        # 모양을 보고 다듬는다: 붙은 부품을 떼고, 튀어나온 부품의 여백을 지키고, 맞닿은 부품을 잇는다(extra_space)
        if grp == "latin" and put is in_row and len(ours) > 1 and not model:
            known = {}
            wide_ = {s: space.row(s, at(s), [(p, t) for p, t in parts_at(s[0])], kset(grp, s[0]), S, known) for s in bench.spots}
            for s in spots:
                pos[s], adv[s] = [v + (0 if i % 2 else wide_[s[:2]][i // 2]) for i, v in enumerate(pos[s])], adv[s] + wide_[s[:2]][-1]
        if grp == "latin" and not mark and put in (on_base, shifted) and len(ours) > 1:
            known, more = {}, {}
            for s in bench.spots:
                old = [(p, t, placed(t, kb(grp, s[0], p))) for p, t in parts_at(s[0])]
                go, wide_ = space.spread(s, at(s), old, kset(grp, s[0]), S, kind, known, {*held, *signs_, *loose, *stood}, even)
                lift = (max(y for _, y in go) + min(y for _, y in go)) / 2 if put is shifted else 0      # 바탕이 없는 것(⁞)은 늘어난 만큼을 위아래로 나눈다
                more[s] = [v for x, y in go for v in (x, y - lift)], wide_

            def ends(s):
                """놓은 부품들의 (왼쪽 여백, 오른쪽 여백)."""
                bs = [placed(t, bench.box(o, s)) for o, t in at(s)]
                return min(b[0] for b in bs), adv[s] - max(b[2] for b in bs)

            bodies = [[placed(t, bench.box(o, s)) for o, t in at(s)] for s in bench.spots] if put is on_base else []

            def juts(which):
                """부품 which 가운데 바탕보다 옆으로 나온 것이 있는 자리들 [왼쪽, 오른쪽]."""
                return [{s for s, b in zip(bench.spots, bodies) if any((b[j][i] - b[0][i]) * way > OUT for j in which)} for i, way in ((0, -1), (2, 1))]

            # 큰 시각 크기에서는 글자 사이가 좁다. 옆 글자의 몸과 나란한 높이로 나온 부품(가로줄 · 갈고리)의 여백은 o와의 틈이 LEAST보다 좁아지면 기본 시각 크기에서보다 좁히지 않는다. 밑줄 아래의 꼬리(Қ · ң)는 바탕을 따른다.
            # 바탕의 폭이 둥근 정도를 따를 때(Ж · К · А): 바탕은 둥글수록 좁아지지만 옆으로 나온 꼬리 · 가로줄 · 숨 기호는 줄지 않는다 → 그쪽 여백은 둥근 정도가 바뀌어도 그대로 둔다.
            # 굵기에 따라 나왔다 들어갔다 하는 부품(Ά의 강세)은 나온 굵기에서만 그렇다. 그 여백은 원본과 모양이 같은 각진 글자의 것이다. 원본의 여백이 어긋나 고친 쪽(sides)도 각진 모양에서 고쳤다
            flank = [j for j in range(1, len(ours)) if bodies[0][j][1] + bodies[0][j][3] > 2 * bodies[0][0][1]] if over and bodies else []
            keep = juts(flank) if flank else [False, False]
            stay = juts([j for j in range(1, len(ours)) if j in over or solid_(ours[j])]) if len(spots) > len(bench.spots) else [False, False]
            for s in spots:
                go, wide_ = more[s[:2]]
                pos[s], adv[s] = [a + b for a, b in zip(pos[s], go)], adv[s] + wide_
            for i in (0, 1):
                if keep[i] or stay[i]:
                    have = {s: ends(s)[i] for s in spots}
                    want = {s: have[(*s, 0) if stay[i] and s in stay[i] else s] for s in bench.spots}
                    if stay[i] and not how_[i] and set(held) & set(range(1, len(ours))):
                        # 꼬리는 Allo의 다리에 맞대어 놓으므로 여백이 원본과 달라진다(굵기 900의 қ는 원본 51 · 우리 81단위). 원본은 꼬리의 여백을 글자마다 고르게 둔다(ң · ҷ · Қ: 굵기 400에서 70-81) →
                        # 원본이 꼬리를 피해 폭을 넓힌 굵기에서는 원본의 여백을 쓴다. 큰 시각 크기에서는 o의 여백이 주는 만큼 줄인다
                        for w in WEIGHTS:
                            a, b = kb(grp, w, g), placed(parts_at(w)[0][1], kb(grp, w, parts0[0][0]))
                            gap, body = ((q[0], width_of(grp, w, g) - q[2])[i] * S for q in (a, b))
                            q = kb(grp, w, parts0[0][0])
                            if body > (q[0], width_of(grp, w, parts0[0][0]) - q[2])[i] * S + OUT:
                                want.update({s: gap - tighter[s] / 2 for s in bench.spots if s[0] == w})
                    if keep[i]:
                        firm_ = {s for s in want if s[1] > HOME[1] and (s in keep[i] or not all(j in stood for j in flank))}      # 가로줄(ʄ)은 바탕 안에 있는 굵기에서도 이웃 글자의 몸과 나란하다. 옆에 선 기호(Ἃ)는 나온 자리에서만이다
                        want = {s: max(v, min(want[s[0], HOME[1]], NARROWEST[s] - bench.edge(cm[ord("o")], s)[3 + i])) if s in firm_ else v for s, v in want.items()}
                    for s in spots:
                        d = want[s[:2]] - have[s if stay[i] and s[:2] in stay[i] else s[:2]]
                        pos[s], adv[s] = [v + (0 if i or j % 2 else d) for j, v in enumerate(pos[s])], adv[s] + d
            if any(keep):
                room.append("".join(map(chr, cps[:1])) or name)
            if any(stay):
                firm.append("".join(map(chr, cps[:1])) or name)
            for j in range(1, len(ours)):
                if j not in held and (j not in tails or ours[j] in names):      # 획을 가로지르는 줄(Ҏ의 빗금)은 이을 것이 없다. 네모를 두면 속공간에 턱이 생긴다
                    continue
                look = lambda s: [move(space.shape(o, s), t) for o, t in (at(s)[0], at(s)[j])]      # noqa: B023
                slide = lambda s: bench.slide(ours[0], s) - bench.slide(ours[0], (*s[:2], 0)) if put is on_base else 0.0      # noqa: B023
                square = space.joint(look, bench.spots + bench.bent, slide) if j in held else space.plug(look, bench.spots + bench.bent)
                if not square and j in held:
                    space.bare.append(name)      # 맞닿았지만 네모가 필요 없는 것(ӻ의 갈고리): 끊기지 않았는지는 verify_parts의 whole이 본다
                if square:
                    (x0, y0, x1, y1), tvs = bench.tuples(square)
                    corner = lambda q: [(q[0], q[1]), (q[0], q[3]), (q[2], q[3]), (q[2], q[1])]
                    joins.setdefault(name, []).append((corner((x0, y0, x1, y1)), [(sup, corner(d)) for sup, d in tvs]))

        ng = Glyph()
        ng.numberOfContours, ng.components = -1, []
        for (p, t), o in zip(parts0, ours):
            c = GlyphComponent()
            c.glyphName, c.x, c.y, c.flags = o, 0, 0, 0x0002 | 0x0004
            if t[:4] != ONE:
                c.transform = [[t[0], t[1]], [t[2], t[3]]]
            ng.components.append(c)
        base, tvs = bench.tuples(pos)
        for i, c in enumerate(ng.components):
            c.x, c.y = base[2 * i], base[2 * i + 1]
        zero = all(round(v) == 0 for v in adv.values())
        order.append(name)
        font.setGlyphOrder(order)
        glyf.glyphOrder = order
        glyf.glyphs[name] = ng
        ng.recalcBounds(glyf)
        w0, wvs = bench.width(name, {s: round(v) for s, v in adv.items()})
        hmtx.metrics[name] = (w0, ng.xMin)
        rows = {tuple(sorted(sup.items())): [sup, d, 0] for sup, d in tvs}
        for sup, (d,) in wvs:
            rows.setdefault(tuple(sorted(sup.items())), [sup, [0] * (2 * len(parts0)), 0])[2] = d
        gvar.variations[name] = [TupleVariation(sup, list(zip(d[::2], d[1::2])) + [(0, 0), (wide_, 0), (0, 0), (0, 0)]) for sup, d, wide_ in rows.values()]
        gdef[name] = 3 if mark and zero else kclass.get(g, 1) if kclass.get(g, 1) != 3 or zero else 1
        # 커닝은 바탕 글자의 것을 물려받는다. 원본에서 폭이 바탕과 다른 것(ѹ · ʩ · Ⅱ)은 오른쪽 끝이 바탕의 끝이 아니므로 원본이 정한 무리를 따른다
        heir = how in ("같은 그림", "얹음") and not mark and ours[0] in allo_names and (whole or all(abs(width_of(grp, w, g) - width_of(grp, w, parts0[0][0])) <= 2 for w in WEIGHTS))
        made[name] = how, ours[0] if heir else None
        for s in bench.spots + bench.bent:
            bench._box.pop((name, s), None)
        seats.ground(name)
    if evened:
        print(f"  짠 글자의 옆 여백을 바탕 글자의 여백에 맞춘 것 {len(evened)}자: {' '.join(f'{a}({d})' for a, d in evened)}")
    if room:
        print(f"  튀어나온 부품의 여백을 큰 시각 크기에서도 지킨 것 {len(room)}자: {' '.join(room)}")
    if firm:
        print(f"  튀어나온 부품의 여백을 둥근 정도가 바뀌어도 지킨 것 {len(firm)}자: {' '.join(firm)}")
    return made, joins, space.bare


def unfold(font, names, joins):
    """names 가운데 뒤집거나 돌리거나 줄인 부품을 쓰는 글리프를 제 윤곽으로 바꾼다(좌우를 뒤집은 것은 점의 차례를 거꾸로 해 방향을 바로 한다).
    joins: {글리프: [맞닿은 부품을 잇는 네모]}: 이런 글리프도 제 윤곽으로 바꾸고 네모를 윤곽으로 더한다. 그 글리프를 부품으로 쓰는 글리프는 그대로 둔다. 반환: 바꾼 글리프 이름."""
    glyf, gvar, hmtx = font["glyf"], font["gvar"], font["hmtx"]

    def flat(name):
        """(점, 끝, on/off, {영역: (영역, 점마다의 변화)}): 부품은 푼다."""
        g = glyf[name]
        tvs = gvar.variations.get(name, ())
        if not g.isComposite():
            if not g.numberOfContours:
                return [], [], [], {}
            co, ends = [tuple(p) for p in g.coordinates], list(g.endPtsOfContours)
            out = {}
            for t in tvs:
                d = t.coordinates
                add_to(out, t.axes, (iup_delta(list(d), co + [(0, 0)] * 4, ends) if None in d else d)[:-4], len(co), 0)
            return co, ends, [f & 1 for f in g.flags], out
        co, ends, on, out = [], [], [], {}
        for i, c in enumerate(g.components):
            pts, es, fl, tv = flat(c.glyphName)
            (xx, xy), (yx, yy) = getattr(c, "transform", None) or ((1, 0), (0, 1))
            turned = xx * yy - xy * yx < 0
            put = (lambda seq: back(seq, es)) if turned else list
            n0 = len(co)
            co += put([(xx * x + yx * y + c.x, xy * x + yy * y + c.y) for x, y in pts])
            on += put(fl)
            ends += [e + n0 for e in es]
            for sup, d in tv.values():
                add_to(out, sup, put([(xx * x + yx * y, xy * x + yy * y) for x, y in d]), None, n0)
            for t in tvs:
                if t.coordinates[i] not in (None, (0, 0)):
                    add_to(out, t.axes, [t.coordinates[i]] * len(pts), None, n0)
        for square, rows in joins.get(name, ()):
            for sup, d in rows:
                add_to(out, sup, d, None, len(co))
            co, on, ends = co + square, on + [1] * 4, ends + [len(co) + 3]
        for sup, d in out.values():
            d += [(0, 0)] * (len(co) - len(d))
        return co, ends, on, out

    def add_to(out, sup, d, n, at):
        """영역 sup의 변화에 점 at부터 d를 더한다."""
        _, row = out.setdefault(tuple(sorted(sup.items())), (dict(sup), []))
        row += [(0, 0)] * (at + len(d) - len(row))
        for k, (dx, dy) in enumerate(d):
            row[at + k] = row[at + k][0] + dx, row[at + k][1] + dy

    done = {}
    for name in names:
        g = glyf[name]
        if g.isComposite() and (name in joins or any(hasattr(c, "transform") for c in g.components)):
            done[name] = flat(name), {tuple(sorted(t.axes.items())): (t.axes, [v or (0, 0) for v in t.coordinates[-4:]]) for t in gvar.variations.get(name, ())}
    for name, ((co, ends, on, tv), ghosts) in done.items():
        g = Glyph()
        g.numberOfContours, g.endPtsOfContours, g.flags = len(ends), ends, bytearray(on)
        base = [(otRound(x), otRound(y)) for x, y in co]
        g.coordinates = GlyphCoordinates(base)
        g.program = ttProgram.Program()
        g.program.fromBytecode(b"")
        g.recalcBounds(glyf)
        glyf.glyphs[name] = g
        hmtx.metrics[name] = hmtx.metrics[name][0], g.xMin
        gvar.variations[name] = rows = []
        for k in dict.fromkeys(list(tv) + list(ghosts)):
            sup = (tv.get(k) or ghosts[k])[0]
            d = [(otRound(x), otRound(y)) for x, y in tv[k][1]] if k in tv else [(0, 0)] * len(base)
            t = TupleVariation(sup, d + ghosts[k][1] if k in ghosts else d + [(0, 0)] * 4)
            if any(v != (0, 0) for v in t.coordinates):
                t.optimize(base + [(0, 0)] * 4, ends, tolerance=0.0)
                rows.append(t)
    return list(done)
