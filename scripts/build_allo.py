#!/usr/bin/env python3
"""Allo 가변 글꼴에 Pretendard의 한글 · 한자와 Allo에 없는 글자를 더한 글꼴을 만든다.

    .venv/bin/python -I scripts/build_allo.py          # → build/allo/ (--jobs 4로 약 3시간 50분: 2026-12-12 실측)
    .venv/bin/python -I scripts/build_allo.py --check  # 만든 뒤 검사까지

방식(바이너리 병합: Allo 원본 표는 건드리지 않고 글리프만 덧붙인다):
1. 범위
   - 한글: Pretendard의 한글 음절(U+AC00-D7A3)과 호환 자모(U+3131-318E).
   - CJK 괄호 20자: Pretendard ss05 글리프('.hang', 한글 높이에 맞춘 것)의 윤곽을 기본 글자로 쓴다(ss05가 기본이므로).
   - 한자: Pretendard JP cmap에서 유니코드 Script=Han인 글자 전부. Pretendard JP가 한국어용으로 지정한 자형 대체
     (GSUB locl, script hani·language KOR)를 기본으로 적용한다: 기본이 한국 자형, 일본 자형은 넣지 않는다.
   - 그 밖에 Pretendard에는 있고 Allo에는 없는 글자(기호 · 원문자 · 단위 · 가나 · 전각 · 그리스 문자 · 키릴 문자 · 라틴 확장)와 배열 규칙(OpenType 기능 · 커닝 · 결합 기호의 자리)도
     모두 옮긴다. 무엇을 어떻게 옮기는지는 scripts/extra_glyphs.py와 scripts/extra_layout.py가 정한다. Allo의 글리프와 Allo의 규칙은 바꾸지 않는다.
2. 크기: (Allo 대문자 높이 ÷ Pretendard 대문자 높이) × 0.94(SIZE). 앞의 값은 Pretendard의 한글 : 라틴 비율을 그대로 옮기는 값이고,
   Pretendard의 한글이 라틴에 견줘 살짝 크므로 94%로 줄인다. 폭도 같은 비율로 줄이고, 대문자 높이의 가운데를 중심으로 줄여
   한글과 라틴의 세로 가운데가 맞은 채로 있게 한다(WeightMap.lift).
3. 굵기: 획 두께는 줄이기 전 그대로 둔다. Allo의 굵기마다 Pretendard 라틴 'l'(× 대문자 높이 비율)이 Allo 'l'과 같아지는 굵기의
   한글 세로획 두께를 기준으로 삼고, 줄인 글자가 그 두께가 되는 Pretendard 굵기 p를 쓴다(weight_map). 굵기 900에서는 p가 원본의
   최대 굵기(930)를 넘는다 → 원본의 직선을 그대로 늘려 그린다. 늘릴수록 틈이 좁아지므로 글자마다 획 사이 틈과 속공간이 남는
   데까지만 늘린다(source_reach).
   원본의 가는 마스터와 굵은 마스터에서 두 획의 순서가 뒤바뀐 글자(휺 한 자: ㅠ의 오른쪽 획과 받침 ㅎ의 꼭지)는 바로 이어서 쓴다(rejoin):
   그대로 두면 사이 굵기에서 두 획이 서로 엇갈려 지나간다(결정 2026-12-24).
4. 가변: 주 마스터는 굵기 100·400·900 × 둥근 정도 0·50·100의 아홉 곳이다. 사이는 (쌍)선형 보간.
   - Pretendard 자체가 굵기 45-400-930의 세 마스터 선형 보간이라 각진 모양의 굵기 마스터는 양 끝과 기본이면 된다
     (--check가 사이 굵기 200-800에서 원본 윤곽을 직선으로 이은 자리와의 거리를 잰다).
   - 둥근 정도 0은 각진 Pretendard, 50·100은 scripts/rounding.py가 Allo의 규칙으로 둥글린 모양이다.
     문장 부호(유니코드 일반 범주 P: 더한 글자 가운데는 CJK 괄호 20자)는 글자 전체를 한 획으로 보고 한 묶음으로 둥글린다
     (one_stroke: 결정 2026-12-13). 한글 · 한자는 획 묶음마다 따로 둥글린다.
   - 사이 굵기 마디: 둥글리기는 굵기마다 판단이 달라진다(획이 닿는지, 어느 모서리가 이음매인지). 주 마스터끼리 직선으로 이으면
     사이 굵기에서 획이 끊기거나 홈·덜 둥근 모서리가 생긴다. 그래서 글자마다 굵기 100-900을 50 간격(17곳)으로 한꺼번에 직접 둥글려 보고,
     주 마스터만 이은 모양이 직접 둥글린 모양보다 결함이 많은 굵기를 '마디'로 두어 그 굵기의 직접 둥글린 모양을 보정으로 싣는다
     (glyph_model·pick_knots). 후보 사이 한가운데(25 간격)에서 구조가 깨지면 그 굵기도 후보에 더한다.
     보정은 굵기 축의 삼각형 영역(앞 마디-마디-뒤 마디) 델타 묶음이고, 둥근 정도 0에서는 0이다(각진 모양은 원본 그대로).
     사이 굵기의 위치는 Allo avar를 적용한 정규화 좌표다(wnorm): 글꼴이 실제로 보간하는 자리.
   - 남은 자리 펴기: 그래도 뾰족하거나 덜 둥근 자리가 남은 글자만, 굵기 25 간격 × 둥근 정도 50·100에서 그 자리를 찾아 둘레의 점을 6단위까지 옮겨 편다
     (smooth_left·ease). 걸린 자리가 없는 글자는 점 하나도 바뀌지 않는다.
   - 작은 턱 없애기: 두 획의 겹친 변·곡선은 좌표를 정수로 맞추며 1단위 안팎에서 엇갈려 테두리에 계단을 남긴다. 주 마스터와 마디, 그 사이
     굵기에서 둘레의 점을 1단위(드물게 2~3단위) 옮기거나 긴 변 하나를 통째로 옮겨 없앤다(without_nicks·drop_nicks).
   - 변화량(gvar 델타)은 줄이지 않고 정수 그대로 담는다. 글꼴 파일이 내는 점이 여기서 검사한 점과 같아야 한다(--check의 5번).
   한글 · 한자는 opsz에 반응하지 않는다(뒤로 미룬 결정).
5. 이름 · 판 · 저작권 · 라이선스 표기는 scripts/identity.py가 정본이다.
"""
from __future__ import annotations

import argparse
import copy
import functools
import math
import os
import re
import sys
import time
import traceback
from collections import Counter, UserDict
from multiprocessing import Pool
from pathlib import Path

from fontTools import subset
from fontTools import unicodedata as ud
from fontTools.pens.basePen import NullPen
from fontTools.pens.boundsPen import BoundsPen, ControlBoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from fontTools.ttLib import newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables.O_S_2f_2 import OS2_UNICODE_RANGES
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib import instancer
from fontTools.varLib.models import normalizeValue, piecewiseLinearMap

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import FAMILIES, ROOT, path  # noqa: E402
from catalog import PRETENDARD_JP  # noqa: E402 따로 적는다: 위의 줄은 쌓아 둔 엔진 결과의 열쇠에 든다
from measure import bbox, outline, scan  # noqa: E402
from rounding import ETA, LEAN, _flatten, heal_ends, join_contours, orient, reversed_contours, round_glyph, split_contours  # noqa: E402
import rounding as _rounding  # noqa: E402
from shapecheck import (BULGE_TIERS, HOLE_TURN, REL, SHARP_DEG, STEP_SHARE, WIN, _area, _topo, bare_walks, bulges, end_nodes, nicks, push_zones,  # noqa: E402
                        pushable_ends, sharp_corners, soft_turns, specks, topology,
                        true_corners, true_walks, under_rounded, union_of)
import shapecheck as _shape  # noqa: E402
from shapecheck import compare_unions as _compare_unions  # noqa: E402 아래 compare_unions가 부푼 곳을 더해 감싼다
import extra_glyphs  # noqa: E402
import extra_layout  # noqa: E402
import identity  # noqa: E402
from identity import PS_FAMILY  # noqa: E402
from merge_overlaps import overlapped  # noqa: E402

OUT_DIR = ROOT / "build" / "allo"
OUT = OUT_DIR / f"{PS_FAMILY}[opsz,wght,ROND].ttf"

KR_PATH = path(FAMILIES["pretendard"]["variable"])
JP_PATH = path(f"{PRETENDARD_JP}/public/variable/PretendardJPVariable.ttf")

# 원본 자료의 이름 → 글꼴 파일. kr · jp는 한글 크기로, la · lk는 같은 Pretendard를 라틴 크기로 놓는다(prepare의 maps).
# la의 도형은 Allo의 짝에 크기를 맞추고(WeightMap.fit), lk는 원본의 크기를 지킨다(글자를 둘러싸는 표식 ⃝ · ⃞: 줄이면 글자가 들어가지 않는다)
SOURCES = {"kr": KR_PATH, "jp": JP_PATH, "la": KR_PATH, "lk": KR_PATH}
LABEL = {"hangul": "한글", "bracket": "CJK 괄호", "han": "한자", "wide": "가나 · 전각 · 단위(한글 크기)", "latin": "그리스 · 키릴 · 라틴 확장 · 기호(라틴 크기)"}

HANGUL_RANGES = [(0xAC00, 0xD7A3), (0x3131, 0x318E)]
# Pretendard ss05가 한글 높이에 맞춰 옮기는 CJK 괄호(열고 닫는 10쌍)
CJK_BRACKETS = [0x3008, 0x3009, 0x300A, 0x300B, 0x300C, 0x300D, 0x300E, 0x300F, 0x3010, 0x3011,
                0x3014, 0x3015, 0x3016, 0x3017, 0x3018, 0x3019, 0x301A, 0x301B, 0x2985, 0x2986]
SAMPLE_WEIGHTS = [100, 200, 300, 400, 500, 600, 700, 800, 900]  # 굵기 대응을 재는 곳(ss05 자리·검사에도 쓴다)
MASTER_WEIGHTS = [100, 400, 900]                               # 윤곽 마스터를 두는 굵기(축의 최소·기본·최대)
ROND_MASTERS = [0, 50, 100]                                    # Allo 둥근 정도 축의 최소·기본·최대
SIZE = 0.94         # 더한 글자의 크기: Pretendard의 한글 : 라틴 비율에 곱하는 값(글 'Pretendard의 아쉬운 점'(cho.sh/ko/3A9FCD)이 든 94%: 결정 2026-12-24)
GAP_KEEP = 0.5      # 원본을 최대 굵기 너머로 늘려도 획 사이 틈은 늘리기 전의 이만큼은 남긴다(source_reach)
HOLE_KEEP = 85      # 속공간이 막히는 굵기까지 남기는 여유(원본 굵기 단위): 원본 최대 굵기(930)의 '빠'에 남은 만큼
REACH_STEP = 5      # 늘릴 수 있는 굵기를 찾는 간격(원본 굵기 단위)
SPECK = 60.0        # 이보다 좁은 덩어리 · 속공간(원본 단위²)은 세지 않는다
KNOT_STEP = 50      # 마디 후보 굵기의 간격: 주 마스터 사이를 이 간격으로 직접 둥글려 본다
CANDIDATES = [w for w in range(MASTER_WEIGHTS[0] + KNOT_STEP, MASTER_WEIGHTS[-1], KNOT_STEP) if w not in MASTER_WEIGHTS]
ALL_WEIGHTS = sorted(MASTER_WEIGHTS + CANDIDATES)
MID_NEAR = 40.0     # 후보 사이 굵기의 뾰족한 모서리가 양옆 후보 굵기의 것과 같은 자리로 보는 거리(broken_between)
ZERO_TOL = 1.0      # 마디에서 윤곽 하나의 보정이 모두 이 이하면 그 윤곽은 보정하지 않는다(정수 반올림 차이)



def log(msg):
    print(msg, flush=True)


# ── 굵기 대응 ──
def stem_l(font, loc):
    gs = font.getGlyphSet(location=loc, normalized=False)
    cmap = font.getBestCmap()
    x = bbox(outline(gs, cmap[ord("x")]))[3]
    c = outline(gs, cmap[ord("l")])
    b = bbox(c)
    cx = (b[0] + b[2]) / 2
    s = min(scan(c, x / 2 + 0.37), key=lambda s: abs((s[0] + s[1]) / 2 - cx))
    return s[1] - s[0]


def cap_height(font, loc):
    gs = font.getGlyphSet(location=loc, normalized=False)
    return bbox(outline(gs, font.getBestCmap()[ord("H")]))[3]


class WeightMap(dict):
    """{Allo 굵기: (원본 굵기, 그때 한글 'ㅣ'의 두께(글꼴 단위), 비고)}와 원본을 우리 글꼴에 놓는 값.
    scale: 크기 비율. lift: 줄인 글자를 대문자 가운데에 맞춰 올리는 양(글꼴 단위). norm: Allo 정규화 좌표.
    latin: 라틴 'l'끼리 두께가 같아지는 원본 굵기: 크기를 줄이기 전에 쓰던 굵기다(획 두께의 기준 · 늘리기의 출발점 · ss05 부호의 자리).
    squeeze: 원본의 최대 굵기를 넘겨 다 늘린 글자의 가로를 줄이는 비율(tighten).
    fit: 글리프마다 따로 놓는 것 {원본 글리프: {굵기 마스터: (원본 굵기, 크기 비율, 가로 옮김, 세로 옮김, 폭)}}: Allo의 도형과 짝이 되는 새 도형(extra_glyphs.shape_fits).
    rise: 점마다 옮기는 것 {원본 글리프: {굵기 마스터: [(가로, 세로) …]}}(원본 단위): 위아래로 뻗은 획의 끝을 Allo의 높이로(extra_glyphs.reach_fits).
    stems: 굵기 마스터의 기준 획 두께(글꼴 단위): 둥글리기의 길이 기준. 한글 크기는 한글 'ㅣ', 라틴 크기는 Allo의 'l'(extract_all이 채운다)."""
    scale = 1.0
    lift = 0
    squeeze = 0.0
    fit = {}
    rise = {}
    stems = None

    def tighten(self, p, limit):
        """원본 굵기 p까지 늘린 글자의 가로 비율. 원본의 최대(limit)를 넘기면 획이 글자 양옆으로도 자라 옆 글자와의 틈이 좁아진다 →
        자란 만큼 가로를 줄인다. 폭(전진 폭)은 그대로 두어, 굵기를 바꿔도 한글 · 한자의 줄이 밀리지 않는다(원본의 성질)."""
        top = self[MASTER_WEIGHTS[-1]][0]
        return 1 - self.squeeze * (p - limit) / (top - limit) if p > limit else 1.0

    def ordered(self):
        """굵기 순서로 다시 담은 것."""
        out = WeightMap({w: self[w] for w in sorted(self)})
        out.__dict__.update(self.__dict__)
        return out


def common_syllable(c):
    """흔히 쓰는 한글 음절인가: KS X 1001 완성형 2,350자(EUC-KR에서 두 바이트로 적는 음절)."""
    return 0xAC00 <= c <= 0xD7A3 and len(chr(c).encode("euc_kr")) == 2


def stem_bar(pret, p):
    """원본 굵기 p의 한글 세로획 두께(원본 단위): 'ㅣ'(U+3163) 글자 높이 절반의 가로 주사선."""
    c = outline(pret.getGlyphSet(location={"wght": p}, normalized=False), pret.getBestCmap()[0x3163])
    b = bbox(c)
    return max(e - s for s, e in scan(c, (b[1] + b[3]) / 2 + 0.37))


def weight_map(allo, pret, allo_loc):
    """Allo 굵기 → 원본 굵기(WeightMap). 획 두께는 크기를 줄이기 전 그대로 둔다: 작아진 글자의 획까지 얇아지면 라틴보다 가벼워진다.
    - 기준 두께: Pretendard 라틴 'l'(× 대문자 높이 비율)이 Allo 'l'과 같아지는 굵기의 한글 'ㅣ'(× 같은 비율).
      단, 라틴 세로획보다 두껍게 하지 않는다(굵기 100에서 한글이 1.11배 두껍던 것).
    - 원본 굵기: 줄인 'ㅣ'가 기준 두께가 되는 곳. 가는 쪽은 원본의 최소 굵기에서 멈추고, 굵은 쪽은 원본의 최대 굵기를 넘을 수 있다.
    - 굵기 마스터 사이는 글꼴이 보간하는 자리(Allo 정규화 좌표의 직선)로 적는다."""
    ax = next(a for a in pret["fvar"].axes if a.axisTag == "wght")
    cap = cap_height(allo, allo_loc) / cap_height(pret, {"wght": ax.defaultValue})
    out = WeightMap()
    out.scale = cap * SIZE
    out.lift = round(cap_height(allo, allo_loc) * (1 - SIZE) / 2)
    out.norm = {w: allo_norm(allo, w) for w in SAMPLE_WEIGHTS}
    out.latin = {}
    grid = sorted({*range(int(ax.minValue), int(ax.maxValue) + 1, 5), int(ax.maxValue)})
    pl = [(p, stem_l(pret, {"wght": p}) * cap) for p in grid]
    bars = [(p, stem_bar(pret, p)) for p in (ax.minValue, ax.defaultValue, ax.maxValue)]   # 원본은 이 세 마스터의 직선 보간이다

    def line(table, x):
        """표 [(x, y)]를 직선으로 이은 값. 끝을 넘으면 마지막 직선을 늘린다."""
        k = next((k for k in range(1, len(table)) if x <= table[k][0]), len(table) - 1)
        (x0, y0), (x1, y1) = table[k - 1], table[k]
        return y0 + (x - x0) * (y1 - y0) / (x1 - x0)

    for w in SAMPLE_WEIGHTS:
        want = stem_l(allo, {**allo_loc, "wght": w})
        out.latin[w] = round(min(max(line([(t, p) for p, t in pl], want), ax.minValue), ax.maxValue), 1)
        if w not in MASTER_WEIGHTS:
            continue
        thick = min(line(bars, out.latin[w]) * cap, want)
        p = line([(t, p) for p, t in bars], thick / out.scale)
        note = "원본의 최소에 맞춤" if p < ax.minValue else "원본의 최대를 넘겨 늘림" if p > ax.maxValue else ""
        p = round(max(p, ax.minValue), 1)
        out[w] = (p, round(line(bars, p) * out.scale, 1), note)
    for w in SAMPLE_WEIGHTS:
        if w not in out:
            lo, hi, t = between(out, w)
            out[w] = tuple(round(x + (y - x) * t, 1) for x, y in zip(out[lo][:2], out[hi][:2])) + ("",)
    top = out[MASTER_WEIGHTS[-1]][0]
    if top > ax.maxValue:
        a, b = (ink_width(pret, p) for p in (ax.defaultValue, ax.maxValue))
        out.squeeze = 1 - b / (b + (b - a) * (top - ax.maxValue) / (ax.maxValue - ax.defaultValue))
    return out.ordered()


def latin_map(allo, pret, wmap, allo_loc):
    """라틴 크기로 놓는 글자(그리스 · 키릴 · 라틴 확장 · 기호)의 굵기 대응: 크기는 대문자 높이 비율 그대로(SIZE를 곱하지 않고 올리지도 않는다),
    굵기는 라틴 'l'의 두께가 Allo와 같아지는 원본 굵기다(WeightMap.latin). 둘째 값은 그때 'l'의 두께."""
    out = WeightMap()
    out.scale, out.norm, out.latin = wmap.scale / SIZE, wmap.norm, wmap.latin
    for w in MASTER_WEIGHTS:
        out[w] = (wmap.latin[w], round(stem_l(pret, {"wght": wmap.latin[w]}) * out.scale, 1), "")
    for w in SAMPLE_WEIGHTS:
        if w not in out:
            lo, hi, t = between(out, w)
            out[w] = tuple(round(x + (y - x) * t, 1) for x, y in zip(out[lo][:2], out[hi][:2])) + ("",)
    return out.ordered()


def bracket_fits(allo, pret, wmap, default, items):
    """CJK 괄호(「 · 『 · 《 …)의 굵기: 「의 세로획이 Allo의 [와 같은 두께가 되는 원본 굵기에서 꺼낸다(굵기 100 · 400 · 900에 40 · 157 · 254단위: 100은 원본의 최소 굵기에 맞춘다).
    크기와 자리는 한글과 같다. 한글과 같은 굵기로 두면 굵기 900의 「가 Allo의 괄호 ( · [보다 1.5배 굵어 한 줄에 서지 못한다. Allo는 괄호를 글자보다 가볍게 그린다(l은 398, [는 254).
    반환은 extra_glyphs.shape_fits와 같은 꼴."""
    thick = lambda font, g, at: extra_glyphs.pillar(extra_glyphs.Gauge.contours(font.getGlyphSet(location=at, normalized=False), g)[0])
    ax, single, sets = next(a for a in pret["fvar"].axes if a.axisTag == "wght"), {it[3][0]: it[2] for it in items if it[4] == "bracket"}, {}
    line, out = [(p, thick(pret, single[0x300C], {"wght": p}) * wmap.scale) for p in (ax.minValue, ax.defaultValue, ax.maxValue)], {}
    for w in MASTER_WEIGHTS:
        want = thick(allo, allo.getBestCmap()[ord("[")], {**default, "ROND": 0, "wght": w})
        (p0, t0), (p1, t1) = line[:2] if want <= line[1][1] else line[1:]
        p = round(min(max(p0 + (want - t0) * (p1 - p0) / (t1 - t0), ax.minValue), ax.maxValue), 1)
        sets[w] = p, pret.getGlyphSet(location={"wght": p}, normalized=False)
        log(f"  CJK 괄호의 굵기: Allo {w} ← {p:g} (「의 세로획 {thick(pret, single[0x300C], {'wght': p}) * wmap.scale:.0f} · [의 {want:.0f})")
    for g in single.values():
        out[g] = {w: (p, 1.0, 1.0, 0.0, 0.0, advance(gs, g)) for w, (p, gs) in sets.items()}
    return out


def ink_width(pret, p):
    """원본 굵기 p에서 한글 음절(완성형 2,350자)의 보이는 폭 평균(원본 단위)."""
    gs, cm, xs = pret.getGlyphSet(location={"wght": p}, normalized=False), pret.getBestCmap(), []
    for c in filter(common_syllable, range(0xAC00, 0xD7A4)):
        pen = ControlBoundsPen(gs)
        gs[cm[c]].draw(pen)
        xs.append(pen.bounds[2] - pen.bounds[0])
    return sum(xs) / len(xs)


def between(wmap, w):
    """굵기 w를 끼는 두 굵기 마스터와 그 사이 비율(Allo 정규화 좌표: 글꼴이 실제로 보간하는 비율)."""
    lo = max(m for m in MASTER_WEIGHTS if m <= w)
    hi = min(m for m in MASTER_WEIGHTS if m >= w)
    return lo, hi, (wmap.norm[w] - wmap.norm[lo]) / (wmap.norm[hi] - wmap.norm[lo]) if hi > lo else 0.0


def allo_norm(allo, w):
    """Allo 정규화 좌표(avar 적용)."""
    ax = next(a for a in allo["fvar"].axes if a.axisTag == "wght")
    n = normalizeValue(w, (ax.minValue, ax.defaultValue, ax.maxValue))
    if "avar" in allo:
        n = piecewiseLinearMap(n, allo["avar"].segments["wght"])
    return n


# ── Allo의 둥근 모서리 규칙 ──
class Recent(UserDict):
    """글리프마다의 변화량을 쓸 때 풀고, 최근에 쓴 keep개만 붙들고 있는다(lean)."""

    def __init__(self, lazy, keep):
        super().__init__()
        self.data, self.keep, self.last = lazy.data, keep, {}

    def __getitem__(self, name):
        v = self.last.pop(name, None)
        if v is None:
            v = self.data[name]
            v = v(name) if callable(v) else v
            if len(self.last) >= self.keep:
                del self.last[next(iter(self.last))]
        self.last[name] = v
        return v


def lean(font, keep=2048):
    """읽기만 할 가변 글꼴이 메모리를 적게 쓰게 한다. fontTools는 한 번 푼 변화량(gvar)을 끝까지 붙들고 있어, 글자 전체를 훑으면 4GB 가까이 된다. 반환: font."""
    font["gvar"].variations = Recent(font["gvar"].variations, keep)
    return font


def _contours(font, name, loc):
    """윤곽별 점 목록 [(x, y, on)]. loc은 축 위치(dict)이거나 이미 만든 글리프 묶음(여러 글자를 같은 위치에서 꺼낼 때).
    복합 글리프는 부품을 펼친다(Pretendard JP의 𠮟 = 叱, 한글 높이용 괄호 = 괄호를 22 내린 것)."""
    class P:
        def __init__(self):
            self.cs = []

        def beginPath(self, **k):
            self.cs.append([])

        def endPath(self):
            pass

        def addPoint(self, pt, segmentType=None, **k):
            self.cs[-1].append((pt[0], pt[1], segmentType is not None))

        def addComponent(self, glyphName, transformation, **k):
            sub = P()
            gs[glyphName].drawPoints(sub)
            xx, xy, yx, yy, dx, dy = transformation
            self.cs += [[(xx * x + yx * y + dx, xy * x + yy * y + dy, on) for x, y, on in c] for c in sub.cs]

    p = P()
    gs = font.getGlyphSet(location=loc, normalized=False) if isinstance(loc, dict) else loc
    gs[name].drawPoints(p)
    return p.cs


def _points(font, name, loc):
    return [pt for c in _contours(font, name, loc) for pt in c]


def round_rule(allo, weights=SAMPLE_WEIGHTS):
    """Allo 'L' 왼쪽 아래(이음 모서리)에서 둥근 정도 100의 반지름 ÷ 기둥 두께(k, 굵기별)와 꺾이는 점 위치(q)를 재고,
    'l' 끝에서 획 끝 모양을 잰다."""
    ks, qs = {}, []
    for w in weights:
        loc = {"opsz": 14, "wght": w}
        sharp = _points(allo, "L", {**loc, "ROND": 0})
        rnd = _points(allo, "L", {**loc, "ROND": 100})
        left = min(x for x, y, on in sharp)
        polys = [[(x, y) for x, y, _ in sharp]]
        cap = max(y for x, y, on in sharp)
        stem = min(scan(polys, cap / 2 + 0.37), key=lambda s: s[0])
        stem = stem[1] - stem[0]
        # 둥근 정도 100에서 밑변(y=0) 위의 on 점 중 가장 왼쪽 = 모서리 곡선이 시작하는 접점
        i = min((i for i, (x, y, on) in enumerate(rnd) if on and abs(y) < 0.5), key=lambda i: rnd[i][0])
        r = rnd[i][0] - left
        nxt = rnd[(i + 1) % len(rnd)]
        ks[w] = r / stem
        qs.append((rnd[i][0] - nxt[0]) / r)
    return {"k": ks, "q": sum(qs) / len(qs), "term": terminal_rule(allo, weights)}


def terminal_rule(allo, weights=SAMPLE_WEIGHTS):
    """Allo 'l' 오른쪽 아래 획 끝(둥근 정도 50·100)에서 끝 모양 비율을 잰다. c = 'l' 기둥 두께(끝 변 길이).
    rx: 끝 변 방향 반지름 ÷ c, ry: 옆 변 방향 반지름 ÷ c(넘침 포함), q_cap·q_side: 꺾이는 점 위치, o_bot·o_top: 넘침(단위)."""
    out = {}
    for w in weights:
        loc = {"opsz": 14, "wght": w}
        s0 = _points(allo, "l", {**loc, "ROND": 0})
        xmin, xmax = min(x for x, y, _ in s0), max(x for x, y, _ in s0)
        top0 = max(y for x, y, _ in s0)
        c = xmax - xmin
        out[w] = {}
        for r in ROND_MASTERS:
            if r == 0:
                continue
            pts = _points(allo, "l", {**loc, "ROND": r})
            n = len(pts)
            xm = max(x for x, y, _ in pts)
            ymin, ymax = min(y for x, y, _ in pts), max(y for x, y, _ in pts)
            i = min((i for i, (x, y, on) in enumerate(pts) if on and abs(x - xm) < 1), key=lambda i: pts[i][1])
            A, o1, o2, B = pts[i], pts[(i + 1) % n], pts[(i + 2) % n], pts[(i + 3) % n]
            ry, rx = A[1] - ymin, xm - B[0]
            out[w][r] = {"rx": rx / c, "ry": ry / c, "q_side": (A[1] - o1[1]) / ry, "q_cap": (o2[0] - B[0]) / rx,
                         "o_bot": -ymin, "o_top": ymax - top0}
    return out


def round_params(rule, w, r):
    """굵기 w·둥근 정도 r 마스터의 둥글리기 값(rounding.round_contours의 p). 둥근 정도 0은 둥글리지 않는다."""
    if r == 0:
        return {"amount": 0.0}
    t = rule["term"][w][r]
    return {"amount": r / 100, "k": rule["k"][w], "q_joint": rule["q"],
            "rr": 2 * t["rx"], "elong": t["ry"] / t["rx"], "q_cap": t["q_cap"], "q_side": t["q_side"],
            "o_bot": t["o_bot"], "o_top": t["o_top"]}


# ── 덧붙일 글자 ──
def ss05_rules(pret):
    """Pretendard ss05의 조회(lookup)를 읽는다. 반환: (늘 바꾸는 표, [(문맥 하위 표, 안쪽 바꿈 표)])."""
    gsub = pret["GSUB"].table
    rec = next(fr for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == "ss05")
    single, chains = {}, []
    for li in rec.Feature.LookupListIndex:
        lk = gsub.LookupList.Lookup[li]
        for st in lk.SubTable:
            if lk.LookupType == 1:
                single.update(st.mapping)
            elif lk.LookupType == 6 and st.Format == 3:
                inner = {}
                for r in st.SubstLookupRecord:
                    for st2 in gsub.LookupList.Lookup[r.LookupListIndex].SubTable:
                        inner.update(st2.mapping)
                chains.append((st, inner))
            else:
                raise SystemExit(f"ss05 조회 {li}: 다루지 않는 형식 {lk.LookupType}")
    return single, chains


