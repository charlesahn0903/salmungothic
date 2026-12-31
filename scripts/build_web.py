#!/usr/bin/env python3
"""웹용 파일을 만든다: 글자 묶음(unicode-range)으로 나눈 WOFF2와 CSS, 나누지 않은 WOFF2, npm 꾸러미의 모양 → build/allo/web/

    .venv/bin/python -I scripts/build_web.py                  # 꾸러미 넷
    .venv/bin/python -I scripts/build_web.py --only fixed     # 하나만(fixed · rond · static · oblique)
    .venv/bin/python -I scripts/build_web.py --check-only     # 만든 것을 검사만
    .venv/bin/python -I scripts/build_web.py --left           # 지금의 글꼴에서 만들어 검사까지 통과한 꾸러미는 건너뛴다
    .venv/bin/python -I scripts/build_web.py --texts          # 통과한 꾸러미의 안내 글(README · package.json …)만 다시 쓴다

꾸러미 넷으로 나눈다: jsDelivr는 npm 꾸러미 하나가 150MB를 넘으면 그 안의 CSS까지 막는다(PACK_MAX).
  fixed   <이름>          가변 글꼴: 굵기 · 시각 크기. 둥근 정도는 기본값(50)에 고정해 용량이 절반이다
  rond    <이름>-rond     가변 글꼴: 굵기 · 시각 크기 · 둥근 정도
  static  <이름>-static   고정 굵기 아홉(scripts/build_static.py가 먼저 만들어 둔 것). 한두 굵기만 쓰는 곳에서는 이쪽이 가볍다
  oblique <이름>-oblique  고정 굵기 아홉의 기울임(font-style: italic). static과 font-family가 같아 함께 불러 쓴다. 가변 글꼴과 함께 쓸 때는 같은 파일을 가변 글꼴의 이름으로 적은 variable.css를 부른다
                          (Allo의 npm 꾸러미도 가변 글꼴에 고정 굵기의 기울임을 붙여 낸다)
꾸러미마다 index.css(나눈 것), whole.css(나누지 않은 것), files/, OFL.txt, LICENSE-Apache-2.0.txt, README.md, package.json, css.d.ts가 든다. static과 oblique에는 굵기마다의 CSS(400.css …)와
자주 쓰는 글자만 담은 subset.css도 있다. 그 글자는 Pretendard의 공식 서브셋에 있는 것과 라틴 묶음이다(small_of).

글자 묶음
- 라틴 묶음(Allo에 있는 글자 가운데 기본 라틴 · 문장 부호 · 화살표 · 수학 기호, 한글 높이로 옮기는 부호 전부): 커닝과 문맥 규칙(-> → 화살표)이 서로 걸리므로 한 파일에 둔다.
- 한글 · 한자 · 가나: 구글이 웹의 사용 빈도로 나눈 한국어 정의(sources/koreanslices/korean_default.txt, Apache-2.0)를 따른다. 빈도순이라 한 페이지가 받는 파일이 적다.
  정의를 옮겨 적은 CSS에는 출처와 바꾼 것을 적고 라이선스 전문을 함께 넣는다(Apache-2.0 제4조). 글꼴은 OFL이다.
- 그 정의에 없는 글자: 문자마다(그리스 · 키릴 · 라틴 확장 …), 한자는 코드 순서로 REST자씩.
- CSS에 적는 차례가 그림을 바꾼다. 크로뮴은 뒤에 적은 묶음부터, 그 묶음의 글자가 한 글줄에 하나라도 있으면 글줄을 통째로 그 파일로 배열해 본다. 셰이퍼(HarfBuzz)는 파일에 없는 글자를 바탕 글자 + 결합 기호로
  풀어 그리므로, 둘이 다 든 라틴 묶음을 먼저 쓰면 ę · ď · ģ · ư가 제 그림이 아닌 풀린 모양으로 나온다. 그래서 라틴 확장과 그리스 문자를 라틴 묶음보다 뒤에 적는다(plan). 어긋난 것이 없는지는 redrawn이 글자마다 본다.
- 결합 기호는 바탕이 되는 글자와 같은 파일에 있어야 제자리에 얹힌다(за́мок). 자주 쓰는 것(Allo에 있는 15개)은 라틴 묶음에 두고 그리스 · 키릴 · 라틴 확장의 묶음에도 함께 담는다.
  드물게 쓰는 것은 따로 묶고 거기에 기본 라틴 글자를 함께 담는다(크로뮴 · 파이어폭스는 그 파일로 그리고, 사파리는 이런 글자를 시스템 글꼴로 그린다).
- 묶음마다 다른 파일이라 이웃 글자를 보는 규칙은 묶음 안에서만 돈다. 한글 옆의 말줄임표(음…)를 한글 높이로 올리는 규칙이 그렇다 → 나눈 파일에는 한글 · 한자 · 가나의 글줄에서 다른 파일의 글자를 한글로 보는 규칙을 더한다(edge_dots).
파일 이름에는 내용의 해시를 붙인다: 새 판의 CSS가 브라우저에 남은 옛 조각과 섞이지 않는다.
글리프 고르기 · 축 고정은 HarfBuzz의 hb-subset이 한다(brew install harfbuzz, 14.2.0에서 확인).
"""
from __future__ import annotations

import argparse
import copy
import functools
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
import unicodedata as U
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_allo as B  # noqa: E402
import build_static  # noqa: E402
import identity  # noqa: E402
from catalog import FAMILIES, path  # noqa: E402

OUT_DIR = B.OUT_DIR / "web"
SRC = OUT_DIR / "src"                      # 나누기 앞의 글꼴(꾸러미에는 들지 않는다)
DEFS = B.ROOT / "sources" / "koreanslices" / "korean_default.txt"      # scripts/fetch_sources.py가 받아 두는 자리
REST = 130                                 # 정의에 없는 한자를 나누는 글자 수
DEFS_FROM = ("https://github.com/googlefonts/nam-files", "80f8e537a43ff6754810666709740dc18de8a17f", "slices/korean_default.txt")      # 정의의 출처: 저장소 · 커밋 · 파일
APACHE = "LICENSE-Apache-2.0.txt"          # 정의의 라이선스 전문(packaging/)
PACK_MAX, FILE_MAX = 150e6, 50e6           # jsDelivr의 npm 경로: 꾸러미 하나 · 파일 하나의 상한
FIXED = {"ROND": 50}
BASIC = ((0x20, 0x7E), (0xA0, 0xFF), (0x2BB, 0x2DD), (0x131, 0x131), (0x152, 0x153), (0x2000, 0x2BFF), (0xFEFF, 0xFFFD))     # 라틴 묶음의 범위(이 가운데 Allo에 있는 글자)
KINDS = (("phonetic", ((0x250, 0x2FF), (0x1D00, 0x1DBF))), ("cyrillic", ((0x400, 0x52F), (0x1C80, 0x1C8F), (0xA640, 0xA69F))), ("private", ((0xE000, 0xF8FF),)),
         ("greek", ((0x370, 0x3FF), (0x1F00, 0x1FFF))), ("latin-ext", ((0x100, 0x24F), (0x1E00, 0x1EFF), (0x2C60, 0x2C7F), (0xA720, 0xA7FF), (0xFB00, 0xFB06))))
