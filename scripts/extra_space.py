#!/usr/bin/env python3
"""부품으로 짠 글자의 틈과 이음. 부품을 놓은 뒤에 그 모양을 보고 다듬는다(extra_glyphs.add_composites가 부른다).

부품은 Allo의 것이라 원본의 부품과 크기가 다르고, 시각 크기와 둥근 정도에 따라 여백과 모서리가 달라진다. 원본에서 옮긴 자리만으로는 세 가지가 어긋난다.
1. 붙는 것(spread): 원본에서 떨어져 있는 부품이 닿거나 너무 가까워진다(ḟ의 점 · Ἁ의 숨 기호 · ⁞의 점). 원본의 거리(× 크기 비율)만큼 뗀다. 글자의 위나 아래에 얹은 표식은
   Allo가 그 표식을 글자에 가장 가까이 얹은 거리까지만 뗀다: 굵고 큰 글자에서는 Allo의 É · ĥ도 틈이 좁다. 위아래로 놓인 것은 위아래로 떼고, 대문자 옆에 놓인 것은 옆으로 떼어 그만큼 폭을 넓힌다.
   대문자의 옆에 떨어져 선 기호(stand: Ύ · Ἂ)는 원본의 거리에 꼭 맞춘다: Allo의 Y · A는 원본과 폭도 기울기도 달라, 상자의 가운데를 재어 놓으면 틈이 굵기에 따라 90단위 넓거나 40단위 좁다.
2. 여백이 모자라는 것(room): 글자의 잉크 밖으로 튀어나온 부품(ғ의 가로줄)이, 큰 시각 크기에서 여백이 좁아질 때 옆 글자에 닿는다. 그쪽의 여백은 시각 크기 14일 때보다 좁히지 않는다.
3. 떨어지는 것(beside · joint): 옆으로 맞닿은 두 부품(ң의 세로획과 꼬리)은 원본에서 이어진 한 획이다. 바탕의 폭이 원본과 달라도 떨어지지 않게 꼬리를 바탕의 그 획에 원본만큼 겹쳐 놓고,
   모서리가 둥글어질수록 잘록해지는 맞닿은 자리를 네모로 잇는다.
"""
from __future__ import annotations

import math
from collections import defaultdict

from measure import scan
from shapecheck import SC, _and, _area, _diff, fatten, union_of

LEAK = 4.0      # 겹친 넓이가 이만큼(단위²) 아래면 닿지 않은 것으로 본다(계산 오차)
MOST = 400      # 이보다 먼 거리는 재지 않는다
TOUCH = 6       # 원본에서 이 거리(단위) 안이면 맞닿은 것이다(굵기 400의 Ҷ는 꼬리가 2단위 떨어져 있다)
LAP = 4.0       # 맞닿은 부품은 적어도 이만큼(단위) 겹쳐 놓는다. 원본에는 2-4단위 떨어진 것(Ҷ)도 있어 그대로 옮기면 실금이 보인다
OUT = 20        # 부품이 바탕 글자의 잉크보다 이만큼(단위) 넘게 나가야 튀어나온 것이다
NOTCH = 0.04    # 이을 네모에서 비어 있던 넓이가 이만큼(비율)은 되어야 이을 까닭이 있다
ENDS = (0.04, 0.96)      # 두 획이 함께 있는 높이의 두 끝(비율)
SLIP = 40       # 맞닿은 두 획이 함께 있는 높이의 끝에서, 원본의 틈이 이만큼(단위)까지면 거기서도 닿아 있던 것으로 본다
SLIT = 24       # 나란히 놓은 글자가 이보다(단위) 가까우면 붙어 보인다. Allo가 글자와 표식 사이에 둔 가장 좁은 틈이다
DEPTHS = (1, 1.25, 1.5, 2, 2.5, 3)      # 이을 네모가 몸통 쪽으로 파고드는 깊이(획의 반 폭의 몇 배)


