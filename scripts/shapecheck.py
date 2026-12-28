"""둥글린 모양의 자동 검사: 둥글린 합친 모양 R을 각진 모양 S(둥근 정도 0)와 견준다.

겹친 윤곽을 다각형 연산(pyclipper)으로 합친 뒤 본다. 둥글리기 코드의 판단(어느 모서리를 어떻게 둥글릴지)은 쓰지 않고 결과 모양만 본다.
- 덩어리 수: 늘인 획 끝이 옆 획에 닿았는가(merged: R의 덩어리가 S를 3단위 부풀린 것보다 적다),
  이어져 있던 획이 끊겼는가(split: R의 덩어리가 S를 4단위 깎은 것보다 많다).
  틈이 6단위보다 좁거나 이음이 8단위보다 가는 곳(끝과 끝이 점으로만 닿는 획)은 원래부터 붙은·떨어진 것으로 친다.
- 구멍 수: 속공간이 막히거나 새로 생겼는가(S·부풀린 S·깎은 S의 구멍 수 범위를 벗어남).
- 허용 범위 밖으로 나간 넓이(spike): R이 S를 allow만큼 부풀린 것 밖으로 나가면 가시·혹이다. 획 끝은 깎이는 만큼 밖으로 늘이므로
  allow는 그 최대 길이로 잡는다.
- 더해진 넓이·깎인 넓이: 유난히 큰 글자를 골라 눈으로 본다.
- 뾰족한 볼록 모서리(sharp_corners): R의 테두리를 따라가며, 볼록하게 꺾인 각이 짧은 길이(앞뒤 2단위)에 30° 넘게 몰린 곳을 센다.
  반지름으로는 약 7.6단위보다 작은 곡선까지 잡힌다. 대조: 사각형 4곳, 반지름 30 둥근 사각형 0곳, 십자 8곳(오목한 4곳은 안 센다),
  1단위 혹은 무시. Allo 원본은 둥근 정도 0에서 2,090곳 넘게(301자 전부), 둥근 정도 100에서 굵기 400·900은 세디유(밑이 잘린 부품) 2곳뿐이다.
  재는 방법(실측으로 정한 것):
  · 곡선은 토막 하나가 5° 넘게 꺾이지 않게 편다(고정 6토막이면 반지름 12짜리 호도 한 꼭짓점에 15°씩 몰려 뾰족하다고 나왔다).
    둥글리기 코드의 펴기 함수를 빌리지 않는다.
  · 격자는 1/128단위. 창 가장자리 ±0.5단위에 걸친 꼭짓점은 거리에 비례한 몫만 센다. 0.1단위 안에 붙은 꼭짓점은 하나로 본다.
    곡선 윤곽으로 만든 둥근 사각형을 무작위로 옮기고 돌려 재면(모서리 160개), 가장 급한 곳의 반지름이 7.4 이하면 전부 잡히고
    9.2 이상이면 1개 이하만 잡힌다(그 사이는 경계: 이론값 7.64).
  · 따라가기 전에 1.5단위 안팎의 가시를 걷어 내고(SLIVER), 폭 3단위 미만의 틈을 메운다(GAP). 한 점에서 맞닿은 획, 1~2단위 틈을 두고
    나란한 두 변의 모서리는 눈에는 이음매라 세지 않는다. 대조: 틈 2·2.5단위로 나란한 두 사각형 4곳(틈 4단위면 8곳),
    한 점에서 맞닿은 두 사각형 6곳, 위가 8단위 벌어진 V자 홈은 홈 위 두 모서리까지 6곳(2단위면 4곳), 0.5단위 못 미친 T자 획 끝 6곳.
  · 같은 모서리는 한 번만 센다(테두리를 따라 4단위 안에 잇달아 잡힌 꼭짓점은 한 묶음).
- 덜 둥근 모서리(under_rounded): S의 볼록한 모서리(25° 넘게 꺾인 곳)마다 그 자리에서 기대하는 반지름을 어림하고,
  R의 테두리가 그 둘레에서 기대의 절반보다 작은 반지름으로 꺾이는 곳을 센다. '뾰족'에는 안 걸리지만 이웃보다 눈에 띄게 각진 곳이다.
- 새로 생긴 홈(notches): R의 테두리에서 오목하게 30° 넘게 꺾인 곳 가운데, S에는 그 둘레(8단위 안)에 오목한 꺾임이 없는 곳.
  획과 획이 만나는 오목한 구석은 S에도 있으므로 세지 않는다: 둥글리기가 만든 홈(이어진 변 가운데가 패임)과
  잘록해진 이음(가려진 모서리를 깎아 구석이 옮겨 감)만 남는다.
- 옆으로 부푼 곳(bulges): 획 끝은 깎이는 만큼 앞으로(획이 뻗는 쪽으로) 늘이므로, R이 S 밖으로 나가는 곳은 끝 변 바로 앞의 띠
  (끝 변에서 양옆 변의 방향으로 내민 네모) 안이어야 한다. 'S + 띠'를 3단위 부풀린 것 밖으로 나간 조각(넓이 4단위² 이상)을 세고,
  6 · 12 · 24단위를 부풀려도 남는지로 깊이를 나눈다. 끝 변 = S에서 잇달아 있는 볼록한 모서리 둘 사이의 곧은 변(12단위 이상)으로,
  그 뒤로 잉크가 변 길이의 0.75배 넘게 이어지는 것(긴 변의 한가운데는 뒤가 얕아 끝 변이 아니다. 짧게 튀어나온 끝은 뒤에 몸통이 있어 끝 변이다).
  둥글리기 코드는 비스듬한 획 끝이 옆으로 12단위까지 나가는 것을 허용하므로(SIDE_MAX) 12단위를 넘는 것이 결함이다.
  대조(20번씩 돌려 놓고): 반원 끝 0, 앞으로 20 늘인 반원 끝 0, 머리가 양옆으로 20 · 14씩 부푼 것 2곳(깊이 12), 8씩 부푼 것 2곳(깊이 6),
  긴 변 한가운데 반지름 20 · 10 혹 1곳(깊이 12 · 6), 가로로 긴 획의 윗변에 반지름 25 혹 1곳(깊이 24),
  비스듬한 끝을 획 방향으로 30 늘인 것 0, 끝 변의 법선 쪽으로 30 늘인 것 1곳(깊이 12).
- 다른 획에 붙은 획 끝(end_nodes · attached_ends): 획 끝(윤곽 하나에서 잇달아 있는 볼록한 모서리 둘 사이의 끝 변)을 가장 가는 굵기의
  각진 윤곽에서 한 번 찾아 점 번호로 적고, 굵기마다 그 끝 변의 일부나 짝 모서리가 다른 윤곽에 덮여 있으면 '붙은 획 끝'으로 본다.
  둥글린 테두리를 보이는 쪽 옆 변에서 따라가 처음 오목하게 꺾이는 곳(다른 획과 만나는 곳) 바로 앞에서 방향을 재어, 두 옆 변과
  끝 변에 내접하는 둥근 머리라면 그 자리에서 가졌을 방향과 견준다(25° 넘게 다르면 평평 · 눌림). 만나는 곳이 꼭대기 가까이면 둥근
  머리도 끝 변과 나란하므로 곡선의 반지름으로 가른다(둥근 머리 반지름의 0.6배 미만이면 평평). 못 재는 것(옆 변을 못 찾음 ·
  옆 변에서 벌써 만남 · 오목한 꺾임 없이 이어짐)은 따로 센다.
  대조(표본 1,619자 × 굵기 9곳, 붙은 획 끝 18,852곳): 붙은 끝을 눌린 머리로 두던 엔진(c9)은 둥근 머리 8,159 · 평평 6,122 · 눌림 968,
  둥근 머리로 바꾼 엔진(c17)은 12,017 · 2,511 · 711(못 잼 2,555 · 붙는 곳 없이 둥긂 1,057은 두 엔진이 거의 같다). 눈으로 짚은
  네 곳(峵 · 調 굵기 900)은 c9에서 모두 평평, c17에서 모두 둥근 머리다. 한계: 눈으로 본 '평평' 표본 30곳 가운데 9곳은 이미 둥근
  끝이나 작은 이음 모서리였다(지나친 판정): '평평'의 수는 상한으로 읽는다.
- 밀어도 되는 자리(pushable_ends · push_zones): 둥글리기 코드는 다른 획에 붙은 획 끝의 둥근 머리가 그 획에 붙어 있도록 끝 변을
  밖으로 민다(둥근 머리 반지름의 rounding.LEAN배까지). 그런 획 끝마다 끝 변 앞의 네모(높이 = 미는 한도, 옆으로는 옆 변의
  연장선까지)를 '허용 범위 밖으로 나간 넓이'와 '옆으로 부푼 곳'의 허용 범위에 더한다. 한도보다 멀리 민 것, 옆 변의 연장선 밖으로
  부푼 것은 그대로 잡힌다. 붙은 획 끝을 찾는 기준은 attached_ends와 같고(각진 윤곽만 본다), 결과 모양은 보지 않는다.
- 획의 각진 귀퉁이(own_corners): 합친 테두리가 아니라 윤곽(획) 하나하나를 따라가며, 볼록하게 40° 넘게 꺾였고 두 변이 모두 다른 획에
  덮이지 않은 점을 찾는다. 뾰족한 모서리 검사는 폭 3단위 미만의 틈을 메우고 보므로, 귀퉁이가 건너편 획에 1단위 차이로 맞닿으면
  이음매로 보아 놓친다(鎌 굵기 900: 세로획 끝의 귀퉁이가 대각 획 위로 33단위 솟아 왼쪽 점에 닿았다). 획 끝의 둥근 머리가 좁아 몇 단위 안에서
  도는 자리도 함께 잡히므로 수는 상한으로 읽고, 걸린 글자를 눈으로 본다.
- 대조 방법: 원이 닿지 않는 모서리(reach_corners): 테두리를 따라가지 않고, 반지름 9인 원을 글자 안쪽에서 굴렸을 때 닿지 못하는
  조각을 찾는다(9만큼 깎았다가 9만큼 불린 것을 뺀 나머지 가운데 깊이 0.5 넘는 것). 뾰족한 모서리 검사가 놓치는 것이 있는지 견주는 데 쓴다.
  따라가기 전과 같이 가시를 걷고 좁은 틈을 메운 모양에서 잰다. 조각 둘레 3단위 안의 바탕(흰 곳)이 한 덩어리가 아니거나
  원이 닿는 곳이 두 군데로 갈리면 이음매(모서리 끝이 다른 획에 닿았거나 가는 목)라 따로 친다.
  대조(무작위로 옮기고 돌려 잰 값): 각진 정다각형은 꺾인 각 45° 이상이면 전부 잡히고(넓이 120° 48 · 90° 12.3 · 72° 4.3 · 60° 1.6 · 51° 0.6 · 45° 0.18단위²)
  40° 이하는 0. 둥근 사각형은 반지름 7.5 이하면 전부(넓이 7 → 1.8 · 7.5 → 0.55), 8.0 이상은 0(1,200개씩, 이론값 7.79).
  이음매 대조에서 '혼자 튀어나온 깊은 조각(넓이 1 이상)'의 수는 따라가기 검사와 같다: 한 점에서 맞닿은 두 사각형 6, 2단위 틈 4, 4단위 틈 8,
  0.5단위 못 미친 T자 6, 폭 6단위 목으로 이어진 두 사각형 8(목은 이음매로 빠진다).
  깎은 모양에 0.03~0.07단위씩 되돌아가는 접힘이 남으면 불릴 때 조각이 통째로 떨어져 나가므로(반지름 9 안팎의 모서리에서 1~3%가 잘못 잡혔다)
  불리기 전에 꼭짓점을 0.08단위 오차 안에서 솎는다.
"""
from __future__ import annotations

import math
from bisect import bisect_left, bisect_right

import pyclipper


SC = 128          # 정수 격자 배율(1/128 단위: 깎고 불리는 계산을 네 번 거쳐도 좌표 오차가 0.05단위를 넘지 않게)
ARC_TOL = SC / 32  # 불리고 깎을 때 둥근 이음의 허용 오차(격자 칸) = 1/32단위
BEND = math.radians(5.0)  # 곡선을 펼 때 토막 하나가 꺾이는 각의 한도(이보다 크면 반으로 나눈다)
CHORD = 0.75      # 이보다 짧은 토막은 더 나누지 않는다(단위)
FLAT = 0.1        # 편 선분이 곡선에서 이보다 멀어지지 않게 한다(단위). 길고 완만한 곡선은 꺾인 각이 작아도 가운데가 몇 단위씩 뜬다
SOFT = 0.5        # 창 가장자리 앞뒤 이 길이에서는 꼭짓점을 거리에 비례한 몫만 센다(토막 하나가 창에 들고 나는 데 따라 합이 튀지 않게)
SPECK = 30.0      # 이보다 작은 조각(단위²)은 덩어리·구멍으로 세지 않는다
WIN = 2.0         # 뾰족한 모서리: 꼭짓점 앞뒤로 이 길이(단위) 안에서 꺾인 각을 모은다
SHARP_DEG = 30.0  # 그 안에서 볼록하게 이만큼 넘게 꺾이면 뾰족하다(반지름 약 2·WIN ÷ 각 ≈ 7.6단위보다 작은 곡선까지 잡는다)
NEAR_DEG = 24.0   # 덜 둥근 모서리의 한도(SHARP_DEG)에 가까운 자리: 이만큼 꺾인 곳이 있으면 그 양옆 25 간격 굵기에서 한도를 넘을 수 있다(q["near"])
SLIVER = 0.75     # 폭이 이 값의 두 배보다 가는 조각(겹친 윤곽이 만드는 1단위 안팎의 가시)은 테두리를 따라가기 전에 없앤다
MICRO = 4.0       # 가시를 걷어 낸 뒤 이보다 작은 조각·구멍(단위²)은 계산 부스러기라 따라가지 않는다
GAP = 1.5         # 폭이 이 값의 두 배보다 좁은 틈(맞닿았거나 닿을 듯한 두 획 사이)은 메우고 따라간다: 그 틈 가의 모서리는 눈에는 이음매다
MERGE = 0.1       # 테두리를 따라갈 때 이보다 가까이 붙은 꼭짓점은 하나로 본다(깎고 불린 자리에 0.03단위짜리 토막이 남는다: 방향이 제멋대로라 창 가장자리에서 합을 흔든다)
JOG = 1.5         # 이 길이 안에서 볼록·오목이 잇달아 나와 상쇄되는 턱은 모서리로 치지 않는다(창을 이만큼 더 넓혀서도 본다)
REL = 0.5         # 덜 둥근 모서리: 기대 반지름의 이 비율보다 작으면 센다
K_JOINT = 0.69    # Allo 이음 모서리의 반지름 ÷ 획 두께: 기대 반지름 어림에만 쓴다


