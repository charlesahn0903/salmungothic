#!/usr/bin/env python3
"""배열 규칙(모양 바꿈 · 커닝 · 결합 기호의 자리)을 두 원본과 견준다. 검사는 만든 글꼴의 표와 HarfBuzz(hb-shape)의 결과만 본다.

    .venv/bin/python -I scripts/verify_layout.py [글꼴 파일] [--part 이름] [--jobs 1]     # 없으면 build/allo/의 시험판(약 2분). 어긋난 것이 있으면 종료코드 1

1. Allo와 같은가: 표: Allo의 조회 · 기능 순서가 그대로이고(둥근 점 ss05만 모든 규칙의 끝으로 옮겼다: extra_layout.RoundDots), 어느 문자 · 언어에서나 같은 기능이 돌고,
   덧붙인 커닝 · 붙임점이 Allo의 글자끼리에는 아무 일도 하지 않는다(against_allo: 빌드의 검사도 이것을 부른다).
2. Allo와 같은가: 결과: Allo의 글자만으로 된 문장을 여러 기능과 언어(FEATURES · TONGUES)로 배열해 글리프와 자리가 모두 같은지 본다. 한글 높이로 옮긴 부호('.hang')는 원래 부호로 되돌려 본다.
3. Pretendard와 같은가: Pretendard의 기능마다, 그 기능이 바꾸는 글자를 모두 넣어 같은 구실의 글리프가 나오는지 본다(짝은 extra_layout.Layout.ours). 이음 · 문맥 · 언어별 모양도 같다.
   한자의 이체자 선택은 Pretendard JP의 짝마다 고른 그림이 나오거나(그림이 있는 것), 선택 문자가 무시되고 기본 글자가 나오는지 본다.
   기능을 둘씩 함께 켜도 뒤의 것이 사라지지 않는다(ss01 + sups). Allo에서도 사라지는 짝은 센다. 늘 켜진 규칙과 함께 써도 원본에서 듣는 자리마다 듣는다(contexts).
4. 결합 기호: 한 글자로 짠 것(ǎ)과 나누어 적은 것(a + ◌̌)의 기호 자리가 같은지, 기호가 글자(한글 · 한자 · 가나 · 숫자 · 부호까지)와 겹치지 않는지, 둘을 쌓아도 서로 겹치지 않는지,
   새로 넣은 위 기호(ȁ · ȃ)와 대문자의 옆에 선 기호(Ύ)의 가로 자리는 원본의 합성 글자하고만 견준다(marks_home).
   가로지르는 기호(U+0336)가 글자의 가운데를 지나고 세디유 · 오고네크가 글자 밑에 붙는지 본다. 시각 크기를 바꾸어도 새 기호와 글자의 틈은 Allo의 기호들만큼만 달라진다(marks_ride).
   이음 글자(tt) 뒤, 위로 올려 쓴 작은 글자(ⁿ) 밑, 쌓은 기호의 자리와, 글자의 끝에 그린 기호가 배열기마다 같은 자리에 오는지 본다(marks_held).
5. 친 글: 규칙을 켜 둔 그대로 배열해, 문장 부호가 올라가고 내려가는 자리가 Pretendard의 ss05와 같은지(무작위 글), 화살표 · 숫자 사이의 x · 전각 빈칸이 Allo나 Pretendard와 같이 바뀌는지 본다.
   둥근 점(ss05)을 켜도 달라지는 것은 점의 모양뿐이다(round_dots): 글리프마다 짝으로 바뀌고 자리 · 폭 · 높이는 그대로다. 점이 있는데 짝이 없는 글자를 찾는다.
   올린 부호를 되돌리는 기능(ss20)을 켜면 늘 켜진 규칙이 올린 것만 제자리로 돌아오고, Allo의 글자끼리는 Allo와 똑같다(lowered). 맥의 배열기에서도 같다.
   보이지 않는 글자(U+00AD · U+200B …)는 어느 글자 사이에서도 폭과 그림을 바꾸지 않는다. 피트와 인치(5'10")의 두 부호와 세 가지 붙임표는 높이가 갈리지 않는다.
   옮긴 부호의 높이는 시각 크기 · 결합 기호에 흔들리지 않고 같은 갈래의 부호끼리 갈리지 않으며, 새 글리프의 이름에서 글자가 읽힌다(signs).
   새 글자의 커닝은 바탕이 된 Allo의 글자나 원본과 같고(kerned), 커닝까지 넣어 나란히 놓은 두 그림은 부딪히지 않는다(apart: 띄운 짝은 필요한 만큼만 띄웠다).
"""
from __future__ import annotations

import functools
import itertools
import json
import operator
import random
import shutil
import statistics
import subprocess
import sys
import unicodedata as U
from array import array
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import extra_glyphs as X  # noqa: E402
import extra_layout as L  # noqa: E402
from fontTools import agl  # noqa: E402
from fontTools.pens.boundsPen import BoundsPen  # noqa: E402
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.varLib.varStore import VarStoreInstancer  # noqa: E402
from measure import outline  # noqa: E402
from rounding import _flatten  # noqa: E402

HB = shutil.which("hb-shape") or shutil.which("hb-shape", path="/opt/homebrew/bin:/usr/local/bin")
RAISED = L.RAISED
SPOTS = ("", "wght=100,opsz=32", "wght=900,opsz=9,ROND=100", "wght=600,opsz=20")          # 견주는 자리(빈 것은 기본)
FEATURES = ("", "case", "tnum", "tnum,ss01,ss02,ss03", "zero", "sups", "subs", "numr", "dnom", "frac", "cv01,cv02,cv03,cv04,cv05", "ss04", "-kern", "-calt,-clig,-liga", "ss05", "ss05,ss01,ss02,case", "ss20", "ss20,ss05,case")
TONGUES = ("bg", "sr", "mk")          # Allo에 제 모양이 있는 키릴 문자의 언어
GAP = 3             # 옆에 선 기호의 틈이 원본과 달라도 되는 만큼(단위). 틈은 0.5단위까지 재고 점과 자리는 정수로 맞춘다
OWN = "\u01fa\u01fb\u0390\u03b0\u1fd2\u1fd3\u1fe2\u1fe3"      # Ǻ ǻ ΐ ΰ ῒ ΐ ῢ ΰ. 두 기호를 원본의 그림대로 둔 글자: Ǻ · ǻ는 고리를 일부러 작게 그렸고(extra_glyphs.SMALLER), ϊ · ϋ에 강세를 더한 것은 강세를 두 점 사이에 끼웠다
SEAT_TOL = 25.6     # 짠 글자와 나누어 적은 글자의 기호 자리가 달라도 되는 거리(단위: em의 1.25%. 굵기 900 · 시각 크기 32의 Ѷ가 25). 원본이 합성 글자에서만 옆으로 옮긴 것(ῦ 17)과, 굵거나 큰 글자에서 글자에 닿지 않게 뗀 것(ḟ 20 · ϋ 15)이 이만큼이다


# ── 1. 표 ──
def view(x, old, num=None):
    """표를 견줄 수 있는 값으로 편다. old를 주면 그 글리프만 남긴다(무리에 더해 넣은 새 글리프를 빼고 본다). num: {조회의 번호: 견줄 번호}: 문맥 조회가 부르는 조회의 번호를 바꾸어 적는다(사이에 조회가 끼면 번호가 밀린다)."""
    name = type(x).__name__
    if name == "Coverage":
        return ("무리", tuple(g for g in x.glyphs if old is None or g in old))
    if name == "ClassDef":
        return ("갈래", tuple(sorted((g, c) for g, c in x.classDefs.items() if old is None or g in old)))
    if isinstance(x, (list, tuple)):
        return tuple(view(q, old, num) for q in x if old is None or set(getattr(q, "Component", ())) <= old)      # 새 글리프가 든 이음은 뺀다
    if isinstance(x, dict):                      # 글리프가 열쇠인 것(홑 바꿈 · 이음)도 넓혀 두었으면 새 글리프를 뺀다
        return tuple(sorted((k, view(v, old, num)) for k, v in x.items() if old is None or not isinstance(k, str) or k in old))
    if hasattr(x, "__dict__"):
        if name == "LookupSubTable" or hasattr(x, "ExtSubTable"):
            return view(x.ExtSubTable, old, num)
        return (name, tuple(sorted((k, num.get(v) if num is not None and k == "LookupListIndex" else view(v, old, num)) for k, v in vars(x).items() if not k.startswith("_") and not k.endswith("Count") and k not in ("Format", "reader", "font", "tableTag", "sortCoverageLast"))))
    return x


def _pairs(font, lo=0, hi=None):
    """커닝 표를 (조회 번호, 표)로."""
    for i, lk in list(enumerate(font["GPOS"].table.LookupList.Lookup))[lo:hi]:
        for st in L._subtables(lk):
            if type(st).__name__ == "PairPos":
                yield i, st


def _val(v):
    return () if v is None else tuple(sorted((k, view(q, None)) for k, q in vars(v).items()))


def _nothing(v):
    return v is None or not any(q for q in vars(v).values())


def _pair_view(st, old):
    """커닝 표 하나 → {첫 글리프: {둘째 글리프 | 갈래: 값}}, 둘째 글리프의 갈래. old의 글리프만."""
    keep = lambda g: old is None or g in old
    if st.Format == 1:
        return {g: {r.SecondGlyph: (_val(r.Value1), _val(r.Value2)) for r in ps.PairValueRecord if keep(r.SecondGlyph)} for g, ps in zip(st.Coverage.glyphs, st.PairSet) if keep(g)}, None
    rows = [tuple((_val(c.Value1), _val(c.Value2)) for c in rec.Class2Record) for rec in st.Class1Record]
    return {g: rows[st.ClassDef1.classDefs.get(g, 0)] for g in st.Coverage.glyphs if keep(g)}, {g: c for g, c in st.ClassDef2.classDefs.items() if keep(g) and c}


def _pair_views(lk, old):
    """커닝 조회 하나의 표들. 64 KB를 넘는 표는 저장할 때 둘로 나뉘므로, 잇달아 있는 같은 꼴의 표는 하나로 본다(짝이 앞의 표에 있으면 앞의 값이다)."""
    out = []
    for st in L._subtables(lk):
        rows, cls = _pair_view(st, old)
        if out and cls is None and out[-1][1] is None:
            for g, r in rows.items():
                out[-1][0][g] = {**r, **out[-1][0].get(g, {})}
        elif out and cls is not None and out[-1][1] == cls and not set(out[-1][0]) & set(rows):
            out[-1][0].update(rows)
        else:
            out.append((dict(rows), cls))
    return out


def out_of_order(font):
    """글리프 번호가 차례로 커지지 않거나 한 글리프가 두 번 실린 표 [(표, 조회 번호)]. 배열기는 둘로 나누어 찾으므로 그런 표에서는 글리프를 놓친다."""
    rank, bad = font.getReverseGlyphMap(), []
    up = lambda gl: all(rank[a] < rank[b] for a, b in zip(gl, gl[1:]))
    for tag in ("GSUB", "GPOS"):
        for i, lk in enumerate(font[tag].table.LookupList.Lookup):
            for st in L._subtables(lk):
                lists = [c.glyphs for v in vars(st).values() for c in (v if isinstance(v, list) else [v]) if hasattr(c, "glyphs")]
                lists += [[r.SecondGlyph for r in ps.PairValueRecord] for ps in {id(p): p for p in getattr(st, "PairSet", None) or ()}.values()]
                bad += [(tag, i)] if not all(map(up, lists)) else []
    return bad


def features_of(t):
    """{(스크립트, 언어, 기능): 조회 목록}: 언어 칸이 없는 스크립트는 'dflt'만."""
    out = {}
    for s in t.ScriptList.ScriptRecord:
        for lang, ls in [("dflt", s.Script.DefaultLangSys)] + [(r.LangSysTag, r.LangSys) for r in s.Script.LangSysRecord]:
            for i in ls.FeatureIndex if ls else ():
                r = t.FeatureList.FeatureRecord[i]
                out.setdefault((s.ScriptTag, lang, r.FeatureTag), []).extend(r.Feature.LookupListIndex)
    return out


def parted(allo, built):
    """{부호와 글리프를 나눈 글자의 글리프: Allo가 그 글자에 쓰던 글리프}(ʼ ← ’ · 줄을 나누는 붙임표 ← -). 보이지 않는 글자(U+00AD)는 뺀다."""
    now = built.getBestCmap()
    return {now[c]: g for c, g in allo.getBestCmap().items() if now.get(c, g) != g and U.category(chr(c)) != "Cf"}


def origin(allo, built):
    """우리가 더한 글리프 → 그것이 대신하는 글리프: 한글 높이로 옮긴 부호(uni2192.hang → rightArrow), 부호와 글리프를 나눈 글자, 그것들의 둥근 점의 짝(colon.hang.ss05 → colon.ss05)."""
    back, dots = {**L.raised(built), **parted(allo, built)}, X.round_map(built)
    back.update({dots[h]: dots[g] for h, g in list(back.items()) if h in dots and g in dots})

    def root(g):
        while g in back:                         # 두 걸음인 것도 있다: uni2010.hang → uni2010 → hyphen
            g = back[g]
        return g
    return root


def against_allo(allo, built, always=("calt", "rclt")):
    """만든 글꼴의 GSUB · GPOS가 Allo의 것을 그대로 품고 있는가. 반환: (적을 말 목록, 어긋난 것 목록)."""
    old, say, bad = set(allo.getGlyphOrder()), [], []
    twin = {h: g for h, g in {**L.raised(built), **parted(allo, built)}.items() if h not in old}
    round_, after = X.round_map(built), {}
    for g, h in round_.items():                  # 둥근 점의 짝: 새것은 어느 조회에서나, Allo의 것은 우리가 더한 조회에서 본디 글리프와 커닝이 같다
        (after if h in old else twin)[h] = g
    for tag in ("GSUB", "GPOS"):
        a, b = allo[tag].table, built[tag].table
        n = len(a.LookupList.Lookup)
        users = defaultdict(set)
        for k, v in features_of(b).items():
            for j in v:
                users[j].add(k[2])
        again = [j for j, lk in enumerate(b.LookupList.Lookup) if tag == "GSUB" and lk.LookupFlag == L.UNMARKED and users[j] == {"calt"}]      # 결합 기호를 건너뛰고 보는 사본(extra_layout.over_marks)
        at, diff = [j for j in range(len(b.LookupList.Lookup)) if j not in again][:n], []            # Allo의 조회가 있을 자리
        for i in L.lookups_of(allo, L.ROUND_TAG) if tag == "GSUB" else ():
            at[i] = len(b.LookupList.Lookup) - 1
        for i in range(n):
            la, lb = a.LookupList.Lookup[i], b.LookupList.Lookup[at[i]]
            if (la.LookupFlag, getattr(la, "MarkFilteringSet", None)) != (lb.LookupFlag, getattr(lb, "MarkFilteringSet", None)):
                diff.append(i)
            elif tag == "GPOS" and all(type(st).__name__ == "PairPos" for st in L._subtables(la)):
                pa, pb = _pair_views(la, None), _pair_views(lb, old)
                if pa != pb:
                    diff.append(i)
            elif [view(st, None) for st in L._subtables(la)] != [view(st, old, {k: j for j, k in enumerate(at)}) for st in L._subtables(lb)]:
                diff.append(i)
        bad += [f"{tag}: Allo의 조회 {diff}가 바뀌었다"] if diff else []
        inputs = lambda j: [c.glyphs for st in L._subtables(b.LookupList.Lookup[j]) for c in getattr(st, "InputCoverage", None) or [q for q in [getattr(st, "Coverage", None)] if q]]      # noqa: B023 이 자리에서만 부른다. 홑 바꿈에는 Coverage가 없다
        astray = [j for j in again if j - 1 not in at or inputs(j) != inputs(j - 1)]
        bad += [f"{tag}: 결합 기호를 건너뛰는 사본이 Allo의 같은 조회 바로 뒤에 있지 않다 {astray}"] if astray else []
        fa, fb = features_of(a), features_of(b)
        moved = [k for k, v in fa.items() if [j for j in fb.get(k, []) if j in at] != [at[i] for i in v] or [j for j in fb[k] if j not in at and j not in again and j < max((at[i] for i in v), default=-1)]]
        bad += [f"{tag}: Allo의 기능이 원래 조회를 같은 순서로 앞에 두지 않는다 {moved[:4]}"] if moved else []
        order = [r.FeatureTag for r in b.FeatureList.FeatureRecord]
        bad += [f"{tag}: 기능 목록이 알파벳 순서가 아니다"] if order != sorted(order) else []
        has = {k[:2]: {t for s, l, t in fb if (s, l) == k[:2]} - {"locl"} for k in fb}
        fewer = {k: sorted(set().union(*has.values()) - v) for k, v in has.items() if v != set().union(*has.values())}
        bad += [f"{tag}: 어떤 문자 · 언어에서만 돌지 않는 기능 {fewer}"] if fewer else []
        say.append(f"{tag}: Allo의 조회 {n}개 그대로 {not diff}, 기능 {len({k[2] for k in fa})}가지의 순서 그대로 {not moved}: 덧붙인 조회 {len(b.LookupList.Lookup) - n}개, 새 기능 " + " ".join(sorted({k[2] for k in fb} - {k[2] for k in fa})))
        if tag == "GSUB":
            plain = lambda k: fa.get(k) or fa.get((k[0], "dflt", k[2]), [])            # 새로 더한 언어(카탈루냐어 · 루마니아어)는 그 문자의 기본 규칙에서 시작한다
            rows = {k[:2]: tuple(tuple(j for j in fb.get((*k[:2], t), []) if j not in {at[i] for i in plain((*k[:2], t))}) for t in always) for k in fb}      # 기본 규칙이 빠진 언어는 바로 아래에서 본다
            most, least = next(iter(rows.values()))         # calt에 더한 것 · rclt에 더한 것: 어느 언어에서나 같고, rclt의 것은 calt에도 같은 순서로 있다
            uneven = [k for k, v in rows.items() if v != (most, least)] + [k for k in fb if k[2] in always and not {at[i] for i in plain(k)} <= {*fb[k]}]
            bad += [f"GSUB: 늘 켜는 조회가 언어마다 다르거나 {' · '.join(always)}에 함께 달려 있지 않다 {uneven[:4]}"] if uneven or not least or [i for i in most if i in least] != list(least) else []
            say.append(f"GSUB: 늘 켜는 조회 {len(least)}개({' · '.join(always)}), 끌 수 있게 calt에만 단 조회 {len(most) - len(least)}개(그 가운데 Allo의 문맥 조회 바로 뒤에 둔 사본 {len(again)}개)")
    # 덧붙인 커닝은 Allo의 글자끼리에는 아무 일도 하지 않는다
    n, loud = len(allo["GPOS"].table.LookupList.Lookup), 0
    for i, st in _pairs(built, n):
        if st.Format == 1:
            loud += sum(1 for g, ps in zip(st.Coverage.glyphs, st.PairSet) if g in old for r in ps.PairValueRecord if r.SecondGlyph in old)
        else:
            c2 = {c for g, c in st.ClassDef2.classDefs.items() if g in old} | {0}
            loud += sum(1 for g in st.Coverage.glyphs if g in old for c in c2 if not _nothing(st.Class1Record[st.ClassDef1.classDefs.get(g, 0)].Class2Record[c].Value1))
    bad += [f"GPOS: 덧붙인 커닝이 Allo의 글자끼리에 {loud}곳에서 일한다"] if loud else []
    # 옮긴 부호의 커닝 = 원래 부호의 커닝
    off = 0
    for i, lk in enumerate(built["GPOS"].table.LookupList.Lookup):
        same = {**twin, **(after if i >= n else {})}
        for rows, cls in _pair_views(lk, None) if any(type(st).__name__ == "PairPos" for st in L._subtables(lk)) else ():      # 저장할 때 둘로 나뉜 표는 하나로 본다
            off += sum(1 for h, g in same.items() if rows.get(h) != rows.get(g) or cls is not None and cls.get(h) != cls.get(g))
            if cls is None:
                off += sum(1 for r in rows.values() for h, g in same.items() if r.get(h) != r.get(g))
    bad += [f"GPOS: 옮긴 부호 · 둥근 점의 커닝이 원래 글리프와 다른 곳 {off}개"] if off else []
    mixed = out_of_order(built)
    bad += [f"글리프가 차례대로 실리지 않았거나 두 번 실린 표 {len(mixed)}개: {sorted(set(mixed))[:6]}"] if mixed else []
    # 덧붙인 붙임점은 Allo가 이미 붙이는 기호와 글자의 짝을 다시 붙이지 않는다(붙이지 않던 짝에는 붙일 수 있다: 세디유와 x)
    def ties(lookups):
        out = set()
        for lk in lookups:
            for st in L._subtables(lk):
                if type(st).__name__ == "MarkBasePos":
                    of = defaultdict(set)
                    for m, r in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord):
                        of[r.Class] |= {m} & old
                    out |= {(m, g) for g, r in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord) if g in old for k, a in enumerate(r.BaseAnchor) if a is not None for m in of[k]}
                elif type(st).__name__ == "MarkMarkPos":
                    out |= {(m, g) for m in set(st.Mark1Coverage.glyphs) & old for g in set(st.Mark2Coverage.glyphs) & old}
        return out

    # 새 조회는 Allo의 조회 뒤에 돌아, 기호 위에 붙여 둔 기호를 글자로 되돌린다 → 그 뒤에 Allo의 같은 조회를 되풀이한다. 그 사본은 Allo와 하는 일이 같다
    whole = lambda lk: (lk.LookupFlag, [view(st, None) for st in L._subtables(lk)])
    theirs = [whole(lk) for lk in allo["GPOS"].table.LookupList.Lookup]
    again = len(ties(allo["GPOS"].table.LookupList.Lookup) & ties([lk for lk in built["GPOS"].table.LookupList.Lookup[n:] if whole(lk) not in theirs]))
    bad += [f"GPOS: 덧붙인 붙임점이 Allo가 이미 붙이는 짝 {again}개를 다시 붙인다"] if again else []
    say.append(f"GPOS: 덧붙인 커닝 · 붙임점이 Allo의 글자끼리에 하는 일 {loud + again}, 한글 높이로 옮긴 부호와 둥근 점의 짝 {len(twin) + len(after)}개의 커닝이 원래 글리프와 같음 {not off}")
    return say, bad


