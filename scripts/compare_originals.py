#!/usr/bin/env python3
"""우리 글꼴을 두 원본의 배포물과 항목마다 견준다 → docs/comparison.md. 원본에 있는데 우리에게 없는 것이 하나라도 있으면(까닭을 적어 둔 것은 빼고) 종료코드 1.

    .venv/bin/python -I scripts/compare_originals.py --slices <CSS> <CSS>   # 표를 다시 만든다(약 1분). 가변 · 고정 굵기 · 웹용 파일이 먼저 있어야 한다
    .venv/bin/python -I scripts/compare_originals.py --print                # 파일을 쓰지 않고 화면에만(--slices 없이도 된다)

--slices: 나눈 웹 글꼴의 CSS 둘. 배포물 zip에는 없고 npm 꾸러미에 있다(판은 scripts/sources.json의 것): pretendard의 dist/web/variable/pretendardvariable-dynamic-subset.css와
          pretendard-jp의 dist/web/variable/pretendardvariable-jp-dynamic-subset.css. 한 페이지가 받는 양을 견준다.

견주는 것: 글자, OpenType 기능, 언어별 모양, 커닝 · 결합 기호, 축, 굵기와 기울임, 파일 꼴, 세로 치수, 파일 크기, 한 페이지를 보일 때 받는 양.
원본의 파일은 받아 둔 배포물(sources/)이다. 견주는 도구는 우리 것과 원본에 똑같이 쓴다. 기능이 '있는가'만 보고(번호를 옮긴 것은 옮긴 번호로), 결과가 같은가는 verify_layout.py가 본다.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import unicodedata as U
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_allo as B  # noqa: E402
import build_static  # noqa: E402
import build_web  # noqa: E402
import extra_layout as L  # noqa: E402
import identity  # noqa: E402
import package_allo  # noqa: E402
from catalog import FAMILIES, ROOT, path  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from measure import bbox, outline, scan  # noqa: E402

DOC = ROOT / "docs" / "comparison.md"
PRETENDARD = B.KR_PATH.parents[2]                 # 배포물을 푼 폴더: 파일의 꼴을 센다
JP = B.JP_PATH.parents[2]
ALLO = path(FAMILIES["allo"]["variable"]).parents[1]
# Pretendard에 있지만 옮기지 않은 기능과 까닭. 여기 없는 기능이 빠지면 실패다. Allo의 기능은 하나도 빠지면 안 된다
LEFT_OUT = {"ss05": "한글 높이의 문장 부호: 늘 켜 둔다(calt · rclt). 우리 글꼴의 ss05는 Allo의 둥근 점이다", "ss16": "사설 영역 아이콘의 점(글자가 아니다)",
            "jp78": "일본 옛 자형: 한국 자형을 쓴다", "jp83": "일본 옛 자형: 한국 자형을 쓴다", "jp90": "일본 옛 자형: 한국 자형을 쓴다", "nlck": "일본 인쇄 표준 자형: 한국 자형을 쓴다"}
SUMS = {"ss01": ("cv03", "cv04"), "ss02": ("cv02",)}      # Pretendard에서 다른 기능 몇을 한꺼번에 켜는 기능. 같은 번호가 Allo에서는 다른 뜻이라 따로 적는다
NOT_MADE = ("글꼴 편집기로 여는 작업 파일은 없다. Allo(UFO · designspace)와 Pretendard(glyphspackage)는 저장소에 두고 있다. 이 글꼴은 두 원본의 글꼴 파일에서 `scripts/`의 스크립트로 바로 만든다.",
            "사설 영역의 아이콘은 넣지 않았다. 정해진 뜻이 없는 코드라 글꼴을 바꾸면 다른 그림이 된다.",
            "WOFF 1.0은 만들지 않는다. Allo도 웹용은 WOFF2만 낸다.",
            f"웹에서 가변 글꼴의 기울임은 따로 부른다(`{build_web.slug('oblique')}`의 `variable.css`). Allo의 npm 꾸러미에는 함께 들어 있다. 글자가 많아 기울임의 파일이 가변 글꼴보다 크기 때문이다.",
            "라틴 문자 · 숫자에 붙여 쓴 화살표(`a->b`)는 바꾸지 않는다. Allo를 따른 것이고, Pretendard는 바꾼다. 띄어 쓰거나 한글에 붙여 쓰면 바뀐다.",
            "`-->` · `<--`는 짧은 화살표가 된다. Allo를 따른 것이고, Pretendard는 긴 화살표를 낸다.",
            "`0x10`처럼 16진수에 쓴 x는 ×로 바꾸지 않는다. Pretendard는 바꾼다.",
            "한자의 이체자 선택은 고를 그림이 이 글꼴에 있는 것만 싣는다. 나머지는 일본 자형이라 그림이 없고, 선택 문자가 무시되어 기본 글자가 나온다.")
BLOCKS = (("한글 음절", lambda c: 0xAC00 <= c <= 0xD7A3), ("한글 낱자", identity.jamo), ("한자", identity.hanja),
          ("라틴 문자", lambda c: B.ud.script(chr(c)) == "Latn"), ("그리스 문자", lambda c: B.ud.script(chr(c)) == "Grek"), ("키릴 문자", lambda c: B.ud.script(chr(c)) == "Cyrl"),
          ("가나", lambda c: B.ud.script(chr(c)) in ("Hira", "Kana")), ("결합 기호", lambda c: U.category(chr(c)) in ("Mn", "Me")), ("숫자 · 문장 부호 · 기호", lambda c: True))


def tags(font, table):
    """규칙이 하나라도 든 기능(Pretendard의 rlig는 이름만 있고 비어 있다)."""
    return sorted({r.FeatureTag for r in font[table].table.FeatureList.FeatureRecord if r.Feature.LookupListIndex}) if table in font else []


def seats_of(kr, tag, whose):
    """원본의 기능 tag의 일을 우리 글꼴에서 맡은 기능 번호(모두 있어야 한다). Allo의 것은 번호가 그대로다."""
    if whose == "Allo":
        return {tag}
    if tag in SUMS:
        rules = lambda t: {g: h for m in L.singles(kr).get(t, ()) for g, h in m.items()}  # noqa: E731
        assert rules(tag) == {g: h for t in SUMS[tag] for g, h in rules(t).items()}, f"{tag}가 {SUMS[tag]}를 묶은 것이 아니다"
        return {x for t in SUMS[tag] for x in seats_of(kr, t, whose)}
    return {t for t, (src, _) in L.FRESH.items() if src == tag} | {a for p, a in L.SAME_USE if p == tag} or {tag}


def languages(font):
    """언어별 모양(locl)을 둔 언어."""
    out = set()
    for r in font["GSUB"].table.ScriptList.ScriptRecord:
        for ls in r.Script.LangSysRecord:
            if any(font["GSUB"].table.FeatureList.FeatureRecord[i].FeatureTag == "locl" for i in ls.LangSys.FeatureIndex):
                out.add(ls.LangSysTag.strip())
    return sorted(out)


def kerning(font):
    """커닝 규칙의 수: (낱짝, 무리 짝에서 값이 있는 칸)."""
    t = font["GPOS"].table
    one = many = 0
    for i in sorted({i for r in t.FeatureList.FeatureRecord if r.FeatureTag == "kern" for i in r.Feature.LookupListIndex}):
        for st in L._subtables(t.LookupList.Lookup[i]):
            if type(st).__name__ != "PairPos":
                continue
            if st.Format == 1:
                one += sum(len(p.PairValueRecord) for p in st.PairSet)
            else:
                many += sum(1 for a in st.Class1Record for b in a.Class2Record if any(getattr(b.Value1, k, 0) for k in ("XAdvance", "XPlacement")))
    return one, many


def attachments(font):
    """결합 기호가 붙는 바탕 글자의 수와 기호의 수."""
    t, base, mark = font["GPOS"].table, set(), set()
    for lk in t.LookupList.Lookup:
        for st in L._subtables(lk):
            if type(st).__name__ == "MarkBasePos":
                base |= set(st.BaseCoverage.glyphs)
                mark |= set(st.MarkCoverage.glyphs)
    return len(base), len(mark)


def tally(names):
    """글꼴 파일의 수: {꼴: 수}. 가변 글꼴은 따로 센다."""
    return Counter(("가변 " if "Variable" in n or "VF" in n else "") + n.rsplit(".", 1)[1].upper() for n in names)


def files(folder, *skip):
    """폴더 안의 글꼴 파일 수."""
    return tally(f.name for f in folder.rglob("*") if f.suffix in (".ttf", ".otf", ".woff", ".woff2") and not f.name.startswith(".") and not any(k in f.as_posix() for k in skip))


def counted(n):
    return " · ".join(f"{k} {v}" for k, v in sorted(n.items(), key=lambda t: (t[0].startswith("가변"), t[0]))) or "-"


def stroke(font, w, letter, high):
    """획 두께 ÷ 글자 높이(%): letter의 가운데 높이에서 잰 획, high의 높이."""
    loc = {"wght": w, **({"ROND": 0} if any(x.axisTag == "ROND" for x in font["fvar"].axes) else {})}
    gs, cm = font.getGlyphSet(location=loc, normalized=False), font.getBestCmap()
    c, h = outline(gs, cm[ord(letter)]), bbox(outline(gs, cm[ord(high)]))
    b = bbox(c)
    a, z = scan(c, (b[1] + b[3]) / 2)[0]
    return 100 * (z - a) / (h[3] - h[1])


def kinds(cm):
    n = Counter(next(k for k, f in BLOCKS if f(c)) for c in cm if U.category(chr(c)) != "Co")
    return {k: n[k] for k, _ in BLOCKS}


# ── 한 페이지가 받는 양 ──
def theirs_page(font, slices, cps, memo):
    """Pretendard의 나눈 웹 글꼴이 받는 양: 배포된 CSS의 글자 범위대로 받아 둔 글꼴을 잘라 잰다(배포물 zip에는 나눈 파일이 들어 있지 않다)."""
    total, parts = 0, build_web.need(slices, cps)
    for _, sp in parts:
        key = (font, tuple(sp))
        if key not in memo:
            with tempfile.TemporaryDirectory() as d:
                a = Path(d) / "a.ttf"
                subprocess.run(["hb-subset", str(font), "--unicodes=" + ",".join(f"{x:X}-{y:X}" for x, y in sp), "--layout-features=*", "-o", str(a)], check=True)
                f = TTFont(a)
                f.flavor = "woff2"
                f.save(a.with_suffix(".woff2"))
                memo[key] = a.with_suffix(".woff2").stat().st_size
        total += memo[key]
    return len(parts), total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--print", action="store_true", dest="show")
    ap.add_argument("--slices", nargs=2, metavar=("PRETENDARD", "PRETENDARD_JP"), help="두 원본의 나눈 웹 글꼴 CSS")
    a = ap.parse_args()
    if not a.slices and not a.show:
        ap.error("--slices가 없으면 한 페이지가 받는 양을 재지 못한다: 그 절이 빠진 문서로 덮어쓰지 않는다(화면에만 보려면 --print)")
    v = identity.VERSIONS
    fonts = {f"Allo {v['allo']}": path(FAMILIES["allo"]["variable"]), f"Pretendard {v['pretendard']}": B.KR_PATH, f"Pretendard JP {v['pretendardjp']}": B.JP_PATH, identity.FAMILY: B.OUT}
    font = {n: TTFont(p, lazy=True) for n, p in fonts.items()}
    cmap = {n: set(f.getBestCmap()) for n, f in font.items()}
    us, rows, bad = identity.FAMILY, [], []
    row = lambda what, by: rows.append([what] + [by[n] if isinstance(by, dict) else by(n) for n in fonts])  # noqa: E731
    row("글자", lambda n: f"{sum(1 for c in cmap[n] if U.category(chr(c)) != 'Co'):,}")
    by = {n: kinds(cmap[n]) for n in fonts}
    for k, _ in BLOCKS:
        row(f"· {k}", lambda n, k=k: f"{by[n][k]:,}" if by[n][k] else "-")
    # 빠진 글자: 사설 영역(아이콘)만 빼고 하나도 없어야 한다
    for n in list(fonts)[:3]:
        lost = sorted(c for c in cmap[n] - cmap[us] if U.category(chr(c)) != "Co")
        bad += [f"{n}에 있는데 없는 글자 {len(lost)}자: {' '.join(f'U+{c:04X}' for c in lost[:12])}"] if lost else []
    # 기능: 그 일을 맡은 기능이 우리 글꼴에 모두 있거나, 까닭이 적힌 것이어야 한다
    have = {n: (set(tags(font[n], "GSUB")), set(tags(font[n], "GPOS"))) for n in fonts}
    row("모양을 바꾸는 기능", lambda n: f"{len(have[n][0])}가지")
    row("자리를 바꾸는 기능", lambda n: " · ".join(f"`{t}`" for t in sorted(have[n][1])))
    left = set()
    for n in list(fonts)[:3]:
        whose = n.split()[0]
        skip = set() if whose == "Allo" else set(LEFT_OUT)
        gone = {t for t in have[n][0] if t in skip or not seats_of(font[n], t, whose) <= have[us][0]} | (have[n][1] - have[us][1])
        left |= gone & skip
        bad += [f"{n}에 있는데 없는 기능: {sorted(gone - skip)}"] if gone - skip else []
    row("언어별 모양", lambda n: " · ".join(languages(font[n])) or "-")
    row("한자의 이체자 선택(글자 + 선택 문자)", lambda n: f"{len(B.variants(font[n])):,}" if B.variants(font[n]) else "-")
    for n in list(fonts)[:3]:
        gone = set(languages(font[n])) - set(languages(font[us])) - {"JAN", "KOR", "ZHS", "ZHT", "ZHH"}
        bad += [f"{n}에 있는데 없는 언어별 모양: {sorted(gone)}"] if gone else []
    kern = {n: kerning(font[n]) for n in fonts}
    row("커닝 규칙(낱짝 + 무리 짝)", lambda n: f"{kern[n][0]:,} + {kern[n][1]:,}")
    mark = {n: attachments(font[n]) for n in fonts}
    row("결합 기호가 붙는 글자 × 기호", lambda n: f"{mark[n][0]:,} × {mark[n][1]:,}")
    def range_of(n, letter, high):
        ax = next(x for x in font[n]["fvar"].axes if x.axisTag == "wght")
        return " - ".join(f"{stroke(font[n], w, letter, high):.1f}" for w in (ax.minValue, ax.maxValue)) if ord(letter) in cmap[n] else "-"

    row("라틴의 획 두께(가장 가는 것 - 굵은 것, 대문자 높이의 %)", lambda n: range_of(n, "l", "H"))
    row("한글의 획 두께(〃, '한' 높이의 %)", lambda n: range_of(n, "ㅣ", "한"))
    row("축", lambda n: " · ".join(f"`{x.axisTag}` {x.minValue:g}-{x.maxValue:g}" for x in font[n]["fvar"].axes))
    # 고정 굵기 · 기울임 · 파일 꼴
    ups, obl = [sorted(w for w, o in build_static.FACES if o == s and all(build_static.file_of(w, e, o).exists() for e in build_static.FORMATS)) for s in (False, True)]
    allo_static = [f.stem for f in (ALLO / "otf").glob("*.otf")]
    kr_static, jp_static = ({f.stem for f in (d / "public" / "static").rglob("*.*tf")} for d in (PRETENDARD, JP))
    count = lambda names: (sum("Oblique" not in x for x in names), sum("Oblique" in x for x in names))  # noqa: E731
    faces_of = dict(zip(fonts, (count(allo_static), count(kr_static), count(jp_static), (len(ups), len(obl)))))
    row("고정 굵기 / 기울임", lambda n: f"{faces_of[n][0]} / {faces_of[n][1] or '-'}")
    if faces_of[us][0] < 9 or faces_of[us][1] < 9:
        bad.append(f"고정 굵기 {faces_of[us][0]}가지, 기울임 {faces_of[us][1]}가지: 아홉씩이어야 한다")
    desk = Counter({e.upper(): sum(build_static.file_of(w, e, o).exists() for w, o in build_static.FACES) for e in ("ttf", "otf")}) + Counter({"가변 TTF": 1})
    row("설치용 파일(수)", dict(zip(fonts, (counted(files(ALLO, "webfonts")), counted(files(PRETENDARD / "public")), counted(files(JP / "public")), counted(desk)))))
    pack = {k: build_web.OUT_DIR / build_web.slug(k) for k in build_web.PACKS}
    whole = {(k, f) for k, d in pack.items() if (d / "whole.css").exists() for f in re.findall(r"files/([^']+)", (d / "whole.css").read_text(encoding="utf-8"))}      # 둥근 정도가 있는 것과 없는 것은 이름이 같다
    row("웹용 파일(나누지 않은 것, 수)", dict(zip(fonts, (counted(files(ALLO / "webfonts")), counted(files(PRETENDARD / "web", "subset")), counted(files(JP / "web", "subset")), counted(tally(f for _, f in whole))))))
    # 자주 쓰는 글자만 담은 파일: Pretendard의 공식 서브셋에 있는 글자가 하나도 빠지지 않아야 한다
    part = re.findall(r"files/([^']+)", (pack["static"] / "subset.css").read_text(encoding="utf-8"))
    small = {n: next((f for f in fs if "-Regular" in f.name), None) for n, fs in ((n, sorted(d.rglob("*.subset.woff2"))) for n, d in zip(fonts, (ALLO, PRETENDARD, JP)))}
    small[us] = next((pack["static"] / "files" / f for f in part if "-Regular-" in f), None)
    held = {n: {c for c in TTFont(f, lazy=True).getBestCmap() if U.category(chr(c)) != "Co"} if f else set() for n, f in small.items()}
    row("자주 쓰는 글자만 담은 WOFF2(글자 · 음절, Regular의 크기)", lambda n: f"{len(held[n]):,}자 · {sum(0xAC00 <= c <= 0xD7A3 for c in held[n]):,}자, {small[n].stat().st_size / 1e3:.0f}KB" if small[n] else "-")
    bad += [f"{n}의 서브셋에 있는데 없는 글자 {len(held[n] - held[us])}자" for n in list(fonts)[:3] if held[n] - held[us]]
    line = lambda f: (f["hhea"].ascent, f["hhea"].descent, f["hhea"].lineGap)  # noqa: E731
    row("줄 높이(위 / 아래, em)", lambda n: f"{line(font[n])[0] / font[n]['head'].unitsPerEm:.3f} / {-line(font[n])[1] / font[n]['head'].unitsPerEm:.3f}")
    if line(font[us]) != line(font[list(fonts)[0]]):
        bad.append("줄 높이가 Allo와 다르다")
    row("문서에 심기", lambda n: "제한 없음" if font[n]["OS/2"].fsType == 0 else f"제한 값 {font[n]['OS/2'].fsType}")
    row("가변 글꼴 파일(MB)", lambda n: f"{Path(fonts[n]).stat().st_size / 1e6:.1f}")

    row("고정 굵기 Regular 파일(MB)", dict(zip(fonts, (f"{next(f for f in ALLO.rglob('Allo-Regular.otf')).stat().st_size / 1e6:.1f}", *(f"{next((d / 'public').rglob('*-Regular.ttf')).stat().st_size / 1e6:.1f}" for d in (PRETENDARD, JP)),
                                                f"{build_static.file_of(400).stat().st_size / 1e6:.1f}" if build_static.file_of(400).exists() else "-"))))

    web = [next(iter(sorted(d.rglob("*-Regular.woff2"), key=lambda f: "subset" in f.as_posix())), None) for d in (ALLO, PRETENDARD, JP)] + [build_static.file_of(400, "woff2")]
    row("고정 굵기 Regular WOFF2(MB)", dict(zip(fonts, (f"{f.stat().st_size / 1e6:.2f}" if f and f.exists() else "-" for f in web))))

    page = []
    if a.slices:
        cut, jcut = (build_web.faces(Path(f).read_text(encoding="utf-8")) for f in a.slices)
        row("나눈 웹 글꼴의 조각 수(가변 글꼴 하나)", dict(zip(fonts, ("-", str(len(cut)), str(len(jcut)), str(len(build_web.faces((pack["fixed"] / "index.css").read_text(encoding="utf-8"))))))))
        fixed = {w: next(PRETENDARD.rglob(f"Pretendard-{s}.ttf")) for w, s in ((400, "Regular"), (700, "Bold"))}
        memo = {}
        for what, text in package_allo.samples().items():
            cps = {ord(c) for c in text if c > " "}
            ours = {**{name: build_web.page(kind, [css], text) for _, name, kind, css in package_allo.PAGES}, "굵기 둘(400 · 700)": build_web.page("static", ["400.css", "700.css"], text)}
            one, two = theirs_page(fixed[400], cut, cps, memo), theirs_page(fixed[700], cut, cps, memo)
            theirs = {"가변": theirs_page(B.KR_PATH, cut, cps, memo), "굵기 하나(400)": one, "굵기 둘(400 · 700)": (one[0] + two[0], one[1] + two[1])}
            for k, (n, size) in ours.items():
                t = theirs.get(k)
                page.append([f"{what}({len(text):,}자, {len(cps):,}가지)", k, f"{size / 1e3:,.0f}KB · {n}개", f"{t[1] / 1e3:,.0f}KB · {t[0]}개" if t else "-"])

    # 우리 쪽 파일은 모두 지금의 가변 글꼴에서 나온 것이어야 한다. 앞 글꼴에서 만든 파일로 견준 표는 이 글꼴의 것이 아니다
    made = {"고정 굵기 글꼴": identity.source_off(build_static.OUT_DIR, B.OUT), **{f"웹 꾸러미({k})": build_web.off(k) for k in build_web.PACKS}}
    bad += [f"{what}: {why}" for what, why in made.items() if why]

    table = lambda head, body: "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in body])  # noqa: E731
    out = ["# 두 원본과의 비교", "", "> `scripts/compare_originals.py`가 만든 표다. 손으로 고치지 않고 다시 만든다.",
           f"> 우리 글꼴 {identity.FAMILY} {identity.version()}, 원본은 `scripts/sources.json`에 적은 판이다. 사설 영역(아이콘)은 세지 않는다.", "",
           table(["항목", *fonts], rows), "", "Pretendard에서 옮기지 않은 기능: " + "; ".join(f"`{t}` {LEFT_OUT[t]}" for t in sorted(left)) + ".", "",
           "원본과 다르게 둔 것:", "", *(f"- {t}" for t in NOT_MADE), "",
           "굵기 번호는 Allo의 것이다. 같은 번호라도 획 두께는 글꼴마다 다르므로, 가장 가는 것과 굵은 것의 획 두께를 함께 적었다.", "",
           "위에 적은 것 말고, 원본에 있는데 우리에게 없는 것: " + ("없다." if not bad else "")] + [f"- {t}" for t in bad]
    if page:
        out += ["", "## 한 페이지를 보일 때 받는 양", "", "나눈 웹 글꼴(WOFF2)에서 그 글에 쓰인 글자가 든 파일만 받을 때의 크기와 파일 수다.", "", table(["글", "쓰는 글꼴", us, "Pretendard"], page)]
    text = "\n".join(out) + "\n"
    print(text)
    if not a.show:                  # 표를 쓰지 않았으면 통과로 적지 않는다: 공개 묶음에 드는 것은 표다
        DOC.write_text(text, encoding="utf-8")
        identity.note_check("두 원본과의 비교", B.OUT, not bad)
    if bad:
        raise SystemExit("뒤처지는 것이 있다:\n" + "\n".join(f"  - {t}" for t in bad))


if __name__ == "__main__":
    main()
