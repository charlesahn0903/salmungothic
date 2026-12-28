"""겹친 획을 하나의 테두리로 합친다(고정 굵기 글꼴용). 가변 글꼴은 굵기마다 겹치는 자리가 달라 획을 겹친 채로 두지만,
고정 굵기 글꼴은 합쳐야 외곽선 표시 · 획 효과 · 오래된 래스터라이저에서 겹친 자리가 드러나지 않는다(Pretendard의 고정 굵기 글꼴도 겹친 글자가 없다).

방식: 2차 곡선을 잘게 편 다각형으로 합집합을 구한 뒤(pyclipper), 남은 테두리의 변마다 그것이 원래 어느 선 · 곡선의 어느 구간이었는지 찾아
그 구간을 원래 곡선에서 그대로 잘라 되살린다. 획이 서로 만나는 자리의 점만 새로 생기고 나머지 점은 원본과 같다.
글자가 2만 자 넘고 굵기가 아홉이라, 한 번 편 다각형을 겹침 보기와 합치기가 함께 쓰고 원래 조각을 찾는 일은 만나는 자리에서만 한다.
"""
from __future__ import annotations

import math

import pyclipper

SC = 256              # 다각형 좌표의 배율(정수로 계산한다)
FLAT = 0.05           # 곡선을 펼 때 허용하는 어긋남(단위). 만나는 자리의 점은 정수로 맞추므로 이보다 잘게 펴도 결과가 같다
NEAR = 3.0            # 테두리의 점이 원래 조각 위에 있다고 보는 거리(1/SC 단위)
SPECK = 3.0           # 이보다 작은 덩어리 · 구멍(단위²)은 좌표를 정수로 맞추며 생긴 것이라 뺀다
THIN = 2.0            # 겹친 자리가 이보다 좁으면(단위²) 맞닿은 변이 좌표를 정수로 맞추며 살짝 어긋난 것이라 세지 않는다


def segments(contour):
    """[(x, y, on) …] → [(시작, 조절점 | None, 끝) …]. 이어진 조절점 사이의 숨은 점은 가운데로 채운다."""
    pts = [(p[0], p[1], bool(p[2])) for p in contour]
    n = len(pts)
    full = []
    for i, p in enumerate(pts):
        q = pts[(i + 1) % n]
        full.append(p)
        if not p[2] and not q[2]:
            full.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, True))
    k = next((i for i, p in enumerate(full) if p[2]), None)
    if k is None:
        return []
    full = full[k:] + full[:k]
    out, i, n = [], 0, len(full)
    while i < n:
        a, b = full[i], full[(i + 1) % n]
        if b[2]:
            out.append((a[:2], None, b[:2]))
            i += 1
        else:
            out.append((a[:2], b[:2], full[(i + 2) % n][:2]))
            i += 2
    return [s for s in out if s[0] != s[2] or s[1] is not None]


def _chain(seg):
    """조각 하나를 편 점들(정수, SC배). 끝점까지 넣는다."""
    (ax, ay), q, (bx, by) = seg
    if q is None:
        return [(round(ax * SC), round(ay * SC)), (round(bx * SC), round(by * SC))]
    qx, qy = q
    n = max(2, math.ceil(math.sqrt(math.hypot(ax - 2 * qx + bx, ay - 2 * qy + by) / (4 * FLAT))))
    ux, uy, vx, vy = (ax - 2 * qx + bx) * SC, (ay - 2 * qy + by) * SC, 2 * (qx - ax) * SC, 2 * (qy - ay) * SC      # 자리 t의 점 = u·t² + v·t + a
    ax, ay = ax * SC, ay * SC
    return [(round((ux * t + vx) * t + ax), round((uy * t + vy) * t + ay)) for t in (i / n for i in range(n))] + [(round(bx * SC), round(by * SC))]