# ── 2 · 3. 결과(HarfBuzz) ──
def shape(font, lines, feats="", loc="", script="", lang="", by=""):
    """줄마다 [(글리프, 폭, dx, dy) …]. by: 쓸 배열기(없으면 HarfBuzz의 것. coretext는 맥의 것)."""
    a = [HB, str(font), "--output-format=json", "--no-clusters", "--text-file=-"] + [f"--{k}={v}" for k, v in (("features", feats), ("variations", loc), ("script", script), ("language", lang), ("shapers", by)) if v]
    r = subprocess.run(a, input="\n".join(lines) + "\n", capture_output=True, text=True, env={"LC_ALL": "ko_KR.UTF-8"})
    if r.returncode:
        raise RuntimeError(f"hb-shape: {r.stderr[:500]}")      # 일꾼 프로세스에서도 부른다. SystemExit는 주 프로세스에 전해지지 않는다
    out = [[(q["g"], q["ax"], q["dx"], q["dy"]) for q in json.loads(l)] for l in r.stdout.splitlines()]
    assert len(out) == len(lines), "hb-shape 결과의 줄 수가 다르다"
    return out


def allo_lines(allo):
    """Allo의 글자만으로 된 줄: 글자마다 앞뒤에 24자를 붙인 것 · 결합 기호를 붙인 것 · 문장."""
    code = [c for c in sorted(allo.getBestCmap()) if not X.private(c) and U.category(chr(c))[0] not in "CZ"]
    lines = [f"{chr(c)}{b}{chr(c)}" for c in code for b in "HOnoag0168.,:;-–—()[]\"'+"]
    lines += [f"n{chr(c)}\u0301{chr(c)}\u0323H" for c in code if U.category(chr(c))[0] == "L"]
    lines += [f"n{chr(c)}{chr(m)}H" for c in code if U.category(chr(c))[0] == "L" for m in sorted(allo.getBestCmap()) if U.combining(chr(m))]
    lines += [f"{w}{s}{d}" for w in ("att", "left", "off", "atf", "data", "l", "g", "AG", "1", "4") for s in "+−-–:=×(@" for d in "14$Aat"]
    lines += ["(HTML attributes)", "(AI app settings)", "iOS (Settings button)", "(TTF attachments)", "(attributes HTML)", "(AB cde fgh ijkl)", "A (Battery statistics)", "(Конституция РФ)", "(организация РФ)", "(ДК) К:В Д-Д А-Л 1-Ж"]      # Allo의 괄호 규칙은 안쪽의 글자를 14자까지 센다
    return lines + ["Hello, World -> (ABC) 12:30 [A-B] @X +8 1/2 fi ffi fï <-- => <=> don’t “A” ‘b’ 1° ·"]


def same_shaping(allo, allo_file, built, ours, layout, spots=SPOTS, feats=FEATURES):
    """2. Allo의 글자끼리의 결과. Allo의 글리프는 자리까지 같아야 하고, Allo가 손대지 않는 글자를 우리가 더한 규칙으로 바꾸는 것(sups의 ⁿ, 점 없는 ị)만 다를 수 있다.
    그 글자의 폭 · 붙임점과, 바로 앞 글자와의 커닝은 새 모양의 것이다."""
    old, A, O, round_a, round_o = set(allo.getGlyphOrder()), L.singles(allo), L.singles(built), X.round_map(allo), X.round_map(built)
    plain = origin(allo, built)
    # HarfBuzz는 나누어 적은 글자를 글꼴에 있는 한 글자로 합친다(ǹ): Allo에는 없던 글자가 되는 줄은 4번(결합 기호)에서 본다
    acm = allo.getBestCmap()
    lines, say, bad, runs, swaps = [l for l in allo_lines(allo) if all(ord(c) in acm for c in U.normalize("NFC", l))], [], [], 0, 0
    kin = {}                                               # Allo가 문맥(calt)에서 먼저 바꾸어 둔 모양: + → plus.case
    for m in A.get("case", ()):
        for g, h in m.items():
            kin.setdefault(g, set()).add(h)
    loose = {h for c, g in acm.items() if U.combining(chr(c)) for h in (g, round_a.get(g, g))}      # Allo가 붙일 자리를 주지 않은 글자(ŋ · 1 · +) 뒤에서 떨어지던 기호(둥근 점의 짝도): 그런 글자에는 우리가 자리를 둔다
    soft = {o: n for g, h in layout._nested().items() for o in layout.ours.get(g, ()) for n in layout.ours.get(h, ())}
    cyr = [l for l in lines if any("Ѐ" <= c <= "ԯ" for c in l)]
    for loc, f, tongue in [(loc, f, "") for loc in spots for f in (feats if not loc else feats[:3])] + [("", f, t) for t in TONGUES for f in feats[:2]]:
        on = [t for t in f.split(",") if t and t[0] != "-"]
        more = defaultdict(set)                        # {Allo의 글리프: 더한 규칙이 낼 수 있는 글리프들}
        for g, h in soft.items():
            more[g].add(h)
        for t in on:
            done = {g for m in A.get(t, ()) for g in m}
            for v, h in [(v, plain(h)) for m in O.get(t, ()) for g, h in m.items() if g in old and g not in done for v in (g, *kin.get(g, ()))]:
                more[v].add(h)
        if L.ROUND_TAG in on:                          # 더한 규칙이 낸 글리프도 점이 둥근 짝이 된다
            for g, hs in [(g, hs) for g, hs in more.items() if g in round_a]:
                more[round_a[g]] = more.get(round_a[g], set()) | {round_o.get(h, h) for h in hs}
        text, how = (cyr, ("cyrl", tongue)) if tongue else (lines, ("", ""))
        a, b = shape(allo_file, text, f, loc, *how), [[(plain(g), *r) for g, *r in row] for row in shape(ours, text, f, loc, *how)]
        runs += 1
        off = Counter()
        for x, y in zip(a, b):
            if len(x) != len(y):
                off["글리프 수"] += 1
                continue
            new = [p[0] != q[0] and q[0] in more.get(p[0], ()) for p, q in zip(x, y)]
            swaps += sum(new)
            for k, (p, q) in enumerate(zip(x, y)):
                if new[k] or p == q or p[0] == q[0] and p[0] in loose and tuple(p[2:]) == (0, 0):
                    continue
                mark = p[1] == 0                       # 새 모양의 바탕에 붙은 기호는 자리가, 새 모양의 바로 앞 글자는 커닝이 새 모양의 것이다
                if p[0] == q[0] and (mark and any(new[:k]) or not mark and (p[2:] == q[2:]) and any(n for n, z in zip(new[k + 1:], y[k + 1:]) if z[1])):
                    continue
                off[p[0], q[0]] += 1
        if off:
            bad.append(f"Allo와 다른 글리프 · 자리 {sum(off.values()):,}곳({loc or '기본'}, 기능 '{f}'{', 언어 ' + tongue if tongue else ''}): {off.most_common(4)}")
    say.append(f"Allo의 글자끼리: {len(lines):,}줄 × {runs}가지(기능 · 자리 · 언어)에서 글리프와 자리가 Allo와 같음 {not bad}: Allo가 손대지 않던 글자를 더한 규칙이 바꾼 곳 {swaps:,}")
    return say, bad


def same_features(kr, kr_file, built, ours, layout):
    """3. Pretendard의 기능마다 같은 구실의 글리프가 나오는가."""
    ocm, P, rev, say, bad = built.getBestCmap(), L.singles(kr), defaultdict(list), [], []
    for c, g in kr.getBestCmap().items():
        if c in ocm and not X.private(c):
            rev[g].append(c)
    like = lambda g: layout.ours.get(g, []) + layout.also.get(g, [])
    kept = seen = 0
    tags = [(t, p) for t, ps in L.GROW.items() for p in ps] + [(t, p) for t, (p, _) in L.FRESH.items()] + [("pnum", "pnum"), ("sinf", "sinf")]
    total = 0
    for tag, src in tags:
        cs = sorted({c for g, cc in rev.items() if L.step(P.get(src, ()), g) != g for c in cc})
        if tag in L.OWN:                                   # Allo가 그대로 두기로 한 글자(tnum의 쉼표)
            cs, n = [c for c in cs if c not in layout.plan.acm or L.step(layout.A[tag], ocm[c]) != ocm[c]], len(cs)
            kept += n - len(cs)
        if not cs:
            continue
        off_ = ("", "") if layout.eased(src) else (",-calt", ",-calt,-rclt")      # 쌍점(cv15)은 늘 켜진 규칙이 올린 것을 받는다
        x, y = shape(kr_file, [chr(c) for c in cs], src + off_[0]), shape(ours, [chr(c) for c in cs], tag + off_[1])
        off = [f"{chr(c)}({c:04X}) {q[0][0]} ← {p[0][0]}" for c, p, q in zip(cs, x, y) if q[0][0] not in like(p[0][0])]
        total, seen = total + len(cs), seen + 1
        bad += [f"기능 {tag}(Pretendard {src})에서 다른 글리프 {len(off)}자: {off[:6]}"] if off else []
    say.append(f"Pretendard의 기능 {seen}가지 · 글자 {total:,}자: 같은 구실의 글리프가 나옴 {not bad}(Allo를 따라 그대로 둔 글자 {kept}, 글자표에 있는 글자를 바꾸지 않아 견줄 것이 없는 기능 {len(tags) - seen}가지)")
    seqs = [("", s) for s in ("i\u0335\u0301", "ɨ\u0301", "ј\u0301", "A\u20dd", "가\u20dd", "12\u20dd", "\u20ddA", "→\u20dd", "ĳ\u0301")] + [("dlig", "!?"), ("dlig", "?!"), ("ordn", "1a 2o No.")]
    langs = [("Latn", "ro", "Şşţ"), ("Latn", "ca", "L·L l·l"), ("Latn", "en", "L·L ŞŢ")]
    off = []
    for f, s, script, lang in [(f, s, "", "") for f, s in seqs] + [("", s, sc, la) for sc, la, s in langs]:
        p, q = (shape(file, [s], ",".join(v for v in (f, "-calt,-rclt") if v), "", script, lang)[0] for file in (kr_file, ours))
        if len(p) != len(q) or any(b[0] not in like(a[0]) for a, b in zip(p, q)):
            off.append(f"{f or lang or 'ccmp'} {s!r}: {[g[0] for g in q]} ← {[g[0] for g in p]}")
    bad += [f"이음 · 문맥 · 언어별 모양이 다른 것 {len(off)}개: {off}"] if off else []
    say.append(f"이음 · 문맥 · 언어별 모양 {len(seqs) + len(langs)}가지: Pretendard와 같음 {not off}")
    comma = [g for g, *_ in shape(ours, ["ŞşŢţ"], "", "", "Latn", "ro")[0]]      # 원본에는 Ţ만 빠져 있다
    bad += [f"루마니아어에서 쉼표를 단 글자가 되지 않는다: {comma}"] if comma != [ocm[c] for c in (0x218, 0x219, 0x21A, 0x21B)] else []
    return say, bad


def contexts(allo, kr, kr_file, built, ours, layout):
    """3-4. 기능은 늘 켜진 규칙과 함께 쓰인다. 규칙을 켜 둔 채 소문자 · 대문자 · 숫자 · 한글 사이에서 기능을 하나씩 켰을 때, 원본(ss05를 켠 것: 우리의 기본 모습)에서 바뀌는 글자는 우리도 바뀌고
    원본에서 그대로인 글자는 우리도 그대로인가(자리가 SEAT_TOL 안에서만 달라지는 것은 그대로로 본다: 한글 높이의 쌍점과 대문자 높이의 쌍점). 둘 다 바뀌면 원본의 그 모양이거나 그 글자를 홀로 썼을 때의 모양이어야 한다. 크기 · 자리 · 폭을 정하는 기능(extra_layout.SEATS)과 Allo에 있던 기능은 Allo의 뜻이 따로 있어 앞의 것만 본다."""
    ocm, P, rev, off, seen, box, odd, skip, root = built.getBestCmap(), L.singles(kr), defaultdict(list), defaultdict(list), 0, Boxes(built), defaultdict(list), [], origin(allo, built)
    bare, high = lambda g: root(g).replace(".case", ""), lambda g: ".case" in g or L.RAISED in g
    for c, g in kr.getBestCmap().items():
        if c in ocm and not X.private(c):
            rev[g].append(c)
    like = lambda g: layout.ours.get(g, []) + layout.also.get(g, [])
    for tag, src in [(t, p) for t, ps in L.GROW.items() for p in ps] + [(t, p) for t, (p, _) in L.FRESH.items()] + [("pnum", "pnum"), ("sinf", "sinf")]:
        cs = sorted({c for g, cc in rev.items() if L.step(P.get(src, ()), g) != g for c in cc if U.category(chr(c)) != "Zs" and (tag not in L.OWN or c not in layout.plan.acm or L.step(layout.A[tag], ocm[c]) != ocm[c])})
        rows = [a + chr(c) + a for a in "aA1가" for c in cs]
        if not rows:
            continue
        alone = {c: {bare(g) for g, *_ in r} for c, r in zip(cs, shape(ours, [chr(c) for c in cs], tag))}
        for t, a, b, a0, b0, x, y in zip(rows, shape(kr_file, rows, "ss05"), shape(kr_file, rows, "ss05," + src), shape(kr_file, rows), shape(kr_file, rows, src), shape(ours, rows), shape(ours, rows, tag)):
            if {len(v) for v in (a, b, a0, b0, x, y)} != {3}:
                skip.append(f"{tag} {t}")
                continue
            seen += 1
            if a[1][0] == b[1][0]:                   # 원본은 ss05가 먼저 바꾼 부호를 fwid · numr이 놓친다. 우리는 ss05의 모양이 기본이므로 ss05를 끈 원본과도 견준다
                a, b = a0, b0
            them, us = a[1][0] != b[1][0], x[1][0] != y[1][0]
            if them and not us and y[1][0] not in like(b[1][0]) or us and not them and tag in L.FRESH and tag not in L.SEATS and max(abs(u - v) for u, v in zip(box(x[1][0], ""), box(y[1][0], ""))) > SEAT_TOL:
                off[tag].append(f"{t} {x[1][0]} → {y[1][0]} (원본 {a[1][0]} → {b[1][0]})")
            if them and us and (bare(y[1][0]) not in {bare(g) for g in like(b[1][0])} | alone[ord(t[1])] or high(x[1][0]) and not high(y[1][0]) and bare(x[1][0]) == bare(y[1][0])):      # 뒤의 것: 그림은 그대로인데 올린 것만 풀렸다
                odd[tag].append(f"{t} {x[1][0]} → {y[1][0]} (원본 {a[1][0]} → {b[1][0]})")
    return [f"기능을 늘 켜진 규칙과 함께 쓴 글 {seen:,}개(소문자 · 대문자 · 숫자 · 한글 사이): 원본에서 듣는 자리에서만 들음 {not off}, 바뀐 모양이 맞음 {not odd}. 글리프가 이어지거나 나뉘어 보지 못한 글 {len(skip)}개 {skip[:6]}"], \
           [f"늘 켜진 규칙과 함께 쓰면 원본과 {t_} {len(v_)}가지: { {t: (len(v), v[:3]) for t, v in v_.items()} }" for t_, v_ in (("다르게 듣는 기능", off), ("다른 모양이 되는 기능", odd)) if v_]


def together(allo_file, ours, built):
    """3-3. 기능 둘을 함께 켤 때 한쪽의 일이 사라지지 않는가. Allo에서도 사라지는 짝은 Allo의 뜻이라 세기만 한다."""
    chars = list("0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZßæøđħŋłɑʒǎκкЧäạǟӓÏİỊΪ:…•÷")
    small = ("sups", "subs", "sinf", "fwid", "numr", "dnom", "frac", "ordn", "tnum", "zero", "case", L.ROUND_TAG)
    # 한 글자를 정해진 크기 · 자리로 바꾸는 기능: 둘을 함께 켤 수 없는 것이 옳다(윗첨자이면서 아래첨자인 2는 없다). 그 모양에는 고정 폭 숫자 · 빗금 영 · 대문자 높이의 짝도 없다:
    # Allo도 sups와 tnum을 함께 켜면 첨자가 이긴다
    rivals, single = {"sups", "subs", "sinf", "fwid", "numr", "dnom"}, {"tnum", "zero", "case"}

    def lost(file, have):
        name = lambda f: [r[0][0] for r in shape(file, chars, f)]
        plain, one = name(""), {t: name(t) for t in sorted(have) if t in small or t[:2] in ("ss", "cv") or t in ("salt", "pnum")}
        out = {}
        for b in small:
            for a, x in one.items():
                if b not in one or a == b or x == plain or {a, b} <= rivals or {a, b} & rivals and {a, b} & single:
                    continue
                gone = "".join(c for c, z, o, l, w in zip(chars, plain, one[b], x, name(f"{a},{b}")) if z not in (o, l) and o != l and w == l)
                if gone:
                    out[f"{a} + {b}"] = gone
        return out

    have = lambda f: {r.FeatureTag for r in f["GSUB"].table.FeatureList.FeatureRecord}
    theirs, mine = lost(allo_file, have(TTFont(allo_file, lazy=True))), lost(ours, have(built))
    off = {k: v for k, v in mine.items() if set(v) - set(theirs.get(k, ""))}
    return [f"기능 둘을 함께 켤 때 한쪽이 사라지는 짝: 우리 {len(mine)}가지: Allo에서도 그런 것을 빼면 {len(off)}가지"], [f"함께 켜면 사라지는 기능 {len(off)}가지: {dict(list(off.items())[:6])}"] if off else []