def ss05_releases(pret, single):
    """Pretendard의 calt에서, ss05(single)로 올린 부호를 소문자 옆에서 도로 내리는 규칙을 읽는다. 반환: ({내리는 부호의 본디 글리프}, [([앞 무리 …], [뒤 무리 …]) …])."""
    gsub, raised, low, rules = pret["GSUB"].table, {v: k for k, v in single.items()}, set(), []
    look = gsub.LookupList.Lookup
    for li in sorted({i for r in gsub.FeatureList.FeatureRecord if r.FeatureTag == "calt" for i in r.Feature.LookupListIndex}):
        for st in (getattr(s, "ExtSubTable", s) for s in look[li].SubTable):
            if type(st).__name__ != "ChainContextSubst" or st.Format != 3:
                continue
            inner = {g: h for r in st.SubstLookupRecord for s in look[r.LookupListIndex].SubTable for g, h in getattr(getattr(s, "ExtSubTable", s), "mapping", {}).items()}
            back = {raised[g] for g in st.InputCoverage[0].glyphs if g in raised and inner.get(g) == raised[g]}
            if back:
                low |= back
                rules.append(([set(c.glyphs) for c in st.BacktrackCoverage], [set(c.glyphs) for c in st.LookAheadCoverage]))
    return low, rules


def korean_han_forms(jp):
    """Pretendard JP가 한국어용으로 지정한 한자 자형 대체: GSUB locl (script hani, language KOR). {기본 글리프: 한국 자형 글리프}"""
    gsub = jp["GSUB"].table
    out = {}
    for sr in gsub.ScriptList.ScriptRecord:
        if sr.ScriptTag != "hani":
            continue
        for ls in sr.Script.LangSysRecord:
            if ls.LangSysTag.strip() != "KOR":
                continue
            for fi in ls.LangSys.FeatureIndex:
                fr = gsub.FeatureList.FeatureRecord[fi]
                if fr.FeatureTag != "locl":
                    continue
                for li in fr.Feature.LookupListIndex:
                    for st in gsub.LookupList.Lookup[li].SubTable:
                        st = getattr(st, "ExtSubTable", st)
                        out.update(getattr(st, "mapping", None) or {})
    return out


def kind_of(c):
    """원본의 그림을 규칙대로 둥글리기만 하는 글자의 갈래(한글 · 한자 · CJK 괄호). 다른 글자는 None. wanted_items의 갈래와 같다."""
    if any(lo <= c <= hi for lo, hi in HANGUL_RANGES):
        return "hangul"
    if c in CJK_BRACKETS:
        return "bracket"
    return "han" if ud.script(chr(c)) == "Hani" or ud.script_extension(chr(c)) == {"Hani"} else None


def wanted_items(kr, jp):
    """덧붙일 글자 [(우리 글리프 이름, 원본 글꼴 "kr"|"jp", 원본 글리프 이름, [코드 포인트…], 분류)]."""
    kcm = kr.getBestCmap()
    items = []
    for lo, hi in HANGUL_RANGES:
        for c in range(lo, hi + 1):
            if c in kcm:
                items.append((kcm[c], "kr", kcm[c], [c], "hangul"))
    single, _ = ss05_rules(kr)
    for c in CJK_BRACKETS:
        g = kcm[c]
        items.append((g, "kr", single.get(g, g), [c], "bracket"))
    if jp is not None:
        jcm = jp.getBestCmap()
        kor = korean_han_forms(jp)
        back = {tgt: src for src, tgt in kor.items()}
        assert len(back) == len(kor), "한국 꼴 글리프 하나에 기본 글리프가 여럿이다"
        owners = {}
        for c, g in jcm.items():
            owners.setdefault(g, []).append(c)
        nfd = lambda c: ud.normalize("NFD", chr(c))
        groups = {}
        for c, g in jcm.items():
            if ud.script(chr(c)) != "Hani" and (c in kcm or ud.script_extension(chr(c)) != {"Hani"}):      # 뒤쪽은 한자와만 쓰는 부호(〆)
                continue
            form = kor.get(g, g)
            if g in back and not any(nfd(c) == nfd(o) for o in owners.get(back[g], [])):
                # 한국 꼴 글리프를 다른 글자가 기본으로 쓰는 자리(부수 7자와 戸): Pretendard JP는 일본 꼴을 기본으로 삼으면서
                # 두 글리프의 윤곽을 맞바꿔 두었다. 그래서 그 글자는 남의 한국 꼴로 나온다(戸가 戶 꼴로).
                # 그 글자에는 맞바꾸기 전의 제 꼴(대체의 출발 글리프)을 준다. 정준 등가인 글자(호환 한자 寧)는 같은 글자라 한국 꼴 그대로다.
                form = back[g]
            groups.setdefault(form, []).append(c)
        han = []
        for src, cps in groups.items():
            cps.sort()
            name = f"uni{cps[0]:04X}" if cps[0] <= 0xFFFF else f"u{cps[0]:05X}"
            han.append((name, "jp", src, cps, "han"))
        han.sort(key=lambda it: it[3][0])
        items += han
    names = [it[0] for it in items]
    assert len(names) == len(set(names)), "글리프 이름이 겹친다"
    return items


_PLAN = []
_SPLITS = []


def opened(file):
    """원본 글꼴을 연다. Pretendard는 통째로 그린 글자 가운데 부품으로 짤 수 있는 것을 나누고(extra_glyphs.splits), 원본이 어긋나게 그린 라틴 크기의 글자를 바로잡아(extra_glyphs.mends) 낸다."""
    if file != KR_PATH:
        return TTFont(file)
    if not _SPLITS:
        _SPLITS.append(extra_glyphs.splits(TTFont(file), TTFont(path(FAMILIES["allo"]["variable"]), lazy=True).getBestCmap()))
        _SPLITS.append(extra_glyphs.mends(extra_glyphs.unpack(TTFont(file), _SPLITS[0])))
    font = TTFont(file)
    for todo in _SPLITS:
        extra_glyphs.unpack(font, todo)
    return font


def extra_plan():
    """더할 글자 전부: (extra_glyphs.Plan, 항목 목록). 항목은 한글 · CJK 괄호 · 한자(wanted_items) 뒤에, Pretendard에는 있고 Allo에 없는
    나머지 글자의 낱그림을 이은 것이다. 부품으로 짜는 글자는 Plan.comps에 있다."""
    if not _PLAN:
        kr, allo = opened(KR_PATH), TTFont(path(FAMILIES["allo"]["variable"]))
        items = wanted_items(kr, TTFont(JP_PATH))
        coded = {c: it[0] for it in items for c in it[3]}
        default = {a.axisTag: a.defaultValue for a in allo["fvar"].axes}
        plan = extra_glyphs.Plan(kr, allo, coded, extra_layout.twins, cap_height(allo, default) / cap_height(kr, {"wght": default["wght"]}) * SIZE)
        plan.layout, single = extra_layout.Layout(plan, allo, coded), ss05_rules(kr)[0]      # 기능이 내는 다른 모양까지 계획에 더한다
        plan.layout.released = {(g, single[g]) for g in ss05_releases(kr, single)[0]}
        _PLAN.append((plan, items + plan.settle().items))
    return _PLAN[0]


def meaning(it):
    """항목이 그리는 글자의 코드 포인트. 코드가 없는 글리프(OpenType 기능이 내는 다른 모양)는 그것이 대신하는 글자다."""
    return it[3] or sorted(extra_plan()[0].stands.get(it[0], ()))


def shown(it):
    """검사 결과에 적을 이름: 글자가 있으면 글자, 없으면 글리프 이름."""
    return chr(it[3][0]) if it[3] else it[0]


def _reach_init(font_path, base, top):
    f = TTFont(font_path)
    ax = next(a for a in f["fvar"].axes if a.axisTag == "wght")
    _CTX["probe"] = [(v, f.getGlyphSet(location={"wght": v}, normalized=False)) for v in (ax.minValue, ax.defaultValue, ax.maxValue)]
    _CTX["reach"] = (base, top)


def _reach_of(names):
    """원본 글리프마다 늘릴 수 있는 굵기. 굵기를 늘려 가며 겹쳐 그린 윤곽을 합친 모양의 덩어리 수와 속공간 수가 달라지는 곳을 찾는다."""
    (_, thin), (a0, ga), (b0, gb) = _CTX["probe"]
    base, top = _CTX["reach"]
    end = max(base + (top - base) / GAP_KEEP, top + HOLE_KEEP)

    def count(A, C, p):
        t = (p - b0) / (b0 - a0)
        ar = [_area([q]) for q in union_of([[(x + (x - u) * t, y + (y - v) * t, on) for (x, y, on), (u, v, _) in zip(c, a)] for c, a in zip(C, A)])]
        sign = 1 if sum(ar) >= 0 else -1
        return sum(1 for v in ar if v * sign > SPECK), sum(1 for v in ar if v * sign < -SPECK)

    out = {}
    for g in names:
        A, C = rejoin(*(_contours(None, g, gs) for gs in (thin, ga, gb)))
        first, touch, hole, p = count(A, C, base), None, None, base
        if count(A, C, end) == first == count(A, C, top):
            continue     # 끝까지 늘려도 그대로인 글자(넷 가운데 셋)
        while p + REACH_STEP <= end and hole is None:
            now = count(A, C, p + REACH_STEP)
            touch = p if touch is None and now != first else touch     # 틈이 있던 마지막 굵기
            hole = p if now[1] < first[1] else None                    # 속공간이 남아 있던 마지막 굵기
            p += REACH_STEP
        lim = min([top] + ([base + (touch - base) * GAP_KEEP] if touch is not None else []) + ([hole - HOLE_KEEP] if hole is not None else []))
        if lim < top:
            out[g] = round(max(lim, base), 1)
    return out


_REACH = {}   # source_reach가 이 프로세스에서 이미 읽은 것


def source_reach(wmap):
    """가장 굵은 마스터에서 글자마다 쓸 원본 굵기 {글꼴 파일 이름: {글리프: 굵기}}: 다 늘려도 되는 글리프는 적지 않는다.
    원본의 최대 굵기를 넘겨 늘리면 획 사이가 좁아진다. 늘리기 전(wmap.latin)에 떨어져 있던 획은 늘린 뒤에도 틈이 GAP_KEEP 넘게 남고,
    속공간은 막히기까지 HOLE_KEEP이 남는 데까지만 늘린다. 획이 빽빽한 글자일수록 획을 조금 가늘게 두는 셈이다.
    글자 전체를 재는 데 2분쯤 걸리므로 잰 값을 적어 두고(build/allo/reach.json), 원본 · 규칙이 같으면 새로 들어온 글자만 잰다."""
    import hashlib
    import inspect
    import json

    w = MASTER_WEIGHTS[-1]
    base, top = wmap.latin[w], wmap[w][0]
    if (base, top) in _REACH:
        return _REACH[base, top]
    h = hashlib.sha256(repr((base, top, GAP_KEEP, HOLE_KEEP, REACH_STEP, SPECK, *map(inspect.getsource, (_reach_init, _reach_of, crossed, slipped, rejoin)))).encode())
    for f in (KR_PATH, JP_PATH):
        h.update(Path(f).read_bytes())
    cache, items = OUT_DIR / "reach.json", extra_plan()[1]
    d = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    if d.get("key") != h.hexdigest():
        d = {"key": h.hexdigest(), "seen": {}, "reach": {}}      # seen: 잰 글리프 전부, reach: 그 가운데 다 늘리지 못하는 것
    for key in ("kr", "jp"):
        f = SOURCES[key]
        seen, reach = (d[k].setdefault(Path(f).name, v) for k, v in (("seen", []), ("reach", {})))
        more = sorted({it[2] for it in items if it[1] == key} - set(seen))
        if more:
            log(f"  원본을 최대 굵기 너머로 늘릴 수 있는 굵기를 글자마다 잰다({base:g} → {top:g}, {Path(f).stem} {len(more):,}자)")
            _reach_init(f, base, top)
            reach.update(_reach_of(more))
            seen += more
            OUT_DIR.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps({**d, "seen": {k: sorted(v) for k, v in d["seen"].items()}, "reach": {k: dict(sorted(v.items())) for k, v in d["reach"].items()}}, ensure_ascii=False), encoding="utf-8")
    _REACH[base, top] = d["reach"]
    return d["reach"]


def crossed(A, C):
    """원본의 가는 마스터 A와 굵은 마스터 C(윤곽마다 [(x, y, on)])에서 서로 뒤바뀌어 이어진 두 윤곽의 번호 쌍.
    글꼴은 번호가 같은 윤곽끼리 잇는다. 짝이 맞으면 점은 제 획이 굵어지는 만큼만 움직이므로, 점 구조가 같은 두 윤곽을 바꿔 이었을 때
    점이 움직이는 거리의 합이 줄면 순서가 바뀐 것이다. 글자 전체에서 이런 쌍은 하나뿐이고(휺), 문턱값이 없다."""
    sig = [[p[2] for p in c] for c in A]

    def move(i, j):
        return sum(math.dist(p[:2], q[:2]) for p, q in zip(A[i], C[j]))

    return [(i, j) for i in range(len(A)) for j in range(i + 1, len(A)) if sig[i] == sig[j] and move(i, j) + move(j, i) < move(i, i) + move(j, j)]


def slipped(P, Q):
    """점 구조가 같은 두 윤곽 P · Q에서 Q의 시작점을 몇 점 밀어야 짝이 맞는가(0이면 그대로 맞는다). 가운데를 맞춘 두 윤곽에서 짝이 된 점 사이 거리의
    제곱 합이 가장 작은 자리다. 원본의 글리프 34,374개에서 어긋난 것은 둘뿐이고(ͷ의 빗금, Ǚ의 두 점), 문턱값이 없다."""
    n = len(P)

    def centred(R):
        a, b = sum(p[0] for p in R) / n, sum(p[1] for p in R) / n
        return [(p[0] - a, p[1] - b) for p in R]

    p, q = centred(P), centred(Q)
    can = [k for k in range(n) if all(P[i][2] == Q[(i + k) % n][2] for i in range(n))]
    return min(can, key=lambda k: (-sum(u[0] * v[0] + u[1] * v[1] for u, v in zip(p, q[k:] + q[:k])), k), default=0)


def rejoin(A, M, C):
    """원본의 세 마스터(가는 A · 기본 M · 굵은 C)에서 짝이 어긋난 점을 바로 이은 (M, C). 어긋난 것이 없으면 받은 그대로다. 가는 마스터와 굵은 마스터의 모양은 그대로다.
    - 두 윤곽이 뒤바뀐 것(crossed): 번호를 바꾼다. 기본 마스터는 원본이 A와 C를 직선으로 이어 만든 것이라 두 획이 엇갈린 중간에 있다
      → 그 직선에서 있던 비율대로, 바로 이은 직선 위에 다시 놓는다.
    - 윤곽의 시작점이 밀린 것(slipped): 점의 차례를 돌린다. 세 마스터의 모양은 모두 그대로이고 사이 굵기만 바로 이어진다."""
    for n in range(len(A)):
        a, m, c = A[n], M[n], C[n]
        if len(a) == len(m) == len(c):
            k = slipped(a, m)
            m = m[k:] + m[:k]
            j = slipped(m, c)
            if k or j:
                M, C = list(M), list(C)
                M[n], C[n] = m, c[j:] + c[:j]
    pairs = crossed(A, C)
    if pairs:
        M, C = list(M), list(C)
    for i, j in pairs:
        run = [(q[k] - p[k], m[k] - p[k]) for n in (i, j) for p, m, q in zip(A[n], M[n], C[n]) for k in (0, 1)]
        t = sum(d * e for d, e in run) / sum(d * d for d, _ in run)
        C[i], C[j] = C[j], C[i]
        for n in (i, j):
            M[n] = [(x + (u - x) * t, y + (v - y) * t, on) for (x, y, on), (u, v, _) in zip(A[n], C[n])]
    return M, C


def extract(font_path, glyph_names, wmap, label):
    """원본 가변 글꼴을 필요한 글리프만 남겨 자른 뒤 마스터 굵기의 고정 인스턴스로 풀어,
    글리프별 {굵기: (좌표, 윤곽 끝, on/off)}와 {굵기: 폭}을 꺼낸다(원본 단위: 크기 비율을 곱하기 전. 세로 자리는 WeightMap.lift만큼 올려 둔다).
    원본의 최대 굵기를 넘는 마스터는 원본의 마지막 직선(기본-최대)을 늘려 낸다. 어디까지 늘릴지는 글자마다 다르고(source_reach),
    늘린 만큼 가로를 줄여 옆 글자와의 틈을 지킨다(WeightMap.tighten).
    마스터끼리 점의 짝이 어긋난 글자는 바로 잇는다(rejoin). 복합 글리프는 부품을 펼친다."""
    base = opened(font_path)
    ax = next(a for a in base["fvar"].axes if a.axisTag == "wght")
    opts = subset.Options()
    opts.layout_features = []
    opts.notdef_outline = True
    opts.name_IDs = ["*"]
    opts.glyph_names = True
    sub = subset.Subsetter(opts)
    sub.populate(glyphs=sorted(glyph_names))
    sub.subset(base)
    raw = {g: {} for g in glyph_names}
    adv = {g: {} for g in glyph_names}
    up = wmap.lift / wmap.scale

    def take(p):
        inst = instancer.instantiateVariableFont(base, {"wght": p}, inplace=False)
        glyf, hmtx = inst["glyf"], inst["hmtx"]
        out = {}
        for g in glyph_names:
            gl = glyf[g]
            co, en, fl = gl.getCoordinates(glyf) if gl.numberOfContours else ((), (), ())
            out[g] = ([(x, y) for x, y in co], list(en), [f & 1 for f in fl], hmtx[g][0])
        return out

    t = time.time()
    thin, base_, bold = (take(p) for p in (ax.minValue, ax.defaultValue, ax.maxValue))
    mended = []
    for g in sorted(glyph_names):
        A, M, C = (split_contours(*got[g][:3]) if got[g][0] else [] for got in (thin, base_, bold))
        M2, C2 = rejoin(A, M, C)
        if C2 is not C:
            mended.append(g)
            for got, cs in ((base_, M2), (bold, C2)):
                got[g] = (*join_contours(cs), got[g][3])
    log(f"  {label} 마스터 셋을 풀었다({time.time() - t:.1f}s)" + (f". 마스터끼리 점의 짝이 어긋난 글자 {len(mended)}자를 바로 이었다: {', '.join(mended)}" if mended else ""))

    def between_masters(p, g):
        """바로 이은 글자의 원본 굵기 p. 글꼴이 하듯 이웃한 두 마스터를 직선으로 잇는다(Pretendard에는 avar 표가 없다)."""
        (lo, A), (hi, C) = ((ax.minValue, thin[g]), (ax.defaultValue, base_[g])) if p <= ax.defaultValue else ((ax.defaultValue, base_[g]), (ax.maxValue, bold[g]))
        k = (p - lo) / (hi - lo)
        return [(x + (u - x) * k, y + (v - y) * k) for (x, y), (u, v) in zip(A[0], C[0])], A[1], A[2], A[3] + (C[3] - A[3]) * k

    for w in MASTER_WEIGHTS:
        t, p = time.time(), wmap[w][0]
        if p <= ax.maxValue:
            got = dict(thin) if p == ax.minValue else take(p)
            got.update({g: between_masters(p, g) for g in mended})
        else:
            reach = source_reach(wmap).get(Path(font_path).name, {})
            lo, got = base_, dict(bold)
            for g in glyph_names:
                q = reach.get(g, p)
                k, f = (q - ax.maxValue) / (ax.maxValue - ax.defaultValue), wmap.tighten(q, ax.maxValue)
                co, en, fl, a = got[g]
                a += (a - lo[g][3]) * k
                got[g] = ([(a / 2 + (x + (x - u) * k - a / 2) * f, y + (y - v) * k) for (x, y), (u, v) in zip(co, lo[g][0])], en, fl, a)
        for g in wmap.fit.keys() & got.keys():      # Allo의 도형과 짝이 되는 새 도형: 제 굵기 · 크기 · 자리로
            q, kx, ky, dx, dy, a = wmap.fit[g][w]
            co, en, fl, _ = between_masters(q, g)
            got[g] = ([(x * kx + dx, y * ky + dy) for x, y in co], en, fl, a)
        for g in wmap.rise.keys() & got.keys():     # 위아래로 뻗은 획의 끝을 Allo의 높이로
            assert g not in mended and len(got[g][0]) == len(wmap.rise[g][w]), g
            got[g] = ([(x + dx, y + dy) for (x, y), (dx, dy) in zip(got[g][0], wmap.rise[g][w])], *got[g][1:])
        for g, (co, en, fl, a) in got.items():
            raw[g][w], adv[g][w] = ([(x, y + up) for x, y in co], en, fl), a
        log(f"  {label} 인스턴스: Allo {w} ← {p:g} ({time.time() - t:.1f}s)")
    return raw, adv


def advance(gs, name):
    """글리프 묶음의 굵기에서 글자의 폭. HVAR 표가 없는 글꼴(Pretendard)은 글리프를 그린 뒤에야 그 굵기의 폭이 나온다(그 전에는 기본 굵기의 폭)."""
    g = gs[name]
    g.draw(NullPen())
    return g.width


def source_advance(src, key, sg, wmap, m, gsets):
    """대조용: 굵기 마스터 m에서 원본 글자의 폭(원본 단위: 크기 비율을 곱하기 전). 원본의 최대 굵기를 넘는 마스터는 원본의 마지막 직선을 늘린 것이다."""
    ax = next(a for a in src[key]["fvar"].axes if a.axisTag == "wght")
    if sg in wmap.fit:
        return wmap.fit[sg][m][5]

    def at(p):
        if (key, p) not in gsets:
            gsets[key, p] = src[key].getGlyphSet(location={"wght": p}, normalized=False)
        return advance(gsets[key, p], sg)

    p = wmap[m][0]
    if p <= ax.maxValue:
        return at(p)
    p = source_reach(wmap).get(Path(SOURCES[key]).name, {}).get(sg, p)
    lo, hi = at(ax.defaultValue), at(ax.maxValue)
    return hi + (hi - lo) * (p - ax.maxValue) / (ax.maxValue - ax.defaultValue)


def source_outline(src, key, sg, wmap, w, gsets):
    """대조용: 원본 글꼴에서 바로 꺼낸 윤곽을 굵기 w의 자리에 놓은 것(글꼴 단위, 윤곽마다 [(x, y, on)]). extract와 둥글리기 코드를 거치지 않는다.
    굵기 마스터 사이는 두 마스터의 윤곽을 글꼴이 보간하는 비율로 이은 것이다. gsets: 글리프 묶음을 담아 두는 dict(부르는 쪽이 준비).
    점의 짝이 어긋난 글자는 바로 이은 원본(rejoin)과 견준다: 가는 마스터와 굵은 마스터의 모양은 원본 그대로다."""
    ax = next(a for a in src[key]["fvar"].axes if a.axisTag == "wght")

    def draw(p):
        if (key, p) not in gsets:
            gsets[key, p] = src[key].getGlyphSet(location={"wght": p}, normalized=False)
        return _contours(None, sg, gsets[key, p])

    def mix(A, C, t):
        return [[(x + (u - x) * t, y + (v - y) * t, on) for (x, y, on), (u, v, _) in zip(a, c)] for a, c in zip(A, C)]

    thin, bold = draw(ax.minValue), draw(ax.maxValue)
    mended = rejoin(thin, draw(ax.defaultValue), bold)
    fixed = {} if mended[1] is bold else dict(zip((ax.defaultValue, ax.maxValue), mended))

    def at(p):
        if not fixed or p == ax.minValue:
            return draw(p)
        if p in fixed:
            return fixed[p]
        lo, hi = (ax.minValue, ax.defaultValue) if p < ax.defaultValue else (ax.defaultValue, ax.maxValue)
        return mix(fixed.get(lo, thin), fixed[hi], (p - lo) / (hi - lo))

    def master(m):
        q, kx, ky, dx, dy, _ = wmap.fit[sg][m] if sg in wmap.fit else (wmap[m][0], 1, 1, 0, 0, 0)
        if q <= ax.maxValue:
            cs = [[(x * kx + dx, y * ky + dy, on) for x, y, on in c] for c in at(q)]
            go = iter(wmap.rise[sg][m]) if sg in wmap.rise else None
            return [[(x + a, y + b, on) for (x, y, on), (a, b) in zip(c, go)] for c in cs] if go else cs
        p = source_reach(wmap).get(Path(SOURCES[key]).name, {}).get(sg, q)
        out = mix(at(ax.defaultValue), at(ax.maxValue), (p - ax.defaultValue) / (ax.maxValue - ax.defaultValue))
        mid, f = source_advance(src, key, sg, wmap, m, gsets) / 2, wmap.tighten(p, ax.maxValue)
        return [[(mid + (x - mid) * f, y, on) for x, y, on in c] for c in out]

    lo, hi, t = between(wmap, w)
    return [[(x * wmap.scale, y * wmap.scale + wmap.lift, on) for x, y, on in c] for c in (mix(master(lo), master(hi), t) if t else master(lo))]


def sharp_from_raw(raw_w, scale):
    """(좌표, 윤곽 끝, on/off) → 크기 비율을 곱한 각진 윤곽(소수 좌표, 반올림은 둥글린 뒤에)."""
    co, en, fl = raw_w
    if not co:
        return []
    return split_contours([(x * scale, y * scale) for x, y in co], en, fl)


def sharp_masters(raw, scale, heal=None, stems=None):
    """마스터 굵기별 각진 윤곽. 윤곽 방향이 거꾸로인 것(좌우를 뒤집은 부품)은 기본 굵기에서 판정해 모든 굵기에서 똑같이 뒤집는다.
    stems: 마스터 굵기의 기준 획 두께를 주면(한 획인 글자가 아닐 때) 원본 윤곽의 어긋남을 획 단위로 다듬는다(rounding.clean_masters:
    폭 0의 실금 · 두 윤곽의 높이 차 · 가는 굵기에서 벌어진 꺾임 · 남의 획 밖으로 나온 꼭짓점 · 교차 부분의 턱). 둥근 정도 0도 이 윤곽으로 낸다.
    heal: 글자 전체가 한 획인 글자(one_stroke)면 마스터 굵기의 기준 획 두께 {굵기: 두께}를 준다: 한 획을 여러 윤곽으로 나눠 그리면서
    윤곽끼리 못 미쳐 닿은 홈을 메운다(rounding.heal_ends: ⦅ · ⦆의 굵기 400 마스터). 둥근 정도 0도 이 윤곽으로 낸다."""
    sharp = {w: sharp_from_raw(raw[w], scale) for w in MASTER_WEIGHTS}
    if sharp[400]:
        rev = reversed_contours(sharp[400])
        if any(rev):
            sharp = {w: orient(c, rev) for w, c in sharp.items()}
        if heal:
            sharp = heal_ends(sharp, {w: heal[w] for w in MASTER_WEIGHTS})
        elif stems and getattr(_rounding, "clean_masters", None):
            sharp = _rounding.clean_masters(sharp, {w: stems[w] for w in MASTER_WEIGHTS})
    return sharp


def stem_of(raw_w, scale):
    """한글 세로획 두께: 'ㅣ'(U+3163) 글자 높이 절반의 가로 주사선."""
    polys = [_flatten(c) for c in sharp_from_raw(raw_w, scale)]
    ys = [p[1] for poly in polys for p in poly]
    spans = scan(polys, (min(ys) + max(ys)) / 2 + 0.37)
    return max(b - a for a, b in spans)


# ── 글리프 하나 만들기(작업 프로세스에서 돈다) ──
def one_stroke(cps):
    """글자 전체를 한 획으로 보고 둥글릴 글자인가(결정 2026-12-13: 문장 부호는 글자 전체를 한 획으로 본다).
    문장 부호 = 코드 포인트가 모두 유니코드 일반 범주 P*인 글자. 더한 글자 가운데는 CJK 괄호 20자뿐이다(실측).
    엔진을 부르는 모든 길(빌드 · 검사 · 표본 검사 · 작업 도구)이 이 함수 하나로 정한다: 글자 목록을 따로 적지 않는다."""
    return bool(cps) and all(ud.category(chr(c)).startswith("P") for c in cps)


def glyph_task(it, raw, adv):
    """wanted_items의 항목 하나 → 작업 프로세스에 넘길 일감 (이름, 윤곽 자료, 폭, 글자 전체가 한 획인가). 라틴 크기의 글자는 None: 만들어 보고 정한다(better_glyph)."""
    return (it[0], raw[it[1]][it[2]], adv[it[1]][it[2]], one_stroke(meaning(it)) or (None if it[4] == "latin" else False))


def glyph_tasks(it, raw, adv):
    """항목 하나의 일감들. 검은 도형 속의 흰 글자(❶)는 도형과 글자를, 탁점 · 반탁점이 붙은 가나(ガ · パ)는 글자와 부호를 따로 둥글리므로 일감이 둘이다: 만든 뒤 join_parts가 하나로 잇는다.
    흰 글자는 도형에 뚫은 구멍이라, 획마다 나눈 윤곽이 겹치면 겹친 자리가 다시 검어진다 → 글자 전체를 한 묶음으로 둥글린다.
    가나의 부호는 글자의 획과 다른 획이다. 한 일감으로 두면 부호에 가까운 획의 끝을 부호에 붙은 끝으로 보아 덜 둥글리거나(ポ의 가로줄) 뾰족하게 남긴다(ズ의 꺾임).
    흰 글자의 속공간에 든 획의 끝(🅠의 꼬리)은 구멍의 윤곽에 있어 둥글려지지 않는다 → 그 끝만 셋째 일감으로 둥글려 끼운다(extra_glyphs.inner_tip · graft).
    그 밖의 글자는 원본의 윤곽을 획 단위로 다듬어 넘긴다(extra_glyphs.tidy)."""
    name, r, a, whole = glyph_task(it, raw, adv)
    if it[4] not in ("wide", "latin"):
        return [(name, r, a, whole)]
    if extra_glyphs.on_black(split_contours(*r[min(r)])):
        disc, letter = extra_glyphs.split_white(r)
        end = extra_glyphs.inner_tip(letter)
        return [(name + extra_glyphs.PARTS[0], disc, a, whole), (name + extra_glyphs.PARTS[1], end[0] if end else letter, a, True)] + ([(name + extra_glyphs.TIP, end[1], a, True)] if end else [])
    mark = extra_glyphs.voiced(it[3])
    if mark:
        base, sign = extra_glyphs.split_voiced(r, mark)
        return [(name + extra_glyphs.VOICE[0], extra_glyphs.tidy(base), a, whole), (name + extra_glyphs.VOICE[1], sign, a, whole)]
    return [(name, extra_glyphs.tidy(r), a, whole)]