def _area(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def polygon(contour):
    """윤곽을 편 다각형(정수, SC배)."""
    return [p for s in segments(contour) for p in _chain(s)[:-1]]


def _clipper(paths):
    pc = pyclipper.Pyclipper()
    for p in paths:
        try:
            pc.AddPath(p, pyclipper.PT_SUBJECT, True)
        except pyclipper.ClipperException:      # 넓이가 없는 윤곽
            pass
    return pc


def _union(paths, least=THIN):
    """(합집합의 다각형들, 겹친 자리가 있는가). 감김수로 칠한 넓이가 홀짝으로 칠한 넓이보다 넓으면 두 번 칠해지는 자리가 있는 것이다(구멍 안에 떠 있는 획은 겹친 것이 아니다)."""
    pc = _clipper(paths)
    try:
        u, v = (pc.Execute(pyclipper.CT_UNION, k, k) for k in (pyclipper.PFT_NONZERO, pyclipper.PFT_EVENODD))
    except pyclipper.ClipperException:
        return [], False
    return u, sum(map(pyclipper.Area, u)) - sum(map(pyclipper.Area, v)) > least * SC * SC


def overlapped(contours, least=THIN):
    """겹친 자리가 있는가."""
    return _union([polygon(c) for c in contours], least)[1]


def merge(contours, tol=NEAR):
    """겹친 윤곽을 합친 윤곽들 [[(x, y, on) …] …](정수). 겹친 자리가 없으면 None. 도는 방향은 바깥이 시계 방향이다(TrueType)."""
    parts = [segments(c) for c in contours]
    segs, rows = [s for c in parts for s in c], [[_chain(s) for s in c] for c in parts]
    union, double = _union([p for p in ([q for c in row for q in c[:-1]] for row in rows) if len(p) >= 3])
    if not double:
        return None
    chains, known = [c for row in rows for c in row], {}
    for k, pts in enumerate(chains):
        n = len(pts) - 1
        for i, p in enumerate(pts):
            if p in known:
                known[p].append((k, i / n))
            else:
                known[p] = [(k, i / n)]
    boxes = [(min(x for x, _ in c) - tol, min(y for _, y in c) - tol, max(x for x, _ in c) + tol, max(y for _, y in c) + tol) for c in chains]
    out, found = [], {}

    def on(p):
        """점 p가 놓인 원래 조각들 {조각: 자리}."""
        if p in found:
            return found[p]
        got, (x, y) = {}, p
        for k, (x0, y0, x1, y1) in enumerate(boxes):
            if x < x0 or x > x1 or y < y0 or y > y1:
                continue
            pts, best = chains[k], None
            n, (bx, by) = len(pts) - 1, pts[0]
            for i in range(n):
                ax, ay, (bx, by) = bx, by, pts[i + 1]
                if x + tol < ax and x + tol < bx or x - tol > ax and x - tol > bx or y + tol < ay and y + tol < by or y - tol > ay and y - tol > by:
                    continue
                vx, vy = bx - ax, by - ay
                L = math.hypot(vx, vy)
                if not L:
                    continue
                f, d = ((x - ax) * vx + (y - ay) * vy) / (L * L), abs((x - ax) * vy - (y - ay) * vx) / L
                if d <= tol and -tol / L <= f <= 1 + tol / L and (best is None or d < best[1]):
                    best = (i + min(1, max(0, f))) / n, d
            if best:
                got[k] = best[0]
        found[p] = got
        return got

    def edge(p, q):
        """테두리의 변 p-q가 놓인 {조각: (처음 자리, 끝 자리)}. 두 끝이 한 조각에만 있는 점이면(거의 모두 그렇다) 묶음 (조각, 처음 자리, 끝 자리)로 준다."""
        a, b = known.get(p), known.get(q)
        if a and b and len(a) == len(b) == 1 and a[0][0] == b[0][0] and a[0][1] != b[0][1]:
            return (*a[0], b[0][1])
        hit = {}
        if a and b:
            for k, t in b:
                ts = [u for j, u in a if j == k]
                if ts:
                    t0 = ts[0] if len(ts) == 1 else min(ts, key=lambda v: abs(v - t))
                    if t0 != t:
                        hit[k] = (t0, t)
        if len(hit) != 1:
            A, B = on(p), on(q)
            hit = {**{k: (A[k], B[k]) for k in A if k in B and A[k] != B[k]}, **hit}
        return hit

    slack = 1e-3 + 4 * tol / SC / 8
    full = lambda x: {x[0]: x[1:]} if type(x) is tuple else x

    def going(x, y):
        """같은 조각을 같은 방향으로 이어 가면 이은 구간, 아니면 빈 것."""
        if type(x) is tuple and type(y) is tuple:
            return (x[0], x[1], y[2]) if x[0] == y[0] and (x[2] - x[1]) * (y[2] - y[1]) > 0 and abs(x[2] - y[1]) < slack else None
        x, y = full(x), full(y)
        return {k: (u[0], y[k][1]) for k, u in x.items() if k in y and (u[1] - u[0]) * (y[k][1] - y[k][0]) > 0 and abs(u[1] - y[k][0]) < slack}

    for poly in union:
        if abs(_area(poly)) < SPECK * SC * SC:
            continue
        poly = [tuple(p) for p in poly]
        n = len(poly)
        start = next((i for i, p in enumerate(poly) if p not in known or known[p][0][1] in (0, 1)), 0)      # 조각이 바뀌는 점에서 시작한다
        poly = poly[start:] + poly[:start + 1]
        parts, i, cur, first = [], 0, None, 0

        def close(j):
            if cur is not None:
                parts.append((full(cur), poly[first], poly[j]))

        while i < n:
            p = poly[i]
            whole = 0
            for k, t in known.get(p, ()):                    # 다른 획에 잘리지 않은 조각은 통째로 옮긴다(거의 모두 그렇다)
                if t in (0, 1):
                    c = chains[k] if t == 0 else chains[k][::-1]
                    if poly[i:i + len(c)] == c:
                        whole = len(c) - 1
                        break
            if whole:
                close(i)
                parts.append(({k: (t, 1 - t)}, p, poly[i + whole]))
                i, cur = i + whole, None
                continue
            r = edge(p, poly[i + 1])
            more = going(cur, r) if cur is not None else None
            if not more:
                close(i)
                first = i
            cur, i = more or r, i + 1
        close(n)
        if len(parts) > 1:                                   # 시작한 점이 조각의 가운데였으면 처음과 끝을 잇는다
            more = going(parts[-1][0], parts[0][0])
            if more:
                parts = [(more, parts[-1][1], parts[0][2])] + parts[1:-1]
        made = []
        for hit, p, q in parts:
            p, q = (p[0] / SC, p[1] / SC), (q[0] / SC, q[1] / SC)
            k = min(hit, key=lambda k: segs[k][1] is not None) if hit else None      # 선과 곡선이 겹치면 선으로 본다
            seg = segs[k] if hit else None
            if seg is None or seg[1] is None:
                made.append((p, None, q))
                continue
            t0, t1 = hit[k]
            a, c, b = seg
            u0, u1 = 1 - t0, 1 - t1
            m = u0 * u1, u0 * t1 + t0 * u1, t0 * t1
            made.append((p, (m[0] * a[0] + m[1] * c[0] + m[2] * b[0], m[0] * a[1] + m[1] * c[1] + m[2] * b[1]), q))
        out.append(_points(made))
    return [c[::-1] for c in out if len(c) >= 3]


def _points(made):
    """조각들 → 정수 좌표의 점 목록. 앞뒤 곡선의 한가운데에 있는 점은 숨기고, 한 직선 위에 놓인 점은 뺀다."""
    pts = []
    for i, (p, c, _) in enumerate(made):
        prev = made[i - 1]
        hide = c is not None and prev[1] is not None and abs((prev[1][0] + c[0]) / 2 - p[0]) < 0.02 and abs((prev[1][1] + c[1]) / 2 - p[1]) < 0.02
        if not hide:
            pts.append((round(p[0]), round(p[1]), True))
        if c is not None:
            pts.append((round(c[0]), round(c[1]), False))
    flat = [p for i, p in enumerate(pts) if p[:2] != pts[i - 1][:2] or p[2] != pts[i - 1][2]]
    out = []
    n = len(flat)
    for i, p in enumerate(flat):
        a, b = flat[i - 1], flat[(i + 1) % n]
        if p[2] and a[2] and b[2] and (p[0] - a[0]) * (b[1] - p[1]) == (p[1] - a[1]) * (b[0] - p[0]) and (p[0] - a[0]) * (b[0] - p[0]) + (p[1] - a[1]) * (b[1] - p[1]) >= 0:
            continue
        out.append(p)
    return out