# ── 4. 결합 기호 ──
class Boxes:
    """글리프의 상자(자리마다)."""

    def __init__(self, font):
        self.font, self.sets, self.memo = font, {}, {}

    def __call__(self, g, loc):
        if (g, loc) not in self.memo:
            if loc not in self.sets:
                self.sets[loc] = self.font.getGlyphSet(location={k: float(v) for k, v in (t.split("=") for t in loc.split(",") if t)}, normalized=False)
            bp = BoundsPen(self.sets[loc])
            self.sets[loc][g].draw(bp)
            self.memo[g, loc] = bp.bounds
        return self.memo[g, loc]


def _still(box, g, loc):
    """글리프 g의 폭이 둥근 정도를 따르지 않는가. 따르는 글자(А)는 Allo의 붙임점이 가만히 있고 획만 31단위까지 밀려 견줄 수 없다."""
    flat = loc.split(",ROND")[0]
    box(g, flat)
    return abs(box.sets[loc][g].width - box.sets[flat][g].width) < 1


def marks_sit(built, ours, kr, new, allo):
    """4. 결합 기호의 자리. new: 새로 넣은 글자(코드 포인트)."""
    cm, box, say, bad = built.getBestCmap(), Boxes(built), [], []
    kcm, kg, kbox, still = kr.getBestCmap(), kr["glyf"], Boxes(kr), functools.partial(_still, box)
    usual, odd = X.levels(kr, lambda g: kbox(g, "") or (0, 0, 0, 0)), []

    def drawing(m):
        """기호 m이 쓰는 그림: 다른 기호 하나를 그대로 부품으로 쓴 것(U+030B는 ő의 ˝)이면 그 기호."""
        g = built["glyf"][m]
        return drawing(g.components[0].glyphName) if g.isComposite() and len(g.components) == 1 and not hasattr(g.components[0], "transform") else m

    def leaves(m):
        """기호 m의 부품들의 그림(U+0324는 점 둘). 부품이 없으면 자신."""
        g = built["glyf"][m]
        return [v for c in g.components for v in leaves(c.glyphName)] if g.isComposite() and not any(hasattr(c, "transform") for c in g.components) else [m]

    # 한 글자로 짠 것과 나누어 적은 것: HarfBuzz는 한 글자로 합칠 수 있으면 합치므로, 합쳐지지 않게 사이에 보이지 않는 이음표(U+034F)를 끼우고 ccmp를 끈다
    # Allo의 글자에 붙임점이 있는 Allo의 기호를 얹은 것(ț)은 자리가 모두 Allo의 것이다. 합성 글자의 자리와 붙임점이 서로 다르더라도 우리가 정한 것이 아니므로 따로 센다.
    # Allo가 한 글자로 짠 것(Ý)과 붙임점(Y + ´)은 굵을수록 어긋나고(굵기 900에서 63단위) 붙임점은 둥근 정도도 따르지 않는다. 우리가 짠 글자(Ӱ · Ῡ)는 한 글자로 짠 것을 따르므로, 같은 바탕의 Allo의 글자에서 잰 그 어긋남을 빼고 견준다
    seated = {(m, b) for lk in allo["GPOS"].table.LookupList.Lookup for st in lk.SubTable for st in [getattr(st, "ExtSubTable", st)] if type(st).__name__ == "MarkBasePos"
              for m, r in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord) for b, q in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord) if q.BaseAnchor[r.Class] is not None}
    fixed = {m for m, _ in seated}
    pre, refs, theirs, other = [], [], set(), []
    for c in sorted(cm):
        d = U.normalize("NFD", chr(c))
        g = built["glyf"][cm[c]]
        if len(d) not in (2, 3) or not all(ord(q) in cm for q in d) or U.combining(d[1]) not in (*L.SIDE, 202) or not g.isComposite():
            continue
        # 한 글자로 짤 때 쓴 그림이 나누어 적을 때의 그림과 같은 것만 견준다(그리스 문자의 강세, Ќ의 바탕은 원본이 다른 그림을 썼다). 기호가 둘인 글자(ḹ)는 글자에 가까운 첫 기호를 본다
        ps, want = [q.glyphName for q in g.components], leaves(cm[ord(d[1])])
        j = next((i for i in range(1, len(ps)) if [v for q in ps[i:i + len(want)] for v in leaves(q)] == want), None)
        if j is None or len(ps) != 1 + sum(len(leaves(cm[ord(q)])) for q in d[1:]) or box(ps[0], "") != box(cm[ord(d[0])], ""):
            other += [chr(c)] if c in new else []
            continue
        row = chr(c), d[0] + "\u034f" + d[1], (drawing(cm[ord(d[1])]), ps[0]), range(j, j + len(want))
        if not {c, *map(ord, d)} & new:                      # Allo의 글자끼리: 견줄 값으로만 쓴다
            if row[2] in seated and len(d) == 2:
                refs.append(row)
            continue
        q = kg[kcm[c]].components[1] if c in kcm and kg[kcm[c]].isComposite() and len(kg[kcm[c]].components) == 2 else None
        if q is not None and U.combining(d[1]) == 230 and q.glyphName in usual and all(v is None or abs(q.y - v) > 4 for v in usual[q.glyphName]):
            odd.append(chr(c))                               # 원본이 같은 기호를 다른 글자보다 높거나 낮게 얹은 글자(Ӹ)는 원본을 따른다: 실제로 어긋날 때만 뺀다
        pre.append(row)
        if c not in new and ord(d[0]) not in new and drawing(cm[ord(d[1])]) in fixed:
            theirs.add(chr(c))
    if 0x34F not in cm:
        say.append("결합 기호를 나누어 적은 글자: U+034F가 없어 견주지 않았다")
        pre = []
    worst, loose, raised, strange, lost, highs = [], set(), set(), set(), set(), {drawing(cm[c]) for c in cm if U.combining(chr(c)) == 230}
    based = {(b, m in highs) for m, b in seated}
    kin = {m: i for i, lk in enumerate(allo["GPOS"].table.LookupList.Lookup) for st in lk.SubTable for st in [getattr(st, "ExtSubTable", st)] if type(st).__name__ == "MarkBasePos" for m in st.MarkCoverage.glyphs}
    kind = lambda text: kin.get(cm[ord(text[-1])])           # Allo가 기호를 거는 무리: 위의 기호 · 아래의 점과 쉼표 · 세디유 · 오고네크가 저마다 다르다. 새 기호는 None
    common = {up: Counter(kind(t) for _, t, *_ in refs if (U.combining(t[-1]) == 230) == up).most_common(1)[0][0] for up in (False, True)} if refs else {}      # 그쪽에 가장 많이 쓰인 무리: 새 기호는 그 붙임점을 쓴다

    def typed(rows, loc):
        """줄마다 (한 글자로 짠 것의 상자, 나누어 적은 것의 [상자, 가로, 세로] …, 기호의 (왼쪽, 아래) 끝의 차 | None, 짠 글자에서 바탕의 위 끝과 기호의 틈, 기호가 바탕의 위에 있는가, 바탕의 그쪽 끝의 높이). 사이에 U+034F를 끼워도 글꼴의 ccmp가 도로 한 글자로 합치므로(ṉ) ccmp를 끈다."""
        for (*_, js), p, q in zip(rows, *(shape(ours, [r[n] for r in rows], "-calt,-rclt,-kern,-ccmp", loc) for n in (0, 1))) if rows else ():
            two = [[box(g, loc), dx + sum(r[1] for r in q[:i]), dy] for i, (g, _, dx, dy) in enumerate(q) if box(g, loc)]
            one, rp = box(p[0][0], loc), RecordingPen()
            box.sets[loc][p[0][0]].draw(rp)
            ps = [v for op, v in rp.value if op == "addComponent"]
            if len(two) != 2 or len(ps) <= js[-1]:           # 그래도 합쳐진 것은 견줄 기호가 따로 없다
                yield one, two, None, None, None, None
                continue
            at, b = [(*(v + t[4 + i % 2] for i, v in enumerate(box(m, loc))),) for m, t in (ps[j] for j in js)], [v + ps[0][1][4 + i % 2] for i, v in enumerate(box(ps[0][0], loc))]
            x, y, top = min(v[0] for v in at), min(v[1] for v in at), max(v[3] for v in at)
            up = y + top > b[1] + b[3]
            yield one, two, (x - two[1][0][0] - two[1][1], y - two[1][0][1] - two[1][2]), y - b[3], up, b[3 if up else 1]

    def lean(loc):
        """Allo가 한 글자로 짠 자리 − 붙임점의 자리: {(바탕, 기호의 붙임점의 무리): 가로}, {(기호의 그림, 바탕의 위에 있는가): [(바탕의 그쪽 끝의 높이, 세로) …]}. 그리고 {〃: Allo가 그 기호를 얹은 가장 좁은 틈}. 같은 점 그림을 위(ė)에도 아래(ẹ)에도 쓴다."""
        out = [defaultdict(list) for _ in range(3)]
        for (_, text, (m, root), _), (*_, d, room, up, edge) in zip(refs, typed(refs, loc)):
            for v, k, x in zip(out, ((root, kind(text)), (m, up), (m, up)), (d[0], (edge, d[1]), room)) if d else ():
                v[k].append(x)
        return [{k: f(v) for k, v in o.items()} for o, f in zip(out, (statistics.median, sorted, min))]

    def lifted(rows, edge):
        """세로의 어긋남 가운데 뺄 만큼. Allo는 둥글게 넘친 C · G의 점을 E · Z의 것보다 높인다(굵기 900, 시각 크기 32에서 25단위) → 바탕의 끝의 높이가 같은 Allo의 글자가 있으면 그것만 본다(Ȯ · Ṡ)."""
        near = [d for y, d in rows if abs(y - edge) <= X.SAME] or [d for _, d in rows]
        return statistics.median(near) if near else 0

    spots = (*SPOTS[:3], "wght=900,opsz=32")
    for loc in spots if pre else ():
        flat = loc.split(",ROND")[0]
        (off, rise, room), home = lean(loc), lean(flat)[0] if flat != loc else {}
        for (x, text, (m, root), _), (one, two, slip, gap, up, edge) in zip(pre, typed(pre, loc)):
            if slip is None:
                lost.add(x)
                continue
            if (root, up) in based:
                # 새 글자(Υ)에 옮겨 둔 붙임점과, 새 기호(˝)를 받는 Allo의 글자의 붙임점은 기본 둥근 정도의 것에 획이 밀린 만큼을 더한 것이다
                ours_, k = ord(text[0]) in new or (m, root) not in seated, (root, common.get(up) if kind(text) is None else kind(text))
                k = k if k in off else (root, common.get(not up))      # Allo가 그쪽에 기호를 얹은 글자가 없으면(Ẉ) 반대쪽의 것(Ẃ)으로 본다: 바탕 글자의 가운데가 어긋난 것이라 두 쪽이 같다
                if not ours_ and k not in off and not still(root, loc):      # 견줄 글자가 없고 Allo의 붙임점이 획을 따라오지 않는 둥근 정도(Ж)
                    loose.add(x)
                    continue
                k = min(0, (home if ours_ and home else off).get(k, 0), key=lambda v: abs(slip[0] - v))      # 나누어 친 것과 같은 자리면 그대로 맞다(Ȩ)
                slip, two[1][1] = (slip[0] - k, slip[1]), two[1][1] + k
            k = lifted(rise.get((m, up), ()), edge)
            slip, two[1][2] = (slip[0], slip[1] - k), two[1][2] + k
            both = [min(v[0] + dx for v, dx, _ in two), min(v[1] + dy for v, _, dy in two), max(v[2] + dx for v, dx, _ in two), max(v[3] + dy for v, _, dy in two)]
            # 상자만 보면 기호가 글자의 폭 안에서 옆으로 어긋난 것(ᾶ)을 모른다 → 기호의 자리도 견준다. 기호가 둘인 글자는 기호의 자리만 본다
            d = max(*map(abs, slip), *([abs(u - v) for u, v in zip(one, both)] if len(U.normalize("NFD", x)) == 2 else []))
            if d > SEAT_TOL and x in odd:
                strange.add(x)
            elif d > SEAT_TOL and abs(slip[0]) <= SEAT_TOL and slip[1] > 0 and 0 < gap <= room.get((m, up), 0) + 1:      # 글자에 너무 가까워 뗀 것(ȟ): Allo가 그 기호를 얹은 가장 좁은 틈까지는 옳다
                raised.add(x)
            else:
                worst.append((d, x, loc or "기본", tuple(map(round, slip))))
    worst.sort(reverse=True)
    over, given = ([w for w in worst if w[0] > SEAT_TOL and (w[1] in theirs) == t] for t in (False, True))
    if worst:
        again = sum(len([1 for g, *_ in q if box(g, "")]) == 1 for q in shape(ours, [r[1] for r in pre], "-calt,-rclt,-kern"))
        say.append(f"한 글자로 짠 것과 나누어 적은 것 {len({w[1] for w in worst})}자 × {len(spots)}곳(친 글에서는 {again}자가 도로 한 글자로 합쳐진다): 상자 · 기호의 자리의 차이가 {SEAT_TOL:g}단위를 넘는 것 {len(over)}곳(가장 큰 것 {worst[0][0]:.0f} {worst[0][1]}). 원본이 다른 높이에 얹은 글자 {len(strange)}개 {''.join(sorted(strange))}, "
                   f"글자에 너무 가까워 뗀 것 {len(raised)}개 {''.join(sorted(raised))}, Allo의 합성 글자와 Allo의 붙임점이 원래 다른 것 {len({w[1] for w in given})}개 {''.join(sorted({w[1] for w in given}))}, "
                   f"바탕의 붙임점이 둥근 정도를 따르지 않아 기본 둥근 정도에서만 견준 것 {len(loose)}개 {''.join(sorted(loose))}. 견주지 않은 글자: 나누어 적을 때와 그림이 다른 것 {len(other)}자 {''.join(other)}, 따로 놓이지 않는 것 {len(lost)}자 {''.join(sorted(lost))}")
    # 새 기호가 바탕 글자와 겹치지 않는가
    marks = [c for c in cm if c in new and U.combining(chr(c)) in (230, 220, 240, 232) and not 0xFE20 <= c <= 0xFE2F]
    above = lambda c: U.combining(chr(c)) in (230, 232)
    older = [c for c in cm if c not in new and U.combining(chr(c)) in (230, 220)]      # Allo의 기호: Allo가 붙일 자리를 주지 않은 글자에 얹는다
    touch, aside, lines = [], [], [(b, c) for b in "oxOHагЖαωΩ훈漢か1ŋ" if ord(b) in cm for c in marks] + [(b, c) for b in "훈漢か1ŋагаαωΩ+→" if ord(b) in cm for c in older]
    for loc in SPOTS[:3]:
        for (b, c), q in zip(lines, shape(ours, [b + chr(c) for b, c in lines], "-calt,-rclt,-kern", loc)):
            if len(q) != 2:
                continue
            (g, adv, _, _), (m, _, dx, dy) = q
            mb, gb = box(m, loc), box(g, loc)
            if not mb or not gb:
                continue
            gap = mb[1] + dy - gb[3] if above(c) else gb[1] - mb[3] - dy
            if U.combining(chr(c)) == 232:                   # 오른쪽 위에 놓는 기호는 글자의 옆에 있어도 된다: 가로로도 겹칠 때만 겹친 것이고, 글자에서 멀지만 않으면 된다
                past = mb[0] + adv + dx - gb[2]
                if gap < 0 and past < 0:
                    touch.append((round(max(gap, past)), f"{b}+{c:04X}", loc or "기본"))
                if past > 160:
                    aside.append((round(past), f"{b}+{c:04X}", loc or "기본"))
                continue
            if gap < 0:
                touch.append((round(gap), f"{b}+{c:04X}", loc or "기본"))
            x = (mb[0] + mb[2]) / 2 + adv + dx
            room = 40
            if not gb[0] - room <= x <= gb[2] + room:
                aside.append((round(max(gb[0] - x, x - gb[2])), f"{b}+{c:04X}", loc or "기본"))
    touch.sort()
    far, tall = [], box(cm[ord("훈")], "") if ord("훈") in cm else (0, 0, 0, 0)      # 붙지 않고 멀리 떨어진 것
    for (b, c), q in zip(lines, shape(ours, [b + chr(c) for b, c in lines], "-calt,-rclt,-kern")):
        if len(q) == 2 and box(q[1][0], ""):
            (g, _, _, _), (m, _, dx, dy) = q
            mb, gb = box(m, ""), box(g, "")
            if X.wide(ord(b)):                               # 한글 · 한자 · 가나 위의 기호는 모두 한 높이다(가̇나̇). 키가 작은 か에서도 훈에서 잰 거리면 된다
                gb = [min(gb[1], tall[1]) if i == 1 else max(gb[3], tall[3]) if i == 3 else v for i, v in enumerate(gb)]
            d = mb[1] + dy - gb[3] if above(c) else gb[1] - mb[3] - dy
            if d > 460:
                far.append((round(d), f"{b}+{c:04X}"))
    # 둘을 쌓으면 뒤의 것이 앞의 것 위에 온다
    stack = [(b, p, q) for b in "ɛɔəаоeoxŋαωθ1훈漢ж" if ord(b) in cm for p in (0x303, 0x301, 0x308, 0x306, 0x30C, 0x304) for q in (0x301, 0x300, 0x308, 0x303) if p in cm and q in cm]
    piled = []
    for loc in SPOTS[:3]:
        for (b, p, q), row in zip(stack, shape(ours, [b + chr(p) + chr(q) for b, p, q in stack], "-calt,-rclt,-kern", loc)):
            bs = [(box(g, loc), dy) for g, _, _, dy in row[-2:]]
            if len(row) >= 3 and all(b_ for b_, _ in bs) and bs[1][0][1] + bs[1][1] < bs[0][0][3] + bs[0][1] - 1:
                piled.append((round(bs[0][0][3] + bs[0][1] - bs[1][0][1] - bs[1][1]), f"{b}+{p:04X}+{q:04X}", loc or "기본"))
    say.append(f"기호 둘을 쌓은 것 {len(stack)}가지 × {len(SPOTS[:3])}곳: 서로 겹치는 것 {len(piled)}곳")
    bad += [f"쌓은 두 기호가 겹치는 곳 {len(piled)}곳: {sorted(piled, reverse=True)[:6]}"] if piled else []
    # 글자를 가로지르는 기호는 글자의 가운데를 지나고, 세디유 · 오고네크는 글자의 아래 끝에 닿아야 한다
    across, hung = [c for c in cm if U.combining(chr(c)) == 1], [c for c in (0x327, 0x328) if c in cm]
    off, many = [], [(b, c) for b in "oxlOHWi5гЖ" if ord(b) in cm for c in across] + [(b, c) for b in "oxnpkzRXKджαω" if ord(b) in cm for c in hung]
    for loc in SPOTS[:3]:
        for (b, c), q in zip(many, shape(ours, [b + chr(c) for b, c in many], "-calt,-rclt,-kern", loc)):
            if len(q) != 2 or not box(q[1][0], loc):
                continue
            (g, adv, _, _), (m, _, dx, dy) = q
            mb, gb = box(m, loc), box(g, loc)
            x0, x1, y0, y1 = mb[0] + adv + dx, mb[2] + adv + dx, mb[1] + dy, mb[3] + dy
            if c in across:
                d = max(abs((x0 + x1) / 2 - (gb[0] + gb[2]) / 2), gb[1] - y0 if y1 < gb[1] else 0, y0 - gb[3])
            else:
                d = max(gb[0] - x1, x0 - gb[2], y0 - gb[1], gb[1] - 20 - y1)
            if d > max(2, 0.02 * (gb[2] - gb[0])):         # 붙임점은 둥근 정도 50에서 잰다. 둥근 정도 100에서 W의 상자는 가운데가 26단위 옮겨 간다(폭의 1.3%)
                off.append((round(d), f"{b}+{c:04X}", loc or "기본"))
    say.append(f"가로지르는 기호 {len(across)}개 · 세디유 · 오고네크를 글자에 얹은 것 {len(many)}가지 × {len(SPOTS[:3])}곳: 가운데를 벗어나거나 떨어진 것 {len(off)}곳 {sorted(off, reverse=True)[:6]}")
    bad += [f"글자를 벗어난 가로지르는 기호 · 세디유 · 오고네크 {len(off)}곳: {sorted(off, reverse=True)[:6]}"] if off else []
    bad += [f"글자에서 460단위 넘게 떨어진 결합 기호 {len(far)}곳: {sorted(far, reverse=True)[:6]}"] if far else []
    bad += [f"글자와 겹치는 결합 기호 {len(touch)}곳: {touch[:6]}"] if touch else []
    bad += [f"가운데가 글자의 옆으로 벗어난 결합 기호 {len(aside)}곳: {sorted(aside, reverse=True)[:6]}"] if aside else []
    bad += [f"한 글자로 짠 것과 자리가 다른 결합 기호 {len(over)}곳: {[(round(d), *v) for d, *v in over[:8]]}"] if over else []
    say.append(f"결합 기호(새 것 {len(marks)}개 · Allo의 것 {len(older)}개)를 글자에 얹은 것 {len(lines):,}가지 × {len(SPOTS[:3])}곳: 글자와 위아래로 겹치는 것 {len(touch)}곳 {touch[:6]}, 가운데가 글자의 옆으로 벗어난 것 {len(aside)}곳")
    return say, bad, over, touch