def placed(t, b):
    """상자 b를 변형 t로 옮긴 상자."""
    xx, xy, yx, yy, dx, dy = t
    pts = [(xx * x + yx * y + dx, xy * x + yy * y + dy) for x in (b[0], b[2]) for y in (b[1], b[3])]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)


def move(ps, t):
    """정수 격자(shapecheck.SC)의 다각형들을 변형 t로 옮긴 것."""
    xx, xy, yx, yy, dx, dy = t
    return [[(round(xx * x + yx * y + dx * SC), round(xy * x + yy * y + dy * SC)) for x, y in p] for p in ps]


def box_of(ps):
    xs, ys = [x for p in ps for x, _ in p], [y for p in ps for _, y in p]
    return min(xs) / SC, min(ys) / SC, max(xs) / SC, max(ys) / SC


def meets(A, C):
    return abs(_area(_and(A, C))) > LEAK


def far(A, C, most=MOST):
    """두 모양 사이의 거리. 닿거나 겹치면 0, most보다 멀면 most."""
    if meets(A, C):
        return 0.0
    if not meets(fatten(A, most), C):
        return float(most)
    lo, hi = 0.0, float(most)
    while hi - lo > 0.5:
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if meets(fatten(A, mid), C) else (mid, hi)
    return lo


def push(A, C, way, want):
    """C를 방향 way로 얼마나 옮겨야 A와의 거리가 want가 되는가. 이미 그만큼 떨어져 있으면 0."""
    W = fatten(A, want)
    near = lambda d: meets(W, move(C, (1, 0, 0, 1, way[0] * d, way[1] * d)))
    if not near(0):
        return 0.0
    lo, hi = 0.0, 16.0
    while near(hi) and hi < MOST:
        lo, hi = hi, 2 * hi
    while hi - lo > 0.5:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if near(mid) else (lo, mid)
    return hi


def settle(A, C, way, want):
    """C를 옆(way: −1 왼쪽 · 1 오른쪽)으로 얼마나 옮기면 A와의 거리가 꼭 want가 되는가. 너무 멀면 음수다."""
    W = fatten(A, want)
    near = lambda d: meets(W, move(C, (1, 0, 0, 1, way * d, 0)))
    lo, hi = (0.0, 16.0) if near(0) else (-16.0, 0.0)
    while near(hi) and hi < MOST:
        lo, hi = hi, 2 * hi
    while not near(lo) and lo > -MOST:
        lo, hi = 2 * lo, lo
    while hi - lo > 0.5:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if near(mid) else (lo, mid)
    return hi


def flat(ps):
    """정수 격자의 다각형들을 글꼴 단위로."""
    return [[(x / SC, y / SC) for x, y in p] for p in ps]


def near(spans, v):
    """구간들 가운데 v를 품거나 가장 가까운 것."""
    return min(spans, key=lambda q: max(q[0] - v, v - q[1], 0), default=None)


def contact(A, C):
    """부품 C가 바탕 A의 옆에 맞닿은 자리 (높이, 쪽, 겹친 폭, 그 높이에서 A의 획, C의 획). 쪽은 1 오른쪽 · −1 왼쪽 · 0 한 기둥(두 획의 양옆이 같다: ӻ의 다리).
    옆에 붙은 것이 아니면 None: 떨어진 것, 획을 가로지르는 줄(ғ · Ȼ: 바탕의 획이 그 줄을 토막 낸다), 둥근 획의 밑에 매달린 꼬리(ǫ)."""
    z, way = _and(fatten(C, TOUCH), A), 1 if _area(C) > 0 else -1
    if abs(_area(z)) <= LEAK or sum(1 for p in _diff(C, A) if _area([p]) * way > TOUCH * TOUCH) > 1:
        return None
    x0, y0, x1, y1 = box_of(z)
    y = (y0 + y1) / 2 + 0.37
    a, c = (near(scan(flat(P), y), (x0 + x1) / 2) for P in (A, C))
    if not a or not c:
        return None
    if max(abs(a[0] - c[0]), abs(a[1] - c[1])) <= TOUCH:
        return y, 0, 0.0, a, c
    if (c[0] < a[0]) == (c[1] > a[1]):
        return None
    return (y, 1, a[1] - c[0], a, c) if c[1] > a[1] else (y, -1, c[1] - a[0], a, c)