def join_parts(items, results):
    """나눠 만든 일감들을 글자 하나로 잇는다. 흰 글자 속의 획 끝을 따로 만든 것은 그 끝부터 글자에 끼운다."""
    for it in items:
        if it[0] not in results:
            white, end = it[0] + extra_glyphs.PARTS[0] in results, results.pop(it[0] + extra_glyphs.TIP, None)
            if end:
                results[it[0] + extra_glyphs.PARTS[1]] = extra_glyphs.graft(results[it[0] + extra_glyphs.PARTS[1]], end)
            results[it[0]] = extra_glyphs.join_two(it[0], *(results.pop(it[0] + part) for part in (extra_glyphs.PARTS if white else extra_glyphs.VOICE)), white)
    return results


def glyph_masters(sharp, rule, stems, problems=None, weights=MASTER_WEIGHTS, ronds=ROND_MASTERS, whole=False):
    """한 글자의 굵기 × 둥근 정도 마스터 윤곽 {(굵기, 둥근 정도): (좌표, 윤곽 끝, on/off)}와 모서리 수.
    둥글리기는 rounding.round_glyph가 한다. sharp[400]이 있어야 한다.
    whole: 글자 전체를 한 묶음으로 둥글린다(one_stroke가 정한다). 거짓이면 엔진을 예전과 똑같은 인자로 부른다."""
    params = {(w, r): round_params(rule, w, r) for w in weights for r in ronds}
    rounded, info = round_glyph(sharp, stems, params, problems, whole=True) if whole else round_glyph(sharp, stems, params, problems)
    return {key: join_contours(cs) for key, cs in rounded.items()}, info


def allow_out(rule, stems, w):
    """둥글린 모양이 각진 모양 밖으로 나가도 되는 길이: 획 끝을 늘이는 최대 길이(가장 굵은 획 기준) + 여유 3."""
    t = rule["term"][w][100]
    return max(t["o_bot"], t["o_top"], ETA * 0.1073 * 1.5 * stems[w]) + 3


def push_reach(rule, w, r=100):
    """다른 획에 붙은 획 끝을 그 획에 붙이려고 미는 한도 ÷ (끝 변 ÷ (ks + km)): 엔진의 LEAN × 그 둥근 정도의 머리 반지름 비.
    검사가 '밀어도 되는 자리'(shapecheck.push_zones)를 만들 때 쓴다: 그 자리 안은 밖으로 나간 것으로 치지 않는다."""
    return LEAN * round_params(rule, w, r)["rr"]


_NORM = {}


def wnorm(w):
    """굵기 w의 정규화 좌표(Allo의 avar 적용 뒤, −1…0…1). 글꼴은 마스터 사이를 이 좌표에서 직선으로 보간한다
    (굵기 숫자에서가 아니다: Allo의 avar는 500을 0.18, 700을 0.54에 둔다)."""
    if w not in _NORM:
        if "allo" not in _NORM:
            _NORM["allo"] = TTFont(path(FAMILIES["allo"]["variable"]))
        _NORM[w] = allo_norm(_NORM["allo"], w)
    return _NORM[w]


def segment_of(w):
    """굵기 w가 놓인 주 마스터 구간 (아래 굵기, 위 굵기, 그 사이 위치 0-1). 위치는 글꼴이 보간하는 정규화 좌표에서 잰다."""
    lo, mid, hi = MASTER_WEIGHTS
    a, b = (lo, mid) if w <= mid else (mid, hi)
    return a, b, (wnorm(w) - wnorm(a)) / (wnorm(b) - wnorm(a))


def sharp_at(sharp, w):
    """굵기 w의 각진 윤곽. 주 마스터가 아니면 양옆 주 마스터의 선형 보간이다(글꼴이 그 굵기·둥근 정도 0에서 내는 모양 그대로)."""
    if w in sharp:
        return sharp[w]
    a, b, t = segment_of(w)
    return [[(xa + (xb - xa) * t, ya + (yb - ya) * t, on) for (xa, ya, on), (xb, yb, _) in zip(ca, cb)] for ca, cb in zip(sharp[a], sharp[b])]


def stem_at(stems, w):
    """굵기 w의 기준 획 두께(주 마스터 사이는 선형: 윤곽이 선형으로 변하므로)."""
    if w in stems:
        return stems[w]
    a, b, t = segment_of(w)
    return stems[a] + (stems[b] - stems[a]) * t


def rule_at(rule, weights):
    """둥글리기 규칙을 weights의 굵기마다 갖춘 사본. Allo에서 잰 굵기(SAMPLE_WEIGHTS)는 잰 값 그대로, 그 사이는 양옆 잰 값의 선형 보간."""
    out = {"q": rule["q"], "k": dict(rule["k"]), "term": dict(rule["term"])}
    known = sorted(rule["k"])
    for w in weights:
        if w in out["k"]:
            continue
        lo, hi = max(v for v in known if v < w), min(v for v in known if v > w)
        t = (w - lo) / (hi - lo)
        out["k"][w] = rule["k"][lo] + (rule["k"][hi] - rule["k"][lo]) * t
        out["term"][w] = {r: {key: rule["term"][lo][r][key] + (rule["term"][hi][r][key] - rule["term"][lo][r][key]) * t
                              for key in rule["term"][lo][r]} for r in rule["term"][lo]}
    return out


W_NEG, W_POS = (-1.0, -1.0, 0.0), (0.0, 1.0, 1.0)  # 축의 기본값 아래쪽·위쪽 영역(굵기와 둥근 정도 모두)


def _mix(A, B, t):
    """점 목록 A에서 B로 t만큼 간 점 목록."""
    return [(ax + (bx - ax) * t, ay + (by - ay) * t) for (ax, ay), (bx, by) in zip(A, B)]


def _dev(A, B):
    """두 점 목록의 좌표 차이 최대."""
    return max((max(abs(ax - bx), abs(ay - by)) for (ax, ay), (bx, by) in zip(A, B)), default=0.0)


def main_point(pts, w, r):
    """주 마스터(굵기 100·400·900)만으로 보간한 굵기 w·둥근 정도 r(0·50·100)의 점: 마디 보정을 빼면 글꼴이 내는 값."""
    if w in MASTER_WEIGHTS:
        return pts[(w, r)]
    a, b, t = segment_of(w)
    return _mix(pts[(a, r)], pts[(b, r)], t)


# 마디를 고르는 결함 수(pick_knots). 고친 까닭(실측):
# - 옮겨 간 구석(두 획 사이의 구석이 둥근 머리가 만나는 자리로 옮겨 간 것)은 검증(verify_allo)이 결함으로 치지 않으므로 뺀다.
#   넣었을 때 歳 굵기 650-850에서 직접 둥글린 모양의 옮겨 간 구석 1개와 보간한 모양의 갈고리 안쪽 뾰족한 모서리 1개(31-46°)가
#   1 대 1이라 마디를 두지 않았고 글꼴에 뾰족한 모서리가 남았다. 반대로 보간한 모양에만 옮겨 간 구석이 있으면 필요 없는 마디를 뒀다.
# - 옆으로 부푼 곳을 더한다. 획 묶음마다 따로 둥글린 뒤로 다른 결함이 줄어 마디가 빠진 글자가 생겼고(처음 보는 표본: 한글 1,110자 중
#   17자, 한자 292자 중 9자), 그 사이를 보간한 모양에서 둥근 머리가 획 옆으로 부풀었다(룳 · 쑯 · 욽 · 쿫 · 疎 · 遊: 12단위 넘게).
#   6-12단위도 확대하면 받침 ㅅ 꼭대기의 어깨가 꺾여 보여(촛 · 츳 · 휛 · 좻 굵기 650) 6단위부터 세되, 부푼 곳마다 넘은 깊이 단계
#   (BULGE_TIERS: 6 · 12 · 24단위) 수만큼 센다. 하나로만 세면 직접 둥글린 모양의 6-12단위 혹을 보간이 12단위 넘게 키워도 1 대 1이라
#   마디를 두지 않는다(鰕 굵기 500-600). 엔진이 일부러 비스듬한 획 끝을 옆으로 내는 것(rounding.SIDE_MAX, 12단위까지)은 직접 둥글린
#   모양에도 있으므로 마디를 부르지 않는다.
# 검토만 하고 들이지 않은 것: 결함을 수가 아니라 자리로 견주기(직접 둥글린 모양에 없는 자리의 결함이 있으면 마디): 마디를 둔 굵기의
# 직접 둥글린 모양에 다른 결함이 더 많으면 오히려 는다(퐸 굵기 350: 홈 1 → 뾰족 2).
def compare_unions(S, R, allow, stem=None, amount=1.0, win=WIN, cache=None, zones=None, real=True):
    """shapecheck.compare_unions에 '옆으로 부푼 곳의 깊이 단계 수'(bulge: 부푼 곳마다 넘은 6 · 12 · 24단위 단계의 수를 더한 값)를 더한다
    (둥근 정도 100에서만: 검증이 부푼 곳을 재는 자리와 같다)."""
    q = _compare_unions(S, R, allow, stem, amount, win, cache, zones=zones, real=real)
    q["bulge"] = sum(sum(c["d"] >= t for t in BULGE_TIERS) for c in bulges(S, R, stem, allow, cache, zones=zones)) if amount >= 1.0 else 0
    return q


def defects(q):
    """검사 결과 하나의 결함 수 (구조 결함, 모서리 결함). 구조 = 획이 붙음·끊김·구멍 수 변화·허용 범위 밖으로 나감,
    모서리 = 뾰족한 볼록 모서리 + 덜 둥근 모서리 + 새로 생긴 홈(옮겨 간 구석은 뺀다) + 평평한 획 끝(둥근 정도 100에서만, 옆 변이
    끝 변보다 긴 뚜렷한 획 끝만: 옆 변이 더 짧은 끝은 엔진이 일부러 둥근 사각으로 둔다) + 옆으로 부푼 곳(둥근 정도 100에서만, 6 · 12 · 24단위 단계마다 하나)."""
    return (q["merged"] + q["split"] + q["holes"] + (q["spike"] > 40),
            len(q["sharp"]) + len(q["under"]) + sum(1 for c in q["notch"] if not c.get("moved")) + sum(1 for c in q["flat"] if c["side"] >= 1)
            + q.get("bulge", 0))


def brief(q):
    """검사 결과 하나를 적어 둘 만큼만 줄인다."""
    area = q["area"] or 1.0
    out = {"merged": q["merged"], "split": q["split"], "holes": q["holes"], "spike": round(q["spike"]),
           "rem": round(q["removed"] / area, 4), "add": round(q["added"] / area, 4),
           "sharp": [(c["x"], c["y"], c["deg"]) for c in q["sharp"]], "under": [(c["x"], c["y"], c["t"], c["got"]) for c in q["under"]],
           "notch": [(c["x"], c["y"], c["deg"]) for c in q["notch"]],
           "flat": [(c["x"], c["y"], c["c"], c["flat"], c["side"]) for c in q["flat"]], "ends": q["ends"]}
    if q["merged"] or q["split"] or q["holes"]:
        out["topo"] = (q["topo_s"], q["topo_r"])
    return out


def auditor(pts, ends, flags, rule, stems, real=True):
    """점 묶음을 그 굵기의 각진 모양과 견주는 함수 audit(점, 굵기, 둥근 정도)를 만든다(결과는 shapecheck.compare_unions). 각진 모양 · 획 끝 · 밀어도 되는 자리는
    굵기마다 한 번만 구한다. real: 검사가 만든 가짜 뿔을 뺀다. 마디를 고를 때는 빼지 않는다(고르는 마디가 달라지면 이미 확인한 모양이 바뀐다: 눉 굵기 450)."""
    sharp_u, tips = {}, []

    def audit(points, w, r):
        if w not in sharp_u:
            cs = split_contours(main_point(pts, w, 0), ends, flags)
            if not tips:   # 획 끝은 가장 가는 주 마스터의 각진 윤곽에서 한 번 찾아 점 번호로 적는다(다른 굵기에서도 같은 점이다)
                lo = min(MASTER_WEIGHTS)
                tips.append(end_nodes(split_contours(pts[(lo, 0)], ends, flags), stems[lo], bent=True))
            # 다른 획에 붙은 획 끝을 밀어도 되는 자리(둥근 정도마다): 그 안은 '밖으로 나감'으로 치지 않는다
            found = pushable_ends(cs, tips[0])
            zones = {r2: push_zones(found, push_reach(rule, w, r2), floor=allow_out(rule, stems, w)) for r2 in ROND_MASTERS[1:]}
            sharp_u[w] = (union_of(cs), {}, zones)
        s0, cache, zones = sharp_u[w]
        return compare_unions(s0, union_of(split_contours(points, ends, flags)), allow_out(rule, stems, w), stems[w],
                              r / 100, 2.0 * r / 100, cache, zones=zones[r], real=real)

    return audit


def pick_knots(pts, ends, flags, rule, stems, candidates=None):
    """마디로 둘 굵기를 고르고(주 마스터를 포함해 정렬한 목록), 모든 굵기 × 둥근 정도 50·100의 검사 결과를 함께 돌려준다.
    pts: {(굵기, 둥근 정도): 좌표}: 모든 후보 굵기에서 직접 둥글린 점(점 구조가 같다).
    기준: 마디 사이를 직선으로 이은 모양(글꼴이 그 굵기에서 내는 모양)이 그 굵기에서 직접 둥글린 모양보다 결함이 많으면 마디가 필요하다.
    주 마스터 구간마다, 결함이 가장 많이 느는 후보를 마디로 더하기를 되풀이한다(더한 마디에서는 직접 둥글린 모양이 된다).
    결함이 늘지 않는 굵기는 보간에 맡긴다: 모서리 반지름이 직접 둥글린 것과 조금 달라도 둥근 모양이면 된다."""
    direct, blends, audit = {}, {}, auditor(pts, ends, flags, rule, stems, real=False)

    def at_knot(w):
        if w not in direct:
            direct[w] = {r: audit(pts[(w, r)], w, r) for r in ROND_MASTERS[1:]}
        return direct[w]

    def between(a, c, b):
        if (a, c, b) not in blends:
            t = (wnorm(c) - wnorm(a)) / (wnorm(b) - wnorm(a))
            blends[(a, c, b)] = {r: audit(_mix(pts[(a, r)], pts[(b, r)], t), c, r) for r in ROND_MASTERS[1:]}
        return blends[(a, c, b)]

    def excess(a, c, b):
        got = {r: defects(q) for r, q in between(a, c, b).items()}
        if not any(v for g in got.values() for v in g):
            return 0
        ref = {r: defects(q) for r, q in at_knot(c).items()}
        return sum(100 * max(0, got[r][0] - ref[r][0]) + max(0, got[r][1] - ref[r][1]) for r in got)

    chosen, table = list(MASTER_WEIGHTS), {w: at_knot(w) for w in MASTER_WEIGHTS}
    for lo, hi in zip(MASTER_WEIGHTS, MASTER_WEIGHTS[1:]):
        seg = [lo, hi]
        cand = [w for w in (CANDIDATES if candidates is None else candidates) if lo < w < hi]
        while True:
            best, pick = 0, None
            for c in cand:
                if c in seg:
                    continue
                e = excess(max(k for k in seg if k < c), c, min(k for k in seg if k > c))
                if e > best:
                    best, pick = e, c
            if pick is None:
                break
            seg = sorted(seg + [pick])
        for c in cand:
            table[c] = at_knot(c) if c in seg else between(max(k for k in seg if k < c), c, min(k for k in seg if k > c))
        chosen += seg[1:-1]
    return sorted(chosen), table


def knot_deltas(pts, ends, k, tol=ZERO_TOL):
    """마디 굵기 k의 보정: 직접 둥글린 점 − 주 마스터만으로 보간한 점. 둥근 정도 50의 보정 d50과 100의 보정 d100(정수)을 돌려준다.
    윤곽 하나의 보정이 두 둥근 정도 모두에서 tol 이하면 그 윤곽은 0으로 둔다. 둥근 정도 0은 보정하지 않는다
    (각진 모양은 주 마스터의 직선 보간이 곧 원본이다)."""
    c50 = [(x - mx, y - my) for (x, y), (mx, my) in zip(pts[(k, 50)], main_point(pts, k, 50))]
    c100 = [(x - mx, y - my) for (x, y), (mx, my) in zip(pts[(k, 100)], main_point(pts, k, 100))]
    d50, d100, start = [], [], 0
    for e in ends:
        seg = range(start, e + 1)
        if max(max(abs(c[i][0]), abs(c[i][1])) for c in (c50, c100) for i in seg) <= tol:
            d50 += [(0, 0)] * len(seg)
            d100 += [(0, 0)] * len(seg)
        else:
            d50 += [(round(c50[i][0]), round(c50[i][1])) for i in seg]
            d100 += [(round(c100[i][0]), round(c100[i][1])) for i in seg]
        start = e + 1
    return d50, d100


# 남은 자리 펴기(ease). 획마다 따로 둥글리면 저마다 매끈해도 겉 테두리에는 드물게 꺾임이 남는다: 두 획의 둥근 끝이 한 점에서 만나는 자리(쯿: 두 ㅈ의 다리
# 끝 41°), 덮은 획 위로 귀퉁이가 1~3단위 솟은 자리(同 · 謙 · 袤), 폭이 2단위 다른 두 세로획이 이어지는 자리(瀜), 정수 자리로 옮기며 솟은 작은 곡선(揵).
# 검사가 그런 자리(뾰족한 모서리 · 덜 둥근 모서리)를 잡은 글자만, 그 둘레의 점을 몇 단위 옮겨 편다. 잡힌 자리가 없는 글자는 점 하나도 바뀌지 않는다
FINE_WEIGHTS = sorted({*ALL_WEIGHTS, *((a + b) / 2 for a, b in zip(ALL_WEIGHTS, ALL_WEIGHTS[1:]))})   # 남은 자리를 재는 굵기(25 간격)
EASE_NEAR = 8.0     # 남은 자리에서 이 거리 안의 점만 옮긴다(단위). 덜 둥근 모서리는 재는 창만큼 더 멀리 본다
EASE_MAX = 6.0      # 점 하나가 옮겨 가는 길이의 한도(단위)
EASE_TO = 20.0      # 창 안에서 꺾인 각이 이만큼(도)이 되면 멈춘다(검사의 한도 SHARP_DEG는 30°)
EASE_SLOW = 26.0    # 〃 덜 둥근 모서리
EASE_AROUND = 14.0  # 한 획의 귀퉁이를 이루는 점들을 모으는 거리(단위). 턱도 이만큼 둘레에서 잰다
EASE_JOG = 15.0     # 턱(둘레 테두리에서 볼록 · 오목 가운데 적은 쪽의 합, 도)을 이 각으로 나눠 센다
EASE_SOFT = 0.5     # 멈추는 각 안에서도 덜 꺾인 쪽을 선택하는 정도(쯹: 한쪽 다리의 점만 옮기면 통과는 하지만 끝이 한쪽으로 치우친다)
EASE_THIN = 1.0     # 새로 생긴 가는 조각(폭 1.5단위 아래) 1제곱단위의 값. 검사는 그런 조각을 걷어 내고 재므로 여기서 막는다(乕: 폭 0.7단위 가시)
EASE_SEEN = 1.0     # 이웃 굵기를 펴며 한도 아래로 내려간 자리는 남은 턱이 이만큼(EASE_JOG의 배수)은 되어야 다시 편다
NICK_SEEN = 0.1     # 작은 턱(shapecheck.nicks)을 없애는 크기: 둥근 모서리에서 깊이 0.1단위, 이어지는 변에서 0.5단위 계단
NICK_MID = 0.15     # 〃 사이 굵기에만 있는 것은 이만큼(이어지는 변에서 0.75단위 계단)부터 마디를 더해 없앤다
NICK_NEAR = 45.0    # 턱에서 이 거리 안의 점만(가까운 것부터 14묶음) 옮긴다(단위)
NICK_ROUND = 60.0   # 턱에서 이 거리 안에 새로 꺾인 모서리가 없는지 본다(단위. 옮기는 점의 둘레까지)
NICK_BEND = 26.0    # 옮긴 자리에 이보다(도) 크게 꺾인 볼록한 모서리가 새로 서면 쓰지 않는다(검사의 한도 SHARP_DEG는 30°)
NICK_GONE = 0.75    # 턱이 꺾인 각의 이만큼은 없어져야 옮긴다
NICK_COST = 0.5     # 옮긴 길이 1단위의 값(도). 같은 효과면 적게 옮긴다
NICK_AREA = 0.5     # 보이는 모양의 넓이가 달라진 1제곱단위의 값(도). 턱을 없애려고 옆의 긴 변을 기울이지 않는다(낱 · 뻘 굵기 100)
NICK_MOST = 3       # 점 하나를 옮기는 한도(단위). 계단의 높이만큼만 쓴다: 거의 모두 1단위다
EASE_COST = 0.02    # 옮긴 길이 1단위의 값(같은 효과면 적게 옮긴다)


def ease(points, ends, flags, spots, floor=0.2):
    """둥글린 모양(한 굵기 · 둥근 정도)에 남은 자리 spots [(x, y, 창, 멈추는 각)]를 편다. 그 둘레 테두리의 턱(볼록 · 오목이 잇달아 나오는 양)과 남은 꺾임이
    가장 많이 주는 쪽으로, 둘레의 점을 EASE_MAX까지 옮긴다. 한 점씩, 또는 한 획의 귀퉁이를 이루는 점들을 통째로(덮은 획 속으로 넣거나 옆 획의 변에 맞춘다)
    옮긴다. 겹쳐 있는 점은 함께 옮긴다. 남은 것이 floor 아래면 두고 온다. 돌려주는 값: 새 좌표(바뀐 것이 없으면 None)."""
    cs, moved = split_contours(points, ends, flags), False
    for x, y, win, goal in spots:
        boxes = [(min(p[0] for p in c), min(p[1] for p in c), max(p[0] for p in c), max(p[1] for p in c)) for c in cs]
        near = [i for i, b in enumerate(boxes) if b[0] - 30 <= x <= b[2] + 30 and b[1] - 30 <= y <= b[3] + 30]
        reach = EASE_NEAR + max(0.0, win - WIN)
        groups = []
        for i in near:
            for k, p in enumerate(cs[i]):
                if math.hypot(p[0] - x, p[1] - y) <= max(reach, EASE_AROUND):
                    # 같은 윤곽의 점은 겹친 것만, 다른 윤곽과는 변 위의 점끼리 3단위까지 함께 옮긴다(두 획의 끝이 나눠 가진 점: 찋 굵기 900: 2단위 떨어진
                    # 두 다리 끝을 따로 옮기면 사이가 벌어진다)
                    g = next((g for g in groups if any(math.hypot(cs[j][m][0] - p[0], cs[j][m][1] - p[1]) < (0.75 if j == i else 3.0 if p[2] and cs[j][m][2] else 0.0)
                                                       for j, m in g)), None)
                    groups.append([(i, k)]) if g is None else g.append((i, k))
        far = lambda g: min(math.hypot(cs[i][k][0] - x, cs[i][k][1] - y) for i, k in g)
        groups = sorted(groups, key=far)[:10]
        ones = [[n] for n, g in enumerate(groups) if far(g) <= reach][:6]
        lots = [[n for n, g in enumerate(groups) if any(j == i for j, _ in g)] for i in near]
        lots = [s for s in lots if len(s) > 1 and any(far(groups[n]) <= reach for n in s)] + [list(range(len(groups)))]
        pairs = [a + b for a in ones[:5] for b in ones[:5] if a < b]
        ways = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
        for g in groups[:4]:   # 귀퉁이에 이어진 긴 변의 방향(옆 변을 기울이지 않고 늘이거나 줄인다)
            i, k = g[0]
            for step in (1, -1):
                q = next((cs[i][(k + step * d) % len(cs[i])] for d in range(1, len(cs[i])) if math.dist(cs[i][(k + step * d) % len(cs[i])][:2], cs[i][k][:2]) > EASE_AROUND), None)
                if q is not None:
                    u = (q[0] - cs[i][k][0], q[1] - cs[i][k][1])
                    l = math.hypot(*u)
                    ways += [(u[0] / l, u[1] / l), (-u[0] / l, -u[1] / l)]

        def look(shift):
            """묶음마다 shift만큼 옮겼을 때 남는 것(턱 ÷ EASE_JOG + 멈추는 각을 넘은 꺾임의 비 × 2 + 새로 생긴 가는 조각)과 가장 큰 꺾임의 비."""
            new = {i: list(cs[i]) for i in near}
            for g, (dx, dy) in zip(groups, shift):
                for i, k in g:
                    p = new[i][k]
                    new[i][k] = (p[0] + dx, p[1] + dy, p[2])
            top = jog = 0.0
            for wk in true_walks(union_of([new[i] for i in near]), lost=thin):
                up = down = 0.0
                for k, (a, b) in enumerate(wk.q):
                    d = math.hypot(a - x, b - y)
                    if d <= EASE_AROUND + 4:
                        up, down = up + max(wk.turn[k], 0.0), down - min(wk.turn[k], 0.0)
                        top = max(top, math.degrees(wk.net(k, min(win, WIN))) / EASE_TO, math.degrees(wk.net(k, win)) / goal if d <= reach + 4 else 0.0)
                jog += math.degrees(min(up, down))
            return jog / EASE_JOG + 2 * max(0.0, top - 1) + EASE_THIN * max(0.0, thin[-1] - thin[0]), top

        shift, thin = [(0, 0)] * len(groups), []
        first = best = look(shift)[0]
        while groups and best > floor:
            pick = None
            for sets, sizes in ((ones, (1, 2, 3, 4)), (lots, (1, 2, 3, 4, 6)), (pairs, (1, 2))):
                if sets is pairs and pick is not None and pick[1] < best - 0.3:   # 이미 크게 준 뒤에는 두 점씩은 보지 않는다
                    break
                seen = set()
                for some in sets:
                    for a, b in ways if sets is lots else ways[:8]:
                        for m in sizes:
                            s = tuple((u + round(a * m), v + round(b * m)) if n in some else (u, v) for n, (u, v) in enumerate(shift))
                            if s in seen or max(math.hypot(*t) for t in s) > EASE_MAX:
                                continue
                            seen.add(s)
                            v, top = look(s)
                            cost = v + EASE_SOFT * top + EASE_COST * sum(math.hypot(*t) for t in s)
                            if pick is None or cost < pick[0]:
                                pick = (cost, v, s)
            if pick is None or pick[1] > best - 0.1:
                break
            best, shift = pick[1], pick[2]
        if best < first - 0.1:
            for g, (dx, dy) in zip(groups, shift):
                for i, k in g:
                    p = cs[i][k]
                    cs[i][k] = (p[0] + dx, p[1] + dy, p[2])
                    moved = moved or bool(dx or dy)
    return [(p[0], p[1]) for c in cs for p in c] if moved else None


def _edges_at(c, x, y):
    """윤곽 c의 곧은 변(NICK_NEAR보다 긴 것) 가운데 (x, y)를 지나는 것마다 그 직선 위에 잇달아 놓인 점의 번호들(양 끝 모서리의 조절점까지)."""
    out, n = [], len(c)
    for k in range(n):
        (ax, ay), (bx, by) = c[k][:2], c[(k + 1) % n][:2]
        far = math.hypot(bx - ax, by - ay)
        if far <= NICK_NEAR:
            continue
        off = lambda p: abs((p[0] - ax) * (by - ay) - (p[1] - ay) * (bx - ax)) / far
        along = lambda p: ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / far
        if off((x, y)) > NICK_MOST + 0.5:
            continue
        run = [k, (k + 1) % n]
        while len(run) < n and off(c[(run[0] - 1) % n]) <= 0.6:
            run.insert(0, (run[0] - 1) % n)
        while len(run) < n and off(c[(run[-1] + 1) % n]) <= 0.6:
            run.append((run[-1] + 1) % n)
        spread = [along(c[i]) for i in run]
        if min(spread) - NICK_MOST <= along((x, y)) <= max(spread) + NICK_MOST and sorted(run) not in map(sorted, out):
            out.append(run)
    return out