def marks_follow(built, ours, plan):
    """4-3. 다른 글자에 줄 · 꼬리나 반대쪽의 기호를 더한 글자(ɨ · ғ · ң · Ὕ)에 기호를 치면 바탕 글자에 친 것과 같은 자리에 앉는가. 여백을 넓히느라 바탕이 글자 안에서 옆으로 옮겨져 있으면 기호도 그만큼 가야 한다.
    합쳐지지 않게 사이에 보이지 않는 이음표(U+034F)를 끼운다. 위 · 아래 끝이 바탕과 같은 쪽만 본다.
    오른쪽 위에 붙는 기호(U+0358 · U+0315)는 위에 무엇을 얹었든 맨 안쪽 글자의 귀에 놓이므로, 기호를 얹은 글자(ó͘)까지 모두 가로 · 세로를 견준다."""
    cm, box = built.getBestCmap(), Boxes(built)
    code = {g: chr(c) for c, g in sorted(cm.items(), reverse=True) if not X.private(c)}
    letters = {g for c, g in cm.items() if U.category(chr(c))[0] in "LN"}

    still = functools.partial(_still, box)

    rows = []
    for name, (_, cps, grp, parts, turn) in plan.comps.items():
        if turn or grp != "latin" or len(parts) < 2 or parts[0] not in code or any(p in letters for p in parts[1:]) or not cps or cm.get(cps[0]) != name or U.category(chr(cps[0]))[0] != "L" or U.category(code[parts[0]])[0] != "L":
            continue
        rows.append((chr(cps[0]), name, code[parts[0]], parts[0]))
    marks, right = [c for c in (0x301, 0x30C, 0x323, 0x331, 0x330, 0x327, 0x328) if c in cm], [c for c in (0x358, 0x315) if c in cm]
    dressed, had = [], {r[1] for r in rows}
    for c, g in sorted(cm.items()):
        q, d = built["glyf"][g], U.normalize("NFD", chr(c))
        if g not in had and len(d) > 1 and U.category(d[0])[0] == "L" and all(U.combining(m) for m in d[1:]) and q.isComposite() and code.get(q.components[0].glyphName, " ").isalpha():
            dressed.append((chr(c), g, code[q.components[0].glyphName], q.components[0].glyphName))
    seen, off = 0, []

    def moved(name, base, loc):
        """바탕 글리프가 글자 안에서 옆으로 옮겨진 만큼: 부품이면 그 자리, 제 윤곽으로 푼 글자(ң)면 획이 옮겨진 것의 가운데 값이다. 빗금이 몸통을 지나는 글자(ȼ)는 획으로 재면 틀린다."""
        rp = RecordingPen()
        box.sets[loc][name].draw(rp)
        first = next((v for op, v in rp.value if op == "addComponent"), None)
        if first and first[0] == base and tuple(first[1][:4]) == (1, 0, 0, 1):
            return first[1][4]
        flat = lambda g: [_flatten(c) for c in X.Gauge.contours(box.sets[loc], g)[0]]
        return X.slid(flat(base), flat(name))

    for loc in SPOTS if 0x34F in cm else ():
        texts = [(r, m) for r in rows for m in marks + right] + [(r, m) for r in dressed for m in right]
        got = [shape(ours, [r[i] + "\u034f" + chr(m) for r, m in texts], "-calt,-rclt,-kern", loc) for i in (0, 2)]
        for (r, m), p, q in zip(texts, *got):
            a, b = box(r[1], loc), box(r[3], loc)
            side = 3 if U.combining(chr(m)) in (230, 232) else 1
            if p[0][0] != r[1] or q[0][0] != r[3] or m not in right and abs(a[side] - b[side]) > 2 or p[-1][0] != q[-1][0] or not still(r[3], loc):
                continue
            seen += 1
            at = lambda v: sum(t[1] for t in v[:-1]) + v[-1][2]
            d = at(p) - at(q) - moved(r[1], r[3], loc)
            d = max(d, p[-1][3] - q[-1][3], key=abs) if m in right else d
            if abs(d) > SEAT_TOL:
                off.append((round(d), f"{r[0]}+{m:04X}", loc or "기본"))
    off.sort(key=lambda v: -abs(v[0]))
    most = {}
    for d, t, _ in off:
        most.setdefault(t[0], (t[2:], d))
    say = f"획이나 반대쪽의 기호를 더한 글자 {len(rows)}자와, 오른쪽 위의 기호를 더 얹은 글자 {len(dressed)}자에 친 기호 {seen:,}곳: 바탕 글자에 친 것과 자리가 다른 것({SEAT_TOL:g}단위 초과) {len(off)}곳"
    return [say], [f"바탕 글자에서와 다른 자리에 앉는 기호 {len(off)}곳 · {len(most)}자(글자마다 가장 큰 것): {most}"] if off else []


def chosen(jp, built, ours):
    """3-2. 한자의 이체자 선택: Pretendard JP의 (한자, 선택 문자)마다 나온 그림이 JP에서 고른 그림과 같은가. 같은 그림의 짝은 두 글꼴이 같은 글자에 쓰는 것으로 안다."""
    import build_allo as B

    want, have, jcm, cm = B.variants(jp), B.variants(built), jp.getBestCmap(), built.getBestCmap()
    twin = defaultdict(set)                      # {JP의 그림: 우리 글리프}
    for c, g in jcm.items():
        if c in cm:
            twin[g].add(cm[c])
    keys, off, kept = [k for k in sorted(want) if k[0] in cm], [], 0
    for (c, vs), q in zip(keys, shape(ours, [chr(c) + chr(vs) for c, vs in keys])):
        got = [g for g, adv, *_ in q if adv]      # 무시된 선택 문자는 폭이 0인 빈칸으로 남는다
        if (c, vs) in have:
            kept += 1
            good = got == [have[c, vs]] and len(q) == 1 and (not twin[want[c, vs]] or have[c, vs] in twin[want[c, vs]])
        else:
            good = got == [cm[c]]
        if not good:
            off.append((chr(c), f"{vs:X}", got))
    return ([f"한자의 이체자 선택 {len(keys)}가지: 고른 그림이 나온 것 {kept}가지, 그림이 없어 기본 글자가 나온 것 {len(keys) - kept - len(off)}가지, 어긋난 것 {len(off)}가지"],
            [f"이체자 선택이 어긋난 것 {len(off)}가지: {off[:6]}"] if off else [] if kept else ["이체자 선택이 하나도 실리지 않았다"])


def marks_home(built, kr, old, scale, weights, plan):
    """4-4. 새로 넣은 위 기호(̏ · ̑ · ῎)를 얹은 글자에서 기호의 가로 자리를 원본의 그림하고만 견준다. 붙임점도 한 글자로 짠 자리도 같은 값(extra_glyphs.Seats)에서 나와, marks_sit의 견줌만으로는 함께 틀린 것을 모른다.
    글자의 위에 얹은 것: 기호의 가운데가 바탕의 가운데에서 벗어난 만큼이 원본 × 크기 비율과 같은가. 바탕이 Allo의 글자라 원본과 다른 만큼은, 같은 바탕에 Allo가 제 기호를 얹은 글자(ȁ에는 â · ä …)에서 난 차이로 뺀다.
    그런 글자가 없는 바탕(α · Ѷ)은 원본과 바로 견주고 수를 따로 적는다. 두 기호를 한 그림으로 그린 것(ΐ · ǻ)은 앞 기호가 그 기호만 얹은 글자(ϊ · å)에서와 같은 자리에 앉은 것도 옳다.
    대문자의 옆에 떨어져 선 것(Ύ · Ἂ): 바탕의 획과 기호 사이의 가장 좁은 틈이 원본 × 크기 비율과 같은가(원본에서 닿은 것은 SLIT). 시각 크기 14와 32에서 본다. 둘 다 원본과 모양이 같은 각진 모양(둥근 정도 0)에서 잰다.
    old: Allo의 글리프, weights: {우리 굵기: 원본의 굵기}, plan: 코드 없는 다른 모양(Ἰ.ss02)의 뜻과 그것을 짠 원본의 그림을 여기서 읽는다."""
    from extra_space import SLIT, TOUCH, far, move, placed
    from shapecheck import union_of

    box, kbox, cm, kcm, shapes = Boxes(built), Boxes(kr), built.getBestCmap(), kr.getBestCmap(), {}
    theirs, rows, gaps, single, one = defaultdict(list), [], [], set(), {}      # one: {(바탕의 그림, 기호): 그 기호만 얹은 글리프}
    rev = {g: c for c, g in sorted(cm.items(), reverse=True) if not X.private(c)}      # 코드가 없는 다른 모양(aring.1)은 바탕 글자의 뜻이다. Allo는 거기에 사용자 영역의 코드를 달아 두었다
    for g in built.getGlyphOrder():
        q, d = built["glyf"][g], U.normalize("NFD", chr(rev.get(g, rev.get(g.split(".")[0], 0x20))))
        if len(d) == 2 and q.isComposite() and len(q.components) == 2:
            one.setdefault((q.components[0].glyphName, d[1]), g)

    def ahead(a, b, loc):
        """두 기호를 한 그림으로 그린 글자(부품 a)의 앞 기호가, 그 기호만 얹은 글자(부품 b)에서보다 옆으로 밀린 만큼."""
        n = len(X.Gauge.contours(box.sets[loc], b[1][0])[0])
        cs = sorted((X.Gauge.box([c]) for c in X.Gauge.contours(box.sets[loc], a[1][0])[0]), key=lambda q: q[1])[:n]
        front = placed(a[1][1], (min(q[0] for q in cs), 0, max(q[2] for q in cs), 0))
        return lean([a[0], (None, None, front)]) - lean(b)

    def parts(b, g, loc):
        """부품 둘로 짠 글자의 [(부품, 변형, 상자) 둘]. 둘이 아니거나 빈 부품이 있으면 None."""
        b(g, loc)
        rp = RecordingPen()
        b.sets[loc][g].draw(rp)
        ps = [(v[0], v[1], b(v[0], loc)) for op, v in rp.value if op == "addComponent"]
        return [(p, t, placed(t, q)) for p, t, q in ps] if len(ps) == 2 and all(q for *_, q in ps) else None

    def lean(ps):
        """기호의 가운데 − 바탕의 가운데."""
        (_, _, a), (_, _, c) = ps
        return (c[0] + c[2] - a[0] - a[2]) / 2

    def gap(b, ps, loc):
        """바탕과 기호 사이의 가장 좁은 거리."""
        for p, *_ in ps:
            if (id(b), p, loc) not in shapes:
                shapes[id(b), p, loc] = union_of(X.Gauge.contours(b.sets[loc], p)[0])
        return far(*(move(shapes[id(b), p, loc], t) for p, t, _ in ps), 800)

    todo = {g: (c, kcm[c]) for c, g in sorted(cm.items(), reverse=True) if c in kcm}
    todo.update((g, (min(plan.stands[g]), p[0])) for g, p in plan.comps.items() if p[2] == "latin" and not p[1] and plan.stands.get(g))
    for g, (c, k) in sorted(todo.items(), key=lambda v: v[1][0]):
        d = U.normalize("NFD", chr(c))
        if len(d) < 2 or any(U.combining(q) != 230 for q in d[1:]) or g not in built["glyf"].glyphs or not built["glyf"][g].isComposite() or not kr["glyf"][k].isComposite():
            continue
        shown, home = chr(c) + (g[g.find("."):] if "." in g else ""), parts(kbox, k, f"wght={weights[400]}")
        aside = g not in old and U.category(chr(c)) in ("Lu", "Lt") and home and home[1][2][1] < home[0][2][3] and gap(kbox, home, f"wght={weights[400]}") >= TOUCH      # 기호가 바탕의 위 끝보다 낮은 데서 시작한다
        for w, v in weights.items():
            a, b = parts(box, g, f"wght={w},ROND=0"), parts(kbox, k, f"wght={v}")
            if not a or not b:
                single |= {shown} if g not in old else set()
            elif aside:
                want = max(SLIT, gap(kbox, b, f"wght={v}") * scale)
                gaps += [(round(gap(box, parts(box, g, loc), loc) - want, 1), shown, w, o) for o in (14, 32) for loc in [f"wght={w},opsz={o},ROND=0"]]
            elif g in old:
                theirs[a[0][0], w].append(lean(a) - lean(b) * scale)
            elif a[1][0] not in old:
                h = parts(box, one[a[0][0], d[1]], f"wght={w},ROND=0") if len(d) > 2 and (a[0][0], d[1]) in one else None
                rows.append((shown, a[0][0], w, lean(a) - lean(b) * scale, ahead(a, h, f"wght={w},ROND=0") if h else None))
    # 바탕이 Allo의 다른 모양(ss01의 a)인 새 글자: 그 바탕에는 원본의 그림과 견줄 Allo의 글자가 없다. Allo가 보통 모양의 바탕에서 다른 모양의 바탕으로 가며 제 기호를 옮긴 만큼(à → à.ss01) 새 기호(ȁ)도 옮겨 갔는가를 본다
    slid, plain = defaultdict(list), {}
    for g in built.getGlyphOrder():
        h = g.split(".")[0]
        if "." in g and h in built["glyf"].glyphs and all(built["glyf"][q].isComposite() and len(built["glyf"][q].components) == 2 for q in (g, h)) and built["glyf"][g].components[1].glyphName == built["glyf"][h].components[1].glyphName:
            for w in weights:
                a, b = (parts(box, q, f"wght={w},ROND=0") for q in (g, h))
                if a and b and a[0][0] != b[0][0]:
                    if g in old:
                        slid[a[0][0], b[0][0], w].append(lean(a) - lean(b))
                    else:
                        plain[g, w] = (a[0][0], b[0][0], w), lean(a) - lean(b)
    names_ = {chr(c) + g[g.find("."):]: g for g, (c, _) in todo.items() if "." in g}
    others = {(ch, w): d - statistics.median(slid[key]) for ch, g in names_.items() for w in weights if (g, w) in plain for key, d in [plain[g, w]] if slid.get(key)}
    seen = [(round(others[ch, w] if (ch, w) in others else min((d - statistics.median(theirs.get((b, w), [0])), *([e] if e is not None else [])), key=abs)), ch, w) for ch, b, w, d, e in rows]
    alone, same = {ch for ch, b, w, *_ in rows if (b, w) not in theirs}, {ch for ch, b, *_ in rows if b not in old}      # same: 바탕도 우리가 원본의 그림으로 그린 글자(ά · Ѷ). 두 그림이 같으므로 자리도 GAP 안에서 같다
    off, shut = (sorted((v for v in v_ if abs(v[0]) > tol(v)), key=lambda v: -abs(v[0])) for v_, tol in ((seen, lambda v: GAP if v[1] in same else SEAT_TOL), (gaps, lambda _: GAP)))
    say = [f"새로 넣은 위 기호를 얹은 글자 {len({c for _, c, _ in seen})}자 × 굵기 {len(weights)}곳: 기호의 가로 자리가 원본과 {SEAT_TOL:g}단위 넘게 다른 것 {len(off)}곳(가장 큰 것 {max((abs(v[0]) for v in seen), default=0)}). 견줄 Allo의 글자가 없어 원본과 바로 견준 것 {len(alone)}자(바탕까지 우리가 그린 {len(same)}자는 {GAP}단위까지)",
           f"기호가 옆에 선 대문자 {len({v[1] for v in gaps})}자 × 굵기 {len(weights)}곳 × 시각 크기 14 · 32: 틈이 원본과 {GAP}단위 넘게 다른 것 {len(shut)}곳(가장 큰 것 {max((abs(v[0]) for v in gaps), default=0)}). 부품이 둘이 아니라 보지 않은 새 글자 {len(single)}자({''.join(sorted(single))[:80]})"]
    return say, ([f"새 위 기호의 가로 자리가 원본과 다른 곳 {len(off)}곳: {off[:12]}"] if off else [] if seen else ["새 위 기호를 얹은 글자를 하나도 견주지 못했다"]) \
        + ([f"대문자의 옆에 선 기호의 틈이 원본과 다른 곳 {len(shut)}곳: {shut[:12]}"] if shut else [] if gaps else ["기호가 옆에 선 대문자를 하나도 견주지 못했다"])


def marks_level(allo, built):
    """4-2. 기호를 얹은 글자에서 기호가 놓인 높이가 Allo의 글자에서와 같은가: 바탕의 위 끝이 소문자 · 대문자 높이인 글자, 밑줄에 앉은 글자끼리 견준다. Allo의 글자는 그 기호를 얹은 것(유니코드 분해에 그쪽의 기호가 있는 것)만 본다:
    i · j의 점은 글자의 일부라 ċ의 점보다 46단위 높다(그 점을 쓰는 ϳ · ⅰ은 i · j와 견준다). Allo에 그런 글자가 없는 기호(ṉ · ṱ · ȁ)는 새 글자끼리 가운데 값에서 본다.
    쌓은 기호는 글자에 가장 가까운 것만 본다(ǖ의 두 점은 ü와 같은 높이다)."""
    box, old, cls, cm = Boxes(built), set(allo.getGlyphOrder()), built["GDEF"].table.GlyphClassDef.classDefs, built.getBestCmap()
    name, seen, off, alone, left, spots = {}, 0, [], set(), defaultdict(set), (*SPOTS[:3], "wght=900,opsz=32")
    for c, g in sorted(cm.items(), reverse=True):
        if not X.private(c):
            name[g] = chr(c)
    for loc in spots:
        lv = {"소문자": box("x", loc)[3], "대문자": box("H", loc)[3]}
        ref, new = defaultdict(list), defaultdict(list)
        for g in built.getGlyphOrder():
            if not built["glyf"][g].isComposite() or not box(g, loc):
                continue
            ch = name.get(g) or name.get(g.split(".")[0])      # 코드가 없는 다른 모양(ȧ의 .ss01)은 바탕 글자의 뜻이다
            rp = RecordingPen()
            box.sets[loc][g].draw(rp)
            (b, t0), *rest = [(v[0], v[1]) for op, v in rp.value if op == "addComponent"]
            signs = {U.combining(q) for q in U.normalize("NFD", ch or "")}
            if t0 != (1, 0, 0, 1, 0, 0) or not rest or any(cls.get(m) != 3 for m, _ in rest) or cls.get(b) == 3 or not box(b, loc):      # 기호끼리 쌓은 그림(ǖ의 ¨¯)은 글자에 얹은 것이 아니다
                if g not in old and signs & {230, 220, 202} and cls.get(g) != 3:
                    left["표식이 아닌 부품이 있는 것"].add(ch)
                continue
            bb, done = box(b, loc), set()
            for m, t in rest:
                mb = box(m, loc)
                low = (mb[1] + mb[3]) / 2 + t[5] < bb[1] + (bb[3] - bb[1]) * 0.25
                if low in done:
                    continue
                done.add(low)
                k = "밑줄" if low and abs(bb[1]) <= 40 else next((n for n, v in lv.items() if abs(bb[3] - v) <= 40), None) if not low else None
                if k:
                    (ref if g in old else new)[m, k, bool(signs & ({220, 202} if low else {230}))].append((t[5], ch or g))
                elif g not in old:
                    left["바탕의 키가 소문자 · 대문자와 다른 것"].add(ch or g)
        for k, vs in new.items():
            hs = [v for v, _ in ref.get(k, ())]
            if not hs and len({c for _, c in vs}) > 1:
                hs = [statistics.median(v for v, _ in vs)]
                alone |= {c for _, c in vs}
            elif not hs:
                left["같은 기호를 쓴 글자가 없는 것"] |= {c for _, c in vs}
            for v, c in vs if hs else ():
                seen, d = seen + 1, max(min(hs) - v, v - max(hs), 0)
                if d > SEAT_TOL:
                    off.append((round(d), c, *k[:2], loc or "기본"))
    say = [f"기호를 얹은 새 글자 {seen:,}곳({len(spots)}자리): 기호가 Allo의 글자에서와 같은 높이가 아닌 것({SEAT_TOL:g}단위 초과) {len(off)}곳. Allo에 없는 기호라 새 글자끼리 본 것 {len(alone)}자. 보지 않은 것: " + ", ".join(f"{t} {len(v)}자 {''.join(sorted(v))}" for t, v in left.items())]
    more, wrong = marks_pairs(box, built, old)
    return say + more, ([f"기호의 높이가 Allo의 글자와 다른 곳 {len(off)}곳: {sorted(off, reverse=True)[:8]}"] if off else []) + wrong