OVER = ("greek", "latin-ext")              # 라틴 묶음보다 뒤에 적는 것: 라틴 묶음의 글자와 기호로 풀리는 글자가 들어 있다
WIDE = ("hang", "hani", "kana")            # 말줄임표가 한글 높이에 놓이는 글줄의 문자(OpenType의 이름표)
SMALL = B.KR_PATH.parents[2] / "web/static/woff2-subset/Pretendard-Regular.subset.woff2"      # Pretendard의 공식 서브셋(아홉 굵기의 글자가 같다)
UNPACK_MAX = 30 * 2 ** 20                  # 조금 지난 브라우저(크롬 144 · 삼성 인터넷 30 · 파이어폭스 134까지)가 WOFF2를 풀 때의 상한. 그 브라우저들의 소스에서 확인했고, 열어 보지는 못했다
TYPES = "css.d.ts"                         # 타입스크립트가 import한 CSS를 모르는 모듈로 보지 않게 하는 빈 선언
BASES = [*range(0x30, 0x3A), *range(0x41, 0x5B), *range(0x61, 0x7B), 0x25CC]      # 드물게 쓰는 결합 기호와 함께 담는 바탕 글자
PACKS = {"fixed": "", "rond": "-rond", "static": "-static", "oblique": "-oblique"}
FIXED_WEIGHTS = ("static", "oblique")      # 고정 굵기 글꼴로 만드는 꾸러미
CODE = ((("build_web.py", "make", "-texts"), ("build_allo.py", "glyphs_like"), ("extra_layout.py", "raised", "add_feature", "reorder"), ("identity.py", "css_banner", "apply")),
        (("build_web.py", "check", "-texts"), ("build_static.py", "odd_layout"), ("verify_layout.py", "shape", "FEATURES"), ("identity.py", "problems")))      # 만드는 코드 · 검사하는 코드(identity.sealed). 안내 글은 묶을 때마다 지금 만들 내용과 견준다(stale)
TRIM = 1.0            # 변화량을 줄일 때 받아들이는 어긋남(단위, 2048 em): 1000 em이면 0.5로 fontmake가 쓰는 값과 같다. 100px 크기에서 0.05px이다
FAR = 3.0             # 여러 축의 어긋남이 겹친 자리에서도 넘지 않아야 하는 거리(단위). 실측 최대 2.75: 100px 크기에서 0.15px이다


def slug(kind):
    return identity.NPM + PACKS[kind]


# ── 글자 묶음 ──
def read_defs(file):
    """구글의 글자 묶음 정의(nam-files의 textproto). 뒤로 갈수록 자주 쓰는 글자다. 반환: [코드 포인트 목록 …]."""
    out = [[int(x) for x in re.findall(r"codepoints:\s*(\d+)", s)] for s in re.findall(r"subsets\s*\{(.*?)\n\}", Path(file).read_text(encoding="utf-8"), re.S)]
    if not set(range(0xAC00, 0xD7A4)) <= {c for s in out for c in s}:
        raise RuntimeError(f"글자 묶음 정의에 한글 음절이 다 들어 있지 않다(받다 만 파일이다): {file}")
    return out


def spelled(c, own, space=True):
    """글자 c가 없는 파일(글자들 own)에서 셰이퍼가 대신 그리는 글자들. 없으면 None. HarfBuzz의 차례대로다: 정준 분해(바탕 글자가 없으면 그것도 푼다), 그다음에 빈칸은 U+0020(폭을 고친다), U+2011은 U+2010."""
    d = U.decomposition(chr(c)).split()
    if d and not d[0].startswith("<"):
        a, *more = (int(x, 16) for x in d)
        head = [a] if a in own else spelled(a, own, False)
        if head and own.issuperset(more):
            return head + more
    if space and U.category(chr(c)) == "Zs" and 0x20 in own:
        return [0x20]
    return [0x2010] if space and c == 0x2011 and 0x2010 in own else None


def redrawn(slices, cmap):
    """나눈 CSS에서 제 묶음보다 먼저 쓰이는 묶음이 다른 그림으로 그릴 글자 [(글자, 그 묶음의 차례)]. slices: CSS에 적은 차례대로 묶음마다의 글자들."""
    home, out = {c: i for i, cps in enumerate(slices) for c in cps}, []
    for c, i in home.items():
        for k in range(i + 1, len(slices)):
            got = spelled(c, slices[k])
            if got and [cmap[x] for x in got] != [cmap[c]]:
                out.append((c, k))
    return out


def small_of(cmap, latin):
    """작은 파일(subset.css)에 담을 글자: Pretendard의 공식 서브셋에 있는 것과 라틴 묶음. 결합 기호는 그쪽에 있는 것만 담는다.
    담은 글자와 기호로 풀려 다른 그림으로 나올 글자는 그 글자까지 담는다(나머지는 다음 font-family로 넘어간다)."""
    theirs = set(B.TTFont(SMALL, lazy=True).getBestCmap())
    out = {c for c in cmap if c in theirs or c in latin and U.category(chr(c)) not in ("Mn", "Me")}
    while True:
        more = {c for c in cmap if c not in out and [cmap[x] for x in spelled(c, out) or [c]] != [cmap[c]]}
        if not more:
            return sorted(out)
        out |= more


def plan(cmap, basic, defs):
    """글자표를 묶음으로 나눈다: [(이름, 글자들, 그 파일에 함께 담을 글자들)]. CSS에 적는 차례이고, 뒤에 적은 것이 먼저 쓰인다: 자주 쓰는 것이 뒤에 오고, 라틴 묶음의 글자로 풀리는 것(OVER)이 그보다 뒤에 온다.
    뜻이 같은 한 글자로 풀리는 것(호환 한자 · 〈 · K)은 그 글자와 같은 묶음에 둔다: 다른 묶음에 있으면 그 글자의 그림으로 바뀐다. 빈칸은 모두 라틴 묶음에 둔다: 없으면 셰이퍼가 U+0020에 정해진 폭을 주어 U+3000이 넓어진다."""
    within = lambda c, spans: any(a <= c <= b for a, b in spans)
    marks = {c for c in cmap if U.category(chr(c)) in ("Mn", "Me")}
    usual = marks.intersection(basic)
    usual |= {c for c in marks if usual.issuperset(map(ord, U.normalize("NFD", chr(c))))}      # 자주 쓰는 기호로 풀리는 기호(U+0340 · 0341 · 0344)도 함께 다닌다
    latin = {c for c in basic if within(c, BASIC)} | usual | {c for c in cmap if U.category(chr(c)) == "Zs"}
    left = set(cmap) - latin - marks
    kinds = {name: {c for c in left if within(c, spans)} for name, spans in KINDS}
    left -= set().union(*kinds.values())
    twin = {}
    for c in left:
        d = U.decomposition(chr(c)).split()
        if len(d) == 1 and int(d[0], 16) in cmap:
            twin[c] = int(d[0], 16)
    left -= set(twin)
    known, out = {c for d in defs for c in d}, []

    def add(name, cps, extra=()):
        cps = set(cps)
        while more := {c for c, t in twin.items() if t in cps} - cps:
            cps |= more
        if cps:
            out.append((name, sorted(cps), sorted(set(extra) - cps)))

    rest = sorted(left - known)
    han = [c for c in rest if "Hani" in B.ud.script_extension(chr(c)) and U.category(chr(c))[0] == "L"]
    add("marks", marks - usual, [c for c in BASES if c in cmap])
    kind = lambda name: add(name, kinds[name], usual if name != "private" else ())  # noqa: E731
    for name, _ in KINDS:
        if name not in OVER:
            kind(name)
    add("symbols", set(rest) - set(han))
    for i in range(0, len(han), REST):
        add(f"han-{i // REST}", han[i:i + REST])
    for i, d in enumerate(defs):
        add(f"ko-{i}", left.intersection(d))
        left -= set(d)
    add("latin", latin)
    for name in OVER:
        kind(name)
    got = [c for _, cps, _ in out for c in cps]
    assert len(got) == len(set(got)) and set(got) == set(cmap), sorted(set(cmap) ^ set(got))[:9]
    return out


