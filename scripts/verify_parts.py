#!/usr/bin/env python3
"""더한 글자(라틴 확장 · 그리스 · 키릴 · 전각 · 단위 · 기호)의 모양을 글자끼리 견준다: 부품으로 짠 글자의 자리와 이음, 도형과 점, 시각 크기 · 둥근 정도를 따르는 높이와 폭.
만든 글꼴과 원본이 내는 윤곽만 본다. 짜는 코드에서는 어느 글자를 어느 부품으로 짰는지(계획)만 읽는다.

    .venv/bin/python -I scripts/verify_parts.py [글꼴 파일] [--part 이름] [--list]     # 없으면 build/allo/의 시험판(약 2분). 어긋난 것이 있으면 종료코드 1

rows    나란히 놓은 글자(ǆ · ₨ · ㎏ · Ⅱ): 부품이 모두 밑줄에 앉고, 옆 글자의 자리로 넘어가지 않는다.
widths  폭이 둥근 정도를 따르는 Allo의 글자(A · V · k …)를 쓰는 글자는 폭도 그만큼 따른다. 꼬리나 가로줄이 옆으로 나온 쪽(Қ의 오른쪽)은 여백이 그대로다.
sides   글자의 옆 여백은 굵어질수록 넓어지지 않고(원본의 ω · Σ는 넓어진다), 굵은 글자에서만 폭 밖으로 나오지도 않는다(원본의 Ҷ). 원본의 여백이 멀쩡한 낱그림은 원본과 같다. 기호를 얹은 글자는 그쪽으로 나온 부품이 없으면 바탕 글자의 여백
        그대로다. 큰 시각 크기에서 옆 글자의 자리로 넘어가지 않는다.
cells   전각 칸의 글자는 원본이 칸 안에 들면 칸 안에 든다.
whole   원본에서 이어진 한 덩어리인 글자(ң · ӻ · ғ)는 어느 굵기 · 시각 크기 · 둥근 정도에서도 한 덩어리다. 떨어져 있는 부품(ḟ의 점 · Ἁ의 숨 기호)은 닿지 않는다.
shapes  테두리만 그린 도형은 속을 채운 짝(☆ · ★)과 크기의 비율이 원본과 같다. 각진 모양(둥근 정도 0)에 동그란 점이 남지 않는다. 긴 화살표는 짧은 화살표와 높이가 같다.
sizes   원본에서 l · t의 기둥, p의 다리와 끝의 높이가 같은 글자(ɖ · ƫ · ɼ)는 우리 글꼴에서도 Allo의 그 글자와 같고, 갈고리(ɓ · ɗ)는 l보다 원본에서만큼 높다. 통째로 그린 글자 가운데 부품으로 나눈 것(Ⱥ · Ό)은 바탕이 Allo의 글자다.
        원본에서 z · o와 높이가 같은 끝(ɥ · ɹ의 위, ʎ의 아래)은 어느 시각 크기에서도 그렇고, 시각 크기를 따라 옮길 때 이웃한 점끼리 갈리거나 위아래가 뒤바뀌지 않는다. 위에 떨어져 있는 조각은 시각 크기가 달라져도 크기가 같다. 시각 크기 32에서 소문자의 위 끝이 Allo의 z · o와 함께 내려가고, 각진 글자의 모서리에 가시가 없다. 분수 ⅚은 ⅝과 높이가 같다. 원본에서 i의 점과 같은 점(ɉ · ʝ)은 Allo의 i의 점과 높이가 같다.
tails   밑줄에 단 꼬리(ң · қ · ҋ · Ӻ)의 깊이는 같은 꼬리를 단 글자끼리 같다. 끝이 평평한 꼬리는 둥근 정도가 바뀌어도 같고, 원본에서 ц의 꼬리를 쓴 것은 Allo의 ц와 같다.
ends    그린 글자의 곧은 획이 Allo의 l · p · µ · ц(아래), u · t · H · l(위)과 같은 높이에서 평평하게 끝나면, 둥글어질 때 밖으로 나가는 길이가 Allo의 그 끝과 같다.
        다른 높이에서 · 옆으로 끝나면 나가지 않는다. 굵기 600과 시각 크기 32에서도 본다.
heads   둥근 정도 100에서 휜 획의 끝이 동그랗다: 비스듬히 잘린 끝(ε · ③)도 끝 변과 두 옆 변에 닿는 동그라미다. Allo의 c · s · 3이 그렇다.
mends   원본이 어긋나게 그린 것이 남아 있지 않다: 기본 굵기만 굵은 세로획(σ), 다른 첨자보다 큰 첨자(ʱ), 한 굵기에서만 서로 뒤집은 모양이 아닌 짝(◌̋와 ◌̏), 소문자와 반대쪽에 달린 꼬리(Ӌ), 한쪽만 기운 꼬리(Ҵ), 줄에서 벗어난 점(⁝),
        [보다 굵은 CJK 괄호, 획에 붙은 네모난 점(※), 사이 굵기에서만 넓은 폭(ǂ).
corners 둥글린 뒤에도 남은 뾰족한 귀퉁이가 없다. 굵기 100 · 400 · 900과 글자마다 따로 둔 굵기의 마디(대개 600)에서, 둥근 정도 100은 시각 크기 9 · 14 · 32, 50은 14에서 본다.
marks   글자 아래에 떨어져 앉는 기호(ṳ · ḛ)의 가운데는 같은 글자의 아래 점(ụ · ẹ)과 같다.
bars    부품으로 짠 글자를 가로지르는 획(ɨ · ɉ · ғ의 가로줄)은 떠 있는 점을 뺀 몸통에서 잰 높이의 비율이 원본과 같고, 시각 크기가 달라져도 같다. 기둥이 높은 글자의 소문자 높이보다 위에 걸친 것(ƀ)은 Allo의 đ와 같은 높이다.
same    유니코드가 같은 글자라고 한 것(K = U+212A)과 정해진 폭의 빈칸(U+2004 = 전각의 1/3).
"""
from __future__ import annotations

import functools
import math
import statistics
import sys
import time
import unicodedata as U
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fontTools.pens.basePen import NullPen  # noqa: E402
from fontTools.pens.recordingPen import DecomposingRecordingPointPen, RecordingPen  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.varLib.models import piecewiseLinearMap  # noqa: E402

from measure import bbox, outline, scan  # noqa: E402
from extra_glyphs import NARROWEST, is_script, slid  # noqa: E402
from shapecheck import REACH_MIN, SC, _and, _area, fatten, reach_corners, sharp_corners, union_of  # noqa: E402

WEIGHTS = (100, 400, 900)
SPOTS = [(w, o, r) for w in WEIGHTS for o in (14, 32) for r in (0, 50, 100)]
ONE = (1, 0, 0, 1)
MARKS = ("Mn", "Me", "Mc")
AWAY = 160          # 글자 전체의 세로 가운데가 원본에서 이만큼(em의 8%)까지 달라도 된다: 글자에 얹은 기호는 Allo의 것이라 높이가 원본과 조금씩 다르다
OVER = 40           # 칸을 이만큼(단위: em의 2%)까지 넘는 것은 둔다: Allo의 글자가 원본보다 넓다
NEAR = 6            # 이 거리 안이면 맞닿은 것이다
RATIO = 0.015       # 도형의 크기 비율이 원본과 이만큼까지 달라도 된다
LEVEL = 12          # 높이가 이만큼까지 달라도 된다
MILD, FEW = 0.1, 14      # 휜 획의 끝을 물리다 남겨도 되는 만큼: 끝의 너비에 대한 비율과 단위 가운데 작은 쪽. 가는 ꟿ은 비율에, 굵은 ƽ는 단위에 걸린다
# 유니코드 이름이 서로 좌우의 짝이라고 말하는 기호: (이름의 말, 짝의 이름에서 그 자리에 오는 말)
MATES = (("DOUBLE ACUTE", "DOUBLE GRAVE"), ("LEFT HALF RING", "RIGHT HALF RING"), ("LEFT ARROWHEAD", "RIGHT ARROWHEAD"), ("REVERSED COMMA", "COMMA"), ("REVERSED GLOTTAL", "GLOTTAL"))
DENT = 0.18         # 마스터와 그 사이의 굵기에서 둥근 머리가 동그라미 안으로 반지름의 이만큼 넘게 패면 어긋난 것이다. Allo 자신의 휜 끝도 ◌̆과 Ŋ에서 0.14까지, ↩에서 0.21까지 팬다(실측 25곳). 원본이 좁게 자른 Ϟ의 끝은 굵기 100에서 0.17: 4단위다
CORNER = 25         # 테두리가 한 점에서 이만큼(도) 넘게 꺾이면 귀퉁이다. 곡선을 편 토막 하나는 그만큼 꺾이지 않는다
SLACK = 130         # 빗금 양쪽의 작은 글자까지의 틈의 차가 원본과 이만큼(단위)까지 달라도 된다: 작은 글자의 크기와 여백은 Allo의 것이다(잰 값은 100 안쪽, 첫 글자를 바탕으로 보고 놓았을 때는 190-260)
OVAL, LEAF = 0.25, 0.4      # 둥근 머리가 끝에 닿는 동그라미에서 반지름의 OVAL배 넘게 벗어나면 적어 두고, Allo의 2 · 5 · g · Л(0.34까지)보다 더 벗어나 LEAF배를 넘으면 나뭇잎처럼 뾰족한 것이다(빌드는 0.12가 넘는 것을 고친다. 가는 획은 반지름이 20단위라 정수로 맞춘 자국이 0.05다)
SHARP = 30          # 둥글린 뒤에 이만큼(도) 넘게 꺾인 자리를 본다
# 둥글린 뒤에도 뾰족한 귀퉁이가 남는 원본의 그림 {글자: (까닭, [글자의 상자에서 그 귀퉁이가 있는 자리 (가로, 세로의 비율) …])}. 다른 자리에 생긴 귀퉁이는 어긋난 것이다
KNOWN = {"Ϝ": ("가운데 팔과 아래로 꺾인 획의 귀퉁이가 원본에서 굵기에 따라 2-60단위 어긋나 있다", [(0.91, 0.51)]), "Ϟ": ("꺾인 자리의 끝을 원본이 8-61단위로 좁게 잘랐다", [(0.05, 0.22), (0.92, 0.84)])}
UNLIKE = 0.25       # 두 그림의 상자를 맞춰 겹쳤을 때 어긋난 넓이가 이보다 크면 다른 글자꼴이다
SAME = 4             # 같은 높이로 보는 차이
SPREAD = 1.5        # 한 모서리에 모인 점은 이만큼 안에 있다


class Face:
    """글꼴 하나를 여러 자리에서 잰다. 자리는 (굵기, 시각 크기, 둥근 정도): 원본은 (굵기,)."""
    TAGS = ("wght", "opsz", "ROND")

    def __init__(self, font):
        self.font, self.cm, self.names = font, font.getBestCmap(), set(font.getGlyphOrder())
        self._sets, self._got = {}, {}

    def at(self, s):
        if s not in self._sets:
            self._sets[s] = self.font.getGlyphSet(location=dict(zip(self.TAGS, s)), normalized=False)
        return self._sets[s]

    def _keep(self, what, g, s, make):
        k = what, g, s
        if k not in self._got:
            self._got[k] = make()
        return self._got[k]

    def lines(self, g, s):
        return self._keep("lines", g, s, lambda: outline(self.at(s), g))

    def box(self, g, s):
        return self._keep("box", g, s, lambda: bbox(self.lines(g, s)))

    def adv(self, g, s):
        def make():
            q = self.at(s)[g]
            q.draw(NullPen())       # 그린 뒤에야 그 굵기의 폭이 나온다(HVAR 표가 없는 Pretendard)
            return q.width
        return self._keep("adv", g, s, make)

    def parts(self, g, s):
        def make():
            rp = RecordingPen()
            self.at(s)[g].draw(rp)
            return [(v[0], tuple(v[1])) for op, v in rp.value if op == "addComponent"]
        return self._keep("parts", g, s, make)

    def near(self, g):
        """글리프 g의 부품의 이름들(부품의 부품까지)."""
        q = self.font["glyf"][g]
        return {n for c in (q.components if q.isComposite() else ()) for n in (c.glyphName, *self.near(c.glyphName))}

    def shape(self, g, s):
        return self._keep("shape", g, s, lambda: union_of([[(x, y, True) for x, y in c] for c in self.lines(g, s)]))

    def contours(self, g, s):
        """윤곽마다 [(x, y, 지나는 점인가) …]."""
        pen, out = DecomposingRecordingPointPen(self.at(s)), []
        self.at(s)[g].drawPoints(pen)
        for op, a, _ in pen.value:
            if op == "beginPath":
                out.append([])
            elif op == "addPoint":
                out[-1].append((*a[0], a[1] is not None))
        return out


def pieces(shape):
    """떨어진 덩어리의 수."""
    a = [_area([q]) for q in shape]
    side = 1 if max(a, key=abs, default=0) > 0 else -1
    return sum(1 for v in a if v * side > 200)


def moved(shape, t):
    xx, xy, yx, yy, dx, dy = t
    return [[(round(xx * x + yx * y + dx * SC), round(xy * x + yy * y + dy * SC)) for x, y in p] for p in shape]


def laid(b, t):
    """상자 b를 변형 t로 옮긴 상자."""
    xs, ys = zip(*((t[0] * x + t[2] * y + t[4], t[1] * x + t[3] * y + t[5]) for x in b[::2] for y in b[1::2]))
    return min(xs), min(ys), max(xs), max(ys)


def touching(A, C, d=0):
    return bool(A and C) and abs(_area(_and(fatten(A, d) if d else A, C))) > 4


def apart(A, C, most):
    """두 모양의 거리(most까지)."""
    if touching(A, C):
        return 0.0
    lo, hi = 0.0, float(most)
    if not touching(A, C, hi):
        return hi
    while hi - lo > 1:
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if touching(A, C, mid) else (mid, hi)
    return lo


def flats(c, axis):
    """윤곽 c에서 축 axis(0 가로 · 1 세로)의 한 자리에 이어진 점들로 된 끝 [([점의 번호 …], 큰 쪽 1 · 작은 쪽 −1, 두 옆 변에서 모서리와 떨어진 첫 점의 번호 둘)]."""
    m, i, out = len(c), 0, []
    first = next((j for j in range(m) if abs(c[j][axis] - c[j - 1][axis]) > 1), None)
    area = sum(s[0] * t[1] - t[0] * s[1] for s, t in zip(c, c[1:] + c[:1]))
    while first is not None and i < m:
        run = [(first + i) % m]
        while len(run) < m and abs(c[(run[-1] + 1) % m][axis] - c[run[0]][axis]) <= 1:
            run.append((run[-1] + 1) % m)
        i += len(run)
        p, q = c[run[0]], c[run[-1]]
        if len(run) < 2 or abs(p[1 - axis] - q[1 - axis]) < 20 or not (p[2] and q[2]):
            continue
        u, v = (next((j % m for j in range(i_ + z, i_ + z * (m - len(run) + 1), z) if math.dist(c[j % m][:2], r[:2]) >= 20), None) for i_, z, r in ((run[0], -1, p), (run[-1], 1, q)))      # 모서리에서 20단위 떨어진 첫 점
        if u is None or v is None:
            continue
        a, b = ((c[j][0] - r[0], c[j][1] - r[1]) for j, r in ((u, p), (v, q)))
        one, two = sorted((abs(a[axis]) / math.hypot(*a), abs(b[axis]) / math.hypot(*b)))
        if a[axis] * b[axis] > 0 and one > 0.5 and (two > 0.8 or (a[0] * b[0] + a[1] * b[1]) / math.hypot(*a) / math.hypot(*b) > 0.94) and ((q[0] - p[0]) * b[1] - (q[1] - p[1]) * b[0]) * area > 0:      # 한쪽은 60도까지(z), 나란하면 둘 다(ᵏ의 팔)
            out.append((run, -1 if a[axis] > 0 else 1, u, v))
    return out


def front(p, q, way):
    """변 p → q의 (바깥쪽 방향, 길이). way: 윤곽이 시계 반대로 돌면 양수."""
    x, y, far = q[0] - p[0], q[1] - p[1], math.dist(p[:2], q[:2])
    return ((y / far, -x / far) if way > 0 else (-y / far, x / far)), far


def slants(c):
    """윤곽 c의 비스듬한 곧은 변 가운데 두 옆이 모두 뒤로 물러나는 끝 [(앞 귀퉁이에 모인 점의 번호 …, 뒤 귀퉁이의 것 …)]과 윤곽이 도는 쪽."""
    m, spots_, out = len(c), [], []
    first = next((j for j in range(m) if math.dist(c[j][:2], c[j - 1][:2]) > 1), None)
    for j in ((first + i) % m for i in range(m if first is not None else 0)):
        spots_.append([j]) if j == first or math.dist(c[j][:2], c[j - 1][:2]) > 1 else spots_[-1].append(j)
    way = sum(s[0] * t[1] - t[0] * s[1] for s, t in zip(c, c[1:] + c[:1]))
    for P, Q in zip(spots_, spots_[1:] + spots_[:1]) if len(spots_) > 2 else ():
        p, q = c[P[-1]], c[Q[0]]
        if not (p[2] and q[2]) or math.dist(p[:2], q[:2]) < 20 or min(abs(p[0] - q[0]), abs(p[1] - q[1])) <= 1:
            continue
        a, b = (next((c[(k + z * t) % m] for t in range(1, m) if math.dist(c[(k + z * t) % m][:2], c[k][:2]) >= 20), None) for k, z in ((P[0], -1), (Q[-1], 1)))
        if a is None or b is None:
            continue
        (nx, ny), _ = front(p, q, way)
        (u, v), (x, y) = (((s[0] - r[0]) / math.dist(s[:2], r[:2]), (s[1] - r[1]) / math.dist(s[:2], r[:2])) for s, r in ((a, p), (b, q)))
        one, two = sorted((-u * nx - v * ny, -x * nx - y * ny))
        if one > 0.5 and (two > 0.8 or u * x + v * y > 0.94):
            out.append((P, Q))
    return out, way


