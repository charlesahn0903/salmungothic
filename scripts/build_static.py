#!/usr/bin/env python3
"""고정 굵기 글꼴을 만든다: 가변 글꼴에서 굵기마다 떼어 겹친 획을 합치고 이름표를 쓴다. 곧은 것 아홉과 기울임 아홉 → build/allo/static/

    .venv/bin/python -I scripts/build_static.py                    # TTF · OTF · WOFF2, 굵기 100-900, 곧은 것과 기울임
    .venv/bin/python -I scripts/build_static.py --weights 400,700 --formats ttf
    .venv/bin/python -I scripts/build_static.py --check-only       # 만든 것을 검사만

- 축의 자리는 가변 글꼴의 기본값이다(opsz 14, 둥근 정도 50). Allo의 고정 굵기 글꼴도 이 자리다.
- 겹친 획은 merge_overlaps가 합친다. 부품끼리 겹친 글자(Ą)는 풀어서 합치고, 겹치지 않는 것(é)은 부품으로 짠 채 둔다.
- 오피스와 한글은 가변 글꼴의 굵기를 제대로 고르지 못해 고정 굵기 글꼴이 필요하다. 글꼴을 심는 문서(PPTX · PDF)에서는 TTF가 안전하다.
- TTF는 힌트가 없는 글꼴이라 모든 크기에서 부드럽게 그리고 가는 획이 끊기지 않게 안내만 둔다(gasp · prep).
- OTF는 TTF의 곡선을 3차 곡선으로 옮긴 것이다(기울임은 곧은 것의 3차 곡선을 민다). Allo에 있는 글자는 Allo의 고정 굵기 OTF의 그림을 화면용 힌트까지 그대로 쓴다(모양이 가변 글꼴의 이 자리와 같은지 글자마다 본다).
  폭은 TTF와 같이 가변 글꼴의 것을 쓴다: 굵기 500 · 700 · 800에서는 Allo의 고정 굵기 글꼴이 반올림 때문에 1단위 다른 글자가 있다(굵기마다 231 · 172 · 78자).
- 기울임은 곧은 글꼴을 9도 민 것이다. Allo의 기울임이 바로 그렇다: 점마다 x' = x + tan 9° × (y − 소문자 높이의 절반), 폭은 그대로(1.2.5의 아홉 굵기에서 어긋남 1.1단위 이내).
  결합 기호의 붙임점도 함께 민다. Allo도 1.2.5부터 그렇다(1.1.1은 밀지 않아 대문자 위의 기호가 59단위 어긋났다).
- 표를 떼어 내는 일은 HarfBuzz의 hb-subset이 한다(brew install harfbuzz). 점의 자리와 폭은 가변 글꼴이 내는 값을 여기서 반올림한다.
"""
from __future__ import annotations

import argparse
import functools
import itertools
import math
import subprocess
import sys
import time
from array import array
from multiprocessing import Pool
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_allo as B  # noqa: E402
import identity  # noqa: E402
from catalog import FAMILIES, path  # noqa: E402
from merge_overlaps import SC, merge, overlapped, polygon  # noqa: E402

SPOT = {"opsz": 14, "ROND": 50}
OUT_DIR = B.OUT_DIR / "static"
MOVED = 1.05          # 합치기 전후의 모양이 떨어져도 되는 거리(단위): 만나는 자리의 점을 정수로 맞추는 만큼
SEATED = 0.71         # 부품으로 짠 글자는 부품의 자리도 정수로 맞추므로 그만큼(가로세로 반 단위씩) 더 벗어날 수 있다. 부품은 한 겹뿐이다(build_allo.flatten)
LEANED = 1.2          # 기울임 OTF의 점이 곧은 OTF의 점을 민 자리에서 벗어나도 되는 거리(두 파일이 저마다 정수로 맞춘다)
CUBIC = 0.4           # 2차 곡선을 3차 곡선으로 옮길 때 허용하는 어긋남(단위). 그 뒤 점을 정수로 맞춘다
FORMATS = ("ttf", "otf", "woff2")
CODE = ((("build_static.py", "make"), "merge_overlaps.py", ("build_allo.py", "describe", "smooth_only", "_contours"), ("identity.py", "apply", "SLANT")),
        (("build_static.py", "check"), "merge_overlaps.py", ("build_allo.py", "_contours"), ("shapecheck.py", "_area", "_diff", "fatten", "apart", "SC"), ("verify_layout.py", "shape", "FEATURES"),
         ("identity.py", "problems", "SLANT")))      # 만드는 코드 · 검사하는 코드(identity.sealed)


FACES = [(w, oblique) for oblique in (False, True) for w in identity.STYLES]


def file_of(weight, ext="ttf", oblique=False):
    return OUT_DIR / f"{identity.ps_name(weight, oblique)}.{ext}"