def credit():
    """나눈 CSS의 머리 주석과 꾸러미의 안내 문서에 적는 글: unicode-range의 바탕이 된 정의의 출처 · 바꾼 것 · 라이선스."""
    repo, commit, file = DEFS_FROM
    return [f"The unicode-range lists are based on {file} of {repo} (commit {commit[:7]}), licensed under the Apache License 2.0 (see {APACHE}).",
            "Modified: converted to unicode-range, limited to the characters of this font, and extended with groups of our own. That license covers the lists only; the fonts are under the OFL."]


def ranges(cps):
    out, run = [], []
    for c in sorted(cps) + [None]:
        if run and (c is None or c != run[-1] + 1):
            out.append(f"U+{run[0]:X}" + (f"-{run[-1]:X}" if len(run) > 1 else ""))
            run = []
        run.append(c)
    return ",".join(out)


# ── 글꼴 ──
def subset(src, out, *opts):
    subprocess.run(["hb-subset", str(src), "--layout-features=*", f"--name-IDs={identity.NAME_IDS}", "--name-languages=*", "--notdef-outline", *opts, "-o", str(out)], check=True)


def edge_dots(font):
    """나눈 파일에서 말줄임표를 한글 높이로 올리는 규칙. 본래 규칙은 옆에 한글이 있는지 보는데, 한글은 다른 파일에 있어 이 파일에서는 보이지 않는다.
    브라우저는 두 가지로 배열한다: 한 줄을 이 파일로 한 번 배열해 보고 없는 글자를 .notdef로 두거나(크로뮴), 파일이 바뀌는 자리에서 글을 끊어 조각만 배열한다(크로뮴 · 사파리 · 파이어폭스).
    그래서 한글 · 한자 · 가나의 글줄(WIDE)에만 규칙 둘을 더한다: ① 본래 규칙의 '한글'에 .notdef까지 넣은 것 ② 조각의 맨 앞(앞이 비었거나 빈칸뿐)에 놓인 말줄임표는 올린다. 바로 뒤나 빈칸 뒤에 이 파일의 글자가 오면(…and) 그대로 둔다.
    다른 문자의 글줄에는 본래 규칙만 둔다. 문자를 가리지 않고 걸면 한글이 없는 글에서도 올라간다: CSS가 자른 영문의 …, 글자가 다른 파일에 있는 Привет… · zł….
    사파리는 홀로 놓인 …의 문자를 문서의 언어로 정하므로(맥 WebKit에서 확인) 한글 뒤의 …을 올리려면 문서에 lang="ko"가 있어야 한다. 안내 문서에 적는다.
    붙임표(U+2010)는 올리지 않는다: 조각에 홀로 놓인 것이 브라우저가 줄 끝에 스스로 넣은 것인지 한글 옆에 직접 적은 것인지 이 파일에서는 구별되지 않는다. 직접 적은 것은 사파리 · 파이어폭스의 나눈 파일에서만 낮게 놓인다(굵기 400에서 112단위)."""
    from fontTools.otlLib import builder as otl
    from fontTools.ttLib.tables import otTables as ot

    cm, order, rev = font.getBestCmap(), font.getGlyphOrder(), font.getReverseGlyphMap()
    up = {g: h for h, g in B.extra_layout.raised(font).items()}
    dots = {cm[c]: up[cm[c]] for c in (0x2025, 0x2026) if cm.get(c) in up}
    space = {g for c, g in cm.items() if U.category(chr(c)) == "Zs" or c in (0x200B, 0x3164)}
    solid = set(order) - space - set(dots.values())
    letter = B.glyphs_like(font, lambda c: U.category(chr(c))[0] in "LN")
    gsub, hangul = font["GSUB"].table, cm[0xAC00]
    lookups, near = gsub.LookupList.Lookup, []
    own = len(lookups)
    is_dots = lambda st: getattr(st, "InputCoverage", None) and set(st.InputCoverage[0].glyphs) <= set(dots)  # noqa: E731
    for lk in [lk for lk in lookups if any(is_dots(getattr(st, "ExtSubTable", st)) for st in lk.SubTable)]:
        near.append(len(lookups))
        lookups.append(copy.deepcopy(lk))
        for cov in {id(c): c for st in lookups[-1].SubTable for st in [getattr(st, "ExtSubTable", st)] for c in [*st.BacktrackCoverage, *st.LookAheadCoverage] if hangul in c.glyphs}.values():
            cov.glyphs = [order[0]] + cov.glyphs
    if not near:
        raise RuntimeError("말줄임표를 한글 옆에서 올리는 규칙을 찾지 못했다")      # 일꾼 프로세스의 SystemExit는 주 프로세스에 전해지지 않는다
    inner = len(lookups)
    lookups.append(otl.buildLookup([otl.buildSingleSubstSubtable(dots)]))

    def sub(back, ahead, act):
        st = ot.ChainContextSubst()
        st.Format, cov = 3, lambda gl: otl.buildCoverage(sorted(gl, key=rev.__getitem__), rev)
        st.BacktrackCoverage, st.InputCoverage, st.LookAheadCoverage = [cov(b) for b in back], [cov(dots)], [cov(a) for a in ahead]
        st.BacktrackGlyphCount, st.InputGlyphCount, st.LookAheadGlyphCount = len(back), 1, len(ahead)
        r = ot.SubstLookupRecord()
        r.SequenceIndex, r.LookupListIndex = 0, inner
        st.SubstLookupRecord = [r] if act else []
        st.SubstCount = len(st.SubstLookupRecord)
        return st

    lk = ot.Lookup()
    lk.LookupType, lk.LookupFlag = 6, 0
    # 처음 맞는 것 하나만 쓴다: 앞의 넷은 '그대로 둔다'
    lk.SubTable = [sub([solid], [], False), sub([space, solid], [], False), sub([], [letter], False), sub([], [space, letter], False), sub([], [], True)]
    lk.SubTableCount = len(lk.SubTable)
    lookups.append(lk)
    gsub.LookupList.LookupCount = len(lookups)
    scripts, recs = gsub.ScriptList, gsub.FeatureList.FeatureRecord
    usual = next(r.Script.DefaultLangSys for r in scripts.ScriptRecord if r.ScriptTag == "DFLT")
    if {r.ScriptTag for r in scripts.ScriptRecord} & set(WIDE):
        raise RuntimeError("한글 · 한자 · 가나의 칸이 이미 있다: 거기에 더하도록 고쳐야 한다")
    for tag in WIDE:
        r = ot.ScriptRecord()
        r.ScriptTag, r.Script = tag, ot.Script()
        r.Script.DefaultLangSys, r.Script.LangSysRecord, r.Script.LangSysCount = copy.deepcopy(usual), [], 0
        scripts.ScriptRecord.append(r)
    scripts.ScriptRecord.sort(key=lambda r: r.ScriptTag)
    scripts.ScriptCount = len(scripts.ScriptRecord)
    for tag in ("calt", "rclt"):
        was = next(recs[i].Feature for i in usual.FeatureIndex if recs[i].FeatureTag == tag)
        B.extra_layout.add_feature(font, "GSUB", tag, [*was.LookupListIndex, *near, len(lookups) - 1], langs={(t, "dflt") for t in WIDE})
        for r in scripts.ScriptRecord:
            if r.ScriptTag in WIDE:                          # 같은 기능이 둘이면 앞의 것만 도므로 본래 것은 뗀다
                ls = r.Script.DefaultLangSys
                ls.FeatureIndex = [i for i in ls.FeatureIndex if recs[i].Feature is not was]
                ls.FeatureCount = len(ls.FeatureIndex)
    # 본래의 늘 켜진 규칙이 끝나는 자리에 끼운다: 올린 부호를 되돌리는 것(LOW) · 가운데 말줄임표(cv12) · 둥근 점(ss05)은 그 뒤에 돈다. 맨 끝에 두면 LOW가 되돌린 …이 다시 올라가고, ss05가 바꾼 …을 위의 규칙이 알아보지 못한다
    at = min(i for r in recs if r.FeatureTag == B.extra_layout.LOW for i in r.Feature.LookupListIndex)
    B.extra_layout.reorder(font, [*range(at), *range(own, len(lookups)), *range(at, own)])