def drop_nicks(points, ends, flags, amount, corners=False):
    """둥글린 모양(한 굵기 · 둥근 정도: amount는 100이 1, 정수 자리)에 낀 작은 턱을 없앤다. 두 획의 겹친 변 · 곡선(ㄱ의 가로획 끝을 세로획의 모서리 곡선에 맞춰
    깎은 것)은 정수로 맞추며 1단위 안팎에서 엇갈려, 둥근 모서리나 이어지는 변에 계단이 남는다(끝 · 콕 · 니 굵기 100, 께 굵기 900의 윗변). 턱마다 둘레의 점을
    하나씩 이웃한 정수 자리로 옮겨 보고(계단의 높이만큼, 많아야 NICK_MOST) 굽이침이 적으면서 보이는 넓이가 가장 적게 달라지는 것을 쓴다. 새로 꺾이는 모서리가
    NICK_BEND를 넘거나, 턱의 꺾임이 NICK_GONE만큼 없어지지 않거나, 획의 붙음이 달라지면 그대로 둔다. 곧게 이어지는 긴 두 변의 계단(搔 굵기 200의 가로획)은
    한쪽 끝만 옮기면 변이 기울므로, 그렇게 없애지 못하면 변 하나를 통째로 옮긴다. corners: 정수로 맞추다 새로 선 뾰족한 모서리도 턱처럼 없앤다(賛 굵기 500).
    돌려주는 값: 새 좌표(바뀐 것이 없으면 None)."""
    cs, moved = split_contours(points, ends, flags), False
    box = lambda c, m: (min(p[0] for p in c) - m, min(p[1] for p in c) - m, max(p[0] for p in c) + m, max(p[1] for p in c) + m)

    def look(near, moves, x, y, far, corner):
        """점을 moves({(윤곽, 점): (dx, dy)})만큼 옮겼을 때 윤곽 near를 합친 모양의 굽이침(테두리마다 볼록하게 꺾인 합과 오목하게 꺾인 합 가운데 적은 쪽, 도.
        작은 조각 · 구멍은 하나에 HOLE_TURN), (x, y)에서 far 안의 볼록한 모서리가 EASE_TO를 넘은 합과 가장 큰 각, 획의 덩어리 · 구멍 수, 넓이. 굽이침을 턱의
        크기로 재면 각이 조금 달라져 턱으로 세지 않게 된 것을 없어진 것으로 알고(껭 굵기 900), 턱 가까이에서만 재면 옮긴 점 쪽이 불룩해진 것을 모른다(哩 굵기 500)."""
        new = {i: list(cs[i]) for i in near}
        for (i, k), (dx, dy) in moves.items():
            p = new[i][k]
            new[i][k] = (p[0] + dx, p[1] + dy, p[2])
        shape, wave, net = union_of([new[i] for i in near]), 0.0, [0.0]
        for wk in bare_walks(shape):
            bend = soft_turns(wk)
            up = sum(a for a in bend if a > 0)
            wave += min(up, up - sum(bend))
            net += [math.degrees(wk.net(k, WIN * amount)) for k, q in enumerate(wk.q) if wk.turn[k] > 0 and abs(q[0] - x) <= far and abs(q[1] - y) <= far]
        over = sum(a - EASE_TO for a in net if a > EASE_TO)
        return math.degrees(wave) + HOLE_TURN * len(specks(shape)) + (over if corner else 0.0), over, max(net), _topo(shape), _area(shape)

    for _ in range(3):   # 한 곳을 옮기면 바로 옆의 턱이 달라진다(쌕 굵기 450: 13단위 떨어진 두 곳) → 옮긴 것이 없을 때까지 다시 본다
        shape = union_of(cs)
        spots = [(d, x, y, turn, False) for x, y, d, turn in nicks(shape, angle=True) if d >= NICK_SEEN]
        if corners:
            spots += [(STEP_SHARE, c["x"], c["y"], c["deg"] - EASE_TO, True)
                      for c in sharp_corners(shape, win=WIN * amount, min_deg=SHARP_DEG - 0.5, walks=bare_walks(shape))]
        again, seen = False, []
        for d, x, y, turn, corner in sorted(spots, key=lambda s: -s[0]):
            if any(math.hypot(x - a, y - b) <= 6 for a, b in seen):
                continue
            seen.append((x, y))
            near = [i for i, c in enumerate(cs) for b in (box(c, 30),) if b[0] <= x <= b[2] and b[1] <= y <= b[3]]
            groups = []   # 옮길 점: 같은 윤곽에서 겹쳐 있는 점은 함께 옮긴다
            for i in near:
                for k, p in enumerate(cs[i]):
                    if math.hypot(p[0] - x, p[1] - y) <= NICK_NEAR:
                        g = next((g for g in groups if g[0][0] == i and math.dist(cs[i][g[0][1]][:2], p[:2]) < 0.75), None)
                        groups.append([(i, k)]) if g is None else g.append((i, k))
            groups = sorted(groups, key=lambda g: math.dist(cs[g[0][0]][g[0][1]][:2], (x, y)))[:14]
            spread = lambda s: {p: v for g, v in zip(groups, s) if any(v) for p in g}
            most = max(1, min(NICK_MOST, math.ceil(d / STEP_SHARE - 0.25)))
            ways = [(a, b) for a in range(-most, most + 1) for b in range(-most, most + 1)]
            shift, moves = [(0, 0)] * len(groups), None
            first, bent, top, parts, area = look(near, {}, x, y, NICK_ROUND, corner)
            best, limit = first, max(top + 1, NICK_BEND)
            while first - best < turn - 2.0:   # 턱이 꺾인 만큼 없어지면 그만 찾는다
                pick = None
                for m, (u, v) in enumerate(shift):
                    for a, b in ways:
                        if (a, b) == (u, v):
                            continue
                        s = shift[:m] + [(a, b)] + shift[m + 1:]
                        left, over, top, now, size = look(near, spread(s), x, y, NICK_ROUND, corner)
                        cost = left + max(0.0, over - bent) + NICK_COST * sum(math.hypot(*t) for t in s) + NICK_AREA * abs(size - area)
                        if top <= limit and now == parts and (pick is None or cost < pick[0]):
                            pick = (cost, left, s)
                if pick is None or pick[1] > best - 3.0:
                    break
                best, shift = pick[1], pick[2]
            if any(map(any, shift)) and first - best >= NICK_GONE * turn:
                moves = spread(shift)
            elif not corner:
                pick = None
                for i, run in [(i, run) for i in near for run in _edges_at(cs[i], x, y)]:
                    (ax, ay), (bx, by) = cs[i][run[0]][:2], cs[i][run[-1]][:2]
                    b0 = box([cs[i][k] for k in run], 5)
                    wide = [j for j, c in enumerate(cs) for b in (box(c, 0),) if b[0] <= b0[2] and b[2] >= b0[0] and b[1] <= b0[3] and b[3] >= b0[1]]
                    wide = sorted({*wide, *near})
                    first, bent, top, parts, area = look(wide, {}, x, y, 9999.0, False)
                    limit = max(top + 1, NICK_BEND)
                    for s in (s for n in range(1, most + 1) for s in (n, -n)):
                        way = (0, s) if abs(bx - ax) > abs(by - ay) else (s, 0)
                        trial = {(i, k): way for k in run}
                        left, over, top, now, size = look(wide, trial, x, y, 9999.0, False)
                        cost = left - first + max(0.0, over - bent) + 0.01 * abs(size - area)
                        if first - left >= NICK_GONE * turn and top <= limit and now == parts and (pick is None or cost < pick[0]):
                            pick = (cost, trial)
                moves = pick and pick[1]
            if moves:
                for (i, k), (dx, dy) in moves.items():
                    p = cs[i][k]
                    cs[i][k] = (p[0] + dx, p[1] + dy, p[2])
                again = moved = True
        if not again:
            break
    return [(p[0], p[1]) for c in cs for p in c] if moved else None


def knot_model(pts, ends, flags, knots, tol=ZERO_TOL):
    """고른 마디로 만든 모형: 주 마스터의 점과 마디의 보정(knot_deltas). 보정이 모두 0인 마디는 뺀다."""
    out = {(w, r): pts[(w, r)] for w in MASTER_WEIGHTS for r in ROND_MASTERS}
    deltas = {}
    for k in knots:
        if k in MASTER_WEIGHTS:
            continue
        d50, d100 = knot_deltas(pts, ends, k, tol)
        if not any(dx or dy for d in (d50, d100) for dx, dy in d):
            continue
        deltas[k] = (d50, d100)
        out[(k, 0)] = main_point(pts, k, 0)
        for r, d in ((50, d50), (100, d100)):
            out[(k, r)] = [(mx + dx, my + dy) for (mx, my), (dx, dy) in zip(main_point(pts, k, r), d)]
    return {"pts": out, "ends": ends, "flags": flags, "knots": sorted(set(MASTER_WEIGHTS) | set(deltas)), "deltas": deltas}


def without_nicks(model):
    """주 마스터와 마디의 모양(둥근 정도 50 · 100)에 낀 작은 턱을 없앤 모형(drop_nicks). 바뀐 것이 없으면 None. 마디의 보정(정수)은 그대로 두므로 마디는
    주 마스터에서 옮긴 만큼 따라간다: 이은 구간 전체에서 턱이 함께 없어진다. 그 사이 굵기에만 서는 턱(學 굵기 800: 묻혀 있던 획의 귀퉁이가 굵어지며 사선 밖으로
    2단위 나왔다가 다시 묻힌다)은 가장 큰 굵기부터 마디로 더해 없앤다. 그 마디의 모양은 이은 모양에서 턱 둘레의 점만 옮긴 것이다. 주 마스터에서 옮긴 점이 사이
    굵기에 턱을 만들고 거기서 없애지 못하면(賛 굵기 500), 주 마스터를 고치기 앞의 모양에서 시작한 것을 쓴다."""
    ends, flags, start, moved = model["ends"], model["flags"], model, False
    def depth(p, r=None):
        """남은 턱 가운데 가장 큰 것. r(둥근 정도)을 주면 검사의 한도를 넘는 뾰족한 모서리가 있을 때 1을 더한다."""
        shape = union_of(split_contours(p, ends, flags))
        worst = max((n[2] for n in nicks(shape)), default=0.0)
        return worst + (r is not None and bool(sharp_corners(shape, win=WIN * r / 100, min_deg=SHARP_DEG - 0.5, walks=bare_walks(shape))))

    def shape_at(w, r, enough):
        """굵기 w(마디나 사이 굵기)의 모양: (남은 턱의 크기, 좌표: 주 마스터만으로 이은 점에서 정수만큼). 지금 모형에서 enough 아래로 줄지 않으면
        고치기 앞의 모형에서도 해 본다."""
        best = None
        for m in (model, start) if model is not start else (model,):
            p = [(mx + round(x - mx), my + round(y - my)) for (x, y), (mx, my) in zip(model_point(m, w, r), main_point(model["pts"], w, r))]
            p = drop_nicks(p, ends, flags, r / 100, True) or p
            d = depth(p, r)
            if best is None or d < best[0] - 0.01:
                best = (d, p)
            if d < enough:
                break
        return best

    def with_knots(new):
        pts = {**model["pts"], **new}
        return {**model, **knot_model(pts, ends, flags, sorted({*model["knots"], *(w for w, _ in new)}), 0.5)}

    pts = dict(model["pts"])
    for w in MASTER_WEIGHTS:
        for r in ROND_MASTERS[1:]:
            new = drop_nicks(pts[(w, r)], ends, flags, r / 100)
            if new is not None:
                pts[(w, r)], moved = new, True
    if moved:
        for w, both in model["deltas"].items():
            for r, d in zip(ROND_MASTERS[1:], both):
                pts[(w, r)] = [(mx + dx, my + dy) for (mx, my), (dx, dy) in zip(main_point(pts, w, r), d)]
        model = {**model, **knot_model(pts, ends, flags, model["knots"], 0.5)}
    new = {(w, r): shape_at(w, r, NICK_SEEN)[1] for w in model["deltas"] for r in ROND_MASTERS[1:]}
    if any(p != model["pts"][k] for k, p in new.items()):
        model, moved = with_knots(new), True
    seen, left, tries = {}, set(), {}   # 남은 턱의 크기, 없애지 못해 두고 온 굵기, 해 본 횟수
    while True:
        for w in ALL_WEIGHTS:
            for r in ROND_MASTERS[1:]:
                if (w, r) not in seen and w not in left and w not in model["knots"]:
                    seen[(w, r)] = depth(model_point(model, w, r))
        deep, w = max(((d, w) for (w, r), d in seen.items()), default=(0.0, 0))
        if deep < NICK_MID:
            return model if moved else None
        left.add(w)
        tries[w] = tries.get(w, 0) + 1
        lo, hi = max(k for k in model["knots"] if k < w), min(k for k in model["knots"] if k > w)
        new = {(w, r): shape_at(w, r, NICK_MID) for r in ROND_MASTERS[1:]}
        better = any(d < seen[k] - 0.05 for k, (d, _) in new.items())
        if better and all(d < max(seen[k] + 0.02, NICK_MID) for k, (d, _) in new.items()):   # 다른 둥근 정도가 나빠지면 더하지 않는다(藝 굵기 800)
            model, moved = with_knots({k: p for k, (_, p) in new.items()}), True
            seen = {k: d for k, d in seen.items() if not lo < k[0] < hi}
            left = {k for k in left if not lo < k < hi or tries[k] > 1}   # 이웃에 마디가 생겨 모양이 달라진 굵기는 한 번 더 본다
        seen = {k: d for k, d in seen.items() if k[0] != w}


def smooth_left(model, rule, stems, look=FINE_WEIGHTS, old=None):
    """검사가 뾰족한 모서리나 덜 둥근 모서리를 잡은 글자에서 그 자리를 편다(ease). 글꼴이 내는 점(model_point: 마디의 보정이 정수라, 마디를 고를 때 본 점과 0.5단위까지
    다르다)으로 굵기 look(하나라도 남았으면 25 간격 모두)을 다시 재며, 주 마스터 → 정한 마디 → 그 사이 굵기 차례로 본다(앞에서 펴면 뒤의 것이 대개 함께
    없어진다). 사이 굵기에만 남으면 그 굵기를 마디로 더하되 이은 모양에서 남은 자리만 편 것을 쓴다: 직접 둥글린 모양으로 바꾸면 획 머리가 그 굵기에서만
    솟는다(篇 굵기 150: 13단위). 정한 마디는 빼지 않는다. 남은 자리가 없으면 모양은 그대로고 검사표만 다시 낸다.
    old: 작은 턱을 없애기 앞의 모형(이미 검사했다). 주면 옮긴 점의 둘레만 다시 보고, 걸린 것이 없으면 검사표도 앞의 것을 그대로 둔다."""
    ends, flags, pts, knots = model["ends"], model["flags"], dict(model["pts"]), list(model["knots"])
    bare, tries, first, owed = {}, {}, set(knots) - set(MASTER_WEIGHTS), None

    def spots(points, w, r, only=None):
        """그 굵기에서 내는 모양에 남은 자리: [(x, y, 창, 멈추는 각)]: 뾰족한 모서리와 덜 둥근 모서리. only: 이 번호의 윤곽만 합쳐서 본다."""
        part = lambda cs: cs if only is None else [cs[i] for i in only]
        if (w, only) not in bare:
            s0 = union_of(part(split_contours(main_point(pts, w, 0), ends, flags)))
            bare[(w, only)] = (s0, sharp_corners(s0, min_deg=25.0))
        shape, amount = union_of(part(split_contours(points, ends, flags))), r / 100
        walks = true_walks(shape)
        found = [(c["x"], c["y"], WIN * amount, EASE_TO) for c in sharp_corners(shape, win=WIN * amount, min_deg=SHARP_DEG - 0.5, walks=walks)]   # 글꼴의 점은 0.01단위까지 달라 각이 조금 흔들린다
        for c in under_rounded(bare[(w, only)][0], shape, stem_at(stems, w), amount, walks=walks, s_corners=bare[(w, only)][1]):
            win, far = REL * 0.5 * c["t"] * math.radians(SHARP_DEG) / 2, max(6.0, 0.5 * c["t"]) + 12.0   # under_rounded가 재는 창과 거리
            at = max(((wk.net(k, win), q) for wk in walks for k, q in enumerate(wk.q) if math.hypot(q[0] - c["x"], q[1] - c["y"]) <= far), default=None)
            if at is not None:
                found.append((*at[1], win, EASE_SLOW))
        return found

    def onto(points, w, r):
        """굵기 w를 마디로 담을 때 글꼴이 내게 될 점: 보정(주 마스터만으로 이은 점과의 차이)을 정수로 맞춘 것. 좌표를 따로 정수로 만들면 두 번 반올림되어 가까운 점끼리 1단위씩
        어긋난다(獻 굵기 850: 2단위 간격의 세 점이 물결졌다)."""
        return [(mx + round(x - mx), my + round(y - my)) for (x, y), (mx, my) in zip(points, main_point(pts, w, r))]

    def borrowed(w, r, found):
        """마디 굵기 w에서 남은 자리의 획만 양옆 마디를 이은 모양으로 바꾼 점(남은 자리가 줄지 않거나 획이 붙고 끊기면 None). 직접 둥글린 모양이 그 굵기에서만
        다른 자리다(鱇 굵기 725: 세로획 밖으로 막 나온 모서리가 드러난 만큼만 작게 둥글어졌다: 양옆 굵기에서는 큰 곡선이다)."""
        lo, hi = max(k for k in model["knots"] if k < w), min(k for k in model["knots"] if k > w)
        mixed = _mix(model["pts"][(lo, r)], model["pts"][(hi, r)], (wnorm(w) - wnorm(lo)) / (wnorm(hi) - wnorm(lo)))
        mixed = onto(mixed, w, r)
        new, start = list(pts[(w, r)]), 0
        for e in ends:
            if any(math.hypot(new[i][0] - x, new[i][1] - y) <= EASE_NEAR for i in range(start, e + 1) for x, y, _, _ in found):
                new[start:e + 1] = mixed[start:e + 1]
            start = e + 1
        if len(spots(new, w, r)) >= len(found):
            return None
        was, now = (topology(bare[(w, None)][0], union_of(split_contours(p, ends, flags))) for p in (pts[(w, r)], new))
        return new if all(now[k] <= was[k] for k in ("merged", "split", "holes")) else None

    def whole(w, r):   # 지금 모형이 굵기 w에서 내는 점(마디로 담을 수 있는 꼴)
        return onto(model_point(model, w, r), w, r)

    def again(w, r):
        """작은 턱을 없애며 옮긴 점(old와 다른 점)의 둘레에 남은 자리: 그 둘레를 지나는 윤곽만 합쳐서 본다. 나머지는 옮기기 앞에 이미 보았다."""
        now, was, far, boxes, rows, n = model_point(model, w, r), model_point(old, w, r), 20.0 + 0.1 * stem_at(stems, w), [], [], 0
        for e in ends:
            row, n = now[n:e + 1], e + 1
            rows.append(row)
            for i, p in enumerate(row):
                if p != was[e + 1 - len(row) + i]:   # 옮긴 점과 앞뒤 두 점이 차지하는 자리
                    xs, ys = zip(*(row[(i + d) % len(row)] for d in range(-2, 3)))
                    boxes.append((min(xs), min(ys), max(xs), max(ys)))
        meet = lambda box, xs, ys, by: box[0] - by <= max(xs) and min(xs) <= box[2] + by and box[1] - by <= max(ys) and min(ys) <= box[3] + by
        only = tuple(i for i, row in enumerate(rows) if any(meet(box, *zip(*row), far) for box in boxes))
        return [s for s in spots(now, w, r, only) if any(meet(box, s[:1], s[1:2], far / 2) for box in boxes)] if boxes else []

    def settle():
        """처음에 잡혔지만 이웃 굵기를 펴며 한도 아래로 내려간 자리(owed) 가운데 턱이 아직 보이는 것을 하나 편다(郛 굵기 200: 2단위). 폈으면 True."""
        nonlocal knots
        while owed:
            w, r = min(owed)
            found = owed.pop((w, r))
            new = ease(whole(w, r), ends, flags, found, EASE_SEEN) if (w, r) not in tries else None
            if new is not None:
                if w not in knots:
                    pts.update({(w, q): whole(w, q) for q in ROND_MASTERS[1:]})
                    knots = sorted([*knots, w])
                pts[(w, r)], tries[(w, r)] = new, 1
                return True
        return False

    while True:
        model = {**model, **knot_model(pts, ends, flags, knots, 0.5)}   # 이미 정한 보정은 정수 그대로다(1단위짜리를 다시 0으로 만들지 않는다)
        left = {(w, r): v for w in (FINE_WEIGHTS if tries else look) for r in ROND_MASTERS[1:] if tries.get((w, r), 0) < 3
                for v in (spots(model_point(model, w, r), w, r) if old is None else again(w, r),) if v}
        if left and old is not None:   # 걸린 것이 있으면 처음부터 모두 본다
            old = None
            continue
        out = {(w, r): whole(w, r) for w in FINE_WEIGHTS for r in ROND_MASTERS[1:]} if left else {}
        owed = dict(left) if owed is None else owed
        if not left and settle():
            continue
        if not left:
            if tries or any(q["sharp"] or q["under"] for by in model["qa"].values() for q in by.values()):
                audit = auditor(pts, ends, flags, rule, stems)
                model["qa"] = {w: {r: audit(model_point(model, w, r), w, r) for r in ROND_MASTERS[1:]} for w in model["qa"]}
            return model
        todo = [k for k in left if k[0] in MASTER_WEIGHTS] or [k for k in left if k[0] in knots]
        if not todo:
            most = max(dict.fromkeys(w for w, _ in left), key=lambda w: (sum(len(v) for (u, _), v in left.items() if u == w), -w))
            pts.update({(most, r): out[(most, r)] for r in ROND_MASTERS[1:]})
            knots, todo = sorted([*knots, most]), [k for k in left if k[0] == most]
        for w, r in todo:   # 펴고 나서 정수로 만들며 다시 꺾일 수 있어 세 번까지 본다
            tries[(w, r)] = tries.get((w, r), 0) + 1
            new = borrowed(w, r, left[(w, r)]) if w in first and tries[(w, r)] == 1 else None
            new = ease(out[(w, r)], ends, flags, left[(w, r)]) if new is None else new
            if new is not None:
                pts[(w, r)] = new


def _model(sharp3, rule, stems, candidates, problems=None, whole=False):
    """후보 굵기 candidates를 주 마스터와 함께 한 번에 둥글려, 마디를 고르고 보정을 만든다(glyph_model의 한 단계)."""
    ws = sorted(set(MASTER_WEIGHTS) | set(candidates))
    sharp = {w: sharp_at(sharp3, w) for w in ws}
    masters, info = glyph_masters(sharp, rule, stems, problems, weights=ws, whole=whole)
    _, ends, flags = masters[(400, 50)]
    for key, (_, en, fl) in masters.items():
        assert fl == flags and en == ends, f"{key}에서 점 구조가 다르다"
    pts = {key: m[0] for key, m in masters.items()}
    knots, table = pick_knots(pts, ends, flags, rule, stems, candidates)
    return {**knot_model(pts, ends, flags, knots), "info": info, "qa": table}


def broken_between(model, weights):
    """모형이 굵기 weights에서 내는 모양 가운데 구조(획이 붙음·끊김·구멍 수)가 각진 모양과 달라지거나, 양옆 후보 굵기에는
    (MID_NEAR 안에) 없는 뾰족한 모서리가 서는 굵기. 뒤의 것은 두 굵기에서 점이 놓인 자리가 달라 그 사이에서만 턱이 지는 곳이다(釖 125: 100과 150은 매끈한데 金의
    꼭지에 5단위 턱이 섰다)."""
    ends, flags, bad, qa = model["ends"], model["flags"], [], model["qa"]
    for m in weights:
        s0 = union_of(split_contours(model_point(model, m, 0), ends, flags))
        lo, hi = max((w for w in qa if w < m), default=None), min((w for w in qa if w > m), default=None)
        for r in ROND_MASTERS[1:]:
            shape = union_of(split_contours(model_point(model, m, r), ends, flags))
            t = topology(s0, shape)
            old = [c for w in (lo, hi) if w is not None for c in qa[w][r]["sharp"]]
            if t["merged"] or t["split"] or t["holes"] or any(
                    all(math.hypot(c["x"] - o["x"], c["y"] - o["y"]) > MID_NEAR for o in old) for c in sharp_corners(shape, win=WIN * r / 100)):
                bad.append(m)
                break
    return bad


def glyph_model(sharp3, rule, stems, problems=None, whole=False):
    """글자 하나의 가변 모형: 주 마스터 9곳의 점과, 사이 굵기 마디의 보정.
    sharp3: 주 마스터 굵기의 각진 윤곽. rule·stems는 ALL_WEIGHTS의 굵기를 모두 갖춰야 한다.
    whole: 글자 전체를 한 묶음으로 둥글린다(one_stroke: 문장 부호).
    1단계: 후보 굵기(KNOT_STEP 간격)에서 마디를 고른다. 2단계: 후보 사이 한가운데 굵기에서 글꼴이 내는 모양의 구조가
    깨지거나(획이 붙음·끊김·구멍) 뾰족한 모서리가 새로 서면 그 굵기를 후보에 더해 처음부터 다시 한다: 획이 막 닿는 굵기 같은 좁은 구간을 잡는다.
    3단계: 그래도 뾰족하거나 덜 둥근 자리가 남으면 그 자리만 펴고(smooth_left), 정수로 맞추며 생긴 작은 턱을 없앤다(without_nicks). 걸린 것이 없는 글자는 점 하나도 바뀌지 않는다.
    돌려주는 값: {"pts": {(굵기, 둥근 정도): 좌표}(주 마스터와 마디: 마디의 값은 글꼴이 그 위치에서 내는 점이다), "ends", "flags",
    "knots": [굵기…](주 마스터 포함), "deltas": {마디: (d50, d100)}, "info": 모서리 수, "qa": {굵기: {둥근 정도: 검사 결과}}}."""
    found = []
    model = _model(sharp3, rule, stems, CANDIDATES, found, whole)
    extra = broken_between(model, [(a + b) / 2 for a, b in zip(ALL_WEIGHTS, ALL_WEIGHTS[1:])])
    if extra:
        found = []
        rule, stems = rule_at(rule, extra), {**stems, **{w: stem_at(stems, w) for w in extra}}
        model = _model(sharp3, rule, stems, sorted(CANDIDATES + extra), found, whole)
    # 마디가 없는 구간은 위의 검사가 글꼴의 점 그대로 본 것이라 다시 재지 않는다(마디의 보정을 정수로 맞추며 달라지는 것은 마디가 있는 구간뿐이다)
    look = [w for a, b in zip(MASTER_WEIGHTS, MASTER_WEIGHTS[1:]) if any(a < k < b for k in model["knots"]) for w in FINE_WEIGHTS if a < w < b]
    if extra or any(q["sharp"] or q["under"] or q["near"] for by in model["qa"].values() for q in by.values()):
        look = FINE_WEIGHTS
    old = None
    for turn in range(3):   # 남은 자리를 편 뒤 작은 턱을 없애고, 점을 옮겼으면 다시 본다(마지막은 늘 smooth_left의 검사로 끝난다)
        if look:
            model = smooth_left(model, rule, stems, look, old)
        new = without_nicks(model) if turn < 2 else None
        if new is None:
            break
        old, model, look = model, new, FINE_WEIGHTS
    if problems is not None:
        problems += found
    return model


def model_point(model, w, r):
    """모형이 굵기 w·둥근 정도 r에서 내는 점(글꼴의 보간과 같은 식: 굵기는 마디 사이 직선, 둥근 정도는 0·50·100 사이 직선).
    델타를 줄이지 않고 담으므로(make_glyph) 글꼴 파일이 내는 점과 같다."""
    knots, pts = model["knots"], model["pts"]
    lo, hi = max(k for k in knots if k <= w), min(k for k in knots if k >= w)
    tw = 0.0 if lo == hi else (wnorm(w) - wnorm(lo)) / (wnorm(hi) - wnorm(lo))
    r0, r1 = (0, 50) if r <= 50 else (50, 100)
    tr = (r - r0) / (r1 - r0)
    return _mix(_mix(pts[(lo, r0)], pts[(hi, r0)], tw), _mix(pts[(lo, r1)], pts[(hi, r1)], tw), tr)


def make_glyph(name, raw, adv, scale, rule, stems, whole=False):
    """글리프 하나의 기본 윤곽과 gvar 델타 묶음을 만든다. 돌려주는 값은 프로세스 사이로 넘길 수 있는 값만 쓴다.
    whole: 글자 전체를 한 묶음으로 둥글린다(glyph_task가 one_stroke로 정해 일감에 싣는다)."""
    advs = {w: round(adv[w] * scale) for w in MASTER_WEIGHTS}
    out = {"name": name, "advs": advs, "coords": [], "ends": [], "flags": [], "tuples": [], "corners": 0, "terms": 0, "bad": 0,
           "ymin": 0, "ymax": 0, "qa": {}, "knots": [], "low": {}}
    sharp = sharp_masters(raw, scale, stems if whole else None, stems)
    if not sharp[400]:
        return out
    problems = []
    try:
        model = glyph_model(sharp, rule, stems, problems, whole)
    except AssertionError as e:
        raise AssertionError(f"{name}: {e}") from None
    pts, ends, flags, knots = model["pts"], model["ends"], model["flags"], model["knots"]
    out["corners"], out["terms"] = model["info"]["corners"], model["info"]["terms"]
    out["low"] = {k: v for k, v in model["info"].get("low", {}).items() if v}   # 엔진이 붙음·드러난 모서리 때문에 낮춘 처리 수
    out["bad"] = len(problems)
    out["knots"] = [k for k in knots if k not in MASTER_WEIGHTS]
    d0 = (400, 50)
    base = pts[d0]
    out["coords"], out["ends"], out["flags"] = base, ends, flags
    ys = [y for co in pts.values() for _, y in co]
    out["ymin"], out["ymax"] = math.floor(min(ys)), math.ceil(max(ys))
    # 모양 검사(shapecheck.py): 굵기 17곳 × 둥근 정도 50·100에서 글꼴이 내는 모양을 같은 굵기의 각진 모양과 견준 결과
    out["qa"] = {w: {r: brief(q) for r, q in by_r.items()} for w, by_r in model["qa"].items()}

    def delta(terms):
        acc = [[0, 0] for _ in base]
        for sign, key in terms:
            for o, (x, y) in zip(acc, pts[key]):
                o[0] += sign * x
                o[1] += sign * y
        return [tuple(o) for o in acc]

    regions = [
        ({"wght": W_NEG}, delta([(1, (100, 50)), (-1, d0)]), advs[100] - advs[400]),
        ({"wght": W_POS}, delta([(1, (900, 50)), (-1, d0)]), advs[900] - advs[400]),
        ({"ROND": W_NEG}, delta([(1, (400, 0)), (-1, d0)]), 0),
        ({"ROND": W_POS}, delta([(1, (400, 100)), (-1, d0)]), 0),
    ]
    for w, wr in ((100, W_NEG), (900, W_POS)):      # 굵기 × 둥근 정도(겹치는 몫)
        for r, rr in ((0, W_NEG), (100, W_POS)):
            regions.append(({"wght": wr, "ROND": rr}, delta([(1, (w, r)), (-1, (w, 50)), (-1, (400, r)), (1, d0)]), 0))
    # 마디: 굵기 축에서 앞 마디-이 마디-뒤 마디를 잇는 삼각형 영역에 보정을 싣는다. 둥근 정도 0에서는 보정이 0이어야 하므로
    # (둥근 정도 상관없는 몫 d50) + (둥근 정도 0쪽 영역 −d50) + (둥근 정도 100쪽 영역 d100 − d50)의 세 묶음으로 나눈다.
    for i, k in enumerate(knots):
        if k in MASTER_WEIGHTS:
            continue
        tent = (wnorm(knots[i - 1]), wnorm(k), wnorm(knots[i + 1]))
        d50, d100 = model["deltas"][k]
        regions.append(({"wght": tent}, d50, 0))
        regions.append(({"wght": tent, "ROND": W_NEG}, [(-dx, -dy) for dx, dy in d50], 0))
        regions.append(({"wght": tent, "ROND": W_POS}, [(bx - ax, by - ay) for (ax, ay), (bx, by) in zip(d50, d100)], 0))
    for axes, deltas, dadv in regions:
        if not dadv and not any(dx or dy for dx, dy in deltas):
            continue
        tv = TupleVariation(axes, deltas + [(0, 0), (dadv, 0), (0, 0), (0, 0)])
        # IUP 최적화는 좌표 끝에 위상 점 4개(폭·높이)가 붙은 목록을 받는다(윤곽 끝점에는 넣지 않는다). 이웃 점에서 똑같이 나오는 차이만 뺀다(tolerance 0):
        # 흔히 쓰는 0.5단위를 허용하면 둥근 머리의 끝점이 0.5단위 밀려 검사에 없던 31° 모서리가 글꼴 파일에만 섰고(춲 · 깁 굵기 100), 용량은 0.1-1.5%만 준다
        tv.optimize(base + [(0, 0)] * 4, ends, tolerance=0.0)
        out["tuples"].append((axes, list(tv.coordinates)))
    return out