def _curve(poly, p0, c, p1):
    """2차 곡선 p0-c-p1을 꺾은선으로 편다: 토막이 BEND 넘게 꺾이거나 곡선에서 FLAT 넘게 뜨면 반으로 나눈다
    (급한 굽이는 잘게, 길고 완만한 곡선도 모양이 어긋나지 않을 만큼). CHORD보다 짧은 토막은 더 나누지 않는다."""
    stack = [(p0, c, p1, 0)]
    while stack:
        a, m, b, depth = stack.pop()
        ux, uy, vx, vy = m[0] - a[0], m[1] - a[1], b[0] - m[0], b[1] - m[1]
        lu, lv = math.hypot(ux, uy), math.hypot(vx, vy)
        bend = abs(math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)) if lu and lv else 0.0
        cx, cy = b[0] - a[0], b[1] - a[1]
        lc = math.hypot(cx, cy)
        sag = abs(ux * cy - uy * cx) / lc / 2 if lc else lu / 2      # 곡선 가운데가 현에서 뜨는 높이
        if depth >= 10 or lu + lv <= CHORD or (bend <= BEND and sag <= FLAT):
            poly.append(b)
            continue
        am, mb = ((a[0] + m[0]) / 2, (a[1] + m[1]) / 2), ((m[0] + b[0]) / 2, (m[1] + b[1]) / 2)
        mid = ((am[0] + mb[0]) / 2, (am[1] + mb[1]) / 2)
        stack.append((mid, mb, b, depth + 1))     # 뒤쪽 절반을 먼저 넣어 앞쪽부터 꺼낸다
        stack.append((a, am, mid, depth + 1))


def _flat(contour):
    """TrueType 윤곽(on/off 점) → 다각형. 연속된 off 점 사이에는 가운데 on 점이 있다.
    둥글리기 코드의 펴기와 따로 둔다(검사가 검사받는 코드에 기대지 않게)."""
    pts = list(contour)
    if not pts:
        return []
    k = next((i for i, q in enumerate(pts) if q[2]), None)
    if k is None:  # 전부 off: 첫 두 점의 가운데에서 시작
        pts = [((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2, True)] + pts[1:] + pts[:1]
    else:
        pts = pts[k:] + pts[:k]
    poly = [(pts[0][0], pts[0][1])]
    offs = []
    for q in pts[1:] + [pts[0]]:
        if not q[2]:
            offs.append((q[0], q[1]))
            continue
        for j, c in enumerate(offs):
            e = (q[0], q[1]) if j == len(offs) - 1 else ((c[0] + offs[j + 1][0]) / 2, (c[1] + offs[j + 1][1]) / 2)
            _curve(poly, poly[-1], c, e)
        if not offs:
            poly.append((q[0], q[1]))
        offs = []
    if len(poly) > 1 and poly[0] == poly[-1]:
        poly.pop()
    return poly


def _union(contours):
    paths = []
    for c in contours:
        poly = _flat(c)
        if len(poly) >= 3:
            paths.append([(round(x * SC), round(y * SC)) for x, y in poly])
    if not paths:
        return []
    pc = pyclipper.Pyclipper()
    try:
        pc.AddPaths(paths, pyclipper.PT_SUBJECT, True)
    except pyclipper.ClipperException:
        return []
    return pc.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)


def union_of(contours):
    """윤곽 목록 [[(x, y, on), …], …]을 합친 테두리(sharp_corners·under_rounded에 줄 수 있다)."""
    return _union(contours)


def _diff(a, b):
    if not a or not b:
        return a
    pc = pyclipper.Pyclipper()
    pc.AddPaths(a, pyclipper.PT_SUBJECT, True)
    pc.AddPaths(b, pyclipper.PT_CLIP, True)
    return pc.Execute(pyclipper.CT_DIFFERENCE, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)


def _area(paths):
    return sum(pyclipper.Area(p) for p in paths) / (SC * SC)


def _topo(paths):
    """(덩어리 수, 구멍 수). 합친 결과에서 바깥 윤곽은 넓이가 양수, 구멍은 음수다."""
    a = [pyclipper.Area(p) / (SC * SC) for p in paths]
    return sum(1 for v in a if v > SPECK), sum(1 for v in a if v < -SPECK)


def _open(paths, delta):
    """폭이 2·delta보다 가는 조각을 없앤다: delta만큼 깎았다가 같은 만큼 불린다(모서리는 각진 그대로 되살린다).
    깎고 불리는 계산이 남기는 격자 한두 칸짜리 부스러기(넓이 MICRO 미만의 따로 떨어진 조각·구멍)는 버린다."""
    for d in (-delta, delta):
        if not paths:
            return []
        po = pyclipper.PyclipperOffset(4.0, ARC_TOL)
        po.AddPaths(paths, pyclipper.JT_MITER, pyclipper.ET_CLOSEDPOLYGON)
        paths = po.Execute(d * SC)
    return [p for p in paths if abs(pyclipper.Area(p)) >= MICRO * SC * SC]