class Space:
    def __init__(self, bench, seats, allo_names, contours):
        """contours: 글리프의 윤곽을 내는 함수(글리프 묶음, 이름)."""
        self.b, self.seats, self.contours = bench, seats, contours
        self._shape, self._least, self._tight = {}, {}, {}
        self.bare = []                      # 원본에서 맞닿은 부품인데 네모로 잇지 않은 글자
        glyf, self.users = bench.font["glyf"], defaultdict(set)      # {부품: 그것을 얹은 Allo의 글자}
        for g in allo_names:
            if glyf[g].isComposite():
                for c in glyf[g].components[1:]:
                    self.users[c.glyphName].add(g)

    def shape(self, g, s, gs=None):
        """글리프 g의 합친 테두리(정수 격자). s는 자리(원본이면 원본의 굵기와 그 묶음 gs)."""
        if (g, s) not in self._shape:
            self._shape[g, s] = union_of(self.contours(gs or self.b.sets[s], g))
        return self._shape[g, s]

    # ── 틈 ──
    def least(self, m, s):
        """Allo가 표식 m을 글자의 위나 아래에 가장 가까이 얹은 거리. 글자에 붙여 그리는 표식(ç)은 0, Allo의 글자에 쓰이지 않은 것은 None."""
        if (m, s) not in self._least:
            rows, best = [], None
            for g in sorted(self.users.get(m, ())):
                (b, t0), *rest = self.b.parts(g, s)
                a = placed(t0, self.b.box(b, s))
                for o, t in rest:
                    if o == m:
                        c = placed(t, self.b.box(o, s))
                        rows.append((max(c[1] - a[3], a[1] - c[3]), b, t0, t))
            for gap, b, t0, t in sorted(rows):
                if best is not None and gap >= best:
                    break
                d = far(move(self.shape(b, s), t0), move(self.shape(m, s), t), MOST if best is None else math.ceil(best) + 1)
                if gap >= 0 or d < 1:              # 옆에 놓은 것(ď)은 빼고 본다
                    best = d if best is None else min(d, best)
            self._least[m, s] = best
        return self._least[m, s]

    def usual(self, m, s):
        """표식 m을 글자에서 얼마까지 떼면 되는가: Allo의 같은 표식(겹쳐 그린 것은 글자에 가까운 맨 앞 표식), 없으면 Allo의 표식 가운데 가장 가까운 것."""
        got = self.least(self.seats.lead(m, s)[0], s)
        return got if got is not None else min(v for v in (self.least(q, s) for q in sorted(self.users) if q in self.seats.own[s]) if v)

    def tight(self, s):
        """큰 시각 크기에서 글자의 여백이 좁아지는 비율(H의 양옆 여백, 14일 때가 1)."""
        if s not in self._tight:
            h, home = self.b.font.getBestCmap()[ord("H")], (s[0], 14)
            a, b = ((lambda q: self.b.adv(h, k) - q[2] + q[0])(self.b.box(h, k)) for k in (s, home))
            self._tight[s] = min(1.0, a / b)
        return self._tight[s]

    def gap(self, old, gs, i, j, most=MOST):
        """원본에서 두 부품 사이의 거리. old: 원본의 부품 [(글리프, 변형, 상자)], gs: (원본의 굵기, 글리프 묶음)."""
        return far(*(move(self.shape(old[q][0], ("원본", gs[0]), gs[1]), old[q][1]) for q in (i, j)), most)

    def side(self, old, gs, i, j):
        """원본에서 부품 j가 바탕 i의 옆에 놓였는가(−1 왼쪽 · 1 오른쪽 · 0 아니다)와, 바탕의 품 안인가.
        옆: 바탕의 상자 밖으로 나갔거나, j의 가운데 높이에서 바탕의 획이 모두 한쪽에 있다(Ἁ의 숨표는 A의 상자 안이지만 빗금의 왼쪽이다). Θ의 속에 든 줄은 옆이 아니다.
        품 안: 그쪽으로도 바탕의 획이 j의 위와 아래에서 둘러 나와 있다(Ͼ의 점)."""
        ka, kc = old[i][2], old[j][2]
        x, y = (kc[0] + kc[2]) / 2, (kc[1] + kc[3]) / 2
        if kc[0] < ka[0] or kc[2] > ka[2]:
            return (-1 if 2 * x < ka[0] + ka[2] else 1), False
        P = flat(move(self.shape(old[i][0], ("원본", gs[0]), gs[1]), old[i][1]))
        ink = scan(P, y + 0.37)
        side = (all(b < x for _, b in ink) - all(a > x for a, _ in ink)) if ink else 0
        return side, all(any((p - x) * side > 0 and past(q) for c in P for p, q in c) for past in (lambda q: q > kc[3], lambda q: q < kc[1]))

    def stands(self, old, gs):
        """원본에서 바탕(첫 부품)의 옆에 떨어져 선 부품들 {번호: −1 왼쪽 · 1 오른쪽}. 획에 닿은 꼬리 · 가로줄과 바탕의 품 안에 든 점(Ͼ)은 아니다. 기본 굵기의 것(old · gs)으로 한 번만 정한다."""
        a, out = old[0][2], {}
        for j, (_, _, c) in enumerate(old):
            if j and c[1] < a[3] and c[3] > a[1] and self.gap(old, gs, 0, j) >= TOUCH:
                way, inner = self.side(old, gs, 0, j)
                if way and not inner:
                    out[j] = way
        return out

    def stand(self, now, s, old, gs, S, who):
        """바탕의 옆에 선 부품들(who: stands의 결과)을 바탕에서 원본의 거리(크기 비율을 곱한 것)만큼 떼어 놓을 때 ([부품마다 옆으로 옮길 만큼], 폭에 더할 만큼). 두 쪽 끝의 여백은 그대로다: 글자의 상자 안에 있는 기호(Ὰ)는 상자의 끝까지는 홀로 옮기고, 그 밖으로 나오는 만큼만 바탕을 밀고 폭을 넓힌다.
        s: 둥근 정도 0의 자리: 원본과 모양이 같은 각진 모양에서 잰다. 시각 크기가 커져도 거리는 같다: Allo의 ď · Ľ도 그렇다(굵기 400의 Ľ은 시각 크기 14에서 250, 32에서 258단위). 원본에서 닿아 있는 것은 SLIT만큼 뗀다."""
        go, A, boxes = [0.0] * len(now), move(self.shape(now[0][0], s), now[0][1]), [placed(t, self.b.box(g, s)) for g, t in now]
        for j, way in who.items():
            go[j] = way * settle(A, move(self.shape(now[j][0], s), now[j][1]), way, max(SLIT, self.gap(old, gs, 0, j, 2 * MOST) * S))
        (a, b), (p, q) = ((min(c[0] + k * v for c, v in zip(boxes, go)), max(c[2] + k * v for c, v in zip(boxes, go))) for k in (0, 1))
        return [v + a - p for v in go], a - p + q - b

    def spread(self, s, now, old, gs, S, kind, known, held=(), even=()):
        """부품끼리 붙지 않게 옮길 만큼 ([[가로, 세로] …], 넓힐 폭).
        now: 우리 부품 [(글리프, 변형)], old: 원본의 부품 [(글리프, 변형, 상자)], gs: (원본의 굵기, 글리프 묶음), S: 크기 비율, kind: 글자의 범주, known: 원본의 거리를 담아 둘 dict,
        held: 바탕에서 떼지 않을 부품의 번호: 맞닿아 있어야 하는 것(holds), 높이를 따로 정한 아래 기호, 거리를 이미 맞춘 것(stand).
        even: Allo가 같은 기호를 둔 높이에 놓인 위 기호의 번호. 붙을 만큼(보통 떼는 거리의 절반) 가깝지 않으면 올리지 않는다: Ӛ의 두 점은 Ӫ · Ö의 두 점과 높이가 같아야 한다."""
        n, wide = len(now), 0.0
        go = [[0.0, 0.0] for _ in now]
        ours = lambda i: move(self.shape(now[i][0], s), (*now[i][1][:4], now[i][1][4] + go[i][0], now[i][1][5] + go[i][1]))
        box = lambda i: placed((*now[i][1][:4], now[i][1][4] + go[i][0], now[i][1][5] + go[i][1]), self.b.box(now[i][0], s))

        def gap(i, j):
            """원본에서 두 부품 사이의 거리(크기 비율을 곱한 것)."""
            if (gs[0], i, j) not in known:
                known[gs[0], i, j] = self.gap(old, gs, i, j) * S
            return known[gs[0], i, j]

        for j in range(1, n):
            for i in range(1, j):                   # 아래에 놓인 것이 올라갔으면 함께 올라간다
                up = (old[j][2][1] >= old[i][2][3]) - (old[j][2][3] <= old[i][2][1])
                go[j][1] = up * max(up * go[i][1], up * go[j][1]) if up else go[j][1]
            for i in range(1 if j in held else 0, j):
                a, c, (ka, kc) = box(i), box(j), (old[i][2], old[j][2])
                up = (kc[1] >= ka[3]) - (kc[3] <= ka[1])
                if up:
                    most = self.usual(now[j][0], s) if kind[0] == "L" else None
                    clear = c[1] - a[3] if up > 0 else a[1] - c[3]
                    if most is not None and clear >= most or gap(i, j) < 1:
                        continue
                    want = gap(i, j) / 2 if most is None else min(gap(i, j), most) / (2 if not i and j in even else 1)      # 기호는 원본의 절반까지 가까워지는 것은 둔다
                    if clear < want:
                        go[j][1] += up * push(ours(i), ours(j), (0, up), want)
                elif i == 0 and kind in ("Lu", "Lt") and gap(i, j) >= 1 and self.side(old, gs, i, j)[0]:
                    side, inner = self.side(old, gs, i, j)
                    left = side < 0
                    d = push(ours(i), ours(j), (side, 0), gap(i, j) * self.tight(s))
                    if inner:                       # 글자의 폭은 바탕이 정한다
                        go[j][0] += side * d
                        continue
                    wide += d
                    for q in range(n):
                        if (q != j) == left:
                            go[q][0] += d
        return go, wide

    def row(self, s, now, old, gs, S, known):
        """나란히 놓은 글자(ʩ의 f와 ŋ)가 서로 붙지 않게 오른쪽으로 밀 만큼 [부품마다 …, 폭]. 여백만 보고 놓으면 한 글자의 획이 옆 글자 위로 뻗은 것이 닿는다.
        원본에서 떨어져 있던 이웃이 SLIT보다 가까우면 원본의 거리(큰 시각 크기에서는 여백이 좁아지는 비율만큼 좁힌 것)까지 뗀다. now · old · gs · S · known은 spread와 같다."""
        go, box = [0.0], [placed(t, self.b.box(o, s)) for o, t in now]
        for j in range(1, len(now)):
            i, d = j - 1, 0.0
            a, c = box[i], box[j]
            if c[0] - a[2] < SLIT and c[1] < a[3] + SLIT and a[1] < c[3] + SLIT:
                if (gs[0], i, j) not in known:
                    known[gs[0], i, j] = self.gap(old, gs, i, j) * S
                want = min(SLIT, known[gs[0], i, j] * self.tight(s))
                if want >= 1:
                    d = push(*(move(self.shape(*now[q][:1], s), now[q][1]) for q in (i, j)), (1, 0), want)
            go.append(go[-1] + d)
        return go + go[-1:]

    # ── 이음 ──
    def touches(self, parts, j, gs):
        """원본에서 부품 j가 바탕(첫 부품)의 획에 닿아 있는가. parts: [(글리프, 변형)], gs: (원본의 굵기, 글리프 묶음)."""
        return far(*(move(self.shape(parts[q][0], ("원본", gs[0]), gs[1]), parts[q][1]) for q in (0, j)), TOUCH) < TOUCH

    def holds(self, olds, S):
        """원본에서 바탕(첫 부품)의 옆에 맞닿은 부품들
        {번호: {굵기: (부품의 상자에서 맞닿은 높이의 비율, 쪽, 우리 글꼴에서 겹칠 폭, 두 획의 가운데가 제 상자에서 놓인 가로 비율 둘, 두 획이 함께 있는 높이의 두 끝에서 겹칠 폭 {비율: 폭})}}.
        olds: {굵기: ([(글리프, 변형, 상자)], (원본의 굵기, 글리프 묶음))}. 굵기 하나에서만 조금 떨어진 것(ҭ의 가는 굵기)은 이웃 굵기를 따라 붙인다."""
        out = {}
        for j in range(1, len(next(iter(olds.values()))[0])):
            got = {}
            for w, (old, gs) in olds.items():
                A, C = (move(self.shape(old[q][0], ("원본", gs[0]), gs[1]), old[q][1]) for q in (0, j))
                hit = contact(A, C)
                if hit:
                    y, side, lap, *spans = hit
                    a, k = old[0][2], old[j][2]
                    lo, hi, edge = max(a[1], k[1]), min(a[3], k[3]), {}
                    for t in ENDS if side else ():
                        p, q = (near(scan(flat(P), lo + t * (hi - lo)), sum(v) / 2) for P, v in zip((A, C), spans))
                        d = (p[1] - q[0] if side > 0 else q[1] - p[0]) if p and q else -MOST
                        if d >= -SLIP:
                            edge[t] = d * S
                    got[w] = ((y - k[1]) / (k[3] - k[1]), side, lap * S, *((sum(v) / 2 - q[0]) / (q[2] - q[0]) for v, q in zip(spans, (a, k))), edge)
            if len(got) >= len(olds) - 1 and len({v[1] for v in got.values()}) == 1:
                out[j] = {w: got[min(got, key=lambda v: abs(v - w))] for w in olds}      # noqa: B023
        return out

    def beside(self, s, b, o, y, hit):
        """바탕 b의 옆에 맞닿은 부품 o의 가로 자리. y: o를 올린 높이, hit: holds가 그 굵기에서 낸 것. 각진 모양(둥근 정도 0)에서 두 글리프를 같은 높이로 훑어 원본만큼 겹치게 한다.
        이웃 굵기에서 빌린 높이가 두 획이 함께 있는 높이를 벗어나면(ҭ의 가는 굵기: 꼬리가 밑줄 위로 조금만 올라온다) 그 높이의 한가운데를 훑는다.
        Allo의 다리가 원본보다 더 기울어 있으면(Җ) 가운데 높이에서만 맞춰서는 꼬리의 위 끝이 다리에서 떨어진다: 함께 있는 높이의 두 끝에서도 원본만큼(LAP까지) 겹치게 다가간다."""
        (rate, side, lap, ra, rc, edge), e = hit, (*s[:2], 0)
        a, c = self.b.box(b, e), self.b.box(o, e)
        h, lo, hi = c[1] + rate * (c[3] - c[1]) + 0.37, max(a[1], c[1] + y), min(a[3], c[3] + y)
        h = h if lo < h + y < hi else (lo + hi) / 2 - y

        def apart(h):
            """높이 h(부품의 좌표)에서 두 획 (바탕의 획, 부품의 획)."""
            p, q = (near(scan(flat(self.shape(g, e)), v), k[0] + r * (k[2] - k[0])) for g, v, k, r in ((b, h + y, a, ra), (o, h, c, rc)))
            if not p or not q:
                raise ValueError(f"맞닿아 있어야 할 부품의 획을 찾지 못했다: {b} + {o} {s}")
            return p, q

        p, q = apart(h)
        if not side:
            return (p[0] + p[1] - q[0] - q[1]) / 2
        rows = [(p, q, max(LAP, lap))] + [(*apart(lo + t * (hi - lo) - y), min(LAP, d)) for t, d in edge.items()]
        return min(p[1] - q[0] - d for p, q, d in rows) if side > 0 else max(p[0] - q[1] + d for p, q, d in rows)

    def joint(self, draw, spots, slide=lambda s: 0.0):
        """맞닿은 자리를 이을 네모 {자리: [왼쪽, 아래, 오른쪽, 위]}, 이을 것이 없으면 None. draw(s): 자리 s(둥근 정도까지)에서 몸통과 꼬리의 모양,
        slide(s): 둥근 정도가 0에서 s의 값으로 바뀔 때 두 획이 함께 옆으로 밀리는 만큼(폭이 둥근 정도를 따르는 글자: Ж). 모두 둥근 정도 0의 자리로 되돌려 놓고 본다.
        네모는 두 획이 온전한 폭이 되는 데(둥근 끝의 한가운데)까지 걸치고, 폭은 그 두 자리에서 두 획에 모두 잉크가 있는 데까지다 → 밖으로 나오지 않는다.
        비스듬한 다리(Җ)는 끝이 둥글어지면 획의 반 폭 깊이에 잉크가 없거나 조금만 있다. 몸통 쪽으로 더 깊이(DEPTHS) 걸쳐, 둥근 정도 100에서 이은 목이 가장 굵은 것을 쓴다.
        옆으로 맞닿은 것(ң)은 가로로 걸친 네모, 한 기둥에서 위아래로 이어진 것(ӻ의 다리와 갈고리)은 세로로 걸친 네모다."""
        at = lambda spans, v: next((q for q in spans if q[0] - 1 <= v <= q[1] + 1), None)
        memo, seen = {}, {}

        def look(s):
            if s not in seen:
                seen[s] = [move(P, (1, 0, 0, 1, -slide(s), 0)) for P in draw(s)]
            return seen[s]

        def seam(w, o):
            """둥근 정도 0에서 맞닿은 자리: (한 기둥인가, 맞닿은 높이: 기둥이면 가로 자리, 몸통의 가장자리, 꼬리가 온전한 폭이 되는 자리, 몸통 쪽으로 한 깊이)."""
            if (w, o) in memo:
                return memo[w, o]
            memo[w, o], (A, C) = None, look((w, o, 0))
            z = _and(fatten(C, TOUCH), A)
            if abs(_area(z)) <= LEAK:
                return None
            x0, y0, x1, y1 = box_of(z)
            x, y, A, C = (x0 + x1) / 2, (y0 + y1) / 2 + 0.37, flat(A), flat(C)
            a, c = near(scan(A, y), x), near(scan(C, y), x)
            if not a or not c:
                return None
            r, pile = min(a[1] - a[0], c[1] - c[0]) / 2, max(abs(a[0] - c[0]), abs(a[1] - c[1])) <= TOUCH
            if pile:
                x += 0.37
                a, c = near(scan(A, x, vertical=True), y), near(scan(C, x, vertical=True), y)
                if not a or not c:
                    return None
            d = 1 if a[0] + a[1] < c[0] + c[1] else -1
            stem, tail = (a[1], c[0]) if d > 0 else (a[0], c[1])
            v = at(scan(C, tail + d * r, vertical=not pile), x if pile else y)
            if v:
                r = min(r, (v[1] - v[0]) / 2)
                memo[w, o] = pile, x if pile else y, stem, tail + d * r, -d * r
            return memo[w, o]

        def square(s, k):
            got = seam(*s[:2])
            if not got:
                return None
            pile, v, stem, tail, r = got
            ends_ = stem + k * r, tail
            spans = [at(scan(flat(P), e, vertical=not pile), v) for P, e in zip(look(s), ends_)]
            if None in spans or min(q[1] for q in spans) <= max(q[0] for q in spans):
                return None
            lo, hi = max(q[0] for q in spans), min(q[1] for q in spans)
            return [lo, min(ends_), hi, max(ends_)] if pile else [min(ends_), lo, max(ends_), hi]

        def empty(s, k):
            """깊이 k로 이을 네모에서 두 부품이 덮지 않는 넓이, 네모의 넓이, 이은 목의 폭."""
            q = square(s, k)
            if not q:
                return None
            x0, y0, x1, y1 = q
            wide = x1 - x0 if seam(*s[:2])[0] else y1 - y0
            if min(x1 - x0, y1 - y0) < 1:           # 두 획이 온전한 폭이 되는 데까지 이미 겹쳐 있다
                return 0.0, 0.0, wide
            R = [[(round(x * SC), round(y * SC)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]]
            return abs(_area(_diff(R, [p for P in look(s) for p in P]))), (x1 - x0) * (y1 - y0), wide

        ends = [(w, 14) for w in (100, 400, 900)]
        if None in map(lambda e: seam(*e), ends) or len({seam(*e)[0] for e in ends}) > 1:
            return None
        rows = []
        for k in DEPTHS:
            sharp, soft = ([empty((*e, r), k) for e in ends] for r in (0, 100))
            if None in sharp or None in soft or any(a > TOUCH * h for a, _, h in sharp):      # 각진 모양에서 네모가 밖으로 나온다(휜 획에 닿은 꼬리), 둥근 모양에서 잉크가 없는 깊이다
                continue
            if not rows and not any(a > NOTCH * b for a, b, _ in soft):      # 둥글어져도 패이지 않는다: 세로획을 가로지르는 줄(ғ)
                return None
            rows.append((k, [h for *_, h in soft]))
        if not rows:
            return None
        best = [max(v) for v in zip(*(v for _, v in rows))]
        k = max(rows, key=lambda q: (round(min(a / b for a, b in zip(q[1], best)), 1), -q[0]))[0]      # 목의 굵기가 비슷하면 얕은 것
        out = {s: square(s, k) for s in spots}
        return None if None in out.values() else {s: [v + (0 if i % 2 else slide(s)) for i, v in enumerate(q)] for s, q in out.items()}

    def plug(self, draw, spots):
        """둥근 획의 밑에 꽂힌 곧은 꼬리(Ҿ)의 위쪽 절반을 각진 모양 그대로 덧대는 네모 {자리: [왼쪽, 아래, 오른쪽, 위]}, 덧댈 까닭이 없으면 None. draw는 joint와 같다.
        꼬리의 위 끝은 각진 모양에서 몸통 속에 묻혀 있지만, 둥글어지면 머리의 어깨가 몸통 밖으로 나와 이음매의 양쪽이 팬다. 네모의 위 변이 어느 자리에서나 몸통에 덮일 때만 덧댄다 → 새 모서리가 드러나지 않는다."""
        rect = lambda x0, y0, x1, y1: [[(round(x * SC), round(y * SC)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]]
        bare = lambda R, *Ps: abs(_area(_diff(R, [p for P in Ps for p in P])))
        out, notched = {}, False
        for s in spots:
            (A, C), D = draw((*s[:2], 0)), draw(s)
            (x0, y0, x1, y1), (left, _, right, _) = box_of(C), box_of(D[1])
            if bare(rect(x0, y0, x1, y1), C) > LEAK or bare(rect(x0, y1 - LAP, x1, y1), A) > LEAK or bare(rect(left, y1 - LAP, right, y1), D[0]) > LEAK:
                return None                          # 곧은 막대가 아니거나(갈고리), 위 끝이 몸통에 다 묻혀 있지 않다
            out[s] = [left, (y0 + y1) / 2, right, y1]
            notched |= bare(rect(*out[s]), *D) > TOUCH * TOUCH
        return out if notched else None