def marks_pairs(box, built, old):
    """기호를 둘 넘게 얹은 새 글자(ǚ · Ṥ · ΐ)의 첫 위 기호를 그 기호만 얹은 글자(ü · Ś · ϊ)와 견준다: 시각 크기 14 → 32에서 글자에 다가가는 만큼이 같고, 홑 기호의 자리가 Allo의 것이면 가로 자리도 같다.
    원본은 두 기호를 한 그림으로 그려 두기도 해서(ΐ의 ¨´) 첫 기호는 아래쪽의 윤곽으로 찾는다. 다가가는 만큼은 홑 기호의 글자와 같은 단위와 같은 비율 사이면 된다. 기본 시각 크기의 높이는 보지 않는다: 원본이 대문자 위에서는 두 기호를 일부러 낮게 놓았다."""
    glyf, cm, n, off = built["glyf"], built.getBestCmap(), 0, []

    def above(g, loc):
        """(바탕의 상자, 바탕의 위에 얹은 윤곽의 상자들: 낮은 것부터, 바탕 다음 부품)."""
        box(g, loc)
        rp = RecordingPen()
        box.sets[loc][g].draw(rp)
        ps = [(v[0], v[1]) for op, v in rp.value if op == "addComponent"]
        cs = [(p, [(x + t[4], y + t[5]) for x, y in c]) for p, t in ps for c in outline(box.sets[loc], p)]
        bs = [(p, (min(x for x, _ in c), min(y for _, y in c), max(x for x, _ in c), max(y for _, y in c))) for p, c in cs]
        b = box(ps[0][0], loc)
        b = [v + ps[0][1][4 + i % 2] for i, v in enumerate(b)]
        return b, sorted((q for p, q in bs[len(outline(box.sets[loc], ps[0][0])):] if q[1] > b[1] + 0.6 * (b[3] - b[1])), key=lambda q: q[1]), [p for p, _ in ps[1:]]

    def between(g, h, loc):
        """위로 쌓은 두 기호 사이의 틈. h: 앞 기호만 얹은 글자."""
        k, bs = len(above(h, loc)[1]), above(g, loc)[1]
        return min((q[1] for q in bs[k:]), default=0) - max((q[3] for q in bs[:k]), default=0)

    spots, theirs, piles, own = [(w, o) for w in (100, 400, 900) for o in (14, 32)], {}, 0, []
    for c, g in sorted(cm.items()):                          # Allo가 제 글자(ấ · ẵ)에서 두는 틈
        d = U.normalize("NFD", chr(c))
        h = cm.get(ord(U.normalize("NFC", d[:2]))) if len(d) == 3 and len(U.normalize("NFC", d[:2])) == 1 else None
        if g in old and h in old and d[1:] not in theirs and all(U.combining(q) == 230 for q in d[1:]) and glyf[g].isComposite() and glyf[h].isComposite():
            theirs[d[1:]] = [between(g, h, f"wght={w},opsz={o}") for w, o in spots]
    usual = [statistics.median(v) for v in zip(*theirs.values())]
    for c, g in sorted(cm.items()):
        d = U.normalize("NFD", chr(c))
        up = next((q for q in d[1:] if U.combining(q) == 230), None)
        one = U.normalize("NFC", d[0] + up) if up and len(d) > 2 else ""
        h = cm.get(ord(one)) if len(one) == 1 else None
        if g in old or not h or not all(glyf[q].isComposite() and not any(hasattr(k, "transform") for k in glyf[q].components) for q in (g, h)) or glyf[g].components[0].glyphName != glyf[h].components[0].glyphName:
            continue
        n += 1
        for w in (100, 400, 900):
            at = {(q, o): above(q, f"wght={w},opsz={o}") for q in (g, h) for o in (14, 32)}
            if not all(v[1] for v in at.values()):
                continue
            near = {k: v[1][0][1] - v[0][3] for k, v in at.items()}
            want = near[g, 14] + near[h, 32] - near[h, 14], near[g, 14] * near[h, 32] / near[h, 14] if near[h, 14] > 0 else 0      # 홑 기호의 글자와 같은 만큼 · 같은 비율로
            far = max(min(want) - near[g, 32], near[g, 32] - max(want))
            if far > SEAT_TOL / 2:
                off.append((round(far), chr(c), one, "세로", w))
            k = len(at[h, 14][1])
            for o in (14, 32) if at[h, 14][2][0] in old and len(at[g, 14][1]) > k else ():
                a, b = ((min(q[0] for q in v[:k]) + max(q[2] for q in v[:k])) / 2 for v in (at[g, o][1], at[h, o][1]))
                if abs(a - b) > SEAT_TOL:
                    off.append((round(abs(a - b)), chr(c), one, "가로", f"{w}/{o}"))
        # 두 기호가 모두 Allo에 있는 것(ǚ · Ḗ): 두 기호를 Allo의 그림으로 쌓았으면 앞 기호는 홑 기호의 글자에서와 같은 높이에, 뒤 기호는 Allo가 ấ에서 두는 틈만큼 위에 있다
        if len(d) == 3 and all(U.combining(q) == 230 and cm.get(ord(q)) in old for q in d[1:]):
            names = above(g, "wght=400,opsz=14")[2]
            if len(names) != 2 or not set(names) <= old:
                own.append(chr(c))
                continue
            piles += 1
            for (w, o), want in zip(spots, usual):
                loc = f"wght={w},opsz={o}"
                a, b = ((v[1][0][1] - v[0][3]) for v in (above(g, loc), above(h, loc)))
                for far, what in ((abs(a - b), "앞 기호의 높이"), (abs(between(g, h, loc) - want), "두 기호의 틈")):
                    if far > SEAT_TOL / 2:
                        off.append((round(far), chr(c), one, what, f"{w}/{o}"))
    gone, new = [[c for c in a if c not in b] for a, b in ((OWN, own), (own, OWN))]
    return [f"기호를 둘 넘게 얹은 새 글자 {n}자의 첫 기호를 홑 기호의 글자와 견준 것({SEAT_TOL:g}단위 초과) {len(off)}곳 · Allo의 두 기호를 쌓은 글자 {piles}자의 두 기호의 틈을 Allo의 글자(ấ 등 {len(theirs)}짝)와 견주었다. 원본의 그림을 남긴 것 {len(own)}자({''.join(own)})" + (f". 남기기로 적어 두었으나 이제 나누어 쌓은 것 {''.join(gone)}: 표(OWN)에서 뺀다" if gone else "")], \
        ([f"첫 기호의 자리가 홑 기호의 글자와 다른 곳 {len(off)}곳: {sorted(off, key=lambda r: -r[0])[:8]}"] if off else []) + ([f"Allo의 두 기호로 쌓지 않고 원본의 그림을 쓴 글자 {len(new)}자: {''.join(new)}"] if new else [])


CLOSER = 24          # 시각 크기가 커질 때 아래 기호가 글자에 다가가도 되는 만큼(U+20E8이 굵기 900에서 22단위 다가간다)


def marks_ride(built, ours, allo):
    """4-5. 시각 크기가 14 → 32로 바뀔 때 새 결합 기호와 글자의 틈이 Allo의 기호들만큼만 달라지는가. 새 기호의 그림은 시각 크기를 따르지 않으므로 붙임점이 대신 높이를 옮겨야 한다:
    그러지 않으면 기호가 소문자 위에서는 제자리에 남고(p̚: 틈이 75단위 벌어진다) 대문자와 한글 위에서는 오히려 올라간다. n · H · 훈에 얹어 본다(도로 한 글자로 합쳐지지 않게 ccmp를 끈다).
    아래에 붙는 기호는 Allo의 아래 점(ẹ)이 멀어지는 만큼까지만 멀어질 수 있다: Allo의 위 기호를 내려 쓴 것(ṉ · ṱ)은 그림이 소문자 높이를 따라 내려가 100-128단위 멀어졌었다."""
    acm, cm, box, off, seen = allo.getBestCmap(), built.getBestCmap(), Boxes(built), [], 0
    side = {230: 230, 232: 230, 220: 220}                    # 오른쪽 위의 기호(U+031A)도 위의 기호와 같은 높이를 따른다
    near = {c: side[U.combining(chr(c))] for c in sorted(cm) if U.combining(chr(c)) in side and U.category(chr(c)) == "Mn" and not 0xFE20 <= c <= 0xFE2F}      # 두 글자에 걸치는 반쪽 기호는 붙이지 않는다
    bases = [b for b in "nH훈" if ord(b) in cm]
    rows, spread, blind, bare = [b + "\u034f" + chr(c) for b in bases for c in near], [], set(), []
    for w in (100, 400, 900):
        gap = {}
        for o in (14, 32):
            loc = f"wght={w},opsz={o}"
            for t, got in zip(rows, shape(ours, rows, "-kern,-ccmp", loc)):
                b, m = box(got[0][0], loc), box(got[-1][0], loc)
                if b and m and len(got) > 1:
                    gap[t, o] = m[1] + got[-1][3] - b[3] if near[ord(t[-1])] == 230 else b[1] - m[3] - got[-1][3]
                elif ord(t[-1]) != 0x34F:
                    blind.add(f"{t[0]}+{ord(t[-1]):04X}")
        for b in bases:
            for way in (230, 220):
                d = {ord(t[-1]): gap[t, 32] - gap[t, 14] for t in rows if t[0] == b and near[ord(t[-1])] == way and (t, 14) in gap and (t, 32) in gap}
                theirs = [v for c, v in d.items() if c in acm]
                if not theirs:
                    bare.append((b, way, w))
                    continue
                lo, hi, new = min(theirs) - 12, max(theirs) + 12, {c: v for c, v in d.items() if c not in acm}
                lo = min(lo, -CLOSER) if way == 220 else lo      # 아래 기호는 제자리에 있어도 된다
                seen, spread = seen + len(new), spread + list(new.values())
                off += [(round(max(lo - v, v - hi)), f"U+{c:04X}", b, w, round(v)) for c, v in new.items() if not lo <= v <= hi]
    say = [f"시각 크기 14 → 32에서 새 위 · 아래 기호와 글자의 틈이 달라진 만큼 {seen:,}곳(가운데 값 {statistics.median(spread) if spread else 0:+.0f}): Allo의 기호들의 범위를 벗어난 것 {len(off)}곳. 따로 놓이지 않아 재지 못한 짝 {len(blind)}개 {' '.join(sorted(blind)[:8])}"]
    return say, ([f"시각 크기에 따라 기호와 글자의 틈이 Allo와 다르게 바뀌는 곳 {len(off)}곳: {sorted(off, reverse=True)[:8]}"] if off else []) + ([f"견줄 Allo의 기호가 하나도 재지지 않은 바탕: {bare}"] if bare else [])


# ── 5. 친 글 ──
def typed(allo, allo_file, kr, kr_file, built, ours, layout, drawn, many=12000):
    """늘 켜진 규칙이 친 글을 바꾼 결과. 부호의 높이는 Pretendard의 ss05와 같고(대문자 · 숫자 옆에서 Allo의 calt가 올린 '.case'는 Allo의 뜻이라 세기만 한다),
    화살표는 Allo가 다루는 차례면 Allo와, 아니면 Pretendard와 같고, 글자에 붙여 쓰면 Allo처럼 그대로다. 숫자 사이의 x와 한글 사이의 전각 빈칸은 Pretendard와 같다(16진수만 다르다). drawn: 처음부터 한글 높이로 그린 글자(CJK 괄호)."""
    say, bad, ocm, kcm = [], [], built.getBestCmap(), kr.getBestCmap()
    root = origin(allo, built)
    bare = lambda g: root(g).replace(".case", "")
    like = lambda g: {bare(x) for x in layout.ours.get(g, []) + layout.also.get(g, [])}
    up = lambda g: g.endswith((".case", RAISED))
    marks = "".join(chr(c) for c, g in sorted(kcm.items()) if c in ocm and chr(c) not in drawn and any(g in m for m in layout.P["ss05"]))
    pool, rnd = "aagжαéﬁAAЖÉ1023가힣ㅋ    \u00a0\u3000.,!/&%“”'", random.Random(1)
    lines = ["".join(rnd.choice(marks if rnd.random() < 0.45 else pool) for _ in range(rnd.randint(2, 9))) for _ in range(many)]
    for script in ("", "hang"):                                       # 한글 배열기는 calt를 끈다: rclt로도 같은 결과가 나와야 한다
        off, seen, theirs = Counter(), 0, 0
        for l, p, q in zip(lines, shape(kr_file, lines, "ss05", "", script), shape(ours, lines, "", "", script)):
            if len(p) == len(q) == len(l):
                for i, (c, (a, *_), (b, *_)) in enumerate(zip(l, p, q)):
                    if c == "…" and ("…" in l[max(0, i - 1):i] + l[i + 1:i + 2] or l[i + 1:i + 2] == "."):
                        continue                                      # 잇달아 쓴 것은 높이가 갈리지 않게, 라틴 글자 뒤의 '….'는 제자리에 둔다(원본과 일부러 다르다: build_allo.DOTS)
                    if c in marks:
                        seen, theirs = seen + 1, theirs + (b.endswith(".case") and not up(a))
                        off[c] += up(a) != up(b) and not b.endswith(".case")
        off = +off
        bad += [f"부호의 높이가 Pretendard의 ss05와 다른 곳 {sum(off.values())}개({script or '라틴'} 배열기): {off.most_common(8)}"] if off else []
        say.append(f"부호 {len(marks)}가지의 높이({'한글' if script else '라틴'} 배열기, 무작위 글 {many:,}줄 · {seen:,}곳): Pretendard의 ss05와 같음 {not off}: Allo의 calt만 올린 곳 {theirs}")
    # 화살표
    back = {g: chr(c) for c, g in sorted(kcm.items(), reverse=True)}
    pairs = {"".join(back[x] for x in (g, *l.Component)): l.LigGlyph for i in L.lookups_of(kr, "calt") for st in L._subtables(kr["GSUB"].table.LookupList.Lookup[i])
             for g, ls in getattr(st, "ligatures", {}).items() for l in ls if {g, *l.Component, l.LigGlyph} <= set(back)}
    pairs = {s: like(g) for s, g in pairs.items() if not any(U.category(c) in ("Sm", "So") and "ARROW" in U.name(c) for c in s)}      # 화살표에 부호를 더 붙인 글(←>)은 원본이 두 번에 나누어 바꾸는 중간이다
    here = {g: chr(c) for c, g in sorted(allo.getBestCmap().items(), reverse=True)}
    pairs.update({"".join(here[x] for x in seq): {g} for seq, g in L._joined(allo, "clig").items()})
    off = []
    for a, b, joins in (("a ", " b", True), ("가 ", " 나", True), ("가", "나", True), ("", "", True), ("a", "b", False), ("1", "2", False), ("Ж", "я", False)):
        seqs = sorted(pairs)
        for s, row in zip(seqs, shape(ours, [a + s + b for s in seqs])):
            mid = [bare(g) for g, *_ in row[len(a):len(row) - len(b)]]
            if (len(mid) == 1 and mid[0] in pairs[s]) != joins or not joins and mid != [ocm[ord(c)] for c in s]:
                off.append(f"{a}{s}{b} → {' '.join(mid)}")
    bad += [f"화살표로 바뀌지 않았거나 잘못 바뀐 글 {len(off)}개: {off[:6]}"] if off else []
    say.append(f"화살표 {len(pairs)}가지 × 자리 7가지: 띄어 쓰거나 한글에 붙여 쓰면 바뀌고, 라틴 문자 · 숫자에 붙여 쓰면 그대로임 {not off}")
    # 숫자 사이의 x, 한글 사이의 전각 빈칸
    same = [f"{m}{u}x{v}{n}" for m, n in itertools.product("0123456789", repeat=2) for u, v in (("", ""), (" ", " "), ("", " "), ("  ", "  ")) if m != "0"] + ["10x20", "1.0x2", "1,0x2", "2x3x4", "axb", "3xb", "a x 3", "x3", "3x"]
    same += ["가\u3000나", "가\u3000\u3000나", "가\u3000 나", "가 \u3000나", "가\u3000a", "a\u3000가", "a\u3000b", "ㄱ\u3000가"]
    off = [f"{t!r}: {[g for g, *_ in q]}" for t, p, q in zip(same, shape(kr_file, same), shape(ours, same)) if len(p) != len(q) or any(b not in {*layout.ours.get(a, []), *layout.also.get(a, [])} for (a, *_), (b, *_) in zip(p, q) if a in ("x", "multiply.case", "uni3000", "uni3164"))]
    hexes = ["0x10", "0x0", "a 0x9F", "0x1F"]
    off += [f"{t!r}: 16진수의 x를 바꾸었다" for t, q in zip(hexes, shape(ours, hexes)) if ocm[0x78] not in [g for g, *_ in q]]
    bad += [f"숫자 사이의 x · 한글 사이의 전각 빈칸이 다른 글 {len(off)}개: {off[:6]}"] if off else []
    say.append(f"숫자 사이의 x · 한글 사이의 전각 빈칸 {len(same)}가지: Pretendard와 같음 {not off}, 16진수의 x는 그대로")
    return say, bad


PAIRED = {True: ("‘가’", "'가'", "\"가\"", "“A”", "‘90’", "가’는", "“10”", "f’’"), False: ("5'10\"", "5’10”", "37°33'36\"N", "37°33'36.5\"N", "10'30\"", "don’t", "5'10''")}      # 따옴표가 모두 올라가는 글 · 모두 제자리인 글


def _own_kern(allo, allo_file, rows, feats, loc, root):
    """rows: [(기대한 글리프 줄, 나온 줄) …]. 어긋난 곳이 모두 Allo의 두 글자 사이의 폭이고 Allo에서도 똑같이 어긋나는 줄의 번호. Allo는 굵은 ',j'만 넓히고 둥근 점의 짝은 그대로 둔다."""
    name = {g: chr(c) for c, g in sorted(allo.getBestCmap().items(), reverse=True)}
    back = {h: g for g, h in X.round_map(allo).items()}
    want, bad = {}, set()
    for i, (p, q) in enumerate(rows):
        if len(p) != len(q):
            bad.add(i)
            continue
        for k, (a, b) in enumerate(zip(p, q)):
            if a == b:
                continue
            two = [name.get(back.get(g, g)) for g in (root(r[0]) for r in p[k:k + 2])]
            if a[0] != b[0] or a[2:] != b[2:] or len(two) < 2 or None in two:
                bad.add(i)
            else:
                want.setdefault("".join(two), set()).add((i, b[1] - a[1]))
    if want:
        x, y = (shape(allo_file, list(want), f, loc) for f in (feats, L.ROUND_TAG + ("," + feats if feats else "")))
        for (t, vs), a, b in zip(want.items(), x, y):
            bad |= {i for i, d in vs if b[0][1] - a[0][1] != d}
    return set(range(len(rows))) - bad