def odd_dots(file):
    """나누기 앞의 글꼴(prepare가 낸 것)에서 말줄임표의 규칙이 글줄의 문자마다 제대로 도는가. 반환: 어긋난 것(hb-shape가 없으면 빈 목록). ◌는 이 글꼴에 없는 글자라, 다른 파일에 있는 이웃 노릇을 한다."""
    import verify_layout as V

    want = [("Hang", "…", True), ("Hang", "◌…", True), ("Hang", "…◌", True), ("Hang", "…and", False), ("Hani", "◌…", True), ("Hira", "…", True), ("Latn", "…", False), ("Latn", "◌…", False), ("Latn", "end…", False),
            ("Cyrl", "◌…", False), ("Grek", "◌…", False), ("Zyyy", "…", False)] if V.HB else []
    out = []
    for script, text, want_high in want:
        for more in ("", B.extra_layout.ROUND_TAG, B.extra_layout.LOW, f"{B.extra_layout.LOW},cv12"):      # 둥근 점을 켜도 높이는 같아야 한다. 부호를 되돌리는 기능을 켜면 어디서나 낮고, 가운데 말줄임표(cv12)를 함께 고르면 어디서나 높다
            high = "cv12" in more or want_high and B.extra_layout.LOW not in more
            r = subprocess.run(["hb-shape", "--no-positions", "--no-clusters", f"--features={more}", f"--script={script}", f"--text={text}", str(file)], capture_output=True, text=True, check=True).stdout
            out += [f"말줄임표의 높이가 다르다({' '.join(filter(None, (script, more)))} {text!r}): {r.strip()}"] if (".hang" in r) != high else []
    return out


def sources(kind):
    """꾸러미의 바탕 글꼴 [(이름, CSS의 font-family, font-weight, 나누지 않은 TTF)]."""
    if kind in FIXED_WEIGHTS:
        slanted = kind == "oblique"
        return [(identity.ps_name(w, slanted).split("-", 1)[1], identity.FAMILY, str(w), build_static.file_of(w, oblique=slanted)) for w in identity.STYLES]
    return [("VF", identity.VARIABLE, "100 900", SRC / "fixed.ttf" if kind == "fixed" else B.OUT)]


def made_from(kind):
    """꾸러미를 만든 글꼴 파일: 가변 글꼴 하나나, 고정 굵기 아홉(잘라 낼 TTF와 통째로 옮겨 담는 WOFF2)."""
    return [f.with_suffix(e) for *_, f in sources(kind) for e in (".ttf", ".woff2")] if kind in FIXED_WEIGHTS else [B.OUT]


def off(kind):
    """꾸러미가 지금의 글꼴에서 만들어 검사까지 마친 그대로인가. 아니면 까닭(맞으면 None). 배포 묶음과 시험 페이지가 담기 전에 본다."""
    why = identity.source_off(OUT_DIR / slug(kind), *made_from(kind))
    old = [] if why else stale(kind)
    return f"안내 글({' · '.join(old)})이 지금 만들 내용과 다르다(--texts를 붙이면 글만 다시 쓴다)" if old else why


def seal(kind, **now):
    """꾸러미마다 만든 것과 검사에 통과한 것을 따로 적어 두고 본다(identity.sealed)."""
    folder = OUT_DIR / slug(kind)
    return identity.sealed(OUT_DIR / f".{folder.name}", identity.inside(folder), made_from(kind), CODE, **now)


def cut_by(kind, file=None):
    """꾸러미를 나눈 글자 묶음 정의의 지문을 적어 두고(file: 방금 쓴 정의) 본다."""
    note = OUT_DIR / f".{slug(kind)}.defs"
    if file:
        note.write_text(identity.sha256(file) + "\n", encoding="utf-8")
    return note.read_text(encoding="utf-8").strip() if note.exists() else None


def older():
    """만들거나 통과한 뒤에 그 코드나 글자 묶음의 정의가 바뀐 꾸러미(공개용 묶음을 만들기 전에 다시 한다)."""
    was = {k: identity.older(OUT_DIR / f".{slug(k)}", CODE) for k in PACKS}
    was = {k: t or ("글자 묶음의 정의" if DEFS.exists() and cut_by(k) != identity.sha256(DEFS) else None) for k, t in was.items()}
    return [f"웹 꾸러미({k}): 그 뒤에 {t}가 바뀌었다: 다시 돌릴 것: scripts/build_web.py --only {k}{' --check-only' if t.startswith('검사') else ''}" for k, t in was.items() if t]