class Check:
    def __init__(self, built):
        import build_allo as B
        import extra_glyphs as X

        ctx = B.prepare()
        self.o, self.k, self.plan, self.X = Face(built), Face(ctx["kr"]), ctx["plan"], X
        top = next(a.maxValue for a in ctx["kr"]["fvar"].axes if a.axisTag == "wght")
        near = lambda m: X.weights_of(m, lambda v: min(v[0], top))
        self.size = {"wide": (ctx["maps"]["kr"].scale, near(ctx["maps"]["kr"])), "latin": (ctx["maps"]["la"].scale, near(ctx["maps"]["la"]))}
        self.lift = {"wide": ctx["maps"]["kr"].lift, "latin": 0}
        self.comps = {n: v for n, v in self.plan.comps.items() if n in self.o.names}
        self.allo = set(ctx["allo"].getGlyphOrder())
        self.new = {n: v[1] for n, v in self.comps.items()}
        self.new.update({it[0]: it[3] for it in ctx["items"] if it[0] in self.o.names and it[4] in ("wide", "latin")})
        self.group = {**{it[0]: (it[2], it[4]) for it in ctx["items"]}, **{n: (v[0], v[2]) for n, v in self.comps.items()}}
        self.fitted = [(it[0], self.plan.pair[it[2]]) for it in ctx["items"] if it[1] == "la" and it[2] in self.plan.pair and it[0] in self.o.names]      # Allo의 짝에 상자를 맞춘 도형

    def show(self, name):
        return "".join(map(chr, self.new.get(name) or ())) or name

    def upside(self, name):
        """Allo의 글자 하나를 위아래로 뒤집어 만든 글자(ʇ = t)면 그 Allo의 글리프, 아니면 None. 제 윤곽으로 풀어 담은 글꼴에서도 알 수 있게 원본의 부품으로 가린다."""
        g, _, grp, ours, turn = self.comps.get(name, (None, None, None, (), None))
        if len(ours) != 1 or ours[0] not in self.allo:
            return None
        ps = self.k.parts(g, self.src(grp, 400))
        return ours[0] if (turn[1] if turn else ps[0][1] if len(ps) == 1 else ONE + (0, 0))[3] < 0 else None

    def src(self, grp, w):
        return (self.size[grp][1][w],)

    # 겹겹의 부품은 만든 글꼴에서 한 겹으로 펴여 있어(build_allo.flatten) 부품의 이름도 수도 계획과 달라진다
    def leaves(self, g):
        """글리프 g가 펴였을 때의 조각 수."""
        q = self.o.font["glyf"][g] if g in self.o.names else None
        return sum(self.leaves(c.glyphName) for c in q.components) if q is not None and q.isComposite() else 1

    def groups(self, name, s):
        """만든 글자 name에서 계획의 부품마다 제 조각들 [[(글리프, 변형) …] …]. 제 윤곽으로 푼 글자는 None."""
        ps, ours = self.o.parts(name, s), self.comps[name][3]
        each = [1 if len(ps) == len(ours) else self.leaves(a) for a in ours]
        return [ps[sum(each[:i]):sum(each[:i + 1])] for i in range(len(each))] if ps and len(ps) == sum(each) else None

    def seat(self, g, piece, s):
        """부품 g의 첫 조각 piece(글리프, 변형)가 놓인 자리에서 g 안에서의 그 조각의 자리를 뺀 것(가로, 세로)."""
        own = self.o.parts(g, s) if piece[0] != g else []
        x, y = own[0][1][4:] if own else (0, 0)
        return piece[1][4] - x, piece[1][5] - y

    # ── 나란히 놓은 글자 ──
    def rows(self):
        """원본에서 제 코드가 있는 글자 · 숫자 · 부호가 밑줄에 왼쪽부터 놓인 것. 이웃과 반 넘게 겹친 것은 포갠 것이다."""
        k, seen, low, out, blind = self.k, [], {}, {}, []
        for name, (g, cps, grp, ours, turn) in self.comps.items():
            if turn or name in self.plan.frac or len(ours) < 2:
                continue
            ok = True
            for w in WEIGHTS:
                s = self.src(grp, w)
                ps = k.parts(g, s)
                if any(t[:4] != ONE or abs(t[5]) > 0.5 or p not in self.plan.rev or U.category(chr(self.plan.rev[p])) in ("Sk", "Co", *MARKS) for p, t in ps):
                    ok = False
                    break
                bs = [(k.box(p, s)[0] + t[4], k.box(p, s)[2] + t[4]) for p, t in ps]
                if any(b[0] <= a[0] or b[1] <= a[1] or a[1] - b[0] > min(a[1] - a[0], b[1] - b[0]) / 2 for a, b in zip(bs, bs[1:])):
                    ok = False
                    break
            if not ok:
                continue
            seen.append(name)
            S = self.size[grp][0]
            if self.groups(name, SPOTS[0]) is None:
                blind.append(name)
            for s in SPOTS:
                for q, bits in zip(ours, self.groups(name, s) or ()):
                    y = self.seat(q, bits[0], s)[1]
                    if abs(y) > 0.5:
                        low.setdefault(name, []).append((s, q, round(y)))
                b, a, c, d = self.o.box(name, s), self.o.adv(name, s), k.box(g, self.src(grp, s[0])), k.adv(g, self.src(grp, s[0]))
                l, r = ours[0], ours[-1]            # Allo의 글자가 본래 갖는 여백(큰 시각 크기의 r은 다음 글자 쪽으로 28단위 나온다)은 그대로다
                own = [v if q in self.allo else 0 for q, v in ((l, self.o.box(l, s)[0]), (r, self.o.adv(r, s) - self.o.box(r, s)[2]))]
                for side, ours_, theirs, least in (("왼쪽", b[0], c[0] * S, own[0]), ("오른쪽", a - b[2], (d - c[2]) * S, own[1])):
                    if ours_ < min(0, theirs, least) - OVER / 2:
                        out.setdefault(name, []).append((s, side, round(ours_), round(theirs)))
        return f"나란히 놓은 글자 {len(seen)}자(제 윤곽으로 풀려 부품의 높이를 보지 못한 것 {len(blind)}자 {' '.join(map(self.show, blind))})", {"부품이 밑줄에서 벗어난 것": low, "옆 글자의 자리로 넘어간 것": out}

    # ── 둥근 정도를 따르는 폭 ──
    def widths(self):
        o, bent, off, n = self.o, set(), {}, 0
        for g in self.allo | {q for v in self.comps.values() for q in v[3] if q in self.o.names}:
            if any(abs(o.adv(g, (w, 14, r)) - o.adv(g, (w, 14, 50))) > 0.5 for w in WEIGHTS for r in (0, 100)):
                bent.add(g)
        for name, (g, cps, grp, ours, turn) in self.comps.items():
            if not bent & set(ours):
                continue
            n += 1
            row = len(ours) > 1 and all(o.adv(q, SPOTS[0]) > 0 for q in ours)
            for w, op, r in SPOTS:
                if r == 50:
                    continue
                change = lambda q: o.adv(q, (w, op, r)) - o.adv(q, (w, op, 50))      # noqa: B023
                if grp == "wide" and len(ours) == 1:        # 칸은 그대로이고 글자는 칸의 가운데에 머문다(제 폭 안에서 치우친 만큼은 Allo의 것이다)
                    mid = lambda r: (sum(o.box(name, (w, op, r))[::2]) - sum(o.box(ours[0], (w, op, r))[::2]) + o.adv(ours[0], (w, op, r))) / 2      # noqa: B023
                    d = max(abs(change(name)), abs(mid(r) - mid(50)) - 6)
                else:
                    d = min(abs(change(name) - v) for v in ({sum(map(change, ours))} | (set() if row and self.k.parts(g, self.src(grp, w))[1][1][5] == 0 else {change(ours[0])})))
                    if d > len(ours) + 0.5 and not turn:      # 두 쪽의 여백이 저마다 그대로이거나 바탕의 여백이 변하는 만큼 변한다
                        side = lambda q, r: (o.box(q, (w, op, r))[0], o.adv(q, (w, op, r)) - o.box(q, (w, op, r))[2])      # noqa: B023
                        d = min(d, max(min(abs(a - b), abs(a - b - x + y)) for a, b, x, y in zip(side(name, r), side(name, 50), side(ours[0], r), side(ours[0], 50))))
                if d > len(ours) + 0.5:
                    off.setdefault(name, []).append(((w, op, r), round(d)))
        # 대각선 끝(v · A · k)은 둥글어지면 안으로 들어간다. Allo는 그만큼 폭을 줄여 여백을 지킨다 → 더한 글자의 여백도 Allo의 기본 글자보다 많이 벌어지면 안 된다
        # 글자 위에 떠 있는 표식(ѯ의 ˇ)은 글자의 여백이 아니라 뺀다
        def body(g, s):
            cs = sorted(o.lines(g, s), key=lambda c: min(p[1] for p in c) - max(p[1] for p in c))      # 키가 큰 획부터 높이가 겹치는 것을 모은다
            low, high = (f(p[1] for p in cs[0]) for f in (min, max))
            for _ in cs:
                mine = [c for c in cs if min(p[1] for p in c) <= high and max(p[1] for p in c) >= low]
                low, high = (f(p[1] for c in mine for p in c) for f in (min, max))
            xs = [p[0] for c in mine for p in c]
            return min(xs), o.adv(g, s) - max(xs)

        grow = lambda g, w, r: [a - b for a, b in zip(body(g, (w, 14, r)), body(g, (w, 14, 0)))]
        most = {(w, r): max(max(grow(o.cm[c], w, r)) for c in range(0x41, 0x7B) if chr(c).isalpha()) for w in WEIGHTS for r in (50, 100)}
        loose, seen = {}, 0
        for name, cps in self.new.items():
            use = cps or self.plan.stands.get(name) or ()
            if name in self.comps or self.group[name][1] != "latin" or not use or not {U.category(chr(c)) for c in use} <= {"Lu", "Ll", "Lt", "Lo"} or not o.box(name, (400, 14, 0)):
                continue
            seen += 1
            for (w, r), v in most.items():
                d = max(grow(name, w, r))
                if d > v + 12:
                    loose.setdefault(name, []).append(((w, r), round(d), round(v)))
        return f"폭이 둥근 정도를 따르는 바탕 글리프 {len(bent)}개, 그것을 쓰는 더한 글리프 {n}개. 둥글어질 때의 여백을 본 글자 {seen}자(Allo의 기본 글자가 가장 많이 벌어지는 만큼 " + " ".join(f"{w}/{r}:{v:.0f}" for (w, r), v in most.items()) + ")", \
            {"폭이 따르지 않는 것": off, "둥글어지면 여백이 Allo의 글자보다 많이 벌어지는 것": loose}

    def lent_from(self, name):
        """Allo의 그림 하나를 90도 돌려 쓴 것(˂ ← ˄)이면 그 그림, 아니면 None. 높이와 폭이 서로 바뀌므로 자리와 여백은 원본이 아니라 본디 그림에서 온다."""
        v = self.comps.get(name)
        return v[3][0] if v and v[4] and len(v[3]) == 1 and not v[4][1][0] and v[3][0] in self.allo else None

    # ── 옆 여백 ──
    def sides(self):
        o, k, S = self.o, self.k, self.size["latin"][0]
        kind = lambda cps: {U.category(chr(c)) for c in cps}
        side = lambda face, g, s: (face.box(g, s)[0], face.adv(g, s) - face.box(g, s)[2])
        wild = lambda a, b, c: c - a > 36 or b - max(a, c) > 36 or c < min(b, 0) - 36 or b <= 0 and max(a, c) < b - 20      # 굵기에 따라 어긋난 여백
        grow, gone, base_, out, far, n, vague = {}, {}, {}, {}, {}, [0, 0], set()
        letters = {g for c, g in o.cm.items() if U.category(chr(c))[0] == "L"}
        dressed = {name for name, cps in self.new.items() for use in [cps or self.plan.stands.get(name) or ()] if use and len(U.normalize("NFD", chr(min(use)))) > 1}      # 기호를 얹은 글자: 그리스 문자의 강세는 표식 무리에 들지 않지만, 바탕이 아닌 부품은 모두 기호다
        lent = [[side(o, g, (w, 14, 0)) for w in WEIGHTS] for g in sorted(self.allo - letters) if g in o.names and o.adv(g, (400, 14, 0)) > 40 and o.box(g, (400, 14, 0))]
        marks = {g for g, v in o.font["GDEF"].table.GlyphClassDef.classDefs.items() if v == 3}

        def shrinks(sp):
            """Allo의 ` ´가 둥글어지며 옆으로 물러나는 만큼(비스듬히 잘린 뾰족한 귀퉁이가 깎인다: 굵기 900에서 둥근 정도 100이면 100단위)."""
            return max(abs(a - b) for c in (0x60, 0xB4) for a, b in zip(side(o, o.cm[c], sp), side(o, o.cm[c], (*sp[:2], 0))))

        def owns(v):
            """Allo의 어느 부호 · 도형과 여백이 같은가(△ = ▲ · ‟은 ”를 뒤집은 것)."""
            return any(max(abs(a - b) for p, q in zip(v, r) for a, b in zip(p, q[::way])) <= 3 for r in lent for way in (1, -1))

        def ink(name, s):
            """(표식을 뺀 부품들의 (왼쪽, 오른쪽) 끝 …, 그 가운데 바탕에서 옆으로 나온 쪽 [왼쪽, 오른쪽]). 표식(점 · 악센트)은 글자 위아래에 얹은 것만이다: 바탕의 옆에 있는 표식(Ά)은 부품으로 센다."""
            ps, comp = o.parts(name, s), self.comps.get(name)
            if not ps or comp and comp[4]:
                b = o.box(name, s)
                return [(b[0], b[2])], [[True, True]] * 2
            rows = comp and self.groups(name, s) or [[p] for p in ps]      # 바탕이 여러 조각이면(Ǿ의 Ø) 모두 바탕이다
            bs = [(laid(o.box(q, s), t), q in marks, not i) for i, bits in enumerate(rows) for q, t in bits if o.box(q, s)]
            low, high = bs[0][0][1], bs[0][0][3]
            some = [(b, own, sign) for i, (b, sign, own) in enumerate(bs) if not i or not sign and b[1] < high - 20 or min(b[3], high) - max(b[1], low) > min(60, (b[3] - b[1]) / 2)]      # 가는 가로줄은 높이가 60단위도 안 된다. 그리스 문자의 ` ´는 표식 무리에 들지 않는다
            left, right = min(b[0] for b, own, _ in some if own), max(b[2] for b, own, _ in some if own)
            beyond = (lambda b: b[0] < left - 4, lambda b: b[2] > right + 4)      # 4단위까지는 나온 것으로 보지 않는다
            return [(b[0], b[2]) for b, *_ in some], [[any(f(b) for b, own, sign in some if not own and (sign or name in dressed) == kind_) for kind_ in (False, True)] for f in beyond]

        def solid(name, s):
            bs = ink(name, s)[0]
            return min(b[0] for b in bs), o.adv(name, s) - max(b[1] for b in bs)

        for name, cps in self.new.items():
            g, grp = self.group[name]
            use = cps or self.plan.stands.get(name) or ()
            if grp != "latin" or not use or any(c[0] in "MZC" for c in kind(use)) or not o.box(name, (400, 14, 0)) or not o.adv(name, (400, 14, 0)) or o.adv(name, (900, 14, 0)) < 40:
                continue
            letter, comp = {c[0] for c in kind(use)} <= {"L", "N"}, self.comps.get(name)
            mine, theirs = ({w: at(w) for w in WEIGHTS} for at in (lambda w: solid(name, (w, 14, 0)) if letter else side(o, name, (w, 14, 0)), lambda w: tuple(v * S for v in side(k, g, self.src(grp, w)))))
            if letter and "Lm" not in kind(use):
                for w in WEIGHTS:
                    # 바탕 글자의 여백이 준 만큼은 함께 준다(Ǐ의 ˇ는 I와 함께 옆 글자에 다가간다: Allo의 Î와 같다)
                    less = [min(0.0, b - a) for a, b in zip(side(o, comp[3][0], (w, 14, 0)), side(o, comp[3][0], (w, 32, 0)))] if comp and comp[3][0] in o.names else [0.0, 0.0]
                    d = [b - min(a, 0) - v for a, b, v in zip(mine[w], solid(name, (w, 32, 0)), less)]
                    if min(d) < -40 and name not in self.plan.frac:      # 분수를 본뜬 것(⅟)의 빗금은 Allo의 분수처럼 다음 숫자의 위로 나간다: 자리와 폭은 _about_slash가 그 분수와 견준다
                        far.setdefault(name, []).append((w, [round(v) for v in mine[w]], [round(v) for v in d]))
                for i in (0, 1):
                    a, b, c = (mine[w][i] for w in WEIGHTS)
                    like = comp and comp[3][0] in self.allo and all(abs(mine[w][i] - solid(comp[3][0], (w, 14, 0))[i]) <= 3 for w in WEIGHTS)
                    most = 25 if wild(*(theirs[w][i] for w in WEIGHTS)) else 60      # 원본의 여백이 어긋난 글자(Җ의 꼬리: 굵기 400에서 −13, 900에서 −125)는 바로잡은 것이라 굵기에 따라 고르게 변해야 한다
                    if c < min(b, 0) - most and not like and not (comp and len(comp[3]) == 1 and comp[3][0] in self.allo):      # Allo의 글자와 같은 그림(ϳ = j)과 같은 여백(ǰ)은 Allo의 것이다
                        out.setdefault(name, []).append(("왼오"[i], [round(v) for v in (a, b, c)], [round(theirs[w][i]) for w in WEIGHTS]))
            parts = {w: k.parts(g, self.src(grp, w)) for w in WEIGHTS} if comp and not comp[4] and name not in self.plan.frac else {}
            c0 = self.plan.means(parts[400][0][0]) if parts else 0x20
            if parts and letter and U.category(chr(c0)) in ("Lu", "Ll", "Lt", "Lo") and comp[3][0] in self.allo and all(t[:4] == ONE for p in parts.values() for _, t in p) and all(abs(p[0][1][5]) <= 0.5 for p in parts.values()) and not (
                    len(parts[400]) > 1 and all(self.plan.rev.get(p) and U.category(chr(self.plan.rev[p]))[0] in "LN" for p, _ in parts[400])):
                n[1] += 1
                b0 = comp[3][0]
                outs = {sp: ink(name, sp)[1] for sp in SPOTS}
                # 글자의 부품은 한 자리에서라도 나오면 모든 자리에서 나온 쪽이다(갈고리의 끝이 둥글어지면 드러나는 ʄ의 가로줄). 기호(Ά의 강세)는 그 굵기 · 시각 크기에서 나올 때만이다: 굵은 글자에서만 나온다고 다른 굵기의 여백이 A와 달라지지는 않는다
                sticks = {sp: [any(v[i][0] for v in outs.values()) or any(outs[t][i][1] for t in SPOTS if t[:2] == sp[:2]) for i in (0, 1)] for sp in SPOTS}
                for sp in SPOTS:
                    at, w = self.groups(name, sp), sp[0]
                    x, over = (self.seat(b0, at[0][0], sp)[0], sticks[sp]) if at else (0.0, [True, True])      # 부품을 펼쳐 이은 글자(ң)는 결과만 본다
                    vague |= set() if at else {name}
                    d, m, own = (x, o.adv(name, sp) - x - o.adv(b0, sp)), solid(name, sp), solid(b0, sp)
                    soft = [max(0.0, min(a - b, shrinks(sp))) for a, b in zip(m, solid(name, (*sp[:2], 0)))]      # Ὴ의 `
                    for i in (0, 1):
                        if not over[i]:
                            if abs(d[i]) > 2.5:            # 바탕에서 나온 것이 없는 쪽: 여백은 바탕 글자의 것이다
                                base_.setdefault(name, []).append((sp, "왼오"[i], round(d[i])))
                        elif not min(theirs[400][i], own[i], 0) * 1.3 - 60 <= m[i] <= max(theirs[400][i], theirs[w][i], own[i], NARROWEST[sp[:2]] - side(o, o.cm[ord("o")], sp)[i]) + 60 + soft[i]:      # o와 떨어지도록 넓힌 여백(ɨ · ғ)까지는 옳다
                            base_.setdefault(name, []).append((sp, "왼오"[i], round(m[i]), [round(theirs[v][i]) for v in WEIGHTS], round(own[i])))
                continue
            n[0] += 1
            if owns([side(o, name, (w, 14, 0)) for w in WEIGHTS]):
                continue
            if self.lent_from(name):
                d = [sum(side(o, name, (w, 14, 50))) - sum(side(o, self.lent_from(name), (w, 14, 50))) for w in WEIGHTS]
                if max(map(abs, d)) > 3:
                    base_.setdefault(name, []).append(("두 쪽 여백의 합", [round(v) for v in d]))
                continue
            for i in (0, 1):
                a, b = ([v[w][i] for w in WEIGHTS] for v in (mine, theirs))
                if a[2] - a[0] > 50 and a[2] > 30:      # 폭 밖으로 내민 쪽(ƴ · ∫ · ϓ의 악센트)은 굵어질수록 덜 내민다. 옆 글자에 닿는지는 verify_layout의 apart가 본다
                    grow.setdefault(name, []).append(("왼오"[i], [round(v) for v in a], [round(v) for v in b]))
                if not comp and not any(wild(*(theirs[w][j] for w in WEIGHTS)) for j in (0, 1)) and abs((a[2] - a[0]) - (b[2] - b[0])) > 50:
                    gone.setdefault(name, []).append(("왼오"[i], [round(v) for v in a], [round(v) for v in b]))
        return f"낱그림과 기호 {n[0]}개 · 바탕 글자에 얹은 글자 {n[1]}자(제 윤곽으로 풀려 여백의 범위만 본 것 {len(vague)}자)", {"굵어질수록 옆 여백이 넓어지는 것": grow, "굵은 글자에서만 폭 밖으로 나온 것": out, "원본과 여백이 달라지는 꼴이 다른 것": gone, \
            "여백이 바탕 글자와 다른 것": base_, "큰 시각 크기에서 옆 글자의 자리로 넘어가는 것": far}

    # ── 배치 ──
    def places(self):
        """코드가 있는 글자의 조각들이 원본과 같은 배치인가. 다른 검사는 어떤 배치여야 하는지를 빌드와 같은 규칙으로 정하므로, 그 규칙이 엉뚱한 글자에 걸린 것(옆으로 늘어놓은 두 점 ◌̤를 위로 쌓은 두 기호로 본 것)을 놓친다 →
        원본의 그림하고만 견준다: 결합 기호가 아닌데 폭이 없어지거나 생긴 것, 글자 전체의 세로 가운데가 원본에서 AWAY 넘게 떨어진 것(위첨자 · 아래첨자는 Allo의 높이를 따르므로 뺀다),
        원본에서 옆으로나 위아래로 떨어진 두 조각이 겹치거나 차례가 바뀐 것(거꾸로도)."""
        o, k, zero, far, mixed, n, blind = self.o, self.k, {}, {}, {}, [0, 0], []
        for name, cps in self.new.items():
            if not cps or name not in o.names:
                continue
            g, grp = self.group[name]
            S, script = self.size[grp][0], any(map(is_script, cps))
            n[0] += 1
            for w in WEIGHTS:
                s, q = (w, 14, 0), self.src(grp, w)
                if (o.adv(name, s) == 0) != (k.adv(g, q) == 0) and not all(U.category(chr(c)) in MARKS for c in cps):
                    zero.setdefault(name, []).append((w, round(o.adv(name, s)), round(k.adv(g, q))))
                a, b = o.box(name, s), k.box(g, q)
                if a and b and not script:
                    want = sum(o.box(self.lent_from(name), s)[1::2]) / 2 if self.lent_from(name) else (b[1] + b[3]) / 2 * S + self.lift[grp]
                    if abs((a[1] + a[3]) / 2 - want) > AWAY:
                        far.setdefault(name, []).append((w, round((a[1] + a[3]) / 2), round(want)))
            v = self.comps.get(name)
            if not v or len(v[3]) < 2 or v[4] or name in self.plan.frac:
                continue
            n[1] += 1
            for w in WEIGHTS:
                s, q = (w, 14, 0), self.src(grp, w)
                rows = self.groups(name, s)
                old = [laid(k.box(p, q), t) if k.box(p, q) else None for p, t in k.parts(g, q)]
                if not rows or len(rows) != len(old):
                    blind.append(name)
                    break
                new = [[laid(o.box(p, s), t) for p, t in row if o.box(p, s)] for row in rows]
                new = [(min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)) if bs else None for bs in new]
                for i, j in ((i, j) for j in range(1, len(old)) for i in range(j) if old[i] and old[j] and new[i] and new[j]):
                    for z in (0, 1):
                        gap = lambda a, b, f=1: max(((b[z] - a[z + 2]) * f, 1), ((a[z] - b[z + 2]) * f, -1))      # noqa: B023 (떨어진 거리, 차례). 겹쳤으면 음수다
                        (d, a), (e, b) = gap(new[i], new[j]), gap(old[i], old[j], S)
                        if max(d, e) >= OVER and (min(d, e) <= -OVER or a != b):
                            mixed.setdefault(name, []).append((w, v[3][j], "가로세로"[2 * z:2 * z + 2], round(d), round(e)))
        about, slashed = self._about_slash()
        return f"빗금을 부품으로 쓴 것 {about}자 · 코드가 있는 새 글자 {n[0]:,}자 · 부품이 둘 넘는 것 {n[1]}자(제 윤곽으로 풀려 배치를 보지 못한 것 {len(blind)}자 {' '.join(map(self.show, blind))})", {"폭이 없어지거나 생긴 것": zero, "높이가 원본과 다른 것": far, "조각의 배치가 원본과 다른 것": mixed, "빗금 둘레의 자리가 분수와 다른 것": slashed}

    def _about_slash(self):
        """분수의 빗금을 부품으로 쓴 새 글자(⅟ ℀ ℁ ℅ ℆)의 자리. 빌드의 규칙이 아니라 두 글꼴의 분수(½ ⅜ …)를 자로 쓴다: 빗금의 높이와 숫자의 자리는 Allo의 분수에서와 같고, 작은 글자의 바깥 끝은 원본에서 분수의 끝과 떨어진 만큼
        떨어져 있고, 빗금 양쪽의 틈(같은 높이에서 잰 것)의 차는 원본과 SLACK 안쪽으로 같다(틈 자체는 Allo의 작은 글자가 원본보다 작아서 다르다). 반환: (글자 수, {글자: [(자리, 부품, 무엇, 우리 값, 맞는 값)]})."""
        o, k, line, bad, many = self.o, self.k, self.o.cm[0x2044], {}, 0
        fracs = [c for c in o.cm if c in k.cm and o.cm[c] in self.allo and U.decomposition(chr(c)).startswith("<fraction>")]

        def gap(a, c):
            """a의 오른쪽 끝에서 c의 왼쪽 끝까지, 같은 높이에서 가장 가까운 틈."""
            lo, hi = (f(g(q[1] for p in ps for q in p) for ps in (a, c)) for f, g in ((max, min), (min, max)))
            rows = [(scan(a, y), scan(c, y)) for y in (lo + (hi - lo) * i / 32 for i in range(1, 32))]
            return min((min(v[0] for v in t) - max(v[1] for v in s) for s, t in rows if s and t), default=0)

        put = lambda face, g, t, s: [[(x + t[4], y + t[5]) for x, y in p] for p in face.lines(g, s)]
        for name, (g, cps, grp, ours, turn) in self.comps.items():
            if turn or not cps or line not in ours or len(ours) < 2:
                continue
            many += 1
            S, across = self.size[grp][0], lambda face, z: lambda v: sum(laid(face.box(v[0], z), v[1])[::2])      # 부품은 왼쪽부터 센다: 적힌 차례는 글꼴마다 다를 수 있다
            for s in SPOTS:
                ps, q, say = o.parts(name, s), self.src(grp, s[0]), bad.setdefault(name, []).append
                ps, old = sorted(ps, key=across(o, s)), sorted(k.parts(g, q), key=across(k, q))
                if len(ps) != len(ours) or name not in self.plan.frac and len(ps) != len(old) or line not in [p for p, _ in ps]:      # Allo의 분수를 본뜬 것(⅚)은 원본을 보지 않는다: 원본은 통째로 그렸다
                    say((s, "부품이 달라 재지 못했다", [p for p, _ in ps]))
                    break
                j = [p for p, _ in ps].index(line)
                bar = ps[j][1]
                known = {(p, x < t0[0][0]): (round(x - t0[0][0]), round(y - t0[0][1])) for c in fracs for v in [o.parts(o.cm[c], s)] for t0 in [[t[4:] for p, t in v if p == line]] if t0 for p, (*_, x, y) in v if p != line}
                if abs(bar[5]) > 0.5:
                    say((s, line, "높이", round(bar[5]), 0))
                if name in self.plan.frac:      # Allo의 분수를 본뜬 것(⅚ ← ⅝, ⅟ ← ½)은 자리가 그 분수와 같고, 폭은 끝 부품의 폭이 다른 만큼만 다르다. 빗금에서 잰 거리만 보면 셋이 함께 밀린 것을 놓친다
                    twin = self.plan.frac[name]
                    model = sorted(o.parts(twin, s), key=across(o, s))
                    for (p, t), (_, v) in zip(ps, model):
                        if max(abs(a - b) for a, b in zip(t[4:], v[4:])) > 1.5:
                            say((s, p, "본뜬 분수와 다른 자리", tuple(map(round, t[4:])), tuple(map(round, v[4:]))))
                    want = (o.adv(twin, s) - o.adv(model[-1][0], s) if len(ps) == len(model) else model[len(ps) - 1][1][4]) + o.adv(ps[-1][0], s)
                    if abs(o.adv(name, s) - want) > 1.5:
                        say((s, name, "폭", round(o.adv(name, s)), round(want)))
                    continue
                kbar, gaps = old[j], {}
                for i, (p, t) in enumerate(ps):
                    left = t[4] < bar[4]
                    if i == j:
                        continue
                    want = known.get((p, left))
                    if want:
                        if max(abs(a - b) for a, b in zip((t[4] - bar[4], t[5] - bar[5]), want)) > 1.5:
                            say((s, p, "숫자의 자리", (round(t[4] - bar[4]), round(t[5] - bar[5])), want))
                    else:
                        a, u = old[i]
                        side, f = (3, max) if sum(laid(k.box(a, q), u)[1::2]) > sum(laid(k.box(kbar[0], q), kbar[1])[1::2]) else (1, min)
                        d, e = laid(o.box(p, s), t)[side] - f(o.box(o.cm[c], s)[side] for c in fracs), (laid(k.box(a, q), u)[side] - f(k.box(k.cm[c], q)[side] for c in fracs)) * S
                        if abs(d - e) > LEVEL:
                            say((s, p, "바깥 끝", round(d), round(e)))
                        pair = [(put(o, p, t, s), put(o, line, bar, s)), (put(k, a, u, q), put(k, *kbar, q))]
                        gaps[left] = [gap(*(v if left else v[::-1])) * z for v, z in zip(pair, (1, S))]
                ends_ = [(what, face_(name), face_(p)) for what, p, face_ in (("왼쪽 여백", ps[0][0], lambda g: o.box(g, s)[0]), ("오른쪽 여백", ps[-1][0], lambda g: o.adv(g, s) - o.box(g, s)[2]))]      # noqa: B023 셋이 함께 밀리거나 폭이 달라진 것은 빗금에서 재서는 모른다
                for what, v, own in ends_:
                    if abs(v - own) > 1.5:
                        say((s, name, what, round(v), round(own)))
                if len(gaps) == 2:
                    d, e = (b - a for a, b in zip(gaps[True], gaps[False]))
                    if abs(d - e) > SLACK:
                        say((s, "빗금 양쪽의 틈의 차", round(d), round(e)))
        return many, {n: v for n, v in bad.items() if v}

    # ── 아래에 앉는 기호 ──
    def marks(self):
        o, at, out, n = self.o, {}, {}, 0

        def middle(name, s, f=o):
            """글꼴 f(적지 않으면 우리 것)의 글자에서 바탕의 밑줄 아래에 놓인 부품들의 가운데를 바탕의 원점에서 잰 것."""
            (b, t0), *ps = f.parts(name, s) or [(None, None)]
            low = [tuple(v + t[4 + i % 2] for i, v in enumerate(f.box(q, s))) for q, t in ps if f.box(q, s)]
            low = [q for q in low if q[3] < max(f.box(b, s)[1], -60) + 60]      # 바탕의 다리가 밑줄 아래로 내려가도(η) 기호는 밑줄에서 잰다
            if not low:
                return b, None
            x0, deep = t0[4], f.parts(b, s)          # 원본은 부품이 겹겹이다(ᾪ = Ὢ + ι): 맨 안쪽의 바탕에서 잰다
            while deep:
                x0, deep = x0 + deep[0][1][4], f.parts(deep[0][0], s)
            return b, (min(q[0] for q in low) + max(q[2] for q in low)) / 2 - x0

        for c, name in sorted(o.cm.items()):
            d = U.normalize("NFD", chr(c))
            if len(d) == 2 and d[1] == "\u0323":
                at[d[0]] = name
        for name, cps in self.new.items():
            d = U.normalize("NFD", chr(min(cps))) if cps else ""
            if len(d) != 2 or U.combining(d[1]) != 220 or d[1] == "\u0323" or d[0] not in at:
                continue
            n += 1
            for s in SPOTS:
                (b, x), (a, y) = middle(name, s), middle(at[d[0]], s)
                if x is None or y is None or a != b or abs(x - y) > LEVEL:
                    out.setdefault(name, []).append((s, None if x is None or y is None else round(x - y)))
        # Allo가 같은 바탕에 같은 기호를 같은 높이에 얹은 글자가 있으면(ɉ의 점은 j의 점) 바탕에서 잰 가로 자리가 그것과 같아야 한다. 바탕에 획을 더해 옮겨진 것까지 여기서 드러난다
        glyf, sign, theirs, off, many = o.font["glyf"], lambda g: g in self.allo and o.font["GDEF"].table.GlyphClassDef.classDefs.get(g) == 3, {}, {}, 0
        for g in sorted(self.allo):
            if glyf[g].isComposite() and len(glyf[g].components) == 2 and sign(glyf[g].components[1].glyphName) and not sign(glyf[g].components[0].glyphName):
                theirs.setdefault(tuple(c.glyphName for c in glyf[g].components), []).append(g)

        def seat(m, b):
            """기호 m을 따로 쳤을 때 바탕 b에서 앉는 가로 자리(기본 자리). 붙임점이 없으면 None."""
            for lk in o.font["GPOS"].table.LookupList.Lookup:
                for st in (getattr(v, "ExtSubTable", v) for v in lk.SubTable):
                    if type(st).__name__ == "MarkBasePos" and m in st.MarkCoverage.glyphs and b in st.BaseCoverage.glyphs:
                        a = st.BaseArray.BaseRecord[st.BaseCoverage.glyphs.index(b)].BaseAnchor[st.MarkArray.MarkRecord[st.MarkCoverage.glyphs.index(m)].Class]
                        if a is not None:
                            return a.XCoordinate
            return None

        code, borrowed = {}, []                      # Allo는 Ќ를 K의 그림으로 짜면서 자리는 К의 붙임점으로 정했다: 그런 글자는 K에 얹은 새 글자(Ḱ)의 본이 아니다
        for c, g in o.cm.items():
            if not self.X.private(c):
                code.setdefault(g, c)
        for (b, m), gs in theirs.items():
            for g in [g for g in gs if g in code]:
                own = o.cm.get(ord(U.normalize("NFD", chr(code[g]))[0]))
                x, y = (seat(m, q) for q in (b, own)) if own != b else (None, None)
                if x is not None and y is not None and abs(x - y) > LEVEL:
                    gs.remove(g)
                    borrowed.append(g)
        for name in sorted(self.new):
            ps = [c.glyphName for c in glyf[name].components] if glyf[name].isComposite() else []
            for j in range(1, len(ps)):
                if ps.count(ps[j]) > 1:                # 같은 기호가 둘이면(ṳ) 짝지을 수 없다
                    continue

                def gap(a, s):
                    """(가로, 세로) Allo의 글자 a와 견주어 기호가 바탕에서 옮겨진 만큼의 차이."""
                    (_, u), (_, v) = o.parts(a, s)
                    p = o.parts(name, s)
                    return [(p[j][1][i] - p[0][1][i]) - (v[i] - u[i]) for i in (4, 5)]      # noqa: B023 이 자리에서만 부른다

                twin = next((g for g in theirs.get((ps[0], ps[j]), ()) if abs(gap(g, (400, 14, 0))[1]) <= 60), None)      # 같은 쪽에 얹은 것(ḣ의 점은 ḥ의 점과 다르다)
                if not twin:
                    continue
                many += 1
                for s in SPOTS:
                    d = gap(twin, s)[0]
                    if abs(d) > LEVEL:
                        off.setdefault(name, []).append((s, round(d)))
        foot, astray = defaultdict(list), {}         # 같은 바탕(Α)에 받친 이오타는 위에 무엇을 얹었든 같은 자리다(ᾌ = ᾈ). 원본이 가는 굵기에서 몇 단위씩 다르게 둔 것(ᾨ · ᾮ)은 그만큼까지 옳다
        for name, cps in self.new.items():
            d = U.normalize("NFD", chr(min(cps))) if cps else ""
            if len(d) > 1 and d[-1] == "\u0345" and name in self.comps:
                foot[d[0]].append(name)
        for s, names in ((s, v) for v in foot.values() for s in SPOTS):
            here = {name: (*middle(name, s), middle(g, self.src(grp, s[0]), self.k)[1]) for name in names for g, _, grp, *_ in [self.comps[name]]}
            for base in {b for b, *_ in here.values()}:
                rows = [(name, x, y * self.size["latin"][0]) for name, (b, x, y) in here.items() if b == base and x is not None and y is not None]
                for name, (b, x, y) in here.items():
                    if b == base and (x is None or y is None):
                        astray.setdefault(name, []).append((s, "재지 못했다"))
                usual, drawn_ = (statistics.median(r[i] for r in rows) if rows else 0 for i in (1, 2))
                for name, x, y in rows:
                    if not min(0, y - drawn_) - 3 <= x - usual <= max(0, y - drawn_) + 3:      # 고르게 놓은 자리와 원본의 자리 사이면 옳다
                        astray.setdefault(name, []).append((s, round(x - usual), round(y - drawn_)))
        return f"아래에 떨어져 앉는 기호를 얹은 글자 {n}자 · 이오타를 받친 글자 {sum(map(len, foot.values()))}자 · Allo의 글자와 바탕 · 기호 · 높이가 같은 것 {many}가지(다른 글자의 붙임점을 쓴 Allo의 글자라 본으로 삼지 않은 것: {' '.join(borrowed) or '없음'})", {"같은 바탕의 다른 글자와 이오타의 가로 자리가 다른 것": astray, "가운데가 아래 점과 다른 것": out, "기호의 가로 자리가 Allo의 같은 글자와 다른 것": off}

    # ── 전각 칸 ──
    def bars(self):
        o, k, S, off, high, n, blind = self.o, self.k, self.size["latin"][0], {}, {}, 0, []
        marks = {g for g, v in o.font["GDEF"].table.GlyphClassDef.classDefs.items() if v == 3} | {g for c, g in o.cm.items() if U.category(chr(c))[0] == "L"}      # 표식과, 나란히 놓는 글자(ʩ의 ŋ)

        def trunk(face, g, s):
            """높이가 이어지는 윤곽끼리 모은 것 가운데 가장 키가 큰 것의 (아래 끝, 위 끝)."""
            rows = []
            for a, b in sorted((min(p[1] for p in c), max(p[1] for p in c)) for c in face.lines(g, s)):
                if rows and a <= rows[-1][1]:
                    rows[-1][1] = max(rows[-1][1], b)
                else:
                    rows.append([a, b])
            return max(rows, key=lambda v: v[1] - v[0], default=None)

        def level(face, g, i, s):
            """글리프 g의 i번째 부품의 세로 가운데."""
            p, t = face.parts(g, s)[i]
            return sum(face.box(p, s)[1::2]) / 2 + t[5]

        def mine(name, i, s, want):
            """만든 글자에서 계획의 i번째 부품의 세로 가운데. 제 윤곽으로 푼 글자(Ӻ)는 가로가 세로의 두 배를 넘는 윤곽 가운데 원본에서 잰 높이(want)에 가장 가까운 것."""
            row = self.groups(name, s)
            if row:
                return sum(laid(o.box(row[i][0][0], s), row[i][0][1])[1::2]) / 2
            return min((sum(b[1::2]) / 2 for b in (bbox([c]) for c in o.lines(name, s)) if b[2] - b[0] > 2 * (b[3] - b[1])), key=lambda v: abs(v - want), default=None)

        model = {}                                         # {(부품, 바탕의 위 끝): Allo의 글리프}: 소문자 높이보다 위에 걸친 것
        for g in sorted(self.allo & o.names):
            q = o.font["glyf"][g]
            if q.isComposite() and len(q.components) == 2 and q.components[1].glyphName not in marks:
                b, p = q.components[0].glyphName, q.components[1].glyphName
                a, c = o.box(b, (400, 14, 0)), o.box(p, (400, 14, 0))
                if a and c and o.box(o.cm[ord("x")], (400, 14, 0))[3] < c[1] + q.components[1].y and c[3] + q.components[1].y < a[3] and c[0] + q.components[1].x < a[2]:
                    model.setdefault((p, round(a[3])), g)
        for name, (g, cps, grp, ours, turn) in self.comps.items():
            if grp != "latin" or turn or len(ours) < 2 or name in self.plan.frac or not any(U.category(chr(c)) in ("Ll", "Lo", "Lu", "Lt") for c in cps or self.plan.stands.get(name, ())):
                continue
            for i, p in enumerate(ours[1:], 1):
                src = self.src(grp, 400)
                if p in marks or p not in o.names or o.font["glyf"][p].isComposite() or k.parts(g, src)[0][1][:4] != ONE or not k.lines(k.parts(g, src)[0][0], src):
                    continue
                a, b = trunk(k, k.parts(g, src)[0][0], src), k.box(k.parts(g, src)[i][0], src)
                y, x = level(k, g, i, src), k.parts(g, src)[i][1][4]
                base = k.box(k.parts(g, src)[0][0], src)
                if not a[0] + (a[1] - a[0]) / 10 < y < a[1] - (a[1] - a[0]) / 10 or not (b[0] + x < base[2] and base[0] < b[2] + x):
                    continue
                if b[2] - b[0] <= 2 * (b[3] - b[1]) and not o.parts(name, SPOTS[0]) or mine(name, i, SPOTS[0], y * S) is None:      # 풀린 글자의 빗금은 윤곽으로 가려낼 수 없다
                    blind.append(name)
                    continue
                n += 1
                like = model.get((p, round(o.box(ours[0], (400, 14, 0))[3])))
                if like and abs(level(o, like, 1, (400, 14, 0)) - y * S) > 40:
                    like = None
                for w in WEIGHTS:
                    s0, rows = self.src(grp, w), [(w, op, 0) for op in (14, 32)]
                    if like:
                        d = [mine(name, i, s, y * S) - level(o, like, 1, s) for s in rows]
                        if max(map(abs, d)) > 2:
                            high.setdefault(name, []).append((w, like, [round(v) for v in d]))
                        continue
                    a, y, d = trunk(k, k.parts(g, s0)[0][0], s0), level(k, g, i, s0), []
                    part = (y - a[0]) / (a[1] - a[0])
                    for s in rows:
                        t, at = trunk(o, ours[0], s), mine(name, i, s, y * S)
                        d.append(min((at - t[0] - part * (t[1] - t[0]), at - t[part > 0.5] - (y - a[part > 0.5]) * S, *([at - y * S] if a[0] < -40 and y > 0 else [])), key=abs))      # 비율로 잰 자리나, 가까운 끝에서 잰 자리, 다리가 있는 글자(ұ)는 밑줄에서 잰 자리도
                    if max(map(abs, d)) > LEVEL:
                        off.setdefault(name, []).append((w, [round(v) for v in d]))
        return f"글자를 가로지르는 부품 {n}개(제 윤곽으로 풀려 보지 못한 것 {len(blind)}개 {' '.join(map(self.show, blind))})", {"몸통에서 잰 높이가 원본과 다른 것": off, "Allo의 같은 가로줄과 높이가 다른 것": high}

    def cells(self):
        n, out = 0, {}
        for name, cps in self.new.items():
            if not any(U.east_asian_width(chr(c)) in "WFH" for c in cps):
                continue
            n += 1
            g, grp = self.group[name]
            for s in SPOTS:
                b, a = self.o.box(name, s), self.o.adv(name, s)
                if not b or not a:
                    continue
                q = self.src(grp, s[0])
                c, d = self.k.box(g, q), self.k.adv(g, q)
                more, was = max(-b[0], b[2] - a), max(-c[0], c[2] - d) * self.size[grp][0]
                if more > max(0, was) + OVER:
                    out.setdefault(name, []).append((s, round(more), round(was)))
        return f"전각 · 반각 칸의 글자 {n}자", {"원본보다 칸을 더 넘는 것": out}

    # ── 이어진 것과 떨어진 것 ──
    def whole(self):
        o, k, split, near, tied, loose = self.o, self.k, {}, {}, 0, 0
        looked = set()
        for name, (g, cps, grp, ours, turn) in self.comps.items():
            if grp != "latin" or len(ours) < 2 or turn or name in self.plan.frac:
                continue
            S, joined, free = self.size[grp][0], False, []
            most = max(pieces(fatten(k.shape(g, self.src(grp, w)), NEAR / 2)) for w in WEIGHTS)      # 굵기 900에서만 맞닿는 점(⁞)은 떨어져 있는 것이 옳다
            one = [pieces(k.shape(g, q)) < sum(pieces(k.shape(p, q)) for p, _ in k.parts(g, q)) for q in (self.src(grp, w) for w in WEIGHTS)]
            for w, tied_ in zip(WEIGHTS, one):
                q = self.src(grp, w)
                ps = [(p, moved(k.shape(p, q), t)) for p, t in k.parts(g, q)]
                if tied_ or sum(one) > 1:                  # 원본이 한 굵기에서만 조금 떨어뜨린 것(ҭ의 가는 굵기)은 그 굵기에서도 이어져 있어야 한다
                    joined = True
                    most = min(most, *(pieces(k.shape(g, self.src(grp, v))) for v, t in zip(WEIGHTS, one) if t)) if sum(one) > 1 else most
                    for op, r in ((14, 0), (14, 50), (14, 100), (32, 0), (32, 100)):
                        m = pieces(o.shape(name, (w, op, r)))
                        if m > most + sum(max(0, pieces(o.shape(a, (w, op, r))) - pieces(k.shape(p, q))) for a, (p, _) in zip(ours, k.parts(g, q))):
                            split.setdefault(name, []).append(((w, op, r), most, m))
                free.append((w, [(i, j, apart(ps[i][1], ps[j][1], 200) * S) for j in range(1, len(ps)) for i in range(j)]))
            tied += joined
            loose += any(d > NEAR for _, row in free for *_, d in row)
            for w, row in free:
                for op in (14, 32):
                    s = (w, op, 50)
                    own = self.groups(name, s)
                    if not own:                         # 제 윤곽으로 푼 것은 위에서 덩어리로 본다
                        continue
                    bits = [[moved(o.shape(p, s), t) for p, t in row_] for row_ in own]
                    looked.add(name)
                    for i, j, d in row:
                        if d > NEAR and any(touching(a, c, min(d / 3, 10)) for a in bits[i] for c in bits[j]):
                            near.setdefault(name, []).append((s, ours[j], round(d)))
        return f"원본에서 부품이 이어진 글자 {tied}자 · 떨어진 부품이 있는 글자 {loose}자 · 부품끼리의 거리를 견준 글자 {len(looked)}자", {"떨어진 것": split, "붙은 것": near}

    # ── 도형 · 점 · 화살표 ──
    def shapes(self):
        o, k, off, dots, high = self.o, self.k, {}, {}, {}
        code = {c: n for n, cps in self.new.items() for c in cps}
        pairs = []
        for c, name in code.items():
            t = U.name(chr(c), "")
            if "WHITE" not in t or U.category(chr(c)) not in ("So", "Sm"):
                continue
            d = next((ord(U.lookup(q)) for q in (t.replace("WHITE", "BLACK"),) if q in _names()), None)
            if d in o.cm and d in k.cm and c in k.cm:
                pairs.append((c, d))
        # 이름으로 짝을 알 수 없는 것(❖ ▢ ⬒ ⬓)까지, 빌드가 상자를 맞춘 짝(plan.pair)과는 둥글린 뒤에도 상자가 같아야 한다
        for name, d in self.fitted:
            for w in WEIGHTS:
                for r in (0, 50, 100):
                    u, v = o.box(name, (w, 14, r)), o.box(d, (w, 14, r))
                    m = max(abs((u[i + 2] - u[i]) / (v[i + 2] - v[i]) - 1) for i in (0, 1))
                    if m > RATIO:
                        off.setdefault(name, []).append(((w, r), d, [round(t) for t in u], [round(t) for t in v]))
        size = lambda b: (b[2] - b[0], b[3] - b[1])
        for c, d in pairs:
            for w in WEIGHTS:
                a, b = (size(k.box(k.cm[q], self.src("latin", w))) for q in (c, d))
                for r in (0, 50, 100):
                    u, v = (size(o.box(o.cm[q], (w, 14, r))) for q in (c, d))
                    m = max(abs(u[i] / v[i] - a[i] / b[i]) for i in (0, 1))
                    if m > RATIO and max(a[i] / b[i] for i in (0, 1)) < 1.05:
                        off.setdefault(code[c], []).append(((w, r), chr(d), [round(u[i] / v[i], 3) for i in (0, 1)], [round(a[i] / b[i], 3) for i in (0, 1)]))
        full = {w: max(size(k.box(k.cm[ord(".")], self.src("latin", w)))) for w in WEIGHTS}
        for name in self.new:
            for w in WEIGHTS:
                for c in o.contours(name, (w, 14, 0)):
                    if all(on for *_, on in c):
                        continue
                    from rounding import _flatten
                    P = [q[:2] for q in _flatten(c)]
                    area, (x0, y0, x1, y1) = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])) / 2, bbox([P])
                    u, v = max(1, x1 - x0), max(1, y1 - y0)
                    if area < 0 and max(u, v) <= 1.3 * full[w] and max(u / v, v / u) < 1.1 and abs(-area / u / v - math.pi / 4) < 0.02 and not self._ring(o, name, (w, 14, 0), (x0, y0, x1, y1)) \
                            and not self._counter(o, name, (w, 14, 0), (x0, y0, x1, y1)):
                        dots.setdefault(name, []).append((w, round(u)))
                        break
        level = lambda g: tuple(tuple(sorted(round(p[1]) for c in k.contours(g, (v,)) for p in c)) for v in (45, 400, 920))
        sym = lambda c: U.category(chr(c)) in ("So", "Sm")
        old = {level(k.cm[c]): c for c in sorted(k.cm, reverse=True) if sym(c) and c in o.cm and o.cm[c] in self.allo}
        same = 0
        for c, name in sorted(code.items()):
            if not sym(c) or c not in k.cm or level(k.cm[c]) not in old or not o.box(name, (400, 14, 50)):
                continue
            same += 1
            d = old[level(k.cm[c])]
            for w in WEIGHTS:
                u, v = (sum(o.box(o.cm[q], (w, 14, 50))[1::2]) / 2 for q in (c, d))
                if abs(u - v) > 2:
                    high.setdefault(name, []).append((w, chr(d), round(u), round(v)))
        return f"속을 채운 짝이 있는 테두리 도형 {len(pairs)}자 · Allo의 짝에 상자를 맞춘 도형 {len(self.fitted)}개 · Allo의 기호와 높이가 같은 새 기호 {same}자", {"도형의 크기가 짝과 다른 것": off, "각진 모양에 남은 동그란 점": dots, "높이가 짝과 다른 기호": high}

    @staticmethod
    def _ring(face, name, s, b):
        """상자 b의 윤곽 안에 다른 윤곽이 있는가(고리는 점이 아니다)."""
        return any(q != b and q[0] >= b[0] and q[1] >= b[1] and q[2] <= b[2] and q[3] <= b[3] for q in (bbox([[p[:2] for p in c]]) for c in face.contours(name, s)))

    @staticmethod
    def _counter(face, name, s, b):
        """상자 b의 윤곽이 흰 숫자(⓰의 6)의 속공간인가: 저를 감싼 가장 작은 윤곽이 원도 네모도 아니다(⊙ · ⊡의 점은 원이나 네모 안에 있다)."""
        from rounding import _flatten
        around = []
        for c in face.contours(name, s):
            P = [q[:2] for q in _flatten(c)]
            q = bbox([P])
            if q != b and q[0] < b[0] and q[1] < b[1] and q[2] > b[2] and q[3] > b[3]:
                u, v = q[2] - q[0], q[3] - q[1]
                around.append((u * v, abs(sum(m[0] * n[1] - n[0] * m[1] for m, n in zip(P, P[1:] + P[:1]))) / 2 / (u * v), u / v))
        if not around:
            return False
        _, fill, ratio = min(around)
        return not (fill > 0.97 or abs(fill - math.pi / 4) < 0.02 and 0.9 < ratio < 1.1)

    # ── 시각 크기 ──
    def sizes(self):
        o, off, thorn, n = self.o, {}, {}, 0
        z, r_ = o.cm[ord("z")], o.cm[ord("o")]
        for name, cps in self.new.items():
            if self.group[name][1] != "latin" or not any(U.category(chr(c)) == "Ll" for c in cps) or name in self.comps and self.comps[name][3][0] in self.allo:
                continue
            n += 1
            for w in WEIGHTS:
                top = lambda g, op: o.box(g, (w, op, 0))[3]      # noqa: B023
                for base in (z, r_):
                    if abs(top(name, 14) - top(base, 14)) <= 6:
                        d = top(name, 32) - top(base, 32) - top(name, 14) + top(base, 14)
                        if abs(d) > LEVEL:
                            off.setdefault(name, []).append((w, "z" if base == z else "o", round(d)))
                        break
        for name in self.new:
            if self.group[name][1] != "latin" or self.o.font["glyf"][name].isComposite() or name in self.comps and all(o in self.allo for o in self.comps[name][3]):
                continue                                   # Allo의 글자를 뒤집은 것(Ƨ)의 모서리는 Allo가 그린 그대로다
            for w in WEIGHTS:
                for a, b in zip(o.contours(name, (w, 14, 0)), o.contours(name, (w, 32, 0))):
                    for i in range(len(a)):
                        if math.dist(a[i][:2], a[i - 1][:2]) <= SPREAD < math.dist(b[i][:2], b[i - 1][:2]) - SPREAD:
                            thorn.setdefault(name, []).append((w, round(math.dist(b[i][:2], b[i - 1][:2]), 1)))
        frac = {}
        for name, model in self.plan.frac.items():
            for w in WEIGHTS:
                for op in (14, 32):
                    u, v = o.box(name, (w, op, 50)), o.box(model, (w, op, 50))
                    if max(abs(u[1] - v[1]), abs(u[3] - v[3])) > LEVEL:
                        frac.setdefault(name, []).append((w, op, [round(t) for t in u], [round(t) for t in v]))
        k, high, dots = self.k, {}, 0
        dot = lambda face, g, s: max((bbox([[q[:2] for q in c]]) for c in face.contours(g, s)), key=lambda b: b[1] + b[3], default=None)      # 맨 위 윤곽의 상자
        tittle = [dot(k, k.cm[ord("i")], self.src("latin", w)) for w in WEIGHTS]
        for name, cps in self.new.items():
            g, grp = self.group[name]
            tops = [dot(k, g, self.src("latin", w)) for w in WEIGHTS] if grp == "latin" and any(U.category(chr(c)) == "Ll" for c in cps) else [None]
            if name in self.comps and self.comps[name][3][0] in self.allo and k.cm[ord("i")] not in k.near(g) and k.cm.get(ord("j")) not in k.near(g):
                continue                                   # Allo의 글자에 얹은 점(ḃ)은 그 글자의 붙임점을 따른다
            if None in tops or any(abs(a[1] - b[1]) > 2 or abs(a[3] - b[3]) > 2 or abs(a[2] - a[0] - b[2] + b[0]) > 4 for a, b in zip(tops, tittle)):
                continue
            dots += 1
            for s in [(w, op, 50) for w in WEIGHTS for op in (9, 14, 32)]:
                u, v = (sum(dot(o, q, s)[1::2]) / 2 for q in (name, o.cm[ord("i")]))
                if abs(u - v) > SAME:
                    high.setdefault(name, []).append((s, round(u), round(v)))
        reach, ends = self._reach()
        rolls, flats, torn, both_ = self._rolls(), self._flats(), *self._torn()
        apart, drawn = self._parted()
        loose, split = {}, {}
        for name, (g, grp) in self.group.items():
            if grp != "latin" or name not in o.names or o.font["glyf"][name].isComposite() or not any(U.category(chr(c)) == "Ll" for c in self.new.get(name) or self.plan.stands.get(name, ())):
                continue
            for w in WEIGHTS:
                x = o.box(o.cm[ord("x")], (w, 14, 0))[3]
                for a, b in zip(o.contours(name, (w, 14, 0)), o.contours(name, (w, 32, 0))):
                    p, q = bbox([[v[:2] for v in a]]), bbox([[v[:2] for v in b]])
                    if p[1] > x + 45 and not any(r[1] <= x + 45 and touching(union_of([a]), union_of([c]), 5) for c in o.contours(name, (w, 14, 0)) for r in [bbox([[v[:2] for v in c]])]):
                        i, j = (dot(o, o.cm[ord("i")], (w, op, 0)) for op in (14, 32))
                        tittle_ = abs(p[1] - i[1]) <= 3 and abs(p[3] - i[3]) <= 3
                        want = ((p[2] - p[0]) * (j[2] - j[0]) / (i[2] - i[0]), j[3] - j[1]) if tittle_ else (p[2] - p[0], p[3] - p[1])
                        y = (x + o.box(name, (w, 14, 0))[1]) / 2 + 0.37
                        stem = [next((v - u for u, v in scan(o.lines(name, (w, op, 0)), y)), 0) for op in (14, 32)]      # 숫자를 따르는 작은 i는 기둥도 점도 숫자의 획만큼(가는 굵기에서 1.125배) 굵어진다
                        wide = [want[0]] + ([(p[2] - p[0]) * stem[1] / stem[0]] if min(stem) > 0 and stem[1] > 1.05 * stem[0] else [])      # 글자가 통째로 좁아져도 기둥은 가늘어지므로 굵어질 때만이다
                        if min(abs(q[2] - q[0] - v) for v in wide) > 3 or abs(q[3] - q[1] - want[1]) > 3:
                            loose.setdefault(name, []).append((w, [round(v) for v in p], [round(v) for v in q]))
        shelf, bar, edges, crossed, theirs = {}, {}, 0, 0, 0
        for name, (g, grp) in self.group.items():
            if self.upside(name):      # Allo의 글자를 돌려 쓴 것(ɐ)의 변은 Allo가 그린 그대로다. 끝의 높이는 _flats가 본다
                continue
            if grp != "latin" or name not in o.names or o.font["glyf"][name].isComposite() or not any(U.category(chr(c)) == "Ll" for c in self.new.get(name) or self.plan.stands.get(name, ())):
                continue
            both = {w: [o.contours(name, (w, op, 0)) for op in (14, 32)] for w in WEIGHTS}
            level = {w: [o.box(z, (w, op, 0))[3] for op in (14, 32)] for w in WEIGHTS}
            tops = {}                                     # {윤곽: {굵기: [(높이, 옮겨진 만큼) …]}}: 소문자 높이 언저리의 보이는 평평한 위 변
            for w, (a, b) in both.items():
                for j, (p, q) in enumerate(zip(a, b)):
                    for i in range(len(p)):
                        (x0, y0), (x1, y1) = p[i - 1][:2], p[i][:2]
                        if abs(y0 - y1) <= 1 and abs(x0 - x1) >= 40 and -50 <= y0 - level[w][0] <= 40 and any(
                                abs(hi - y0) <= 1.5 for t in (0.15, 0.5, 0.85) for _, hi in scan(o.lines(name, (w, 14, 0)), x0 + (x1 - x0) * t + 0.37, vertical=True)):
                            tops.setdefault(j, {}).setdefault(w, []).append((y1, q[i][1] - y1))
            for at in tops.values():
                for w, rows in at.items() if len(at) == len(WEIGHTS) else ():      # 한 굵기에서만 그 언저리에 온 변(ϐ)은 소문자 높이에 맞춘 것이 아니다
                    flat, bowl = level[w][1] - level[w][0], o.box(r_, (w, 32, 0))[3] - o.box(r_, (w, 14, 0))[3]
                    for y, d in rows:
                        edges += 1
                        if not min(flat, bowl) - LEVEL <= d <= max(flat, bowl) * min(1, y / level[w][0]) + LEVEL:      # 넘친 변은 o를 따른다
                            shelf.setdefault(name, []).append((w, round(y), round(d)))
            slips, more = self._bars(both, level)
            crossed += more
            if slips:
                bar[name] = slips
        for name in sorted(self.allo & o.names):          # 대조: Allo가 짠 đ · ħ · ћ도 같은 셈에 맞는다
            q = o.font["glyf"][name]
            if q.isComposite() and len(q.components) == 2 and any(U.category(chr(c)) == "Ll" for c, g in o.cm.items() if g == name):
                slips, more = self._bars({w: [o.contours(name, (w, op, 0)) for op in (14, 32)] for w in WEIGHTS}, {w: [o.box(z, (w, op, 0))[3] for op in (14, 32)] for w in WEIGHTS})
                theirs += more
                if slips:
                    bar[name] = slips
        stiff, squat, stay, tall = self._large()
        from build_allo import _SPLITS
        for g, (parts, _, _) in _SPLITS[0].items():
            for name in [n for n, v in self.group.items() if v[0] == g and n in o.names]:
                base = self.plan.in_allo(parts[0][0]) or next((self.plan.alias(n) for n, v in self.group.items() if v[0] == parts[0][0] and v[1] == "latin" and self.plan.alias(n)), None)
                q = o.font["glyf"][name]
                first, more = q.components[0] if q.isComposite() else None, o.font["glyf"][base] if base else None
                heads = {base, more.components[0].glyphName} if more is not None and more.isComposite() else {base}      # 겹겹의 부품은 한 겹으로 펴여 있다(받침 있는 I = 기둥 + 받침)
                marks_ = parts[0][0] in self.plan.marks      # 쌓은 기호 둘(ǚ의 ¨ˇ): 앞 기호의 높이는 글자에 얹을 때 정해진다
                if base and not (first is not None and first.glyphName in heads and (first.y == 0 or marks_) and not hasattr(first, "transform")):      # 가로는 옆으로 나온 부품만큼 밀 수 있다(Ʉ)
                    split[name] = [(parts[0][0], base)]
        return f"원본에서 z · o와 높이가 같은 끝 {flats[1]}곳 · 시각 크기에 따라 옮긴 점을 이웃끼리 견준 글자 {both_}자(둥근 모양은 {drawn}자) · Allo의 글자에 얹지 않은 소문자 {n}자 · 소문자 높이가 있는 첨자 {tall['첨자']}자 · 기둥을 잰 대문자 크기의 글자 {tall['기둥']}자(기둥을 재지 못한 것 {tall['없음']}자) · i처럼 점이 있는 글자 {dots}자 · Allo의 l · t · p와 끝이 같은 글자 {ends}자 · 나눈 글자 {len(_SPLITS[0])}자 · 소문자 높이의 평평한 위 변 {edges}곳 · 기둥을 지나는 가로줄 {crossed}개(Allo의 것 {theirs}개) · 기준선을 둥글게 넘는 획 {rolls[0]}곳", {"기준선을 둥글게 넘는 획이 시각 크기에 따라 Allo의 o · O보다 얇아지는 것": rolls[1], "뻗은 획의 끝이 Allo와 다른 것": reach, "원본에서는 z · o와 높이가 같은데 다른 것": flats[0], "시각 크기에 따라 이웃한 점이 갈리거나 뒤바뀐 것": torn, \
            "소문자 높이의 위 변이 시각 크기를 따르지 않는 것": shelf, "가로줄이 소문자 높이와 기둥 끝 사이의 자리만큼 옮겨지지 않은 것": bar, \
            "위에 떨어져 있는 조각의 크기가 시각 크기에 따라 다른 것": loose, "나누었는데 Allo의 글자로 짜지 않은 것": split, "점의 높이가 i와 다른 것": high, "시각 크기 32에서 위 끝이 Allo와 다른 것": off, "각진 모서리가 벌어진 것": thorn, "시각 크기 32에서 H처럼 가늘어지지 않는 기둥(14에서, 32에서)": stiff, "키는 그대로인데 속이 어긋난 첨자": squat, "소문자 높이가 시각 크기를 따르지 않는 첨자(굵기, 높이, 옮겨진 만큼, 옳은 만큼)": stay, "둥근 모양에서 이웃한 점이 갈라지거나 꺾인 것": apart, "본뜬 분수와 높이가 다른 것": frac}

    def _large(self):
        """굵기 400의 시각 크기 32에서 (기둥이 가늘어지지 않은 대문자 크기의 글자, 키는 그대로인데 가로줄이 내려앉은 첨자). Allo의 대문자는 기둥이 14에서의 0.93-0.98배가 된다(H는 188 → 175). 기둥뿐인 글자(ǀ)는 너비를 맞추면 도로 굵어진다.
        소문자 높이에 맞춘 데가 없는 첨자(ᶿ · ˀ)는 세로로 바뀌지 않으므로 속도 그대로여야 하고, 있는 첨자(ⁿ · ʰ)는 그 높이가 Allo의 ᵘ만큼 내려가야 한다. 반환의 끝: 견준 글자의 수."""
        from extra_glyphs import crests

        o, stiff, squat, stay, tall, x, u_ = self.o, {}, {}, {}, Counter(), self.o.cm.get(0x2E3), self.o.cm.get(0x1D58)
        most = 1.6 * (lambda b: b[2] - b[0])(o.box(o.cm[ord("l")], (400, 14, 0)))

        def post(name, s):
            """밑줄 위의 곧은 기둥의 두께."""
            cs = o.lines(name, s)
            rows = [scan(cs, 5.3 + 4 * i) for i in range(int((bbox(cs)[3] - 10) / 4))]
            v = sorted(b - a for low, now, up in zip(rows, rows[1:], rows[2:]) for a, b in now if b - a < most and all(any(abs(p - a) < 0.6 and abs(q - b) < 0.6 for p, q in r) for r in (low, up)))
            return v[int(len(v) * 0.8)] if len(v) > 7 else None

        for name, cps in self.new.items():
            if self.group[name][1] != "latin" or not cps or name not in o.names or self.upside(name):
                continue
            if any(map(is_script, cps)):
                if u_ in self.allo and o.font["glyf"][name].numberOfContours > 0 and self.X.small_of(min(cps)):
                    # 소문자 높이의 봉우리: 세 굵기 모두에서 ᵘ의 위 끝 언저리에 있는 점(ˀ의 갈고리 끝은 굵기 400에서만 그 높이다). 바로 그 점이 옮겨진 만큼을 본다:
                    # 가장 가까운 봉우리와 견주면 굵기 100에서 그대로인 글자가 획의 두께(38단위)만큼 낮은 안쪽 봉우리와 짝이 지어져 통과한다
                    high, peaks = {s: o.box(u_, (*s, 0))[3] for w in WEIGHTS for s in ((w, 14), (w, 32))}, {s: o.contours(name, (*s, 0)) for w in WEIGHTS for s in ((w, 14), (w, 32))}
                    drop = {w: 0 if self.X.small_of(min(cps))[0] == "sups" else o.box(name, (w, 14, 0))[1] - o.box(u_, (w, 14, 0))[1] for w in WEIGHTS}      # 아래첨자는 그만큼 낮다
                    spots = [(j, i) for j, c in enumerate(peaks[400, 14]) for h in crests(c) for i in [min(range(len(c)), key=lambda i: abs(c[i][1] - h))] if all(abs(peaks[w, 14][j][i][1] - drop[w] - high[w, 14]) <= 25 for w in WEIGHTS)]      # noqa: B023
                    tall["첨자"] += bool(spots)
                    for w in WEIGHTS:
                        for j, i in spots:
                            d, want = peaks[w, 32][j][i][1] - peaks[w, 14][j][i][1], high[w, 32] - high[w, 14]
                            if abs(d - want) > LEVEL:
                                stay.setdefault(name, []).append((w, round(peaks[w, 14][j][i][1]), round(d), round(want)))
                for w in WEIGHTS if x and o.font["glyf"][name].numberOfContours > 0 and (self.X.small_of(min(cps)) or ("",))[0] == "sups" else ():
                    a, b = ([p for c in o.contours(name, (w, op, 0)) for p in c] for op in (14, 32))
                    (y0, y1), (v0, v1) = ((min(p[1] for p in v), max(p[1] for p in v)) for v in (a, b))
                    if abs(v1 - y1) > SAME or any(abs(h - o.box(x, (w, 14, 0))[3]) <= 50 for c in o.contours(name, (w, 14, 0)) for h in crests(c)):
                        continue
                    d = max(abs(q[1] - v0 - (p[1] - y0) * (v1 - v0) / (y1 - y0)) for p, q in zip(a, b))
                    if d > LEVEL:
                        squat.setdefault(name, []).append((w, round(d)))
            elif {U.category(chr(c)) for c in cps} <= {"Lu", "Lt", "Lo"} and o.font["glyf"][name].numberOfContours > 0 and o.box(name, (400, 14, 0))[3] > 0.9 * o.box(o.cm[ord("H")], (400, 14, 0))[3]:      # 부품으로 짠 글자(Ǻ)는 그 부품이 저마다 여기에 든다: 얹은 기호의 옆면을 기둥으로 재지 않는다
                a, b = (post(name, (400, op, 0)) for op in (14, 32))
                tall["기둥" if a and b else "없음"] += 1
                if a and b and b > 0.99 * a:
                    stiff[name] = [round(a), round(b)]
        return stiff, squat, stay, tall

    def _rolls(self):
        """둥근 획이 기준선을 넘는 자리(ɛ의 밑 · Ѳ의 위아래)에서 획의 두께가 시각 크기에 따라 글자가 납작해지는 것보다 더 얇아지는가: (본 자리의 수, {글리프: [(자리, 줄어든 비율, 받아들이는 비율) …]}).
        시각 크기 32에서 소문자는 높이가 0.93배가 되고 획도 그만큼 얇아진다(Allo의 o · e · s도 굵기 400에서 0.94-0.90배다. 굵기 900에서는 Allo만 두께를 지켜 0.96-1.05배다). 대문자는 높이가 그대로라 Allo의 O와 견준다.
        바깥 변만 옮기고 안쪽 변을 두면 굵기 100의 둥근 밑이 48 → 36단위(0.75배)가 된다. 평평하게 끝나는 획(Ƭ의 가로획)은 보지 않는다."""
        o, n, thin, high, low = self.o, 0, {}, self.o.box(self.o.cm[ord("H")], (400, 14, 0))[3], lambda s: self.o.box(self.o.cm[ord("z")], (*s, 0))[3]

        def band(name, s, up):
            """맨 아래(up = −1) · 맨 위(1)의 둥근 획의 두께. 그 끝이 기준선을 조금 넘지 않으면 None."""
            rows, level = o.lines(name, (*s, 0)), high if up > 0 else 0
            x, y = max((q for c in rows for q in c), key=lambda q: up * q[1])
            if not 4 < up * (y - level) <= 48 or any(abs(a[1] - y) <= 1 and abs(b[1] - y) <= 1 and abs(a[0] - b[0]) >= 60 and a[2] and b[2] for c in o.contours(name, (*s, 0)) for a, b in zip(c, c[1:] + c[:1])):
                return None
            hit = scan(rows, x + 0.37, vertical=True)
            return hit and hit[-1 if up > 0 else 0][1] - hit[-1 if up > 0 else 0][0] or None

        for name, (g, grp) in self.group.items():
            cps = self.new.get(name) or self.plan.stands.get(name, ())
            if grp != "latin" or name not in o.names or o.font["glyf"][name].isComposite() or name in self.comps and all(p in self.allo for p in self.comps[name][3]) or not any(U.category(chr(c))[0] == "L" and not U.decomposition(chr(c)).startswith("<") for c in cps):
                continue
            big = any(U.category(chr(c)) == "Lu" for c in cps)
            for up in (-1, 1) if big else (-1,):
                for w in WEIGHTS:
                    was = {q: band(q, (w, 14), up) for q in (name, o.cm[ord("O" if big else "o")])}
                    if None in was.values() or was[name] > 1.6 * was[o.cm[ord("O" if big else "o")]]:      # 기둥과 겹친 자리(ɸ)
                        continue
                    n += 1
                    for op in (9, 32):
                        now = {q: band(q, (w, op), up) for q in was}
                        if None in now.values():
                            continue
                        a, b = (now[q] / was[q] for q in was)
                        least = min(b, 1 if big else low((w, op)) / low((w, 14))) - 0.05
                        if a < least:
                            thin.setdefault(name, []).append(((w, op), "위" if up > 0 else "아래", round(a, 3), round(least, 3)))
        return n, thin

    def _bars(self, both, level):
        """소문자 높이보다 위에서 더 높은 획을 지나는 가로줄 윤곽이 시각 크기 14 → 32에서 옮겨진 만큼이, 소문자 높이가 옮겨진 만큼과 그 획의 끝이 옮겨진 만큼의 사이인가.
        both: {굵기: [윤곽들(14), 윤곽들(32)]}, level: {굵기: [소문자 높이(14), (32)]}. 반환: ([(굵기, 옮겨진 만큼, 옮겨질 만큼)], 가로줄의 수)."""
        out, n = [], 0
        box = {w: [[bbox([[v[:2] for v in c]]) for c in cs] for cs in v] for w, v in both.items()}
        for i in range(len(box[WEIGHTS[0]][0])):
            for k in range(len(box[WEIGHTS[0]][0])):
                rows = {w: (b[0][i], b[1][i], b[0][k], b[1][k]) for w, b in box.items()}
                if k == i or sum(rows[400][0][1::2]) / 2 < level[400][0] or not all(p[1] > level[w][0] / 2 and r[1] < p[1] and r[3] > p[3] + 20 and r[0] < p[2] and p[0] < r[2] for w, (p, _, r, _) in rows.items()):
                    continue
                p, stem = rows[400][0], both[400][0][k]
                if p[0] > rows[400][2][0] - 5 and p[2] < rows[400][2][2] + 5:      # 안에 든 구멍(å의 고리)
                    continue
                if not any(abs(u[0] - v[0]) <= 2 and min(u[1], v[1]) < p[1] < max(u[1], v[1]) for u, v in zip(stem, stem[1:] + stem[:1])):      # 기울어진 획을 지나는 것(ƛ)
                    continue
                n += 1
                for w, (p, q, r, t) in rows.items():
                    x, high = level[w][1] - level[w][0], t[3] - r[3]
                    want = x + (high - x) * min(1, max(0, ((p[1] + p[3]) / 2 - level[w][0]) / (r[3] - level[w][0])))
                    d = (q[1] + q[3] - p[1] - p[3]) / 2
                    if abs(d - want) > LEVEL:
                        out.append((w, round(d), round(want)))
                break
        return out, n

    def _flats(self):
        """원본의 모든 굵기에서 위 끝(아래 끝)이 z나 o와 같은 소문자를 만든 글꼴에서 같은 높이인지 본다. 만드는 규칙을 모르고 원본의 높이로만 고른다. 반환: (어긋난 것, 견준 끝의 수)."""
        o, k, off, n = self.o, self.k, {}, 0
        for name, cps in self.new.items():
            g, grp = self.group[name]
            if grp != "latin" or not all(U.category(chr(c)) == "Ll" for c in cps) or not cps or not k.lines(g, self.src(grp, 400)):
                continue
            for i, side in ((3, "위"), (1, "아래")):
                ref = next((c for c in "zo" if all(abs(k.box(g, self.src(grp, w))[i] - k.box(k.cm[ord(c)], self.src(grp, w))[i]) <= 2 for w in WEIGHTS)), None)
                if ref is None:
                    continue
                n += 1
                up = self.upside(name)
                for w in WEIGHTS:
                    for op in (14, 32):
                        want = o.box(o.cm[ord(ref)], (w, op, 0))[i]
                        if up:                              # Allo의 글자를 뒤집은 것(ʇ)의 위 끝은 바로 선 글자의 아래 끝이고, 넘친 만큼도 그 글자의 것이다
                            want = o.box(o.cm[ord("z")], (w, op, 0))[3] - o.box(up, (w, op, 0))[4 - i]
                        d = o.box(name, (w, op, 0))[i] - want
                        if abs(d) > LEVEL:
                            off.setdefault(name, []).append((side, ref, w, op, round(d)))
        return off, n

    def _torn(self):
        """그린 소문자의 이웃한 두 점(윤곽을 따라)이 시각 크기 14 → 32에서 갈리는가: 높이가 거의 같던 점이 저마다 다르게 옮겨졌거나(가), 위아래가 뒤바뀌었다(나). 만드는 규칙을 모르고 점만 본다."""
        o, torn, n = self.o, {}, 0

        def slips(g, w):
            """글리프 g에서 갈리거나 뒤바뀐 이웃한 점들."""
            for a, b in zip(o.contours(g, (w, 14, 0)), o.contours(g, (w, 32, 0))):
                for i in range(len(a)):
                    (_, y0, *_), (_, y1, *_), (_, v0, *_), (_, v1, *_) = a[i - 1], a[i], b[i - 1], b[i]
                    if abs(y1 - y0) <= 3 and abs((v1 - y1) - (v0 - y0)) > 6 or (y1 - y0) * (v1 - v0) < 0 and min(abs(y1 - y0), abs(v1 - v0)) > 4:
                        yield w, round(y0), round(y1), round(v0), round(v1)

        for name, (g, grp) in self.group.items():
            q = o.font["glyf"][name] if name in o.names else None
            if grp != "latin" or q is None or q.numberOfContours < 1 or not any(U.category(chr(c)) == "Ll" for c in self.new.get(name) or self.plan.stands.get(name, ())):
                continue
            n += 1
            up = self.upside(name)
            for w in WEIGHTS:
                own = [sorted((abs(b - a), abs(d - c))) for _, a, b, c, d in slips(up, w)] if up else []      # Allo가 바로 선 글자에 그린 것(가는 t의 꼬리 끝은 시각 크기에 따라 돈다)
                for row in slips(name, w):
                    d = sorted((abs(row[2] - row[1]), abs(row[4] - row[3])))
                    if not any(max(abs(p - q) for p, q in zip(d, v)) <= 2 for v in own):
                        torn.setdefault(name, []).append(row)
        return torn, n

    def _parted(self):
        """그린 글자의 이웃한 두 점(윤곽을 따라)이 둥근 정도 50 · 100에서 시각 크기 14 → 9 · 32로 갈 때, 한자리(1.5단위 안)에 있다가 벌어졌거나(6단위 넘게: em의 0.3%까지는 보이지 않는다) 짧은 토막(3-40단위)의 방향이 45도 넘게 돌았는가.
        그런 곳은 겉모습에서 작은 턱이 된다. 만드는 규칙을 모르고 점만 본다. 부품으로 짠 글자는 그 부품에서 본다. 반환: ({글리프: [(굵기, 시각 크기, 둥근 정도, 높이, 단위 또는 도)]}, 본 글리프의 수)."""
        o, out, n = self.o, {}, 0
        for name, (_, grp) in self.group.items():
            if grp != "latin" or name in self.comps or name not in o.names or o.font["glyf"][name].numberOfContours < 1:
                continue
            n += 1
            for w, r in ((w, r) for w in WEIGHTS for r in (50, 100)):
                home = o.contours(name, (w, 14, r))
                for op in (9, 32):
                    for a, b in zip(home, o.contours(name, (w, op, r))):
                        for i in range(len(a)):
                            (px, py), (qx, qy) = ((c[i][0] - c[i - 1][0], c[i][1] - c[i - 1][1]) for c in (a, b))
                            p, q = math.hypot(px, py), math.hypot(qx, qy)
                            if p <= SPREAD < q - 3 * SPREAD:
                                out.setdefault(name, []).append((w, op, r, round(a[i][1]), round(q, 1)))
                            elif 2 * SPREAD < p <= 40 and q > 2 * SPREAD and px * qx + py * qy < p * q * math.cos(math.radians(45)):
                                out.setdefault(name, []).append((w, op, r, round(a[i][1]), f"{math.degrees(math.acos(max(-1.0, (px * qx + py * qy) / p / q))):.0f}도"))
        return out, n

    def _reach(self):
        """원본에서 위 끝이 l · t와 같은 평평한 기둥이거나 l보다 조금 높은 갈고리(이름에 WITH HOOK)인 소문자, 아래 끝이 p의 다리나 ц · щ의 꼬리와 같은 평평한 끝인 글자(대문자까지)를 Allo의 그 글자와 견준다.
        반환: ({글자: [(자리, 어느 끝, 우리, 있어야 할 높이)]}, 견준 글자 수)."""
        o, k, off, seen = self.o, self.k, {}, set()
        S = self.size["latin"][0]

        def flat(g, s, i):
            """원본에서 글리프 g의 위(3) · 아래(1) 끝이 평평한 변인가. 아래 끝은 곧은 다리의 것이어야 한다: 그 윤곽에서 밑줄 아래에 있는 점이 그 변의 두 끝뿐이다(Ʈ의 갈고리는 아니다)."""
            e = k.box(g, s)[i]
            return any(p[2] and q[2] and abs(p[1] - e) <= 1 and abs(q[1] - e) <= 1 and abs(p[0] - q[0]) > 20 for c in k.contours(g, s) if i == 3 or sum(v[1] < -40 for v in c) == 2 for p, q in zip(c, c[1:] + c[:1]))

        for name, cps in self.new.items():
            g, grp = self.group[name]
            script = {U.name(chr(c), "?").split()[0] for c in cps}
            if grp != "latin" or not script & {"LATIN", "CYRILLIC"} or not all(U.category(chr(c)) in ("Ll", "Lo", "Lu") for c in cps) or name in self.comps:
                continue
            mine = [k.box(g, self.src("latin", w)) for w in WEIGHTS]
            refs = [(1, "p", 0)] + ([(1, c, 0) for c in "цЦщЩ"] if "CYRILLIC" in script else [])
            if not all(U.category(chr(c)) == "Lu" for c in cps):
                refs += [(3, "l", 0), (3, "t", 0)] + ([(3, "l", 1)] if any("WITH HOOK" in U.name(chr(c), "") for c in cps) else [])
            for i, c, hook in refs:
                theirs = [k.box(k.cm[ord(c)], self.src("latin", w)) for w in WEIGHTS]
                gap = [a[i] - b[i] for a, b in zip(mine, theirs)]
                if not (all(16 <= d <= 24 for d in gap) if hook else all(abs(d) <= 4 for d in gap) and all(flat(g, self.src("latin", w), i) for w in WEIGHTS)):
                    continue
                seen.add(name)
                for w, d in zip(WEIGHTS, gap):
                    for op in (9, 14, 32):
                        for r in (0, 50, 100) if c in "цЦщЩ" else (0,):      # ц의 꼬리는 둥글어져도 깊이가 그대로다. 다른 끝이 둥글어지며 나가는 길이는 ends가 본다
                            a, b = o.box(name, (w, op, r))[i], o.box(o.cm[ord(c)], (w, op, r))[i]
                            if abs(a - b - d * S) > 3:
                                off.setdefault(name, []).append(((w, op, r), c, round(a), round(b + d * S)))
        return off, len(seen)

    # ── 둥글어지는 획의 끝 ──
    def ends(self):
        """둥글어질 때 획의 끝이 Allo의 규칙만큼 나가는가: 글줄의 기준선(l의 밑과 위 · p의 다리 · u · H의 위)에서 끝나면 그 글자만큼, 옆으로 · 비스듬히 끝나거나 다른 높이에서 끝나면 0이다. 모자란 것은 기본 굵기에서 조금이라도 나가는 끝만 본다
        (Г의 왼쪽 위 귀퉁이와 가로획의 변은 나가지 않는다: 끝이 아니다. 그런 것은 수를 센다). 빌드와 따로, 가로세로로 평평한
        변(flats)과 비스듬한 곧은 변(slants)을 찾는다. 다른 획에 덮인 끝(각진 모양에서 바로 앞이 메워져 있다. 검은 도형 속의 흰 글자는 거꾸로다)과 네 쪽이 모두 부푸는 점은 뺀다. Allo의 글자를 그대로 쓰거나 돌려 쓴 부품은 Allo의 것이다.
        폭이 둥근 정도를 따르는 글자(Ҳ · λ)는 획이 통째로 옆으로 옮겨진 만큼을 빼고 본다. 기준선이 아닌 데서 끝나는 휜 획(ƽ의 갈고리 · ︠)은 더 물리면 머리가 찌그러져 조금 남긴 것이 있다: 끝의 너비의 MILD이면서 FEW단위 안이면 이름만 적는다."""
        o, long, short, n, hid, dots, weights, mild, still = self.o, {}, {}, Counter(), 0, 0, (100, 400, 600, 900), {}, []
        zones = {way: [(o.cm[ord(c)], [o.box(o.cm[ord(c)], (w, 14, 0))[3 if way > 0 else 1] for w in WEIGHTS]) for c in cs] for way, cs in ((1, "uHl"), (-1, "lp"))}
        spots = [(w, op, r) for w in weights for op in (14, 32) for r in (50, 100)]
        coded = lambda g: self.new.get(g) or self.plan.stands.get(g, ())

        for name, (g, grp) in self.group.items():
            use = coded(name)
            if grp != "latin" or name not in o.names or not use or name in self.plan.comps and all(p in self.allo for p in self.plan.comps[name][3]):
                continue
            simple = not o.font["glyf"][name].isComposite()      # 코드가 있는 부품은 제 글리프에서 한 번만 본다. 합성 글자에서는 코드가 없는 부품(꼬리 · 가로줄)만
            pieces = [name] if simple else [p for p, _ in o.parts(name, (400, 14, 0))]
            if not simple and all(p in self.allo or coded(p) for p in pieces):
                continue
            sits = any(U.category(chr(c))[0] != "M" and not is_script(c) for c in use)
            flat = {(w, op): o.contours(name, (w, op, 0)) for w in weights for op in (14, 32)}
            ours = [simple or not (p in self.allo or coded(p)) for p in pieces for _ in o.contours(p, (400, 14, 0))]
            late, ink, slip = {s: o.contours(name, s) for s in spots}, {}, {}
            fixed = all(abs(p[z] - q[z]) <= 1 for w in weights for c, d in zip(flat[w, 14], flat[w, 32]) for p, q in zip(c, d) for z in (0, 1))      # 기호는 시각 크기가 달라져도 그대로다
            size = [abs(sum(s[0] * t[1] - t[0] * s[1] for s, t in zip(c, c[1:] + c[:1]))) / 2 for c in (o.lines(name, (100, 14, 0)) if len(flat[400, 14]) > 1 else ())]
            big = o.box(name, (100, 14, 0))
            black = len(size) > 1 and max(size) > 0.75 * (big[2] - big[0]) * (big[3] - big[1]) and sorted(size)[-2] < 0.25 * max(size)      # 검은 도형 속의 흰 글자(①은 안쪽 원이 크다)
            for i, (c, mine) in enumerate(zip(flat[400, 14], ours)):
                if not mine or len(c) < 4:
                    continue
                found = [(axis, *q) for axis in (0, 1) for q in flats(c, axis)]
                grown = [sum(max(late[400, 14, 100][i][j][axis] * way for j in run) - max(c[j][axis] * way for j in run) for axis, run, way, *_ in found if axis == z) for z in (0, 1)]
                if len(found) == 4 and min(grown) > 2:      # 폭이 둥근 정도를 따르는 글자의 점은 통째로 옆으로 옮겨진다: 마주 보는 두 쪽을 더해서 본다
                    dots += 1
                    continue
                bent, turn = slants(c)
                bulge = [max(late[400, 14, 100][i][j][0] * nx + late[400, 14, 100][i][j][1] * ny for j in P + Q) - c[P[0]][0] * nx - c[P[0]][1] * ny for P, Q in bent for (nx, ny), _ in [front(c[P[-1]], c[Q[0]], turn)]]
                bulge += [max(late[400, 14, 100][i][j][axis] * way for j in run) - max(c[j][axis] * way for j in run) for axis, run, way, *_ in found]
                long_ = [math.dist(c[j][:2], c[k][:2]) for j, k in [(q[1][0], q[1][-1]) for q in found] + [(P[-1], Q[0]) for P, Q in bent]]
                every = [d for d in (math.dist(p[:2], q[:2]) for p, q in zip(c, c[1:] + c[:1])) if d > 1]
                if len(every) == 3 or len(long_) > 2 and sum(long_) >= 0.9 * sum(every) and min(bulge) > 2:      # 세모꼴(△ · ‣: Allo의 ▲처럼 밑변은 두고 두 빗변만 부푼다)이나, 네 변이 모두 부푸는 기울인 네모난 점이다
                    dots += 1
                    continue
                for P, Q in bent:
                    for w in weights:
                        d_ = flat[w, 14][i]
                        (nx, ny), far = front(d_[P[-1]], d_[Q[0]], turn)
                        ex, ey = (d_[Q[0]][0] - d_[P[-1]][0]) / far, (d_[Q[0]][1] - d_[P[-1]][1]) / far
                        box = [(d_[P[-1]][0] + ex * k * far + nx * h, d_[P[-1]][1] + ey * k * far + ny * h) for k, h in ((0.15, 2), (0.85, 2), (0.85, 6), (0.15, 6))]
                        full = abs(_area(_and([[(round(x * SC), round(y * SC)) for x, y in box]], ink.setdefault(w, o.shape(name, (w, 14, 0)))))) / max(1, 2.8 * far)
                        if not (full >= 0.95 if black else full <= 0.05):
                            hid += w == 400
                            continue
                        n["비스듬한 끝"] += w == 400
                        for s in (s for s in spots if s[0] == w):
                            a = flat[s[:2]][i]
                            (nx, ny), far = front(a[P[-1]], a[Q[0]], turn)
                            d = max(late[s][i][j][0] * nx + late[s][i][j][1] * ny for j in P + Q) - max(a[j][0] * nx + a[j][1] * ny for j in P + Q)
                            if d > 3:
                                d -= nx * slip.setdefault(s, slid(o.lines(name, (*s[:2], 0)), o.lines(name, s)))
                            if d > 3 and d <= min(MILD * far, FEW):
                                mild[name] = max(mild.get(name, (0, 0)), (round(d), round(far)))
                            elif d > 3:
                                long.setdefault(name, []).append((s, "비스듬히", "", round(d), 0))
                for axis, run, way, *near in found:
                    shown = set()
                    for w in weights:
                        p, q = flat[w, 14][i][run[0]], flat[w, 14][i][run[-1]]
                        lo, hi = sorted((p[1 - axis], q[1 - axis]))
                        u0, u1, v0, v1 = lo + 0.15 * (hi - lo), hi - 0.15 * (hi - lo), *sorted((p[axis] + 2 * way, p[axis] + 6 * way))
                        box = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)] if axis else [(v0, u0), (v1, u0), (v1, u1), (v0, u1)]
                        full = abs(_area(_and([[(round(x * SC), round(y * SC)) for x, y in box]], ink.setdefault(w, o.shape(name, (w, 14, 0)))))) / max(1, 4 * (u1 - u0))
                        if full >= 0.95 if black else full <= 0.05:
                            shown.add(w)
                    if 400 not in shown:
                        hid += 1
                        continue
                    top = lambda s: max((late[s] if s[2] else flat[s[:2]])[i][j][axis] * way for j in run)      # noqa: B023 이 자리에서만 부른다
                    own = [top((w, 14, 0)) * way for w in WEIGHTS]
                    ref = next((g_ for g_, hs in zones[way] if max(abs(a - b) for a, b in zip(own, hs)) <= LEVEL), None) if axis and sits else None
                    n[("기준선" if ref else "다른 높이") if axis else "옆"] += 1
                    size_ = lambda s: (s[0], 14 if fixed else s[1])      # noqa: B023
                    rule = lambda s: abs(o.box(ref, (*size_(s), s[2]))[3 if way > 0 else 1] - o.box(ref, (*size_(s), 0))[3 if way > 0 else 1]) if ref else 0      # noqa: B023
                    grows = top((400, 14, 100)) - top((400, 14, 0))
                    real = ref and grows > 4

                    def free(w):
                        """끝의 두 옆 변의 바깥이 비어 있는가. 한쪽이 다른 획에 막힌 끝(ͷ의 모퉁이)은 그 획과 이어진 자리라 덜 나가도 된다."""
                        c_ = flat[w, 14][i]      # noqa: B023 이 자리에서만 부른다
                        p, q = c_[run[0]], c_[run[-1]]      # noqa: B023
                        for a, b, z in ((p, c_[near[0]], q), (q, c_[near[1]], p)):      # noqa: B023
                            far = math.dist(a[:2], b[:2])
                            if far < 1:
                                continue
                            x, y = (b[0] - a[0]) / far, (b[1] - a[1]) / far
                            k = 4 if (z[1] - a[1]) * x - (z[0] - a[0]) * y < 0 else -4
                            for d in (4, min(far, math.dist(p[:2], q[:2])) / 2):
                                u, v = a[0] + x * d - y * k, a[1] + y * d + x * k
                                spot = [(round((u + i_) * SC), round((v + j_) * SC)) for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                                if (abs(_area(_and([spot], ink.setdefault(w, o.shape(name, (w, 14, 0)))))) > 2) != black:      # noqa: B023
                                    return False
                        return True

                    clear = {w: free(w) for w in shown} if ref else {}
                    if ref and not real and clear[400]:
                        still.append(grows)
                    for s in (s for s in spots if s[0] in shown):
                        d = top(s) - top((*s[:2], 0))
                        if d > 3 and not axis:
                            d -= way * slip.setdefault(s, slid(o.lines(name, (*s[:2], 0)), o.lines(name, s)))
                        want = rule(s)
                        far = abs(flat[s[:2]][i][run[0]][1 - axis] - flat[s[:2]][i][run[-1]][1 - axis])
                        if not ref and 3 < d <= min(MILD * far, FEW):
                            mild[name] = max(mild.get(name, (0, 0)), (round(d), round(far)))
                        elif d > want + (3 if s[1] == 14 else 8) or real and clear[s[0]] and d < want - 3:      # 큰 시각 크기에서 획이 가늘어지는 만큼 끝이 덜 나가는 것은 Allo와 똑같지 않다(Ʋ · Ƞ 4-5단위, Ƿ 7단위: em의 0.35%)
                            (long if d > want else short).setdefault(name, []).append((s, ("왼쪽", "아래")[axis] if way < 0 else ("오른쪽", "위")[axis], ref or "", round(d), round(want)))
        return (f"새 글자의 보이는 획의 끝 {sum(n.values()):,}개({' · '.join(f'{k} {v:,}' for k, v in n.items())}. 다른 획에 덮인 것 {hid}개와 점 {dots}개는 뺐다). 기준선에 있으나 둥글어져도 나가지 않아 모자란지 보지 않은 변 {len(still)}개(가장 많이 나간 것 {max(still, default=0):.0f}단위), "
                f"휜 획의 끝이라 너비의 {MILD:.0%} · {FEW}단위 안에서 남긴 것(나간 만큼 ÷ 너비) {len(mild)}자({' '.join(f'{self.show(g)} {d}/{w}' for g, (d, w) in sorted(mild.items()))})",
                {"둥글어질 때 획의 끝이 Allo의 규칙보다 더 나가는 것": long, "덜 나가는 것": short})

    def corners(self):
        """그린 라틴 크기의 그림에서, 둥글린 뒤에도 남은 뾰족한 귀퉁이. 점이 갈라지거나 되접힌 자리, 물러난 머리 밖으로 드러난 이웃 획의 귀퉁이다. 굵기 셋과 글자마다 따로 둔 마디(mids)에서, 둥근 정도 100은 시각 크기 9 · 14 · 32, 50은 기본 시각 크기에서 본다.
        합친 테두리에서 SHARP도 넘게 꺾이고, 반지름 9(둥근 정도에 비례)인 원이 닿지 않는 넓이가 REACH_MIN 이상인 것만 센다: 2-5단위짜리 자국은 눈에 보이지 않는다(verify_allo의 대조 방법과 같은 기준이다).
        KNOWN은 원본의 그림이 그런 것이라 알고 둔 자리다. 걸리지 않게 되면 표에서 뺀다."""
        o, bad, n, known, seen_, more = self.o, {}, 0, set(), 0, Counter()
        for name, (_, grp) in self.group.items():
            if grp != "latin" or name in self.comps or name not in o.names or o.font["glyf"][name].numberOfContours < 1:
                continue
            thin = o.contours(name, (100, 14, 0))
            black = len(thin) > 1 and self.X.on_black(thin)
            n += 1

            more.update(self.mids(name))
            for s in [(w, op, r) for w in (*WEIGHTS, *self.mids(name)) for op, r in ((14, 100), (14, 50), (9, 100), (32, 100))]:
                cs = o.contours(name, s)
                if s[1] != 14 and cs == o.contours(name, (s[0], 14, 100)):
                    continue
                if black:                        # 검은 도형 속의 글자만 본다
                    areas = [abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1]))) for c in cs]
                    cs = [c[::-1] for c, a in zip(cs, areas) if a < max(areas)]
                R = union_of(cs)
                sharp = [q for q in sharp_corners(R) if q["deg"] >= SHARP]
                seen_ += len(sharp)
                deep = [q for q in reach_corners(R, s[2] / 100) if not q["seam"] and q["a"] >= REACH_MIN * (s[2] / 100) ** 2] if sharp else []
                for q in sharp:
                    a, b = max((v["a"] for v in deep if math.dist((v["x"], v["y"]), (q["x"], q["y"])) <= 10), default=0), o.box(name, s)
                    if a and any(math.dist(((q["x"] - b[0]) / (b[2] - b[0]), (q["y"] - b[1]) / (b[3] - b[1])), v) < 0.12 for v in KNOWN.get(self.show(name), ("", ()))[1]):
                        known.add(self.show(name))
                    elif a:
                        bad.setdefault(name, []).append((s, round(q["x"]), round(q["y"]), f"{q['deg']:.0f}도", f"넓이 {a:.1f}"))
        return f"그린 글자 {n:,}개(따로 둔 굵기의 마디 {len(more)}가지, {sum(more.values()):,}곳까지), {SHARP}도 넘는 귀퉁이 {seen_}곳. 원본의 그림이라 알고 둔 자리: " + " · ".join(f"{c}({KNOWN[c][0]})" for c in sorted(known)), {"둥글린 뒤에도 남은 뾰족한 귀퉁이": bad, "뾰족한 귀퉁이가 없어졌는데 알고 둔 표에 남은 글자": {c: [] for c in KNOWN if c not in known and any(self.show(g) == c for g in self.group)}}

    def mids(self, name):
        """글자 name에 따로 둔 굵기의 마디(100 · 400 · 900이 아닌 것). gvar의 꼭짓점을 avar로 거꾸로 풀어 굵기로 적는다."""
        font = self.o.font
        if not hasattr(self, "_axis"):
            a = next(a for a in font["fvar"].axes if a.axisTag == "wght")
            self._axis = a.minValue, a.defaultValue, a.maxValue, {v: k for k, v in font["avar"].segments["wght"].items()} if "avar" in font else {-1.0: -1.0, 0.0: 0.0, 1.0: 1.0}
        lo, mid, hi, back = self._axis
        at = {round(u, 4) for t in font["gvar"].variations.get(name, ()) if "wght" in t.axes for u in [piecewiseLinearMap(t.axes["wght"][1], back)]}
        return sorted({round(mid + u * (hi - mid if u > 0 else mid - lo)) for u in at} - set(WEIGHTS))

    def heads(self):
        """둥근 정도 100에서 휜 획의 끝이 동그란가. 각진 모양에서, 끝 변에 안쪽에서 닿고 두 옆 변을 넘지 않는 가장 큰 동그라미를 찾아 둥글린 머리가 그 밖으로 삐져나온 만큼을 본다(반지름의 몇 배인가).
        Allo는 휜 획의 끝을 이 동그라미로 둥글린다: 휜 끝 225곳 가운데 205곳이 0.1 안이다(기준선에 선 Л · л과 2 · 5 · g는 0.25-0.34). 두 귀퉁이를 따로 둥글리면 둘이 만나는 자리가 나뭇잎처럼 뾰족하다. 옆 변이 곧은 획(x · v의 끝)과
        기준선에 선 획은 Allo도 그렇게 그리므로 세기만 한다. 다른 획에 덮인 끝도 보지 않는다. 동그라미가 끝의 너비에 견주어 지나치게 작거나 큰 것은 벌어진 끝이거나 획의 끝이 아니다.
        휜 획의 끝은 마디와 마디 사이의 굵기도 본다: 머리가 동그라미 안으로 DENT 넘게 패거나, 둥근 정도 75에서만 옆 변이 SAME 넘게 벗어나면 어긋난 것이다."""
        o, bad, odd, n, dented, inner = self.o, {}, {}, Counter(), {}, 0
        zones = [[o.box(o.cm[ord(c)], (w, 14, 0))[z] for w in WEIGHTS] for cs, z in (("uHl", 3), ("lp", 1)) for c in cs]
        ang = lambda p, q: math.atan2(q[1] - p[1], q[0] - p[0])

        def along(line, p, z, far):
            """테두리 line에서 점 p에 가장 가까운 꼭짓점부터 z쪽으로 다음 귀퉁이(한 점에서 CORNER도 넘게 꺾인 곳)까지, 멀어도 far까지 따라간 점들. 귀퉁이 너머는 다른 변이다(기둥에 붙은 가로획 · 네모난 점).
            긴 토막은 far를 53으로 나눈 것(끝의 너비의 24분의 1)마다 끊고, 귀퉁이에 몰린 점들은 하나로 본다."""
            m, gone, way = len(line), 0.0, None
            k = min(range(m), key=lambda k: math.dist(line[k], p))
            out = [line[k]]
            for t in range(1, m):
                a, b = line[(k + z * (t - 1)) % m], line[(k + z * t) % m]
                d = math.dist(a, b)
                if d > 0.01 and math.dist(b, out[0]) >= 3:
                    bend = abs(math.remainder(ang(a, b) - way, math.tau)) if way is not None else 0.0
                    if bend > math.radians(CORNER) and d > 2:
                        break
                    if bend <= math.radians(CORNER) and (way is not None or d > 2):      # 1-2단위짜리 토막이 홀로 꺾인 것은 정수로 맞춘 자국이다. 작은 곡선의 짧은 토막들은 조금씩 돌아간다
                        way = ang(a, b)
                parts = max(1, math.ceil(d * 53 / far))
                for q in ((a[0] + (b[0] - a[0]) * u / parts, a[1] + (b[1] - a[1]) * u / parts) for u in range(1, parts + 1)):
                    if math.dist(q, out[0]) >= 3 and math.dist(q, out[-1]) >= 1:      # 1단위도 안 되는 토막의 방향은 뜻이 없다(귀퉁이에 몰린 점들)
                        out.append(q)
                gone += d
                if gone > far:
                    break
            return out if len(out) > 1 else out * 2

        def turned(S, k):
            """옆 변 S가 귀퉁이에서 k째 점까지 가는 동안 돌아간 각(도)."""
            return max((math.degrees(abs(math.remainder(ang(S[j - 1], S[j]) - ang(S[0], S[1]), math.tau))) for j in range(2, k + 1)), default=0.0)

        def circle(A, C, nx, ny, sides, late):
            """끝 변 A → C에 안쪽에서 닿고 두 옆 변을 넘지 않는 가장 큰 동그라미: (가운데, 반지름, 두 옆 변에서 닿는 점의 번호, 둥글린 테두리 late의 머리가 동그라미 밖으로 나온 만큼 ÷ 반지름, 안으로 팬 만큼 ÷ 반지름).
            머리는 끝 변 밖으로 조금 나갈 수 있다. 나간 만큼은 동그라미를 찾은 뒤에야 알므로 되풀이한다."""
            out, got = 0.0, None
            for _ in range(3):
                def widest(ms):
                    best = 0.0, 0.5
                    for m in ms:
                        x, y = A[0] + (C[0] - A[0]) * m + nx * out, A[1] + (C[1] - A[1]) * m + ny * out
                        best = max(best, (min((((q[0] - x) ** 2 + (q[1] - y) ** 2) / (2 * d) for S in sides for q in S for d in [(x - q[0]) * nx + (y - q[1]) * ny] if d > 1e-6), default=0.0), m))
                    return best
                r, m = widest(k / 12 for k in range(1, 12))
                r, m = widest(m + k / 96 for k in range(-8, 9) if 0 < m + k / 96 < 1)
                if r < 1:
                    break
                x, y = A[0] + (C[0] - A[0]) * m + nx * (out - r), A[1] + (C[1] - A[1]) * m + ny * (out - r)
                feet = [min(range(len(S)), key=lambda k: math.dist(S[k], (x, y))) for S in sides]
                k0, k1 = (min(range(len(late)), key=lambda k: math.dist(late[k], S[i])) for S, i in zip(sides, feet))
                path = [late[(k0 + k) % len(late)] for k in range((k1 - k0) % len(late) + 1)]
                more, got = max((q[0] - A[0]) * nx + (q[1] - A[1]) * ny for q in path), ((x, y), r, feet, max(math.dist(q, (x, y)) for q in path) / r - 1, 1 - min(math.dist(q, (x, y)) for q in path) / r)
                if abs(more - out) < 0.5:
                    break
                out = max(0.0, more)
            return got

        raw = functools.lru_cache(64)(o.contours)
        slip = functools.lru_cache(64)(lambda name, w, r=100: slid(o.lines(name, (w, 14, 0)), o.lines(name, (w, 14, r))))      # 둥글리며 획이 통째로 옆으로 옮겨진 만큼

        def away(q, line):
            """점 q에서 테두리 line까지의 거리."""
            best = math.inf
            for (x0, y0), (x1, y1) in zip(line, line[1:] + line[:1]):
                dx, dy = x1 - x0, y1 - y0
                f = min(1.0, max(0.0, ((q[0] - x0) * dx + (q[1] - y0) * dy) / max(1e-9, dx * dx + dy * dy)))
                best = min(best, (q[0] - x0 - dx * f) ** 2 + (q[1] - y0 - dy * f) ** 2)
            return math.sqrt(best)

        def between(name, i, a, b, turn):
            """끝 a → b를 마스터와 그 사이의 굵기에서 본 것 [(굵기, 머리가 안으로 팬 만큼 ÷ 반지름, 밖으로 나온 만큼 ÷ 반지름, 둥근 정도 75에서만 옆 변이 벗어난 만큼) …]: 따로 둔 마디와, 이웃한 두 마디의 가운데.
            가변 글꼴은 마디의 모양을 직선으로 잇고 둥근 정도 75는 50과 100의 가운데라, 점의 자리가 굵기나 둥근 정도에 따라 건너뛰면 그 사이에서 모양이 팬다. 옆 변은 끝의 너비의 0.9배까지 본다(더 가면 다음 귀퉁이다)."""
            knots, out = self.mids(name), []
            line = sorted({*WEIGHTS, *knots})
            for w in sorted({*line, *((u + v) / 2 for u, v in zip(line, line[1:]))}):
                A, C = (raw(name, (w, 14, 0))[i][k][:2] for k in (a, b))
                far, flat = math.dist(A, C), o.lines(name, (w, 14, 0))[i]
                if far < 20:
                    continue
                sides = [along(flat, q, z, 2.2 * far) for q, z in ((A, -1), (C, 1))]
                late = {r: [(x - slip(name, w, r), y) for x, y in o.lines(name, (w, 14, r))[i]] for r in (50, 75, 100)}
                found = circle(A, C, *front(A, C, turn)[0], sides, late[100])
                if found is None or any(k == len(S) - 1 for S, k in zip(sides, found[2])):
                    continue
                edge = [q for S, k in zip(sides, found[2]) for q in S[k + 1:] if math.dist(q, S[0]) <= 0.9 * far]
                gone = {}
                for r in (75, 50, 100) if edge else ():      # 75가 벗어났을 때만 50과 100을 잰다
                    gone[r] = max(away(q, late[r]) for q in edge)
                    if gone[75] <= SAME:
                        break
                out.append((round(w), round(found[4], 2), round(found[3], 2), round(gone.get(75, 0.0) - max(gone.get(50, 0.0), gone.get(100, 0.0)), 1)))
            return out

        def one(name, i, w, black, A, C, nx, ny, far, sides):
            """굵기 w에서 본 끝 A → C(나가는 쪽 nx, ny · 너비 far · 두 옆 변 sides): 보지 않는 까닭(글)이나 (벗어난 만큼, 닿는 데까지 옆 변이 돌아간 각, 반지름 ÷ 너비, 닿는 데까지의 깊이 ÷ 너비)."""
            shape = o.shape(name, (w, 14, 0))
            inked = lambda x, y: (abs(_area(_and([[(round((x + u) * SC), round((y + v) * SC)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], shape))) > 2) != black
            if sum(inked(A[0] + (C[0] - A[0]) * k + nx * 4, A[1] + (C[1] - A[1]) * k + ny * 4) for k in (0.1, 0.5, 0.9)) > 1:
                return "덮인 끝"
            found = circle(A, C, nx, ny, sides, [(x - slip(name, w), y) for x, y in o.lines(name, (w, 14, 100))[i]])
            if found is None:
                return "동그라미가 맞지 않는 끝"
            (x, y), r, feet, off, _ = found
            if any(k == len(S) - 1 for S, k in zip(sides, feet)):
                return "옆 변이 짧은 끝"
            if any(inked(S[k][0] + (S[k][0] - x) / r * 4, S[k][1] + (S[k][1] - y) / r * 4) for S, k in zip(sides, feet)):
                return "옆이 덮인 끝"
            return off, max(turned(S, k) for S, k in zip(sides, feet)), r / far, max(math.dist(S[k], S[0]) for S, k in zip(sides, feet)) / far

        def judged(name, i, a, b, turn, black):
            """윤곽 i의 끝 a → b를 굵기 넷에서 본 것 {굵기: one의 결과}. 모든 굵기에서 옆 변이 곧으면 None. 한 굵기에서 볼 수 없는 끝(가는 굵기에서 너무 좁은 것 · 덮인 것)도 다른 굵기에서는 본다: 빌드가 그런 끝을 통째로 두었으면 여기서 걸린다."""
            ends, got = {}, {}
            for w in (100, 400, 600, 900):
                A, C = (raw(name, (w, 14, 0))[i][k][:2] for k in (a, b))
                far = math.dist(A, C)
                if far < 20:
                    got[w] = "너무 좁은 끝"
                    continue
                flat = o.lines(name, (w, 14, 0))[i]
                ends[w] = A, C, *front(A, C, turn)[0], far, [along(flat, q, z, 2.2 * far) for q, z in ((A, -1), (C, 1))]
            if ends and all(turned(S, len(S) - 1) < 3 for *_, sides in ends.values() for S in sides):
                return None
            got.update((w, one(name, i, w, black, *v)) for w, v in ends.items())
            seen = [v for v in got.values() if not isinstance(v, str)]
            return got if not seen or max(v[1] for v in seen) >= 3 else None

        for name, (_, grp) in self.group.items():
            if grp != "latin" or name in self.comps or name not in o.names or o.font["glyf"][name].numberOfContours < 1:
                continue
            thin = raw(name, (100, 14, 0))
            black = len(thin) > 1 and self.X.on_black(thin)
            for i, c in enumerate(raw(name, (400, 14, 0))):
                turn = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(c, c[1:] + c[:1]))
                for a, b, axis in [(run[0], run[-1], axis) for axis in (0, 1) for run, *_ in flats(c, axis)] + [(P[-1], Q[0], None) for P, Q in slants(c)[0]] if len(c) > 3 else ():
                    if axis == 1:
                        ys = [raw(name, (w, 14, 0))[i][a][1] for w in WEIGHTS]
                        if any(all(abs(y - h) <= LEVEL for y, h in zip(ys, z)) for z in zones):
                            n["기준선에 선 끝"] += 1
                            continue
                    got = judged(name, i, a, b, turn, black)
                    if got is None:
                        n["곧은 획의 끝"] += 1
                        continue
                    seen = {w: v for w, v in got.items() if not isinstance(v, str)}
                    fits = {w: v for w, v in seen.items() if 0.33 <= v[2] <= 0.72 and v[3] <= 1.3}      # Allo의 휜 끝도 이 안이다(⁵ · s가 0.71)
                    n[Counter(v for v in got.values() if isinstance(v, str)).most_common(1)[0][0] if not seen else "벌어진 끝" if not fits else "휜 획의 끝" if len(fits) == 4 else "일부 굵기에서만 본 끝"] += 1
                    if len(fits) == 4:               # 따로 둔 마디가 없는 글자도 본다: 있어야 할 마디가 빠진 것이 바로 사이에서 패는 경우다
                        rows = between(name, i, a, b, turn)
                        inner += bool(rows)
                        if any(v[1] > DENT or v[2] > LEAF or v[3] > SAME for v in rows):
                            dented.setdefault(name, []).append(((round(c[a][0]), round(c[a][1])), max(rows, key=lambda v: max(v[1] / DENT, v[2] / LEAF, v[3] / SAME))))
                    if max((v[0] for v in seen.values()), default=0) > OVAL:
                        (bad if max((v[0] for v in fits.values()), default=0) > LEAF else odd).setdefault(name, []).append(((round(c[a][0]), round(c[a][1])), {w: v if isinstance(v, str) else round(v[0], 2) for w, v in got.items()}))
        return (f"새 글자의 획의 끝 {sum(n.values()):,}개: " + " · ".join(f"{k} {v:,}" for k, v in n.items())
                + f" (휜 획의 끝 가운데 사이의 굵기까지 본 것 {inner:,}개). 동그라미에서 {OVAL} 넘게 벗어났지만 벌어진 끝이거나 {LEAF} 안인 것(보아 둘 것) {len(odd)}자: " + " ".join(f"{self.show(g)}{max(q for _, d in v for q in d.values() if not isinstance(q, str)):.2f}" for g, v in odd.items()),
                {f"둥근 정도 100에서 끝이 동그라미에서 {LEAF} 넘게 벗어난 휜 획": bad, "마스터 사이의 굵기에서 둥근 머리나 그 옆 변이 팬 것(굵기, 안으로 ÷ 반지름, 밖으로 ÷ 반지름, 옆 변)": dented})

    # ── 원본의 어긋난 그림 ──
    def mends(self):
        """원본이 어긋나게 그린 것이 우리 글꼴에 남아 있지 않은가. 고친 원본(plan.kr)이 아니라 만든 글꼴과 원본 파일에서 바로 본다: 고친 원본에서 보면 빌드가 잘못 고친 것을 모른다.
        굵기: 글자의 곧은 세로획은 굵기 400에서 Allo의 l의 1.07배를 넘지 않는다(대문자 H가 1.06배다. 원본의 σ · ω 무리는 1.16배로, 가는 · 굵은 그림의 사이보다 굵다). 고친 글자인데 재지 못한 것도 어긋난 것이다. 고친 글자의 바깥 상자와 폭은 원본 그대로다.
        첨자(ʰ · ʱ)는 첨자끼리 두께가 같고, 바탕 글자에 대한 크기와 높이도 같다. 짝: 가장 가는 · 굵은 그림이 서로 좌우로 뒤집은 모양인 두 글자(◌̋와 ◌̏)와 제 자신이 대칭인
        글자는 굵기 400에서도 그렇고, 이름이 좌우의 짝인 기호(˶와 ˵, ◌͑와 ◌͗)는 어느 굵기에서나 그렇다. 꼬리: 밑줄 아래로 내려온 꼬리가 대문자와 소문자에서 같은 쪽에 있고(Ӌ), 두 옆 변이 함께 곧거나 함께 기운다(Ҵ). 점: 굵기 400에서 한 줄인 점들은 다른 굵기에서도 한 줄이다(⁝).
        괄호: CJK 괄호와 [의 두께의 비율이 원본에서와 같다. 조각: 각진 모양에서 따로 떨어진 조각의 수가 원본과 같다(네모난 점이 획에 붙은 ※). 폭: 굵기 600의 폭이 400과 900의 사이에 있다(ǂ)."""
        from build_allo import KR_PATH, _SPLITS

        o, k, stout, uneven, thick, stuck, wild = self.o, self.k, {}, {}, {}, {}, {}
        raw, fixed, unseen, outer, parted = Face(TTFont(KR_PATH, lazy=True)), _SPLITS[1], {}, {}, {}
        drawn = [(g, src, grp) for g, (src, grp) in self.group.items() if g in o.names and g not in self.comps and o.font["glyf"][g].numberOfContours > 0]
        letters = [(g, src) for g, src, grp in drawn if grp == "latin"]

        def posts(face, g, s):
            """세로획의 두께: 4단위마다 가로로 훑어 위아래 줄에서도 두 변이 제자리인 조각들의, 굵은 쪽에서 5분의 1째 값. 없으면 None. 둥근 획(ɣ · ξ)도 배에서는 두 변이 제자리다."""
            cs = face.lines(g, s)
            _, y0, _, y1 = bbox(cs)
            turn = lambda c: sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(c, c[1:] + c[:1]))      # noqa: E731 도는 쪽: 속공간은 획과 거꾸로 돈다
            body = max(map(turn, cs), key=abs)
            cs = [c for c in cs for x, y, u, v in [bbox([c])] if turn(c) * body < 0 or v - y > 0.3 * (y1 - y0) or u - x > 1.5 * (v - y) or v - y > 1.5 * (u - x)]      # 글자 속의 점(ͼ)은 획이 아니다
            _, y0, _, y1 = bbox(cs)
            rows = [scan(cs, y0 + 5.3 + 4 * i) for i in range(int((y1 - y0 - 10) / 4))]
            most = 1.6 * bar[s[0]] if face is o else 1e9
            v = sorted(b - a for low, now, up in zip(rows, rows[1:], rows[2:]) for a, b in now if b - a < most and all(any(abs(p - a) < 0.6 and abs(q - b) < 0.6 for p, q in r) for r in (low, up)))
            return v[int(len(v) * 0.8)] if len(v) > 3 else None

        bar = {}
        for w in WEIGHTS:
            bar[w] = 1e9
            bar[w] = posts(o, o.cm[ord("l")], (w, 14, 0))
        part, stems = (bar[400] - bar[100]) / (bar[900] - bar[100]), {}
        for g, src in letters:
            use = self.new.get(g) or self.plan.stands.get(g, ())
            if any(U.category(chr(c))[0] == "L" for c in use):
                t = [posts(o, g, (w, 14, 0)) for w in WEIGHTS]
                if t[1]:                          # 굵기 100이나 900에서 배가 가운데 가로줄과 붙어 재지 못한 것(ϵ)은 Allo의 l로 어림한다: 보는 것은 굵기 400이다
                    stems[g] = [v or bar[w] for v, w in zip(t, WEIGHTS)], any(is_script(c) for c in use)
                elif src in fixed:
                    unseen[g] = [None if v is None else round(v) for v in t]
                homes = [(a.minValue, a.defaultValue, a.maxValue) for a in k.font["fvar"].axes if a.axisTag == "wght"][0]
                if src in fixed and len(p := raw.contours(src, (homes[1],))) == len(q := k.contours(src, (homes[1],))) and all(len(a) == len(b) for a, b in zip(p, q)):      # 원본에서 한 줄로 선 두 윤곽의 곧은 변(Ʀ의 기둥과 그 위의 토막)
                    rows = [(i, a[0], u[0], b[1] > a[1]) for i, (c, d) in enumerate(zip(p, q)) for a, b, u in zip(c, c[1:] + c[:1], d) if a[2] and b[2] and abs(a[0] - b[0]) < 0.5 and abs(a[1] - b[1]) > 60]
                    gone = max((abs(a[2] - b[2]) for i, a in enumerate(rows) for b in rows[:i] if a[0] != b[0] and a[3] == b[3] and abs(a[1] - b[1]) <= 1.5), default=0)
                    if gone > 2.5:
                        parted[g] = [round(gone)]
                if src in fixed and not any(is_script(c) for c in use) and all(raw.box(src, (v,)) == k.box(src, (v,)) for v in homes[::2]):      # 기본 굵기만 고친 글자
                    d = [a - b for a, b in zip((*k.box(src, (homes[1],)), k.adv(src, (homes[1],))), (*raw.box(src, (homes[1],)), raw.adv(src, (homes[1],))))]
                    if max(map(abs, d)) > 8:
                        outer[g] = [round(v) for v in d]
        usual = sorted(t[1] for t, small in stems.values() if small)
        usual = usual[len(usual) // 2] if usual else 0       # 첨자의 두께는 첨자끼리 견준다
        for g, (t, small) in stems.items():
            v = t[1] / (usual if small else bar[400])
            if v > 1.07 and (small or t[1] > 1.07 * (t[0] + (t[2] - t[0]) * part)):
                stout[g] = [f"{v:.2f}배", [round(x) for x in t]]

        def flip(cs):
            return [[(-x, y) for x, y in c][::-1] for c in cs]

        ends = [a.minValue if z else a.maxValue for a in k.font["fvar"].axes if a.axisTag == "wght" for z in (1, 0)]
        faces, cells = {}, defaultdict(list)
        for c, g in sorted(o.cm.items()):
            if c in raw.cm and U.category(chr(c))[0] in "LMSPN" and not self.X.wide(c) and not self.X.private(c) and o.lines(g, (400, 14, 0)) and raw.lines(raw.cm[c], (400,)):
                b = [raw.box(raw.cm[c], (w,)) for w in ends]
                faces[c] = g, tuple(v for x0, y0, x1, y1 in b for v in (x1 - x0, y1 - y0))
                cells[round(faces[c][1][0] / 8), round(faces[c][1][1] / 8)].append(c)
        pairs, lent = 0, {g for g, _ in self.fitted}
        for c, (g, d) in faces.items():
            for e in (e for i in (-1, 0, 1) for j in (-1, 0, 1) for e in cells.get((round(d[0] / 8) + i, round(d[1] / 8) + j), ()) if e >= c):
                h = faces[e][0]
                if g in self.allo and h in self.allo or max(abs(p - q) for p, q in zip(d, faces[e][1])) > 3 or any(_differ(flip(raw.shape(raw.cm[c], (w,))), raw.shape(raw.cm[e], (w,))) > 0.03 for w in ends):
                    continue
                pairs += 1
                if g in self.allo or h in self.allo or (g in lent) != (h in lent):      # Allo의 그림과 우리의 그림은 본디 다르다(○와 ⃝). 획을 Allo의 □에 맞춘 ▢와 맞추지 않은 ⃞도 그렇다
                    continue
                v, *rest = (max(_differ(flip(o.shape(g, (w, 14, r))), o.shape(h, (w, 14, r))) for r in (0, 100)) for w in (400, 100, 900))
                if v > 0.08 and v > 2 * max(rest):
                    uneven[f"{chr(c)}{chr(e)}"] = [f"U+{c:04X} U+{e:04X}", round(v, 2)]
        mates = 0
        mine = lambda g: g not in self.allo and not (g in self.comps and all(p in self.allo for p in self.comps[g][3]))      # Allo의 그림을 옮긴 것(◌̋ = ˝, ˶)이 아닌 것
        mine_ = lambda g: mine(g) and all(mine(p) for p in (self.comps[g][3] if g in self.comps else ()))
        for c in sorted(faces):                    # 이름이 좌우의 짝인 기호는 어느 굵기에서나 뒤집은 모양이다. 고친 원본에서 보고, 둘 다 우리가 그린 것이면 만든 글꼴에서도 본다(◌̋는 Allo의 그림이다)
            said = U.name(chr(c), "")
            for one, two in MATES if U.category(chr(c)) in ("Mn", "Lm", "Sk") else ():
                try:
                    e = ord(U.lookup(said.replace(one, two))) if one in said else None
                except KeyError:
                    e = None
                if e in faces:
                    g, h, mates = faces[c][0], faces[e][0], mates + 1
                    looked = [(k, k.cm[c], k.cm[e], [(w,) for w in (ends[0], 400, ends[1])])] + [(o, g, h, [(w, 14, r) for w in WEIGHTS for r in (0, 100)])] * (mine_(g) and mine_(h))
                    v = max(_differ(flip(face.shape(p, s)), face.shape(q, s)) for face, p, q, spots in looked for s in spots)
                    boxes = [(face.box(p, s), face.box(q, s)) for face, p, q, spots in looked[1:] for s in spots]      # 상자를 맞추어 견주면 높이와 크기가 다른 것은 모른다
                    size = (lambda b: (b[3] - b[1], b[2] - b[0])) if U.combining(chr(c)) else (lambda b: (b[1], b[3], b[2] - b[0]))      # noqa: E731 붙는 기호의 높이는 붙임점이 정한다(배열 검사가 본다)
                    off = max((abs(a - b) for x, y in boxes for a, b in zip(size(x), size(y))), default=0)
                    if v > 0.12 or off > LEVEL:
                        uneven[f"{chr(c)}{chr(e)}"] = [f"U+{c:04X} U+{e:04X}", round(v, 2), round(off)]
        high = {}                                # 작은따옴표 꼴의 글자 ʻ ʼ ʽ는 ‘ ’ ‛와 같은 높이다
        for a, b in ((0x2BB, 0x2018), (0x2BC, 0x2019), (0x2BD, 0x201B)):
            d = max((abs(p - q) for s in SPOTS if a in o.cm and b in o.cm for p, q in zip(o.box(o.cm[a], s)[1::2], o.box(o.cm[b], s)[1::2])), default=None)
            if d is None or d > 2:
                high[o.cm.get(a, chr(a))] = [d]
        width = lambda face, g, s: (lambda A, L: L / 4 - math.sqrt(max(0.0, L * L / 16 - A)))(abs(_area(face.shape(g, s))), sum(math.dist(p, q) for c in face.shape(g, s) for p, q in zip(c, c[1:] + c[:1])) / SC)      # 두께가 고른 획 하나의 두께: 넓이 = 두께 × (둘레 ÷ 2 − 두께)
        square, many = o.cm[ord("[")], 0
        for g, src, grp in drawn:
            if grp != "bracket":
                continue
            many += 1
            for w in WEIGHTS:
                v, unit = width(o, g, (w, 14, 0)) / width(o, square, (w, 14, 0)) / (width(k, src, self.src("wide", w)) / width(k, k.cm[ord("[")], self.src("wide", w))), width(o, square, (w, 14, 0))
                if abs(v - 1) > 0.08 and abs(v - 1) * unit > 8:      # 가장 가는 굵기는 원본에 더 가는 그림이 없어 5단위쯤 굵다
                    thick.setdefault(g, []).append((w, round(v, 2)))
        apart_ = 0
        for g, src, grp in drawn:
            if grp not in ("latin", "wide") or pieces(k.shape(src, (400,))) < 2:
                continue
            apart_ += 1
            for w in WEIGHTS:                                # 둥글리며 떨어지거나 붙는 것은 verify_allo가 본다
                want, got = pieces(k.shape(src, self.src(grp, w))), pieces(o.shape(g, (w, 14, 0)))
                if got != want:
                    stuck.setdefault(g, []).append((w, want, got))
        side, lean, line, small, seen = self._crooked(raw)
        for g, (_, grp) in self.group.items():
            if grp in ("latin", "wide") and g in o.names and o.font["glyf"][g].numberOfContours:
                a, m, b = (o.adv(g, (w, 14, 50)) for w in (400, 600, 900))
                d = m - (a + (b - a) * 0.36)
                if abs(d) > 40:
                    wild[g] = [round(d), (a, m, b)]
        return (f"세로획을 잰 글자 {len(stems):,}자(첨자의 가운데값 {usual:.0f}, Allo의 l은 굵기 100 · 400 · 900에서 {' · '.join(f'{bar[w]:.0f}' for w in WEIGHTS)}) · 좌우로 뒤집은 짝과 대칭인 글자 {pairs}쌍, 이름이 좌우의 짝인 기호 {mates}쌍 · 괄호 {many}개 · 떨어진 조각이 있는 그림 {apart_}개 · 꼬리의 옆 변 {'/'.join(str(seen['꼬리', w]) for w in WEIGHTS)}자 · 한 줄의 점 {seen['점']}개 · 첨자 {'/'.join(str(seen['첨자', w]) for w in WEIGHTS)}자(굵기 {'/'.join(map(str, WEIGHTS))})",
                {"세로획이 굵기 400에서만 굵은 글자": stout, "고친 글자인데 세로획을 재지 못한 것": unseen, "바로잡으며 바깥 상자나 폭이 달라진 글자(왼 · 아래 · 오른 · 위 · 폭)": outer, "바로잡으며 한 줄이던 변이 갈라진 글자(단위)": parted, "서로 뒤집은 모양이 아닌 짝(굵기 400에서만 그런 것과, 이름이 좌우의 짝인 기호)": uneven, "소문자와 꼬리의 쪽이 다른 대문자": side,
                 "같은 꼴의 따옴표와 높이가 다른 글자": high, "한쪽 옆 변만 기운 꼬리(굵기, 두 변의 기울기)": lean, "어떤 굵기에서만 한 줄에서 벗어난 점(굵기마다 벗어난 만큼)": line, "크기나 높이가 다른 첨자와 다른 첨자(굵기, 크기의 비율, 밑의 높이)": small, "[와 두께의 비율이 원본과 다른 괄호": thick,
                 "떨어진 조각의 수가 원본과 다른 그림(굵기, 원본, 우리)": stuck, "굵기 600에서만 폭이 다른 글자": wild})

    def _crooked(self, raw):
        """mends의 나머지: 꼬리의 쪽 · 꼬리의 옆 변 · 한 줄의 점 · 첨자의 크기와 높이. 우리가 그리거나 짠 글자에서 본다. raw: 원본 파일."""
        o, side, lean, line, small, spots, seen = self.o, {}, {}, {}, {}, [(w, 14, 0) for w in WEIGHTS], Counter()
        mine = {c: g for c, g in sorted(o.cm.items()) if not self.X.wide(c) and not self.X.private(c) and not 0x1100 <= c <= 0x11FF and o.lines(g, spots[1])}
        ours = lambda c: mine[c] not in self.allo and c in raw.cm
        for c, g in mine.items():
            h = mine.get(ord(chr(c).lower())) if U.category(chr(c)) == "Lu" and len(chr(c).lower()) == 1 and ours(c) else None
            at = []
            for q in (g, h) if h else ():
                cs = o.lines(q, spots[1])
                low, up = (scan(cs, y + 0.13) for y in (-40, 40)) if bbox(cs)[1] < -80 else ((), ())
                if len(low) != 1:
                    break
                a, b = x, y = low[0]
                for u, v in sorted(up, key=lambda r: abs(sum(r) - sum(low[0]))):      # 꼬리와 그것이 붙은 기둥(사이가 1-2단위 벌어진 것도 있다)
                    if u - y < LEVEL and x - v < LEVEL:
                        x, y = min(x, u), max(y, v)
                at.append((a + b - x - y) / 2 / (y - x))
            if len(at) == 2 and at[0] * at[1] < 0 and min(map(abs, at)) > 0.15:
                side[g] = [round(v, 2) for v in at]
            if U.category(chr(c)) in ("Lu", "Ll", "Lo") and ours(c):
                for s in spots:
                    cs = o.lines(g, s)
                    y0 = bbox(cs)[1]
                    rows = [scan(cs, -20 + (y0 + 40) * i / 4 + 0.13) for i in range(5)] if y0 < -120 else [()]
                    if {len(r) for r in rows} != {1}:
                        continue
                    seen["꼬리", s[0]] += 1
                    edges = [[r[0][z] for r in rows] for z in (0, 1)]
                    tilt = [math.degrees(math.atan2(v[-1] - v[0], abs(y0 + 40))) for v in edges]
                    if max(abs(v[2] - (v[0] + v[4]) / 2) for v in edges) < 1.5 and min(map(abs, tilt)) < 0.6 and max(map(abs, tilt)) > 1.5:
                        lean.setdefault(g, []).append((s[0], [round(v, 1) for v in tilt]))
            if U.category(chr(c))[0] not in "LN" and ours(c):
                at = [sorted(bbox([q]) for q in o.lines(g, s)) for s in spots]
                wide, off = [b[2] - b[0] for b in at[1]], [max(v) - min(v) for v in ([(b[0] + b[2]) / 2 for b in bs] for bs in at)]
                if 2 <= len(wide) <= 5 and max(wide) - min(wide) <= 6 and not any(p[1] < q[3] and q[1] < p[3] for i, p in enumerate(at[1]) for q in at[1][:i]) and off[1] <= SAME:
                    seen["점"] += 1
                    if max(off) > 2 * SAME:
                        line[g] = [round(v) for v in off]
        rows = [(c, g, mine[ord(s[1])], s[0]) for c, g in mine.items() for s in [self.X.small_of(c)] if s and U.category(s[1])[0] == "L" and ord(s[1]) in mine]
        middle = lambda v: sorted(v)[len(v) // 2]
        for s in spots:
            boxes = {g: o.box(g, s) for r in rows for g in r[1:3]}
            size = {g: b[3] - b[1] for g, b in boxes.items()}
            usual = middle([size[g] / size[b] for _, g, b, _ in rows])
            low = {t: middle([boxes[g][1] - usual * boxes[b][1] for _, g, b, u in rows if u == t]) for t in {r[3] for r in rows}}
            for c, g, b, t in rows:
                v, d = size[g] / size[b] / usual - 1, boxes[g][1] - usual * boxes[b][1] - low[t]
                seen["첨자", s[0]] += ours(c)
                if ours(c) and (abs(v) > 0.05 or abs(d) > 60):
                    small.setdefault(g, []).append((s[0], round(v, 2), round(d)))
        return side, lean, line, small, seen

    # ── 꼬리 ──
    def tails(self):
        o, k, use = self.o, self.k, defaultdict(list)      # {원본의 꼬리 부품: [우리 글자 …]}
        glyf, marks = k.font["glyf"], {g for g, v in o.font["GDEF"].table.GlyphClassDef.classDefs.items() if v == 3}
        src = self.src("latin", 400)
        half = k.box(k.cm[ord("x")], src)[3] / 2

        def level(p):
            """원본에서 부품 p의 아래 끝이 평평한 변인가. 둥근 갈고리(Ҕ)의 끝은 둥글어지는 만큼 모양이 달라진다."""
            e = k.box(p, src)[1]
            return any(a[2] and b[2] and abs(a[1] - e) <= 1 and abs(b[1] - e) <= 1 and abs(a[0] - b[0]) > 20 for c in k.contours(p, src) for a, b in zip(c, c[1:] + c[:1]))

        def hung(g):
            """원본의 글자 g가 평평한 밑줄에서 이어 단 꼬리(부품)의 번호들. 몸통을 지나는 빗금(Ⱥ)은 꼬리가 아니다. 밑이 둥근 글자(Ҿ)는 원본에서도 꼬리를 더 내려 단 것이라 뺀다. 원본의 ц는 п를 반 바퀴 돌린 것에 꼬리를 달았다."""
            ps = k.parts(g, src)
            if len(ps) < 2 or not k.lines(ps[0][0], src) or abs(laid(k.box(ps[0][0], src), ps[0][1])[1]) > 4:
                return []
            low, out = k.box(g, src)[1], []
            for i, (p, t) in enumerate(ps[1:], 1):
                b = k.box(p, src) if k.lines(p, src) and t[:4] == ONE else None
                if b and b[1] + t[5] <= low + 1 and low < -40 and 0 < b[3] + t[5] < half:
                    out.append(i)
            return out

        for name, (g, cps, grp, ours, turn) in self.comps.items():
            if grp == "latin" and not turn and name not in self.plan.frac and any(U.category(chr(c))[0] == "L" for c in cps or self.plan.stands.get(name, ())):
                for i in hung(g):
                    if ours[i] not in marks and ours[i] not in self.allo:
                        use[k.parts(g, src)[i][0]].append(name)
        ref = {p: h for c, g in sorted(k.cm.items()) if o.cm.get(c) in self.allo and glyf[g].isComposite() for i in hung(g) for p in [k.parts(g, src)[i][0]] if p in use for h in [o.cm[c]]}
        off, bent, lone = {}, {}, {}
        for p, names in use.items():
            for w in WEIGHTS:
                for op in (14, 32):
                    at = {n: [o.box(n, (w, op, r))[1] for r in (0, 50, 100)] for n in names + ([ref[p]] if p in ref else [])}
                    want = at[ref[p]] if p in ref else [sorted(v[i] for v in at.values())[len(at) // 2] for i in range(3)]
                    for n in names:
                        if max(abs(a - b) for a, b in zip(at[n], want)) > 3:
                            (off if p in ref else lone).setdefault(n, []).append((w, op, ref.get(p, p), [round(v) for v in at[n]], [round(v) for v in want]))
                        if level(p) and max(at[n]) - min(at[n]) > 3:
                            bent.setdefault(n, []).append((w, op, [round(v) for v in at[n]]))
        return f"꼬리의 부품 {len(use)}가지(Allo의 글자에도 쓴 것 {len(ref)}가지) · 그것을 단 글자 {len({n for v in use.values() for n in v})}자", \
            {"Allo의 같은 꼬리와 깊이가 다른 것": off, "같은 꼬리를 단 글자들과 깊이가 다른 것": lone, "둥근 정도에 따라 깊이가 바뀌는 꼬리": bent, "견줄 Allo의 글자(ц)를 찾지 못한 것": {} if ref else {"ц": []}}

    # ── 같은 글자 · 빈칸 ──
    def same(self):
        o, k, off, em = self.o, self.k, {}, {}
        n = 0
        for c in sorted(k.cm):
            t = U.normalize("NFKC", chr(c))
            if len(t) != 1 or t == chr(c) or ord(t) not in k.cm or c not in o.cm or self.X.wide(c):
                continue
            a, b = k.cm[c], k.cm[ord(t)]
            if any(k.contours(a, (v,)) != k.contours(b, (v,)) or k.adv(a, (v,)) != k.adv(b, (v,)) for v in (45, 400, 920)):
                continue
            n += 1
            for s in ((400, 14, 50), (900, 32, 0)):
                if o.adv(o.cm[c], s) != o.adv(o.cm[ord(t)], s) or o.box(o.cm[c], s) != o.box(o.cm[ord(t)], s):
                    off.setdefault(f"U+{c:04X}", []).append((s, t))
        for c, part in {0x2000: 1 / 2, 0x2001: 1, 0x2002: 1 / 2, 0x2003: 1, 0x2004: 1 / 3, 0x2005: 1 / 4, 0x2006: 1 / 6, 0x205F: 4 / 18}.items():
            for w in WEIGHTS if o.cm[c] not in self.allo else ():      # U+2002 · 2003은 Allo의 것이고 U+2000 · 2001도 그 글리프를 쓴다
                a = o.adv(o.cm[c], (w, 14, 50))
                if abs(a - 2048 * part) > 1:
                    em.setdefault(f"U+{c:04X}", []).append((w, a, round(2048 * part)))
        # Allo의 글리프 하나를 그대로 쓰는 더한 글자: 그 글리프를 쓰는 Allo의 글자와 원본에서도 닮은 그림인가. 원본은 음성 기호 ɑ를 α의 그림으로 적지만 Allo의 ɑ는 한 층짜리 a다 → α는 그 그림을 쓸 수 없다
        glyf, use, mixed, m = o.font["glyf"], {}, {}, 0

        def last(g):
            q = glyf[g].components if glyf[g].isComposite() else ()
            return last(q[0].glyphName) if len(q) == 1 and (q[0].x, q[0].y) == (0, 0) and not hasattr(q[0], "transform") else g

        for c, g in sorted(o.cm.items()):
            if c in k.cm and U.category(chr(c))[0] in "LC":
                use.setdefault(last(g), []).append(c)
        for g, cs in use.items():
            mine, theirs = ([c for c in cs if (o.cm[c] in self.allo) == t] for t in (False, True))
            for c in mine if g in self.allo else ():
                m += 1
                for d in theirs:
                    if U.normalize("NFKC", chr(d)) != U.normalize("NFKC", chr(c)) and self.plan.shared(k.cm[d]):
                        v = max(_differ(k.shape(k.cm[c], (w,)), k.shape(k.cm[d], (w,))) for w in (400, 900))
                        if v > UNLIKE:
                            mixed.setdefault(f"{chr(c)} U+{c:04X}", []).append((chr(d), f"U+{d:04X}", round(v, 2)))
        return f"원본에서 그림까지 같은 글자 {n}자 · Allo의 글리프 하나를 그대로 쓰는 더한 글자 {m}자", {"같은 글자인데 다른 것": off, "폭이 정해진 값과 다른 빈칸": em, "원본에서는 다른 그림인 글자와 같은 그림이 된 것": mixed}


def _differ(P, Q):
    """두 모양의 상자를 같은 크기로 맞춰 겹쳤을 때 한쪽에만 있는 넓이 ÷ 합친 넓이."""
    def fit(cs):
        x0, y0, x1, y1 = bbox(cs)
        return [[(round((x - x0) * 1000 * SC / max(1, x1 - x0)), round((y - y0) * 1000 * SC / max(1, y1 - y0))) for x, y in c] for c in cs]

    if not P or not Q:
        return float(bool(P) != bool(Q))
    P, Q = fit(P), fit(Q)
    both = _area(_and(P, Q))
    return 1 - both / max(1, _area(P) + _area(Q) - both)


def _names():
    """유니코드 이름 전부."""
    if not hasattr(_names, "all"):
        _names.all = {U.name(chr(c), "") for c in range(0x2190, 0x2C00)} | {U.name(chr(c), "") for c in range(0x1F780, 0x1F900)}
    return _names.all


PARTS = ("rows", "widths", "sides", "places", "cells", "whole", "shapes", "sizes", "tails", "ends", "heads", "mends", "corners", "marks", "bars", "same")


def main(args):
    import build_allo as B
    import identity

    file = next((a for i, a in enumerate(args) if not a.startswith("--") and (not i or args[i - 1] != "--part")), str(B.OUT))
    want = [args[args.index("--part") + 1]] if "--part" in args else PARTS
    t0, check, bad = time.time(), None, []
    check = Check(B.lean(TTFont(file, lazy=True), 4096))
    for p in want:
        say, found = getattr(check, p)()
        print(f"{p}: {say} ({time.time() - t0:.0f}초)", flush=True)
        for what, rows in found.items():
            print(f"  {what} {len(rows)}개" + (": " + " ".join(check.show(n) for n in list(rows)[:60]) if rows else ""))
            for n, v in list(rows.items())[: None if "--list" in args else 6]:
                print(f"    {check.show(n)} {n} {v[:4]}")
            bad += [f"{what} {len(rows)}개"] if rows else []
        check.o._got.clear()
        check.k._got.clear()
    print("통과" if not bad else "어긋난 것: " + " / ".join(bad))
    if Path(file).resolve() == B.OUT.resolve() and tuple(want) == PARTS:
        identity.note_check("부품 · 도형", B.OUT, not bad)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