def lowered(allo, allo_file, built, ours, many=6000):
    """5-4. 올린 부호를 되돌리는 기능(L.LOW). 켜면 늘 켜진 규칙이 올린 부호만 올리기 전의 글리프가 되고 나머지 글리프와 폭 · 자리는 그대로인가. Allo의 글자만 적은 글은 Allo의 글과 똑같은가(올린 부호를 되돌려 보지 않고 견준다).
    높이를 따로 고른 것(cv12의 말줄임표 · cv15의 쌍점)은 함께 켜도 남는가. 올린 부호가 하나도 없는 글만 보고 통과하지 않게, 켜기 전에 올라가 있던 곳도 센다."""
    say, bad, back, part, cm = [], [], L.raised(built), parted(allo, built), built.getBestCmap()
    signs, rnd = "".join(chr(c) for c, g in sorted(cm.items()) if g in set(back.values()) and not X.private(c)), random.Random(20)
    pool = list("agnжЖAHЁ0123가힣글漢の ,.!?") * 2 + list(signs)
    lines = ["".join(rnd.choice(pool) for _ in range(rnd.randint(2, 10))) for _ in range(many)] + [f"가{c}나{c} {c}a{c} H{c}1" for c in signs] + ["(주)글꼴 “한글: Latin” 3시~5시 -> 끝… (hello) \"abc\" don’t 5'10\""]
    mac = "coretext" in subprocess.run([HB, "--list-shapers"], capture_output=True, text=True).stdout.split()      # 사파리가 쓰는 배열기
    for script, more, by in (("", "", ""), ("hang", "", ""), ("", "-calt,-clig,-liga", ""), ("", L.ROUND_TAG, ""), ("", "tnum,ss01,ss02", ""), *([("", "", "coretext")] if mac else [])):
        a, b = (shape(ours, lines, ",".join(v for v in (f, more) if v), "", script, by=by) for f in ("", L.LOW))
        dots = X.round_map(built) if more == L.ROUND_TAG else {}
        down = {**back, **{dots[h]: dots.get(g, g) for h, g in back.items() if h in dots}}
        off = [(l, p, q) for l, p, q in zip(lines, a, b) if [(down.get(g, g), *r) for g, *r in p] != [(g, *r) for g, *r in q]]
        high, left = sum(g in down for p in a for g, *_ in p), sum(g in down for q in b for g, *_ in q)
        name = " · ".join(v for v in ("한글 배열기" if script else "", more, "맥의 배열기" if by else "") if v) or "기본"
        bad += [f"{L.LOW}을 켜면 올린 부호 말고도 달라지는 글 {len(off):,}개({name}): {[(l, [(x, y) for x, y in zip(p, q) if x != y][:3]) for l, p, q in off[:3]]}"] if off else []
        bad += [f"{L.LOW}을 켜도 올라가 있는 부호 {left}곳({name})"] if left else []
        bad += [f"{L.LOW}을 켜기 전에 올라간 부호가 없다({name}): 견줄 것이 없다"] if not high else []
        say.append(f"올린 부호를 되돌리는 기능({L.LOW}, {name}): 글 {len(lines):,}줄에서 올라가 있던 {high:,}곳이 모두 제자리로 돌아오고 나머지는 그대로임 {not off and not left}")
    acm = allo.getBestCmap()
    own = [l for l in allo_lines(allo) if all(ord(c) in acm and not U.combining(c) for c in U.normalize("NFC", l))]      # 결합 기호는 일부러 다르게 둔 것(점 없는 ị)이 있어 same_shaping이 따로 본다
    for loc in SPOTS:
        off, high = [], 0
        for l, p, q, r in zip(own, shape(allo_file, own, "", loc), shape(ours, own, L.LOW, loc), shape(ours, own, "", loc)):
            high += sum(g in back for g, *_ in r)
            q = [(part.get(g, g), *v) for g, *v in q]
            if p != q:
                off.append((l, [(x, y) for x, y in zip(p, q) if x != y][:3]))
        bad += [f"{L.LOW}을 켜도 Allo와 다른 글 {len(off):,}개({loc or '기본'}): {off[:4]}"] if off or not high else []
        say.append(f"Allo의 글자만 적은 글 {len(own):,}줄({loc or '기본'})에 {L.LOW}을 켜면 Allo와 글리프 · 폭 · 자리가 같음 {not off}: 켜기 전에 올라가 있던 곳 {high:,}")
    text = ["가…나 end… 3시: 끝"]
    plain, chosen_ = ({f: [g for g, *_ in shape(ours, text, f)[0] if g.split(".")[0] in ("ellipsis", "colon")] for f in fs} for fs in (("", L.LOW), (L.LOW + ",cv12", L.LOW + ",cv15")))
    want = {L.LOW + ",cv12": ["ellipsis.hang", "ellipsis.hang", "colon"], L.LOW + ",cv15": ["ellipsis", "ellipsis", "colon.case"]}
    bad += [f"높이를 따로 고른 부호가 {L.LOW}과 함께 켜면 사라진다: {chosen_}(바란 것 {want})"] if chosen_ != want else []
    bad += [f"말줄임표 · 쌍점이 기본에서 올라가고 {L.LOW}에서 내려오지 않는다: {plain}"] if plain != {"": ["ellipsis.hang", "ellipsis", "colon.hang"], L.LOW: ["ellipsis", "ellipsis", "colon"]} else []
    say.append(f"가운데 말줄임표(cv12) · 가운데 쌍점(cv15)은 {L.LOW}과 함께 켜도 남음 {chosen_ == want}")
    return say, bad


def round_dots(allo, allo_file, built, ours, kr, many=4000):
    """5-3. 둥근 점(ss05): 켜면 글리프마다 짝으로 바뀌고 다른 것은 그대로인가. 짝은 폭이 늘 같고 둥근 정도 50 · 100에서 모양도 같은가. 네모 점이 있는데 짝이 없는 글자는 없는가."""
    say, bad, twin, old, cm, theirs_, root = [], [], X.round_map(built), set(allo.getGlyphOrder()), built.getBestCmap(), 0, origin(allo, built)
    letters = [chr(c) for c in cm if U.category(chr(c))[0] not in "CZ" and not (0x3400 <= c <= 0x9FFF or 0xAC00 <= c <= 0xD7A3 or 0xF900 <= c <= 0xFAFF)]
    pool, rnd = letters + list("가힣漢 ..,:;!?…‘’“”iijÄÖü·•") * 40, random.Random(2)
    lines = ["".join(rnd.choice(pool) for _ in range(rnd.randint(2, 9))) for _ in range(many)] + [f"가{c}나{c} {c}a{c}" for c in letters]
    for loc, f in (("", ""), ("ROND=0,opsz=32", ""), ("wght=900", ",case,cv11,cv08"), ("", ",ss01,cv12,cv15,sups"), ("", ",tnum,frac,dlig")):
        a, b = shape(ours, lines, f.strip(","), loc), shape(ours, lines, L.ROUND_TAG + f, loc)
        off = [(l, [(twin.get(g, g), *r) for g, *r in p], q) for l, p, q in zip(lines, a, b)]
        off = [r for r in off if r[1] != r[2]]
        mine = _own_kern(allo, allo_file, [r[1:] for r in off], f.strip(","), loc, root)
        off, theirs_ = [l for i, (l, *_) in enumerate(off) if i not in mine], theirs_ + len(mine)
        bad += [f"둥근 점(ss05)을 켜면 점 말고도 달라지는 글 {len(off)}개({loc or '기본'}, 기능 '{f.strip(',')}'): {off[:6]}"] if off else []
    say.append(f"둥근 점(ss05)을 켠 글 {len(lines):,}개 × {5}가지: 짝이 있는 글리프만 짝으로 바뀌고 자리와 폭은 그대로임 {not bad}(Allo의 커닝이 두 점 모양에 다르게 걸리는 줄 {theirs_}개는 빼고): 짝 {len(twin)}개(Allo의 것 {sum(h in old for h in twin.values())}개)")
    def bounds(gs, g):
        bp = BoundsPen(gs)
        gs[g].draw(bp)
        return (gs[g].width, *(bp.bounds or (0, 0, 0, 0)))

    g0, g1 = (built.getGlyphSet(location={"ROND": r}, normalized=False) for r in (0, 100))
    differ, off = {h for g, h in twin.items() if outline(g0, g) != outline(g0, h)}, []      # 상자로는 모른다: 영 속의 점(zero.dot)
    for loc in itertools.product((100, 400, 900), (9, 32), (0, 50, 100)):
        gs = built.getGlyphSet(location=dict(zip(("wght", "opsz", "ROND"), loc)), normalized=False)
        for g, h in twin.items():
            p, q = bounds(gs, g), bounds(gs, h)
            d = max(abs(u - v) for u, v in zip(p, q))
            if abs(p[0] - q[0]) > 0.01 or loc[2] and d > 0.5:      # Allo의 따옴표 · 쉼표(그것을 옮긴 것도)는 둥근 정도 50에서도 0.3단위까지 다르다
                off.append((h, loc, round(d, 1)))
    same = [h for h in twin.values() if h not in differ]
    bad += [f"둥근 점의 짝이 폭이나 (둥근 정도 50부터) 모양이 다른 곳 {len(off)}개: {off[:6]}"] if off else []
    bad += [f"둥근 정도 0에서도 본디 글리프와 똑같은 짝 {len(same)}개: {same[:8]}"] if same else []
    # 둥근 정도 0에서 네모이고 100에서 원인 윤곽(Allo의 점)이 있는데 짝이 없는 글자. 부품으로 짠 것은 부품으로 안다
    glyf, flat, drawn = built["glyf"], [], {cm[c] for c in cm if 0x3400 <= c <= 0x9FFF or 0xAC00 <= c <= 0xD7A3 or 0xF900 <= c <= 0xFAFF}

    def fill(P):
        """(윤곽의 넓이 ÷ 상자의 넓이, 상자의 가로 ÷ 세로)."""
        x0, y0, x1, y1 = X.Gauge.box([P])
        return (abs(X._turning(P)) / ((x1 - x0) * (y1 - y0)), (x1 - x0) / (y1 - y0)) if x1 > x0 and y1 > y0 else (0, 0)

    for g in built.getGlyphOrder():
        if g in twin or g in differ or g in drawn or g in same:
            continue
        if glyf[g].isComposite():
            flat += [g] if any(c.glyphName in twin for c in glyf[g].components) else []
        elif glyf[g].numberOfContours > 0 and any(a > 0.97 and 0.76 < b < 0.81 and 0.6 < r < 1.6 for c0, c1 in zip(outline(g0, g), outline(g1, g)) for (a, _), (b, r) in [(fill(c0), fill(c1))]):
            flat.append(g)
    theirs = [g for g in flat if g in old]
    say.append(f"둥근 점의 짝 {len(twin)}개 × 18곳: 폭이 같고 둥근 정도 50부터 모양도 같음 {not off}. 네모 점이 있는데 짝이 없는 글리프 {len(flat)}개(Allo의 것 {len(theirs)}개): {' '.join(flat[:40])}")
    bad += [f"네모 점이 있는데 둥근 짝이 없는 새 글리프 {len(flat) - len(theirs)}개: {[g for g in flat if g not in old][:12]}"] if len(flat) > len(theirs) else []
    return say, bad


def unseen(built, ours):
    """5-2. 보이지 않는 글자가 폭과 그림을 바꾸지 않는가. 붙임표 셋과 피트 · 인치의 두 부호는 같은 높이인가."""
    cm, box, bad = built.getBestCmap(), Boxes(built), []
    hidden = [c for c in (0xAD, 0x34F, 0x61C, 0x180B, 0x180C, 0x180D, 0x180E, *range(0x200B, 0x2010), *range(0x202A, 0x202F), *range(0x2060, 0x2065), *range(0x2066, 0x2070), *range(0xFE00, 0xFE10), 0xFEFF) if c in cm]
    beds, off = [("가", "나"), ("漢", "字"), ("ひ", "ら"), ("A", "B"), ("a", "b"), ("1", "2"), ("Ж", "Я")], []

    def ink(row):
        out, x = [], 0
        for g, adv, dx, dy in row:
            if box(g, ""):
                out.append((g, x + dx, dy))
            x += adv
        return out, x

    for script in ("", "hang"):
        plain = [ink(r) for r in shape(ours, [a + b for a, b in beds], "", "", script)]
        for c in hidden:
            for (a, b), p, r in zip(beds, plain, shape(ours, [a + chr(c) + b for a, b in beds], "", "", script)):
                q = ink(r)
                if [g for g, *_ in q[0]] != [g for g, *_ in p[0]] or c not in range(0x200B, 0x200E) and q[1] != p[1]:      # 폭 없는 빈칸 · 이음표는 커닝을 끊는다
                    off.append(f"{a}U+{c:04X}{b}")
    bad += [f"보이지 않는 글자가 보이거나 자리를 차지하는 글 {len(off)}개: {off[:6]}"] if off else []
    say = [f"보이지 않는 글자 {len(hidden)}가지 × 글자 {len(beds)}쌍: 그림도 폭도 그대로임 {not off}"]
    off, rows = [], [f"{a}{h}{b}" for a, b in (("가", "나"), ("a", "b"), ("A", "B"), ("1", "2"), ("K", "팝"), ("가", "a")) for h in "-\u2010\u2011" if ord(h) in cm]
    mid = lambda g, dy: round((box(g, "")[1] + box(g, "")[3]) / 2 + dy)
    got = [mid(r[1][0], r[1][3]) for r in shape(ours, rows)]
    n = len([h for h in "-\u2010\u2011" if ord(h) in cm])
    off += [rows[i] for i in range(0, len(rows), n) if len(set(got[i:i + n])) > 1]
    for up, ts in PAIRED.items():
        for t, r in zip(ts, shape(ours, ts)):
            if {g.endswith(RAISED) for g, *_ in r if g.startswith("quote")} != {up}:
                off.append(t)
    bad += [f"붙임표 · 따옴표의 높이가 갈리는 글 {len(off)}개: {off[:8]}"] if off else []
    say.append(f"붙임표 {n}가지 × 자리 {len(rows) // n}곳 · 따옴표를 쓴 글 {sum(map(len, PAIRED.values()))}개: 높이가 갈리지 않음 {not off}")
    return say, bad


LEVEL = ("Pd", "Ps", "Pe", "Pi", "Pf", "Sm")      # 원본이 같은 높이에 그렸으면 함께 올라가야 하는 부호의 갈래: 줄표 · 괄호 · 따옴표 · 수학 기호
QUOTES = "“”‘’\"'‛‟"
SPLIT = "\u02bc\u02ee\u2010"      # Allo가 부호와 한 글리프로 둔 글자 가운데 글리프를 나눈 것(build_allo.part_codes): 글자인 ʼ · ˮ와, 줄을 나누며 넣는 붙임표