def stale(kind):
    """꾸러미의 글 가운데 지금 만들 내용과 다른 것의 이름."""
    folder = OUT_DIR / slug(kind)
    return [n for n, t in texts(kind, [f.name for f in folder.glob("*.css")]).items() if not (folder / n).exists() or (folder / n).read_text(encoding="utf-8") != t]


def refresh(kind):
    """안내 글 가운데 지금 만들 내용과 다른 것만 다시 쓴다. 반환: 다시 쓴 것의 이름."""
    folder, old = OUT_DIR / slug(kind), stale(kind)
    new = texts(kind, [f.name for f in folder.glob("*.css")])
    for n in old:
        (folder / n).write_text(new[n], encoding="utf-8")
    return old


def rewrite(kind):
    """검사까지 통과한 꾸러미의 안내 글만 지금 만들 내용으로 다시 쓴다. 조각과 CSS는 그대로다."""
    folder = OUT_DIR / slug(kind)
    if not seal(kind):
        raise SystemExit(f"{folder.name}: 만들어 검사까지 통과한 꾸러미가 아니다: 글만 다시 쓸 수 없다")
    old = refresh(kind)
    seal(kind, ok=True, kept=True)
    identity.mark_source(folder, *made_from(kind))
    print(f"{folder.name}: 다시 쓴 글 {' · '.join(old) or '없음'}", flush=True)


def prepare(job):
    """나누기 앞의 글꼴을 만든다: 말줄임표 규칙을 더하고, 이름표의 라이선스 칸은 짧은 안내로 바꾼다(OFL 전문은 꾸러미의 OFL.txt에 있다)."""
    whole, out, weight, slanted = job
    font = B.TTFont(whole)
    edge_dots(font)
    identity.apply(font, weight, full=False, oblique=slanted)
    font.save(out)
    return out


def lighten(src, out):
    """가변 글꼴의 변화량을 줄여 둔다. 나누기 앞에 한 번만 한다. 점의 변화량 가운데 이웃 점에서 셈할 수 있는 것을 뺀다(TrueType의 IUP). 어긋남은 묶음마다 TRIM단위까지 받아들인다 → 파일이 5-12% 준다.
    이미 줄여 둔 묶음(Allo의 글자)은 그대로 둔다(optimize가 건너뛴다)."""
    font = B.TTFont(src, recalcTimestamp=False)
    glyf, metrics = font["glyf"], font["hmtx"].metrics
    for g, tuples in font["gvar"].variations.items():
        pos, ctrl = glyf._getCoordinatesAndControls(g, metrics)
        for v in tuples:
            v.optimize(pos, ctrl.endPts, tolerance=TRIM, isComposite=glyf[g].isComposite())
    font.save(out)
    return out


def cut(job):
    """묶음 하나를 잘라 WOFF2로 낸다(글자가 None이면 통째로. 이미 압축해 둔 것이면 그대로 옮긴다). names: 이름표를 조각의 것으로 다시 쓸 (굵기, 기울임).
    piece: 글자 묶음의 조각인가. 조각의 이름에는 내용의 해시를 붙인다(판이 다른 조각이 섞이지 않는다). 혼자 쓰는 파일은 판이 바뀌어도 이름이 같다: next/font처럼 파일을 바로 가리키는 곳이 있다(Allo · Pretendard도 그렇다). 반환: (파일 이름, 크기)."""
    src, folder, stem, cps, extra, names, piece = job
    from fontTools.ttLib import TTFont

    out = folder / f"{stem}.woff2"
    if Path(src).suffix == ".woff2":
        shutil.copy2(src, out)
    else:
        tmp = folder / f"{stem}.ttf"
        if cps is None:
            shutil.copy2(src, tmp)
        else:
            subset(src, tmp, "--unicodes=" + ",".join(f"{c:X}" for c in [*cps, *extra]))
        font = TTFont(tmp, recalcTimestamp=False)
        if names:
            identity.apply(font, names[0], full=False, oblique=names[1])
        font.flavor = "woff2"
        font.save(out)
        tmp.unlink()
    final = folder / (f"{stem}.{hashlib.sha256(out.read_bytes()).hexdigest()[:8]}.woff2" if piece else out.name)
    out.rename(final)
    return final.name, final.stat().st_size


def face(kind, family, weight, file, cps=None):
    rows = [f"font-family:'{family}'", f"font-style:{'italic' if kind == 'oblique' else 'normal'}", f"font-weight:{weight}", "font-display:swap", f"src:url('./files/{file}') format('woff2')"] + ([f"unicode-range:{ranges(cps)}"] if cps else [])
    return "@font-face{" + ";".join(rows) + "}\n"