def sealed(weight, **now):
    """그 굵기의 파일들이 지금의 가변 글꼴에서 만들어 검사까지 통과한 그대로인가(identity.sealed). 굵기마다 적어 두므로, 하나가 걸리면 그 굵기만 다시 만들거나 검사만 다시 하면 된다."""
    return identity.sealed(OUT_DIR / f".{weight}", [file_of(weight, e, o) for o in (False, True) for e in FORMATS], [B.OUT], CODE, **now)


def older():
    """만들거나 통과한 뒤에 그 코드가 바뀐 굵기(공개용 묶음을 만들기 전에 다시 한다)."""
    was = {}
    for w in identity.STYLES:
        was.setdefault(identity.older(OUT_DIR / f".{w}", CODE), []).append(str(w))
    return [f"고정 굵기 {' · '.join(ws)}: 그 뒤에 {what}가 바뀌었다: 다시 돌릴 것: scripts/build_static.py{' --check-only' if what.startswith('검사') else ''}" for what, ws in was.items() if what]


def simple(contours, glyf):
    """점 목록으로 글리프 하나를 만든다."""
    from fontTools.ttLib.tables import ttProgram
    from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates

    g = Glyph()
    g.numberOfContours = len(contours)
    if contours:
        g.coordinates = GlyphCoordinates([p[:2] for c in contours for p in c])
        g.flags = bytearray(int(p[2]) for c in contours for p in c)
        g.endPtsOfContours, n = [], -1
        for c in contours:
            n += len(c)
            g.endPtsOfContours.append(n)
        g.program = ttProgram.Program()
        g.program.fromBytecode(b"")
        g.recalcBounds(glyf)
    return g


def joined(contours):
    """겹친 획을 합친 윤곽들. 겹친 자리가 없으면 None. 만나는 자리의 점을 정수로 맞추다가 실처럼 다시 겹치는 글자가 드물게 있어(굵기 700의 竃) 겹치지 않을 때까지 되풀이한다."""
    out = None
    for _ in range(3):
        more = merge(contours)
        if more is None:
            break
        out = contours = more
    return out


def make(weight, formats=FORMATS):
    from fontTools.misc.roundTools import otRound
    from fontTools.ttLib import TTFont

    t0, loc = time.time(), {**SPOT, "wght": weight}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raw = OUT_DIR / f"cut-{weight}.tmp"
    subprocess.run(["hb-subset", str(B.OUT), "--unicodes=*", "--gids=*", "--glyph-names", "--layout-features=*", f"--name-IDs={identity.NAME_IDS}", "--name-languages=*", "--drop-tables+=STAT", "--notdef-outline",
                    "--no-prune-unicode-ranges", *(f"--variations={k}={v}" for k, v in loc.items()), "-o", str(raw)], check=True)
    font, var = TTFont(raw), B.lean(TTFont(B.OUT))
    raw.unlink()
    glyf, hmtx, gs = font["glyf"], font["hmtx"], var.getGlyphSet(location=loc, normalized=False)
    if font.getGlyphOrder() != var.getGlyphOrder():
        raise RuntimeError("떼어 낸 글꼴의 글리프 차례가 가변 글꼴과 다르다")      # 일꾼 프로세스의 SystemExit는 주 프로세스에 전해지지 않는다
    merged = 0
    for name in font.getGlyphOrder():
        g = glyf[name]
        if g.numberOfContours:
            cs = B._contours(var, name, gs)
            one = joined(cs)
            if one is not None:
                glyf[name] = simple(one, glyf)
                merged += 1
            elif not g.isComposite():
                glyf[name] = simple([[(otRound(p[0]), otRound(p[1]), p[2]) for p in c] for c in cs], glyf)
    for name in font.getGlyphOrder():                        # 부품이 바뀌었으니 부품으로 짠 글자의 상자도 다시 잰다
        g = glyf[name]
        if g.numberOfContours:
            g.recalcBounds(glyf)
        hmtx[name] = (otRound(gs[name].width), g.xMin if g.numberOfContours else 0)
    del var, gs
    identity.apply(font, weight)
    B.describe(font)
    B.smooth_only(font)
    font.save(file_of(weight))
    curves = {}
    for oblique in (False, True):
        if oblique:
            font.flavor = None
            for name in slant(font):
                curves.pop(name, None)
            identity.apply(font, weight, oblique=True)
            font.save(file_of(weight, oblique=True))
        if "woff2" in formats:
            font.flavor = "woff2"
            font.save(file_of(weight, "woff2", oblique))
        if "otf" in formats:
            to_otf(weight, oblique, curves)
    return weight, merged, time.time() - t0