def signs(allo, kr, built, ours):
    """5-7. 한글 높이로 옮긴 부호('.hang').
    - 높이: 한글은 시각 크기를 따르지 않으므로 옮긴 부호의 가운데(따옴표는 “ ”의 위 끝)도 시각 크기가 달라져도 그대로다.
    - 갈래: 원본이 같은 높이에 그린 같은 갈래의 부호는 함께 올라간다(— · ―, < · ≪).
    - 옆 글자: 결합 기호를 붙여도 부호가 올라가고 내려가는 자리는 같다(я: · я́:). 부호와 그림이 같은 글자(ʼ · ˮ)는 어디서도 바뀌지 않는다. 홀로 배열되는 줄 끝의 붙임표(U+2010)는 제자리에 있다.
    - 기능: 여닫는 짝의 한쪽만 바꾸는 기능이 없다(Allo가 그런 것은 뺀다).
    - 이름: 규칙이 내는 새 글리프 가운데 글자표에 없는 것은 이름에서 글자가 읽힌다. 맥에서 만든 PDF는 그 이름으로 글자를 되찾는다."""
    say, bad, cm, kcm, up, box, codes = [], [], built.getBestCmap(), kr.getBestCmap(), L.raised(built), Boxes(built), defaultdict(list)
    for c, g in sorted(cm.items()):
        codes[g].append(c)
    hang, raised = {g: h for h, g in up.items()}, lambda g: g.endswith((".case", RAISED))
    quotes = [cm[ord(c)] for c in QUOTES if cm.get(ord(c)) in hang]
    off, most = {}, 0
    for w in (100, 250, 400, 650, 900):
        at = {o: f"wght={w},opsz={o}" for o in (14, 9, 11, 20, 26, 32)}
        mid = {o: {h: sum(box(h, p)[1::2]) / 2 for h, g in up.items() if g not in quotes} for o, p in at.items()}
        for o, p in at.items():
            lift = {g: box(hang[g], p)[1] - box(g, p)[1] for g in quotes}
            mid[o]["“”의 위 끝"] = sum(box(hang[cm[ord(c)]], p)[3] for c in "“”") / 2
            mid[o].update({f"{g}: 따옴표마다 다른 올림": v - lift[quotes[0]] for g, v in lift.items()})
        for h, v in mid[14].items():
            d = max(abs(m[h] - v) for m in mid.values())
            most = max(most, d)
            if d > (2 if w in (100, 400, 900) else 4):
                off[h] = max(off.get(h, 0), round(d))
    bad += [f"시각 크기를 따라 높이가 달라지는 옮긴 부호 {len(off)}개(단위): {sorted(off.items(), key=lambda v: -v[1])[:8]}"] if off else []
    say.append(f"한글 높이로 옮긴 부호 {len(up)}개 × 굵기 5 × 시각 크기 6: 높이가 그대로임 {not off}(가장 큰 차 {most:.1f}단위)")
    kbox = Boxes(kr)
    rows = [c for c in cm if c in kcm and U.category(chr(c)) in LEVEL and not X.wide(c) and not X.private(c)]
    drawn = {c: [v for w in (100, 400, 900) for v in (kbox(kcm[c], f"wght={w}") or (0,) * 4)[1::2]] for c in rows}
    high = {c: raised(r[1][0]) for c, r in zip(rows, shape(ours, [f"가{chr(c)}가" for c in rows]))}
    off = [f"{chr(a)}↑ {chr(b)}" for a in rows for b in rows if high[a] and not high[b] and U.category(chr(a)) == U.category(chr(b)) and max(abs(x - y) for x, y in zip(drawn[a], drawn[b])) <= 2]
    bad += [f"원본에서는 높이가 같은데 한쪽만 올라가는 부호 {len(off)}쌍: {off[:12]}"] if off else []
    say.append(f"같은 갈래의 부호 {len(rows)}개: 원본에서 높이가 같은 것은 함께 올라감 {not off}")
    marks, off = [chr(codes[g][0]) for g in up.values() if codes.get(g)], []
    rows = [(a + s, a + "\u0301" + s, -1) for a in "яxọHЯʰ1가" for s in marks] + [(s + a, s + a + "\u0301", 0) for a in "яxọHЯʰ1가" for s in marks]
    for (t, _, i), p, q in zip(rows, shape(ours, [r[0] for r in rows]), shape(ours, [r[1] for r in rows])):
        off += [t] if raised(p[i][0]) != raised(q[i][0]) else []
    rows = [(a + s + a, a + "\u0301" + s + a) for a in "яxọHЯ1가" for s in marks]
    off += [t for (t, _), p, q in zip(rows, shape(ours, [r[0] for r in rows]), shape(ours, [r[1] for r in rows])) if p[-2][0] != q[-2][0]]      # 대문자 사이의 '-'는 Allo의 규칙이 '.case'로 바꾼다
    rows = [("(Конституция РФ)", "(Конститу\u0301ция РФ)"), ("(организация РФ)", "(организа\u0301ция РФ)"), ("(ХБ attn)", "(Х\u0301Б attn)"), ("[Q12 ffff]", "[Q\u030212 ffff]"), ("{яQ1}", "{я\u0301Q\u03021}"), ("ДС:(В)", "ДС\u0301:(В\u0301)")]
    off += [t for (t, _), *pq in zip(rows, shape(ours, [r[0] for r in rows]), shape(ours, [r[1] for r in rows])) for p, q in [[[g for g, w, *_ in v if w] for v in pq]] if p != q]
    bad += [f"결합 기호를 붙이면 부호의 높이가 달라지는 글 {len(off)}개: {off[:12]}"] if off else []
    say.append(f"부호 {len(marks)}개 × 옆 글자 8 × 앞 · 뒤 · 양옆: 글자에 결합 기호를 붙여도 높이가 그대로임 {not off}")
    acm = allo.getBestCmap()
    split = {chr(c) for c, g in acm.items() if cm.get(c, g) != g and U.category(chr(c)) != "Cf"}
    bad += [f"Allo의 글자가 다른 글리프로 이어졌다(나누기로 한 것은 {SPLIT}): {sorted(split ^ set(SPLIT))}"] if split != set(SPLIT) else []
    drawn = lambda g, w: (lambda p: [box.sets[w][g].draw(p), p.value][1])(DecomposingRecordingPen(box.sets[w]))      # noqa: B023
    off = [f"{c} {w}" for c in split for w in ("wght=100", "wght=400", "wght=900") if (box(cm[ord(c)], w), drawn(cm[ord(c)], w)) != (box(acm[ord(c)], w), drawn(acm[ord(c)], w))]
    bad += [f"글리프를 나눈 글자의 그림이 Allo의 것과 다르다: {off}"] if off else []
    off = [t.format(chr(c)) for c in (0x2BC, 0x2EE) for t in ("{}", "{}á", "가{}가", "H{}H", "1{}1", "я{}x", "가 {}", "{}가") if cm[c] not in [g for g, *_ in shape(ours, [t.format(chr(c))])[0]]]
    bad += [f"글자인데 문장 부호처럼 바뀌는 ʼ · ˮ: {off}"] if off else []
    lone = shape(ours, ["\u2010"])[0][0]
    bad += [f"홀로 배열한 붙임표(U+2010)가 올라간다: {lone}"] if raised(lone[0]) or lone[3] else []
    say.append(f"부호와 그림이 같은 글자 ʼ · ˮ는 어디서도 바뀌지 않음 {not off}, 줄 끝에 홀로 놓인 붙임표는 제자리 {not raised(lone[0])}")
    named, theirs, off = {U.name(chr(c), ""): c for c in cm if U.category(chr(c)) in ("Ps", "Pe", "Pi", "Pf")}, L.singles(allo), []
    half = lambda maps, a, b: len({cm[c] in m for m in [set().union(*maps)] for c in (a, b)}) > 1      # noqa: B023
    for tag, maps in L.singles(built).items():
        off += [f"{tag} {chr(c)}{chr(o)}" for n, c in named.items() for o in [named.get(n.replace("LEFT", "RIGHT"))] if "LEFT" in n and o and cm[c] != cm[o] and half(maps, c, o) and not (tag in theirs and half(theirs[tag], c, o))]
    bad += [f"여닫는 짝의 한쪽만 바꾸는 기능 {len(off)}곳: {off[:8]}"] if off else []
    old, made = set(allo.getGlyphOrder()), {}
    for st in (st for lk in built["GSUB"].table.LookupList.Lookup for st in L._subtables(lk)):
        for m in (getattr(st, "mapping", {}), getattr(st, "alternates", {})):
            for g, hs in m.items():
                for h in (hs if isinstance(hs, list) else [hs]):
                    made.setdefault(h, set()).add(g if len(hs) == 1 or isinstance(hs, str) else "")
        for ls in getattr(st, "ligatures", {}).values():
            for l in ls:
                made.setdefault(l.LigGlyph, set()).add("")
    blind = [h for h, gs in sorted(made.items()) if h not in codes and h not in old and (not agl.toUnicode(h) or any(agl.toUnicode(h) not in map(chr, real) for g in gs for real in [[c for c in codes.get(g, ()) if not X.private(c)]] if real))]
    bad += [f"이름에서 글자가 읽히지 않는 새 글리프 {len(blind)}개: {blind[:12]}"] if blind else []
    say.append(f"기능 {len(L.singles(built))}가지: 여닫는 짝을 함께 바꿈 {not off}. 규칙이 내는 새 글리프 {sum(1 for h in made if h not in codes and h not in old):,}개의 이름에서 글자가 읽힘 {not blind}")
    return say, bad


def marks_held(allo, allo_file, built, ours):
    """4-7. 붙임점이 없던 자리의 기호. 이음 글자(tt · ff) 뒤에서는 따로 쓴 끝 글자에서와 같은 자리에, 위로 올려 쓴 작은 글자(ⁿ) 밑에서는 Allo의 작은 글자(ᵃ)에서만큼 글자 가까이에 온다.
    Allo의 기호 둘을 쌓으면 어느 짝이든 겹치지 않는다(Allo는 ◌̊ · ◌̉ 위와 아래 기호끼리는 쌓을 자리를 두지 않았다). 글자의 끝이나 두 글자에 걸쳐 그린 기호(o̢ · t͡s · く゚)는 맥의 배열기에서도 같은 자리다."""
    say, bad, cm, acm, box = [], [], built.getBestCmap(), allo.getBestCmap(), Boxes(built)
    side = {k: [c for c in sorted(cm) if U.combining(chr(c)) == k and not L.half(c)] for k in (230, 220)}
    rows, off = [s + chr(m) for s in ("tt", "tf", "ft", "ff", "ttt", "tft", "ttf", "fff") for ms in side.values() for m in ms], {}
    for loc in SPOTS[:3]:
        for t, p, q in zip(rows, shape(ours, rows, "", loc), shape(ours, rows, "-liga,-clig", loc)):
            if len(p) > len(U.normalize("NFD", t[-1])) + 1 or max(abs(p[-1][k] - q[-1][k]) for k in (2, 3)) > 2:
                off.setdefault(t, (loc, p[-1], q[-1]))
    bad += [f"이음 글자 뒤에서 기호의 자리가 따로 쓴 글자와 다른 글 {len(off):,}개: {list(off.items())[:5]}"] if off else []
    say.append(f"이음 글자 8가지 × 기호 {sum(map(len, side.values()))}가지 × 자리 3곳: 끝 글자에 붙음 {not off}")
    small, off, HIGH = [c for c in sorted(cm) if U.category(chr(c)) in ("Lm", "No") and (X.small_of(c) or [""])[0] == "sups" and not X.wide(c)], [], 0x1D43
    close, lost = [], 0
    for loc in SPOTS:
        for m in side[220]:
            got = {}
            for c, r in zip([HIGH, *small], shape(ours, [chr(c) + chr(m) for c in [HIGH, *small]], "", loc)):
                if len(r) == 2:
                    got[c] = box(r[0][0], loc)[1] - box(r[1][0], loc)[3] - r[1][3]
                else:
                    lost += 1
            off += [f"{chr(c)}{chr(m)} {d:.0f}(ᵃ {got[HIGH]:.0f}) {loc}" for c, d in got.items() if d > got[HIGH] + 12]
            close += [f"{chr(c)}{chr(m)} {d:.0f}(ᵃ {got[HIGH]:.0f}) {loc}" for c, d in got.items() if d < min(0, got[HIGH]) - 2]
    bad += [f"위로 올려 쓴 작은 글자에서 멀리 떨어진 아래 기호 {len(off):,}개: {off[:8]}"] if off else []
    bad += [f"위로 올려 쓴 작은 글자에 겹치는 아래 기호 {len(close):,}개: {close[:8]}"] if close else []
    say.append(f"위로 올려 쓴 작은 글자 {len(small)}자 × 아래 기호 {len(side[220])}가지 × 자리 {len(SPOTS)}곳: 글자 가까이에 옴 {not off}, 겹치지 않음 {not close}, 재지 못한 것 {lost}개")
    off, pairs_, lost, theirs = [], [(a, b, k) for k, ms in side.items() for a in ms for b in ms if a in acm and b in acm], 0, 0
    apart_ = lambda r: (r[2][2] - r[1][2], r[2][3] - r[1][3]) if len(r) == 3 else None      # 앞 기호에서 뒤 기호까지
    stacks = {(p, q) for lk in allo["GPOS"].table.LookupList.Lookup for st in L._subtables(lk) if hasattr(st, "Mark2Coverage") for p, r in zip(st.Mark2Coverage.glyphs, st.Mark2Array.Mark2Record)
              for q, m in zip(st.Mark1Coverage.glyphs, st.Mark1Array.MarkRecord) if r.Mark2Anchor[m.Class]}      # Allo가 쌓는 자리를 둔 (앞 기호, 뒤 기호)
    for loc in SPOTS:
        low = []
        for (a, b, k), r in zip(pairs_, shape(ours, [f"ŋ{chr(a)}{chr(b)}" for a, b, _ in pairs_], "", loc)):      # ŋ은 어느 기호와도 한 글자로 합쳐지지 않는다(x + ◌̈은 ẍ가 된다)
            if len(r) != 3:
                lost += 1
                continue
            p, q = ([v + g[3] for v in box(g[0], loc)[1::2]] for g in r[1:])
            d = q[0] - p[1] if k == 230 else p[0] - q[1]
            low += [(a, b, d)] if d < 0 else []
        texts = [f"q{chr(a)}{chr(b)}" for a, b, _ in low]      # q도 합쳐지지 않고, Allo가 기호의 자리를 둔 글자다
        for (a, b, d), x, y in zip(low, *([apart_(r) for r in shape(f, texts, "", loc)] for f in (allo_file, ours))) if low else ():
            if (acm[a], acm[b]) in stacks and x and y and max(abs(u - v) for u, v in zip(x, y)) <= 1:      # Allo가 스스로 그렇게 쌓는 짝. 자리를 두지 않은 짝은 Allo에서도 겹치므로 거리가 같다는 것만으로는 빼지 않는다
                theirs += 1
            else:
                off.append(f"ŋ{chr(a)}{chr(b)}(U+{a:04X} U+{b:04X}) {d:.0f} {loc or '기본'}")
    bad += [f"쌓으면 겹치는 Allo의 기호 {len(off)}짝: {off[:10]}"] if off else []
    bad += [f"쌓은 것을 재지 못한 짝 {lost}개"] if lost else []
    say.append(f"Allo의 기호 둘을 쌓은 것 {len(pairs_)}짝 × 자리 {len(SPOTS)}곳: 겹치지 않음 {not off}(Allo가 스스로 겹쳐 쌓는 것 {theirs}곳)")
    if "coretext" not in subprocess.run([HB, "--list-shapers"], capture_output=True, text=True).stdout.split():
        return say + ["맥의 배열기가 없어 견주지 않았다"], bad
    # 유니코드가 다른 기호로 푸는 것(U+0340)은 HarfBuzz만 풀어 쓰고, Allo가 붙임점을 두지 않은 제 기호(◌̛)는 맥이 제 어림으로 놓는다: 둘 다 Allo에서와 같다
    held = {g for lk in allo["GPOS"].table.LookupList.Lookup for st in L._subtables(lk) for g in getattr(getattr(st, "MarkCoverage", None), "glyphs", ())}
    ends = [c for c in sorted(cm) if (U.category(chr(c)) == "Mn" and U.combining(chr(c)) or U.category(chr(c)) == "Me") and not built["hmtx"][cm[c]][0] and not X.private(c) and not U.decomposition(chr(c)) and (c not in acm or acm[c] in held)]
    rows = [a + chr(m) for m in ends for a in (("く", "ト", "か", "ー") if X.wide(m) else ("o", "d", "H", "б", "◌")) if ord(a) in cm] + ["t͡s", "d͡ʒ", "o͜e", "t͜s", "o︠e︡", "ɡ͡b"]
    off = []

    def inked(run):
        """배열한 줄의 (글리프, 그려지는 가로 · 세로 자리)와 맨 끝의 자리."""
        pen, out = 0, []
        for g, adv, dx, dy in run:
            out.append((g, pen + dx, dy))
            pen += adv
        return [*out, ("", pen, 0)]

    for t, p, q in zip(rows, shape(ours, rows), shape(ours, rows, by="coretext")):
        a, b = inked(p), inked(q)
        if [r[0] for r in a] != [r[0] for r in b] or max(abs(u - v) for x, y in zip(a, b) for u, v in zip(x[1:], y[1:])) > 1.5:
            off.append((t, p, q))
    bad += [f"맥의 배열기에서 기호의 자리가 다른 글 {len(off):,}개: {off[:4]}"] if off else []
    say.append(f"기호를 붙인 글 {len(rows):,}개: 맥의 배열기(CoreText)와 HarfBuzz의 자리가 같음 {not off}")
    return say, bad


PARTNERS = {"LATIN": "ATVWYKLPFOaeovwyrtfkx", "GREEK": "ΑΔΛΤΥΓΡΦΧΟαοενυγτλρ", "CYRILLIC": "АДТУГРФХЪЖКОаотугдхъчж"}      # 커닝이 많이 걸리는 글자


def _under(c, plan, acm, cm, letter):
    """글자 c의 바탕이 되는 Allo의 글자: 유니코드가 푸는 글자이거나, 짠 글자의 첫 부품(Ҭ · Ғ의 Т · Г), 같은 그림을 쓰는 글자(Ɖ의 Ð)다. 없거나 뒤집어 짠 것이면 None."""
    root, v = U.normalize("NFD", chr(c))[0], plan.comps.get(cm[c])
    return root if ord(root) in acm else letter(v[3][0], c) if v and (not v[4] or v[4][1] == (1, 0, 0, 1)) else None


def _kerns(file, texts, loc="", more=""):
    """짝마다 커닝(빈 줄은 hb-shape가 빈 줄로 내어 읽을 수 없어 빈칸으로 바꾼다). more: 함께 켜거나 끌 기능."""
    a, b = (shape(file, [t or " " for t in texts], f"-calt,-rclt{more}{f}", loc) for f in ("", ",-kern"))
    return [sum(r[1] for r in p) - sum(r[1] for r in q) for p, q in zip(a, b)]


def _shown(plan, acm, cm, letter):
    """글자 → (그 바탕이 되는 Allo의 글자, 그 모양을 부르는 기능). 바탕이 Allo의 다른 모양이면(Ɩ = l.ss02) 본디 글자(l)와 ss02다."""
    def show(c):
        v = plan.comps.get(cm[ord(c)])
        g, _, tag = v[3][0].partition(".") if v and v[3] else ("", "", "")
        return (letter(g, ord(c)), tag) if tag[:2] in ("ss", "cv") else (c if ord(c) in acm else _under(ord(c), plan, acm, cm, letter), "")
    return show


def _drawn(allo_file, texts, show, loc=""):
    """{짝: Allo에서 같은 모양의 두 글자에 넣는 커닝}. Allo가 이어 그리는 짝(tf)은 이음을 꺼야 커닝이 보인다."""
    rows = defaultdict(list)
    for t in texts:
        (a, f), (b, g) = map(show, t)
        if a and b:
            rows["".join(f",{x}" for x in sorted({"-liga", "-clig", f, g} - {""}))].append((t, a + b))
    return {t: z for more, v in rows.items() for (t, _), z in zip(v, _kerns(allo_file, [b for _, b in v], loc, more))}


def _letters(allo):
    """(글리프, 글자) → 그 글리프와 그림이 같고 그 글자와 같은 글(스크립트)인 Allo의 글자. 라틴 X와 키릴 Х는 한 그림이지만 커닝은 다르다."""
    glyf = allo["glyf"]

    def picture(g):
        q = glyf[g]
        return picture(q.components[0].glyphName) if q.isComposite() and len(q.components) == 1 and not hasattr(q.components[0], "transform") else g

    have = {(picture(g), L.script_of(c)): chr(c) for c, g in sorted(allo.getBestCmap().items(), reverse=True) if U.category(chr(c))[0] == "L" and not X.private(c)}
    return lambda g, c: have.get((picture(g), L.script_of(c))) if g in glyf.glyphs else None


def _alike(acm, root):
    """글자 → 커닝을 물려줄 수 있는 Allo의 글자들: 바탕 글자와, 같은 바탕에 기호를 얹은 글자들(ḯ ← ï). 바탕이 없는 글자(그리스 문자)는 빈 목록이다. root: 코드 → 바탕 글자."""
    kin = defaultdict(list)
    for c in acm:
        if len(U.normalize("NFD", chr(c))) > 1:
            kin[U.normalize("NFD", chr(c))[0], L.script_of(c)].append(chr(c))
    return lambda c: [*filter(None, [root(ord(c))]), *(kin[U.normalize("NFD", c)[0], L.script_of(ord(c))] if len(U.normalize("NFD", c)) > 1 else ())]


def pairs(kr, kr_file, allo, allo_file, built, ours, new, scale, weights, plan):
    """5-5. 새 글자와 같은 글의 글자 사이의 커닝이, 바탕이 되는 Allo의 글자(Ӓ · Ӑ의 А, Ғ의 Г)나 원본의 같은 짝(× 크기 비율)과 같은가. 변화량만 잃은 것까지 알게 자리 셋에서 본다.
    부딪히지 않게 띄운 값(커닝의 마지막 조회)은 빼고 견준다: 얼마나 띄웠는지는 apart가 본다. 빼지 않으면 커닝을 통째로 잃거나 부호가 뒤집힌 짝도 띄운 것으로 보인다."""
    acm, cm, kcm, rows, letter, opened = allo.getBestCmap(), built.getBestCmap(), kr.getBestCmap(), [], _letters(allo), _opened(built)
    base = lambda c: chr(c) if c in acm else _under(c, plan, acm, cm, letter)
    for c in sorted(new):
        kind = L.script_of(c)
        if kind and c in cm and c in kcm and U.category(chr(c)) in ("Lu", "Ll", "Lt"):
            root, v = base(c), plan.comps.get(cm[c])
            if root and v and ord(root) in kcm and plan.kr["hmtx"][v[0]][0] > 1.3 * plan.kr["hmtx"][kcm[ord(root)]][0]:      # 나란히 놓은 글자(ʩ)는 제 커닝을 쓴다
                root = None
            for p in PARTNERS[kind]:
                own = p if ord(p) in acm else None
                rows += [(chr(c) + p, root + own if root and own else ""), (p + chr(c), own + root if root and own else "")]
    rows = list(dict.fromkeys(rows))             # 새 글자끼리의 짝(ΤΟ)은 두 글자 쪽에서 한 번씩 나온다
    alike, show, like, off = _alike(acm, base), _shown(plan, acm, cm, letter), Counter(), {}

    def kern(file, texts, loc):
        texts = sorted(set(texts))
        return dict(zip(texts, _kerns(file, texts, loc))) if texts else {}

    for loc in ("", "wght=100", "wght=900,opsz=32"):
        place = {k: float(v) for k, v in (t.split("=") for t in loc.split(",") if t)}
        extra, w = opened(built.getGlyphSet(location=place, normalized=False).location), f"wght={weights[int(place.get('wght', 400))]}"
        o, k, a = (_kerns(f, texts, at) for f, texts, at in ((ours, [t for t, _ in rows], loc), (kr_file, [t for t, _ in rows], w), (allo_file, [t for _, t in rows], loc)))
        left = {}
        for (t, b), x, y, z in zip(rows, o, k, a):
            d, y = extra(t), y * scale
            like["띄움"] += d > 0
            near = "바탕" if b and abs(x - d - z) <= 2 else "원본" if abs(x - d - y) <= 2 else "다름"
            like[near] += 1
            if near == "다름":
                left[t] = round(x - d), round(y), z if b else None
        fits = lambda t, v: abs(v - left[t][0]) <= 2      # noqa: B023 이 자리에서만 부른다
        sibs = {t: [p + q for p in alike(t[0]) for q in alike(t[1])] for t in left}
        low = kern(allo_file, (p for ps in sibs.values() for p in ps), loc)
        kin = {t for t, ps in sibs.items() if any(fits(t, low[p]) for p in ps)}
        kin |= {t for t, z in _drawn(allo_file, [t for t in left if t not in kin], show, loc).items() if fits(t, z)}
        half = {t: {p + q for p in (t[0], base(ord(t[0]))) for q in (t[1], base(ord(t[1]))) if p and q and ord(p) in kcm and ord(q) in kcm} for t in left if t not in kin}
        low = kern(kr_file, (p for ps in half.values() for p in ps), w)
        kin |= {t for t, ps in half.items() if any(fits(t, low[p] * scale) for p in ps)}      # 한쪽만 제 커닝을 쓰는 짝(ƳɈ)은 원본에서 그 바탕 글자와의 커닝(ƳJ)이다
        like["형제"] += len(kin)
        like["다름"] -= len(kin)
        for t in left:
            if t not in kin:
                off.setdefault(t, []).append((loc or "기본", *left[t]))
    rank = sorted(off.items(), key=lambda v: -max(abs(r[1] - (r[2] if r[3] is None else r[3])) for r in v[1]))
    return [f"새 글자와 같은 글의 글자 사이의 커닝 {len(rows):,}짝 × 자리 3곳(띄운 값은 빼고): 바탕 글자(Allo)와 같은 것 {like['바탕']:,} · 원본과 같은 것 {like['원본']:,} · 같은 모양이나 형제 글자, 원본의 바탕 글자와 같은 것 "
            f"{like['형제']:,} · 다른 것 {like['다름']:,}: 부딪히지 않게 띄운 것 {like['띄움']:,}"], \
           [f"커닝이 바탕 글자와도 원본과도 다른 짝 {len(off):,}개 {{짝: [(자리, 우리, 원본, 바탕)]}}: {dict(rank[:14])}"] if off else []


