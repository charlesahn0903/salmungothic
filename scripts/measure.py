#!/usr/bin/env python3
"""대상 라틴 글꼴과 후보 한글 글꼴의 메트릭을 재서 data/metrics.json에 쓴다.

    .venv/bin/python scripts/measure.py

잰 것(값은 글꼴 단위 그대로와 1000 em 환산을 함께 둔다):
- UPM, OS/2 typo·hhea·win 세로 치수, USE_TYPO_METRICS 비트, OS/2 sxHeight·sCapHeight
- 윤곽 실측: 'H' 위(대문자 높이), 'x' 위(소문자 높이), 'd' 위·'p' 아래
- 한글: 표본 음절의 잉크 위·아래(평균), 음절 폭(11,172자 최소·최대), 굵기별 획 두께
- 획 두께: 라틴은 'l' 기둥(x-height 절반 높이의 가로 주사선), 한글은 'ㅣ'(U+3163) 기둥과 '이' 속 ㅣ 기둥,
  가로획은 'ㅡ'(U+3161)와 '으' 속 ㅡ 두께(세로 주사선). 대비 = 세로획 ÷ 가로획.
- 대비(세리프): 'o'의 굵은 쪽(옆) ÷ 가는 쪽(위·아래), 'H' 기둥 ÷ 가로대
- 가변 축(fvar), GSUB·GPOS 기능 목록(대상 글꼴)

윤곽을 다각형으로 펴고 주사선과 만나는 구간을 감김수(nonzero)로 계산하므로, 가변 TTF처럼 윤곽이 겹쳐 있어도 잉크 구간이 맞게 나온다.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import identity  # noqa: E402
from catalog import FAMILIES, ROOT, available, path  # noqa: E402

OUT = ROOT / "data" / "metrics.json"
WEIGHTS = [100, 200, 300, 400, 500, 600, 700, 800, 900]
HANGUL_SAMPLE = "한국어글꼴가나다라마바사아자차카타파하를읽는빛"


# ── 윤곽 → 다각형 ──
class FlattenPen(BasePen):
    def __init__(self, glyphset, steps: int = 12):
        super().__init__(glyphset)
        self.steps = steps
        self.contours: list[list[tuple[float, float]]] = []
        self.cur: list[tuple[float, float]] = []

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur[-1]
        for i in range(1, self.steps + 1):
            t = i / self.steps
            mt = 1 - t
            x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
            y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
            self.cur.append((x, y))

    def _qCurveToOne(self, p1, p2):
        p0 = self.cur[-1]
        for i in range(1, self.steps + 1):
            t = i / self.steps
            mt = 1 - t
            x = mt**2 * p0[0] + 2 * mt * t * p1[0] + t**2 * p2[0]
            y = mt**2 * p0[1] + 2 * mt * t * p1[1] + t**2 * p2[1]
            self.cur.append((x, y))

    def _closePath(self):
        if len(self.cur) > 2:
            self.contours.append(self.cur)
        self.cur = []

    _endPath = _closePath


def outline(gs, gname):
    pen = FlattenPen(gs)
    gs[gname].draw(pen)
    return pen.contours


def bbox(contours):
    xs = [p[0] for c in contours for p in c]
    ys = [p[1] for c in contours for p in c]
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys)


def scan(contours, at: float, vertical: bool = False):
    """가로 주사선 y=at(vertical이면 세로 주사선 x=at)과 잉크가 겹치는 구간 목록. 감김수 0이 아닌 곳이 잉크다."""
    hits = []
    for c in contours:
        n = len(c)
        for i in range(n):
            a, b = c[i], c[(i + 1) % n]
            if vertical:
                a, b = (a[1], a[0]), (b[1], b[0])
            (x0, y0), (x1, y1) = a, b
            if (y0 <= at < y1) or (y1 <= at < y0):
                x = x0 + (at - y0) * (x1 - x0) / (y1 - y0)
                hits.append((x, 1 if y1 > y0 else -1))
    hits.sort()
    spans, wind, start = [], 0, None
    for x, d in hits:
        prev = wind
        wind += d
        if prev == 0 and wind != 0:
            start = x
        elif prev != 0 and wind == 0:
            if spans and start - spans[-1][1] < 0.5:  # 겹친 윤곽 경계의 틈은 잇는다
                spans[-1] = (spans[-1][0], x)
            else:
                spans.append((start, x))
    return spans


def r1(v):
    return None if v is None else round(v, 1)


# ── 글꼴 열기 ──
def glyphset(font: TTFont, loc: dict | None):
    if loc and "fvar" in font:
        return font.getGlyphSet(location=loc, normalized=False)
    return font.getGlyphSet()


def gname(font, ch):
    return font.getBestCmap().get(ord(ch))


def axes(font):
    if "fvar" not in font:
        return []
    names = font["name"]
    return [
        {"tag": a.axisTag, "min": a.minValue, "default": a.defaultValue, "max": a.maxValue,
         "name": names.getDebugName(a.axisNameID)}
        for a in font["fvar"].axes
    ]


def features(font, table):
    if table not in font or not font[table].table.FeatureList:
        return []
    return sorted({fr.FeatureTag for fr in font[table].table.FeatureList.FeatureRecord})


def vertical_metrics(font):
    os2, hhea, head = font["OS/2"], font["hhea"], font["head"]
    upm = head.unitsPerEm
    v = {
        "upm": upm,
        "typo": [os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap],
        "hhea": [hhea.ascent, hhea.descent, hhea.lineGap],
        "win": [os2.usWinAscent, os2.usWinDescent],
        "useTypoMetrics": bool(os2.fsSelection & (1 << 7)),
        "os2_xHeight": getattr(os2, "sxHeight", None),
        "os2_capHeight": getattr(os2, "sCapHeight", None),
    }
    return v


def latin_measure(font, gs):
    out = {}
    def top(ch):
        g = gname(font, ch)
        b = bbox(outline(gs, g)) if g else None
        return b
    H, x, d, p = top("H"), top("x"), top("d"), top("p")
    out["capHeight"] = r1(H[3]) if H else None
    out["xHeight"] = r1(x[3]) if x else None
    out["ascender"] = r1(d[3]) if d else None
    out["descender"] = r1(p[1]) if p else None
    # 'l' 기둥: x-height 절반 높이
    gl = gname(font, "l")
    if gl and out["xHeight"]:
        c = outline(gs, gl)
        b = bbox(c)
        spans = scan(c, out["xHeight"] / 2 + 0.37)
        cx = (b[0] + b[2]) / 2
        if spans:
            s = min(spans, key=lambda s: abs((s[0] + s[1]) / 2 - cx))
            out["stem_l"] = r1(s[1] - s[0])
    # 'o' 대비: 옆(굵은 쪽) ÷ 아래(가는 쪽)
    go = gname(font, "o")
    if go:
        c = outline(gs, go)
        b = bbox(c)
        mid_y = (b[1] + b[3]) / 2 + 0.37
        hs = scan(c, mid_y)
        vs = scan(c, (b[0] + b[2]) / 2 + 0.37, vertical=True)
        if len(hs) >= 2 and len(vs) >= 2:
            thick = (hs[0][1] - hs[0][0] + hs[-1][1] - hs[-1][0]) / 2
            thin = (vs[0][1] - vs[0][0] + vs[-1][1] - vs[-1][0]) / 2
            out["o_thick"], out["o_thin"] = r1(thick), r1(thin)
            out["o_contrast"] = round(thick / thin, 2) if thin else None
    # 'H' 기둥 ÷ 가로대
    gH = gname(font, "H")
    if gH and H:
        c = outline(gs, gH)
        b = bbox(c)
        hs = scan(c, H[3] * 0.25 + 0.37)
        vs = scan(c, (b[0] + b[2]) / 2 + 0.37, vertical=True)
        if hs and vs:
            stem = hs[0][1] - hs[0][0]
            bar = min(vs, key=lambda s: abs((s[0] + s[1]) / 2 - H[3] / 2))
            out["H_stem"], out["H_bar"] = r1(stem), r1(bar[1] - bar[0])
            out["H_contrast"] = round(stem / (bar[1] - bar[0]), 2)
    return out


def hangul_measure(font, gs):
    cmap = font.getBestCmap()
    out = {}
    tops, bots = [], []
    for ch in HANGUL_SAMPLE:
        g = cmap.get(ord(ch))
        if not g:
            continue
        b = bbox(outline(gs, g))
        if b:
            tops.append(b[3])
            bots.append(b[1])
    if not tops:
        return None
    out["ink_top"] = r1(sum(tops) / len(tops))
    out["ink_bottom"] = r1(sum(bots) / len(bots))
    out["ink_top_max"], out["ink_bottom_min"] = r1(max(tops)), r1(min(bots))
    g = cmap.get(ord("가"))
    out["advance_ga"] = r1(gs[g].width)

    def vstem_rightmost(ch):
        g = cmap.get(ord(ch))
        if not g:
            return None
        c = outline(gs, g)
        b = bbox(c)
        sp = scan(c, (b[1] + b[3]) / 2 + 0.37)
        return r1(sp[-1][1] - sp[-1][0]) if sp else None

    def hbar_bottom(ch):
        g = cmap.get(ord(ch))
        if not g:
            return None
        c = outline(gs, g)
        b = bbox(c)
        sp = scan(c, (b[0] + b[2]) / 2 + 0.37, vertical=True)
        return r1(sp[0][1] - sp[0][0]) if sp else None

    out["stem_i_jamo"] = vstem_rightmost("ㅣ")   # U+3163
    out["stem_i_in_syllable"] = vstem_rightmost("이")
    out["bar_eu_jamo"] = hbar_bottom("ㅡ")       # U+3161
    out["bar_eu_in_syllable"] = hbar_bottom("으")
    if out["stem_i_in_syllable"] and out["bar_eu_in_syllable"]:
        out["contrast_syllable"] = round(out["stem_i_in_syllable"] / out["bar_eu_in_syllable"], 2)
    return out


def syllable_advance_range(font):
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    widths = [hmtx[cmap[c]][0] for c in range(0xAC00, 0xD7A4) if c in cmap]
    if not widths:
        return None
    from collections import Counter
    common, n = Counter(widths).most_common(1)[0]
    return {"count": len(widths), "min": min(widths), "max": max(widths), "distinct": len(set(widths)),
            "mode": common, "mode_share": round(n / len(widths), 3)}


def outline_signature(font, gname):
    from fontTools.pens.recordingPen import RecordingPen
    pen = RecordingPen()
    font.getGlyphSet()[gname].draw(pen)
    return tuple(op for op, _ in pen.value), tuple(len(args) for _, args in pen.value)


def interpolation_compat(files: dict) -> dict:
    """고정 굵기 파일끼리 한글 음절의 윤곽 구조(명령 순서·점 수)가 모두 같은 비율. 같아야 가변으로 보간할 수 있다.
    대조: 가변 글꼴의 두 인스턴스는 100%, 서로 다른 글꼴은 2%로 나왔다(2026-12-01)."""
    ws = sorted(files)
    cm = files[ws[0]].getBestCmap()
    names = [cm[c] for c in range(0xAC00, 0xD7A4) if c in cm]
    same = 0
    for g in names:
        sigs = set()
        for w in ws:
            f = files[w]
            sigs.add(outline_signature(f, g) if g in f.getGlyphOrder() else None)
        same += len(sigs) == 1 and None not in sigs
    return {"weights": ws, "syllables": len(names), "compatible": same}


def measure_family(fid, fam):
    res = {"id": fid, "name": fam["name"], "role": fam["role"], "css": fam["css"], "weights": {}}
    if "variable" in fam:
        f = TTFont(path(fam["variable"]))
        res["file"], res["sha256"] = fam["variable"], identity.sha256(path(fam["variable"]))      # 어느 파일을 잰 값인지(package_allo가 본다)
        res["axes"] = axes(f)
        wght = next((a for a in res["axes"] if a["tag"] == "wght"), None)
        targets = [w for w in WEIGHTS if wght and wght["min"] <= w <= wght["max"]] or [None]
        files = {w: f for w in targets}
    else:
        files = {w: TTFont(path(p)) for w, p in sorted(fam["statics"].items())}
        res["file"] = fam["statics"]
        res["axes"] = []
    first = next(iter(files.values()))
    if "statics" in fam and len(files) > 1 and fam["role"] != "target":
        res["interp_compat"] = interpolation_compat(files)
    res["vertical"] = vertical_metrics(first)
    res["syllables"] = syllable_advance_range(first)
    if fam["role"] == "target":
        res["gsub"] = features(first, "GSUB")
        res["gpos"] = features(first, "GPOS")
    # 이름 붙은 인스턴스 이름(ELSH 등 축 값 이름 확인용)
    if "fvar" in first:
        nm = first["name"]
        res["instances"] = [
            {"name": nm.getDebugName(i.subfamilyNameID), "coords": i.coordinates} for i in first["fvar"].instances
        ]
    # opsz 축이 있으면 opsz별 대문자·소문자 높이와 'l' 두께(wght 400)를 따로 잰다(Allo: 소문자 높이가 opsz에 따라 바뀐다).
    opsz = next((a for a in res["axes"] if a["tag"] == "opsz"), None)
    if opsz:
        prof = {}
        for o in sorted({opsz["min"], opsz["default"], 20.0, 24.0, opsz["max"]}):
            lat = latin_measure(first, glyphset(first, {"wght": 400, "opsz": o}))
            prof[f"{o:g}"] = {k: lat.get(k) for k in ("capHeight", "xHeight", "stem_l")}
        res["opsz_profile"] = prof
    for w, f in files.items():
        loc = {"wght": w} if ("fvar" in f and w is not None) else None
        gs = glyphset(f, loc)
        entry = {"latin": latin_measure(f, gs)}
        h = hangul_measure(f, gs)
        if h:
            entry["hangul"] = h
        res["weights"][str(w if w is not None else 400)] = entry
    return res


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    data = {}
    only = sys.argv[1:]
    if set(only) - set(FAMILIES):
        raise SystemExit(f"모르는 이름: {' '.join(sorted(set(only) - set(FAMILIES)))}: 쓸 수 있는 것: {' '.join(FAMILIES)}")
    for i, (fid, fam) in enumerate(FAMILIES.items(), 1):
        if only and fid not in only:
            continue
        print(f"[{i}/{len(FAMILIES)}] {fid}", flush=True)
        if not available(fam):
            print("  파일 없음: 건너뜀", flush=True)
            continue
        data[fid] = measure_family(fid, fam)
    if only and OUT.exists():
        old = json.loads(OUT.read_text())
        old.update(data)
        data = old
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    print(f"→ {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