def _close(paths, delta):
    """폭이 2·delta보다 좁은 틈을 메운다: 반지름 delta인 원으로 불렸다가 같은 만큼 깎는다.
    한 점에서 맞닿은 두 획, 1~2단위 틈을 두고 나란한 두 변은 메워져 한 덩어리가 된다. 볼록한 모서리는 그대로 남고
    (0.03단위 안에 모인 꼭짓점들로 되살아난다), 오목한 구석은 반지름 delta로 둥글어진다.
    이음은 둥글게 한다: 뾰족하게(miter) 하면 0.1단위짜리 턱이 불릴 때 뿔이 되어 없던 모서리가 생긴다(실측: Allo 'one')."""
    for d in (delta, -delta):
        if not paths:
            return []
        po = pyclipper.PyclipperOffset(2.0, ARC_TOL)
        po.AddPaths(paths, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
        paths = po.Execute(d * SC)
    return [p for p in paths if abs(pyclipper.Area(p)) >= MICRO * SC * SC]


def fatten(paths, d):
    """합친 테두리를 d만큼 부풀린다(둥근 이음)."""
    if not paths:
        return []
    po = pyclipper.PyclipperOffset(2.0, ARC_TOL)
    po.AddPaths(paths, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
    return po.Execute(d * SC)


def apart(U, V, tol=0.25):
    """포갠 두 모양(합친 테두리)이 서로 벗어난 가장 큰 거리: 한쪽을 이만큼 살찌우면 다른 쪽을 모두 덮는다(tol까지 좁힌다).
    윤곽을 나눈 방식이 달라도 견줄 수 있다. 4제곱단위가 안 되는 조각은 계산 오차나 원본의 티끌(rounding._drop_twins)로 보고 뺀다."""
    if not U or not V:
        return 0.0 if not U and not V else float("inf")
    worst = 0.0
    for X, Y in ((U, V), (V, U)):
        def out(t):
            return any(abs(_area([q])) > 4.0 for q in _diff(X, fatten(Y, t) if t else Y))  # noqa: B023
        if not out(worst):
            continue
        lo, hi = worst, max(1.0, 2 * worst)
        while out(hi) and hi < 4096:
            lo, hi = hi, 2 * hi
        while hi - lo > tol:
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if out(mid) else (lo, mid)
        worst = hi
    return worst


class _Walk:
    """합친 테두리 하나(닫힌 다각형)를 따라가는 도구. 합친 결과는 바깥 윤곽이 반시계, 구멍이 시계 방향이라
    어느 쪽이든 잉크가 진행 방향 왼쪽이다 → 왼쪽으로 꺾이면(turn > 0) 볼록하다."""

    def __init__(self, path):
        q = []
        for x, y in path:
            p = (x / SC, y / SC)
            if not q or abs(p[0] - q[-1][0]) > MERGE or abs(p[1] - q[-1][1]) > MERGE:
                q.append(p)
        while len(q) > 1 and abs(q[0][0] - q[-1][0]) <= MERGE and abs(q[0][1] - q[-1][1]) <= MERGE:
            q.pop()
        self.q, self.n = q, len(q)
        n = self.n
        if n < 3:
            return
        self.seg, ang = [], []
        for i in range(n):
            dx, dy = q[(i + 1) % n][0] - q[i][0], q[(i + 1) % n][1] - q[i][1]
            self.seg.append(math.hypot(dx, dy))        # i → i+1
            ang.append(math.atan2(dy, dx))
        self.turn = [(ang[i] - ang[i - 1] + math.pi) % (2 * math.pi) - math.pi for i in range(n)]
        self.total = sum(self.seg)
        pos, acc = [], 0.0
        for i in range(n):
            pos.append(acc)
            acc += self.seg[i]
        # 세 바퀴치 위치와 꺾인 각의 누적 합: 임의 구간의 합을 이분 탐색으로 구한다
        self.xpos = [pos[i % n] + (i // n) * self.total for i in range(3 * n)]
        self.xcum = [0.0]
        for i in range(3 * n):
            self.xcum.append(self.xcum[-1] + self.turn[i % n])

    def turning(self, i, win):
        """꼭짓점 i 앞뒤로 테두리를 따라 win 안에서 꺾인 각의 합(부호를 살린다: 톱니는 상쇄된다).
        창 가장자리(win ± SOFT)에 걸친 꼭짓점은 거리에 비례한 몫만 센다. 몫은 위치만으로 정하므로
        바로 붙은 볼록·오목 한 쌍(턱)은 같은 몫을 받아 그대로 상쇄된다."""
        span = min(win, self.total / 4)
        soft = min(SOFT, span / 2)
        c = self.xpos[i + self.n]
        lo = bisect_left(self.xpos, c - span - soft)
        a = bisect_left(self.xpos, c - span + soft)
        b = bisect_right(self.xpos, c + span - soft)
        hi = bisect_right(self.xpos, c + span + soft)
        tot = self.xcum[b] - self.xcum[a]
        for k in list(range(lo, a)) + list(range(b, hi)):
            tot += self.turn[k % self.n] * (span + soft - abs(self.xpos[k] - c)) / (2 * soft)
        return tot

    def net(self, i, win, sign=1):
        """꼭짓점 i 둘레에서 꺾인 각: 창을 win · win + JOG/2 · win + JOG로 넓혀 본 값 가운데 0에 가장 가까운 것.
        볼록(sign=1)이면 가장 작은 값, 오목(sign=-1)이면 가장 큰 값이다. 1단위 안팎의 턱(볼록·오목이 잇달아 나오는 곳:
        가시를 걷어 낸 자리에 남는다)은 좁은 창에서는 한쪽만 보여 뾰족해 보이지만 넓힌 창에서는 상쇄된다."""
        vals = [self.turning(i, win), self.turning(i, win + JOG / 2), self.turning(i, win + JOG)]
        return min(vals) if sign > 0 else max(vals)

    def lazy(self, win, sign=1):
        """net(i, win, sign)을 필요한 꼭짓점에서만 계산해 기억해 두는 목록 꼴(값은 net과 같다)."""
        return _Net(self, win, sign)

    def reach(self, i, step, S, span, soft):
        """i에서 step 방향으로 span 밖에서 처음 만나는, soft 넘게 꺾이는 곳까지의 거리와 각(도).
        S[j]는 j 앞뒤 span(가장자리 ± SOFT) 안의 꺾임을 모은 값이라, i에서 span + SOFT 안에 있는 꼭짓점에는 i 자신의 꺾임이 새어 든다
        (곧은 변 위 2.1단위 떨어진 점이 35° 꺾인 곳으로 보였다: 삐침 끝의 뾰족한 모서리 옆). 그 구간은 건너뛴다."""
        span += min(SOFT, span / 2)
        n, d, j = self.n, 0.0, i
        for _ in range(n - 1):
            if step > 0:
                d += self.seg[j]
                j = (j + 1) % n
            else:
                j = (j - 1) % n
                d += self.seg[j]
            if d > 600:
                break
            if d > span and abs(S[j]) >= soft:
                return round(d, 1), round(math.degrees(S[j]), 1)
        return None, 0.0


class _Net:
    def __init__(self, wk, win, sign):
        self.wk, self.win, self.sign, self.memo = wk, win, sign, {}

    def __getitem__(self, i):
        v = self.memo.get(i)
        if v is None:
            v = self.memo[i] = self.wk.net(i, self.win, self.sign)
        return v


def _walks(opened):
    """가는 조각을 걷어 낸 테두리(_open의 결과)의 좁은 틈을 메운 뒤, 따라갈 길들."""
    return [wk for wk in (_Walk(p) for p in _close(opened, GAP)) if wk.n >= 3]


def sharp_corners(paths, win=WIN, min_deg=SHARP_DEG, walks=None):
    """합친 테두리를 따라가며 '볼록하고 뾰족한 모서리'를 찾는다. paths: _union()의 결과.

    꼭짓점마다 앞뒤 win(단위) 안에서 꺾인 각을 부호를 살려 더한다(곡선을 편 잔 꺾임은 조금씩만 모이고,
    1단위 안팎의 톱니는 볼록·오목이 상쇄된다). 그 합이 min_deg 이상이고 그 꼭짓점이 볼록하면 뾰족한 모서리다.
    반환 [{"x", "y", "deg", "back": (거리, 각), "fwd": (거리, 각), "at": (테두리 번호, 테두리를 따라 잰 자리, 둘레)}]: back·fwd는
    테두리를 따라 앞뒤로 처음 만나는 '15° 넘게 꺾이는 곳'까지의 거리와 그 각(음수면 오목). 못 만나면 (None, 0)."""
    out = []
    lim, soft = math.radians(min_deg), math.radians(15)
    for wi, wk in enumerate(_walks(_open(paths, SLIVER)) if walks is None else walks):
        n = wk.n
        span = min(win, wk.total / 4)
        S = wk.lazy(win)
        # 그 꼭짓점 자체가 볼록해야 한다. 세 창의 최솟값이 lim 이상이려면 첫 창부터 lim 이상이어야 하므로 그것부터 본다(값은 같다)
        hit = [k for k in range(n) if wk.turn[k] > 0 and wk.turning(k, win) >= lim and S[k] >= lim]
        if not hit:
            continue
        # 테두리를 따라 2·span 안에 잇달아 있는 것은 같은 모서리다(되살린 모서리는 0.1단위 안에 꼭짓점 여럿으로 남는다)
        groups = [[hit[0]]]
        for a, b in zip(hit, hit[1:]):
            if wk.xpos[b] - wk.xpos[a] <= 2 * span:
                groups[-1].append(b)
            else:
                groups.append([b])
        if len(groups) > 1 and wk.total - wk.xpos[hit[-1]] + wk.xpos[hit[0]] <= 2 * span:   # 닫힌 길: 끝과 처음도 잇는다
            groups[0] = groups.pop() + groups[0]
        for group in groups:
            top = max(group, key=lambda m: (S[m], wk.turn[m]))
            out.append({"x": round(wk.q[top][0], 1), "y": round(wk.q[top][1], 1), "deg": round(math.degrees(S[top]), 1),
                        "back": wk.reach(top, -1, S, span, soft), "fwd": wk.reach(top, +1, S, span, soft), "at": (wi, wk.xpos[top], wk.total)})
    return out


NICK_REACH = 5.0   # 작은 턱: 꺾인 꼭짓점 앞뒤로 테두리를 이만큼(단위) 본다
NICK_DEG = 5.0     # 〃 그 꼭짓점의 꺾임과 앞뒤의 반대쪽 꺾임이 저마다 이 각(도)을 넘어야 한다
STEP_DEG = 20.0    # 이어지는 변의 계단: 잇달아 있는 오목 · 볼록 꺾임이 저마다 이 각(도)을 넘어야 한다
STEP_LONG = 4.0    # 〃 두 꺾임 사이의 거리(단위)
STEP_REACH = 8.0   # 〃 앞뒤로 이만큼(단위) 더한 꺾임이 STEP_FLAT 안이어야 이어지는 변이다. 12°로 재면 점을 옮겨 각만 조금 달라진 계단이 빠져나간다
STEP_FLAT = 45.0   # (껭 굵기 900: 2단위 계단이 3단위가 되면서 세지 않게 되었다). 30° · 45°에서 세는 수가 같다
HOLE_TURN = 10.0   # 작은 조각 · 구멍 하나를 굽이침 몇 도로 치는가(build_allo.drop_nicks)
STEP_SHARE = 0.2   # 이어지는 변의 계단은 옆으로 어긋난 거리의 이만큼을 턱의 깊이로 친다(0.5단위 계단 = 둥근 모서리에서 깊이 0.1단위인 턱)


def _hull_gap(p, ps):
    """점 p에서 점들 ps(p를 포함한다)의 볼록 껍질 테두리까지의 거리."""
    ps, hull, best = sorted(set(ps)), [], None
    for seq in (ps, ps[::-1]):
        h = []
        for q in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        hull += h[:-1]
    for a, b in zip(hull, hull[1:] + hull[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        l2 = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2)) if l2 else 0.0
        d = math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)
        best = d if best is None or d < best else best
    return best or 0.0


def _follow(wk, i, step, reach):
    """꼭짓점 i에서 step 쪽으로 reach까지 따라간 테두리: (지나간 점들과 끝점, 볼록하게 꺾인 합, 오목하게 꺾인 합)."""
    ps, up, down, d, j = [], 0.0, 0.0, 0.0, i
    for _ in range(wk.n - 1):
        m, l = j, wk.seg[j] if step > 0 else wk.seg[j - 1]
        j = (j + step) % wk.n
        d += l
        if d > reach:
            t = 1 - (d - reach) / l
            ps.append((wk.q[m][0] + (wk.q[j][0] - wk.q[m][0]) * t, wk.q[m][1] + (wk.q[j][1] - wk.q[m][1]) * t))
            break
        ps.append(wk.q[j])
        up, down = up + max(wk.turn[j], 0.0), down + min(wk.turn[j], 0.0)
    return ps, up, down


def _stair(wk, k):
    """꼭짓점 k(오목)가 이어지는 변의 계단이면 앞뒤 변이 옆으로 어긋난 거리(아니면 0)."""
    for step in (1, -1):
        d, j = 0.0, k
        for _ in range(wk.n - 1):
            d += wk.seg[j] if step > 0 else wk.seg[j - 1]
            j = (j + step) % wk.n
            if d > STEP_LONG:
                break
            if wk.turn[j] >= math.radians(STEP_DEG):
                a, b = (k, j) if step > 0 else (j, k)
                (pa, ua, da), (pb, ub, db) = _follow(wk, a, -1, STEP_REACH), _follow(wk, b, 1, STEP_REACH)
                net = ua + da + ub + db + sum(wk.turn[(a + i) % wk.n] for i in range((b - a) % wk.n + 1))
                dx, dy = wk.q[a][0] - pa[-1][0], wk.q[a][1] - pa[-1][1]
                if abs(net) <= math.radians(STEP_FLAT) and (dx or dy):
                    return abs((wk.q[b][0] - wk.q[a][0]) * dy - (wk.q[b][1] - wk.q[a][1]) * dx) / math.hypot(dx, dy)
                break
    return 0.0


def bare_walks(R):
    """보이는 그대로의 테두리: 가는 조각을 걷어 내지도, 좁은 틈을 메우지도 않는다. R: union_of의 결과."""
    return [wk for wk in (_Walk(p) for p in R if abs(pyclipper.Area(p)) >= MICRO * SC * SC) if wk.n >= 3]


def soft_turns(wk):
    """꼭짓점마다 꺾인 각(wk.turn)에서 1단위보다 낮은 계단을 높이만큼만 남긴 것. 0.05단위 계단도 꺾인 각은 1단위 계단과 같아, 각만 더하면 다 고친 계단이 그대로 남은
    것으로 보인다(쫀 굵기 300)."""
    bend = list(wk.turn)
    for k in [k for k, s in enumerate(wk.seg) if s < 1.0]:
        j = (k + 1) % wk.n
        a, b = bend[k], bend[j]
        if a * b < 0:
            c = math.copysign(min(abs(a), abs(b)) * (1.0 - wk.seg[k]), a)
            bend[k], bend[j] = a - c, b + c
    return bend


def nicks(R, angle=False):
    """확대하면 보이는 작은 자국 [(x, y, 크기)]. R: union_of의 결과. 두 획의 겹친 변 · 곡선은 좌표를 정수로 맞추며 1단위 안팎에서 엇갈려 테두리에 계단을
    남긴다(끝 굵기 100: 둥근 모서리에 깊이 0.28단위 · 께 굵기 900: 가로획 윗변에 2.3단위). 뾰족한 모서리 검사는 볼록 · 오목이 잇달아 나오는 곳을
    상쇄해(JOG) 이것을 세지 않는다. 세 가지를 본다:
    - 둥글게 도는 테두리에 낀 것: 꺾인 꼭짓점 가운데 앞뒤 NICK_REACH 안이 모두 반대쪽으로 돌고, 셋을 더해도 그 반대쪽으로 도는(10° 넘는) 곳. 획과 획이 만나는
      구석은 앞뒤가 반대쪽으로 돌지 않아 빠진다. 크기 = 그 꼭짓점에서 둘레 테두리의 볼록 껍질까지의 거리(깊이).
    - 이어지는 변의 계단: 크기 = 옆으로 어긋난 거리 × STEP_SHARE.
    - 두 획 사이에 남은 작은 구멍(SPECK 아래): 크기 = 넓이의 제곱근 ÷ 10(4제곱단위 = 0.2).
    angle이면 꺾인 각(도. soft_turns로 잰 것. 구멍은 HOLE_TURN)도 함께 준다."""
    out, low = [], math.radians(NICK_DEG)
    for wk in bare_walks(R):
        bend = None
        for k, p in enumerate(wk.q):
            if abs(wk.turn[k]) < low:
                continue
            s = -1 if wk.turn[k] > 0 else 1   # 둘레가 도는 쪽: 1이면 볼록(오목한 턱), -1이면 오목(볼록한 턱)
            (pa, ua, da), (pb, ub, db) = _follow(wk, k, -1, NICK_REACH), _follow(wk, k, 1, NICK_REACH)
            if min((ua, ub) if s > 0 else (-da, -db)) >= low and s * (wk.turn[k] + ua + da + ub + db) >= 2 * low:
                size = _hull_gap(p, [p, *pa, *pb])
            else:
                size = _stair(wk, k) * STEP_SHARE if wk.turn[k] <= -math.radians(STEP_DEG) else 0.0
            if size:
                bend = bend or soft_turns(wk)
                out.append((p[0], p[1], size, math.degrees(abs(bend[k]))))
    out += [(x, y, math.sqrt(-a) / 10, HOLE_TURN) for x, y, a in specks(R) if a < 0]
    return out if angle else [n[:3] for n in out]


def specks(R):
    """넓이 0.2~SPECK제곱단위의 작은 조각(넓이가 양수)과 구멍(음수): [(가운데 x, 가운데 y, 넓이)]."""
    out = []
    for p in R:
        a = pyclipper.Area(p) / SC ** 2
        if 0.2 <= abs(a) < SPECK:
            out.append((sum(q[0] for q in p) / len(p) / SC, sum(q[1] for q in p) / len(p) / SC, a))
    return out


def true_walks(R, r_open=None, lost=None):
    """가짜 뿔이 없는 테두리. 가는 조각을 걷어 낸 모양을 되살릴 때(_open) 쓰는 뾰족한 이음은 0.1단위짜리 턱에서도 뿔을 낸다: 매끈한 둥근 머리에
    1.4단위짜리 뿔이 서서 35° 뾰족한 모서리로 셌다(仏 · 仔 · 仗 · 仼 굵기 100: 실제 윤곽은 0.8단위마다 3~4°씩 돈다. 2026-12-23).
    걷어 낸 모양은 원래 모양 안에만 있으므로 R과 겹치는 데까지만 남긴다. lost에 목록을 주면 걷어 낸 넓이(제곱단위)를 넣는다."""
    kept = _and(_open(R, SLIVER) if r_open is None else r_open, R)
    if lost is not None:
        lost.append((sum(map(pyclipper.Area, R)) - sum(map(pyclipper.Area, kept))) / (SC * SC))
    return _walks([p for p in kept if abs(pyclipper.Area(p)) >= MICRO * SC * SC])


def true_corners(R, win=WIN, walks=None):
    """합친 모양 R의 뾰족한 모서리(sharp_corners) 가운데 가짜 뿔이 없는 테두리에서도 잡히는 것. 잡힌 것이 있을 때만 다시 잰다."""
    found = sharp_corners(R, win=win, walks=walks)
    return _both(found, sharp_corners(R, win=win, walks=true_walks(R))) if found else found


def _both(found, again, near=3.0):
    return [a for a in found if any(math.hypot(a["x"] - b["x"], a["y"] - b["y"]) <= near for b in again)]


def under_rounded(S, R, stem, amount=1.0, walks=None, s_corners=None, near=None):
    """'덜 둥근 모서리'를 찾는다. S·R: _union() 결과(각진 모양·둥글린 모양), stem: 그 굵기의 기준 획 두께, amount: 둥근 정도 ÷ 100.

    S의 볼록한 모서리 V(25° 넘게 꺾인 곳)마다 기대 접선 길이 t = min(Allo 이음 규칙을 가는 획(stem의 절반)에 적용한 값,
    이웃 모서리까지 거리의 절반)을 어림한다. 이웃까지 거리는 S의 테두리를 따라 15° 넘게 꺾이는 다음 곳까지다
    (획 끝이면 끝 변 길이의 절반 = 내접원의 접선 길이와 같다). Allo 꼴 모서리 곡선에서 가장 작은 반지름은 약 0.5·t다.
    R의 볼록한 꼭짓점마다 가장 가까운 V를 찾고, 그 둘레가 반지름 REL × 0.5·t보다 작게 꺾여 있으면 V를 '덜 둥근 모서리'로 센다.
    t가 9.5단위보다 짧은 곳(미세한 턱, 가는 굵기의 둥근 정도 50)은 보지 않는다: 거기는 sharp_corners가 본다.
    반환 [{"x", "y", "deg"(S에서 꺾인 각), "t"(기대 접선 길이), "got"(R에서 그 창 안에 꺾인 각)}].
    near에 목록을 주면 NEAR_DEG 넘게 꺾인 꼭짓점이 있을 때 1을 넣는다."""
    if not S or not R:
        return []
    cell = 64.0
    lim, low = math.radians(SHARP_DEG), math.radians(NEAR_DEG)
    corners, grid = [], {}
    for c in (sharp_corners(S, min_deg=25.0) if s_corners is None else s_corners):
        tau = math.radians(min(c["deg"], 170.0))
        theta = math.pi - tau
        if theta <= math.pi / 2:
            fac = 0.41421356 * math.cos(theta / 2) / (1 - math.sin(theta / 2))
        else:
            fac = 1 - 0.2 * (math.degrees(theta) - 90) / 58
        room = min([v for v in (c["back"][0], c["fwd"][0]) if v is not None] or [1e9])
        t = min(K_JOINT * amount * 0.5 * stem * fac, 0.5 * room)
        if t < 9.5:   # 창이 0.6단위보다 좁아지면 격자 잡음이 섞인다
            continue
        reach = min(max(6.0, 0.5 * t) + 12.0, 0.5 * room)   # 이 모서리의 것으로 볼 거리(획 끝은 밖으로 늘어난다)
        win = REL * 0.5 * t * lim / 2                        # 이 창 안에서 30° 넘게 꺾이면 반지름 < REL × 0.5·t
        idx = len(corners)
        corners.append((c, t, reach, win))
        for cx in range(int((c["x"] - reach) // cell), int((c["x"] + reach) // cell) + 1):
            for cy in range(int((c["y"] - reach) // cell), int((c["y"] + reach) // cell) + 1):
                grid.setdefault((cx, cy), []).append(idx)
    if not corners:
        return []
    worst = {}
    for wk in (_walks(_open(R, SLIVER)) if walks is None else walks):
        for k in range(wk.n):
            if wk.turn[k] <= 0.01:
                continue
            x, y = wk.q[k]
            best, bd = None, 1e9
            for idx in grid.get((int(x // cell), int(y // cell)), ()):
                c, t, reach, win = corners[idx]
                d = math.hypot(c["x"] - x, c["y"] - y)
                if d <= reach and d < bd:
                    best, bd = idx, d
            if best is None:
                continue
            got = wk.net(k, corners[best][3])
            if near is not None and got >= low:
                near.append(1)
            if got >= lim and got > worst.get(best, 0.0):
                worst[best] = got
    return [{"x": corners[i][0]["x"], "y": corners[i][0]["y"], "deg": corners[i][0]["deg"], "t": round(corners[i][1], 1),
             "got": round(math.degrees(g), 1)} for i, g in sorted(worst.items())]


END_WIDE = 1.4     # 획 끝으로 보는 끝 변의 길이 상한 ÷ 기준 획 두께
END_SIDE = 0.5     # 획 끝으로 보려면 양옆 변이 끝 변 길이의 이 비율 넘게 곧게 이어져야 한다(반원이 들어갈 자리)
END_TURN = 12.0    # 끝의 한가운데에서 양쪽으로 이 각(도)만큼 꺾일 때까지를 '곧은 구간'으로 잰다
PAIR_TOL = 2 * WIN # 끝 변의 짝 모서리를 찾을 때의 거리 오차(단위): 한 모서리로 묶이는 꼭짓점들은 테두리를 따라 2·WIN 안에 퍼져 있을 수 있다
                   # (삐침 끝의 뾰족한 쪽 모서리는 1.7단위 떨어진 꼭짓점 둘로 갈려 있다: 1.5로 두면 그런 끝을 획 끝으로 못 본다)
END_FLAT = 0.4     # 곧은 구간 ÷ 끝 변 길이가 이보다 크면 '평평한 획 끝'이다(반원이면 약 0.2, 반지름 0.35c의 둥근 사각이면 약 0.45)


def stroke_ends(S, stem, s_corners=None):
    """각진 모양 S에서 '획 끝'을 찾는다: 테두리에서 잇달아 있는 볼록한 모서리 둘(각 60-120°) 사이의 끝 변(길이 c가 12단위 이상,
    stem × END_WIDE 이하)으로, 양옆 변이 c × END_SIDE 넘게 이어지는 것.
    반환 [(끝 변 한가운데 x, y, c, 옆 변 ÷ c)]: 옆 변 = 두 옆 변에서 다음 꺾임까지의 길이 가운데 짧은 쪽(600단위 안에 꺾임이 없으면 99).
    옆 변이 끝 변보다 길면(÷ c ≥ 1) 뚜렷한 획 끝이고, 그보다 짧으면 짧게 튀어나온 끝이나 덩어리의 한 변일 수도 있다."""
    if not S:
        return []
    cs = sharp_corners(S, min_deg=25.0) if s_corners is None else s_corners
    ends = []
    for a in cs:
        d = a["fwd"][0]
        if d is None or a["fwd"][1] <= 0 or not 60 <= a["deg"] <= 120 or not 12.0 <= d <= END_WIDE * stem:
            continue
        if a["back"][0] is not None and a["back"][0] < END_SIDE * d:
            continue
        for b in cs:
            if b is a or not 60 <= b["deg"] <= 120 or b["back"][0] is None or abs(b["back"][0] - d) > PAIR_TOL:
                continue
            # 같은 테두리에서 a 다음에 오는 모서리여야 한다: 나란한 두 가로획의 모서리 사이 거리가 우연히 획 두께와 같으면 빈 곳을 획 끝으로 셌다(한글 315곳: 눅 굵기 800)
            if b["at"][0] != a["at"][0] or abs((b["at"][1] - a["at"][1]) % a["at"][2] - d) > PAIR_TOL:
                continue
            chord = math.hypot(b["x"] - a["x"], b["y"] - a["y"])
            if min(abs(chord - d), abs(chord - b["back"][0])) > 1.0:   # 끝 변은 곧다(두 모서리 사이의 직선 거리 = 테두리를 따라 잰 거리)
                continue
            if b["fwd"][0] is not None and b["fwd"][0] < END_SIDE * d:
                continue
            side = min(99.0 if v is None else v / d for v in (a["back"][0], b["fwd"][0]))
            ends.append(((a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2, d, round(side, 2)))
            break
    return ends


def flat_ends(S, R, stem, s_corners=None, walks=None, ends=None):
    """'평평한 획 끝'을 찾는다(둥근 정도 100에서 쓴다). S·R: _union() 결과(각진 모양·둥글린 모양), stem: 그 굵기의 기준 획 두께.
    Allo는 둥근 정도 100에서 획 끝(stroke_ends)이 알약(반원)이다. R의 테두리에서 끝 변 한가운데에 가장 가까운 곳을 찾아,
    양쪽으로 END_TURN만큼 꺾일 때까지의 길이(곧은 구간)를 잰다.
    반환 [{"x", "y"(끝 변 한가운데), "c"(끝 변 길이), "flat"(곧은 구간 ÷ c), "side"(옆 변 ÷ c)}]: flat이 END_FLAT보다 큰 것만."""
    if not S or not R:
        return []
    if ends is None:
        ends = stroke_ends(S, stem, s_corners)
    if not ends:
        return []
    wks = _walks(_open(R, SLIVER)) if walks is None else walks
    cell = 48.0
    grid = {}   # 테두리 위의 점(꼭짓점과, 긴 변은 cell/2마다 한 점) → (길, 변 번호)
    for wi, wk in enumerate(wks):
        for j, (x, y) in enumerate(wk.q):
            x2, y2 = wk.q[(j + 1) % wk.n]
            m = max(1, int(wk.seg[j] // (cell / 2)) + 1)
            for i in range(m):
                px, py = x + (x2 - x) * i / m, y + (y2 - y) * i / m
                grid.setdefault((int(px // cell), int(py // cell)), set()).add((wi, j))
    lim = math.radians(END_TURN)
    out = []
    for mx, my, c, side in ends:
        reach = 0.45 * c
        best, bd = None, reach
        for gx in range(int((mx - reach) // cell) - 1, int((mx + reach) // cell) + 2):
            for gy in range(int((my - reach) // cell) - 1, int((my + reach) // cell) + 2):
                for wi, j in grid.get((gx, gy), ()):
                    wk = wks[wi]
                    (x, y), (x2, y2) = wk.q[j], wk.q[(j + 1) % wk.n]
                    L2 = (x2 - x) ** 2 + (y2 - y) ** 2
                    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((mx - x) * (x2 - x) + (my - y) * (y2 - y)) / L2))
                    dd = math.hypot(x + (x2 - x) * t - mx, y + (y2 - y) * t - my)
                    if dd < bd:
                        best, bd = (wi, j, t), dd
        if best is None:
            continue
        wk, j0, t0 = wks[best[0]], best[1], best[2]
        n, run = wk.n, 0.0
        for step in (1, -1):
            # 가장 가까운 점이 놓인 변의 남은 길이부터 세고, 꼭짓점을 지날 때마다 꺾인 각을 더한다
            run += wk.seg[j0] * ((1 - t0) if step > 0 else t0)
            j, acc, part = (j0 + 1) % n if step > 0 else j0, 0.0, 0.0
            for _ in range(n - 1):
                acc += abs(wk.turn[j])
                if acc > lim or part > 3 * c:
                    break
                seg = wk.seg[j] if step > 0 else wk.seg[(j - 1) % n]
                part += seg
                j = (j + step) % n
            run += part
        if run > END_FLAT * c:
            out.append({"x": round(mx, 1), "y": round(my, 1), "c": round(c, 1), "flat": round(run / c, 2), "side": side})
    return out


NOTCH_NEAR = 8.0   # 새로 생긴 홈: S의 오목한 꺾임이 이 거리 안에 있으면 원래 있던 구석으로 본다
PINCH = 0.25       # 각진 모양에서 이 값의 두 배보다 가까이 맞닿은 두 획은 붙은 것으로도 본다(한 점에서 맞닿은 자리는 깎고 불린 뒤
                   # 격자 한 칸 차이로 붙기도 떨어지기도 한다: 붙었을 때 생기는 양옆의 오목한 구석은 원래 있던 것이다)


def _concave(paths, win, min_deg):
    """테두리에서 오목하게 꺾인 곳 [(x, y, 꺾인 각(도, 음수))]. 이웃한 꼭짓점들은 한 묶음으로 친다."""
    out = []
    lim = -math.radians(min_deg)
    for path in paths:
        wk = _Walk(path)
        n = wk.n
        if n < 3:
            continue
        span = min(win, wk.total / 4)
        T = wk.lazy(win, -1)
        seen = set()
        for k in range(n):
            # 세 창의 최댓값이 lim 이하이려면 첫 창부터 lim 이하여야 하므로 그것부터 본다(값은 같다)
            if wk.turn[k] >= 0 or k in seen or wk.turning(k, win) > lim or T[k] > lim:
                continue
            group = [k]
            seen.add(k)
            for step in (1, -1):
                j = k
                while True:
                    nj = (j + step) % n
                    gap = wk.seg[j] if step > 0 else wk.seg[nj]
                    if nj in seen or wk.turn[nj] >= 0 or gap > 2 * span or T[nj] > lim:
                        break
                    group.append(nj)
                    seen.add(nj)
                    j = nj
            top = min(group, key=lambda m: (T[m], wk.turn[m]))
            out.append((wk.q[top][0], wk.q[top][1], math.degrees(T[top])))
    return out


def _old_concave(S, win):
    """각진 모양 S에 원래 있던 오목한 꺾임(15° 넘는 것): 가시를 걷어 낸 테두리의 것과, 맞닿은 자리(PINCH)를 붙여서 본 테두리의 것."""
    so = _open(S, SLIVER)
    return _concave(so, win, 15.0) + _concave(_close(so, PINCH), win, 15.0)


def notches(S, R, win=WIN, min_deg=SHARP_DEG, near=NOTCH_NEAR, r_open=None, s_concave=None, shift=None):
    """'새로 생긴 홈'을 찾는다. S·R: _union() 결과(각진 모양·둥글린 모양).
    R에서 오목하게 min_deg 넘게 꺾인 곳마다 S에 원래 있던 오목한 꺾임(_old_concave)까지의 거리를 재고, near보다 멀면 센다.
    shift(길이)를 주면 홈마다 '옮겨 간 구석'인지도 가린다("moved"): S에 원래 있던 오목한 꺾임 가운데 R에서는 사라진 것
    (그 near 안에 R의 오목한 꺾임이 없다)이 shift 안에 있으면, 두 획이 만나는 구석이 이 자리로 옮겨 온 것이다: 다른 획에 붙은
    획 끝을 둥근 머리로 만들면 구석이 머리의 곡선을 따라 옮겨 간다. 사라진 구석 하나는 홈 하나에만 짝짓는다(가까운 것부터).
    곧은 변이 패인 홈처럼 사라진 구석이 곁에 없는 것은 "moved"가 False다.
    반환 [{"x", "y", "deg"(음수), "d"(S의 가장 가까운 오목한 꺾임까지 거리, 없으면 None), "moved"(shift를 줬을 때만)}]"""
    if not S or not R:
        return []
    cell = 32.0
    grid = {}
    old = _old_concave(S, win) if s_concave is None else s_concave
    for x, y, _ in old:
        grid.setdefault((int(x // cell), int(y // cell)), []).append((x, y))
    if r_open is None:
        r_open = _open(R, SLIVER)
    out = []
    for x, y, deg in _concave(r_open, win, min_deg):
        best = None
        cx, cy = int(x // cell), int(y // cell)
        for gx in (cx - 1, cx, cx + 1):
            for gy in (cy - 1, cy, cy + 1):
                for px, py in grid.get((gx, gy), ()):
                    d = math.hypot(px - x, py - y)
                    if best is None or d < best:
                        best = d
        if best is None or best > near:
            out.append({"x": round(x, 1), "y": round(y, 1), "deg": round(deg, 1), "d": None if best is None else round(best, 1)})
    if shift and out:
        _mark_moved(out, old, _concave(r_open, win, 15.0), near, shift)
    return out


def _mark_moved(found, old, now, near, shift):
    """새 홈(found)마다 "moved"를 적는다: 사라진 옛 구석(old 가운데 near 안에 now가 없는 것)과 shift 안에서 하나씩 짝지어지면 True."""
    gone = []
    for x, y, _ in old:
        if any(math.hypot(x - a, y - b) <= 1.0 for a, b in gone):
            continue   # old에는 같은 구석이 두 번 들어 있다(가시를 걷어 낸 것과 맞닿은 자리를 붙여 본 것)
        if not any(math.hypot(x - a, y - b) <= near for a, b, _ in now):
            gone.append((x, y))
    pairs = sorted((math.hypot(c["x"] - x, c["y"] - y), i, j) for i, c in enumerate(found) for j, (x, y) in enumerate(gone))
    used_c, used_j = set(), set()
    for d, i, j in pairs:
        if d > shift:
            break
        if i not in used_c and j not in used_j:
            used_c.add(i)
            used_j.add(j)
    for i, c in enumerate(found):
        c["moved"] = i in used_c


# ── 대조 방법: 원이 닿지 않는 모서리 ──
REACH_R = 9.0      # 굴리는 원의 반지름(단위). 직각 모서리는 반지름이 7.8보다 작으면 잡힌다
REACH_T = 0.5      # 원이 닿는 곳에서 이 깊이 넘게 남은 조각만 센다(불리고 깎는 계산이 남기는 0.1단위 안팎의 실 같은 조각을 거른다)
REACH_THIN = 0.08  # 깎은 모양의 꼭짓점을 이 오차 안에서 솎는다(되돌아가는 잔 접힘을 없앤다)
REACH_NEAR = 3.0   # 조각 둘레 이 거리 안의 바탕이 한 덩어리가 아니면 이음매다
REACH_DUST = 0.05  # 이보다 작은 조각(단위²)은 버린다
REACH_MIN = 1.0    # '깊은 조각'의 넓이 하한(단위²): 각진 60° 모서리가 1.6, 반지름 7의 직각 모서리가 1.8이다


def _and(a, b):
    if not a or not b:
        return []
    pc = pyclipper.Pyclipper()
    pc.AddPaths(a, pyclipper.PT_SUBJECT, True)
    pc.AddPaths(b, pyclipper.PT_CLIP, True)
    return pc.Execute(pyclipper.CT_INTERSECTION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)


def _dp(pts, tol2, keep, a, b):
    """꺾은선 pts[a..b]에서 현으로부터 tol 넘게 떨어진 꼭짓점만 남긴다(Douglas-Peucker, 재귀 없이)."""
    stack = [(a, b)]
    while stack:
        i, j = stack.pop()
        if j - i < 2:
            continue
        (x0, y0), (x1, y1) = pts[i], pts[j]
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        far, at = -1.0, i
        for k in range(i + 1, j):
            px, py = pts[k][0] - x0, pts[k][1] - y0
            if L2:
                u = min(1.0, max(0.0, (px * dx + py * dy) / L2))
                ex, ey = px - u * dx, py - u * dy
            else:
                ex, ey = px, py
            d2 = ex * ex + ey * ey
            if d2 > far:
                far, at = d2, k
        if far > tol2:
            keep[at] = True
            stack.append((i, at))
            stack.append((at, j))


def _thin(path, tol):
    """닫힌 다각형(격자 좌표)의 꼭짓점을 솎는다: tol 안에 붙은 꼭짓점을 하나로 하고, 솎은 뒤의 변이 원래 꺾은선에서 tol 넘게 벗어나지 않게 한다."""
    q = []
    for v in path:
        if not q or abs(v[0] - q[-1][0]) > tol or abs(v[1] - q[-1][1]) > tol:
            q.append(v)
    while len(q) > 1 and abs(q[0][0] - q[-1][0]) <= tol and abs(q[0][1] - q[-1][1]) <= tol:
        q.pop()
    n = len(q)
    if n < 8:
        return q
    i0 = min(range(n), key=lambda k: q[k])
    pts = q[i0:] + q[:i0]
    i1 = max(range(n), key=lambda k: (pts[k][0] - pts[0][0]) ** 2 + (pts[k][1] - pts[0][1]) ** 2)
    pts = pts + [pts[0]]
    keep = [False] * (n + 1)
    keep[0] = keep[i1] = keep[n] = True
    _dp(pts, tol * tol, keep, 0, i1)
    _dp(pts, tol * tol, keep, i1, n)
    return [pts[k] for k in range(n) if keep[k]]


def _centroid(p):
    """다각형(격자 좌표)의 무게중심과 넓이(단위)."""
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]):
        k = x0 * y1 - x1 * y0
        a += k
        cx += (x0 + x1) * k
        cy += (y0 + y1) * k
    if not a:
        return p[0][0] / SC, p[0][1] / SC, 0.0
    return cx / (3 * a) / SC, cy / (3 * a) / SC, abs(a) / 2 / SC ** 2


def unreachable(paths, r=REACH_R, t=REACH_T):
    """반지름 r인 원을 모양 안쪽에서 굴렸을 때 닿지 못하는 조각들 [{x, y, a, seam}]: 가운데 자리, 넓이(단위²), 이음매인가.
    paths: union_of()의 결과. r만큼 깎았다가(둥근 이음) r만큼 불리면 '원이 닿는 곳'이고, 그것을 t만큼 부풀려도 덮이지 않는 조각만 센다.
    seam: 조각 둘레 REACH_NEAR 안의 바탕이 한 덩어리가 아니거나, 조각에 맞닿은 '원이 닿는 곳'이 한 군데가 아니다."""
    core = [q for q in (_thin(q, REACH_THIN * SC) for q in fatten(paths, -r)) if len(q) >= 3]
    reach = fatten(core, r)
    rest = _diff(paths, fatten(reach, t)) if reach else paths
    out = []
    for p in rest:
        if pyclipper.Area(p) <= 0:
            continue
        x, y, a = _centroid(p)
        if a < REACH_DUST:
            continue
        white = [q for q in _diff(fatten([p], REACH_NEAR), paths) if pyclipper.Area(q) > 0.3 * SC * SC]
        strips = [q for q in _and(fatten([p], t + 0.3), reach) if pyclipper.Area(q) > 0.01 * SC * SC]
        out.append({"x": round(x, 1), "y": round(y, 1), "a": round(a, 2), "seam": len(white) != 1 or len(strips) != 1})
    return out


def reach_corners(R, amount=1.0):
    """둥근 모양 R(union_of의 결과)에서 원이 닿지 않는 조각들. 뾰족한 모서리 검사와 같은 채비(가시를 걷고 좁은 틈을 메움)를 한 모양에서 잰다.
    amount: 둥근 정도 ÷ 100: 원의 반지름을 그만큼 줄인다."""
    return unreachable(_close(_open(R, SLIVER), GAP), REACH_R * amount)


# ── 옆으로 부푼 곳(혹·곤봉 모양) ──
BULGE = 3.0        # 획 끝 앞쪽 띠 밖으로 이만큼(단위) 넘게 나간 것만 본다
BULGE_MIN = 4.0    # 조각 넓이 하한(단위²)
BULGE_TIERS = (6.0, 12.0, 24.0)   # 나간 깊이의 단계. 둥글리기 코드는 비스듬한 획 끝이 옆으로 12단위까지 나가는 것을 허용한다(rounding.SIDE_MAX)
TAN = 4.0          # 모서리에서 변의 방향을 재는 길이(단위)
END_BODY = 0.75    # 끝 변으로 보려면 그 뒤로 잉크가 끝 변 길이의 이 비율 넘게 이어져야 한다(둥글리기 코드의 BODY와 같은 뜻)


def _dir(wk, k, step):
    """꼭짓점 k에서 step(+1 앞, −1 뒤) 쪽으로 테두리를 따라 TAN만큼 간 점까지의 단위 벡터(k → 그 점). 1.5단위 넘게 간 뒤 15° 넘는 꺾임을 만나면 거기서 멈춘다."""
    n, d, j = wk.n, 0.0, k
    lim = math.radians(15)
    for _ in range(n - 1):
        nj = (j + step) % n
        d += wk.seg[j] if step > 0 else wk.seg[nj]
        j = nj
        if d >= TAN or (d > 1.5 and abs(wk.turn[j]) > lim):   # 모서리가 0.5단위 안의 꼭짓점 둘로 갈린 곳에서는 바로 옆 꼭짓점에서 멈추지 않는다
            break
    dx, dy = wk.q[j][0] - wk.q[k][0], wk.q[j][1] - wk.q[k][1]
    L = math.hypot(dx, dy)
    return (dx / L, dy / L) if L else (0.0, 0.0)


def _convex(wk, lim):
    """길 wk에서 볼록하게 lim 넘게 꺾인 모서리의 꼭짓점 번호(테두리 순서). 4단위 안에 잇달아 잡힌 것은 한 묶음(가장 크게 꺾인 것)."""
    hit = [k for k in range(wk.n) if wk.turn[k] > 0 and wk.turning(k, WIN) >= lim]
    if not hit:
        return []
    span = min(WIN, wk.total / 4)
    groups = [[hit[0]]]
    for a, b in zip(hit, hit[1:]):
        if wk.xpos[b] - wk.xpos[a] <= 2 * span:
            groups[-1].append(b)
        else:
            groups.append([b])
    if len(groups) > 1 and wk.total - wk.xpos[hit[-1]] + wk.xpos[hit[0]] <= 2 * span:
        groups[0] = groups.pop() + groups[0]
    return [max(g, key=lambda m: wk.turn[m]) for g in groups]


HOLLOW = 0.16      # 획 끝의 끝 변이 안으로 파인 깊이의 한도(끝 변 길이에 대한 비율). 바탕 글꼴의 갈고리 · 삐침 끝은 가운데가 파여 있고, 둥글릴 때는
                   # 곧게 편다(둥근 붓의 끝은 파이지 않는다): 거기까지 메운 것은 부푼 것이 아니다


def end_strips(Sp, stem, length):
    """각진 모양의 끝 변(잇달아 있는 볼록한 모서리 둘 사이의 곧은 변, 길이 12단위 이상, 뒤로 잉크가 그 길이의 END_BODY 넘게 이어진다)마다
    그 앞쪽 띠(끝 변에서 양옆 변의 방향으로 length만큼 내민 네모)를 만든다. 짧게 튀어나온 끝도 뒤에 몸통이 있으면 끝 변이다.
    끝 변이 안으로 파였으면(HOLLOW) 파인 자리도 띠에 든다."""
    lim = math.radians(25)
    strips = []
    for p in _open(Sp, SLIVER):     # 글꼴의 각진 마스터에는 모서리마다 0.5단위짜리 되돌아가는 가시가 있다(접어 둔 곡선 점의 반올림): 걷어 내고 본다
        wk = _Walk(p)
        if wk.n < 3:
            continue
        cs = _convex(wk, lim)
        m = len(cs)
        for i in range(m):
            a, b = cs[i], cs[(i + 1) % m]
            if a == b:
                continue
            d = (wk.xpos[b] - wk.xpos[a]) % wk.total
            if d < 12.0:
                continue
            chord = math.hypot(wk.q[b][0] - wk.q[a][0], wk.q[b][1] - wk.q[a][1])
            if chord < 0.97 * d:            # 사이가 굽었으면 끝 변이 아니다
                continue
            # 끝 변 뒤로(양옆 변이 이어지는 쪽으로) 잉크가 끝 변 길이의 END_BODY 넘게 이어져야 획 끝이다(긴 변의 한가운데는 뒤가 얕다).
            # 끝 변 한가운데에서 몸통 쪽으로 낸 가는 네모가 S 안인지 본다
            A, Bq = wk.q[a], wk.q[b]
            ua = _dir(wk, a, -1)            # a에서 뒤쪽(옆 변)으로 가는 방향 → 앞쪽은 그 반대
            ub = _dir(wk, b, +1)
            bx, by = ua[0] + ub[0], ua[1] + ub[1]
            bl = math.hypot(bx, by)
            if bl < 0.5:                    # 두 옆 변이 서로 반대쪽으로 간다: 획 끝이 아니다
                continue
            bx, by = bx / bl, by / bl
            mx, my, h, dep = (A[0] + Bq[0]) / 2, (A[1] + Bq[1]) / 2, 0.1 * chord, END_BODY * chord
            probe = [(round((mx - sx * h * by + bx * t) * SC), round((my + sx * h * bx + by * t) * SC)) for sx, t in ((-1, dep / 3), (1, dep / 3), (1, dep), (-1, dep))]   # 비스듬한 끝 변에 네모의 모서리가 걸리지 않게 앞 1/3은 뺀다
            if abs(pyclipper.Area(probe)) < SC * SC or _area(_and([probe], Sp)) < 0.95 * abs(pyclipper.Area(probe)) / (SC * SC):
                continue
            in_ = HOLLOW * chord            # 끝 변이 안으로 파인 자리: 두 모서리를 이은 선까지는 메워도 된다(옆 변 사이의 제 잉크라 그 밖에는 더하는 것이 없다)
            quad = [(A[0] + ua[0] * in_, A[1] + ua[1] * in_), (A[0] - ua[0] * length, A[1] - ua[1] * length),
                    (Bq[0] - ub[0] * length, Bq[1] - ub[1] * length), (Bq[0] + ub[0] * in_, Bq[1] + ub[1] * in_)]
            path = [(round(x * SC), round(y * SC)) for x, y in quad]
            strips += [q for q in pyclipper.SimplifyPolygon(path, pyclipper.PFT_NONZERO) if abs(pyclipper.Area(q)) > SC * SC]
    return [q if pyclipper.Area(q) > 0 else q[::-1] for q in strips]


def _join(paths):
    pc = pyclipper.Pyclipper()
    pc.AddPaths(paths, pyclipper.PT_SUBJECT, True)
    return pc.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)


def bulges(Sp, Rp, stem, allow, cache=None, zones=None):
    """옆으로 부푼 곳(혹·곤봉 모양). [{x, y, a, d}]: 띠 밖으로 나간 조각마다 가운데 자리, 넓이(단위²), 나간 깊이의 단계(BULGE 또는 BULGE_TIERS 가운데 넘은 가장 큰 값).
    zones(push_zones의 결과): 다른 획에 붙은 획 끝을 앞으로 밀어도 되는 자리: 띠와 같이 다룬다(각진 테두리에는 붙은 획 끝의 끝 변이
    온전히 드러나 있지 않아 띠가 생기지 않는다). cache를 쓰면 같은 S에는 늘 같은 zones를 줘야 한다."""
    if not Sp or not Rp:
        return []
    key = ("bulge", allow, bool(zones))
    if cache is None or key not in cache:
        base = _join(Sp + end_strips(Sp, stem, allow + 2 * BULGE) + list(zones or ()))
        po = pyclipper.PyclipperOffset(2.0, ARC_TOL)
        po.AddPaths(base, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
        val = (po, {BULGE: po.Execute(BULGE * SC)})
        if cache is not None:
            cache[key] = val
    else:
        val = cache[key]
    po, fat = val
    out = []
    for p in _diff(Rp, fat[BULGE]):
        if pyclipper.Area(p) <= 0:
            continue
        x, y, a = _centroid(p)
        if a < BULGE_MIN:
            continue
        depth = BULGE
        for d in BULGE_TIERS:
            if d not in fat:
                fat[d] = po.Execute(d * SC)
            if _area(_diff([p], fat[d])) < 0.5:
                break
            depth = d
        out.append({"x": round(x, 1), "y": round(y, 1), "a": round(a, 1), "d": depth})
    return out



def topology(S, R):
    """합친 테두리 둘(각진 S, 둥근 R)의 구조만 견준다: 획이 붙음·끊김·구멍 수 변화(compare_unions의 그 부분과 같은 판정)."""
    out = {"topo_s": _topo(S), "topo_r": _topo(R), "merged": 0, "split": 0, "holes": 0}
    if S and R:
        po = pyclipper.PyclipperOffset(2.0, ARC_TOL)
        po.AddPaths(S, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
        fat, thin = _topo(po.Execute(3 * SC)), _topo(po.Execute(-4 * SC))
        (cr, hr), (cs, hs) = out["topo_r"], out["topo_s"]
        out["merged"] = max(0, fat[0] - cr)
        out["split"] = max(0, cr - thin[0])
        lo, hi = min(hs, fat[1], thin[1]), max(hs, fat[1], thin[1])
        out["holes"] = (hr < lo) * (lo - hr) + (hr > hi) * (hr - hi)
    return out


# ── 다른 획에 붙은 획 끝이 둥근가 ──
ATT_TOL = 25.0     # 붙는 곳 앞에서 테두리의 방향이 둥근 머리의 방향과 이만큼(도) 넘게 다르면 둥근 머리가 아니다
ATT_BACK = 3.0     # 붙는 곳(오목한 꺾임) 앞 이 길이(단위)에서 방향을 잰다
ATT_CONC = 20.0    # 붙는 곳: 앞뒤 2단위 안에서 오목하게 이만큼(도) 넘게 꺾이는 곳
ATT_OUT = 0.7      # 덮였는지 볼 때 끝 변에서 밖으로 나가 보는 거리(단위)
ATT_PAST = 6.0     # 모서리가 다른 획에 닿아 있는지 볼 때 끝 변을 모서리 너머로 늘여 보는 길이(단위): 1~2단위 삐져나온 모서리도 닿은 것으로 본다
ATT_VIS = 4.0      # 보이는 끝 변이 이보다 짧으면(단위) 보지 않는다
ATT_N = 16         # 끝 변을 나눠 보는 수
ATT_NODE = 2.5     # 점 번호로 적어 둔 모서리를 그 굵기의 테두리에서 다시 찾을 때의 거리 한도(단위)
ATT_RAD = 0.6      # 붙는 곳이 꼭대기 가까이일 때: 보이는 곡선의 반지름 ÷ 둥근 머리의 반지름이 이보다 작으면 평평한 끝이다


def _wn(poly, x, y):
    """다각형에 대한 점의 감김수."""
    wn = 0
    x0, y0 = poly[-1]
    for x1, y1 in poly:
        if y0 <= y:
            if y1 > y and (x1 - x0) * (y - y0) - (x - x0) * (y1 - y0) > 0:
                wn += 1
        elif y1 <= y and (x1 - x0) * (y - y0) - (x - x0) * (y1 - y0) < 0:
            wn -= 1
        x0, y0 = x1, y1
    return wn


def _sarea(poly):
    return sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly))) / 2


def _along(wk, k, step, dist):
    """꼭짓점 k에서 step 쪽으로 테두리를 따라 dist만큼 간 곳의 (점, 그 선분의 진행 방향(앞쪽) 단위 벡터)."""
    n, j, left = wk.n, k, dist
    for _ in range(n):
        i = j if step > 0 else (j - 1) % n          # 지나갈 선분(i → i+1)
        L = wk.seg[i]
        (x1, y1), (x2, y2) = wk.q[i], wk.q[(i + 1) % n]
        if L >= left and L > 0:
            f = left / L if step > 0 else 1 - left / L
            return (x1 + (x2 - x1) * f, y1 + (y2 - y1) * f), ((x2 - x1) / L, (y2 - y1) / L)
        left -= L
        j = (j + step) % n
    return wk.q[k], (0.0, 0.0)


def _own_walks(poly):
    """윤곽 하나(편 다각형)를 따라갈 길들과 그 모서리 [(길, 볼록한 모서리 목록)]: 겹친 획 윤곽에서는 윤곽 하나가 획 하나다."""
    path = [(round(x * SC), round(y * SC)) for x, y in poly]
    if len(path) < 3:
        return []
    wks = [wk for wk in (_Walk(p) for p in _open(_join([path]), SLIVER) if pyclipper.Area(p) > 0) if wk.n >= 3]
    return [(wk, sharp_corners([], min_deg=25.0, walks=[wk])) for wk in wks]


EAR_RUN = 0.5      # 귀가 달린 획 끝: 한쪽 옆 변이 끝 변 길이의 이 비율 안에서 오목하게 꺾이고,
EAR_IN = 1 / 3     # 그 꺾인 곳이 획 안쪽으로 2단위 이상 · 끝 변 길이의 이 비율 이하로 들어와 있고,
EAR_DEG = 25.0     # 거기서부터 테두리가 반대쪽 옆 변과 이 각도 안으로 나란히(끝 변 길이 × END_SIDE 넘게) 이어진다
EAR_WIDE = 2.0     # 귀가 달린 획 끝의 끝 변 상한 ÷ 기준 획 두께(瓜 · 爪 · 斤의 삐침 머리는 가장 가는 굵기에서 1.5-1.6배다: 실측)


def _vertex(wk, x, y):
    return min(range(wk.n), key=lambda k: (wk.q[k][0] - x) ** 2 + (wk.q[k][1] - y) ** 2)


def _ear(wk, k, step, d, inx, iny, other):
    """모서리 k(끝 변의 한쪽 모서리)에서 step 쪽 옆 변이 '귀'인가. 귀 = 다른 획의 변에 맞춰 깎아 낸 옆 변: 모서리에서 곧(EAR_RUN × d 안)
    획 안쪽으로(inx, iny: 끝 변을 따라 짝 모서리 쪽) 2단위 이상 · EAR_IN × d 이하 들어와 오목하게 꺾이고, 거기서부터 반대쪽 옆 변이
    몸통 쪽으로 가는 방향(other)과 EAR_DEG 안으로 나란히 END_SIDE × d 넘게 곧게 이어진다."""
    n, run, j = wk.n, 0.0, k
    conc = math.radians(15)
    for _ in range(n - 1):
        nj = (j + step) % n
        run += wk.seg[j] if step > 0 else wk.seg[nj]
        j = nj
        if run > EAR_RUN * d:
            return False
        lat = (wk.q[j][0] - wk.q[k][0]) * inx + (wk.q[j][1] - wk.q[k][1]) * iny
        if lat < -2.0 or lat > EAR_IN * d:
            return False
        if run >= 4.0 and wk.turning(j, 2.0) <= -conc:
            if lat < 2.0:
                return False
            P, _ = _along(wk, j, step, END_SIDE * d)
            cx, cy = P[0] - wk.q[j][0], P[1] - wk.q[j][1]
            L = math.hypot(cx, cy)
            return L >= 0.95 * END_SIDE * d and (cx * other[0] + cy * other[1]) / L >= math.cos(math.radians(EAR_DEG))
    return False


def _eared(wk, a, b, short_a, short_b):
    """끝 변의 두 모서리 a · b(sharp_corners의 기록, 테두리 순서) 가운데 옆 변이 짧은 쪽이 귀인가. 귀인 쪽("a" · "b" · "ab")을, 아니면 None을 돌려준다."""
    ka, kb = _vertex(wk, a["x"], a["y"]), _vertex(wk, b["x"], b["y"])
    P, Q = wk.q[ka], wk.q[kb]
    d = math.hypot(Q[0] - P[0], Q[1] - P[1])
    if d < 12.0:
        return None
    ex, ey = (Q[0] - P[0]) / d, (Q[1] - P[1]) / d
    ua, ub = _dir(wk, ka, -1), _dir(wk, kb, +1)
    got = ""
    if short_a:
        if short_b or not _ear(wk, ka, -1, d, ex, ey, ub):
            return None
        got += "a"
    if short_b:
        if short_a or not _ear(wk, kb, +1, d, -ex, -ey, ua):
            return None
        got += "b"
    return got or None


def _end_sum(wk, a, b, bent):
    """끝 변의 두 모서리 a · b(테두리 순서)에서 테두리가 도는 각의 합(도): 곧은 획의 끝이면 180°다. 끝 변이 굽은 획은 모서리에서 잰 각에 끝 변이
    굽은 만큼이 더해진다(留의 刀 삐침, 굵기 100: 82.5° + 133.8° = 216°). bent면 끝 변을 두 모서리를 이은 곧은 선으로 보고도 재어 180°에
    가까운 쪽을 쓴다."""
    s = a["deg"] + b["deg"]
    if not bent:
        return s
    ka, kb = _vertex(wk, a["x"], a["y"]), _vertex(wk, b["x"], b["y"])
    (px, py), (qx, qy) = wk.q[ka], wk.q[kb]
    ua, ub = _dir(wk, ka, -1), _dir(wk, kb, +1)
    turn = lambda ax, ay, bx, by: math.degrees(math.atan2(ax * by - ay * bx, ax * bx + ay * by))
    return min((s, turn(-ua[0], -ua[1], qx - px, qy - py) + turn(qx - px, qy - py, *ub)), key=lambda v: abs(v - 180))


def end_nodes(contours, stem, bent=False):
    """획 끝을 점 번호로 적는다: [(윤곽 번호, 끝 변의 두 꼭짓점의 점 번호 a, b)]: a → b가 잉크를 왼쪽에 두고 도는 순서.
    bent면 끝 변이 굽은 획 끝도 적는다(_end_sum): 밀어도 되는 자리(pushable_ends)를 찾을 때 쓴다. 붙은 끝이 둥근지 재는 식(attached_ends)은
    곧은 끝 변을 전제로 하므로 굽은 끝을 넣지 않는다.
    contours: 각진 윤곽 [[(x, y, on), …], …] (글꼴의 윤곽 순서·방향 그대로: 바깥 윤곽이 시계 방향). 가장 가는 굵기에서 한 번 찾아
    다른 굵기에서도 같은 점 번호로 쓴다(attached_ends). 굵기마다 꼴로 다시 찾으면 굵은 굵기의 짧은 획에서 긴 옆 변이 끝 변으로 잡힌다.
    획 끝 = 윤곽 하나의 테두리에서 잇달아 있는 볼록한 모서리 둘(각 25-160°, 합 150-215°) 사이의 끝 변(12단위 이상, 획 두께가
    stem × END_WIDE 이하)으로, 양옆 변이 끝 변보다 길게 이어지는 것."""
    out = []
    for ci, c in enumerate(contours):
        poly = _flat(c)
        if len(poly) < 3 or _sarea(poly) >= 0:      # 속공간(반시계 방향)은 획이 아니다
            continue
        on = [(i, q[0], q[1]) for i, q in enumerate(c) if q[2]]

        def node(x, y):
            i, d = min(((i, math.hypot(px - x, py - y)) for i, px, py in on), key=lambda v: v[1], default=(None, 0.0))
            return i if d <= ATT_NODE else None

        for wk, cs in _own_walks(poly):
            for a in cs:
                d = a["fwd"][0]
                if d is None or a["fwd"][1] <= 0 or not 25 <= a["deg"] <= 160 or d < 12.0:
                    continue
                short_a = a["back"][0] is not None and a["back"][0] < d
                for b in cs:
                    if b is a or not 25 <= b["deg"] <= 160 or b["back"][0] is None or abs(b["back"][0] - d) > PAIR_TOL:
                        continue
                    chord = math.hypot(b["x"] - a["x"], b["y"] - a["y"])
                    if min(abs(chord - d), abs(chord - b["back"][0])) > max(1.0, 0.03 * d):
                        continue
                    short_b = b["fwd"][0] is not None and b["fwd"][0] < d
                    if (short_a and short_b) or (not (short_a or short_b) and not 150 <= _end_sum(wk, a, b, bent) <= 215):
                        break
                    thick = chord * 0.5 * (math.sin(math.radians(a["deg"])) + math.sin(math.radians(b["deg"])))
                    ok = 8 <= thick <= END_WIDE * stem
                    if short_a or short_b:
                        # 옆 변이 끝 변보다 짧다: 그 옆 변이 귀(다른 획의 변에 맞춰 깎아 낸 옆 변)일 때만 획 끝이다: 귀가 달린 획 끝
                        ok = 8 <= thick <= EAR_WIDE * stem and _eared(wk, a, b, short_a, short_b) is not None
                    if ok:
                        ia, ib = node(a["x"], a["y"]), node(b["x"], b["y"])
                        if ia is not None and ib is not None and ia != ib:
                            out.append((ci, ia, ib))
                    break
    return out


def _end_geom(own, A, B, bent=False):
    """윤곽의 길들(own: _own_walks의 결과)에서 두 점 A·B(획 끝의 두 모서리, 테두리 순서) 자리의 모서리를 찾아 끝 변의 꼴을 잰다(bent는 _end_sum).
    그 굵기에서 획 끝 꼴이 아니면(모서리가 묻혔거나 쐐기가 됐다) None."""
    for wk, cs in own:
        got = []
        for P in (A, B):
            c = min(cs, key=lambda c: (c["x"] - P[0]) ** 2 + (c["y"] - P[1]) ** 2, default=None)
            got.append(c if c is not None and math.hypot(c["x"] - P[0], c["y"] - P[1]) <= ATT_NODE else None)
        a, b = got
        if a is None or b is None or a is b:
            continue
        ka, kb = (min(range(wk.n), key=lambda k: (wk.q[k][0] - c["x"]) ** 2 + (wk.q[k][1] - c["y"]) ** 2) for c in (a, b))
        P, Q = wk.q[ka], wk.q[kb]
        d = math.hypot(Q[0] - P[0], Q[1] - P[1])
        if d < 12.0 or not (25 <= a["deg"] <= 160 and 25 <= b["deg"] <= 160 and 150 <= _end_sum(wk, a, b, bent) <= 215):
            return None
        sa, sb = 600.0 if a["back"][0] is None else a["back"][0], 600.0 if b["fwd"][0] is None else b["fwd"][0]
        ua, ub, ta, tb = _dir(wk, ka, -1), _dir(wk, kb, +1), math.radians(a["deg"]), math.radians(b["deg"])
        ear = _eared(wk, a, b, sa < d, sb < d) if (sa < d) != (sb < d) else None
        if ear == "b":       # 귀 쪽은 민 자리 · 둥근 머리의 꼴을 잴 때 반대쪽 옆 변과 나란한 변으로 본다(귀는 다른 획 속에 묻혀 있다)
            ub, tb = ua, math.pi - ta
        elif ear == "a":
            ua, ta = ub, math.pi - tb
        # 굽은 끝 변이 현(두 모서리를 이은 곧은 선) 밖으로 나온 높이
        span = (kb - ka) % wk.n
        eh = max([0.0] + [((wk.q[(ka + s) % wk.n][0] - P[0]) * (Q[1] - P[1]) - (wk.q[(ka + s) % wk.n][1] - P[1]) * (Q[0] - P[0])) / d
                          for s in range(1, span)]) if span <= wk.n // 2 else 0.0
        return {"a": P, "b": Q, "d": d, "ta": ta, "tb": tb, "eh": eh, "ear": ear,
                "ua": ua, "ub": ub,
                # 옆 변 위의 출발점들(모서리에서 옆 변을 따라 간 곳과 거기서의 진행 방향): 굽은 획은 옆 변도 굽어 있다
                "pa": [_along(wk, ka, -1, min(0.9 * sa, f * d, 0.2 * wk.total)) for f in (1.5, 1.0, 0.6)],
                "pb": [_along(wk, kb, +1, min(0.9 * sb, f * d, 0.2 * wk.total)) for f in (1.5, 1.0, 0.6)]}
    return None


def _seg_grid(wks, cell):
    grid = {}
    for wi, wk in enumerate(wks):
        for j, (x, y) in enumerate(wk.q):
            x2, y2 = wk.q[(j + 1) % wk.n]
            m = max(1, int(wk.seg[j] // (cell / 2)) + 1)
            for i in range(m + 1):
                px, py = x + (x2 - x) * i / m, y + (y2 - y) * i / m
                grid.setdefault((int(px // cell), int(py // cell)), set()).add((wi, j))
    return grid


def _seg_near(grid, wks, cell, x, y, reach, tx, ty):
    """(x, y)에서 reach 안의 가장 가까운 테두리 선분(진행 방향이 (tx, ty)와 45° 안인 것). 반환 (길, 선분 번호, 매개변수) 또는 None."""
    best, bd = None, reach
    for gx in range(int((x - reach) // cell), int((x + reach) // cell) + 1):
        for gy in range(int((y - reach) // cell), int((y + reach) // cell) + 1):
            for wi, j in grid.get((gx, gy), ()):
                wk = wks[wi]
                (x1, y1), (x2, y2) = wk.q[j], wk.q[(j + 1) % wk.n]
                L2 = (x2 - x1) ** 2 + (y2 - y1) ** 2
                if L2 == 0 or (x2 - x1) * tx + (y2 - y1) * ty < 0.7 * math.sqrt(L2):
                    continue
                t = max(0.0, min(1.0, ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / L2))
                dd = math.hypot(x1 + (x2 - x1) * t - x, y1 + (y2 - y1) * t - y)
                if dd < bd:
                    best, bd = (wi, j, t), dd
    return best


def _coverer(polys, boxes):
    """covered(i, x, y): 점 (x, y)가 윤곽 i가 아닌 다른 윤곽의 잉크에 덮여 있는가."""
    n = len(polys)

    def covered(i, x, y):
        w = 0
        for j in range(n):
            b = boxes[j]
            if j != i and b is not None and b[0] <= x <= b[2] and b[1] <= y <= b[3]:
                w += _wn(polys[j], x, y)
        return w != 0
    return covered


OWN_DEG = 40.0            # 획의 각진 귀퉁이: 앞뒤 OWN_NEAR 안에서 볼록하게 꺾인 각의 하한(도)
OWN_NEAR = 6.0            # 〃 꺾인 각을 재는 길이(단위)
OWN_SIDE = (6.0, 20.0)    # 〃 귀퉁이에서 이만큼(단위) 간 두 변의 자리가 모두 보여야 한다
OWN_OUT = 1.0             # 〃 보이는지 볼 때 변에서 바깥으로 나가 보는 거리(단위)


def own_corners(contours):
    """윤곽(획) 하나하나에서 두 변이 모두 보이는 각진 귀퉁이 [{x, y, deg}](설명은 파일 머리말)."""
    polys = [[p for k, p in enumerate(f) if math.dist(p, f[k - 1]) > 0.5] for f in map(_flat, contours)]
    boxes = [(min(x for x, _ in p), min(y for _, y in p), max(x for x, _ in p), max(y for _, y in p)) if len(p) > 2 else None for p in polys]
    covered, out = _coverer(polys, boxes), []
    for i, q in enumerate(polys):
        n = len(q)
        if n < 3:
            continue
        for k, (x, y) in enumerate(q):
            legs = []
            for step in (-1, 1):
                j, far = k, 0.0
                while far < OWN_NEAR and abs(j - k) <= n:
                    far += math.dist(q[j % n], q[(j + step) % n])
                    j += step
                legs.append(q[j % n])
            (ax, ay), (bx, by) = legs
            ux, uy, vx, vy = x - ax, y - ay, bx - x, by - y
            turn = -math.degrees(math.atan2(ux * vy - uy * vx, ux * vx + uy * vy))   # 잉크가 진행 방향의 오른쪽이라 볼록하면 오른쪽으로 꺾인다
            if turn <= OWN_DEG:
                continue
            lu, lv = math.hypot(ux, uy) or 1.0, math.hypot(vx, vy) or 1.0
            ux, uy, vx, vy = ux / lu, uy / lu, vx / lv, vy / lv
            spots = [(x, y)]
            for d in OWN_SIDE:
                a, b = min(d, lu / 2), min(d, lv / 2)
                spots += [(x - ux * a - uy * OWN_OUT, y - uy * a + ux * OWN_OUT), (x + vx * b - vy * OWN_OUT, y + vy * b + vx * OWN_OUT)]
            if not any(covered(i, *p) for p in spots):
                out.append({"x": round(x, 1), "y": round(y, 1), "deg": round(turn)})
    return out


def _end_cover(covered, i, e):
    """획 끝 e(_end_geom의 결과, 윤곽 i)의 두 모서리가 보이는가(va · vb)와, 끝 변을 ATT_N칸으로 나눈 칸마다 바로 바깥이 다른 윤곽에
    덮여 있는가(cov). 모서리가 보인다 = 모서리의 바깥 대각선 쪽도, 끝 변을 모서리 너머로 ATT_PAST만큼 늘인 곳의 바로 바깥도 다른 윤곽에
    덮여 있지 않다(모서리가 다른 획의 모서리에 딱 닿아 있으면 대각선 쪽은 비어 있어도 끝 변 너머는 그 획의 잉크다. 끝 변과 한 줄로 이어지는
    다른 윤곽: 꺾인 획의 바깥 모서리: 은 끝 변 너머 바깥이 비어 있으므로 보이는 모서리로 남는다)."""
    A, B, d = e["a"], e["b"], e["d"]
    ex, ey = (B[0] - A[0]) / d, (B[1] - A[1]) / d
    ox, oy = ey, -ex                                  # 밖(획이 뻗는 쪽): 잉크를 왼쪽에 두고 돌 때 진행 방향의 오른쪽
    va = not (covered(i, A[0] + ATT_OUT * (ox - ex), A[1] + ATT_OUT * (oy - ey)) or covered(i, A[0] - ATT_PAST * ex + ATT_OUT * ox, A[1] - ATT_PAST * ey + ATT_OUT * oy))
    vb = not (covered(i, B[0] + ATT_OUT * (ox + ex), B[1] + ATT_OUT * (oy + ey)) or covered(i, B[0] + ATT_PAST * ex + ATT_OUT * ox, B[1] + ATT_PAST * ey + ATT_OUT * oy))
    cov = [covered(i, A[0] + ex * d * (k + 0.5) / ATT_N + ox * ATT_OUT, A[1] + ey * d * (k + 0.5) / ATT_N + oy * ATT_OUT) for k in range(ATT_N)]
    return va, vb, cov


PUSH_PAD = 3.0     # 민 자리를 '밖으로 나감' 검사에 쓸 때 둘레에 두는 여유(단위): allow에 든 여유와 같다
PUSH_LIE = 0.34    # 옆 변이 끝 변의 법선에서 70° 넘게 누워 있으면 그 각(코사인)으로 보고 자리를 만든다


def pushable_ends(contours, ends):
    """다른 획에 붙은 획 끝(한쪽 모서리는 보이고 끝 변의 나머지나 짝 모서리가 다른 윤곽에 덮였다: attached_ends와 같은 기준)과, 두 모서리가 모두
    덮이고 끝 변의 가운데만 보이는 끝의 끝 변 꼴 목록(_end_geom의 결과): push_zones에 준다. 한 굵기에서 한 번 찾아 둥근 정도마다 쓴다.
    둥글리기 코드는 이미 끝 변을 덮고 있는 획을 앞을 막은 획으로 치지 않고 늘인다(rounding._grow_max).
    contours: 그 굵기의 각진 윤곽(end_nodes에 준 것과 점 번호가 같아야 한다), ends: end_nodes(…, bent=True)의 결과. 결과 모양은 보지 않는다."""
    if not ends:
        return []
    polys = [_flat(c) for c in contours]
    n = len(polys)
    boxes = [(min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p)) if len(p) >= 3 else None for p in polys]
    covered = _coverer(polys, boxes)
    own, out = {}, []
    for i, ia, ib in ends:
        if i >= n or boxes[i] is None or max(ia, ib) >= len(contours[i]):
            continue
        if i not in own:
            own[i] = _own_walks(polys[i])
        e = _end_geom(own[i], contours[i][ia][:2], contours[i][ib][:2], bent=True)
        if e is None:
            continue
        va, vb, cov = _end_cover(covered, i, e)
        if (not va and not vb and all(cov)) or (va and vb and not any(cov)):
            continue                                      # 다 묻혔거나(보이는 것이 없다) 온전한 획 끝(end_strips의 띠가 있다)
        out.append(e)
    return out


def push_zones(found, lean, floor=0.0):
    """다른 획에 붙은 획 끝(found: pushable_ends의 결과)마다 끝 변을 밖으로 밀어도 되는 자리(다각형 목록: compare_unions · bulges의
    zones에 준다). 둥글리기 코드는 그런 획 끝의 둥근 머리가 그 획에 붙어 있도록 끝 변을 밖으로 민다: 둥근 머리 반지름의 lean배까지.
    그만큼은 밖으로 나간 것이 아니다.
    자리 = 끝 변과, 그것을 바깥으로 h만큼 나란히 옮긴 변 사이(두 모서리는 옆 변의 연장선을 따라 간다).
    h = max(floor, lean × 둥근 머리의 반지름(끝 변 ÷ (ks + km))) + 굽은 끝 변이 현 밖으로 나온 높이. 옆으로는 넓히지 않는다:
    옆 변의 연장선 밖으로 부푼 것, h보다 멀리 나간 것은 그대로 잡힌다. 끝 변이 안으로 파인 자리(HOLLOW)도 이 자리에 든다."""
    out = []
    for e in found:
        A, B, d = e["a"], e["b"], e["d"]
        ox, oy = (B[1] - A[1]) / d, -(B[0] - A[0]) / d
        ks, km = 1 / math.tan((math.pi - e["ta"]) / 2), 1 / math.tan((math.pi - e["tb"]) / 2)
        h = max(floor, lean * d / (ks + km)) + e["eh"]
        quad = [(P[0] + u[0] * HOLLOW * d, P[1] + u[1] * HOLLOW * d) for P, u in ((A, e["ua"]), (B, e["ub"]))]
        for P, u in ((B, e["ub"]), (A, e["ua"])):         # u: 모서리에서 옆 변을 따라 몸통 쪽으로 → 민 모서리는 그 반대쪽으로 간다
            s = h / max(PUSH_LIE, -(u[0] * ox + u[1] * oy))
            quad.append((P[0] - u[0] * s, P[1] - u[1] * s))
        path = [(round(x * SC), round(y * SC)) for x, y in quad]
        out += [q for q in pyclipper.SimplifyPolygon(path, pyclipper.PFT_NONZERO) if abs(pyclipper.Area(q)) > SC * SC]
    return [q if pyclipper.Area(q) > 0 else q[::-1] for q in out]


def attached_ends(contours, ends, R, stem, walks=None, tol=ATT_TOL):
    """다른 획에 붙은 획 끝(각진 모양에서 한쪽 모서리는 보이고 끝 변의 나머지나 짝 모서리가 다른 윤곽에 덮인 것)마다 둥근 머리인지 잰다
    (둥근 정도 100에서 쓴다). contours: 그 굵기의 각진 윤곽(end_nodes에 준 것과 점 번호가 같아야 한다), ends: end_nodes의 결과,
    R: 둥글린 모양을 합친 테두리(union_of의 결과). 둥글리기 코드를 쓰지 않고 결과 모양만 본다.

    둥글린 테두리를 보이는 쪽 옆 변에서 획 끝 쪽으로 따라간다. 처음으로 오목하게 꺾이는 곳이 다른 획과 만나는 곳(붙는 곳)이다.
    둥근 머리(두 옆 변과 끝 변에 내접하는 원)라면 가로 자리 φ(보이는 모서리에서 끝 변을 따라 잰 거리 ÷ 끝 변 길이)에서 테두리의 방향이
    옆 변에서 τ(φ) = τ1 + asin((φ − α) · (ks + km))만큼 꺾여 있다(τ1 = 보이는 모서리의 꺾인 각, α = ks ÷ (ks + km) = 꼭대기의 자리,
    ks·km = 두 모서리 내각의 반의 코탄젠트). 붙는 곳 바로 앞(ATT_BACK)에서 잰 방향이 이 값과 tol 넘게 다르면 둥근 머리가 아니다:
    끝 변이 평평한 채 다른 획으로 들어가면 꺾인 각이 τ1에 머문다: 붙는 곳이 꼭대기를 지났으면 모자라고(flat), 못 미쳤으면 넘친다(pinch).

    붙는 곳이 꼭대기 가까이면(둥근 머리도 거기서는 끝 변과 나란하다) 방향으로는 가를 수 없어 곡선의 반지름으로 가른다: 옆 변에서 꺾이기
    시작해 τ1의 20%에서 80%까지 꺾이는 데 든 테두리 길이 ÷ 그 각 = 보이는 곡선의 반지름(곧은 토막은 빼고 센다). 둥근 머리의 반지름(끝 변 ÷ (ks + km))의
    ATT_RAD배보다 작으면 작은 모서리 곡선 뒤로 평평한 끝이다.

    반환 [{"x", "y"(보이는 모서리), "c"(끝 변 길이), "vis"(각진 모양에서 보이는 끝 변 ÷ 끝 변), "at"(붙는 곳의 가로 자리 ÷ 끝 변),
    "turn"(거기까지 꺾인 각, 도), "want"(둥근 머리라면 꺾였을 각), "kind"[, "rad"(반지름 ÷ 둥근 머리의 반지름: 꼭대기 가까이에서 붙은 것만)]}]:
    kind: round(둥근 머리) · near(붙는 곳이 꼭대기 가까이인데 반지름을 잴 만큼 꺾이지 않았다) · flat(덜 꺾였다, 또는 꼭대기 가까이에서
    붙었는데 반지름이 작다) · pinch(더 꺾였다: 작은 모서리 곡선 뒤로 평평하다) ·
    free(붙는 곳 없이 끝까지 둥글다: 떨어졌거나 옆 변으로만 붙어 있다) · unknown(따라가지 못했다: "why": start 옆 변을 테두리에서 못 찾음 ·
    open 오목한 꺾임 없이 이어짐 · side 옆 변에서 벌써 다른 획을 만남)."""
    if not ends or not R:
        return []
    polys = [_flat(c) for c in contours]
    n = len(polys)
    boxes = [(min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p)) if len(p) >= 3 else None for p in polys]
    wks = _walks(_open(R, SLIVER)) if walks is None else walks
    cell, grid, own = 48.0, None, {}
    conc, lim = math.radians(ATT_CONC), math.radians(tol)
    covered = _coverer(polys, boxes)
    out = []
    for i, ia, ib in ends:
        if i >= n or boxes[i] is None or max(ia, ib) >= len(contours[i]):
            continue
        if i not in own:
            own[i] = _own_walks(polys[i])
        e = _end_geom(own[i], contours[i][ia][:2], contours[i][ib][:2])
        if e is None:
            continue
        A, B, d = e["a"], e["b"], e["d"]
        ex, ey = (B[0] - A[0]) / d, (B[1] - A[1]) / d
        va, vb, cov = _end_cover(covered, i, e)
        if not va and not vb:
            continue
        if va and vb and not any(cov):
            continue                                      # 온전한 획 끝: flat_ends가 본다
        for vis_a in (True, False):
            if not (va if vis_a else vb):
                continue
            seq = cov if vis_a else cov[::-1]
            k0 = next((k for k, f in enumerate(seq) if f), ATT_N)
            if k0 == ATT_N and (vb if vis_a else va):
                continue                                  # 이 모서리 쪽에서는 끝까지 보인다(가운데가 끊긴 것은 반대쪽 모서리에서 센다)
            vis = k0 / ATT_N
            if vis * d < ATT_VIS:
                continue
            X = A if vis_a else B
            t1, t2 = (e["ta"], e["tb"]) if vis_a else (e["tb"], e["ta"])
            u = e["ua"] if vis_a else e["ub"]            # 보이는 모서리에서 옆 변을 따라 몸통 쪽으로
            step = 1 if vis_a else -1
            lx, ly = (ex, ey) if vis_a else (-ex, -ey)    # 보이는 모서리 → 짝
            row = {"x": round(X[0], 1), "y": round(X[1], 1), "c": round(d, 1), "vis": round(vis, 2), "at": None, "turn": None, "want": None, "kind": "unknown"}
            out.append(row)
            if grid is None:
                grid = _seg_grid(wks, cell)
            hit = None
            for (sx, sy), (dx, dy) in (e["pa"] if vis_a else e["pb"]):
                hit = _seg_near(grid, wks, cell, sx, sy, 3.0, dx, dy)   # 둥글린 테두리도 같은 쪽으로 돈다(잉크가 왼쪽)
                if hit is not None:
                    break
            if hit is None:
                row["why"] = "start"
                continue
            wk, j, t = wks[hit[0]], hit[1], hit[2]
            m = wk.n
            (x1, y1), (x2, y2) = wk.q[j], wk.q[(j + 1) % m]
            sdx, sdy = (x2 - x1) * step, (y2 - y1) * step
            # 옆 변의 방향(-u)에서 지금 선분의 진행 방향까지 볼록한 쪽으로 꺾인 각
            tau = math.atan2(-u[0] * sdy + u[1] * sdx, -u[0] * sdx - u[1] * sdy) * step
            px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            v = (j + 1) % m if step > 0 else j           # 다음에 지날 꼭짓점
            run = math.hypot(wk.q[v][0] - px, wk.q[v][1] - py)
            hist = [(0.0, tau, (px, py))]                 # (여기까지 온 길이, 이 뒤 선분의 꺾인 각, 점)
            ks, km = 1 / math.tan((math.pi - t1) / 2), 1 / math.tan((math.pi - t2) / 2)
            alpha, rr = ks / (ks + km), 1 / (ks + km)
            found = None
            for _ in range(m):
                if wk.turning(v, 2.0) <= -conc:
                    found = run
                    break
                tau += wk.turn[v]
                hist.append((run, tau, wk.q[v]))
                if tau >= t1 + t2 - math.radians(15) or run > 5.5 * d:
                    break
                nv = (v + step) % m
                run += wk.seg[v] if step > 0 else wk.seg[nv]
                v = nv
            if found is None:
                if tau >= t1 + t2 - math.radians(15):
                    row["kind"], row["turn"] = "free", round(math.degrees(tau), 1)
                else:
                    row["why"], row["turn"] = "open", round(math.degrees(tau), 1)
                continue
            at = max(0.0, found - ATT_BACK)
            k = max(q for q in range(len(hist)) if hist[q][0] <= at + 1e-9)
            s0, tm, P = hist[k]
            Q = wk.q[v] if k == len(hist) - 1 else hist[k + 1][2]
            L = math.hypot(Q[0] - P[0], Q[1] - P[1])
            f = min(1.0, (at - s0) / L) if L > 0 else 0.0
            mx, my = P[0] + (Q[0] - P[0]) * f, P[1] + (Q[1] - P[1]) * f
            phi = ((mx - X[0]) * lx + (my - X[1]) * ly) / d
            if tm < math.radians(5):
                row["why"] = "side"
                continue
            want = t1 + math.asin(max(-1.0, min(1.0, (phi - alpha) / rr)))
            row["at"], row["turn"], row["want"] = round(phi, 2), round(math.degrees(tm), 1), round(math.degrees(want), 1)
            if abs(tm - want) <= lim and abs(want - t1) < lim:
                row["kind"] = "near"
                lo, hi = 0.2 * t1, min(0.8 * t1, tm - math.radians(4))
                qa = next((q for q in range(k + 1) if hist[q][1] >= lo), None)
                qb = next((q for q in range(k + 1) if hist[q][1] >= hi), None)
                if qa is not None and qb is not None and hi - lo >= math.radians(20):
                    # qa에서 qb까지의 꼭짓점들이 꺾은 각과 그 사이 테두리 길이. 곧은 토막이 끼어 반지름을 부풀리지 않게 토막 하나는
                    # 둥근 머리 반지름의 0.15배까지만 센다(반지름 r인 곡선을 편 토막은 0.09r을 넘지 않는다)
                    cap = 0.15 * d * rr
                    arc = sum(min(cap, hist[q + 1][0] - hist[q][0]) for q in range(qa, qb))
                    ang = hist[qb][1] - (hist[qa - 1][1] if qa > 0 else 0.0)
                    rad = (arc / ang) / (d * rr) if ang > 0 else 0.0
                    row["rad"] = round(rad, 2)
                    row["kind"] = "round" if rad >= ATT_RAD else "flat"
            elif abs(tm - want) <= lim:
                row["kind"] = "round"
            else:
                row["kind"] = "flat" if tm < want else "pinch"
    return out


def compare(sharp, rounded, allow, stem=None, amount=1.0, win=WIN, zones=None):
    """sharp·rounded: 윤곽 목록 [[(x, y, on), …], …]. allow: 밖으로 나가도 되는 길이(단위).
    stem(그 굵기의 기준 획 두께)을 주면 덜 둥근 모서리도 센다. amount: 둥근 정도 ÷ 100, win: 뾰족한 모서리를 보는 창.
    zones: 다른 획에 붙은 획 끝을 밀어도 되는 자리(push_zones의 결과)."""
    return compare_unions(_union(sharp), _union(rounded), allow, stem, amount, win, zones=zones)


def compare_unions(S, R, allow, stem=None, amount=1.0, win=WIN, cache=None, zones=None, real=True):
    """compare와 같되 이미 합친 테두리(union_of의 결과)를 받는다: 같은 각진 모양을 여러 둥근 정도와 견줄 때.
    cache: 같은 S로 여러 번 부를 때 넘기는 dict(S에서만 나오는 계산을 담아 둔다: 결과는 같다). S가 바뀌면 새 dict를 써야 한다.
    zones: 다른 획에 붙은 획 끝을 밀어도 되는 자리(push_zones의 결과: 둥근 정도마다 다르다). '밖으로 나감'(spike)을 잴 때 각진 모양을
    allow만큼 부풀린 것에 이 자리(둘레 여유 PUSH_PAD)를 더한다."""
    if cache is None:
        cache = {}
    r_open = _open(R, SLIVER)
    walks = _walks(r_open)
    if stem and "corners25" not in cache:
        cache["corners25"] = sharp_corners(S, min_deg=25.0) if S and R else []
    if ("concave", win) not in cache:
        cache[("concave", win)] = _old_concave(S, win) if S and R else []
    near = []
    out = {"area": _area(S), "added": _area(_diff(R, S)), "removed": _area(_diff(S, R)),
           "topo_s": _topo(S), "topo_r": _topo(R), "spike": 0.0, "merged": 0, "split": 0, "holes": 0,
           "sharp": sharp_corners(R, win=win, walks=walks),
           "under": under_rounded(S, R, stem, amount, walks=walks, s_corners=cache["corners25"], near=near) if stem else [],
           "notch": notches(S, R, win=win, r_open=r_open, s_concave=cache[("concave", win)], shift=stem if stem else None),
           "ends": 0, "flat": []}
    out["near"] = bool(near)
    if real and (out["sharp"] or out["under"]):   # 가짜 뿔(true_walks)이 만든 것은 뺀다. real=False는 마디를 고를 때(build_allo.pick_knots)만 쓴다
        true = true_walks(R, r_open)
        out["sharp"] = _both(out["sharp"], sharp_corners(R, win=win, walks=true))
        out["under"] = _both(out["under"], under_rounded(S, R, stem, amount, walks=true, s_corners=cache["corners25"])) if stem else []
    if stem and amount >= 1.0:   # 획 끝이 알약인가는 둥근 정도 100에서만 본다(50은 설계상 둥근 사각이다)
        if "ends" not in cache:
            cache["ends"] = stroke_ends(S, stem, cache["corners25"]) if R else []
        out["ends"] = len(cache["ends"])
        out["flat"] = flat_ends(S, R, stem, walks=walks, ends=cache["ends"])
    if S and R:
        if "offset" not in cache:
            po = pyclipper.PyclipperOffset(2.0, ARC_TOL)
            po.AddPaths(S, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
            cache["offset"] = (po, _topo(po.Execute(3 * SC)), _topo(po.Execute(-4 * SC)), {})
        po, fat, thin, allowed = cache["offset"]
        if allow not in allowed:
            allowed[allow] = po.Execute(allow * SC)
        ok = allowed[allow]
        if zones:
            pz = pyclipper.PyclipperOffset(2.0, ARC_TOL)
            pz.AddPaths(zones, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
            ok = _join(ok + pz.Execute(PUSH_PAD * SC))
        out["spike"] = _area(_diff(R, ok))
        (cr, hr), (cs, hs) = out["topo_r"], out["topo_s"]
        out["merged"] = max(0, fat[0] - cr)
        out["split"] = max(0, cr - thin[0])
        lo, hi = min(hs, fat[1], thin[1]), max(hs, fat[1], thin[1])
        out["holes"] = (hr < lo) * (lo - hr) + (hr > hi) * (hr - hi)
    return out