def kerned(allo, allo_file, kr, kr_file, built, ours, new, plan):
    """5-4. 원본이 크게 좁힌 짝을 우리가 그대로 두지 않는가: 새 글자와 마침표 · 쉼표 · 붙임표 사이. 바탕이 된 Allo의 글자에도 커닝이 없는 것(ẛ의 ſ)은 Allo를 따른 것이다."""
    cm, kcm, acm, letter = built.getBestCmap(), kr.getBestCmap(), allo.getBestCmap(), _letters(allo)
    cs = [c for c in sorted(new) if c in cm and c in kcm and not X.wide(c) and U.category(chr(c)) in ("Lu", "Ll", "Lt", "Lo")]
    rows = [(chr(c) + p, (r or " ") + p) for c in cs for r in [_under(c, plan, acm, cm, letter)] for p in ".,"] + [(p + chr(c), p + (r or " ")) for c in cs for r in [_under(c, plan, acm, cm, letter)] for p in ".,"]
    a, b, z = _kerns(kr_file, [t for t, _ in rows]), _kerns(ours, [t for t, _ in rows]), _kerns(allo_file, [t for _, t in rows])
    off = [(t, x, y) for (t, r), x, y, q in zip(rows, a, b, z) if x <= -60 and y == 0 and (" " in r or q)]
    return [f"새 글자 {len(cs)}자와 . , 의 커닝: 원본이 60단위 넘게 좁힌 짝 {sum(1 for x in a if x <= -60)}개 가운데 그대로 둔 것 {len(off)}개"], [f"원본이 크게 좁혔는데 우리는 그대로인 짝 {len(off)}개: {off[:12]}"] if off else []


class Edges:
    """글리프의 왼쪽 · 오른쪽 테두리를 높이마다 재어, 나란히 놓은 두 글자의 가장 좁은 가로 틈을 낸다. 위아래로 24단위 안의 획까지 본다."""
    STEP, LOW, HIGH, NEAR = 8, -720, 2320, 3

    def __init__(self, font, loc, k=1.0):
        self.gs, self.k, self.got, self.cm, self.wide = font.getGlyphSet(location=loc, normalized=False), k, {}, font.getBestCmap(), {}

    def of(self, c):
        g = self.cm[c]
        if g not in self.got:
            cs, w = X.Gauge.contours(self.gs, g)
            n, k = (self.HIGH - self.LOW) // self.STEP, self.k
            R, Q = [-9e3] * n, [9e3] * n
            for P in ([(x * k, y * k) for x, y in _flatten(c)] for c in cs):
                for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
                    a, b = min(y0, y1), max(y0, y1)
                    for i in range(max(0, int((a - self.LOW) // self.STEP)), min(n - 1, int((b - self.LOW) // self.STEP)) + 1):
                        y = min(max(self.LOW + (i + 0.5) * self.STEP, a), b)
                        for x in (x0 + (x1 - x0) * ((y - y0) / (y1 - y0)),) if y1 != y0 else (x0, x1):
                            R[i], Q[i] = max(R[i], x), min(Q[i], x)
            self.got[g] = array("f", [max(R[max(0, i - self.NEAR):i + self.NEAR + 1]) for i in range(n)]), array("f", Q), w * k, max(R), min(Q)
        return self.got[g]

    def gap(self, t, kern, enough=9e9):
        """두 그림 사이의 가장 좁은 틈. 두 상자의 사이만으로 이미 enough보다 넓으면 그 값을 낸다(틈은 그보다 넓다)."""
        (R, _, w, r, _), (_, Q, _, _, q) = self.of(ord(t[0])), self.of(ord(t[1]))
        return w + kern - r + q if w + kern - r + q > enough else w + kern - max(map(operator.sub, R, Q))

    def least(self, t, kern):
        """위아래로 48단위까지 비켜난 획도 마주 보는 것으로 친 틈(높이가 조금 다른 두 가로줄: ŧɉ). 필요한 만큼만 띄웠는지 볼 때 쓴다."""
        (R, _, w, *_), (_, Q, *_) = self.of(ord(t[0])), self.of(ord(t[1]))
        if t[0] not in self.wide:
            self.wide[t[0]] = array("f", [max(R[max(0, i - self.NEAR):i + self.NEAR + 1]) for i in range(len(R))])
        return w + kern - max(map(operator.sub, self.wide[t[0]], Q))


def _opened(built):
    """자리(정규화한 축의 값) → 두 글자 → 부딪히는 짝을 띄우는 조회가 더하는 값. 그 조회는 커닝 조회의 마지막 것이고 낱짝 표로만 되어 있다."""
    t, cm, rows = built["GPOS"].table, built.getBestCmap(), {}
    for st in L._subtables(t.LookupList.Lookup[max(i for r in t.FeatureList.FeatureRecord if r.FeatureTag == "kern" for i in r.Feature.LookupListIndex)]):
        if st.Format != 1:
            raise RuntimeError("부딪히는 짝을 띄우는 커닝 조회가 없다(마지막 커닝 조회가 낱짝 표가 아니다)")
        rows.update({g: {r.SecondGlyph: r.Value1 for r in ps.PairValueRecord} for g, ps in zip(st.Coverage.glyphs, st.PairSet)})

    def at(place):
        add = VarStoreInstancer(built["GDEF"].table.VarStore, built["fvar"].axes, place)

        def value(two):
            v = rows.get(cm[ord(two[0])], {}).get(cm[ord(two[1])])
            dev = getattr(v, "XAdvDevice", None)
            return (getattr(v, "XAdvance", 0) or 0) + (add[(dev.StartSize << 16) + dev.EndSize] if dev is not None else 0)

        return value

    return at


STAND = ".,:;!?()[]\"'/-–—‘’“”"          # 글자와 나란히 놓아 볼 부호
PLACES = ((100, 14), (400, 14), (900, 14), (400, 32), (900, 32))      # 짝을 보는 자리(굵기, 시각 크기)


def apart(allo, allo_file, kr, kr_file, built, ours, new, scale, weights, plan):
    """5-6. 커닝까지 넣고 나란히 놓은 두 글자의 그림이 부딪히지 않는가. 물려받은 커닝은 바탕 글자의 그림에 맞춘 것이라, 그대로 쓰면 ӧ의 점이 Т의 팔에, Ҭ의 꼬리가 Д의 발에 닿는다.
    원본에서 떨어져 있거나(40단위 넘게) 커닝을 넣기 전에는 떨어져 있던 짝이 우리 글꼴에서 붙으면(8단위 안) 잘못이다. Allo가 바탕 글자끼리를 일부러 이은 짝(tt · ff)은 뺀다.
    소문자 뒤의 대문자는 글에 거의 없는 짝이라, 원본이 어느 굵기에서나 떼어 놓은 것만 본다. 기호를 얹은 글자끼리(ḯȋ)도 그런 짝이라 세지 않는다.
    띄운 짝(커닝의 마지막 조회가 값을 더한 짝)은 필요한 만큼만 띄웠는지 본다: 틈이 Allo가 표식과 옆 글자 사이에 두는 가장 좁은 틈(extra_glyphs.NARROWEST: 여기서 Allo의 짝들로 다시 잰다)보다 넓으면 안 된다."""
    acm, cm, kcm, letter = allo.getBestCmap(), built.getBestCmap(), kr.getBestCmap(), _letters(allo)
    say, bad, code, opened = [], [], lambda t: tuple(map(ord, t)), _opened(built)
    cs = [c for c in cm if c in kcm and U.category(chr(c)) in ("Lu", "Ll", "Lt") and L.script_of(c)]
    root = {c: chr(c) if c in acm else _under(c, plan, acm, cm, letter) for c in cs}
    rows = set()
    for kind, main in PARTNERS.items():
        mine = [c for c in cs if L.script_of(c) == kind]
        bare = [c for c in mine if len(U.normalize("NFD", chr(c))) == 1]
        rows |= {(a, b) for a in bare for b in bare} | {p for c in mine for q in main if ord(q) in cm for p in ((c, ord(q)), (ord(q), c))}
        rows |= {p for c in mine if c not in acm for q in STAND for p in ((c, ord(q)), (ord(q), c))}
    rows = [chr(a) + chr(b) for a, b in sorted(rows) if a not in acm or b not in acm]
    base = [(root.get(a, chr(a)) or "") + (root.get(b, chr(b)) or "") for a, b in map(code, rows)]
    base = [t if len(t) == 2 else "" for t in base]
    marks = [(chr(a) + chr(b), "".join(U.normalize("NFD", chr(c))[0] for c in (a, b))) for kind in ("LATIN", "CYRILLIC") for q in [[c for c in acm if L.script_of(c) == kind and U.category(chr(c)) in ("Lu", "Ll") and not X.private(c)]]
             for a in q for b in q if len(U.normalize("NFD", chr(a) + chr(b))) > 2]
    pairs_, H = sorted({t for t in base if t}), Edges(allo, {"wght": 400, "opsz": 14})
    tied = {t for t, z in zip(pairs_, _kerns(allo_file, pairs_, "", ",-liga,-clig")) if H.gap(t, z) < 12}      # Allo가 일부러 이은 짝: 기본 자리에서도 닿는다
    tight, wide_, count, far = {}, {}, Counter(), {t: True for t in rows if (U.category(t[0]), U.category(t[1])) == ("Ll", "Lu")}
    for w in (100, 400, 900):
        K = Edges(kr, {"wght": weights[w]}, scale)
        for t, y in zip(far, _kerns(kr_file, list(far), f"wght={weights[w]}")):
            far[t] = far[t] and K.gap(t, y * scale) >= X.NARROWEST[w, 14] / 2 + 4
    # 글자를 묶음으로 나눈 웹 글꼴에서는 묶음이 다른 두 글자 사이에 커닝이 듣지 않는다 → 획이 옆으로 나온 글자(ғ · ɨ)는 커닝 없이도 o · n과 떨어져 있어야 한다. 위에 기호를 얹은 글자는 커닝으로 띄운다
    alone = [t for c in map(chr, cs) if ord(c) not in acm and len(U.normalize("NFD", c)) == 1 for t in (("O" + c, "H" + c, c + "O", c + "o", c + "n") if U.category(c) != "Ll" else ("o" + c, "n" + c, c + "o", c + "n"))]
    stuck = {}
    for w, o in PLACES:
        loc = f"wght={w},opsz={o}"
        O, A, K = Edges(built, {"wght": w, "opsz": o}), Edges(allo, {"wght": w, "opsz": o}), Edges(kr, {"wght": weights[w]}, scale)
        low = dict(zip([t for p in marks for t in p], _kerns(allo_file, [t for p in marks for t in p], loc)))
        own = sorted(u for t, b in marks if low[b] <= -40 for u in [A.gap(t, low[t])] if u < A.gap(b, low[b]) - 10)
        least = own[int(0.1 * (len(own) - 1))]
        say.append(f"굵기 {w} · 시각 크기 {o}: Allo가 표식과 옆 글자 사이에 두는 가장 좁은 틈 {least:.0f}단위(짝 {len(own):,}개의 10% 값) · 빌드의 기준 {X.NARROWEST[w, o]}")
        if abs(least - X.NARROWEST[w, o]) > 8:
            bad.append(f"굵기 {w} · 시각 크기 {o}에서 Allo가 두는 가장 좁은 틈이 빌드의 기준과 다르다: {least:.0f} · {X.NARROWEST[w, o]}")
        for r in (50, 0, 100):                    # Ж · К의 폭은 둥글수록 줄지만 거기에 단 꼬리는 줄지 않는다
            O_, A_ = (O, A) if r == 50 else (Edges(f, {"wght": w, "opsz": o, "ROND": r}) for f in (built, allo))
            for t in alone:
                u, b = O_.gap(t, 0, 999), "".join(root.get(ord(c), c) or " " for c in t)
                if u < X.NARROWEST[w, o] / 2 - 4 - (0 if r == 50 else 8) and not (" " not in b and A_.gap(b, 0, 999) <= u + 4):
                    stuck.setdefault(t, []).append(((w, o, r), round(u)))
        extra, room = opened(O.gs.location), max(least, X.NARROWEST[w, o]) + 12      # 띄운 값은 8단위로 올린 것이다
        for t, b, x, y in zip(rows, base, _kerns(ours, rows, loc), _kerns(kr_file, rows, f"wght={weights[w]}")):
            u, d = O.gap(t, x, room), extra(t)
            count["본 짝"] += 1
            count["띄운 짝"] += d > 0
            if u < 8 and far.get(t, True) and (x < 0 and u - x >= 40 or K.gap(t, y * scale) >= 40) and b not in tied:
                tight.setdefault(t, []).append(((w, o), round(u)))
            elif d > 0 and u > room and O.least(t, x) > room:
                wide_.setdefault(t, []).append(((w, o), round(u), round(d)))
    for text, q in (("커닝이 없으면 o · n에 부딪히는 글자(자리, 틈)", stuck), ("커닝까지 넣으면 부딪히는 짝(자리, 틈)", tight), ("필요한 것보다 벌린 짝(자리, 틈, 띄운 값)", wide_)):
        if q:
            bad.append(f"{text} {len(q):,}개: {list(q.items())[:20]}")
    say.append(f"커닝 없이 o · n · O · H와 나란히 놓은 글자 {len(alone):,}짝 × 둥근 정도 3가지: 부딪히는 것 {len(stuck):,}")
    say.append(f"커닝까지 넣은 글자의 짝 {len(rows):,}개 × 자리 5곳 = {count['본 짝']:,}: 부딪히지 않게 띄운 것 {count['띄운 짝']:,} · 부딪히는 것 {len(tight):,} · 필요한 것보다 벌린 것 {len(wide_):,}")
    return say, bad, (("커닝이 없으면 부딪히는 글자", list(stuck.items())), ("부딪히는 짝", list(tight.items())), ("필요한 것보다 벌린 짝", sorted(wide_.items(), key=lambda v: -max(r[1] - X.NARROWEST[r[0]] for r in v[1]))))


PARTS = ("same_shaping", "typed", "marks_sit", "same_features", "contexts", "against_allo", "marks_level", "marks_ride", "marks_follow", "marks_held", "chosen", "together", "round_dots", "lowered", "unseen", "signs", "apart", "kerned")      # 오래 걸리는 것부터


def _run(job):
    """검사 하나를 제 프로세스에서 돌린다. 반환: (적을 말, 어긋난 것, --list로 볼 목록)."""
    import build_allo as B

    what, ours = job
    allo_file, kr_file = str(B.path(B.FAMILIES["allo"]["variable"])), str(B.KR_PATH)
    allo, kr, built = TTFont(allo_file), TTFont(kr_file), TTFont(ours)
    if what in ("against_allo", "marks_level"):
        return (*globals()[what](allo, built), ())
    if what in ("marks_held", "signs"):
        return (*(marks_held(allo, allo_file, built, ours) if what == "marks_held" else signs(allo, kr, built, ours)), ())
    if what == "marks_ride":
        return (*marks_ride(built, ours, allo), ())
    if what == "chosen":
        return (*chosen(TTFont(B.JP_PATH), built, ours), ())
    if what == "lowered":
        return (*lowered(allo, allo_file, built, ours), ())
    if what in ("together", "unseen", "round_dots"):
        return (*(together(allo_file, ours, built) if what == "together" else unseen(built, ours) if what == "unseen" else round_dots(allo, allo_file, built, ours, kr)), ())
    if what in ("kerned", "apart", "marks_sit"):
        ctx, top = B.prepare(), next(a.maxValue for a in kr["fvar"].axes if a.axisTag == "wght")
        plan, latin = ctx["plan"], ctx["maps"]["la"]
        new, weights = set(plan.chars), X.weights_of(latin, lambda v: min(v[0], top))
        if what == "marks_sit":
            (say, bad, over, touch), (more, far) = marks_sit(built, ours, kr, new, allo), marks_home(built, ctx["kr"], set(allo.getGlyphOrder()), latin.scale, weights, plan)
            return say + more, bad + far, (("자리가 다른 것", over), ("겹치는 것", touch))
        if what == "apart":
            return apart(allo, allo_file, kr, kr_file, built, ours, new, latin.scale, weights, plan)
        return (*(x + y for x, y in zip(kerned(allo, allo_file, kr, kr_file, built, ours, new, plan), pairs(kr, kr_file, allo, allo_file, built, ours, new, latin.scale, weights, plan))), ())
    plan, _ = B.extra_plan()
    if what == "marks_follow":
        return (*marks_follow(built, ours, plan), ())
    if what == "typed":
        return (*typed(allo, allo_file, kr, kr_file, built, ours, plan.layout, set(map(chr, B.CJK_BRACKETS))), ())
    if what == "same_shaping":
        return (*same_shaping(allo, allo_file, built, ours, plan.layout), ())
    return (*(same_features(kr, kr_file, built, ours, plan.layout) if what == "same_features" else contexts(allo, kr, kr_file, built, ours, plan.layout)), ())


def main(args):
    import build_allo as B
    import identity

    value = lambda k: next((args[i + 1] for i, a in enumerate(args[:-1]) if a == k), None)
    jobs, parts = int(value("--jobs") or 1), [value("--part")] if value("--part") else PARTS
    ours = next((a for i, a in enumerate(args) if not a.startswith("--") and (not i or args[i - 1] not in ("--jobs", "--part"))), str(B.OUT))
    if not HB:
        raise SystemExit("hb-shape(HarfBuzz)가 없어 배열 결과를 견줄 수 없다")
    bad, pool = [], Pool(jobs) if jobs > 1 else None
    for say, more, lists in (pool.imap if pool else map)(_run, [(p, ours) for p in parts]):
        for t in say:
            print(t, flush=True)
        bad += more
        for t, v in lists if "--list" in args else ():
            print(f"{t}:", v[:400])
    for t in bad:
        print("  어긋남:", t)
    print("통과" if not bad else f"어긋난 것 {len(bad)}가지")
    if Path(ours).resolve() == B.OUT.resolve() and parts == PARTS:
        identity.note_check("배열 규칙", B.OUT, not bad)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