def make(kind, defs, pool):
    t0, folder = time.time(), OUT_DIR / slug(kind)
    why = kind in FIXED_WEIGHTS and identity.source_off(build_static.OUT_DIR, B.OUT)
    if why:
        raise SystemExit(f"고정 굵기 글꼴이 {why}: 먼저 scripts/build_static.py를 돌린다")
    identity.mark_source(folder)                             # 만들다 만 것이 배포 묶음에 들어가지 않게, 검사까지 마친 뒤에 다시 적는다
    (OUT_DIR / f".{folder.name}").unlink(missing_ok=True)
    if folder.exists():
        shutil.rmtree(folder)
    files = folder / "files"
    files.mkdir(parents=True)
    SRC.mkdir(parents=True, exist_ok=True)
    if kind == "fixed":
        subset(B.OUT, SRC / "fixed.ttf", "--unicodes=*", "--gids=*", "--glyph-names", "--no-prune-unicode-ranges", *(f"--variations={k}={v}" for k, v in FIXED.items()))
    fonts = sources(kind)
    light = [ttf if kind in FIXED_WEIGHTS else pool.apply(lighten, (ttf, SRC / f"{kind}-light.ttf")) for *_, ttf in fonts]
    ready = pool.map(prepare, [(ttf, SRC / f"{kind}-{name}.ttf", int(w) if kind in FIXED_WEIGHTS else None, kind == "oblique") for (name, _, w, _), ttf in zip(fonts, light)])
    cmap, picks = B.TTFont(fonts[0][3], lazy=True).getBestCmap(), {}
    for c, v in B.variants(B.TTFont(fonts[0][3], lazy=True)):      # 한자의 이체자를 고르는 선택 문자 {한자: {선택 문자 …}}. 그 한자가 든 조각에 함께 넣는다
        picks.setdefault(c, set()).add(v)
    up = set(B.extra_layout.raised(B.TTFont(fonts[0][3], lazy=True)).values())
    basic = {c for c in B.TTFont(path(FAMILIES["allo"]["variable"]), lazy=True).getBestCmap() if c in cmap} | {c for c, g in cmap.items() if g in up}
    parts = plan(cmap, basic, defs)
    jobs = [(src.with_suffix(".woff2") if kind in FIXED_WEIGHTS else src, files, f"{identity.PS_FAMILY}{'' if name == 'VF' else '-'}{name}", None, (), None, False) for (name, *_), src in zip(fonts, light)]
    if kind in FIXED_WEIGHTS:      # 한글이 함께 든 파일이라 말줄임표의 규칙을 더하지 않은 글꼴에서 자른다
        small = small_of(cmap, {c for n, cps, _ in parts if n == "latin" for c in cps})
        jobs += [(src, files, f"{identity.PS_FAMILY}-{name}-subset", small, (), (int(w), kind == "oblique"), False) for (name, _, w, _), src in zip(fonts, light)]
    n = len(jobs)
    more = [[*extra, *sorted({v for c in cps for v in picks.get(c, ())})] for _, cps, extra in parts]
    jobs += [(src, files, f"{name}-{p}", cps, m, None, True) for (name, *_), src in zip(fonts, ready) for (p, cps, _), m in zip(parts, more)]
    made = pool.map(cut, jobs, chunksize=1)
    note = lambda what, more=(): identity.css_banner(f"{what}. Full font package: {identity.URL or '(repository address)'}", more)
    # 묶음마다 아홉 굵기를 잇달아 적는다: 되풀이되는 글자 범위가 가까이 있어야 gzip이 줄인다(고정 굵기의 index.css 280KB → 53KB). 한 굵기 안의 차례는 그대로다
    rules = lambda ids, family=None: "".join(face(kind, family or fonts[i][1], fonts[i][2], made[n + i * len(parts) + j][0], sorted([*cps, *extra])) for j, (_, cps, extra) in enumerate(parts) for i in ids)
    every = range(len(fonts))
    sheets = {"index.css": note("split by unicode-range", credit()) + rules(every), "whole.css": note("whole files") + "".join(face(kind, family, w, made[i][0]) for i, (_, family, w, _) in enumerate(fonts))}
    if kind in FIXED_WEIGHTS:
        sheets.update({f"{fonts[i][2]}.css": note(f"weight {fonts[i][2]}, split by unicode-range", credit()) + rules([i]) for i in every})
        sheets["subset.css"] = note(f"the {len(small):,} most used characters") + "".join(face(kind, family, w, made[len(fonts) + i][0]) for i, (_, family, w, _) in enumerate(fonts))
    if kind == "oblique":
        sheets["variable.css"] = note(f"split by unicode-range, under the family name of the variable font ({identity.VARIABLE})", credit()) + rules(every, identity.VARIABLE)
    for name, text in sheets.items():
        (folder / name).write_text(text, encoding="utf-8")
    for name, text in texts(kind, sheets).items():      # CSS를 쓴 뒤에 채운다: 나누지 않은 파일을 whole.css에서 찾아 푼 크기를 적는다
        (folder / name).write_text(text, encoding="utf-8")
    seal(kind, made=True)
    total = sum(f.stat().st_size for f in folder.rglob("*") if f.is_file())
    sizes = sorted(s for _, s in made[n:])
    print(f"{slug(kind)}: 묶음 {len(parts)}개 × 글꼴 {len(fonts)}개, 조각 하나 {sizes[0] / 1e3:.0f}-{sizes[-1] / 1e3:.0f}KB(중앙값 {sizes[len(sizes) // 2] / 1e3:.0f}KB) · 라틴 조각 "
          f"{made[n + [p for p, *_ in parts].index('latin')][1] / 1e3:.0f}KB · 조각 합계 {sum(sizes) / 1e6:.1f}MB · 나누지 않은 파일 {sum(s for _, s in made[:len(fonts)]) / 1e6:.1f}MB · index.css {(folder / 'index.css').stat().st_size / 1e3:.0f}KB "
          f"· 꾸러미 {total / 1e6:.1f}MB ({time.time() - t0:.0f}초)", flush=True)


def wholes(kind):
    """꾸러미의 나누지 않은 파일."""
    folder = OUT_DIR / slug(kind)
    return [folder / f for f in re.findall(r"url\('([^']+)'\)", (folder / "whole.css").read_text(encoding="utf-8"))] if (folder / "whole.css").exists() else []


def unpacked(file):
    """WOFF2를 푼 크기(머리의 totalSfntSize)."""
    return int.from_bytes(file.read_bytes()[16:20], "big")


@functools.lru_cache(maxsize=1)
def syllables():
    """작은 파일에 담는 한글 음절의 수."""
    return f"{sum(1 for c in B.TTFont(SMALL, lazy=True).getBestCmap() if 0xAC00 <= c <= 0xD7A3):,}"


def texts(kind, sheets):
    """꾸러미에 드는 글 {파일 이름: 내용}(CSS는 빼고)."""
    big = max(map(unpacked, wholes(kind)), default=0)
    return {"OFL.txt": identity.ofl_text(), APACHE: (identity.TEXTS / APACHE).read_text(encoding="utf-8"), TYPES: "export {};\n",
            "README.md": identity.fill("README-npm.md", only=f"{kind} {'big' if big > UNPACK_MAX else ''}", PACKAGE=slug(kind), USED=sources(kind)[0][1], CREDIT="\n".join(credit()), SYLLABLES=syllables(), UNPACKED=f"{big / 1e6:.0f}MB",
                                       FILE=f"{identity.ps_name(400, kind == 'oblique') if kind in FIXED_WEIGHTS else identity.PS_FAMILY + 'VF'}"),
            "package.json": json.dumps(manifest(kind, sorted(sheets)), ensure_ascii=False, indent=2) + "\n"}


def manifest(kind, sheets):
    """package.json. 공개 전에 정할 것이 남아 있거나 npm에 올리기로 하기 전이면 private로 두어 잘못 올라가지 않게 한다."""
    about = {"fixed": "variable web font (weight, optical size)", "rond": "variable web font (weight, optical size, roundness)", "static": "static web fonts in nine weights",
             "oblique": "static oblique web fonts in nine weights"}[kind]
    typed = lambda f: {"types": f"./{TYPES}", "style": f"./{f}", "default": f"./{f}"}  # noqa: E731
    out = {"name": slug(kind), "version": identity.version(), "description": f"{identity.FAMILY} ({identity.KOREAN}): {about}. Hangul, Hanja and Latin in one family.", "license": "OFL-1.1 AND Apache-2.0",      # 뒤의 것은 나눈 CSS의 unicode-range 목록(credit)
           "keywords": ["font", "webfont", "korean", "hangul", "hanja", *(("oblique", "italic") if kind == "oblique" else () if kind == "static" else ("variable-font",)), "css"], "style": "index.css", "main": "index.css", "sideEffects": ["*.css"],
           "exports": {".": typed("index.css"), **{f"./{s}": typed(s) for s in sheets}, "./files/*": "./files/*", "./package.json": "./package.json"},
           "files": ["*.css", TYPES, "files", "OFL.txt", APACHE, "README.md"]}
    if identity.MAKER:
        out["author"] = identity.MAKER
    if identity.URL:
        out.update(homepage=identity.URL, repository={"type": "git", "url": f"git+{identity.URL}.git"})
    if identity.open_items() or not identity.ON_NPM:
        out["private"] = True
    return out