def slant(font):
    """반환: 다시 합친 글자와 그것을 부품으로 쓰는 글자. 곧은 글꼴의 점 · 부품의 자리 · 결합 기호의 붙임점을 기울인다. 폭과 커닝은 그대로다. 민 점을 정수로 맞추다가 가까운 변끼리 실처럼 겹친 글자는 다시 합친다(굵기마다 0-20자)."""
    from fontTools.misc.roundTools import otRound
    from fontTools.ttLib.tables import otTables as ot
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

    glyf, k, mid, again = font["glyf"], math.tan(math.radians(identity.SLANT)), font["OS/2"].sxHeight / 2, set()
    for name in font.getGlyphOrder():
        g = glyf[name]
        if g.isComposite():
            for c in g.components:
                assert not hasattr(c, "transform"), name          # 돌리거나 뒤집은 부품은 풀어서 밀어야 한다(지금은 하나도 없다)
                c.x = otRound(c.x + k * c.y)
        elif g.numberOfContours:
            g.coordinates = GlyphCoordinates([(otRound(x + k * (y - mid)), y) for x, y in g.coordinates])
            ends = [-1, *g.endPtsOfContours]
            cs = [[(*g.coordinates[i], g.flags[i] & 1) for i in range(a + 1, b + 1)] for a, b in zip(ends, ends[1:])]
            one = joined(cs)
            if one is not None:
                glyf[name] = simple(one, glyf)
                again.add(name)
    for name in font.getGlyphOrder():
        g = glyf[name]
        if g.numberOfContours:
            g.recalcBounds(glyf)
            font["hmtx"][name] = (font["hmtx"][name][0], g.xMin)
    seen = set()

    def anchors(x):
        if isinstance(x, ot.Anchor):
            if id(x) not in seen:
                seen.add(id(x))
                x.XCoordinate = otRound(x.XCoordinate + k * (x.YCoordinate - mid))
        elif isinstance(x, list):
            for y in x:
                anchors(y)
        elif hasattr(x, "__dict__") and not isinstance(x, ot.Coverage):
            for y in list(vars(x).values()):
                anchors(y)

    for lk in font["GPOS"].table.LookupList.Lookup:
        for st in lk.SubTable:
            if getattr(st, "ExtSubTable", st).LookupType in (3, 4, 5, 6):
                anchors(st)
    os2 = font["OS/2"]
    os2.ySubscriptXOffset, os2.ySuperscriptXOffset = otRound(-os2.ySubscriptYOffset * k), otRound(os2.ySuperscriptYOffset * k)
    font["post"].italicAngle = -identity.SLANT
    font["hhea"].caretSlopeRise, font["hhea"].caretSlopeRun = font["head"].unitsPerEm, otRound(font["head"].unitsPerEm * k)
    return again | {name for name in font.getGlyphOrder() if glyf[name].isComposite() and again & {c.glyphName for c in glyf[name].components}}


