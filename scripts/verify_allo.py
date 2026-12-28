#!/usr/bin/env python3
"""만든 시험판 글꼴을 글자 전체에 대해 규칙으로 검증한다. 둥글리기 코드도 마스터 자료도 쓰지 않고, 글꼴 파일이 내는 윤곽만 본다.

    .venv/bin/python -I scripts/verify_allo.py                 # 한자 전체 → build/allo/verify/han.json (약 20분)
    .venv/bin/python -I scripts/verify_allo.py --kind hangul   # 한글 전체
    .venv/bin/python -I scripts/verify_allo.py --kind latin    # 라틴 크기로 놓은 낱그림(그리스 · 키릴 · 라틴 확장 · 기호). wide는 가나 · 전각 · 단위
    .venv/bin/python -I scripts/verify_allo.py --kind all
    .venv/bin/python -I scripts/verify_allo.py --kind latin --opsz 32   # 둥글린 모양(4)과 세로 범위(5)를 다른 시각 크기에서, 시각 크기를 따르는 글자만 → build/allo/verify/latin-opsz32.json
    .venv/bin/python -I scripts/verify_allo.py --limit 200     # 앞에서부터 고르게 200자만(도구 시험용)

검사(글자마다):
1. 들어 있는가: 덧붙이려던 코드 포인트가 모두 cmap에 있고 맞는 글리프를 가리키는가. 폭이 원본 × 크기 비율인가(굵기 100·400·900).
2. 원본 그대로인가: 둥근 정도 0의 모양이 원본을 놓은 것(대응 굵기 × 크기 비율, 대문자 가운데로 올림, 원본의 최대 굵기 너머는 늘린 것:
   build_allo.source_outline)과 같은가. 굵기 100…900의 9곳에서, 한쪽을 d만큼 부풀려도
   다른 쪽이 밖으로 나가는 넓이가 없으면 'd 이내'다(d = 0.75 · 1.5 · 3단위: 정수 반올림과 굵기 마스터를 줄인 오차가 여기 든다).
   3단위를 넘으면 벗어난 거리를 재어 적는다: 원본 윤곽을 다듬은 글자(rounding.clean_masters)는 고친 길이만큼 다르고,
   build_allo.CLEAN_MAX를 넘으면 다듬기가 획을 옮긴 것이라 결함이다. Allo의 같은 모양으로 바꾼 도형 · 꺾인 표식(Ѯ 위의 ˇ: extra_glyphs.Solids)은
   원본과 다른 그림이므로 따로 적는다(상자가 원본과 같은지는 build_allo의 검사가 본다).
3. 그 글자가 맞는가(한자만): 굵기 400·둥근 정도 0의 모양을 Noto Sans KR(본고딕 한국 자형, 독립 기준)의 같은 코드 포인트와 견준다.
   크기·자리는 한자 300자의 테두리 상자로 맞춘다. 어긋난 넓이에서 폭 12단위 미만의 가는 조각(획 굵기·자리의 작은 차이)을 걷어 낸 뒤
   남는 덩어리가 있으면 '꼴이 다르다'. 같은 꼴끼리는 남는 것이 0이고, 획·점 하나만 달라도 덩어리가 남는다
   (대조: 닮은 다른 글자 53쌍 전부, 한국 꼴 대신 일본 꼴을 넣은 612개 전부가 잡힌다).
   꼴이 다른 것이 부수 코드 포인트면 대응 한자(NFKC)의 기준 꼴과도 견준다(기준 글꼴은 부수를 일본 꼴로 두기도 한다).
   Noto Sans KR에 없는 코드 포인트는 이 맥의 시스템 글꼴 Hiragino Sans W3(있을 때만)과 거칠게 견준다: 한쪽을 50단위 살찌워도
   덮이지 않는 넓이 비율(양쪽 가운데 큰 값). 디자인이 다른 글꼴이라 엉뚱한 글자만 잡는다(아무 다른 글자와 짝지으면 최소 0.14).
   획 하나 차이는 pairs_allo.py의 시트를 눈으로 본다.
4. 둥글린 모양: 굵기 100-900의 25 간격 33곳(주 마스터, 마디 후보인 50 간격, 그 사이) × 둥근 정도 50·100에서
   같은 굵기의 둥근 정도 0과 견준다(shapecheck.py): 뾰족한 볼록 모서리, 덜 둥근 모서리, 새로 생긴 홈, 획이 붙음·끊김,
   구멍 수 변화, 허용 범위 밖으로 나간 넓이, 깎인·더해진 넓이. --step·--ronds로 바꿀 수 있다.
   뾰족한 모서리는 다른 방법(반지름 9인 원이 안쪽에서 닿지 않는 조각: shapecheck.reach_corners)으로도 재서 한쪽에만 있는 것을 적는다.
   둥근 정도 100에서는 옆으로 부푼 곳(혹·곤봉 모양: shapecheck.bulges)도 센다: 획 끝 앞쪽 띠 밖으로 12단위 넘게 나간 조각.
   둥근 정도 100에서는 평평한 획 끝도 센다(Allo는 획 끝이 반원이다): 옆 변이 끝 변보다 긴 뚜렷한 획 끝(flat)과,
   옆 변이 더 짧은 끝(짧게 튀어나온 끝·덩어리의 한 변: 엔진이 일부러 둥근 사각으로 두는 것이라 결함으로 치지 않고 수만 적는다)을 나눠 적는다.
   둥근 정도 100에서는 획(윤곽)마다 보는 각진 귀퉁이도 센다(shapecheck.own_corners): 건너편 획에 1단위 차이로 맞닿아 합친 테두리에서는
   이음매로 보이는 귀퉁이까지 찾는다. 좁은 둥근 머리도 걸리므로 결함이 아니라 눈으로 볼 후보다.
   시각 크기는 기본값(14)에서 본다. 한글 · 한자는 시각 크기에 반응하지 않지만 라틴 크기의 글자는 바뀌므로 --opsz로 다른 시각 크기에서도 본다(원본에는 시각 크기가 없어 1-3은 하지 않는다).
   그때는 시각 크기를 따르는 그림만, 기본 시각 크기에서도 함께 재어 견준다: 기본 시각 크기보다 나빠진 것(WORSE: 엔진이 만든 모양을 만든 뒤에 옮기다 상한 것)은 결함이다.
   작은 턱(shapecheck.nicks: 좌표를 정수로 맞추며 두 획의 겹친 변 · 곡선이 엇갈린 계단, 두 획 사이의 작은 구멍)도 센다: 크기 NICK_SEEN 이상.
5. 세로 범위: 위 모든 위치에서 hhea·win 범위 안인가.

다음 가운데 하나라도 있으면 '검증 실패'로 끝난다(종료코드 1: faults): 빠지거나 다른 글리프로 간 글자, 폭이 다른 글자, 원본에서 CLEAN_MAX 넘게 벗어난 글자,
win 범위 밖으로 나간 한글 · 한자 · 괄호, 다른 시각 크기(--opsz)에서 기본 시각 크기보다 나빠진 글자. 라틴 크기로 놓은 글자(Ǻ · ҿ)는 원본에서도 win 범위를 벗어나므로 수만 적는다(Allo의 Ẵ · ợ도 그렇다).
나머지(뾰족한 모서리 · 홈 · 붙음 · 끊김 …)는 눈으로 볼 후보라 실패로 치지 않는다.
글자 전체를 기본 간격으로 보고 통과하면 글꼴 옆의 checks.json에 적는다(공개용 묶음은 이 기록이 있어야 만든다: identity.CHECKS).
한글 · 한자 · 괄호는 그 글자들의 그림의 지문(identity.drawn)으로 적으므로, 라틴 쪽만 바뀐 글꼴에서는 다시 돌리지 않아도 된다.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
import time
import unicodedata as ud
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_allo as B  # noqa: E402
import identity  # noqa: E402
import shapecheck as S  # noqa: E402
from catalog import ROOT, path  # noqa: E402
from fontTools.pens.basePen import BasePen, NullPen  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from measure import scan  # noqa: E402
from rounding import _flatten  # noqa: E402

NOTO_KR = path("notosanskr/NotoSansKR[wght].ttf")
WEIGHTS = tuple(range(100, 901, 25))  # 둥글린 모양을 보는 굵기(주 마스터, 마디 후보, 그 사이). --step으로 바꾼다
RONDS = (50, 100)                     # 둥글린 모양을 보는 둥근 정도. --ronds로 바꾼다
TIERS = (0.75, 1.5, 3.0)              # 원본과의 거리 단계(단위)
PAIR = 10.0                           # 두 방법이 같은 모서리를 잡았다고 보는 거리(단위): 닿지 않는 조각의 가운데는 모서리 끝에서 9단위 안에 있다
REF_OPEN = 12.0                       # 독립 기준과 어긋난 넓이에서 이 폭보다 가는 조각은 걷어 낸다(같은 꼴이면 남는 것이 0)
HIRAGINO = Path("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc")  # 둘째 기준(시스템 글꼴, 읽기만 한다)
REF2_D = 50.0                         # 둘째 기준과 견줄 때 살찌우는 폭
REF2_BAD = 0.14                       # 둘째 기준에서 덮이지 않는 넓이 비율이 이보다 크면 따로 적는다
NICK_SEEN = 0.2                       # 작은 턱을 세는 크기: 둥근 모서리에서 깊이 0.2단위, 이어지는 변에서 1단위 계단, 구멍은 4제곱단위
WORSE = {"sharp": "뾰족한 모서리", "notch": "새 홈", "flat": "평평한 획 끝", "bulge": "옆으로 부푼 곳", "merged": "붙음", "split": "끊김", "holes": "구멍 수가 달라짐"}      # 다른 시각 크기에서 기본 시각 크기보다 늘면 안 되는 것
EDGE, NEARBY = 5.0, (-75, -50, -25, 25, 50, 75)      # 문턱에 걸린 것으로 보는 각의 폭(도)과 가까운 굵기(check_both)
ATT_KINDS = ("round", "near", "flat", "pinch", "free", "unknown")   # 붙은 획 끝의 판정(shapecheck.attached_ends)
ATT_LABEL = {"round": "둥근 머리", "near": "꼭대기 가까이에서 붙어 가릴 수 없음", "flat": "평평", "pinch": "눌림", "free": "붙는 곳 없이 둥긂", "unknown": "못 잼"}
_W = {}


def _init(font_path, ctx):
    _W.update(ctx)
    _W["built"] = B.lean(TTFont(font_path))
    kr, jp = B.opened(B.KR_PATH), TTFont(B.JP_PATH)
    _W["src"] = {k: jp if k == "jp" else kr for k in B.SOURCES}
    _W["noto"], _W["traded"] = TTFont(NOTO_KR) if ctx["fit"] else None, ctx["traded"]
    _W["hira"] = TTFont(HIRAGINO, fontNumber=0) if ctx.get("fit2") else None
    _W["hcmap"] = _W["hira"].getBestCmap() if _W["hira"] else {}
    _W["gs"], _W["sets"] = {}, {}


def _gs(key, font, loc):
    """(글꼴, 위치)마다 글리프 묶음을 한 번만 만든다."""
    k = (key, tuple(sorted(loc.items())))
    if k not in _W["gs"]:
        _W["gs"][k] = font.getGlyphSet(location=loc, normalized=False)
    return _W["gs"][k]


def _adv(gs, name):
    """그 위치의 글리프 폭. HVAR가 없는 가변 글꼴(원본 Pretendard)은 글리프를 그린 뒤에야 그 굵기의 폭이 된다:
    그리기 전의 width는 기본 굵기의 폭이라, 폭이 굵기에 따라 바뀌는 글자(CJK 괄호)가 전부 '폭이 다르다'고 잡혔다."""
    g = gs[name]
    g.draw(NullPen())
    return g.width


def _part(cs, part):
    """검은 도형 속의 흰 글자(❶)는 도형(가장 넓은 윤곽)과 글자를 따로 본다. 글자는 구멍이라, 한 덩이로 보면 획 사이의 구석이 뾰족한 모서리로 읽힌다."""
    if not part:
        return cs
    span = [max(p[0] for p in c) - min(p[0] for p in c) for c in cs]
    big = span.index(max(span))
    return [cs[big]] if part == B.extra_glyphs.PARTS[0] else [c[::-1] for i, c in enumerate(cs) if i != big]


def _built(name, w, r, moving=False):
    """글꼴이 내는 윤곽. moving: 폭이 둥근 정도를 따르는 글자(λ)는 둥글어질 때 그림이 통째로 옆으로 옮겨진다 → 각진 모양의 자리로 되돌린다."""
    base, mark, part = name.partition("#")
    cs = B._contours(_W["built"], base, _gs("built", _W["built"], {**_W["default"], "wght": w, "ROND": r}))
    if moving and r:
        d = B.extra_glyphs.slid(*([B._flatten(c) for c in v] for v in (B._contours(_W["built"], base, _gs("built", _W["built"], {**_W["default"], "wght": w, "ROND": 0})), cs)))
        cs = _scaled(cs, 1, -d) if abs(d) > 0.5 else cs
    return _part(cs, mark + part)


def _scaled(cs, s, dx=0.0, dy=0.0):
    return [[(x * s + dx, y * s + dy, on) for x, y, on in c] for c in cs]


def _tier(A, Bp):
    """두 모양이 몇 단위 이내로 같은가: TIERS 가운데 처음 통과한 값. 다 넘으면 None."""
    if not A and not Bp:
        return TIERS[0]
    for d in TIERS:
        if S._area(S._diff(A, S.fatten(Bp, d))) + S._area(S._diff(Bp, S.fatten(A, d))) < 0.5:
            return d
    return None


def _xor(A, Bp):
    pc = S.pyclipper.Pyclipper()
    if A:
        pc.AddPaths(A, S.pyclipper.PT_SUBJECT, True)
    if Bp:
        pc.AddPaths(Bp, S.pyclipper.PT_CLIP, True)
    ft = S.pyclipper.PFT_NONZERO
    return abs(S._area(pc.Execute(S.pyclipper.CT_XOR, ft, ft)))


def _blob(A, Bp):
    """어긋난 넓이에서 폭 REF_OPEN 미만의 가는 조각을 걷어 낸 뒤 남는 가장 큰 덩어리의 넓이."""
    pc = S.pyclipper.Pyclipper()
    if A:
        pc.AddPaths(A, S.pyclipper.PT_SUBJECT, True)
    if Bp:
        pc.AddPaths(Bp, S.pyclipper.PT_CLIP, True)
    ft = S.pyclipper.PFT_NONZERO
    rest = S._open(pc.Execute(S.pyclipper.CT_XOR, ft, ft), REF_OPEN / 2)
    return round(max((abs(S.pyclipper.Area(q)) for q in rest), default=0) / S.SC ** 2)


class _Flat(BasePen):
    """3차 곡선 윤곽(CFF)을 8등분 꺾은선으로 편다."""

    def __init__(self, gs):
        super().__init__(gs)
        self.cs = []

    def _moveTo(self, p):
        self.cs.append([p])

    def _lineTo(self, p):
        self.cs[-1].append(p)

    def _curveToOne(self, a, b, c):
        p = self.cs[-1][-1]
        for i in range(1, 9):
            t = i / 8
            u = 1 - t
            self.cs[-1].append((u * u * u * p[0] + 3 * u * u * t * a[0] + 3 * u * t * t * b[0] + t * t * t * c[0],
                                u * u * u * p[1] + 3 * u * u * t * a[1] + 3 * u * t * t * b[1] + t * t * t * c[1]))


def _hira(gs, name, k, dx, dy):
    """둘째 기준 글꼴의 글리프를 만든 글꼴 좌표로 옮겨 합친 테두리."""
    pen = _Flat(gs)
    gs[name].draw(pen)
    return S._union([[(x * k + dx, y * k + dy, True) for x, y in c] for c in pen.cs if len(c) >= 3])


def _uncovered(A, Bp, d):
    """A에서, Bp를 d만큼 살찌워도 덮이지 않는 넓이 ÷ A의 넓이."""
    a = S._area(A)
    return S._area(S._diff(A, S.fatten(Bp, d))) / a if a else 0.0


def group_of(key):
    """크기 · 굵기의 기준이 같은 묶음: 한글 크기(기준 획은 'ㅣ')와 라틴 크기(기준 획은 Allo의 'l')."""
    return "latin" if key in ("la", "lk") else "hangul"


def check_glyph(item):
    name, key, sg, cps, kind = item
    base, part = name.partition("#")[0], name[len(name.partition("#")[0]):]
    built, src, wmap, sets = _W["built"], _W["src"], _W["maps"][key], _W["sets"]
    g = _W["groups"][group_of(key)]
    out = {"name": name, "char": B.shown((base, *item[1:])) + part, "cps": cps, "kind": kind, "traded": base in _W["traded"]}
    # 1) cmap·폭
    cm = _W["cmap"]
    out["cmap_bad"] = [c for c in cps if cm.get(c) != base]
    wd, em = 0, next((B.extra_glyphs.EM_SPACES[c] for c in cps if c in B.extra_glyphs.EM_SPACES), None)
    for w in B.MASTER_WEIGHTS if _W["home"] else ():      # 원본에는 시각 크기가 없다
        a = _adv(_gs("built", built, {**_W["default"], "wght": w, **({"ROND": 0} if kind == "latin" else {})}), base)      # 대각선 끝이 둥글어지는 만큼 폭이 주는 글자(λ)는 각진 모양에서 본다
        b = _adv(_gs("built", built, {**_W["default"], "wght": w, "ROND": 0}), _W["carved"][base]) if base in _W["carved"] else round(2048 * em) if em else round(B.source_advance(src, key, sg, wmap, w, sets) * wmap.scale)      # 전각의 몇 분의 일이라고 정해진 빈칸은 크기 비율을 따르지 않는다
        if B.extra_glyphs.is_mark(cps) and b < B.extra_glyphs.TINY:      # 앞 글자에 붙는 표식에 남은 몇 단위의 폭은 빌드가 0으로 한다
            b = 0
        if kind == "latin" and 0 < a - b <= max(B.extra_glyphs.NARROWEST.values()) and any(ud.category(chr(c))[0] == "L" for c in cps or _W["stands"].get(base, ())):
            out["wider"] = max(out.get("wider", 0), round(a - b))      # 옆 글자와 떨어지게 여백을 넓힌 글자(extra_glyphs.clear_sides)
            continue
        wd = max(wd, abs(a - b))
    out["width_diff"] = wd
    # 2) 둥근 정도 0 = 원본
    U0, ys, same, far = {}, [], {}, {}
    for w in B.SAMPLE_WEIGHTS if _W["home"] else ():
        cs = _built(name, w, 0)
        U0[w] = S._union(cs)
        ys += [y for c in cs for _, y, _ in c]
        ref = _part(B.source_outline(src, key, sg, wmap, w, sets), part)
        if "wider" in out:                    # 넓힌 여백만큼 통째로 옮겨져 있다
            ref = _scaled(ref, 1, B.extra_glyphs.slid(*([B._flatten(c) for c in v] for v in (ref, cs))))
        ref = S._union(ref)
        same[w] = _tier(U0[w], ref)
        if same[w] is None:
            far[w] = round(S.apart(U0[w], ref), 1)
    out.update(same=same, far=far)
    # 3) 독립 기준(Noto Sans KR)
    if kind == "han" and _W["fit"] and _W["home"]:
        s, dx, dy = _W["fit"]
        ncm, ref, blob, nfkc, ref2 = _W["ncmap"], {}, {}, {}, {}
        area = S._area(U0[400]) or 1.0
        gn = _gs("noto", _W["noto"], {"wght": 400})
        for c in cps:
            if c in ncm:
                N = S._union(_scaled(B._contours(_W["noto"], ncm[c], gn), s, dx, dy))
                ref[c] = round(_xor(U0[400], N) / area, 4)
                blob[c] = _blob(U0[400], N)
                t = ud.normalize("NFKC", chr(c))
                if blob[c] and len(t) == 1 and ord(t) != c and ord(t) in ncm:
                    nfkc[c] = _blob(U0[400], S._union(_scaled(B._contours(_W["noto"], ncm[ord(t)], gn), s, dx, dy)))
            elif c in _W["hcmap"]:
                H = _hira(_W["hira"].getGlyphSet(), _W["hcmap"][c], *_W["fit2"])
                ref2[c] = round(max(_uncovered(U0[400], H, REF2_D), _uncovered(H, U0[400], REF2_D)), 4)
        out.update(ref=ref, ref_blob=blob, ref_nfkc=nfkc, ref2=ref2)
    # 4) 둥글린 모양
    res = {}
    # 획 끝은 가장 가는 굵기의 각진 윤곽에서 한 번 찾아 점 번호로 적는다(다른 굵기에서도 같은 점이다: 붙은 획 끝 검사가 쓴다)
    lo = min(_W["weights"])
    ends = S.end_nodes(_built(name, lo, 0), g["stems"][lo])
    tips = S.end_nodes(_built(name, lo, 0), g["stems"][lo], bent=True)   # 끝 변이 굽은 끝까지(밀어도 되는 자리에만 쓴다)
    for w in _W["weights"]:
        cs0 = _built(name, w, 0)
        if w not in U0:
            U0[w] = S._union(cs0)
            ys += [y for c in cs0 for _, y, _ in c]
        cache = {}
        found = S.pushable_ends(cs0, tips)   # 이 굵기에서 다른 획에 붙어 있는 획 끝
        for r in _W["ronds"]:
            cs = _built(name, w, r, kind == "latin")
            ys += [y for c in cs for _, y, _ in c]
            Ru = S._union(cs)
            # 다른 획에 붙은 획 끝을 엔진이 밀어도 되는 자리: 그 안은 밖으로 나간 것 · 옆으로 부푼 것으로 치지 않는다
            zones = S.push_zones(found, g["reach"].get((w, r), B.LEAN), floor=g["allow"][w])
            q = S.compare_unions(U0[w], Ru, g["allow"][w], g["stems"][w], r / 100, S.WIN * r / 100, cache, zones=zones)
            # 새 홈에서 '옮겨 간 구석'(둥근 머리가 다른 획과 만나는 자리로 옮겨 간 두 획의 구석)은 빼고 따로 센다
            fresh = [c for c in q["notch"] if not c.get("moved")]
            e = {"sharp": len(q["sharp"]), "under": len(q["under"]), "notch": len(fresh), "moved": len(q["notch"]) - len(fresh),
                 "flat": sum(1 for c in q["flat"] if c["side"] >= 1), "stub": sum(1 for c in q["flat"] if c["side"] < 1), "ends": q["ends"],
                 "merged": q["merged"], "split": q["split"], "holes": q["holes"],
                 "spike": round(q["spike"]), "rem": round(q["removed"] / q["area"], 4) if q["area"] else 0,
                 "add": round(q["added"] / q["area"], 4) if q["area"] else 0}
            # 대조 방법(원이 닿지 않는 모서리)과 서로 견준다: 한쪽에만 있는 것을 적는다
            rc = S.reach_corners(Ru, r / 100)
            deep = [c for c in rc if not c["seam"] and c["a"] >= S.REACH_MIN * (r / 100) ** 2]
            only = [c for c in deep if not any(math.hypot(c["x"] - s["x"], c["y"] - s["y"]) <= PAIR for s in q["sharp"])]
            lone = [s for s in q["sharp"] if not any(math.hypot(c["x"] - s["x"], c["y"] - s["y"]) <= PAIR for c in rc)]
            e.update(reach=len(deep), reach_only=len(only), sharp_only=len(lone))
            if only:
                e["reach_at"] = [(c["x"], c["y"], c["a"]) for c in only[:6]]
            if lone:
                e["lone_deg"] = max(s["deg"] for s in lone)
            if r == 100:   # 옆으로 부푼 곳(혹·곤봉 모양): 12단위 넘게 나간 것과 6-12단위 나간 것을 나눠 센다
                bl = S.bulges(U0[w], Ru, g["stems"][w], g["allow"][w], cache, zones=zones)
                big = sorted((c for c in bl if c["d"] >= 12), key=lambda c: -c["a"])
                e.update(bulge=len(big), bulge6=sum(1 for c in bl if c["d"] == 6))
                if big:
                    e["bulge_at"] = [(c["x"], c["y"], c["a"], c["d"]) for c in big[:6]]
                # 다른 획에 붙은 획 끝이 둥근 머리인가(둥글리기 코드와 무관하게 결과 모양만 잰다)
                att = S.attached_ends(cs0, ends, Ru, g["stems"][w]) if ends else []
                if att:
                    e["att"] = {k: sum(1 for c in att if c["kind"] == k) for k in ATT_KINDS if any(c["kind"] == k for c in att)}
                    off = [c for c in att if c["kind"] in ("flat", "pinch")]
                    if off:
                        e["att_at"] = [(c["x"], c["y"], c["kind"], c["turn"], c["want"]) for c in off[:6]]
                own = S.own_corners(cs)
                if own:
                    e.update(own=len(own), own_at=[(c["x"], c["y"], c["deg"]) for c in sorted(own, key=lambda c: -c["deg"])[:6]])
            steps = sorted((n for n in S.nicks(Ru) if n[2] >= NICK_SEEN), key=lambda n: -n[2])
            if steps:
                e.update(nick=len(steps), nick_at=[(round(x, 1), round(y, 1), round(d, 2)) for x, y, d in steps[:6]])
            if q["sharp"]:
                e["sharp_at"] = [(c["x"], c["y"], c["deg"]) for c in q["sharp"][:6]]
            if q["under"]:
                e["under_at"] = [(c["x"], c["y"], c["t"], c["got"]) for c in q["under"][:6]]
            if fresh:
                e["notch_at"] = [(c["x"], c["y"], c["deg"]) for c in fresh[:6]]
            if q["flat"]:
                e["flat_at"] = [(c["x"], c["y"], c["c"], c["flat"], c["side"]) for c in sorted(q["flat"], key=lambda c: -c["side"])[:6]]
            res[f"{w}:{r}"] = e
    out["round"] = res
    out["y"] = (round(min(ys)), round(max(ys))) if ys else (0, 0)
    return out


def check_both(item):
    """다른 시각 크기에서 보면서 기본 시각 크기에서도 함께 본다. worse: {굵기:둥근 정도: {무엇: (기본 시각 크기, 이 시각 크기)}}: 늘어난 것만.
    귀퉁이와 홈은 꺾인 각의 문턱(SHARP_DEG)으로 세므로, 문턱을 EDGE도 안에서 넘은 것만 늘었거나 기본 시각 크기에서도 가까운 굵기(NEARBY)에서 그만큼 걸리는 것(원본이 끝을 좁게 자른 Ϟ)은 상한 것이 아니다."""
    def plain(weights):
        there = _W["default"], _W["weights"]
        try:
            _W["default"], _W["weights"] = _W["plain"], weights
            return check_glyph(item)["round"]
        finally:
            _W["default"], _W["weights"] = there

    was, out = plain(_W["weights"]), check_glyph(item)
    clear = lambda e, q: sum(abs(c[2]) > S.SHARP_DEG + EDGE for c in e.get(q + "_at", ())) if q in ("sharp", "notch") else e.get(q, 0)      # noqa: E731
    worse = {k: {q: (was[k].get(q, 0), e.get(q, 0)) for q in WORSE if min(e.get(q, 0), clear(e, q)) > was[k].get(q, 0)} for k, e in out["round"].items()}
    for k in [k for k, v in worse.items() if {"sharp", "notch"} & set(v)]:
        w = int(k.split(":")[0])
        near = plain(tuple(v for v in sorted({w, *(w + d for d in NEARBY)}) if v in _W["near"]))
        worse[k] = {q: v for q, v in worse[k].items() if q not in ("sharp", "notch") or v[1] > max(e.get(q, 0) for e in near.values())}
    out["worse"] = {k: v for k, v in worse.items() if v}
    return out


def stems_of(built, default, weights=WEIGHTS, group="hangul"):
    """굵기별 기준 획 두께: 만든 글꼴의 'ㅣ'(U+3163)를 글자 높이 절반에서, 라틴 크기의 묶음은 'l'을 소문자 높이 절반에서 가로로 잰다."""
    out = {}
    if group == "latin":
        return {w: B.stem_l(built, {**default, "wght": w, "ROND": 0}) for w in sorted(set(weights) | set(B.MASTER_WEIGHTS))}
    name = built.getBestCmap()[0x3163]
    for w in sorted(set(weights) | set(B.MASTER_WEIGHTS)):
        polys = [_flatten(c) for c in B._contours(built, name, {**default, "wght": w, "ROND": 0})]
        ys = [p[1] for poly in polys for p in poly]
        out[w] = max(b - a for a, b in scan(polys, (min(ys) + max(ys)) / 2 + 0.37))
    return out


def fit_reference(built, default, items):
    """Noto Sans KR 좌표 → 만든 글꼴 좌표(크기 s, 자리 dx·dy). 한자 300자의 테두리 상자 중앙값으로 구한다."""
    if not NOTO_KR.exists():
        raise SystemExit("한자가 맞는 글자인지 견줄 Noto Sans KR이 없다: .venv/bin/python -I scripts/fetch_sources.py --only notosanskr로 받는다")
    noto = TTFont(NOTO_KR)
    ncm = noto.getBestCmap()
    han = [it for it in items if it[4] == "han" and len(it[3]) == 1 and 0x4E00 <= it[3][0] <= 0x9FFF and it[3][0] in ncm]
    step = max(1, len(han) // 300)
    gb, gn = built.getGlyphSet(location={**default, "wght": 400, "ROND": 0}, normalized=False), noto.getGlyphSet(location={"wght": 400})
    ss, dxs, dys = [], [], []

    def box(cs):
        pts = [p for c in cs for p in _flatten(c)]
        return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)

    for it in han[::step]:
        a, b = B._contours(built, it[0], gb), B._contours(noto, ncm[it[3][0]], gn)
        if not a or not b:
            continue
        A, Bb = box(a), box(b)
        if Bb[2] - Bb[0] < 300 or Bb[3] - Bb[1] < 300:
            continue
        s = ((A[2] - A[0]) / (Bb[2] - Bb[0]) + (A[3] - A[1]) / (Bb[3] - Bb[1])) / 2
        ss.append(s)
        dxs.append((A[0] + A[2]) / 2 - s * (Bb[0] + Bb[2]) / 2)
        dys.append((A[1] + A[3]) / 2 - s * (Bb[1] + Bb[3]) / 2)
    return (statistics.median(ss), statistics.median(dxs), statistics.median(dys)), ncm, len(ss)


def fit_reference2(built, default, items):
    """Hiragino Sans 좌표 → 만든 글꼴 좌표. 한자 300자의 테두리 상자 중앙값으로 구한다. 글꼴이 없으면 None."""
    if not HIRAGINO.exists():
        return None, 0
    hira = TTFont(HIRAGINO, fontNumber=0)
    hcm, hgs = hira.getBestCmap(), hira.getGlyphSet()
    han = [it for it in items if it[4] == "han" and len(it[3]) == 1 and 0x4E00 <= it[3][0] <= 0x9FFF and it[3][0] in hcm]
    gb = built.getGlyphSet(location={**default, "wght": 400, "ROND": 0}, normalized=False)
    ss, pairs = [], []

    def box(paths):
        xs, ys = [q[0] / S.SC for p in paths for q in p], [q[1] / S.SC for p in paths for q in p]
        return min(xs), min(ys), max(xs), max(ys)

    for it in han[:: max(1, len(han) // 300)]:
        A, H = S._union(B._contours(built, it[0], gb)), _hira(hgs, hcm[it[3][0]], 1.0, 0.0, 0.0)
        if not A or not H:
            continue
        a, h = box(A), box(H)
        if h[2] - h[0] < 300 or h[3] - h[1] < 300:
            continue
        ss.append(((a[2] - a[0]) / (h[2] - h[0]) + (a[3] - a[1]) / (h[3] - h[1])) / 2)
        pairs.append((a, h))
    k = statistics.median(ss)
    return (k, statistics.median((a[0] + a[2]) / 2 - k * (h[0] + h[2]) / 2 for a, h in pairs),
            statistics.median((a[1] + a[3]) / 2 - k * (h[1] + h[3]) / 2 for a, h in pairs)), len(ss)


def summarize(results, meta):
    n = len(results)
    print(f"대상 {n:,}자(글리프) · 코드 포인트 {sum(len(r['cps']) for r in results):,}개")
    bad = [r for r in results if r["cmap_bad"]]
    wd = [r for r in results if r["width_diff"] > 0]
    if meta["opsz"]:
        print(f"시각 크기 {meta['opsz']:g}에서, 시각 크기를 따르는 글자만 본다(따르지 않는 {meta['still']:,}자는 기본 시각 크기와 모양이 같다): 원본과 견주는 것(폭 · 둥근 정도 0의 모양)은 기본 시각 크기에서만 한다")
    print(f"1. 들어 있는가: cmap에 없거나 다른 글리프를 가리키는 글자 {len(bad)}자, 폭이 원본 × 크기 비율과 다른 글자 {len(wd)}자")
    print("2. 원본 그대로인가(둥근 정도 0, 굵기별: 0.75 이내 / 1.5 이내 / 3 이내 / 3 초과)")
    for w in B.SAMPLE_WEIGHTS if not meta["opsz"] else ():
        own = [r for r in results if not r["traded"]]
        cnt = [sum(1 for r in own if r["same"][w] == d) for d in TIERS] + [sum(1 for r in own if r["same"][w] is None)]
        over = sorted(((r["far"][w], r["char"]) for r in own if r["same"][w] is None), reverse=True)
        print(f"   굵기 {w}: {cnt[0]:,} / {cnt[1]:,} / {cnt[2]:,} / {cnt[3]:,}" + (f"  3 초과: {' '.join(f'{c}{d:g}' for d, c in over[:12])}" if over else ""))
    moved = far_off(results)
    print(f"   원본에서 {B.CLEAN_MAX:g}단위 넘게 벗어난 글자(다듬기가 획을 옮긴 것: 0이어야 한다) {len(moved)}자"
          + (": " + " ".join(f"{c}{d:g}" for d, c in moved[:30]) if moved else ""))
    healed = sorted(((max(r["far"].values()), r["char"]) for r in results if r["far"] and not r["traded"]), reverse=True)
    if healed:
        print(f"   원본의 윤곽을 다듬어 3단위 넘게 달라진 글자 {len(healed):,}자(가장 먼 굵기에서): " + " ".join(f"{c}{d:g}" for d, c in healed[:120]))
    traded = sorted(((max(r["far"].values(), default=0), r["char"]) for r in results if r["traded"]), reverse=True)
    if traded:
        print(f"   Allo의 모양으로 바꾼 도형 · 표식이 든 글자 {len(traded)}자는 위에서 뺐다. 원본에서 가장 멀리 벗어난 것: " + " ".join(f"{c}{d:g}" for d, c in traded[:8]))
    refs = [(v, r["char"], c) for r in results for c, v in r.get("ref", {}).items()]
    if refs:
        vals = sorted(v for v, _, _ in refs)
        diff = sorted(((v, r["char"], c, r["ref_nfkc"].get(c)) for r in results for c, v in r.get("ref_blob", {}).items() if v), reverse=True)
        radical = [t for t in diff if t[3] == 0]
        rest = [t for t in diff if t[3] != 0]
        none = sum(1 for r in results if r["kind"] == "han" for c in r["cps"] if c not in r["ref"])
        print(f"3. 그 글자가 맞는가(Noto Sans KR과 견줌): 견준 코드 포인트 {len(refs):,}개, 어긋난 넓이 ÷ 글자 넓이 중앙값 {vals[len(vals) // 2]:.3f} · "
              f"99% {vals[int(len(vals) * 0.99)]:.3f}. 가는 조각({REF_OPEN:g}단위 미만)을 걷어 내고도 남는 덩어리가 있는 것(꼴이 다름) {len(diff)}개")
        if radical:
            print(f"   그 가운데 대응 한자(NFKC)의 기준 꼴과는 같은 부수 {len(radical)}개: " + " ".join(f"{chr(c)}(U+{c:04X})" for _, _, c, _ in radical))
        if rest:
            print(f"   남는 것 {len(rest)}개: " + " ".join(f"{chr(c)}(U+{c:04X} {v:,})" for v, _, c, _ in rest[:30]))
        r2 = sorted(((v, c) for r in results for c, v in r.get("ref2", {}).items()), reverse=True)
        if r2:
            v2 = sorted(v for v, _ in r2)
            far2 = [t for t in r2 if t[0] > REF2_BAD]
            print(f"   Noto Sans KR에 없는 {none:,}개 가운데 {len(r2):,}개는 Hiragino Sans와 견줌(엉뚱한 글자만 잡는 거친 검사): 덮이지 않는 넓이 비율 "
                  f"중앙값 {v2[len(v2) // 2]:.3f} · 99% {v2[int(len(v2) * 0.99)]:.3f} · 최대 {v2[-1]:.3f}, {REF2_BAD} 넘는 것 {len(far2)}개"
                  + (": " + " ".join(f"{chr(c)}(U+{c:04X} {v:.2f})" for v, c in far2[:20]) if far2 else ""))
            left = [c for r in results if r["kind"] == "han" for c in r["cps"] if c not in r["ref"] and c not in r["ref2"]]
            if left:
                print(f"   두 기준 어디에도 없는 것 {len(left)}개: " + " ".join(f"{chr(c)}(U+{c:04X})" for c in left[:20]))
        else:
            print(f"   Noto Sans KR에 없어 못 견준 것 {none:,}개(둘째 기준 글꼴 없음)")
    weights, ronds = meta["weights"], meta["ronds"]
    print("4. 둥글린 모양(글꼴에서 꺼낸 테두리): 곳(글자 수)")
    keys = lambda rd: ("sharp", "under", "notch", "flat") if rd == 100 else ("sharp", "under", "notch")  # noqa: E731
    print("   굵기: " + " | ".join(f"둥근 정도 {rd} 뾰족·덜 둥긂·새 홈" + ("·평평한 획 끝" if rd == 100 else "") for rd in ronds)
          + " | 붙음·끊김·구멍(글자 수) | 옆 변이 짧은 평평한 끝 ÷ 획 끝 수(둥근 정도 100, 참고) | 옆으로 부푼 곳: 12단위 초과(글자 수) · 6-12단위(둥근 정도 100)")
    bulge = [0, 0, set()]
    tot = {(rd, key): [0, 0] for rd in ronds for key in ("sharp", "under", "notch", "flat")}
    stubs = ends = 0
    topo = {key: set() for key in ("merged", "split", "holes")}
    for w in weights:
        cols = []
        for rd in ronds:
            k, part = f"{w}:{rd}", []
            for key in keys(rd):
                v, g = sum(r["round"][k][key] for r in results), sum(1 for r in results if r["round"][k][key])
                tot[(rd, key)][0] += v
                tot[(rd, key)][1] += g
                part.append(f"{v:,}({g:,})")
            cols.append("·".join(part))
        tp = []
        for key in ("merged", "split", "holes"):
            hit = {r["char"] for r in results if any(r["round"][f"{w}:{rd}"][key] for rd in ronds)}
            topo[key] |= hit
            tp.append(str(len(hit)))
        st = sum(r["round"][f"{w}:100"]["stub"] for r in results) if 100 in ronds else 0
        en = sum(r["round"][f"{w}:100"]["ends"] for r in results) if 100 in ronds else 0
        stubs, ends = stubs + st, ends + en
        bg = [(r["char"], r["round"][f"{w}:100"]) for r in results] if 100 in ronds else []
        b12, b6 = sum(e.get("bulge", 0) for _, e in bg), sum(e.get("bulge6", 0) for _, e in bg)
        bch = {c for c, e in bg if e.get("bulge")}
        bulge[0] += b12
        bulge[1] += b6
        bulge[2] |= bch
        print(f"   {w:>4}: " + " | ".join(cols) + " | " + "·".join(tp) + f" | {st:,} ÷ {en:,} | {b12:,}({len(bch):,}) · {b6:,}")
    print("   합계: " + " | ".join("·".join(f"{tot[(rd, key)][0]:,}" for key in keys(rd)) for rd in ronds) + f" | 옆 변이 짧은 것 {stubs:,} ÷ 획 끝 {ends:,}"
          + " | 어느 굵기에서든 붙은 글자 " + f"{len(topo['merged']):,}자 · 끊긴 글자 {len(topo['split']):,}자 · 구멍 수가 달라진 글자 {len(topo['holes']):,}자")
    print(f"   옆으로 부푼 곳(둥근 정도 100, 모든 굵기 합): 12단위 초과 {bulge[0]:,}곳(어느 굵기에서든 있는 글자 {len(bulge[2]):,}자) · 6-12단위 {bulge[1]:,}곳")
    steps = {rd: [(r["char"], k, e) for r in results for k, e in r["round"].items() if k.endswith(f":{rd}") and e.get("nick")] for rd in ronds}
    print(f"   작은 턱(크기 {NICK_SEEN} 이상: 이어지는 변에서 1단위 계단, 모든 굵기 합): "
          + " · ".join(f"둥근 정도 {rd} {sum(e['nick'] for _, _, e in v):,}곳({len({c for c, _, _ in v}):,}자)" for rd, v in steps.items())
          + "".join(f": 가장 큰 것 {d:g}({c} {k})" for d, c, k in [max(((e["nick_at"][0][2], c, k) for v in steps.values() for c, k, e in v), default=(0, "", ""))] if d))
    print("   새 홈에 넣지 않은 '옮겨 간 구석'(둥근 머리가 다른 획과 만나는 자리): "
          + " · ".join(f"둥근 정도 {rd} {sum(r['round'][f'{w}:{rd}'].get('moved', 0) for r in results for w in weights):,}곳" for rd in ronds))
    if 100 in ronds:
        att = {k: 0 for k in ATT_KINDS}
        chars = set()
        print("   다른 획에 붙은 획 끝(둥근 정도 100): 굵기: " + " · ".join(ATT_LABEL[k] for k in ATT_KINDS))
        for w in weights:
            row = {k: sum(r["round"][f"{w}:100"].get("att", {}).get(k, 0) for r in results) for k in ATT_KINDS}
            chars |= {r["char"] for r in results if any(r["round"][f"{w}:100"].get("att", {}).get(k) for k in ("flat", "pinch"))}
            for k in ATT_KINDS:
                att[k] += row[k]
            if w % 100 == 0:
                print(f"   {w:>4}: " + " · ".join(f"{row[k]:,}" for k in ATT_KINDS))
        total = sum(att.values())
        print(f"   합계 {total:,}곳: " + " · ".join(f"{ATT_LABEL[k]} {att[k]:,}" for k in ATT_KINDS)
              + f": 평평·눌림이 어느 굵기에서든 있는 글자 {len(chars):,}자")
        own = {}
        for r in results:
            for w in weights:
                for x, y, deg in r["round"][f"{w}:100"].get("own_at", []):
                    if deg > own.get(r["char"], (0,))[0]:
                        own[r["char"]] = (deg, w, x, y)
        print(f"   획마다 보는 각진 귀퉁이(둥근 정도 100: 눈으로 볼 후보): {sum(r['round'][f'{w}:100'].get('own', 0) for r in results for w in weights):,}곳({len(own):,}자)"
              + "".join(f" {c}({w} {x:.0f},{y:.0f} {deg:.0f}°)" for c, (deg, w, x, y) in sorted(own.items(), key=lambda t: -t[1][0])[:40]))
    for key, title in (("merged", "붙음"), ("split", "끊김"), ("holes", "구멍")):
        if topo[key]:
            print(f"   {title}: " + "".join(sorted(topo[key])[:60]))
    for rd in ronds:
        es = [(r["char"], k, e) for r in results for k, e in r["round"].items() if k.endswith(f":{rd}")]
        deep, only, lone = sum(e["reach"] for _, _, e in es), sum(e["reach_only"] for _, _, e in es), sum(e["sharp_only"] for _, _, e in es)
        sharp = sum(e["sharp"] for _, _, e in es)
        chars = sorted({c for c, _, e in es if e["reach_only"]})
        degs = sorted(e["lone_deg"] for _, _, e in es if e.get("lone_deg"))
        print(f"   대조(둥근 정도 {rd}, 반지름 {S.REACH_R * rd / 100:g}인 원이 닿지 않는 깊은 모서리): {deep:,}곳: 뾰족한 모서리 {sharp:,}곳과 견줘, "
              f"원 검사에만 있는 것 {only:,}곳({len(chars):,}자{' ' + ''.join(chars[:40]) if chars else ''}), "
              f"따라가기 검사에만 있는 것 {lone:,}곳" + (f"(꺾인 각 최대 {degs[-1]:.0f}°·중앙값 {degs[len(degs) // 2]:.0f}°)" if degs else ""))
    sp = sorted({r["char"] for r in results if any(e["spike"] > 40 for e in r["round"].values())})
    rem = sorted(e["rem"] for r in results for k, e in r["round"].items() if k.endswith(":100"))
    add = sorted(e["add"] for r in results for k, e in r["round"].items() if k.endswith(":100"))
    print(f"   허용 범위 밖으로 나간 글자 {len(sp)}자{(' ' + ''.join(sp[:24])) if sp else ''}, 둥근 정도 100에서 깎인 넓이 중앙값 {rem[len(rem) // 2] * 100:.1f}%·"
          f"최대 {rem[-1] * 100:.1f}%, 더해진 넓이 중앙값 {add[len(add) // 2] * 100:.1f}%·최대 {add[-1] * 100:.1f}%")
    lo, hi = min(r["y"][0] for r in results), max(r["y"][1] for r in results)
    out = tall(results, meta)
    print(f"5. 세로 범위(모든 위치): {lo}…{hi}: hhea {meta['hhea'][0]}…{meta['hhea'][1]}, win −{meta['win_descent']}…{meta['win_ascent']}, win 밖으로 나간 글자 {len(out)}자"
          + (": " + " ".join(f"{r['char']}({B.LABEL[r['kind']].split('(')[0]})" for r in out[:12]) if out else ""))
    if meta["opsz"]:
        rows = worse(results)
        print(f"6. 기본 시각 크기보다 나빠진 글자 {len(rows):,}자" + (": " + " · ".join(f"{c}({t})" for c, t in rows[:60]) if rows else ""))


def worse(results):
    """다른 시각 크기에서 기본 시각 크기보다 나빠진 글자 [(글자, 무엇이 어디서 몇에서 몇으로)]."""
    out = []
    for r in results:
        got = {}
        for k, v in r.get("worse", {}).items():
            for q, (a, b) in v.items():
                got.setdefault(q, []).append(f"{k} {a:g}→{b:g}")
        if got:
            out.append((r["char"], ", ".join(f"{WORSE[q]} {' '.join(v[:3])}" for q, v in got.items())))
    return out


def far_off(results):
    """원본에서 CLEAN_MAX 넘게 벗어난 글자 [(거리, 글자)]."""
    return sorted(((max(r["far"].values()), r["char"]) for r in results if r["far"] and not r["traded"] and max(r["far"].values()) > B.CLEAN_MAX), reverse=True)


def tall(results, meta):
    """어느 위치에서든 win 범위 밖으로 나간 글자."""
    return [r for r in results if r["y"][0] < -meta["win_descent"] or r["y"][1] > meta["win_ascent"]]


def faults(results, meta, asked):
    """있으면 안 되는 것(규칙은 파일 머리말). asked: 검증하려던 글자의 수."""
    show = lambda v: " ".join(v[:12])
    lost, wide, moved = [r["char"] for r in results if r["cmap_bad"]], [r["char"] for r in results if r["width_diff"] > 0], [c for _, c in far_off(results)]
    out = [r["char"] for r in tall(results, meta) if r["kind"] in ("hangul", "han", "bracket")]
    return ([f"검증하지 못한 글자 {asked - len(results)}자"] if len(results) != asked else []) + [
        f"{what} {len(v)}자({show(v)})" for what, v in (("cmap에 없거나 다른 글리프로 간 글자", lost), ("폭이 다른 글자", wide), (f"원본에서 {B.CLEAN_MAX:g}단위 넘게 벗어난 글자", moved),
                                                        ("win 범위 밖으로 나간 한글 · 한자 · 괄호", out), ("기본 시각 크기보다 나빠진 글자", [c for c, _ in worse(results)])) if v]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", default="han", choices=["all", *B.LABEL])
    ap.add_argument("--font", default=str(B.OUT), help="검증할 글꼴 파일")
    ap.add_argument("--json", default="", help="글자별 결과를 적을 파일(기본 build/allo/verify/<kind>.json)")
    ap.add_argument("--limit", type=int, default=0, help="고르게 이만큼만(도구 시험용)")
    ap.add_argument("--chars", default="", help="이 글자들만(고친 뒤 다시 볼 때)")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--step", type=int, default=25, help="둥글린 모양을 보는 굵기 간격(100부터)")
    ap.add_argument("--ronds", default="50,100", help="둥글린 모양을 보는 둥근 정도")
    ap.add_argument("--opsz", type=float, default=0, help="둥글린 모양을 이 시각 크기에서 본다(없으면 기본값 14). 원본과는 견주지 않는다")
    a = ap.parse_args()
    t0 = time.time()
    weights = tuple(range(100, 901, a.step))
    ronds = tuple(int(v) for v in a.ronds.split(","))
    built = B.lean(TTFont(a.font))
    ctx = B.prepare()
    default, still = {**ctx["default"], **({"opsz": a.opsz} if a.opsz else {})}, 0
    items = [it for it in ctx["items"] if a.kind in ("all", it[4])]
    if a.chars:
        want = {ord(c) for c in a.chars}
        items = [it for it in ctx["items"] if want & set(it[3])]
    if a.limit and len(items) > a.limit:
        items = items[:: max(1, len(items) // a.limit)][: a.limit]
    thin = built.getGlyphSet(location={**default, "wght": min(B.MASTER_WEIGHTS), "ROND": 0}, normalized=False)
    if a.opsz:      # 시각 크기를 따르지 않는 그림은 기본 시각 크기의 검증이 이미 보았다
        at = [[built.getGlyphSet(location={**d, "wght": w, "ROND": r}, normalized=False) for w in B.MASTER_WEIGHTS for r in (0, 50, 100)] for d in (ctx["default"], default)]
        moves = [it for it in items if any(B._contours(built, it[0], p) != B._contours(built, it[0], q) for p, q in zip(*at))]
        items, still = moves, len(items) - len(moves)
    parts = lambda it: B.extra_glyphs.PARTS if it[4] in ("wide", "latin") and it[0] in thin and B.extra_glyphs.on_black(B.extra_glyphs.Gauge.contours(thin, it[0])[0]) else ("",)  # noqa: E731
    items = [(it[0] + part, *it[1:]) for it in items for part in parts(it)]
    near = tuple(w for w in WEIGHTS if any(w == v or w - v in NEARBY for v in weights)) if a.opsz else weights      # 기본 시각 크기에서 가까운 굵기까지 견줄 때 쓴다
    rule, groups = B.rule_at(ctx["rule"], near), {}
    # reach: 붙은 획 끝을 미는 한도 ÷ 머리 반지름(잰 둥근 정도에서만: 그 밖의 둥근 정도는 check_glyph가 엔진의 LEAN을 그대로 쓴다)
    for grp in sorted({group_of(it[1]) for it in items}):
        st = stems_of(built, default, near, grp)
        groups[grp] = {"stems": st, "allow": {w: B.allow_out(rule, st, w) for w in near},
                       "reach": {(w, r): B.push_reach(rule, w, r) for w in near for r in ronds if r in rule["term"][w]}}
    fit, ncm, nfit, fit2 = (None, {}, 0, None)
    if any(it[4] == "han" for it in items) and not a.opsz:
        have = set(built.getGlyphOrder())                  # 글자를 일부만 담은 시험 글꼴에서도 있는 한자로 맞춘다
        whole = [it for it in ctx["items"] if it[0] in have]
        fit, ncm, nfit = fit_reference(built, default, whole)
        print(f"기준 글꼴 맞춤: 크기 {fit[0]:.4f} · 가로 {fit[1]:.1f} · 세로 {fit[2]:.1f} (한자 {nfit}자)")
        fit2, nfit2 = fit_reference2(built, default, whole)
        if fit2:
            print(f"둘째 기준(Hiragino Sans W3) 맞춤: 크기 {fit2[0]:.4f} · 가로 {fit2[1]:.1f} · 세로 {fit2[2]:.1f} (한자 {nfit2}자)")
    os2, hhea = built["OS/2"], built["hhea"]
    meta = {"font": str(Path(a.font).resolve().relative_to(ROOT)) if str(Path(a.font).resolve()).startswith(str(ROOT)) else a.font,
            "revision": built["head"].fontRevision, "opsz": a.opsz, "still": still, "weights": weights, "ronds": ronds, "tiers": TIERS, "fit": fit, "fit2": fit2,
            "stems": {k: v["stems"] for k, v in groups.items()}, "hhea": (hhea.descent, hhea.ascent), "win_ascent": os2.usWinAscent, "win_descent": os2.usWinDescent}
    flat = [it for it in ctx["items"] if it[4] in ("wide", "latin") and it[0] in {i[0].partition("#")[0] for i in items}]
    traded = set(B.extra_glyphs.Solids(ctx["allo"], ctx["plan"]).find(flat, B.extract_all({**ctx, "items": flat})[0], ctx["maps"])) | {it[0] for it in flat if it[2] in ctx["plan"].carved} if flat else set()
    wctx = {"home": not a.opsz, "plain": ctx["default"], "traded": traded, "carved": {it[0]: ctx["plan"].carved[it[2]][0] for it in flat if it[2] in ctx["plan"].carved}, "stands": dict(ctx["plan"].stands), "default": default, "maps": ctx["maps"], "groups": groups, "fit": fit, "fit2": fit2, "ncmap": ncm,
            "cmap": built.getBestCmap(), "weights": weights, "near": set(near), "ronds": ronds}
    for k, v in groups.items():
        print(f"기준 획 두께({'라틴 크기: l' if k == 'latin' else '한글 크기: ㅣ'}): " + ", ".join(f"{w}:{t:.0f}" for w, t in v["stems"].items()))
    results, step, check = [], max(100 if a.opsz else 500, len(items) // 20), check_both if a.opsz else check_glyph

    def collect(it):
        # 몇 시간씩 걸리므로 진행을 찍는다(파일로 돌려도 바로 보이게 flush)
        for r in it:
            results.append(r)
            if len(results) % step == 0:
                print(f"  {len(results):,}/{len(items):,}자 ({time.time() - t0:.0f}s)", flush=True)

    if a.jobs <= 1:
        _init(a.font, wctx)
        collect(check(it) for it in items)
    else:
        with Pool(a.jobs, initializer=_init, initargs=(a.font, wctx)) as pool:
            collect(pool.imap(check, items, chunksize=16))
    out = Path(a.json) if a.json else B.OUT_DIR / "verify" / f"{a.kind}{f'-opsz{a.opsz:g}' if a.opsz else ''}.json"      # 요약보다 먼저 적는다: 몇 시간 계산한 결과를 요약에서 잃지 않게
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"meta": meta, "glyphs": results}, ensure_ascii=False) + "\n")
    summarize(results, meta)
    print(f"→ {out} ({len(results):,}자, {time.time() - t0:.0f}s)")
    bad = faults(results, meta, len(items))
    print("검증 실패: " + " / ".join(bad) if bad else "검증 통과")
    whole = set(range(100, 901, 100) if a.opsz else WEIGHTS) <= set(weights) and set(RONDS) <= set(ronds)      # 다른 시각 크기는 글꼴의 점이 바뀌는 굵기(마스터와 그 사이)만 보면 된다
    if Path(a.font).resolve() == B.OUT.resolve() and not a.limit and not a.chars and whole:
        for k in B.LABEL if a.kind == "all" else [a.kind]:
            identity.note_check(f"글자 전체({k}{f', 시각 크기 {a.opsz:g}' if a.opsz else ''})", B.OUT, not bad)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