# ── 페이지 하나가 받는 양 ──
def spans(text):
    return [(int(a, 16), int(b or a, 16)) for a, b in re.findall(r"U\+([0-9A-Fa-f]+)(?:-([0-9A-Fa-f]+))?", text)]


def faces(css):
    """CSS의 글꼴 선언마다 (파일, 글자 범위)."""
    return [(re.search(r"url\(['\"]?([^'\")]+)", b).group(1), spans(b.split("unicode-range")[1])) for b in re.findall(r"@font-face\s*\{([^}]*)\}", css) if "unicode-range" in b]


def need(slices, cps):
    """글자들을 보일 때 받는 선언들. 한 글자가 여러 선언의 범위에 들면(드문 결합 기호 묶음의 바탕 글자) 브라우저는 맨 뒤에 적은 것 하나만 받는다(크롬에서 재어 확인했다)."""
    use = {next((i for i in range(len(slices) - 1, -1, -1) if any(a <= c <= b for a, b in slices[i][1])), None) for c in cps}
    return [slices[i] for i in sorted(use - {None})]


def page(kind, sheets, text):
    """나눈 웹 글꼴로 글 하나를 보일 때 받는 것 (파일 수, 바이트)."""
    folder, cps = OUT_DIR / slug(kind), {ord(c) for c in text if c > " "}
    files = {f for s in sheets for f, _ in need(faces((folder / s).read_text(encoding="utf-8")), cps)}
    return len(files), sum((folder / f).stat().st_size for f in files)


# ── 검사 ──
@functools.lru_cache(maxsize=1)
def opened(file):
    """견줄 글꼴 (글꼴, 글자표, 이체자 선택). 조각이 글꼴마다 이어서 오므로 하나만 열어 둔다."""
    font = B.TTFont(file, lazy=True)
    return B.lean(font) if "gvar" in font else font, font.getBestCmap(), set(B.variants(font))