def flaws(r):
    """make_glyph 결과의 모양 검사에서 잡힌 곳의 수: 뾰족한 모서리 · 덜 둥근 모서리 · 홈 · 평평한 획 끝(옆 변이 짧은 것은 뺀다) · 붙음 · 끊김 · 구멍 수 변화."""
    return sum(len(q["sharp"]) + len(q["under"]) + len(q["notch"]) + sum(1 for f in q["flat"] if f[4] >= 1) + bool(q["merged"]) + bool(q["split"]) + bool(q["holes"])
               for by in r["qa"].values() for q in by.values() if q)


def better_glyph(name, raw, adv, scale, rule, stems, _):
    """라틴 크기의 글자: 획마다 둥글려 보고, 흠이 있으면 글자 전체를 한 덩이로도 둥글려 흠이 적은 쪽을 쓴다(같으면 획마다).
    한글 · 한자는 획이 서로 영향을 주지 않는다는 원칙대로 언제나 획마다 둥글린다. 라틴 글자는 다르다: Allo가 N · M · W의 꺾인 끝을 둥근 머리 하나로 그리는데,
    원본의 윤곽은 기둥과 빗금을 따로 그려 끝이 어긋나게 겹쳐 있어, 획마다 둥글리면 한 끝에 머리가 둘 서거나(м · ꟿ) 갈고리를 이은 자리가 파인다(Ɲ · ɧ)."""
    r = make_glyph(name, raw, adv, scale, rule, stems)
    if not flaws(r):
        return r
    other = make_glyph(name, raw, adv, scale, rule, stems, True)
    return {**other, "whole": True} if flaws(other) < flaws(r) else r


def settled(tasks, m, rule):
    """검사에서 일감을 다시 계산할 때: 만들어 보고 정하는 글자(None)의 방식을 정해 넣은 일감들."""
    st = {w: stem_at(m.stems, w) for w in ALL_WEIGHTS}
    return [(n, r, a, bool(better_glyph(n, r, a, m.scale, rule, st, None).get("whole")) if whole is None else whole) for n, r, a, whole in tasks]


_CTX = {}


def _init_worker(scale, rule, stems):
    _CTX.update(scale=scale, rule=rule_at(rule, ALL_WEIGHTS), stems={w: stem_at(stems, w) for w in ALL_WEIGHTS})


def _work(chunk):
    out = []
    for name, raw, adv, whole in chunk:
        try:
            out.append((better_glyph if whole is None else make_glyph)(name, raw, adv, _CTX["scale"], _CTX["rule"], _CTX["stems"], whole))
        except Exception:  # noqa: BLE001: 한 글자의 예외는 모아서 make_all이 끝에 한꺼번에 알린다
            out.append({"name": name, "error": traceback.format_exc()})
    return out


def make_all(tasks, scale, rule, stems, jobs):
    """[(이름, raw, adv, 글자 전체가 한 획인가)](glyph_task) → {이름: make_glyph 결과}. 작업 프로세스로 나눠 돌린다."""
    chunks = [tasks[i:i + 40] for i in range(0, len(tasks), 40)]
    results, done, t0 = {}, 0, time.time()
    step = max(2000, len(tasks) // 8)
    nxt = step
    if jobs <= 1:
        _init_worker(scale, rule, stems)
        it = map(_work, chunks)
        pool = None
    else:
        pool = Pool(jobs, initializer=_init_worker, initargs=(scale, rule, stems))
        it = pool.imap_unordered(_work, chunks)
    failed = {}
    for res in it:
        for r in res:
            if "error" in r:
                failed[r["name"]] = r["error"]
                log(f"  엔진 예외 {r['name']}: {r['error'].strip().splitlines()[-1]}")
            else:
                results[r["name"]] = r
        done += len(res)
        if done >= nxt:
            log(f"  {done:,}/{len(tasks):,}자 ({time.time() - t0:.0f}s)")
            nxt += step
    if pool is not None:
        pool.close()
        pool.join()
    if failed:
        # 첫 예외에서 멈추면 그 뒤 글자의 예외는 80분짜리 빌드를 다시 돌려야 보인다: 끝까지 돌린 뒤 모아서 알리고 글꼴은 만들지 않는다
        log(next(iter(failed.values())))
        raise SystemExit(f"엔진이 예외를 낸 글자 {len(failed):,}자({', '.join(sorted(failed)[:20])}): 글꼴을 만들지 않았다")
    return results


# ── 글꼴에 덧붙이기 ──
def add_glyphs(font, items, results):
    """만든 글리프를 font에 덧붙인다(glyf·hmtx·gvar·HVAR·GDEF·cmap).
    폭이 굵기마다 다르면(CJK 괄호) HVAR에 굵기 영역을 더해 폭 델타를 넣는다(gvar 위상 점에도 같은 델타가 들어 있다)."""
    from fontTools.ttLib.tables import otTables as ot
    import fontTools.varLib.varStore  # noqa: F401  (VarData.calculateNumShorts를 붙인다)

    for tag in font.keys():
        font[tag]  # 표를 모두 풀어 둔다(글리프 순서를 바꾸기 전에)
    assert dict(font["avar"].segments["ROND"]) == {-1.0: -1.0, 0.0: 0.0, 1.0: 1.0}
    glyf, hmtx, gvar = font["glyf"], font["hmtx"], font["gvar"]
    names = [it[0] for it in items]
    clash = set(names) & set(font.getGlyphOrder())
    assert not clash, f"글리프 이름 충돌: {sorted(clash)[:5]}"
    new_order = font.getGlyphOrder() + names
    font.setGlyphOrder(new_order)
    glyf.glyphOrder = new_order

    hvar = font["HVAR"].table
    store = hvar.VarStore
    axes_tags = [a.axisTag for a in font["fvar"].axes]
    state = {"zero": None, "wvar": None}

    def zero():
        if state["zero"] is None:
            for o, vd in enumerate(store.VarData):
                for i, row in enumerate(vd.Item):
                    if not any(row):
                        state["zero"] = (o << 16) | i
                        return state["zero"]
            vd = store.VarData[0]
            vd.Item.append([0] * vd.VarRegionCount)
            vd.ItemCount = len(vd.Item)
            state["zero"] = len(vd.Item) - 1
        return state["zero"]

    def width_row(advs):
        if state["wvar"] is None:
            first = len(store.VarRegionList.Region)
            for coords in (W_NEG, W_POS):
                reg = ot.VarRegion()
                reg.VarRegionAxis = []
                for tag in axes_tags:
                    ra = ot.VarRegionAxis()
                    ra.StartCoord, ra.PeakCoord, ra.EndCoord = coords if tag == "wght" else (0, 0, 0)
                    reg.VarRegionAxis.append(ra)
                store.VarRegionList.Region.append(reg)
            store.VarRegionList.RegionCount = len(store.VarRegionList.Region)
            vd = ot.VarData()
            vd.VarRegionIndex = [first, first + 1]
            vd.VarRegionCount = 2
            vd.Item, vd.ItemCount = [], 0
            store.VarData.append(vd)
            store.VarDataCount = len(store.VarData)
            state["wvar"] = len(store.VarData) - 1
        vd = store.VarData[state["wvar"]]
        vd.Item.append([advs[100] - advs[400], advs[900] - advs[400]])
        vd.ItemCount = len(vd.Item)
        vd.calculateNumShorts()
        return (state["wvar"] << 16) | (len(vd.Item) - 1)

    stats = {"tuples": 0, "corners": 0, "terms": 0, "varwidth": 0, "bad": [], "ymin": 0, "ymax": 0, "points": 0, "knots": 0,
             "low": {}, "lowered": 0}
    for name in names:
        r = results[name]
        ng = Glyph()
        if r["coords"]:
            ng.numberOfContours = len(r["ends"])
            ng.coordinates = GlyphCoordinates(r["coords"])
            ng.endPtsOfContours = r["ends"]
            ng.flags = bytearray(r["flags"])
            ng.program = ttProgram.Program()
            ng.program.fromBytecode(b"")
            ng.recalcBounds(glyf)
        else:
            ng.numberOfContours = 0
        glyf.glyphs[name] = ng
        advs = r["advs"]
        hmtx.metrics[name] = (advs[400], ng.xMin if r["coords"] else 0)
        if len(set(advs.values())) == 1:
            hvar.AdvWidthMap.mapping[name] = zero()
        else:
            hvar.AdvWidthMap.mapping[name] = width_row(advs)
            stats["varwidth"] += 1
        gvar.variations[name] = [TupleVariation(axes, coords) for axes, coords in r["tuples"]]
        if not r["coords"] and len(set(advs.values())) > 1:      # 빈칸은 윤곽이 없어 폭의 변화만 싣는다
            gvar.variations[name] = [TupleVariation({"wght": c}, [(0, 0), (advs[w] - advs[400], 0), (0, 0), (0, 0)]) for w, c in ((100, W_NEG), (900, W_POS))]
        stats["tuples"] += len(r["tuples"])
        stats["knots"] += len(r["knots"])
        stats["corners"] += r["corners"]
        stats["terms"] += r["terms"]
        for k, v in r["low"].items():
            stats["low"][k] = stats["low"].get(k, 0) + v
        stats["lowered"] += bool(r["low"])
        stats["points"] += len(r["coords"])
        stats["ymin"], stats["ymax"] = min(stats["ymin"], r["ymin"]), max(stats["ymax"], r["ymax"])
        if r["bad"]:
            stats["bad"].append(name)

    gdef = font["GDEF"].table
    if gdef.GlyphClassDef is not None:
        for it in items:        # 폭이 0인 결합 표식은 표식(3), 나머지는 바탕 글자(1)
            gdef.GlyphClassDef.classDefs[it[0]] = 3 if extra_glyphs.is_mark(it[3]) and not any(results[it[0]]["advs"].values()) else 1
    map_chars(font, {c: it[0] for it in items for c in it[3]})
    return stats


def map_chars(font, mapping):
    """코드 포인트 → 글리프를 유니코드 하위 표 모두에 넣는다. 기본 평면 밖 글자가 있는데 형식 12 표가 없으면 만든다."""
    from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

    cmap = font["cmap"]
    if any(c > 0xFFFF for c in mapping) and not any(st.format == 12 for st in cmap.tables):
        full = dict(font.getBestCmap())
        for pid, eid in ((0, 4), (3, 10)):
            st = CmapSubtable.newSubtable(12)
            st.platformID, st.platEncID, st.language, st.cmap = pid, eid, 0, dict(full)
            cmap.tables.append(st)
    for st in cmap.tables:
        if st.isUnicode() and st.format in (4, 12):
            for c, g in mapping.items():
                if st.format == 4 and c > 0xFFFF:
                    continue
                st.cmap[c] = g


def variants(font):
    """글꼴에 실린 이체자 선택 {(글자, 선택 문자): 글리프}: 기본 글자를 그대로 쓰는 것도 넣는다."""
    cm = font.getBestCmap()
    return {(c, vs): g or cm[c] for st in font["cmap"].tables if st.format == 14 for vs, rows in st.uvsDict.items() for c, g in rows}


def add_variants(font, jp, items):
    """한자의 이체자 선택(한자 + 선택 문자: U+793C + U+FE00은 U+FA18의 그림)을 글자표에 싣는다. Pretendard JP의 것 가운데 고를 그림이 우리 글꼴에 이미 있는 것만이다.
    나머지는 일본 자형이라 그림이 없다. 그런 짝은 싣지 않으면 선택 문자가 무시되고 기본 글자가 나온다(유니코드의 약속). 반환: (실은 수, 원본의 수)."""
    from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

    mine, cm, rows, all_ = {it[2]: it[0] for it in items if it[1] == "jp"}, font.getBestCmap(), {}, variants(jp)
    for (c, vs), g in sorted(all_.items(), key=lambda t: (t[0][1], t[0][0])):
        if g in mine and c in cm:
            rows.setdefault(vs, []).append((c, None if mine[g] == cm[c] else mine[g]))
    st = CmapSubtable.newSubtable(14)
    st.platformID, st.platEncID, st.language, st.cmap, st.uvsDict = 0, 5, 0xFF, {}, rows
    font["cmap"].tables.append(st)
    return sum(map(len, rows.values())), len(all_)


def report_qa(items, results):
    """모양 검사 결과를 요약해 찍고, 결함이 있는 글자의 자세한 결과를 build/allo/qa.json에 적는다.
    검사는 글자마다 굵기 17곳(100-900, 50 간격) × 둥근 정도 50·100에서 한 것이다(make_glyph: 글꼴이 그 위치에서 내는 모양).
    구조가 의심스러워 후보에 더한 사이 굵기(25 간격)는 그 글자에서만 검사했으므로 따로 센다."""
    import json

    keys = ("sharp", "under", "notch", "flat")   # flat(평평한 획 끝)은 둥근 정도 100에서만, 옆 변이 끝 변보다 긴 것만 센다(짧은 것은 따로)
    detail, totals = {}, {}
    for kind in LABEL:
        its = [it for it in items if it[4] == kind and results[it[0]]["qa"]]
        if not its:
            continue
        nk = [len(results[it[0]]["knots"]) for it in its]
        log(f"  {LABEL[kind]} {len(its):,}자: 마디: 없는 글자 {sum(1 for v in nk if not v):,}자, 1-2개 {sum(1 for v in nk if 1 <= v <= 2):,}자, "
            f"3개 넘는 글자 {sum(1 for v in nk if v > 2):,}자 (합계 {sum(nk):,}개)")
        rows = {}
        for it in its:
            r = results[it[0]]
            hit = False
            for w, by_r in r["qa"].items():
                row = rows.setdefault(w, {"n": 0, "ends": 0, "stub": 0, **{(rr, k): [0, 0] for rr in (50, 100) for k in keys + ("merged", "split", "holes", "spike")}})
                row["n"] += 1
                for rr, q in by_r.items():
                    row["ends"] += q["ends"]
                    row["stub"] += sum(1 for t in q["flat"] if t[4] < 1)
                    for k in keys:
                        v = sum(1 for t in q[k] if t[4] >= 1) if k == "flat" else len(q[k])
                        if v:
                            row[(rr, k)][0] += v
                            row[(rr, k)][1] += 1
                            hit = True
                    for k in ("merged", "split", "holes"):
                        if q[k]:
                            row[(rr, k)][0] += q[k]
                            row[(rr, k)][1] += 1
                            hit = True
                    if q["spike"] > 40:
                        row[(rr, "spike")][1] += 1
                        hit = True
            if hit:
                detail[it[0]] = {"char": shown(it), "kind": kind, "knots": r["knots"],
                                 "w": {str(w): {str(rr): {k: v for k, v in q.items() if v and k not in ("rem", "add", "ends")} for rr, q in by_r.items()}
                                       for w, by_r in r["qa"].items()
                                       if any(q[k] for q in by_r.values() for k in keys + ("merged", "split", "holes")) or any(q["spike"] > 40 for q in by_r.values())}}
        grid = [w for w in sorted(rows) if w in ALL_WEIGHTS]
        log("    굵기: 둥근 정도 100 뾰족·덜 둥긂·새 홈·평평한 획 끝 | 둥근 정도 50 뾰족·덜 둥긂·새 홈 | 붙음·끊김·구멍·밖으로 나감(글자 수) | 옆 변이 짧은 평평한 끝 ÷ 획 끝 수(참고)   — 곳(글자 수)")
        tot = {(rr, k): [0, 0] for rr in (50, 100) for k in keys + ("merged", "split", "holes", "spike")}
        for w in grid:
            row = rows[w]
            for key in tot:
                tot[key][0] += row[key][0]
                tot[key][1] += row[key][1]
            log(f"    {w:>4}: " + " | ".join("·".join(f"{row[(rr, k)][0]}({row[(rr, k)][1]})" for k in (keys if rr == 100 else keys[:3])) for rr in (100, 50)) + " | "
                + "·".join(str(max(row[(100, k)][1], row[(50, k)][1])) for k in ("merged", "split", "holes", "spike")) + f" | {row['stub']:,} ÷ {row['ends']:,}")
        log("    합계: " + " | ".join("·".join(f"{tot[(rr, k)][0]:,}" for k in (keys if rr == 100 else keys[:3])) for rr in (100, 50)) + " | "
            + "·".join(f"{max(tot[(100, k)][1], tot[(50, k)][1]):,}" for k in ("merged", "split", "holes", "spike"))
            + f" | {sum(rows[w]['stub'] for w in grid):,} ÷ {sum(rows[w]['ends'] for w in grid):,}   (굵기 {len(grid)}곳)")
        extra = [w for w in sorted(rows) if w not in ALL_WEIGHTS]
        if extra:
            log("    후보에 더한 사이 굵기(그 글자만): " + ", ".join(
                f"{w:g}: {rows[w]['n']}자(끊김 {max(rows[w][(100, 'split')][1], rows[w][(50, 'split')][1])}, "
                f"뾰족 {rows[w][(100, 'sharp')][0]})" for w in extra))
        rem = sorted(q["rem"] for it in its for w in MASTER_WEIGHTS for q in (results[it[0]]["qa"][w][100],))
        add = sorted(q["add"] for it in its for w in MASTER_WEIGHTS for q in (results[it[0]]["qa"][w][100],))
        log(f"    깎인 넓이 중앙값 {rem[len(rem) // 2] * 100:.1f}%·최대 {rem[-1] * 100:.1f}%, 더해진 넓이 중앙값 {add[len(add) // 2] * 100:.1f}%·최대 {add[-1] * 100:.1f}% (주 마스터·둥근 정도 100)")
        totals[kind] = {"glyphs": len(its), "knots": sum(nk), "weights": grid,
                        "sum": {f"{rr}:{k}": v for (rr, k), v in tot.items()}}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "qa.json").write_text(json.dumps({"totals": totals, "glyphs": detail}, ensure_ascii=False) + "\n")


# ── Pretendard ss05(Korean localization)를 기본으로 ──
SS05_SUFFIXES = (".case", ".hang")


def glyphs_like(font, ok):
    """바탕 글자가 모두 ok인 글리프들(ok는 코드 포인트를 받는다). 다른 모양('a.1' · 'four.ss01')과 이음 글자('f_i')는 바탕 글자로 본다. 한글과 나란히 서는 글자는 뺀다.
    한 글리프를 여러 글자가 함께 쓰면 하나만 맞아도 된다: Allo의 그리스 문자 Δ는 수학 기호 ∆와 한 글리프다. 글자와 문장 부호가 함께 쓰는 것(’와 ʼ)은 part_codes가 먼저 나눈다."""
    chars = {}
    for c, g in font.getBestCmap().items():
        if not extra_glyphs.wide(c):
            chars.setdefault(g, []).append(c)
    return {g for g in font.getGlyphOrder() if all(any(map(ok, chars.get(n, ()))) for n in g.split(".")[0].split("_"))}


def add_shifted(font, bench, name, dys=None, new=None):
    """글리프 name을 부품으로 하고 위아래로만 옮긴 글리프(이름은 new, 없으면 name에 '.hang'을 붙인 것: extra_glyphs.tagged)를 만든다(모양 · 폭은 그대로). dys: {(굵기, 시각 크기): 옮기는 양}: 자리마다 다르면 부품 위치에 델타를 넣는다.
    Allo의 부호는 시각 크기에 따라서도 높이가 달라진다(소문자의 가운데를 따라 내려간다). 없으면 옮기지 않은 사본이다. bench: extra_glyphs.Bench."""
    from fontTools.ttLib.tables._g_l_y_f import GlyphComponent

    order, glyf, hmtx, hvar, gdef = font.getGlyphOrder(), font["glyf"], font["hmtx"], font["HVAR"].table, font["GDEF"].table.GlyphClassDef
    new = new or extra_glyphs.tagged(font, name, extra_layout.RAISED)
    assert new not in glyf.glyphs, new
    (base,), rows = bench.tuples({s: [v] for s, v in dys.items()}) if dys else ((0,), [])
    comp = GlyphComponent()
    comp.glyphName, comp.x, comp.y, comp.flags = name, 0, base, 0x0002 | 0x0004 | 0x0200
    g = Glyph()
    g.numberOfContours, g.components = -1, [comp]
    order.append(new)
    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    glyf.glyphs[new] = g
    g.recalcBounds(glyf)
    hmtx.metrics[new] = hmtx.metrics[name]
    hvar.AdvWidthMap.mapping[new] = hvar.AdvWidthMap.mapping[name]
    if gdef is not None:
        gdef.classDefs[new] = gdef.classDefs.get(name, 1)
    tvs = [TupleVariation(dict(sup), [(0, d)] + [(0, 0)] * 4) for sup, (d,) in rows]
    for v in font["gvar"].variations.get(name, []):       # 폭의 변화도 함께 싣는다. HVAR에만 있으면 굵기 하나를 떼어 낼 때(고정 굵기 글꼴) 기본 굵기의 폭이 된다
        ph = [p or (0, 0) for p in v.coordinates[-4:]]
        if any(map(any, ph)):
            tvs.append(TupleVariation(dict(v.axes), [(0, 0)] + ph))
    font["gvar"].variations[new] = tvs
    return new


def odd_widths(font, tol=0.51):
    """폭의 변화는 표 두 곳(HVAR, gvar의 폭 점)에 있고 프로그램마다 읽는 곳이 다르다. 두 곳의 폭이 다른 글리프를 자리 다섯에서 찾는다. 반환: {글리프: 가장 큰 차이}."""
    from fontTools.varLib.models import normalizeLocation, piecewiseLinearMap, supportScalar

    axes, seg, out = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes}, font["avar"].segments, {}
    metrics, var = font["hmtx"].metrics, font["gvar"].variations
    spots = [(font.getGlyphSet(location=loc, normalized=False), {t: piecewiseLinearMap(v, seg[t]) if seg.get(t) else v for t, v in normalizeLocation(loc, axes).items()})
             for loc in ({"wght": 700}, {"opsz": 32}, {"opsz": 9, "wght": 900, "ROND": 0}, {"opsz": 20, "wght": 100, "ROND": 100}, {"opsz": 32, "wght": 900, "ROND": 100})]
    for name in font.getGlyphOrder():
        tuples = var.get(name, [])
        for gs, norm in spots:
            w = metrics[name][0]
            for v in tuples:
                k = supportScalar(norm, v.axes)
                if k:
                    a, b = (p or (0, 0) for p in v.coordinates[-4:-2])
                    w += k * (b[0] - a[0])
            d = abs(gs[name].width - w)
            if d > max(tol, out.get(name, 0)):
                out[name] = d
    return out


HYPHEN = 0x2010          # 프로그램이 줄을 나누며 저절로 넣는 붙임표(HTML의 &shy; · CSS의 hyphens)
LEVEL_KINDS = ("Pd", "Ps", "Pe", "Pi", "Pf", "Sm")      # 원본의 ss05에서 빠졌어도 같은 갈래의 부호와 함께 올리는 갈래: 줄표 · 괄호 · 따옴표 · 수학 기호