def _closed(gs, name):
    """글리프의 그리기 명령. 곡선 위의 점이 하나도 없는 윤곽은 두 조절점의 가운데에서 시작하게 풀어 준다."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen

    pen, out = DecomposingRecordingPen(gs), []
    gs[name].draw(pen)
    for op, args in pen.value:
        if op == "qCurveTo" and args[-1] is None:
            off = list(args[:-1])
            mid = ((off[-1][0] + off[0][0]) / 2, (off[-1][1] + off[0][1]) / 2)
            out += [("moveTo", (mid,)), ("qCurveTo", (*off, mid))]
        else:
            out.append((op, args))
    return out


def official(weight, oblique=False):
    """Allo의 고정 굵기 OTF(힌트를 가져올 글꼴)."""
    from fontTools.ttLib import TTFont

    return TTFont(path(FAMILIES["allo"]["fixed"].format(style=identity.style_name(weight, oblique).replace(" ", ""))))


OPS = {"m": "moveTo", "l": "lineTo", "c": "curveTo", "z": "closePath"}
SHORT = {**{v: k for k, v in OPS.items()}, "endPath": "z"}


def cubics(gs, name):
    """글리프의 테두리를 3차 곡선으로 옮긴 것: 명령의 글자들과 좌표들(글자가 2만 자 넘어 작게 담는다)."""
    from fontTools.pens.qu2cuPen import Qu2CuPen
    from fontTools.pens.recordingPen import RecordingPen

    rec = RecordingPen()
    pen = Qu2CuPen(rec, CUBIC, all_cubic=True, reverse_direction=True)
    for op, args in _closed(gs, name):
        getattr(pen, op)(*args)
    return "".join(SHORT[op] for op, _ in rec.value), array("d", (v for _, args in rec.value for p in args for v in p))


def draw_cubics(pen, drawn, k=0.0, mid=0.0):
    """cubics가 낸 것을 (k만큼 밀어) 그린다."""
    ops, xs = drawn
    points = ((x + k * (y - mid), y) for x, y in zip(xs[::2], xs[1::2]))
    for op in ops:
        getattr(pen, OPS[op])(*itertools.islice(points, {"m": 1, "l": 1, "c": 3, "z": 0}[op]))


def to_otf(weight, oblique=False, curves=None):
    """curves: 곧은 글꼴의 3차 곡선 {글리프: cubics}. 곧은 것을 만들 때 채우고, 기울임은 거기 있는 것을 밀어 쓴다(없는 글자는 제 TTF에서 옮긴다).
    고정 굵기 TTF를 OTF로 옮긴다. Allo의 글자는 Allo OTF의 글자 명령(힌트 포함)에 우리 폭을 달아 쓰므로, 힌트가 기대는 값(Private 사전)도 Allo의 것을 쓴다."""
    import cffsubr
    from fontTools.fontBuilder import FontBuilder
    from fontTools.misc.psCharStrings import T2CharString
    from fontTools.pens.t2CharStringPen import T2CharStringPen
    from fontTools.ttLib import TTFont

    font, allo = TTFont(file_of(weight, oblique=oblique)), official(weight, oblique)
    order, gs, curves = font.getGlyphOrder(), font.getGlyphSet(), {} if curves is None else curves
    lean = (math.tan(math.radians(identity.SLANT)), font["OS/2"].sxHeight / 2) if oblique else (0.0, 0.0)
    cff = allo["CFF "].cff
    cff.desubroutinize()
    top = cff.topDictIndex[0]
    private = {k: getattr(top.Private, k) for k in ("BlueValues", "OtherBlues", "BlueScale", "BlueShift", "BlueFuzz", "StdHW", "StdVW", "StemSnapH", "StemSnapV", "defaultWidthX", "nominalWidthX") if hasattr(top.Private, k)}
    same, strings = same_shapes(font, allo), {}
    for name in order:
        w = gs[name].width
        wide = None if w == private["defaultWidthX"] else w - private["nominalWidthX"]
        if name in same:
            strings[name] = T2CharString(program=([] if wide is None else [wide]) + _drawing(top.CharStrings[name]))
            continue
        pen, made = T2CharStringPen(wide, gs), curves.get(name) if oblique else None
        if made:
            draw_cubics(pen, made, *lean)
        else:
            made = cubics(gs, name)
            draw_cubics(pen, made)
            if not oblique:
                curves[name] = made
        strings[name] = pen.getCharString()
    names = font["name"]
    for tag in ("glyf", "loca", "gasp", "prep", "fpgm", "cvt "):
        if tag in font:
            del font[tag]
    info = {"version": names.getDebugName(5).split()[-1], "Notice": names.getDebugName(7), "Copyright": names.getDebugName(0), "FullName": names.getDebugName(4),
            "FamilyName": names.getDebugName(16) or names.getDebugName(1), "Weight": identity.STYLES[weight], "UnderlinePosition": middle(font["post"]), "UnderlineThickness": font["post"].underlineThickness}
    info.update({k: info[k].replace("©", "(c)") for k in ("Notice", "Copyright")})      # CFF의 문자열은 아스키로 적는다
    if oblique:
        info["ItalicAngle"] = -identity.SLANT
    fb = FontBuilder(font=font, isTTF=False)
    fb.setupCFF(names.getDebugName(6), info, strings, private)
    fb.setupMaxp()
    for name, x in lefts(font).items():      # TTF의 왼쪽 여백은 2차 곡선의 조절점까지 넣은 상자의 것이라 이 윤곽과 다르다
        font["hmtx"][name] = (font["hmtx"][name][0], x)
    font["post"].formatType = 3.0
    cffsubr.subroutinize(font)
    font.save(file_of(weight, "otf", oblique))


def lefts(font):
    """OTF의 글리프마다 윤곽의 왼쪽 끝(그림이 없으면 0)."""
    cs = font["CFF "].cff.topDictIndex[0].CharStrings
    return {name: math.floor((cs[name].calcBounds(cs) or (0,))[0]) for name in font.getGlyphOrder()}


def middle(post):
    """밑줄의 가운데(CFF가 적는 값). post 표에는 밑줄의 위 끝이 적혀 있다."""
    from fontTools.misc.roundTools import otRound

    return otRound(post.underlinePosition - post.underlineThickness / 2)


def same_shapes(font, allo, tol=2.5):
    """Allo의 고정 굵기 OTF와 폭이 1단위 안에서 같고 바깥 상자가 tol 안에서 같은 글리프들. 두 파일은 같은 원본에서 나와 전부여야 한다(반올림한 자리만 다르다)."""
    from fontTools.pens.boundsPen import BoundsPen

    a, b, out = font.getGlyphSet(), allo.getGlyphSet(), set()
    for name in set(allo.getGlyphOrder()) & set(font.getGlyphOrder()):
        p, q = BoundsPen(a), BoundsPen(b)
        a[name].draw(p)
        b[name].draw(q)
        if abs(a[name].width - b[name].width) <= 1 and (p.bounds is None) == (q.bounds is None) and (p.bounds is None or max(abs(x - y) for x, y in zip(p.bounds, q.bounds)) <= tol):
            out.add(name)
    return out


# ── 검사 ──
def painted(paths):
    """다각형들(정수, shapecheck의 배율)을 합친 테두리."""
    import pyclipper

    pc, some = pyclipper.Pyclipper(), False
    for p in paths:
        try:
            some = pc.AddPath(p, pyclipper.PT_SUBJECT, True) or some
        except pyclipper.ClipperException:      # 넓이가 없는 윤곽
            pass
    return pc.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO) if some else []


def shape_of(contours):
    """2차 곡선 윤곽들을 합친 테두리."""
    k = SC // B._shape.SC
    return painted([[(x // k, y // k) for x, y in polygon(c)] for c in contours])


def strokes(gs, name):
    """OTF 글리프의 그리기 명령(글자들)과 점들."""
    from fontTools.pens.recordingPen import RecordingPen

    pen = RecordingPen()
    gs[name].draw(pen)
    return "".join(SHORT[op] for op, _ in pen.value), [p for _, args in pen.value for p in args]


def leaned(up, drawn, k, mid):
    """기울임의 점이 곧은 글자의 점을 민 자리에서 벗어난 가장 큰 거리. 명령의 차례가 다르면 무한대."""
    return max((math.hypot(x + k * (y - mid) - u, y - v) for (x, y), (u, v) in zip(up[1], drawn[1])), default=0.0) if up[0] == drawn[0] else math.inf


def cubic_shape(drawn, sag=0.1):
    """strokes가 낸 3차 곡선 테두리를 펴서 합친 것. 편 선은 곡선에서 sag단위 넘게 뜨지 않는다."""
    ops, points = drawn
    points, out, s, a = iter(points), [], B._shape.SC, None
    for op in ops:
        if op == "m":
            a = next(points)
            out.append([(round(a[0] * s), round(a[1] * s))])
        elif op == "l":
            a = next(points)
            out[-1].append((round(a[0] * s), round(a[1] * s)))
        elif op == "c":
            b, c, d = next(points), next(points), next(points)
            most = max(math.hypot(a[0] - 2 * b[0] + c[0], a[1] - 2 * b[1] + c[1]), math.hypot(b[0] - 2 * c[0] + d[0], b[1] - 2 * c[1] + d[1]))
            n = max(1, math.ceil(math.sqrt(0.75 * most / sag)))
            for i in range(1, n + 1):
                t = i / n
                u = 1 - t
                e, f, g, h = u * u * u * s, 3 * u * u * t * s, 3 * u * t * t * s, t * t * t * s
                out[-1].append((round(e * a[0] + f * b[0] + g * c[0] + h * d[0]), round(e * a[1] + f * b[1] + g * c[1] + h * d[1])))
            a = d
    return painted([p for p in out if len(p) > 2])


def shifted(ca, cb):
    """점 구조가 같은 두 윤곽 묶음에서 점이 떨어진 가장 먼 거리(구조가 다르면 None). 조절점이 모두 이 거리 안에 있으면 곡선도 이 거리 안에 있다."""
    if [[bool(p[2]) for p in c] for c in ca] != [[bool(p[2]) for p in c] for c in cb]:
        return None
    return max((math.dist(p[:2], q[:2]) for c, d in zip(ca, cb) for p, q in zip(c, d)), default=0.0)


def beyond(U, V, most):
    """합친 테두리 둘이 서로 most단위 넘게 벗어났으면 그 거리, 아니면 0. 한쪽을 most만큼 살찌워 다른 쪽을 덮는지만 보고, 덮지 못할 때만 거리를 잰다."""
    shape = B._shape
    if not U or not V:
        return 0.0 if not U and not V else math.inf
    if any(abs(shape._area([q])) > 4.0 for X, Y in ((U, V), (V, U)) for q in shape._diff(X, shape.fatten(Y, most))):
        return max(most, shape.apart(U, V))
    return 0.0


def check(weight, sample=0, oblique=False, formats=FORMATS):
    """만든 글꼴을 본디 글꼴과 견준다: 곧은 것은 가변 글꼴의 같은 자리와, 기울임은 곧은 것을 민 모양과. 반환: 어긋난 것."""
    from fontTools.ttLib import TTFont

    var, out, k = B.lean(TTFont(B.OUT)), [], math.tan(math.radians(identity.SLANT))
    order, vm = var.getGlyphOrder(), var.getBestCmap()
    some = order if not sample else order[:: max(1, len(order) // sample)]
    fonts = {e: TTFont(file_of(weight, e, oblique)) for e in formats if file_of(weight, e, oblique).exists()}
    face = f"{weight}{' 기울임' if oblique else ''}"
    out += [f"{face}: {file_of(weight, e, oblique).name}이 없다" for e in formats if e not in fonts]
    if "ttf" not in fonts:
        return face, out
    for ext, font in fonts.items():
        tag = f"{face} {ext.upper()}"
        out += [f"{tag}: {p}" for p in identity.problems(font)]
        cm = font.getBestCmap()
        if cm != vm:
            out.append(f"{tag}: 글자표가 가변 글꼴과 다르다({len(cm)}자, {len(vm)}자)")
        if font.getGlyphOrder() != order:
            out.append(f"{tag}: 글리프 차례가 다르다")
    if "otf" in fonts:
        p, q = (TTFont(file_of(weight, e, oblique)).reader for e in ("ttf", "otf"))
        differ = [t for t in ("GSUB", "GPOS", "GDEF", "cmap") if p[t] != q[t]]
        out += [f"{face} OTF: TTF와 다른 표 {' '.join(differ)}"] if differ else []
    if "woff2" in fonts:
        p, q = fonts["ttf"].reader, TTFont(file_of(weight, "woff2", oblique)).reader
        differ = [t for t in sorted({*p.keys(), *q.keys()} - {"head"}) if t not in p or t not in q or p[t] != q[t]]
        out += [f"{face} WOFF2: TTF와 다른 표 {' '.join(differ)}"] if differ else []
    a = fonts["ttf"].getGlyphSet()
    if oblique:
        up = TTFont(file_of(weight))
        b, mid = up.getGlyphSet(), up["OS/2"].sxHeight / 2
        root = lambda n: [[(x + k * (y - mid), y, on) for x, y, on in c] for c in B._contours(up, n, b)]
        out += [f"{face}: 결합 기호의 자리가 곧은 글꼴과 다르다: {t}" for t in odd_marks(weight, k)]
        out += [f"{face}: 곧은 글꼴과 배열이 다르다: {t}" for t in odd_layout(file_of(weight), file_of(weight, oblique=True), leaned=True)]
    else:
        out += [f"{face}: 가변 글꼴과 배열이 다르다: {t}" for t in odd_layout(B.OUT, file_of(weight), ",".join(f"{t}={v}" for t, v in {**SPOT, "wght": weight}.items()))]
        b = var.getGlyphSet(location={**SPOT, "wght": weight}, normalized=False)
        root = lambda n: B._contours(var, n, b)
    left, far, width, curved, wide = [], [], [], [], []
    if "otf" in fonts:
        allo = official(weight, oblique)
        mine, theirs = (f["CFF "].cff.topDictIndex[0] for f in (fonts["otf"], allo))
        same, o = same_shapes(fonts["ttf"], allo), fonts["otf"].getGlyphSet()
        lost = sorted(n for n in same if _drawing(mine.CharStrings[n]) != _drawing(theirs.CharStrings[n]))
        bent = [n for n, x in lefts(fonts["otf"]).items() if fonts["otf"]["hmtx"][n][1] != x]
        out += [f"{face} OTF: 왼쪽 여백이 윤곽과 다른 글리프 {len(bent)}개({', '.join(bent[:5])})"] if bent else []
        post = fonts["otf"]["post"]
        if (mine.UnderlinePosition, mine.UnderlineThickness) != (middle(post), post.underlineThickness):
            out.append(f"{face} OTF: CFF의 밑줄 자리나 두께가 post 표와 다르다")
        upright = TTFont(file_of(weight, "otf")).getGlyphSet() if oblique and file_of(weight, "otf").exists() else None
    for name in some:
        ca, cb, whole = B._contours(fonts["ttf"], name, a), root(name), None
        if abs(a[name].width - b[name].width) > 0.51:
            width.append(name)
        if ca and overlapped(ca):
            left.append(name)
        d, most = shifted(ca, cb), MOVED + SEATED * fonts["ttf"]["glyf"][name].isComposite()      # 겹친 획을 합친 글자는 점 구조가 달라 모양으로 견준다
        if d is None or d > most:
            whole = shape_of(ca)
            d = beyond(whole, shape_of(cb), most)
            if d:
                far.append(f"{name} {d:.2f}")
        if "otf" in fonts:
            drawn = strokes(o, name)           # 글자 명령에 적힌 폭은 그려야 읽힌다
            if not o[name].width == a[name].width == mine.CharStrings[name].width:
                wide.append(name)
            if upright and leaned(strokes(upright, name), drawn, k, mid) <= LEANED:      # 곧은 OTF는 곧은 TTF와 견주었으니 기울임은 그것을 민 것과 점마다 견준다
                continue
            d = beyond(shape_of(ca) if whole is None else whole, cubic_shape(drawn), 4.5 if name in same else 1.5)      # Allo는 두 형식의 곡선이 본래 조금 다르다(1.2.5에서 3단위 넘게 다른 글자는 없다: 거기에 점마다의 반올림을 더 본다)
            if d:
                curved.append(f"{name} {d:.2f}")
    out += [f"{face} TTF: {what} {len(v)}개({', '.join(v[:5])})" for what, v in (("겹친 채 남은 글리프", left), ("모양이 다른 글리프", far), ("폭이 다른 글리프", width)) if v]
    if "otf" in fonts:
        out += [f"{face} OTF: {what} {len(v)}개({', '.join(v[:5])})" for what, v in (("TTF와 모양이 다른 글리프", curved), ("폭이 다른 글리프", wide), ("그림 · 힌트가 Allo와 다른 Allo 글자", lost)) if v]
        apart = sorted(set(allo.getGlyphOrder()) - same)
        out += [f"{face} OTF: 폭이나 상자가 Allo와 다른 Allo 글자 {len(apart)}개({', '.join(apart[:5])})"] if apart else []
    return face, out


@functools.lru_cache(maxsize=1)
def lines(many=400):
    """배열을 견줄 글: 가변 글꼴의 커닝 조회마다 고르게 뽑은 짝, 결합 기호를 붙인 글자, 문장, 한자의 이체자."""
    var = B.TTFont(B.OUT, lazy=True)
    t, rnd, rev, out = var["GPOS"].table, Random(1), {g: chr(c) for c, g in sorted(var.getBestCmap().items(), reverse=True)}, []
    for i in sorted({i for r in t.FeatureList.FeatureRecord if r.FeatureTag == "kern" for i in r.Feature.LookupListIndex}):
        tables = []
        for st in B.extra_layout._subtables(t.LookupList.Lookup[i]):
            first, second = [k for k, g in enumerate(st.Coverage.glyphs) if g in rev], [g for g in st.ClassDef2.classDefs if g in rev] if st.Format == 2 else None
            tables += [(st, first, second)] if first and second != [] else []
        for _ in range(many if tables else 0):
            st, first, second = rnd.choice(tables)
            k = rnd.choice(first)
            b = rnd.choice(second) if second else rnd.choice(st.PairSet[k].PairValueRecord).SecondGlyph
            out += [rev[st.Coverage.glyphs[k]] + rev[b]] if b in rev else []
    out += [f"n{c}\u0301{c}\u0323H" for c in "aoieuAOgxßжкбЖαωηΩ가漢1"]
    out += ["He said, “Te quiero” (12:30) -> <-- => 로그인 -> 대시보드", '"버거"를 드시고…… 그래', "가…나, “가” ‘나’ (다) [라] {마} 5'10\" 3x4 1/2 A-B", "２０２６年　漢字（かな）・１２：３０", "fi fl ffi tt ff tf K-pop 1° ½ iíjĵ"]
    return out + [chr(c) + chr(v) + "一" for c, v in sorted(B.variants(var))[:40]]


def odd_layout(a, b, loc="", loc_b="", leaned=False, tol=2):
    """같은 글을 두 글꼴로 배열해 글리프 · 폭 · 기호의 자리가 같은지 본다(표를 떼어 내며 굵기에 따라 변하는 값이 잘못 굳으면 윤곽만 보아서는 알지 못한다). leaned: b가 a를 민 것이라 기호의 옆 자리는 보지 않는다.
    반환: 어긋난 것(hb-shape가 없으면 빈 목록). 두 글꼴이 저마다 정수로 맞추므로 tol단위까지는 같은 것으로 본다."""
    import verify_layout as V

    out = []
    for feats in V.FEATURES if V.HB else ():
        rows = zip(lines(), V.shape(a, lines(), feats, loc), V.shape(b, lines(), feats, loc_b))
        off = [t for t, p, q in rows if [r[0] for r in p] != [r[0] for r in q] or any(abs(x - y) > tol for r, s in zip(p, q) for x, y in zip((r[1], r[3]) if leaned else r[1:], (s[1], s[3]) if leaned else s[1:]))]
        out += [f"기능 '{feats}'에서 {len(off):,}줄({', '.join(map(repr, off[:3]))})"] if off else []
    return out


def odd_marks(weight, k, tol=2):
    """결합 기호를 얹은 글을 곧은 글꼴과 기울임 글꼴로 배열해, 어느 문자에서나 기호가 글자에 붙고 올라간 높이만큼 옆으로 밀렸는지 본다. 반환: 어긋난 것(hb-shape가 없으면 빈 목록)."""
    import json
    import shutil

    if not shutil.which("hb-shape"):
        return []
    out, marks = [], [0x301, 0x304, 0x323, 0x331, 0x30A]
    for script, lang, letters in (("Latn", "", "xAOg"), ("Cyrl", "", "жЖб"), ("Cyrl", "bg", "жЖ"), ("Grek", "", "αωΩ"), ("Hang", "", "가")):      # 글줄의 문자마다 규칙이 따로 적혀 있다. 한 줄에 섞으면 첫 글자의 것만 돈다
        rows, run = [], ",".join(f"{c:04X}" for b in letters for m in marks for c in (ord(b), m, 0x302))
        for oblique in (False, True):
            r = subprocess.run(["hb-shape", "--output-format=json", f"--script={script}", *([f"--language={lang}"] if lang else []), f"--unicodes={run}", str(file_of(weight, oblique=oblique))], capture_output=True, text=True, check=True)
            rows.append(json.loads(r.stdout))
        what, (p, q) = script + (" " + lang if lang else ""), rows
        if [g["g"] for g in p] != [g["g"] for g in q]:
            out.append(f"{what}: 글리프가 다르다")
            continue
        off = [f"{a['g']} {b['dx'] - a['dx'] - k * a['dy']:.1f}단위" for a, b in zip(p, q) if abs(b["dx"] - a["dx"] - k * a["dy"]) > tol or a["dy"] != b["dy"]]
        still = [a["g"] for a in p if not a["ax"] and not a["dx"] and not a["dy"]]      # 폭이 없는 기호가 제자리에 그려졌으면 붙임점이 돌지 않은 것이다
        out += [f"{what}: {' · '.join(off[:4])}"] if off else []
        out += [f"{what}: 글자에 붙지 않은 기호 {' · '.join(sorted(set(still))[:4])}"] if still else []
    return out


def _drawing(cs):
    """글자 명령에서 폭을 뺀 것(그림과 힌트). 나누어 담은 토막(subroutine)은 푼다."""
    from fontTools.cffLib.transforms import desubroutinizeCharString

    desubroutinizeCharString(cs)
    p = list(cs.program)
    k = next(i for i, v in enumerate(p) if isinstance(v, (str, bytes)))
    base = {"rmoveto": 2, "hmoveto": 1, "vmoveto": 1, "endchar": 0}.get(p[k], k - k % 2)      # 힌트 명령은 인수가 짝수 개다
    return p[k - base:]


def one(job):
    """굵기 하나를 만들고(check_only면 두고) 곧은 것과 기울임을 검사한다. 만든 것은 만들자마자, 통과한 것은 검사를 마치자마자 적어 둔다: 끊겨도 --left가 그 굵기부터 이어 한다.
    표본만 보거나 형식 일부만 본 것은 통과로 적지 않는다. 반환: 어긋난 것이 있는가."""
    w, formats, sample, check_only = job
    full, bad = set(formats) == set(FORMATS), False
    if not check_only:
        (OUT_DIR / f".{w}").unlink(missing_ok=True)
        _, n, t = make(w, formats)
        size = " · ".join(f"{e.upper()} {file_of(w, e).stat().st_size / 1e6:.2f}MB" for e in FORMATS if file_of(w, e).exists())
        print(f"굵기 {w}: 획을 합친 글리프 {n:,}개, {size}, 기울임까지 ({t:.0f}초)", flush=True)
        if full:
            sealed(w, made=True)
    elif full and not sample:
        sealed(w, ok=False)                              # 다시 보다가 끊기면 앞의 통과가 남지 않게
    for oblique in (False, True):
        face, out = check(w, sample, oblique, formats)
        print(f"굵기 {face} 검사: " + ("이상 없음" if not out else " / ".join(out)), flush=True)
        bad |= bool(out)
    if bad or full and not sample:
        sealed(w, ok=not bad)
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", default=",".join(map(str, identity.STYLES)))
    ap.add_argument("--formats", default=",".join(FORMATS))
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--sample", type=int, default=0, help="검사할 글리프 수(굵기마다 고르게, 0이면 전부)")
    ap.add_argument("--left", action="store_true", help="지금의 가변 글꼴에서 만들어 검사까지 통과한 굵기는 건너뛴다")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    ws = [w for w in map(int, a.weights.split(",")) if not (a.left and sealed(w))]
    formats = a.formats.split(",")
    identity.mark_source(OUT_DIR)                            # 만들다 만 것이 묶음에 들어가지 않게, 아홉 굵기가 모두 통과한 뒤에 다시 적는다
    with Pool(max(1, min(a.jobs, len(ws)))) as pool:
        wrong = any([*pool.imap(one, [(w, formats, a.sample, a.check_only) for w in ws])])
    left = [w for w in identity.STYLES if not sealed(w)]
    identity.mark_source(OUT_DIR, *([] if left else [B.OUT]))
    print("아홉 굵기 모두 지금의 가변 글꼴에서 만들어 검사를 통과했다" if not left else f"다시 만들거나 검사할 굵기: {' '.join(map(str, left))}", flush=True)
    for t in older():
        print(t, flush=True)
    raise SystemExit(1 if wrong else 0)


if __name__ == "__main__":
    main()