def look(job):
    """조각 하나: 적어 둔 글자가 다 들었는가, 이름표가 있는가, 윤곽 · 폭이 나누기 앞의 글꼴과 같은가(글자 몇 개 × 자리 몇 곳)."""
    file, cps, whole = job
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.ttLib import TTFont

    a, (b, cb, kb), out, own = TTFont(file), opened(whole), [], set(cps)
    ca = a.getBestCmap()
    lost = [c for c in cps if c not in ca]
    out += [f"{file.name}: 없는 글자 {len(lost)}자"] if lost else []
    picks = [{k for k in ks if k[0] in own} for ks in (B.variants(a), kb)]
    out += [f"{file.name}: 이체자 선택 {len(picks[1] - picks[0])}가지가 빠졌다"] if picks[1] - picks[0] else []
    out += [f"{file.name}: {p}" for p in identity.problems(a, full=False)]
    var, worst = "fvar" in a, 0.0
    for loc in ([{"wght": 400}, {"wght": 850, "opsz": 32}, {"wght": 100, "opsz": 9}] if var else [None]):
        if var and any(x.axisTag == "ROND" for x in a["fvar"].axes):
            loc = {**loc, "ROND": 100 if loc["wght"] > 400 else 0}
        ga, gb = (f.getGlyphSet(location=loc, normalized=False) if var else f.getGlyphSet() for f in (a, b))
        for c in list(cps)[:: max(1, len(cps) // 12)]:
            pa, pb = DecomposingRecordingPen(ga), DecomposingRecordingPen(gb)
            ga[ca[c]].draw(pa)
            gb[cb[c]].draw(pb)
            xa, xb = ([p for _, t in q.value for p in t if p] for q in (pa, pb))
            worst = max([worst, abs(ga[ca[c]].width - gb[cb[c]].width)] + [max(abs(p[0] - q[0]), abs(p[1] - q[1])) for p, q in zip(xa, xb)] + ([99.0] if len(xa) != len(xb) else []))
    return out + ([f"{file.name}: 윤곽이나 폭이 {worst:.2f}단위 다르다"] if worst > (FAR if var else 0.51) else [])


def declared(kind, sheet):
    """CSS 하나에 적혀 있어야 할 것 {(font-family, font-style, font-weight): 글꼴의 이름}. 공개하면 남의 CSS에 적히는 값이다."""
    return {(identity.VARIABLE if sheet == "variable.css" else family, "italic" if kind == "oblique" else "normal", w): name for name, family, w, _ in sources(kind) if sheet[0].isalpha() or sheet == f"{w}.css"}


def check(kind, pool):
    folder, bad, jobs, used = OUT_DIR / slug(kind), [], [], set()
    if not (folder / "files").is_dir():
        print(f"{slug(kind)} 검사: 꾸러미가 없다", flush=True)
        return ["꾸러미가 없다"]
    text = {f.name: f.read_text(encoding="utf-8") for f in folder.glob("*.css")}
    fonts = {(family, weight): B.OUT if kind == "fixed" else ttf for _, family, weight, ttf in sources(kind)}      # 둥근 정도를 굳힌 것도 가변 글꼴의 그 자리(기본값)와 견준다
    if kind not in FIXED_WEIGHTS:
        light = SRC / f"{kind}-light.ttf"
        whole = next(f for f in (folder / "files").glob("*.woff2") if identity.PS_FAMILY in f.name)
        p, q = (B.TTFont(f, lazy=True).reader for f in (light, whole))
        bad += [f"나누지 않은 파일의 {t} 표가 잘라 낸 글꼴과 다르다" for t in ("GSUB", "GPOS", "GDEF", "cmap") if p[t] != q[t]]
        bad += [f"가변 글꼴과 배열이 다르다({loc}): {t}" for loc in ("wght=400,opsz=14", "wght=100,opsz=9", "wght=850,opsz=32") for t in build_static.odd_layout(B.OUT, light, loc, loc)]
    for name, *_ in sources(kind)[:1]:
        bad += odd_dots(SRC / f"{kind}-{name}.ttf") if (SRC / f"{kind}-{name}.ttf").exists() else ["나누기 앞의 글꼴이 없어 말줄임표의 규칙을 보지 못했다"]
    glyph = B.TTFont(next(iter(fonts.values())), lazy=True).getBestCmap()
    every = set(glyph)
    core = set(B.TTFont(path(FAMILIES["allo"]["variable"]), lazy=True).getBestCmap())
    for name, css in text.items():
        seen, hold, turn, said = {}, {}, {}, {}
        for body in re.findall(r"@font-face\{(.*?)\}", css):
            d = dict(x.split(":", 1) for x in body.split(";"))
            file, key = folder / re.search(r"url\('\./(.+?)'\)", d["src"]).group(1), (d["font-family"].strip("'"), d["font-weight"])
            used.add(file)
            said.setdefault((key[0], d["font-style"], key[1]), set()).add(re.match(rf"(?:{identity.PS_FAMILY}-?)?(\w+)", file.name)[1])
            if not file.exists():
                bad.append(f"{name}: 없는 파일 {file.name}")
                continue
            cps = {c for r in d.get("unicode-range", "").split(",") if r for a, _, b in [r[2:].partition("-")] for c in range(int(a, 16), int(b or a, 16) + 1)}
            if cps:
                turn.setdefault(key, []).append(cps)
                own = cps if "-latin." in file.name else {c for c in cps if c not in BASES and not (U.category(chr(c)) == "Mn" and core.issuperset(map(ord, U.normalize("NFD", chr(c)))))}      # 결합 기호와 바탕 글자는 여러 묶음에 함께 담는다
                hold[key] = hold.get(key, set()) | own & seen.setdefault(key, set())
                seen[key] |= own
                if name == "index.css" and key in fonts:
                    jobs.append((file, sorted(cps), fonts[key]))
        if said != {k: {n} for k, n in declared(kind, name).items()}:
            bad.append(f"{name}: 적힌 이름 · 기울임 · 굵기나 그것이 가리키는 글꼴이 다르다: {sorted(set(said) ^ set(declared(kind, name)))[:3] or said}")
        bad += [f"{name}: {k[1]} 묶음에 빠진 글자 {len(every - s)}자, 없는 글자 {len(s - every)}자" for k, s in seen.items() if s != every]
        bad += [f"{name}: 두 묶음에 든 글자 {len(o)}자" for o in hold.values() if o]
        if turn:
            one, *others = turn.values()
            off = redrawn(one, glyph)
            bad += [f"{name}: 먼저 쓰이는 묶음이 다른 그림으로 그릴 글자 {len({c for c, _ in off})}자({' '.join(f'U+{c:04X}' for c in sorted({c for c, _ in off})[:8])})"] if off else []
            bad += [f"{name}: 굵기마다 묶음이나 차례가 다르다"] if any(o != one for o in others) else []
        head = css[:css.find("*/")] if css.startswith("/*!") else ""
        if any(n not in head for n in [*identity.notices(), f"{identity.FAMILY} {identity.version()}:"]):
            bad.append(f"{name}: 머리의 저작권 줄이나 판이 다르다")
        if any(t not in head for t in credit()) != ("unicode-range:" not in css):
            bad.append(f"{name}: 글자 묶음 정의의 출처가 빠졌거나, 나누지 않은 CSS에 적혀 있다")
    bad += [t for r in pool.imap_unordered(look, jobs, chunksize=4) for t in r]
    stray = {f for f in (folder / "files").iterdir()} - used
    bad += [f"CSS에 없는 파일 {len(stray)}개: {sorted(f.name for f in stray)[:3]}"] if stray else []
    from fontTools.ttLib import TTFont

    for f in sorted(used - {j[0] for j in jobs}):
        font, part = TTFont(f, lazy=True), "-subset." in f.name
        bad += [f"{f.name}: {p}" for p in identity.problems(font, full=not part)]
        if part:
            own = set(font.getBestCmap())
            lack = {c for c in B.TTFont(SMALL, lazy=True).getBestCmap() if c in every} - own
            bad += [f"{f.name}: Pretendard의 서브셋에 있는데 없는 글자 {len(lack)}자"] if lack else []
            off = [c for c in every - own if [glyph[x] for x in spelled(c, own) or [c]] != [glyph[c]]]
            bad += [f"{f.name}: 풀린 모양으로 그려질 글자 {len(off)}자"] if off else []
    every_file = [f for f in folder.rglob("*") if f.is_file()]
    total = sum(f.stat().st_size for f in every_file)
    bad += [f"꾸러미가 {PACK_MAX / 1e6:.0f}MB를 넘는다({total / 1e6:.0f}MB)"] if total > PACK_MAX else []
    bad += [f"{f.name}: 파일 하나가 {FILE_MAX / 1e6:.0f}MB를 넘는다" for f in every_file if f.stat().st_size > FILE_MAX]
    wanted = {"index.css", "whole.css", *(("subset.css", *(f"{w}.css" for w in identity.STYLES)) if kind in FIXED_WEIGHTS else ()), *(("variable.css",) if kind == "oblique" else ())}
    bad += [f"CSS가 다르다: {sorted(set(text) ^ wanted)}"] if set(text) != wanted else []
    bad += [f"{n}이 없거나 지금 만들 내용과 다르다" for n in stale(kind)]
    bad += [f"README.md가 없는 파일을 가리킨다: {f}" for f in re.findall(r"`(files/[^`]+)`", (folder / "README.md").read_text(encoding="utf-8")) if not (folder / f).exists()] if (folder / "README.md").exists() else []
    print(f"{slug(kind)} 검사: 글자 {len(every):,}자, 조각 {len(jobs):,}개, 파일 {len(every_file):,}개 {total / 1e6:.1f}MB: " + ("이상 없음" if not bad else " / ".join(bad[:12]) + (f" … 모두 {len(bad)}가지" if len(bad) > 12 else "")), flush=True)
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=list(PACKS))
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--left", action="store_true", help="지금의 글꼴에서 만들어 검사까지 통과한 꾸러미는 건너뛴다")
    ap.add_argument("--texts", action="store_true", help="통과한 꾸러미의 안내 글만 다시 쓴다")
    ap.add_argument("--defs", default=str(DEFS), help="구글의 한국어 글자 묶음 정의")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    kinds, bad = [a.only] if a.only else list(PACKS), []
    if a.texts:
        for kind in kinds:
            rewrite(kind)
        raise SystemExit(0)
    if not a.check_only and not Path(a.defs).exists():
        raise SystemExit(f"글자 묶음 정의가 없다: {a.defs}")
    with Pool(a.jobs) as pool:
        for kind in kinds:
            if a.left and seal(kind) and (a.check_only or cut_by(kind) == identity.sha256(a.defs)) and not identity.source_off(OUT_DIR / slug(kind), *made_from(kind)):      # 안내 글만 바뀌었으면 글만 다시 쓴다. 조각 삼천 개를 다시 자르지 않는다
                rewrite(kind) if stale(kind) else print(f"{slug(kind)}: 지금의 글꼴에서 만들어 검사까지 통과한 그대로다", flush=True)
                continue
            if not a.check_only:
                make(kind, read_defs(a.defs), pool)
                cut_by(kind, a.defs)
            elif (OUT_DIR / f".{slug(kind)}").exists() and (OUT_DIR / slug(kind) / "files").is_dir():                # 다 만들어 둔 것: 안내 글이 낡았다고 조각의 검사까지 실패로 적지 않는다
                old = refresh(kind)
                print(f"{slug(kind)}: 다시 쓴 안내 글 {' · '.join(old) or '없음'}", flush=True)
            wrong = check(kind, pool)
            identity.mark_source(OUT_DIR / slug(kind), *(made_from(kind) if seal(kind, ok=not wrong) else ()))      # 다시 만들지 않고 검사만 통과해도 표시가 돌아온다
            bad += wrong
    for t in older():
        print(t, flush=True)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