def apply_ss05(font, pret, wmap, bench, pre=frozenset(), more=()):
    """Pretendard ss05를 시험판에 기본으로 넣는다.

    ss05가 하는 일은 문장부호·기호를 한글 옆에 맞게 위아래로 통째로 옮기는 것이다(모양은 같다, 굵기 · 시각 크기마다 실측: bench).
    - 바꿀 글자마다 Allo 글리프를 부품으로 하고, 세로 가운데가 Pretendard ss05 글리프의 가운데(× 크기 비율)와 같아지게 옮긴
      '.hang' 글리프를 만든다(모양은 Allo 그대로). Allo의 부호는 굵기와 시각 크기마다 가운데가 다르다 → 자리마다 재어 부품 위치에 델타를 넣는다.
    - Pretendard 이동량을 그대로 쓰지 않는다: Allo 괄호는 원래 Pretendard(Inter)보다 85단위 높아 같은 양을 올리면 넘친다.
    - Allo의 '.case'(대문자용)도 쓰지 않는다: ss05 자리와 최대 62단위(•) 다르다.
    - 처음부터 ss05 윤곽으로 넣은 글자(pre: CJK 괄호)와 우리 글꼴에 없는 글자는 건너뛴다.
    - 말줄임표는 옆에 한글이 있을 때만 올린다(원본의 문맥 규칙). 한글과 같은 크기로 넣은 한자 · 가나 · CJK 부호도 한글처럼 본다: '大韓民國…'과 '대한민국…'의 말줄임표가 같은 높이에 온다.
      잇달아 쓴 말줄임표(…… 그래)는 높이가 갈리지 않는다: 원본은 규칙마다 글 전체를 다시 훑어 앞의 것은 두고 뒤의 것만 올린다(…… 그래의 첫째). 여기서는 왼쪽부터 한 번에 정하고, 앞의 것과 같은 높이를 쓴다.
      원본은 마침표 앞의 말줄임표도 올리는데(“…….”), 라틴 글자 · 숫자 뒤에서는(wait….) 두 원본의 기본 모습대로 둔다.
    - 쌍점 · 줄표 · 붙임표 · 기호는 소문자 옆에서는 올리지 않는다(원본의 calt가 ss05로 올린 것을 도로 내리는 규칙: ss05_releases). 'note: a well-known name'의 부호가 Allo · Pretendard와 같은 높이에 놓인다.
      괄호 · 겹화살괄호 · 별표는 원본과 같이 어디서나 올린다. 대문자 · 숫자 사이의 부호는 Allo의 calt가 먼저 '.case'로 바꾼다.
    - 유니코드가 올리는 부호와 같은 글자라고 적고 그림도 같은 것(줄 바꿈 없는 붙임표 U+2011)은 그 부호와 똑같이 다룬다. 원본의 규칙에는 빠져 있어 두 붙임표의 높이가 갈린다.
      같은 갈래(LEVEL_KINDS)의 부호가 원본에서 올리는 부호와 같은 높이에 그려져 있으면 그것도 함께 올린다(—와 ― · <와 ≪ · [와 ⁅).
    - 앞뒤를 볼 때 결합 기호는 건너뛴다: 강세를 적은 'слова́:'의 쌍점도 소문자 옆의 쌍점이다(대문자 곁의 부호는 extra_layout.over_marks). 소문자 말고도 대문자가 아닌 글자(ʰ · ʼ · ː · ª) 옆에서는 올리지 않는다.
    - 프로그램이 줄을 나누며 넣는 붙임표(HYPHEN)는 옆에 무엇이든 있을 때만 올린다: 브라우저는 그것을 홀로 배열한다.
    - more: ss05에는 없지만 다른 기능(cv12)이 쓰는 옮긴 글리프 [(Pretendard 글리프, 옮긴 글리프) …]. 만들기만 하고 기본으로 쓰지는 않는다.
    - 바꿈 규칙은 Allo의 모든 조회 뒤에 붙이고 늘 켜져 있게 단다(extra_layout.always_on) → Allo 규칙('->' 화살표 등)이 먼저 돈다.
    반환: (바꾼 글자 표, 만든 글리프 목록, 건너뛴 글자 목록, 세로 가운데 차)
    """
    from fontTools.otlLib import builder as otl
    from fontTools.ttLib.tables import otTables as ot

    single, chains = ss05_rules(pret)
    low, releases = ss05_releases(pret, single)
    pcm, ocm = pret.getBestCmap(), font.getBestCmap()
    prev, codes = {}, {}
    for c, g in pcm.items():
        prev.setdefault(g, c)
        codes.setdefault(g, []).append(c)            # 원본은 한 글리프를 여러 글자가 함께 쓴다(빈칸과 줄 바꿈 없는 빈칸, ㄱ과 반각 ㄱ)
    have = set(font.getGlyphOrder())
    side = {g for c, g in ocm.items() if extra_glyphs.wide(c) and ud.category(chr(c))[0] not in "ZM"}      # 한글과 나란히 서는 글자

    def base_of(pg):
        """Pretendard 글리프 이름 → 우리 글꼴 이름(코드 포인트로). 'X.case' 같은 접미 글리프는 우리 X + 접미."""
        if pg in prev:
            return ocm.get(prev[pg])
        for sfx in SS05_SUFFIXES:
            if pg.endswith(sfx) and pg[: -len(sfx)] in prev:
                b = ocm.get(prev[pg[: -len(sfx)]])
                return tagged(b, sfx) if b else None
        return None

    def tagged(b, sfx):
        """글리프 b에 꼬리표를 붙인 이름. Allo의 것은 Allo가 붙인 이름, 우리 것은 글자로 읽히는 이름이다."""
        return b + sfx if b + sfx in have else extra_glyphs.tagged(font, b, sfx)

    pgs = {w: pret.getGlyphSet(location={"wght": wmap.latin[w]}, normalized=False) for w in extra_glyphs.WEIGHTS}
    home, middle = bench.sets[extra_glyphs.HOME], lambda g, s: sum(bench.box(g, s)[1::2]) / 2      # 옮기기 전의 자리

    @functools.lru_cache(None)
    def sides_of(g, w):
        """Pretendard 글리프의 아래 끝과 위 끝."""
        bp = BoundsPen(pgs[w])
        pgs[w][g].draw(bp)
        return (bp.bounds or (0, 0, 0, 0))[1::2]

    def ymid(gs, g):
        bp = BoundsPen(gs)
        gs[g].draw(bp)
        return (bp.bounds[1] + bp.bounds[3]) / 2

    def goal(w, g):
        """Pretendard ss05 글리프의 세로 가운데가 우리 글꼴에서 갈 자리: 한글과 같이 줄이고 올린다."""
        return sum(sides_of(g, w)) / 2 * wmap.scale + wmap.lift

    made, skipped, mapping_all, aim = [], [], {}, {}

    def target(ps, pd, os_=None):
        """Pretendard 바꿈 ps→pd를 우리 글꼴 바꿈 os→od로. od가 없으면 만든다. os_: ps의 짝이 아닌 다른 글리프를 pd의 자리로 옮길 때."""
        os_ = os_ or base_of(ps)
        if os_ in pre:
            return None
        if os_ is None or os_ not in have:
            skipped.append(ps)
            return None
        od, aim[os_] = tagged(os_, extra_layout.RAISED), (ps, pd)
        if od in have:
            return os_, od
        dys = {s: round(goal(s[0], pd) - middle(os_, s)) for s in bench.spots}
        if not any(dys.values()):
            return None  # 이미 같은 자리
        add_shifted(font, bench, os_, dys, od)  # Allo 글리프를 부품으로 하고 옮긴다
        have.add(od)
        made.append((os_, od))
        return os_, od

    glob = {}
    for ps, pd in single.items():
        t = target(ps, pd)
        if t:
            glob[t[0]] = t[1]
    twin, whose, first = {}, {}, list(glob)          # {부호: [그것과 똑같이 다룰 부호 …]}, {그런 부호: 어느 부호와 같은가}

    def level(c):
        """글자 c와 갈래가 같고 원본에서 같은 높이에 그려진 올리는 부호."""
        kind, g = ud.category(chr(c)), pcm.get(c)
        same = lambda t: ud.category(chr(prev.get(aim[t][0], 0x20))) == kind and all(abs(a - b) <= 2 for w in pgs for a, b in zip(sides_of(g, w), sides_of(aim[t][0], w)))
        return next(filter(same, first), None) if g and kind in LEVEL_KINDS else None

    for c, g in ocm.items():
        if g in glob or g in pre or extra_glyphs.wide(c) or extra_glyphs.private(c):
            continue
        t = ocm.get(extra_glyphs.one_for(c))
        if not (t in glob and g != t and home[g].width == home[t].width and rec(home, g) == rec(home, t)):
            t = level(c)
        if t:
            t = whose[g] = whose.get(t, t)
            glob[g] = target(*aim[t], g)[1]
            twin.setdefault(t, []).append(g)
    extra_layout.over_marks(font)
    gsub = font["GSUB"].table
    lookups = gsub.LookupList.Lookup
    new_top, dots, near = [], {}, []
    for st, inner in chains:  # 문맥 규칙(한글 옆 '…')
        assert len(st.InputCoverage) == 1 and set(st.InputCoverage[0].glyphs) == set(inner), "말줄임표 규칙의 짜임이 달라졌다"
        imap = dict(t for t in (target(ps, pd) for ps, pd in inner.items()) if t)

        def cov(c):
            gl = {x for g in c.glyphs for x in (base_of(g), *(ocm.get(k) for k in codes.get(g, ()))) if x in have}
            return gl | (side if ocm[0xAC00] in gl else set())

        around = [[cov(c) for c in cs] for cs in (st.BacktrackCoverage, st.LookAheadCoverage)]
        if imap and all(around[0] + around[1]):
            dots.update(imap)
            near.append(around)
    for ps, pd in more:
        target(ps, pd)
    raised, small, rank = {v: k for k, v in single.items()}, glyphs_like(font, lambda c: ud.category(chr(c)) in ("Ll", "Lm", "Lo")), font.getReverseGlyphMap(rebuild=True)

    # 말줄임표: 앞의 것부터 견주어 처음 맞는 규칙 하나만 쓴다
    low_dots, up_dots, words = set(dots), set(dots.values()), glyphs_like(font, lambda c: ud.category(chr(c))[0] in "LN")
    asks = lambda r: any(ocm[0xAC00] in s for s in r[0] + r[1])                    # 한글이 있는지 보는 규칙인가
    long = lambda rs: rs + [[b, [low_dots] * k + a] for b, a in rs if a and not a[0] <= low_dots for k in range(1, DOT_RUN)]      # 잇달아 쓴 것의 앞의 것이 뒤를 내다본다
    blank = next(s for r in near for s in r[0] + r[1] if ocm[0x20] in s)
    raise_dots = len(lookups)
    lookups.append(otl.buildLookup([otl.buildSingleSubstSubtable(dots)]))
    rows = [([up_dots], [], raise_dots), ([low_dots], [], None)] + [(*r, raise_dots) for r in long(list(filter(asks, near)))]
    rows += [([words], [], None), ([blank, words], [], None)] + [(*r, raise_dots) for r in long([r for r in near if not asks(r)])]
    rows = [r for i, r in enumerate(rows) if r not in rows[:i]]
    new_top.append(len(lookups))
    lookups.append(extra_layout.chain_lookup([extra_layout.chain(b, [low_dots], a, use, rank) for b, a, use in rows], extra_layout.UNMARKED))
    mapping_all.update(dots)

    def beside(glyphs, ahead):
        """도로 내리는 규칙의 무리를 우리 글리프로. 우리는 부호마다 왼쪽부터 한 번에 정하므로, 앞의 부호가 본디 모양이면 내린 것이고 뒤의 부호는 아직 정하지 않은 것이다."""
        out = set()
        for g in glyphs:
            b = base_of(raised.get(g, g))
            if g in raised:
                out |= {tagged(b, sfx) for sfx in SS05_SUFFIXES if b} | ({b} if ahead else set())
            elif g not in single:
                out |= {ocm.get(c) for c in codes.get(g, ()) if not extra_glyphs.private(c)}
            elif not ahead:
                out.add(b)
        out |= {k if g == t else tagged(k, sfx) for t, ks in twin.items() for sfx in SS05_SUFFIXES for g in (t, tagged(t, sfx)) if g in out for k in ks}
        return (out | (small if out & small else set())) & have

    lower = {b for b in map(base_of, low) if b in glob}
    lower |= {g for t, ks in twin.items() if t in lower for g in ks}
    new_top.append(len(lookups))  # 늘 바꾸는 표
    lookups.append(otl.buildLookup([otl.buildSingleSubstSubtable({g: h for g, h in glob.items() if g not in lower})]))
    inner = len(lookups)
    lookups.append(otl.buildLookup([otl.buildSingleSubstSubtable({g: h for g, h in glob.items() if g in lower})]))
    sides = [([beside(s, False) for s in back], [beside(s, True) for s in ahead]) for back, ahead in releases]
    stay = [extra_layout.chain(back, [lower], ahead, None, rank) for back, ahead in sides if all(back + ahead)]
    assert stay, "Pretendard의 calt에서 부호를 도로 내리는 규칙을 찾지 못했다"
    new_top.append(len(lookups))  # 소문자 옆이 아닐 때 바꾸는 표
    alone, every = {ocm.get(HYPHEN)} & lower - {ocm[0x2D]}, set(font.getGlyphOrder())
    lift = [extra_layout.chain([], [lower - alone], [], inner, rank)] + [extra_layout.chain(b, [alone], a, inner, rank) for b, a in (([every], []), ([], [every])) if alone]
    lookups.append(extra_layout.chain_lookup(stay + lift, extra_layout.UNMARKED))
    gsub.LookupList.LookupCount = len(lookups)
    mapping_all.update(glob)
    extra_layout.always_on(font, new_top)
    # 대조: 바꾼 글자마다 우리 결과의 세로 가운데와 Pretendard ss05 글리프 가운데(× 크기 비율)의 차(굵기 400)
    inv = {}
    for b, (_, pd) in aim.items():
        if b in mapping_all:
            inv[b] = pd
    fgs = font.getGlyphSet(location={"opsz": 14, "wght": 400, "ROND": 50}, normalized=False)
    diffs = {b: round(ymid(fgs, mapping_all[b]) - goal(400, pd)) for b, pd in inv.items()}
    return mapping_all, made, sorted(set(skipped)), diffs


def report_ss05(mapping, made, skipped, diffs):
    log(f"    바꾸는 글자 {len(mapping)}개(새로 만든 글리프 {len(made)}개), 우리 글꼴에 없어 건너뜀 {len(skipped)}개")
    big = {k: v for k, v in diffs.items() if abs(v) > 10}
    log(f"    세로 가운데 차(우리 - Pretendard ss05, 굵기 400): 최대 {max(abs(v) for v in diffs.values())}단위, 10단위 넘는 것 {big}")


QUOTES = "“”‘’\"'‛‟"     # 한글 높이로 올리는 따옴표
APOSTROPHES = "’'"       # 라틴 글자·숫자 사이에 끼면 아포스트로피(don’t · 5'10)로 보고 원래 자리에 둔다
INCHES = "”\"’'"         # 제자리에 둔 ' 뒤의 숫자를 닫으면 피트와 인치 · 분과 초(5'10" · 37°33'36.5"N)로 보고 그 '와 같은 자리에 둔다
DOT_RUN = 6              # 잇달아 쓴 말줄임표가 이만큼까지는 맨 앞의 것도 뒤의 한글을 내다본다(더 길면 모두 제자리에 둔다)


def hangul_tops(items, raw, wmap):
    """굵기마다 한글 음절의 위 끝 평균(글꼴 단위). 획이 많아 키가 큰 드문 음절에 끌려가지 않게 완성형 2,350자로 잰다."""
    names = [it[2] for it in items if it[4] == "hangul" and common_syllable(it[3][0])]
    top = {w: sum(max(y for (_, y), on in zip(raw["kr"][g][w][0], raw["kr"][g][w][2]) if on) for g in names) / len(names) * wmap.scale for w in MASTER_WEIGHTS}
    out = {}
    for w in SAMPLE_WEIGHTS:
        lo, hi, t = between(wmap, w)
        out[w] = top[lo] + (top[hi] - top[lo]) * t
    return out


def raise_quotes(font, wmap, tops, bench):
    """따옴표를 한글 높이로 올려 기본으로 쓴다(결정 2026-12-24).
    Allo의 따옴표는 위 끝이 대문자 높이에 맞춰져 있어 대문자보다 큰 한글 옆에서 낮아 보인다. 굵기마다 “와 ”의 위 끝 평균이 한글 음절의
    위 끝 평균과 같아지게 모두(QUOTES) 같은 양만큼 올린다: 모양 · 폭 · 서로의 높이 차는 그대로다.
    - 여닫는 짝의 높이가 갈리지 않게 앞뒤 글자를 가리지 않고 올린다(“Allo”는). ss05로 바꾸는 괄호 · 줄표와 같은 방식이다.
    - 라틴 글자·숫자 사이의 ’ '는 따옴표가 아니라 아포스트로피라 Allo의 자리에 둔다. 그 뒤의 숫자를 닫는 " '도 같은 자리에 둔다(5'10" · 37°33'36.5"N: INCHES).
    - ss05와 같이 Allo의 모든 조회 뒤에서, 늘 켜져 있는 기능이 바꾼다(extra_layout.always_on).
    반환: ({원래 글리프: 올린 글리프}, {(굵기, 시각 크기): 올린 양})"""
    from fontTools.otlLib import builder as otl
    from fontTools.ttLib.tables import otTables as ot

    cm = {c: g for c, g in font.getBestCmap().items() if not extra_glyphs.wide(c)}      # 한글과 나란히 서는 글자는 빼고 본다

    dys = {s: round(tops[s[0]] - sum(bench.box(cm[ord(c)], s)[3] for c in "“”") / 2) for s in bench.spots}
    moved = {cm[ord(c)]: add_shifted(font, bench, cm[ord(c)], dys) for c in QUOTES if ord(c) in cm}
    rank, lookups = font.getReverseGlyphMap(rebuild=True), font["GSUB"].table.LookupList.Lookup
    words, digit, inner = glyphs_like(font, lambda c: ud.category(chr(c))[0] in "LN"), glyphs_like(font, lambda c: ud.category(chr(c))[0] == "N"), len(lookups)      # 라틴(그리스 · 키릴 포함) 글자 · 숫자
    mark, inch, point = ({cm[ord(c)] for c in s} for s in (APOSTROPHES, INCHES, ".,"))
    after = [[digit] * m + [point] * (m > 0) + [digit] * n + [mark] for n in (1, 2) for m in range(4)] + [[mark]]      # 가까운 것부터: 소수점 아래 m자리, 위 n자리, 제자리에 둔 '. 맨 끝은 '를 겹쳐 쓴 인치('')
    lookups.append(otl.buildLookup([otl.buildSingleSubstSubtable(moved)]))
    lookups.append(extra_layout.chain_lookup([extra_layout.chain([words], [mark], [words], None, rank), *(extra_layout.chain(b, [inch if b != [mark] else mark], [], None, rank) for b in after),
                                              extra_layout.chain([], [set(moved)], [], inner, rank)], extra_layout.UNMARKED))      # 앞의 것이 맞으면 바꾸지 않고 끝낸다. 결합 기호는 건너뛴다(x̱’á)
    font["GSUB"].table.LookupList.LookupCount = len(lookups)
    extra_layout.always_on(font, [inner + 1])
    return moved, dys


def part_codes(font, bench, rounds):
    """부호를 한글 높이로 옮기는 규칙이 그 부호와 다르게 보아야 할 글자가 부호와 한 글리프를 쓰면 제 글리프를 준다. 그 규칙보다 먼저 부른다. 반환: [(부호의 글리프, 새 글리프) …].
    - 글자: Allo의 ’ · ”는 글자 ʼ(U+02BC: 나바호어의 자음, 음성 기호의 방출음) · ˮ(U+02EE)와 한 글리프다. 그대로 두면 ʼáʼáłah의 두 ʼ가 다른 높이에 놓인다.
      글자는 바뀌지 않고, Allo의 문맥 규칙이 옆을 볼 때는 부호와 같은 무리다(Allo가 하던 일은 그대로다).
    - 프로그램이 줄을 나누며 넣는 붙임표(HYPHEN): Allo의 붙임표(U+002D)와 한 글리프다. 브라우저는 이것을 글과 떼어 홀로 배열하므로, 그대로 두면 영어 글의 줄 끝에서만 붙임표가 한글 높이로 뜬다.
      지금까지 실은 규칙은 모두 U+002D와 똑같이 듣는다."""
    use, new = {}, {}
    for c, g in sorted(font.getBestCmap().items()):
        if not extra_glyphs.wide(c):
            use.setdefault(g, []).append(c)
    for g, cs in use.items():
        kinds = {ud.category(chr(c))[0] for c in cs}
        for c in cs:
            if ud.category(chr(c))[0] == "L" and "P" in kinds or c == HYPHEN and 0x2D in cs:
                new[c] = g, add_shifted(font, bench, g, new=extra_glyphs.glyph_name(c))
    map_chars(font, {c: n for c, (_, n) in new.items()})
    extra_layout.alike(font, [v for c, v in new.items() if c != HYPHEN], acts=False)
    extra_layout.alike(font, [v for c, v in new.items() if c == HYPHEN])
    rounds.twins([n for _, n in new.values()])
    return list(new.values())


def part_unseen(font, bench):
    """보이지 않는 글자(범주 Cf)가 보이는 글자와 한 글리프를 쓰면 제 글리프를 준다: Allo의 소프트 하이픈(U+00AD: HTML의 &shy;)은 붙임표와 한 글리프다.
    그대로 두면 붙임표를 한글 · 대문자 높이로 옮기는 규칙이 이 글자에도 돌고, HarfBuzz(크롬 · 안드로이드)는 규칙이 바꾼 글리프를 감추지 않아 줄이 바뀌지 않은 자리에도 붙임표가 보인다.
    규칙 · 커닝을 다 실은 뒤에 부른다: 새 글리프는 어느 규칙에도 들지 않는다. 반환: 새 글리프 이름."""
    use, new = {}, {}
    for c, g in sorted(font.getBestCmap().items()):
        use.setdefault(g, []).append(c)
    for g, cs in use.items():
        unseen = [c for c in cs if ud.category(chr(c)) == "Cf"]
        for c in unseen if len(unseen) < len(cs) else ():
            new[c] = add_shifted(font, bench, g, new=extra_glyphs.glyph_name(c))
    map_chars(font, new)
    return sorted(new.values())


def _pair_tables(font):
    """GPOS의 글자 짝(커닝) 하위 표를 (조회 번호, 하위 표)로 하나씩 낸다."""
    for i, lk in enumerate(font["GPOS"].table.LookupList.Lookup):
        for st in lk.SubTable:
            st = getattr(st, "ExtSubTable", st)
            if type(st).__name__ == "PairPos":
                yield i, st


def extend_kern(font, copies, first=0):
    """copies({원래 글리프: [같은 커닝을 받을 글리프 …]})의 글리프가 원래 글리프와 같은 커닝을 갖게 한다. 원래 글리프끼리의 값은 건드리지 않는다. first: 이 번호부터의 조회에만 준다.
    커닝은 글리프로 찾으므로, 부호를 '.hang'으로 바꾸기만 하면 라틴과 만나는 자리의 간격이 사라진다(K-pop의 K-는 −219단위)."""
    rank, twins = font.getReverseGlyphMap(rebuild=True), {t for ts in copies.values() for t in ts}
    for i, st in _pair_tables(font):
        if i < first:
            continue
        cov = st.Coverage.glyphs
        ahead = {r.SecondGlyph for ps in st.PairSet for r in ps.PairValueRecord} if st.Format == 1 else set(st.ClassDef2.classDefs)
        assert not twins & {*cov, *ahead}, f"이미 제 커닝이 있는 글리프에 다른 글리프의 커닝을 주려 했다: {sorted(twins & {*cov, *ahead})[:5]}"
        for side in (cov, ahead):
            given = [t for g in side for t in copies.get(g, ())]
            assert len(given) == len(set(given)), f"한 글리프가 두 글자의 커닝을 받는다: {sorted({t for t in given if given.count(t) > 1})[:5]}"
        if st.Format == 1:
            seen = set()
            for ps in st.PairSet:
                if id(ps) in seen:
                    continue
                seen.add(id(ps))
                for r in [r for r in ps.PairValueRecord if r.SecondGlyph in copies]:
                    for twin in copies[r.SecondGlyph]:
                        q = copy.copy(r)
                        q.SecondGlyph = twin
                        ps.PairValueRecord.append(q)
                ps.PairValueRecord.sort(key=lambda r: rank[r.SecondGlyph])
                ps.PairValueCount = len(ps.PairValueRecord)
            both = sorted(list(zip(cov, st.PairSet)) + [(twin, ps) for g, ps in zip(cov, st.PairSet) for twin in copies.get(g, ())], key=lambda t: rank[t[0]])
            st.Coverage.glyphs, st.PairSet, st.PairSetCount = [g for g, _ in both], [ps for _, ps in both], len(both)
        else:
            st.Coverage.glyphs = sorted(cov + [twin for g in cov for twin in copies.get(g, ())], key=rank.get)
            for cd in (st.ClassDef1.classDefs, st.ClassDef2.classDefs):
                cd.update({twin: c for g, c in list(cd.items()) for twin in copies.get(g, ())})


# ── 글꼴 전체를 적는 칸(OS/2) ──
# 코드 페이지 비트(OpenType 규격 OS/2 ulCodePageRange1)와 그 글자 집합. 다 있는 것만 켠다.
# 일본어(17) · 중국어(18 · 20)는 켜지 않는다: 한자가 한국 자형이라 그 언어의 글꼴로 고르면 안 된다
CODE_PAGES = {0: "cp1252", 1: "cp1250", 2: "cp1251", 3: "cp1253", 4: "cp1254", 5: "cp1255", 6: "cp1256", 7: "cp1257", 8: "cp1258", 16: "cp874"}


def describe(font):
    """글자를 더한 만큼 OS/2의 유니코드 범위 · 코드 페이지 · 평균 폭 · 첫 글자와 끝 글자를 다시 적는다. 반환: 켠 코드 페이지."""
    os2, cm = font["OS/2"], font.getBestCmap()
    # 유니코드 범위: 글자(L)를 적는 블록(배정된 것의 4분의 1 이상이 글자)인데 우리에게 그 글자가 하나도 없으면 끈다. 통화 기호 하나(฿ · ؋ · ֏ · ৳ · ៛)로
    # 태국 문자 · 아랍 문자를 갖춘 글꼴이라고 알리면 운영체제가 그 문자를 이 글꼴로 그리려 한다
    def hollow(bit):
        kinds = [(c, ud.category(chr(c))) for _, (a, b) in OS2_UNICODE_RANGES[bit] for c in range(a, b + 1)]
        letters = [c for c, k in kinds if k[0] == "L"]
        return len(letters) * 4 >= sum(1 for _, k in kinds if k != "Cn") > 0 and not any(c in cm for c in letters)

    os2.setUnicodeRanges({b for b in os2.recalcUnicodeRanges(font) if not hollow(b)})

    def holds(enc):
        return all(ord(ch) in cm for b in range(0x20, 256) for ch in bytes([b]).decode(enc, "ignore") if not 0x7F <= ord(ch) <= 0x9F)

    pages = [b for b, enc in CODE_PAGES.items() if holds(enc)]
    if all(c in cm for c in range(0xAC00, 0xD7A4)):
        pages.append(19)                                     # 완성형(949): 한글 음절이 모두 있다
    if all(ord(ch) in cm for b in range(0x20, 256) for ch in bytes([b]).decode("mac_roman") if ch not in "\x7f\uf8ffﬁﬂ"):
        pages.append(29)                                     # 매킨토시 로마자(ﬁ · ﬂ는 이음 글자로 낸다)
    os2.ulCodePageRange1, os2.ulCodePageRange2 = sum(1 << b for b in pages), 0
    wide = [w for w, _ in font["hmtx"].metrics.values() if w > 0]
    os2.xAvgCharWidth = round(sum(wide) / len(wide))         # 폭이 0이 아닌 글리프 전부의 평균(OS/2 판 3부터의 규칙)
    os2.updateFirstAndLastCharIndex(font)
    return pages


def smooth_only(font):
    """힌트가 없는 글꼴이라는 안내: 모든 크기에서 부드럽게 그리고(gasp), 픽셀 사이로 빠지는 가는 획을 잇는다(prep: SCANCTRL · SCANTYPE).
    Google Fonts가 힌트 없는 글꼴에 넣는 것과 같다."""
    gasp, prep = newTable("gasp"), newTable("prep")
    gasp.version, gasp.gaspRange = 1, {0xFFFF: 15}
    prep.program = ttProgram.Program()
    prep.program.fromAssembly(["PUSHW[]", "511", "SCANCTRL[]", "PUSHB[]", "4", "SCANTYPE[]"])
    font["gasp"], font["prep"] = gasp, prep
    font["maxp"].maxStackElements = max(1, font["maxp"].maxStackElements)


def nested(font):
    """부품이 또 부품으로 짜인 글리프."""
    glyf = font["glyf"]
    return [n for n in font.getGlyphOrder() if glyf[n].isComposite() and any(glyf[c.glyphName].isComposite() for c in glyf[n].components)]


def flatten(font):
    """부품이 또 부품으로 짜인 글자(Ǖ = Ü + ¯, Ü = U + ¨)를 한 겹으로 편다. 자리와 그 변화를 더하기만 하므로 모양은 그대로다.
    겹겹의 부품을 잘못 그리는 프로그램이 있고(fontbakery가 검사하는 항목이다. Allo에도 하나도 없다), 고정 굵기 글꼴에서는 겹마다 자리를 정수로 맞추느라 1.5단위까지 어긋난다.
    반환: 편 글리프의 수."""
    glyf, gvar, todo, done = font["glyf"], font["gvar"], nested(font), set()

    def level(name):
        g = glyf[name]
        if name in done or not g.isComposite():
            return
        done.add(name)
        for c in g.components:
            level(c.glyphName)
        inner = [glyf[c.glyphName].components if glyf[c.glyphName].isComposite() else None for c in g.components]
        if not any(inner):
            return
        parts, first, rows = [], [], {}
        for c, sub in zip(g.components, inner):
            first.append(len(parts))
            for d in sub or [c]:
                q = copy.copy(d)
                if sub:
                    assert not hasattr(c, "transform") and not hasattr(d, "transform"), name       # 돌리거나 뒤집은 부품은 extra_glyphs.unfold가 이미 풀었다
                    q.x, q.y = c.x + d.x, c.y + d.y
                    q.flags = d.flags & ~0x0400 & (~0 if c.flags & 0x0200 else ~0x0200)              # 겹침 표시는 mark_overlaps가 다시 한다. 폭을 부품에서 받는 표시(0x200)는 두 겹에 다 있을 때만 남긴다
                parts.append(q)
        first.append(len(parts))

        def add(axes, at, moves):
            """영역 axes의 변화에 at번째 부품부터 moves를 더한다."""
            _, row = rows.setdefault(tuple(sorted(axes.items())), (axes, [(0, 0)] * (len(parts) + 4)))
            for k, d in enumerate(moves, at):
                if d:
                    row[k] = row[k][0] + d[0], row[k][1] + d[1]

        for t in gvar.variations.get(name, []):
            for i, d in enumerate(t.coordinates[:len(inner)]):
                add(t.axes, first[i], [d] * (first[i + 1] - first[i]))
            add(t.axes, len(parts), t.coordinates[len(inner):])
        for i, (c, sub) in enumerate(zip(g.components, inner)):
            for t in gvar.variations.get(c.glyphName, []) if sub else []:
                add(t.axes, first[i], t.coordinates[:len(sub)])
        g.components = parts
        gvar.variations[name] = [TupleVariation(axes, row) for axes, row in rows.values() if any(d != (0, 0) for d in row)]

    for name in todo:
        level(name)
    return len(todo)


def mark_overlaps(font):
    """윤곽이나 부품이 겹친 글리프에 겹침 표시를 한다(glyf의 OVERLAP_SIMPLE · OVERLAP_COMPOUND). 표시가 없으면 겹친 자리가 옅게 새거나 비어 보이는 래스터라이저가 있다.
    윤곽이 하나여도 획이 제 몸과 겹치면(ɞ · の) 표시한다. 굵기 셋 가운데 한 곳이라도 겹치면 표시한다. Allo의 글리프도 본다(겹쳤는데 표시가 없는 것이 1.1.1에 19개, 1.2.5에 4개 있다). 반환: (겹친 글리프의 수, 새로 표시한 글리프)."""
    glyf, n, new = font["glyf"], 0, []
    loc = {a.axisTag: a.defaultValue for a in font["fvar"].axes}
    sets = [font.getGlyphSet(location={**loc, "wght": w}, normalized=False) for w in (400, 900, 100)]
    for name in font.getGlyphOrder():
        g = glyf[name]
        if not g.numberOfContours or not any(overlapped(_contours(font, name, gs)) for gs in sets):
            continue
        n += 1
        if g.isComposite():
            seen, g.components[0].flags = g.components[0].flags & 0x0400, g.components[0].flags | 0x0400
        else:
            seen, g.flags[0] = g.flags[0] & 0x40, g.flags[0] | 0x40
        if not seen:
            new.append(name)
    return n, new


# ── 빌드 ──
def prepare(with_han=True):
    """원본을 열고 크기 비율·굵기 대응·둥근 모서리 규칙·덧붙일 글자·마스터 윤곽 자료를 준비한다. with_han이 거짓이면 한글과 CJK 괄호만이다."""
    allo = TTFont(path(FAMILIES["allo"]["variable"]))
    kr = opened(KR_PATH)
    jp = TTFont(JP_PATH) if with_han else None
    assert allo["head"].unitsPerEm == kr["head"].unitsPerEm == 2048
    assert jp is None or jp["head"].unitsPerEm == 2048
    default = {a.axisTag: a.defaultValue for a in allo["fvar"].axes}
    ax = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in allo["fvar"].axes}
    assert ax["wght"] == (100, 400, 900) and ax["ROND"] == (0, 50, 100)
    wmap = weight_map(allo, kr, default)
    lmap = latin_map(allo, kr, wmap, default)
    plan, items = extra_plan() if with_han else (None, wanted_items(kr, None))
    wmap.fit = bracket_fits(allo, kr, wmap, default, items)
    names = {g: chr(c) for c, g in sorted(kr.getBestCmap().items(), reverse=True)}
    log(f"  원본이 어긋나게 그려 바로잡은 글리프 {len(_SPLITS[1])}개: {' '.join(names.get(g, g) for g in _SPLITS[1])}")
    kmap = copy.copy(lmap)          # 원본의 크기를 지키는 것(lk): 도형을 맞추는 값(fit)이 없다
    if plan:
        gauge, small = extra_glyphs.Gauge(plan, allo), extra_glyphs.Small(plan, plan.layout.small())
        lmap.fit = {**extra_glyphs.shape_fits(plan, gauge, lmap, MASTER_WEIGHTS), **small.fits(plan, gauge, lmap, MASTER_WEIGHTS),
                    **extra_glyphs.width_fits(plan, allo, lmap, MASTER_WEIGHTS, plan.layout.spacing()), **extra_glyphs.tail_fits(plan, gauge, lmap, MASTER_WEIGHTS)}
        lmap.rise = extra_glyphs.reach_fits(plan, gauge, lmap, MASTER_WEIGHTS)
        side = extra_glyphs.side_fits(plan, gauge, lmap, MASTER_WEIGHTS, small)
        log(f"  원본의 옆 여백이 굵기에 따라 어긋나 바로잡은 낱그림 {len(side)}개: {' '.join(''.join(map(chr, it[3][:1])) or it[0] for it in items if it[1] == 'la' and it[2] in side)}")
        lmap.fit.update(side)
    return {"allo": allo, "kr": kr, "jp": jp, "default": default, "scale": wmap.scale, "wmap": wmap, "maps": {"kr": wmap, "jp": wmap, "la": lmap, "lk": kmap},
            "rule": round_rule(allo, ALL_WEIGHTS), "plan": plan, "items": items}


def extract_all(ctx):
    """덧붙일 글자의 마스터 굵기별 윤곽 자료와 한글 세로획 두께(길이 기준). 라틴 크기로 놓는 글자의 길이 기준은 Allo의 'l'이다(WeightMap.stems)."""
    items, maps, scale = ctx["items"], ctx["maps"], ctx["scale"]
    raw, adv = {}, {}
    for key, label in (("kr", "Pretendard"), ("jp", "Pretendard JP"), ("la", "Pretendard(라틴 크기)"), ("lk", "Pretendard(라틴 크기, 원본의 크기 그대로)")):
        need = {it[2] for it in items if it[1] == key}
        if key == "kr":
            need.add("uni3163")
        if not need:
            continue
        raw[key], adv[key] = extract(SOURCES[key], need, maps[key], label)
    for it in items:                 # 앞 글자에 붙는 표식은 폭이 0이다. 원본에 2 · 8단위가 남은 것이 있다(U+0488 · U+2DFF · U+FE20 …)
        a = adv[it[1]][it[2]]
        if extra_glyphs.is_mark(it[3]) and max(a.values()) < extra_glyphs.TINY:
            a.update(dict.fromkeys(a, 0))
        part = next((extra_glyphs.EM_SPACES[c] for c in it[3] if c in extra_glyphs.EM_SPACES), None)
        if part:                     # 전각의 몇 분의 일이라고 정해진 빈칸은 글자의 크기를 따라 줄지 않는다
            a.update(dict.fromkeys(a, 2048 * part / maps[it[1]].scale))
    stems = {w: stem_of(raw["kr"]["uni3163"][w], scale) for w in MASTER_WEIGHTS}
    maps["kr"].stems = stems
    maps["la"].stems = maps["lk"].stems = {w: stem_l(ctx["allo"], {**ctx["default"], "wght": w}) for w in MASTER_WEIGHTS}
    return raw, adv, stems


def make_groups(ctx, raw, adv, jobs):
    """항목 전부를 둥글려 {이름: make_glyph 결과}를 낸다. 크기 · 굵기의 기준이 같은 자료끼리 한 번에 돌린다."""
    results = {}
    for keys in (("kr", "jp"), ("la", "lk")):
        m = ctx["maps"][keys[0]]
        tasks = [t for it in ctx["items"] if it[1] in keys for t in glyph_tasks(it, raw, adv)]
        if tasks:
            results.update(make_all(tasks, m.scale, ctx["rule"], m.stems, jobs))
    some = [it for it in ctx["items"] if it[4] in ("wide", "latin")]
    log(f"  글자와 부호를 따로 둥글린 가나 {sum(it[0] + extra_glyphs.VOICE[0] in results for it in some)}자 · 흰 글자 속의 획 끝을 따로 둥글린 글자 {sum(it[0] + extra_glyphs.TIP in results for it in some)}자")
    tidied = {k: [] for k, _ in extra_glyphs.TIDY}
    for it in some:
        if it[0] + extra_glyphs.PARTS[0] not in results:
            r, at, mark = raw[it[1]][it[2]], {}, extra_glyphs.voiced(it[3])
            extra_glyphs.tidy(extra_glyphs.split_voiced(r, mark)[0] if mark else r, at)
            for k in at:
                tidied[k].append(shown(it))
    log("  둥글리기 전에 원본의 윤곽을 획 단위로 다듬은 글자: " + " · ".join(f"{k} {len(v)}자({' '.join(v)})" for k, v in tidied.items()))
    results = join_parts(ctx["items"], results)
    if ctx["plan"]:                  # 곧은 도형과 꺾인 표식은 Allo의 같은 꼴로 바꾼다
        solids = extra_glyphs.Solids(ctx["allo"], ctx["plan"])
        found = solids.find([it for it in ctx["items"] if it[4] in ("wide", "latin")], raw, ctx["maps"])
        ctx["soft"] = solids.fill(found, results)
        form = {n: [s for s in v if not s[5]] for n, v in found.items()}
        log(f"  Allo의 모양으로 바꾼 도형 · 표식: {sum(map(bool, form.values()))}자: " + ", ".join(f"{shown(it)} ← {'·'.join(dict.fromkeys(s[1] for s in form[it[0]]))}" for it in ctx["items"] if form.get(it[0])))
        dots = [it for it in ctx["items"] if any(s[5] for s in found.get(it[0], ()))]
        log(f"  그림 속의 점을 Allo의 점으로 바꾼 것: {len(dots)}자: " + " ".join(shown(it) for it in dots))
        sized = dict(solids.settle(ctx["plan"], ctx["items"], results))
        log(f"  둥글린 뒤에도 Allo의 짝과 크기가 같게 늘인 도형: {len(sized)}자: " + ", ".join(f"{shown(it)} {sized[it[0]]:.3f}배" for it in ctx["items"] if it[0] in sized))
    return results


def add_extra(font, ctx, allo_names):
    """낱그림을 다 더한 뒤: 라틴 크기의 글자가 시각 크기를 따르게 하고, 부품으로 짜는 글자를 더한다(extra_glyphs).
    반환: (시각 크기를 따르는 글리프 목록, {짠 글리프: (방식, 바탕이 된 Allo 글리프 | None)}, Allo의 결합 기호 자리, 둥근 점의 짝(extra_layout.RoundDots))"""
    plan, wide, latin, rounds = ctx["plan"], ctx["maps"]["kr"], ctx["maps"]["la"], extra_layout.RoundDots(font)
    log(f"  Allo의 글자에서 윤곽만 덜어 낸 글자: {' '.join(f'{n} ← {a}' for n, a in extra_glyphs.carve(font, plan))}")
    bench, same = extra_glyphs.Bench(font), plan.layout.spacing()
    seats = extra_glyphs.Seats(allo_names, bench, set(plan.lent.values()), extra_glyphs.grips(plan.kr, extra_glyphs.weights_of(latin, lambda v: v[0]), latin.scale))
    small = extra_glyphs.Small(plan, plan.layout.small())
    flat = max(y for _, y in plan.points(plan.kcm[ord("z")])[1]) * latin.scale      # 원본의 소문자의 평평한 위 끝(세 마스터가 같다)
    rounds.ours.update(extra_glyphs.dot_twins(font, ctx["soft"]))
    log(f"  둥근 정도 50에서만 각져 있던 귀퉁이를 고친 그림(굵기): {' '.join(f'{n}({w})' for n, w in extra_glyphs.even_corners(font, bench, plan)) or '없음'}")
    ends, flatter, left, uncovered, orbs, lost = extra_glyphs.follow_ends(font, bench, plan, latin.scale, rounds.ours)      # 비스듬한 끝은 옆으로도 줄므로 폭(follow_ronds)보다 먼저
    log(f"  획의 끝이 둥글어지며 나가는 길이를 Allo의 규칙대로 줄인 그림(가장 많이 줄인 만큼) {len(ends)}개: {' '.join(f'{n}({d})' for n, d in ends)}")
    log(f"  그 가운데 옆 변이 짧아 둥근 머리를 누른 것(누른 만큼) {len(flatter)}개: {' '.join(f'{n}({d})' for n, d in flatter)} · 그래도 남은 것 {len(left)}개: {' '.join(f'{n}({d})' for n, d in left)} · 이웃 획의 귀퉁이가 드러난 채인 것 {len(uncovered)}개: {' '.join(uncovered)}")
    log(f"  비스듬히 잘린 휜 획의 끝을 둥근 정도 100에서 동그란 머리로 바꾼 그림(끝의 수) {len(orbs)}개: {' '.join(f'{n}({k})' for n, k in orbs)}. 사이의 굵기에서 그럴 수 없어 그대로 둔 것 {' '.join(f'{n}({k})' for n, k in lost) or '없음'}")
    letters = plan.letters(plan.layout.twin, small.kind) + small.opsz(plan, bench)
    follow = extra_glyphs.follow_opsz(font, bench, letters, flat, seats, same, rounds.ours)      # 다 된 모양을 시각 크기에 맞춘다
    slants = extra_glyphs.follow_ronds(font, bench, letters, rounds.ours, same)
    log(f"  대각선 끝이 둥글어지며 들어간 만큼 폭도 줄인 글자(왼쪽 · 오른쪽이 가장 많이 들어간 만큼) {len(slants)}개: {' '.join(f'{n}({a:.0f} · {b:.0f})' for n, a, b in slants)}")
    bars = extra_glyphs.follow_bars(font, bench, plan, allo_names)
    log(f"  둥근 정도를 따르는 글자의 폭에 맞춘 줄 {len(bars)}개: {' '.join(''.join(map(chr, plan.comps[n][1])) or n for n, _ in bars)}")
    maps = {"wide": (wide.scale, wide.lift, extra_glyphs.weights_of(wide, lambda v: v[0])), "latin": (latin.scale, 0, extra_glyphs.weights_of(latin, lambda v: v[0]))}
    made, joins, bare = extra_glyphs.add_composites(font, seats, plan, maps, allo_names, same, small)
    rounds.ours.update(extra_glyphs.round_twins(font, made, joins, rounds.known))
    turned = extra_glyphs.unfold(font, [*made, *(rounds.ours[n] for n in made if n in rounds.ours)], joins)
    log(f"  뒤집거나 돌린 부품이 있거나 맞닿은 부품을 이은 글리프 {len(turned)}개를 제 윤곽으로 풀었다: 이은 것 {len(joins)}개: {' '.join(joins)} · 맞닿았지만 잇지 않은 것 {len(bare)}개: {' '.join(bare)}")
    legs = extra_glyphs.turned_legs(font, bench, plan, turned)
    log(f"  뒤집은 글자의 다리를 p의 깊이까지 줄인 것(가장 많이 줄인 만큼) {len(legs)}개: {' '.join(f'{n}({d})' for n, d in legs)}")
    clear = extra_glyphs.clear_sides(font, bench, plan, seats, maps["latin"][2], latin.scale, rounds.known, same)
    log(f"  획이 옆 글자에 닿아 여백을 넓힌 글자(왼쪽 · 오른쪽에서 가장 많이 넓힌 만큼) {len(clear)}개: {' '.join(f'{c}({a} · {b})' for _, c, a, b in clear)}")
    map_chars(font, {**plan.equal, **{c: n for n, v in plan.comps.items() for c in v[1]}})
    return follow, made, seats, rounds


def add_layout(font, ctx, made, seats, rounds):
    """Pretendard에만 있는 배열 규칙(OpenType 기능 · 커닝)을 싣는다(extra_layout). 문장 부호 · 따옴표를 옮기는 규칙보다 앞이어야 한다.
    반환: ({짠 글리프: 커닝을 물려받을 Allo 글리프}, {Allo의 글리프: [Allo에만 있는 다른 모양 …]},
    결합 기호의 자리를 싣는 것(extra_layout.Marks): 옮긴 부호까지 다 만든 뒤에 부른다, 부딪히는 짝을 띄우는 것(extra_layout.Gaps): 물려받을 커닝까지 다 실은 뒤에 부른다, 글꼴을 재는 것(extra_glyphs.Bench))."""
    layout, latin = ctx["plan"].layout, ctx["maps"]["la"]
    heirs = extra_layout.heirs(font, ctx["plan"], made, seats.b)      # 우리 커닝을 싣기 전
    theirs = {o for os_ in layout.ours.values() for o in os_}      # 원본에도 짝이 있는 모양은 원본의 값을 쓴다
    forms = extra_layout.forms_of(font, rounds.allo, theirs)
    log(f"  원본의 기능이 여닫는 짝의 한쪽만 바꾸어 채운 것: {' '.join(extra_layout.pair_up(font, layout, rounds)) or '없음'}")
    rules = extra_layout.add_rules(font, layout)
    log("  Pretendard에서 옮긴 기능(규칙 수): " + ", ".join(f"{k} {v:,}" for k, v in rules.items()))
    log(f"  Allo의 문맥 규칙(calt · clig)을 새 글자까지 넓힌 무리 {extra_layout.grow_calt(font, layout)}개")
    log("  Pretendard에서 옮긴, 친 글을 바꾸는 규칙과 그 뒤에 도는 기능(규칙 수): " + ", ".join(f"{k} {v}" for k, v in extra_layout.add_typed(font, layout).items()))
    deltas = extra_layout.Deltas(font, seats.b)
    src = extra_layout.Source(ctx["kr"], extra_glyphs.weights_of(latin, lambda v: v[0]), latin.scale)
    pairs, cells = extra_layout.add_kern(font, layout, src, deltas, {*heirs, *layout.twin})
    log(f"  Pretendard에서 옮긴 커닝: 낱짝 {pairs:,}개, 무리 짝 {cells:,}칸 · 대문자 자간(cpsp) {extra_layout.add_caps_spacing(font, layout, src, forms):,}자")
    return heirs, forms, lambda: extra_layout.Marks(font, layout, src, seats, made).write(deltas), \
        lambda twins: extra_layout.Gaps(font, ctx["kr"], ctx["plan"], seats.b, src).write(deltas, twins), seats.b


def build(jobs: int):
    t0, wrong = time.time(), identity.name_items()
    if wrong:
        raise SystemExit("글꼴 이름부터 고친다: " + " / ".join(wrong))      # 이름은 맨 끝에 붙이므로, 여기서 보지 않으면 몇 시간 뒤에 알게 된다
    ctx = prepare()
    allo, kr, scale, wmap, rule, items = ctx["allo"], ctx["kr"], ctx["scale"], ctx["wmap"], ctx["rule"], ctx["items"]
    log(f"[1/5] 크기 비율 {scale:.4f} (Allo 대문자 높이 ÷ Pretendard 대문자 높이 × {SIZE:g}), 대문자 가운데를 중심으로 줄여 {wmap.lift}단위 올림, 원본보다 굵게 늘린 글자의 가로는 최대 {wmap.squeeze:.2%} 줄임")
    log("[2/5] 굵기 대응(Allo → Pretendard): " + ", ".join(f"{w}→{p:g}" for w, (p, _, _) in wmap.items())
        + ": 한글 'ㅣ' ÷ 라틴 'l': " + ", ".join(f"{w}:{t / stem_l(allo, {**ctx['default'], 'wght': w}):.2f}" for w, (_, t, _) in wmap.items()))
    plan, names0 = ctx["plan"], set(allo.getGlyphOrder())
    log(f"[3/5] 덧붙일 글리프 {len(items) + len(plan.comps):,}개: 새로 둥글리는 그림 {len(items):,}개: "
        + " · ".join(f"{LABEL[k]} {sum(1 for it in items if it[4] == k):,}" for k in LABEL)
        + f"(한자는 글자 {sum(len(it[3]) for it in items if it[4] == 'han'):,}자), 부품으로 짜는 글자 {len(plan.comps):,}개: 한글 · 괄호 · 한자 말고 더하는 글자 {len(plan.chars) + len(plan.equal):,}자")
    raw, adv, stems = extract_all(ctx)
    log(f"  Allo 둥근 모서리 규칙: 이음 k " + ", ".join(f"{w}:{rule['k'][w]:.3f}" for w in MASTER_WEIGHTS) + f", q {rule['q']:.3f}")
    for r in (50, 100):
        t = rule["term"][400][r]
        log(f"  Allo 획 끝(굵기 400·둥근 정도 {r}): " + ", ".join(f"{k} {v:.3f}" for k, v in t.items()))
    log("  한글 'ㅣ' 두께(크기 비율 적용) " + ", ".join(f"{w}:{v:.0f}" for w, v in stems.items()))

    log(f"[4/5] 마스터 만들기(작업 프로세스 {jobs}개)")
    log(f"  글자 전체를 한 획으로 둥글리는 글자(문장 부호: 유니코드 범주 P): {sum(1 for it in items if one_stroke(meaning(it))):,}자")
    results = make_groups(ctx, raw, adv, jobs)
    st = add_glyphs(allo, items, results)
    log("  한자의 이체자 선택: Pretendard JP의 {1}가지 가운데 그림이 있는 {0}가지".format(*add_variants(allo, ctx["jp"], items)))
    log(f"  덧붙임: 점 {st['points']:,}개, 델타 묶음 {st['tuples']:,}개(사이 굵기 마디 {st['knots']:,}개 포함), 둥글린 모서리 {st['corners']:,}곳(그중 획 끝 {st['terms']:,}개), "
        f"폭이 굵기 따라 바뀌는 글자 {st['varwidth']}개")
    log(f"  모서리 곡선이 겹치는 글자: {len(st['bad']):,}자" + (f" (예: {', '.join(st['bad'][:8])})" if st["bad"] else ""))
    low = st["low"]
    log(f"  붙어 있던 획이 떨어지거나 다른 획의 모서리가 드러나 낮춘 처리(모서리 × 굵기): 둥근 머리 → 눌린 머리 {low.get('tuck', 0):,}, "
        f"획 끝 → 이음 모서리 {low.get('flat', 0):,}, 접선 길이 줄임 {low.get('cap', 0):,}, 각진 채 둠 {low.get('keep', 0):,}: {st['lowered']:,}자. "
        f"낮추고도 떨어진 자리 {low.get('apart', 0):,}곳")
    report_qa(items, results)
    del results                      # 글자 전체의 계산 결과는 몇 GB다
    os2, hhea = allo["OS/2"], allo["hhea"]
    log(f"  덧붙인 글리프의 세로 범위(모든 마스터) {st['ymin']}…{st['ymax']}: hhea {hhea.descent}…{hhea.ascent}, win −{os2.usWinDescent}…{os2.usWinAscent}")

    follow, made, seats, rounds = add_extra(allo, ctx, names0)
    how = {}
    for h, _ in made.values():
        how[h] = how.get(h, 0) + 1
    log(f"  부품으로 짠 글자 {len(made):,}개({' · '.join(f'{k} {v:,}' for k, v in sorted(how.items()))}), 시각 크기(opsz)를 Allo와 같이 따르는 그림 {len(follow):,}개, "
        f"Allo의 도형에 크기를 맞춘 도형 {len(ctx['maps']['la'].fit)}개")
    finish_layout(allo, ctx, raw, rounds, *add_layout(allo, ctx, made, seats, rounds))
    log(f"  겹겹의 부품을 한 겹으로 편 글자 {flatten(allo)}개")
    identity.apply(allo)
    smooth_only(allo)
    pages, (n, new) = describe(allo), mark_overlaps(allo)
    log(f"  코드 페이지 {pages}, 유니코드 범위 {len(os2.getUnicodeRanges())}가지, 평균 폭 {os2.xAvgCharWidth}, 겹친 윤곽을 표시한 글리프 {n:,}개(그중 Allo의 글리프에 새로 한 것 {len(names0.intersection(new))}개)")

    log("[5/5] 저장")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allo.save(OUT)
    identity.note_check(identity.BUILT, OUT)
    (OUT_DIR / "OFL.txt").write_text(identity.ofl_text(), encoding="utf-8")
    log(f"→ {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.1f} MB, 글리프 {len(allo.getGlyphOrder()):,}개, {time.time() - t0:.0f}s)")


def finish_layout(font, ctx, raw, rounds, heirs, forms, marks, gaps, bench):
    """글리프를 다 더한 뒤: 문장 부호 · 따옴표를 한글 높이로 옮긴 글리프를 기본으로 쓰게 하고, 그 글리프와 Allo의 글자를 바탕으로 짠 글자(ǎ)에 원래 커닝을 준다.
    Allo의 둥근 점(ss05)은 모든 규칙의 끝에 싣는다. rounds: add_extra의 결과, heirs · forms · marks · gaps · bench: add_layout의 결과."""
    kr, wmap, items = ctx["kr"], ctx["wmap"], ctx["items"]
    parted = part_codes(font, bench, rounds)
    log(f"  문장 부호와 글리프를 나눈 글자 · 줄을 나누는 붙임표: {', '.join(n for _, n in parted) or '없음'}")
    log("  Pretendard ss05(Korean localization)를 기본으로")
    ss = apply_ss05(font, kr, wmap, bench, pre={it[0] for it in items if it[4] == "bracket"}, more=ctx["plan"].layout.late_pairs())
    report_ss05(*ss)
    tops = hangul_tops(items, raw, wmap)
    moved, dys = raise_quotes(font, wmap, tops, bench)
    log("    따옴표 올림(굵기별, 단위): " + ", ".join(f"{w}:{dys[w, extra_glyphs.HOME[1]]}" for w in extra_glyphs.WEIGHTS) + ": 한글 음절 위 끝 평균 " + ", ".join(f"{w}:{tops[w]:.0f}" for w in MASTER_WEIGHTS))
    rounds.raised()
    late = extra_layout.add_late_rules(font, ctx["plan"].layout, {extra_layout.ROUND_TAG: [rounds.known]})
    log("  한글 높이로 옮긴 부호를 쓰는 기능과 aalt(규칙 수): " + ", ".join(f"{k} {v:,}" for k, v in late.items()))
    def grouped(pairs):
        """(글리프, 사본) …을 {글리프: [사본 …]}으로. 사본의 사본(ǎ에서 다시 옮긴 것, 그것의 둥근 점)까지 담는다."""
        out = {}
        for g, twin in pairs:
            out.setdefault(g, []).append(twin)
        for ts in out.values():
            for t in ts:                         # 도는 동안 뒤에 붙인 것까지 본다
                ts += [x for x in out.get(t, ()) if x not in ts]
        return out

    lifted = {**ss[0], **moved, **dict(ss[1])}
    extend_kern(font, grouped([(b, n) for n, b in [*heirs.items(), *ctx["plan"].layout.twin.items()]] + parted + list(lifted.items()) + list(rounds.ours.items())))
    extend_kern(font, forms, rounds.first[0])    # 옮긴 커닝은 Allo에만 있는 모양(불가리아어의 Ж · 둥근 마침표)을 모른다
    log(f"    보이는 글자와 글리프를 나눈 보이지 않는 글자: {', '.join(part_unseen(font, bench)) or '없음'}")
    log(f"    옮긴 부호 {len(lifted)}개와 Allo의 글자를 바탕으로 짠 글자 {len(heirs):,}개에 원래 글리프의 커닝을 주었다")
    log("    커닝까지 넣으면 옆 글자에 부딪히는 짝을 띄웠다: {:,}짝(값 {:,}가지, 앞에 오는 글리프 {:,}개)".format(*gaps(grouped([*parted, *lifted.items(), *rounds.known.items()]))))
    log(f"  결합 기호의 자리: {marks()}")
    log(f"  Allo의 둥근 점(ss05)을 새 글리프 {rounds.write()}개까지 넓혀 모든 규칙의 끝에 실었다")
    extra_layout.as_extension(font)


# ── 검사 ──
def rec(gs, g):
    pen = DecomposingRecordingPen(gs)
    gs[g].draw(pen)
    return pen.value


def max_diff(a, b):
    if len(a) != len(b):
        return float("inf")
    m = 0.0
    for (op1, args1), (op2, args2) in zip(a, b):
        if op1 != op2 or len(args1) != len(args2):
            return float("inf")
        for p1, p2 in zip(args1, args2):
            m = max(m, abs(p1[0] - p2[0]), abs(p1[1] - p2[1]))
    return m


def poly_dist(a, b):
    """두 다각형 사이의 거리(한쪽의 꼭짓점에서 다른 쪽 변까지 거리의 최대)."""
    def seg_d(px, py, x0, y0, x1, y1):
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        t = 0 if L2 == 0 else max(0, min(1, ((px - x0) * dx + (py - y0) * dy) / L2))
        return math.hypot(px - x0 - t * dx, py - y0 - t * dy)
    m = 0.0
    for P, Q in ((a, b), (b, a)):
        for px, py in P:
            m = max(m, min(seg_d(px, py, *Q[k], *Q[(k + 1) % len(Q)]) for k in range(len(Q))))
    return m


def shape_dist(A, B):
    """윤곽 묶음 A의 각 윤곽에서 B의 가장 가까운 윤곽까지 거리의 최대(윤곽 순서가 달라도 된다).
    같은 모양이면 둘러싼 상자가 거의 같으므로, 상자가 가장 비슷한 윤곽 셋만 정밀하게 견준다
    (모든 쌍을 견주면 검사 시간의 9할이 여기서 나갔다. 후보를 줄이면 값은 같거나 커질 뿐이라 차이를 놓치지 않는다)."""
    if not A or not B:
        return 0.0 if not A and not B else float("inf")

    def box(p):
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        return min(xs), min(ys), max(xs), max(ys)

    bb = [box(b) for b in B]
    worst = 0.0
    for a in A:
        ba = box(a)
        near = sorted(range(len(B)), key=lambda j: max(abs(ba[k] - bb[j][k]) for k in range(4)))[:3]
        worst = max(worst, min(poly_dist(a, B[j]) for j in near))
    return worst


WALK_WEIGHTS = (100, 250, 400, 475, 650, 775, 900)  # 글꼴 테두리를 따라가 보는 굵기(주 마스터, 마디 후보, 후보 사이)
WALK_RONDS = (100, 75, 50)                # 둥근 정도(창 길이는 둥근 정도에 비례해 줄인다: 100 → 2단위, 50 → 1단위)


def walk_font(built, default, items, n=300, seed=3):
    """만든 글꼴의 테두리를 직접 따라가며 뾰족한 볼록 모서리를 센다: 둥글리기 코드도 마스터 자료도 쓰지 않고,
    글꼴 파일이 실제로 내는 윤곽(마스터 사이 위치 포함)만 본다. 표본은 분류마다 n자.
    돌려주는 값: {(둥근 정도, 굵기): (곳, 자, [많이 잡힌 글자…])}. 둥근 정도 0은 대조다(각진 모양이라 많이 잡혀야 맞다)."""
    import random

    rnd = random.Random(seed)
    by_kind = {}
    for it in items:
        by_kind.setdefault(it[4], []).append(it)
    sel = [it for v in by_kind.values() for it in (v if len(v) <= n else rnd.sample(v, n))]
    out = {}
    for r in WALK_RONDS + (0,):
        win = 2.0 * r / 100 if r else 2.0
        for w in (WALK_WEIGHTS if r else (400,)):
            gs = built.getGlyphSet(location={**default, "wght": w, "ROND": r}, normalized=False)
            hits = []
            for it in sel:
                k = len(true_corners(union_of(_contours(built, it[0], gs)), win=win))
                if k:
                    hits.append((k, shown(it)))
            hits.sort(reverse=True)
            out[(r, w)] = (sum(k for k, _ in hits), len(hits), [c for _, c in hits[:12]])
    return out, len(sel)


def report_walk(out, n):
    log(f"  글꼴 테두리 따라가기(표본 {n}자: 뾰족한 볼록 모서리, 마스터 사이 위치 포함)")
    for r in WALK_RONDS:
        row = " · ".join(f"굵기 {w}: {out[(r, w)][0]:,}곳({out[(r, w)][1]:,}자)" for w in WALK_WEIGHTS)
        log(f"    둥근 정도 {r}: {row}")
        worst = max(WALK_WEIGHTS, key=lambda w: out[(r, w)][0])
        if out[(r, worst)][0]:
            log(f"      많이 잡힌 글자(굵기 {worst}): {''.join(out[(r, worst)][2])}")
    log(f"    대조: 둥근 정도 0·굵기 400: {out[(0, 400)][0]:,}곳({out[(0, 400)][1]:,}자) (각진 모양이라 많이 잡혀야 맞다)")


def shaped(text, script, off=""):
    """만든 글꼴로 글(코드 포인트 목록)을 HarfBuzz로 배열한 글리프 이름. hb-shape가 없으면 None."""
    import shutil
    import subprocess

    exe = shutil.which("hb-shape")
    if not exe:
        return None
    r = subprocess.run([exe, "--no-positions", "--no-clusters", f"--script={script}", f"--features={off}", "--unicodes=" + ",".join(f"{c:04X}" for c in text), str(OUT)], capture_output=True, text=True)
    got = r.stdout.strip().strip("[]").split("|")
    if len(got) != len(text):
        raise SystemExit(f"hb-shape 결과의 글리프 수가 다르다({len(got)} ≠ {len(text)}) {r.stderr[:200]}")
    return got


def shaped_marks(marks):
    """만든 글꼴로 '가' 사이에 부호를 넣은 문장을 HarfBuzz로 배열해, '.hang' 글리프로 바뀐 글자를 (라틴 배열기, 한글 배열기, 한글 배열기 + calt · clig · liga 끔)으로 낸다.
    한글 배열기는 calt를 끄고, 자간을 준 문장에서는 clig · liga도 꺼진다: 세 결과가 같아야 어디서나 한글 높이에 맞는다. hb-shape가 없으면 None."""
    text = [0xAC00] + [c for m in marks for c in (m, 0xAC00)]
    runs = [shaped(text, *how) for how in (("latn",), ("hang",), ("hang", "-calt,-clig,-liga"))]
    return None if None in runs else [{c for c, g in zip(text, got) if g.endswith(".hang")} for got in runs]


DOTS = {True: ("한글…", "한글 …", "한글\u00a0…", "…한글", "大韓民國…", "ひらがな…", "カナ…カナ", "「…」", "한글、…", "㈜…", "ㅋㅋ…", "ﾡ…", "(…)",
               "…… 그래", "그래……", "“…… 네?”", "가………", "…….", "“…….”", "(……)", "……大韓"),      # 말줄임표를 한글 높이로 올릴 글. 잇달아 쓴 것은 모두 같은 높이다
        False: ("wait…", "wait …and", "1…2", "“…”", "…", "привет…", "……", "wait….", "wait…….", "wait…… ok")}                       # 라틴의 자리에 둘 글


def wrong_dots():
    """말줄임표의 높이가 DOTS와 다른 글. hb-shape가 없으면 None."""
    out = []
    for up, texts in DOTS.items():
        for t in texts:
            for script, off in (("latn", ""), ("hang", ""), ("hang", "-calt,-clig,-liga"), ("hani", ""), ("kana", "")):
                got = shaped([ord(c) for c in t], script, off)
                if got is None:
                    return None
                if any(g.endswith(".hang") != up for c, g in zip(t, got) if c == "…"):
                    out.append(f"{t}({script}{off})")
    return out


CLEAN_MAX = 24.0     # 원본 윤곽을 다듬은 글자(rounding.clean_masters)의 합친 모양이 원본에서 벗어나도 되는 거리(단위). 다듬기가 바꾸는 것은 작은 턱 · 뿔과
                     # 가는 굵기에서만 삐져나온 묻힌 획 끝이다(글자 전체에서 가장 큰 것 퀍 21.9, 굵기 100). 이보다 크면 획을 옮긴 것이다(寶가 한때 61.8이었다)
TIDY_TOL = 5.0       # 둥글리기 전에 다듬은 글자(extra_glyphs.tidy)가 다듬은 윤곽에서 벗어나도 되는 거리(단위): 엔진의 다듬기가 더 고치는 만큼. 지금 가장 큰 것이 4.0이다
OUTLINE_TOL = 1.05   # 둥근 정도 0의 윤곽이 원본과 떨어져도 되는 거리(단위): 정수로 맞춘 마스터를 보간한 만큼
WHITE_TOL = OUTLINE_TOL + 0.73      # 검은 도형 속의 흰 글자(❶): 도형과 글자로 나눌 때 원본 단위에서 한 번 더 정수로 맞춘다(반 단위 × 크기 비율 × √2: extra_glyphs.split_white)
POINT_TOL = 0.05     # 글꼴 파일의 점이 계산한 점과 달라도 되는 거리(단위): 축 위치를 1/16384 단위로 담으며 생기는 차이


def run_check(ctx):
    import random

    log("검사")
    built = lean(TTFont(OUT))
    allo = TTFont(path(FAMILIES["allo"]["variable"]))
    default, rule, maps, plan, items = ctx["default"], ctx["rule"], ctx["maps"], ctx["plan"], ctx["items"]
    src = {k: ctx["jp"] if k == "jp" else ctx["kr"] for k in SOURCES}
    bad = []   # 어긋난 것: 끝까지 본 뒤 한꺼번에 알리고 실패로 끝낸다

    # 1) 라틴: 원본 글리프는 윤곽·폭이 그대로여야 한다(여러 위치)
    locs = [default, {**default, "wght": 100}, {**default, "wght": 900, "opsz": 32, "ROND": 0}, {**default, "wght": 650, "ROND": 100, "opsz": 9}, {**default, "wght": 900, "ROND": 20}]      # 둥근 정도 10 · 30에 따로 그림이 있는 글자(ą)도 본다
    worst = 0.0
    for loc in locs:
        ga, gb = allo.getGlyphSet(location=loc, normalized=False), built.getGlyphSet(location=loc, normalized=False)
        for g in allo.getGlyphOrder():
            worst = max(worst, max_diff(rec(ga, g), rec(gb, g)), abs(ga[g].width - gb[g].width))
    log(f"  라틴 {len(allo.getGlyphOrder())}자 × 위치 {len(locs)}곳: 원본과 최대 차이 {worst:g}")
    bad += [f"라틴이 원본과 다르다({worst:g}단위)"] if worst else []

    # 2) OpenType 기능 표: Allo의 GSUB · GPOS가 그대로 들어 있고, 덧붙인 것은 Allo의 글자끼리에 아무 일도 하지 않는다(verify_layout).
    #    배열 결과를 두 원본과 견주는 검사는 오래 걸려 따로 돌린다(verify_layout.py)
    import verify_layout

    say, off = verify_layout.against_allo(allo, built)
    for t in say:
        log("  " + t)
    bad += off
    raised = set(extra_layout.raised(built).values())
    marks = [c for c, g in sorted(built.getBestCmap().items()) if g in raised]
    runs = shaped_marks(marks)
    if runs is None:
        log("  한글 문장의 문장 부호: hb-shape(HarfBuzz)가 없어 건너뛰었다")
    else:
        log(f"  한글 문장의 문장 부호(HarfBuzz, 가와 가 사이 {len(marks)}자): 한글 높이로 바뀐 것 라틴 배열기 {len(runs[0])}자 · 한글 배열기 {len(runs[1])}자 · 한글 배열기에서 calt · clig · liga를 끈 것 {len(runs[2])}자")
        bad += [] if runs[0] and runs[0] == runs[1] == runs[2] else ["한글 문장에서 문장 부호가 한글 높이로 바뀌지 않는다"]
        off = wrong_dots()
        log(f"  말줄임표의 높이(한글 · 한자 · 가나 · CJK 괄호 옆에서만 가운데, 글 {sum(map(len, DOTS.values()))}개 × 배열기 5가지): 어긋난 것 {len(off)}개")
        bad += [f"말줄임표의 높이가 어긋난 글: {', '.join(off[:8])}"] if off else []

    # 3) cmap: 덧붙이려던 글자가 모두 들어갔는가. Pretendard에 있는 글자(사설 영역 제외)가 우리 글꼴에 다 있는가. 원본에 그림이 있는 글자가 비어 있지 않은가
    cm = built.getBestCmap()
    want = {c: it[0] for it in items for c in it[3]}
    want.update({**{c: n for n, v in plan.comps.items() for c in v[1]}, **plan.equal})
    miss = [c for c, g in want.items() if cm.get(c) != g]
    lack = [c for f in (ctx["kr"], ctx["jp"], allo) for c in f.getBestCmap() if c not in cm and not extra_glyphs.private(c)]
    gs4 = built.getGlyphSet(location=default, normalized=False)
    blank = [c for c, g in want.items() if not outline(gs4, g) and plan.kcm.get(c) and plan.points(plan.kcm[c])[0]]
    log(f"  cmap: 덧붙인 글자 {len(want):,}자 중 빠지거나 다른 것 {len(miss)}자, 비어 있는 것 {len(blank)}자. 원본 셋(Allo · Pretendard · Pretendard JP)의 글자 가운데 없는 것 {len(set(lack)):,}자(사설 영역은 뺌)")
    bad += [f"cmap에 빠지거나 다른 글자 {len(miss)}자"] if miss else []
    bad += [f"비어 있는 글자 {len(blank)}자"] if blank else []
    bad += [f"원본에 있는데 없는 글자 {len(set(lack))}자: " + " ".join(f"U+{c:04X}" for c in sorted(set(lack))[:12])] if lack else []

    # 4) 둥근 정도 0: 윤곽 모양이 원본(대응 굵기 × 크기 비율)과 같아야 한다(둥글리기 코드와 무관한 대조: source_outline).
    raw, adv = ctx["raw"], ctx["adv"]
    solid = extra_glyphs.Solids(allo, plan).find([it for it in items if it[4] in ("wide", "latin")], raw, maps)
    dotted = {n for n, v in solid.items() if any(s[4] for s in v)}      # 그림 속의 점을 Allo의 점(둥근 정도 0에서 네모)으로 바꾼 글자는 원본(동그란 점)과 일부러 다르다(Allo의 ♥를 들인 ♡도 그렇다). 바꾼 윤곽은 아래에서 상자로 본다
    rnd = random.Random(1)
    by_kind, gsets = {}, {}
    for it in items:
        if it[0] not in dotted and it[2] not in plan.carved:      # Allo의 글자에서 덜어 낸 것(ˑ)은 원본의 그림이 아니다
            by_kind.setdefault(it[4], []).append(it)
    samples = {k: (v if len(v) <= 60 else rnd.sample(v, 60)) for k, v in by_kind.items()}
    # 원본 윤곽을 일부러 고친 글자는 원본과 다르다 → 따로 적는다: 한 획인 글자(문장 부호)의 홈 메우기(sharp_masters의 heal)와
    # 그 밖의 글자의 획 단위 다듬기(sharp_masters의 stems: rounding.clean_masters: 실금 · 높이 차 · 벌어진 꺾임 · 나온 꼭짓점 · 교차 턱).
    # 고친 글자는 윤곽을 나눈 방식도 원본과 다를 수 있어(짧은 획 끝 떼기 · 두 번 그린 윤곽 빼기) 합친 모양끼리 견준다(shapecheck.apart)
    # 도형(▪ · ⬆ · △)과 꺾인 표식(ѯ 위의 ˇ)은 Allo의 같은 꼴을 상자에 맞추거나 그만큼 둥글린 것이라 모서리의 자리가 원본과 조금 다르다
    rule_all = rule_at(rule, ALL_WEIGHTS)
    jobs_of = {it[0]: settled(glyph_tasks(it, raw, adv), maps[it[1]], rule_all) for its in samples.values() for it in its}
    white = {n for n, js in jobs_of.items() if js[0][0].endswith(extra_glyphs.PARTS[0])}
    #    넘기기 전에 원본의 윤곽을 다듬은 글자(extra_glyphs.tidy · inner_tip)는 넘긴 점이 원본의 점과 다르다. 흰 글자는 나눌 때 정수로 맞추므로 윤곽의 수로 안다
    tidied = {it[0] for its in samples.values() for it in its for parts, r in [([t[1] for t in jobs_of[it[0]]], raw[it[1]][it[2]])]
              if (sum(len(q[400][1]) for q in parts) != len(r[400][1]) if it[0] in white else any(sorted(tuple(p) for q in parts for p in q[w][0]) != sorted(map(tuple, r[w][0])) for w in MASTER_WEIGHTS))}
    healed = {it[0] for its in samples.values() for it in its for _, r, _, whole in jobs_of[it[0]]
              if it[0] in solid or it[0] in tidied or sharp_masters(r, maps[it[1]].scale) != sharp_masters(r, maps[it[1]].scale, maps[it[1]].stems if whole else None, maps[it[1]].stems)}
    for kind, its in samples.items():
        worst_w, worst, over = None, 0.0, 0.0
        row, hrow = [], []
        for w in SAMPLE_WEIGHTS:
            gb_ = built.getGlyphSet(location={**default, "wght": w, "ROND": 0}, normalized=False)
            m = mh = 0.0
            for name, key, sg, _, _ in its:
                C = source_outline(src, key, sg, maps[key], w, gsets)
                if kind == "latin":          # 옆 글자에 닿아 여백을 넓힌 글자는 통째로 옮겨져 있다. 여백은 verify_parts가 본다
                    d = extra_glyphs.slid([_flatten(c) for c in C], outline(gb_, name))
                    C = [[(x + d, *q) for x, *q in c] for c in C]
                if name in healed:
                    mh = max(mh, _shape.apart(_shape.union_of(_contours(built, name, gb_)), _shape.union_of(C)))
                else:
                    d = shape_dist(outline(gb_, name), [_flatten(c, 12) for c in C])
                    m, over = max(m, d), max(over, d - (WHITE_TOL if name in white else OUTLINE_TOL))
            row.append(f"{w}:{m:.2f}")
            hrow.append(f"{w}:{mh:.2f}")
            if m > worst:
                worst, worst_w = m, w
        bad += [f"{LABEL[kind]}: 둥근 정도 0이 원본과 다르다(굵기 {worst_w}에서 {worst:.2f}단위)"] if over > 0 else []
        nh = sum(1 for it in its if it[0] in healed)
        log(f"  {LABEL[kind]} {len(its) - nh}자·둥근 정도 0, 원본과의 윤곽 최대 거리(굵기별) " + " ".join(row))
        if nh:
            over = max(float(t.split(":")[1]) for t in hrow)
            bad += [f"{LABEL[kind]}: 다듬은 윤곽이 원본에서 너무 멀다({over:.1f}단위)"] if over > CLEAN_MAX else []
            log(f"  {LABEL[kind]} 가운데 원본 윤곽을 고친(홈 메우기 · 획 단위 다듬기 · 짧은 획 끝 떼기) {nh}자·둥근 정도 0, 합친 모양이 원본에서 벗어난 최대 거리(고친 길이만큼 다르다) " + " ".join(hrow))

    #    넘기기 전에 다듬은 글자(extra_glyphs.tidy)는 원본과 CLEAN_MAX까지 달라도 되어, 위의 견줌만으로는 엔진이 그 뒤에 더 바꾼 것을 모른다 → 그런 글자는 표본이 아니라 전부, 다듬은 윤곽과 견준다
    gb_, far = {w: built.getGlyphSet(location={**default, "wght": w, "ROND": 0}, normalized=False) for w in MASTER_WEIGHTS}, {}
    for it in (it for it in items if it[4] in ("wide", "latin") and it[0] not in solid and it[2] not in plan.carved):
        whole_ = raw[it[1]][it[2]]
        js = glyph_tasks(it, raw, adv)
        if len(js) > 2 or js[0][1] is whole_ or all(sorted(tuple(p) for t in js for p in t[1][w][0]) == sorted(map(tuple, whole_[w][0])) for w in MASTER_WEIGHTS) or built["glyf"][it[0]].isComposite():
            continue
        for w in MASTER_WEIGHTS:
            C = [c[::-1] if t[0].endswith(extra_glyphs.PARTS[1]) else c for t in js for c in sharp_masters(t[1], maps[it[1]].scale)[w]]      # 검은 도형 속의 흰 글자는 검은 글자로 넘긴다 → 뒤집으면 다시 구멍이다
            got = _contours(built, it[0], gb_[w])
            d = extra_glyphs.slid([_flatten(c) for c in C], [_flatten(c) for c in got]) if it[4] == "latin" else 0
            far[shown(it), w] = _shape.apart(_shape.union_of(got), _shape.union_of([[(x + d, *q) for x, *q in c] for c in C]))
    over = {k: round(d, 1) for k, d in far.items() if d > TIDY_TOL}
    log(f"  둥글리기 전에 다듬은 글자 {len({k for k, _ in far})}자·둥근 정도 0: 다듬은 윤곽에서 벗어난 최대 거리 {max(far.values(), default=0):.1f}단위" + (f" {max(far, key=far.get)}" if far else ""))
    bad += [f"다듬은 글자가 다듬은 윤곽과 다르다: {over}"] if over else []

    # 5) 굵기 × 둥근 정도: 글꼴에서 꺼낸 점 = 모형(주 마스터 + 마디)을 다시 계산해 보간한 점(델타가 맞게 들어갔는가).
    #    글꼴 쪽 값은 fontTools가 gvar를 풀어 낸 것이라, 마디의 삼각형 영역·세 묶음으로 나눈 보정까지 함께 확인된다.
    stems_all = {id(m): {w: stem_at(m.stems, w) for w in ALL_WEIGHTS} for m in maps.values()}
    #    바탕의 폭을 따라 두 끝이 서로 반대로 옮겨지는 줄(Ɏ · ɏ: extra_glyphs.follow_bars)은 통째로 옮긴 것이 아니라 여기서 견줄 수 없다: 폭이 둥근 정도를 따르는 Allo의 글자에 붙어 그 글자에만 쓰이는 부품
    used, wide_at = Counter(o for v in plan.comps.values() for o in v[3]), [built.getGlyphSet(location={**default, "wght": 900, "ROND": r}, normalized=False) for r in (0, 100)]
    slack = {o for v in plan.comps.values() if len({round(gs[v[3][0]].width) for gs in wide_at}) > 1 for o in v[3][1:] if used[o] == 1}
    some = [it for its in samples.values() for it in its[:25] if raw[it[1]][it[2]][400][0] and it[0] not in solid and it[2] not in plan.pair and it[0] not in slack and len(jobs_of[it[0]]) < 3]      # 획 끝을 끼운 흰 글자는 만든 뒤에 윤곽이 바뀐다
    #    둥글어지며 나가는 길이를 Allo의 규칙에 맞춘 획의 끝(extra_glyphs.follow_ends)은 모형과 다르다: 그 점들은 빼고 본다. 얼마나 나가는지는 verify_parts의 ends가 Allo의 규칙과 견준다
    bench = extra_glyphs.Bench(built)
    tips = {it[0]: extra_glyphs.movable(bench, it[0]) for it in some if it[1] in ("la", "lk")}
    cases = [(w, r) for w in list(range(100, 901, 50)) + [137, 425, 475, 625, 675, 775, 875] for r in (0, 25, 50, 75, 100)]
    worst, where, nknot = 0.0, None, 0
    for it in some:
        m, parts = maps[it[1]], []
        st = stems_all[id(m)]
        for _, rw, _, whole in jobs_of[it[0]]:
            parts.append(glyph_model(sharp_masters(rw, m.scale, st if whole else None, st), rule_all, st, whole=whole))
        nknot += sum(len(p["deltas"]) for p in parts)
        for w, r in cases:
            exp = model_point(parts[0], w, r) + [q for p in parts[1:] for q in (extra_glyphs.back(model_point(p, w, r), p["ends"]) if it[0] in white else model_point(p, w, r))]   # 둘째 것은 검은 도형 속의 흰 글자나 가나의 부호
            got = [(x, y) for x, y, _ in _points(built, it[0], {**default, "wght": w, "ROND": r})]
            assert len(got) == len(exp), it[0]
            if (w, r) == cases[0] and it[0] in tips:      # 만든 뒤에 고친 귀퉁이(extra_glyphs.even_corners)도 모형과 다르다
                tips[it[0]] |= {i for v in (100, 900) for q in extra_glyphs.odd_corners({z: model_point(parts[0], v, z) for z in (0, 50, 100)}, built["glyf"][it[0]].endPtsOfContours, stem_at(m.stems, v) / 2) for i in q} if len(parts) == 1 else set()
            if r and tips.get(it[0]):      # 둥근 정도 0에서는 어느 점도 옮기지 않았다: 모두 견준다
                got, exp = ([p for i, p in enumerate(ps) if i not in tips[it[0]]] for ps in (got, exp))
            if it[4] == "latin" and got:     # 통째로 옆으로 옮긴 만큼(여백을 넓힌 것 · 폭이 둥근 정도를 따르는 것)은 뺀다
                d = got[0][0] - exp[0][0]
                got = [(x - d, y) for x, y in got]
            d = _dev(got, exp)
            if d > worst:
                worst, where = d, (shown(it), w, r)
    log(f"  굵기 × 둥근 정도 {len(cases)}곳 × {len(some)}자(마디 {nknot}개): 글꼴의 점과 모형의 점의 최대 차이 {worst:.2f}" + (f" {where}" if where else ""))
    bad += [f"글꼴 파일의 점이 계산한 점과 다르다({worst:.2f}단위 {where})"] if worst > POINT_TOL else []

    # Allo의 모양으로 바꾼 윤곽(도형 · 테두리 · 꺾인 표식): 각진 모양의 상자가 원본과 같고, 둥글어질 때는 정한 점의 상자와 같은가
    # 둥글린 뒤 상자를 Allo의 짝에 맞춘 도형(☆: Solids.settle)은 각진 모양만 본다: 둥글린 뒤의 크기는 verify_parts가 짝과 견준다. 옆 글자와 떨어지게 옆으로 옮겨 놓은 글자(ʝ)는 옮긴 만큼 빼고 본다
    worst, where, flat_at = 0.0, None, {s: built.getGlyphSet(location={**default, "wght": s[0], "ROND": s[1]}, normalized=False) for s in extra_glyphs.NODES}
    home_of = {it[0]: it for it in items if it[0] in solid}
    for name, shapes in solid.items():
        _, key, sg, cps, kind = home_of[name]
        paired, letter = key == "la" and sg in plan.pair, kind == "latin" and any(ud.category(chr(c))[0] == "L" for c in cps or plan.stands.get(name, ()))
        for w, r in extra_glyphs.NODES:
            if r and paired:
                continue
            cs, d_ = _contours(built, name, flat_at[w, r]), 0
            if letter:
                sharp = outline(flat_at[w, 0], name)
                d_ = extra_glyphs.slid([_flatten(c) for c in source_outline(src, key, sg, maps[key], w, gsets)], sharp) + (extra_glyphs.slid(sharp, outline(flat_at[w, r], name)) if r else 0)
            for P, _, pts, _, dot, _ in shapes:
                x0, y0, x1, y1 = bbox([pts[w, r] if r or dot else P[w]])      # 점은 Allo의 점이라 크기도 Allo의 것이다
                want_b = x0 + d_, y0, x1 + d_, y1
                # 폭의 차는 두 끝의 어긋남이 더해진 것이라 반으로 나눠 한 끝의 허용 범위와 견준다. 옆으로 옮긴 만큼(d_)은 두 그림의 같은 높이끼리 견준 어림이라, 그림을 Allo의 것으로 바꾼 글자(ˬ)에서는 3단위까지 어긋난다: 크기와 높이는 그대로 보고 가로 자리만 그만큼 받아들인다
                off = lambda a, b: max(abs(a[1] - b[1]), abs(a[3] - b[3]), abs(a[2] - a[0] - b[2] + b[0]) / 2, abs(a[0] + a[2] - b[0] - b[2]) / 2 - (3 if letter else 0))      # noqa: B023
                d = min(off(bbox([c]), want_b) for c in cs)
                if d > worst:
                    worst, where = d, (name, w, r)
    log(f"  Allo의 모양으로 바꾼 도형 · 표식 {len(solid)}자: 둥근 정도 {ROND_MASTERS}에서 상자가 원본 × 크기 비율(둥글어질 때는 Allo의 같은 도형의 비율)과 최대 차이 {worst:.2f}단위")
    bad += [f"도형 · 표식의 상자가 원본과 다르다({worst:.1f}단위 {where})"] if worst > OUTLINE_TOL else []

    # 테두리로 그린 휜 도형(♡): 위에서는 우리가 만든 점의 상자와 견주었을 뿐이다 → 테두리의 두께(넓이의 차 × 2 ÷ 두 둘레의 합)를 원본과 견주고, 구멍이 좌우 가운데에 있는지 본다
    area_ = lambda c: abs(extra_glyphs._turning(c))
    rim = lambda cs: 2 * abs(area_(cs[0]) - area_(cs[1])) / sum(math.dist(p, q) for c in cs for p, q in zip(c, c[1:] + c[:1]))
    for name in sorted(n for n in dotted if home_of[n][1] == "la" and home_of[n][2] in plan.pair):
        _, key, sg, *_ = home_of[name]
        for w in MASTER_WEIGHTS:
            a, b = outline(flat_at[w, 0], name), [_flatten(c) for c in source_outline(src, key, sg, maps[key], w, gsets)]
            out_, in_ = sorted((bbox([c]) for c in a), key=lambda q: q[0] - q[2])
            thick, slant = rim(a) - rim(b), (in_[0] - out_[0]) - (out_[2] - in_[2])
            log(f"  {name} 굵기 {w}: 테두리의 두께 {rim(a):.1f}(원본 × 크기 비율 {rim(b):.1f}), 구멍의 왼쪽 · 오른쪽 여백 {in_[0] - out_[0]:.0f} · {out_[2] - in_[2]:.0f}")
            bad += [f"{name}의 구멍이 원본과 다르다(굵기 {w}: 두께의 차 {thick:.1f}, 좌우의 차 {slant:.1f})"] if abs(thick) > OUTLINE_TOL + 0.5 or abs(slant) > 2 else []

    # 폭의 변화가 적힌 두 표가 같은가
    odd = odd_widths(built)
    log(f"  폭의 변화가 HVAR 표와 gvar 표에서 다른 글리프 {len(odd)}개" + (f": {list(odd.items())[:6]}" if odd else ""))
    bad += [f"폭의 변화가 두 표에서 다른 글리프 {len(odd)}개: {sorted(odd)[:6]}"] if odd else []

    # 겹친 윤곽의 표시가 저장한 파일에 다 있는가. 이름표 · 라이선스 표기가 규칙대로인가
    n, lost = mark_overlaps(built)
    log(f"  겹친 윤곽 {n:,}개 가운데 표시가 없는 것 {len(lost)}개 · 이름표 · 라이선스 표기에서 어긋난 것 {len(identity.problems(built))}가지")
    bad += [f"겹친 윤곽에 표시가 없는 글리프 {len(lost)}개: {lost[:6]}"] if lost else []
    bad += [f"부품이 또 부품으로 짜인 글리프 {len(nested(built))}개"] if nested(built) else []
    bad += [f"이름표 · 라이선스 표기: {t}" for t in identity.problems(built)]

    # 6) 폭: 둥글린 글자 전부의 폭이 원본 × 크기 비율과 같은가(HVAR: 굵기 따라 폭이 바뀌는 글자까지)
    #    라틴 크기의 글자는 옆 글자에 닿는 쪽의 여백을 넓혔고 대각선 끝이 둥글어지는 만큼 폭을 줄였다 → 각진 모양에서 보고, 넓어진 것은 따로 적는다(좁아진 것은 없어야 한다)
    worst, vary, wider = 0.0, 0, {}
    sets = {(w, r): built.getGlyphSet(location={**default, "wght": w, "ROND": r}, normalized=False) for w in MASTER_WEIGHTS for r in (0, default["ROND"])}
    for name, key, sg, cps, kind in items:
        want_w = {w: sets[w, 0][plan.carved[sg][0]].width if sg in plan.carved else round(adv[key][sg][w] * maps[key].scale) for w in MASTER_WEIGHTS}      # Allo의 글자에서 덜어 낸 것(ˑ)의 폭은 그 글자의 것이다
        vary += len(set(want_w.values())) > 1
        d = [sets[w, 0 if kind == "latin" else default["ROND"]][name].width - v for w, v in want_w.items()]
        if kind == "latin" and any(ud.category(chr(c))[0] == "L" for c in cps or plan.stands.get(name, ())) and min(d) >= 0 and 0 < max(d) <= max(extra_glyphs.NARROWEST.values()):
            wider[name] = round(max(d))
        else:
            worst = max([worst] + [abs(v) for v in d])
    log(f"  둥글린 글자 {len(items):,}개의 폭(굵기 100·400·900: 굵기에 따라 바뀌는 것 {vary:,}개): 원본 × 크기 비율과 최대 차이 {worst:g}. 옆 글자와 떨어지게 여백을 넓힌 글자 {len(wider)}개: {' '.join(f'{n}+{v}' for n, v in wider.items())}")
    bad += [f"글자의 폭이 다르다({worst:g}단위)"] if worst else []

    # 7) 크기 · 굵기 · 따옴표: 만든 글꼴에서 잰 한글과 라틴의 관계
    report_match(built, default, items)

    # 8) 글꼴의 테두리를 직접 따라가 본다(마스터 사이 위치 포함)
    report_walk(*walk_font(built, default, items))
    identity.note_check("빌드", OUT, not bad)
    if bad:
        raise SystemExit("검사 실패: " + " / ".join(bad))
    log("검사 통과")


def report_match(built, default, items):
    """만든 글꼴에서 굵기마다 한글(완성형 2,350자의 상자 평균)과 라틴의 크기 · 자리 · 획 두께, 따옴표의 위 끝을 재어 찍는다."""
    cm = built.getBestCmap()
    names = [it[0] for it in items if it[4] == "hangul" and common_syllable(it[3][0])]
    if not names:
        return log("  한글과 라틴의 맞춤: 완성형 음절이 없어 재지 않았다")
    rows = []
    for w in (100, 400, 700, 900):
        gs = built.getGlyphSet(location={**default, "wght": w}, normalized=False)

        def box(g):
            bp = BoundsPen(gs)
            gs[g].draw(bp)
            return bp.bounds

        b = [box(g) for g in names]
        lo, hi, cap = sum(v[1] for v in b) / len(b), sum(v[3] for v in b) / len(b), box(cm[ord("H")])[3]
        bar = stem_bar_built(gs, cm)
        q = (box(cm[ord("“")] + ".hang")[3] + box(cm[ord("”")] + ".hang")[3]) / 2
        rows.append(f"{w}: 높이 ÷ 대문자 {(hi - lo) / cap:.3f}, 가운데 차 {(hi + lo - cap) / 2:+.0f}, ㅣ ÷ l {bar / stem_l(built, {**default, 'wght': w}):.2f}, 따옴표 − 한글 위 끝 {q - hi:+.0f}")
    log("  한글과 라틴의 맞춤: " + " | ".join(rows))


def stem_bar_built(gs, cm):
    """만든 글꼴의 한글 'ㅣ' 두께(글자 높이 절반)."""
    c = outline(gs, cm[0x3163])
    b = bbox(c)
    return max(e - s for s, e in scan(c, (b[1] + b[3]) / 2 + 0.37))


def check_only():
    """만들어 둔 시험판을 검사한다(원본에서 마스터 자료는 다시 꺼낸다)."""
    ctx = prepare()
    raw, adv, stems = extract_all(ctx)
    run_check({**ctx, "raw": raw, "adv": adv, "stems": stems})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="만든 뒤 검사까지(새 프로세스에서: 만들 때 쓴 메모리를 내놓고 시작한다)")
    ap.add_argument("--check-only", action="store_true", help="이미 만든 시험판을 검사만 한다")
    ap.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 4), help="작업 프로세스 수(기본 4: 기계의 다른 작업을 막지 않게)")
    a = ap.parse_args()
    if a.check_only:
        check_only()
    else:
        build(a.jobs)
        if a.check:
            sys.stdout.flush()
            os.execv(sys.executable, [sys.executable, "-I", __file__, "--check-only"])
