#!/usr/bin/env python3
"""글꼴의 이름 · 판 · 저작권 · 라이선스 표기의 정본. 빌드(이름표 · OFL.txt) · 고정 굵기 · 웹용 조각 · CSS · npm · 안내 문서가 모두 여기서 읽는다.

    .venv/bin/python -I scripts/identity.py                  # 공개하기 전에 정해야 할 칸이 남았는지 적는다(남았으면 종료코드 1)
    .venv/bin/python -I scripts/identity.py --write          # 저장소의 OFL.txt를 다시 쓴다
    .venv/bin/python -I scripts/identity.py <글꼴 파일 …>    # 글꼴 파일의 이름표 · 라이선스 표기를 검사한다(TTF · OTF · WOFF2)

규칙(OFL 1.1 본문과 공식 FAQ)
1. 원본의 저작권 줄과 예약 이름은 하나도 빼지 않고 원문대로 옮긴다(조건 2, FAQ 3.1 · 3.2). 라이선스 파일의 줄과 글꼴 파일의 저작권 칸(0번)에 적힌 문장이 다르면 둘 다 옮기고,
   가져온 글자의 바탕이 된 글꼴의 줄까지 적는다.
   우리 줄은 맨 앞에 둔다(순서를 정한 조건은 없다: Allo · Sarasa Gothic처럼 하고, Google Fonts도 첫 줄로 요구한다). 무엇을 바꿨는지는 설명 칸과 FONTLOG.txt에 적는다.
   받아 둔 원본의 문장과 견주는 것은 texts_off다(공개용 묶음은 어긋나면 만들지 않는다).
2. 원본의 상표 고지(이름표 7번)를 원문대로 남긴다(FAQ 3.7).
3. 제작사 · 누리집 · 벤더 칸에 원저자의 것을 두지 않는다. 원저자의 이름은 부분마다 누가 그렸는지 밝히는 칸(9번)에 원본의 표기대로 적고(저작권법 제12조 제2항),
   원저자가 만들거나 보증한 글꼴이 아님을 설명 칸(10번)에 적는다(조건 4, FAQ 1.19).
4. 글꼴 이름에 원본의 이름을 쓰지 않는다(조건 3: 예약 이름은 Pretendard · Pretendard JP · Source. 나머지도 혼동과 상표 문제를 막으려고 쓰지 않는다).
5. 파일 하나만 따로 돌아다녀도 라이선스를 볼 수 있게 글꼴 전체 파일의 13번에는 OFL 전문을 넣는다. 수백 개로 나눈 웹용 조각에는 안내 문장과 주소만 넣는다(FAQ 1.10 · 2.8).
"""
from __future__ import annotations

import ast
import datetime
import functools
import fcntl
import hashlib
import json
import os
import re
import symtable
import sys
import time
import unicodedata
from pathlib import Path
from types import SimpleNamespace
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))      # -I로 돌리면 이 폴더가 길에 없다

# ── 정해야 하는 것 ──
FAMILY = "Salmun"                  # 글꼴의 이름. 라틴 문자와 숫자로 적는다(파일 이름과 PostScript 이름이 여기서 나온다)
KOREAN = "삶은고딕"                # 한국어 이름. 이름표의 한국어 칸(KO_IDS)에 들어가, 한국어로 쓰는 컴퓨터의 글꼴 목록에 보인다
NAME_CLEARED = {k: datetime.date.fromisoformat(d) for k, d in {"Salmun": "2026-12-28", "삶은고딕": "2026-12-28"}.items()}      # 상표 조회를 마친 이름과 그날. 지금의 두 이름이 여기에 없으면 공개용 묶음을 만들지 않는다
CLEAR_DAYS = 92                    # 조회한 날에서 이만큼 지나 공개하면 다시 조회한다(출원은 날마다 늘어난다)
MAKER = "daybreaker"               # 만든 쪽의 이름(이름표 8번, AUTHORS.txt, npm의 author)
URL = "https://github.com/charlesahn0903/salmungothic"      # 저장소 주소(이름표 11 · 12번, 저작권 줄). 끝에 /를 붙이지 않는다
YEAR = 2026                        # 우리 저작권 줄의 연도: 첫 공개 연도
DATE = "2026-12-28"                # 이 판을 공개하는 날(YYYY-MM-DD). 비어 있으면 아직 공개하지 않은 판이다
SITE = ""                          # 시험 페이지(dist/site)를 올린 주소. 적으면 안내 문서의 맨 위에 링크가 나온다. 비어 있어도 공개할 수 있다
ON_NPM = False                     # npm에 올렸는가. 올리기 전에는 안내 문서가 CDN과 npm 대신 직접 올려 쓰는 법을 적고, 꾸러미의 package.json은 잘못 올라가지 않게 private로 둔다
CODE_LICENSE = "MIT"               # 공개 저장소에서 글꼴이 아닌 것(스크립트 · 시험 페이지 · 문서와 그림의 틀 · 측정값)의 라이선스(예: "MIT"). 전문은 packaging/LICENSE-<이 이름>.txt에 둔다. 글꼴의 라이선스(OFL)와는 따로다
VENDOR = "    "                    # OS/2 벤더 칸. 등록하지 않은 제작자는 빈칸 넷으로 비워 둘 수 있다(OpenType 규격 OS/2)

if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*( [A-Za-z0-9]+)*", FAMILY):      # OTF의 이름 칸은 라틴 문자만 담는다. 이름에서 만든 폴더를 지우고 다시 만들기도 하므로 비어서는 안 된다
    raise SystemExit(f"글꼴 이름(FAMILY)은 라틴 문자 · 숫자 · 빈칸으로 적고 라틴 문자로 시작해야 한다: {FAMILY!r}")
if not re.fullmatch(r"[가-힣A-Za-z0-9]+( [가-힣A-Za-z0-9]+)*", KOREAN):
    raise SystemExit(f"한국어 이름(KOREAN)은 한글 · 라틴 문자 · 숫자 · 빈칸으로 적는다: {KOREAN!r}")
PS_FAMILY = FAMILY.replace(" ", "")                  # 파일 이름 · PostScript 이름
NPM = PS_FAMILY.lower()                              # npm 꾸러미의 이름(뒤에 -rond · -static · -oblique를 붙인 것까지 넷: scripts/build_web.py)
VARIABLE = f"{FAMILY} VF"                            # 가변 글꼴의 가족 이름. 고정 굵기 글꼴과 함께 설치해도 부딪히지 않게 따로 둔다(Allo · Pretendard도 그렇게 한다). 짧게 둔다: NAME_MAX
NAME_MAX = 31                                        # 윈도우(GDI)가 글꼴 이름에 받는 글자 수(LF_FACESIZE 32에서 끝 표시 하나를 뺀 것). 넘으면 워드 같은 프로그램에서 고를 수 없다
LONGEST = "Display ExtraLight"                       # 가변 글꼴의 굵기 이름 가운데 가장 긴 것(problems가 글꼴의 이름과 견준다). 윈도우는 '가족 이름 + 굵기 이름'으로 부르므로 FAMILY는 빈칸까지 9자를 넘을 수 없다
STYLES = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}
SLANT = 9                          # 기울임 글꼴의 각도(도). Allo의 기울임과 같다
VERSION = 0.100                    # 글꼴의 판(head.fontRevision). 0.100이 0.1.0이다. 저장소의 태그 · npm의 판도 여기서 나온다(유의적 버전: 고장 나게 바뀌면 첫째 수, 더해지면 둘째 수, 고치기만 하면 셋째 수)
AVOID = ("Allo", "Inter", "Noto", "M PLUS", "Mplus", "알로", "인터", "노토", "본고딕", "프리텐다드")      # 예약 이름은 아니지만 원본과 혼동되므로 쓰지 않는 이름
EN, KO = 0x409, 0x412                                # 이름표의 언어: 영어(미국) · 한국어
NAME_IDS = ",".join(map(str, (*range(15), 16, 17, 25)))      # 글꼴을 자를 때(hb-subset) 남기라고 하는 이름표의 번호. 256번 뒤의 이름(기능 · 축 · 자리)은 가리키는 표가 있는 것만 hb-subset이 스스로 남긴다
KO_IDS = (1, 2, 4, 16, 17)                           # 한국어로도 적는 칸: 가족 · 모양 · 전체 이름. 모양 이름은 영어 그대로 둔다. 카카오 · KoPub 글꼴이 하는 방식이다(가족 이름만 적으면 한 언어의 칸만 읽는 프로그램에서 모양 이름이 빈다)


def version_of(v):
    n = round(v * 1000)
    return f"{n // 1000}.{n % 1000 // 100}.{n % 100}"


# 원본의 판 {id: 판}: 정본은 받을 목록이다. 판을 올리면 경로(catalog) · 안내 문서 · 이름표가 함께 바뀐다
VERSIONS = {s["id"]: s["version"] for s in json.loads((ROOT / "scripts" / "sources.json").read_text(encoding="utf-8"))["sources"]}


class Origin(NamedTuple):
    """바탕이 된 글꼴 하나."""
    took: tuple        # 가져온 것 ((한국어, 영어) …). 두 언어의 안내 문서가 이 목록 하나에서 나온다
    name: str
    version: str       # 직접 쓴 판(그 글꼴의 바탕이면 빈칸)
    author: str
    url: str
    notice: tuple      # 라이선스 파일과 글꼴 파일의 저작권 표시(원문)
    brief: tuple = ()  # 안내 문서의 크레딧에 적을 짧은 설명 (한국어, 영어). 빠짐없는 목록(took)은 FONTLOG.txt에 적는다
    name_en: str = ""  # 영어 문서에 적을 이름 · 만든 이(비어 있으면 위의 것과 같다)
    author_en: str = ""

    @property
    def part(self):
        return ", ".join(k for k, _ in self.took)

    @property
    def use(self):
        text = ", ".join(e for _, e in self.took)
        return text[0].upper() + text[1:] + "."


NOTICES = {          # 라이선스 파일과 글꼴 파일의 저작권 표시(원문). 이름표 · OFL.txt에는 이것만 들어간다: 안내 글(ORIGINS)을 고쳐도 글꼴을 다시 만들 일이 없게 따로 둔다
    "allo": ("Copyright 2026 Josh Puckett (https://joshpuckett.me)",),
    "inter": ("Copyright (c) 2016 The Inter Project Authors (https://github.com/rsms/inter)",
              "Copyright (c) 2016-2020 The Inter Project Authors. \"Inter\" is trademark of Rasmus Andersson. https://github.com/rsms/inter"),
    "pretendard": ("Copyright (c) 2021, Kil Hyung-jin (https://github.com/orioncactus/pretendard), with Reserved Font Name Pretendard.",
                   "Copyright © 2023 Kil Hyung-jin"),
    "pretendardjp": ("Copyright (c) 2021, Kil Hyung-jin (https://github.com/orioncactus/pretendard), with Reserved Font Name Pretendard JP.",
                     "Copyright © 2023 Kil Hyung-jin"),
    "source": ("Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'. Source is a trademark of Adobe in the United States and/or other countries.",),
    "mplus": ("Copyright 2021 The M+ FONTS Project Authors (https://github.com/coz-m/MPLUS_FONTS)",
              "Copyright 2016 The M+ Project Authors."),
}
ORIGINS = (
    Origin((("라틴 문자", "Latin"), ("기본 키릴 문자", "basic Cyrillic"), ("발음 기호 일부", "some phonetic letters"), ("θ와 π", "theta and pi"), ("숫자", "figures"), ("문장 부호", "punctuation"),
            ("기호", "symbols"), ("OpenType 기능과 커닝", "OpenType features and kerning")), "Allo", VERSIONS["allo"], "Josh Puckett", "https://github.com/joshpuckett/allo",
           NOTICES["allo"], ("라틴 문자, 키릴 문자, 숫자, 문장 부호", "Latin, Cyrillic, figures, punctuation")),
    Origin((("Allo의 바탕", "the origin of Allo"), ("Pretendard에 든 라틴 · 그리스 · 키릴 문자의 바탕", "and of the Latin, Greek and Cyrillic in Pretendard")), "Inter", "", "Rasmus Andersson", "https://github.com/rsms/inter",
           NOTICES["inter"], ("Allo와 Pretendard의 라틴 문자 바탕", "Basis of the Latin in Allo and Pretendard")),
    Origin((("한글", "Hangul"), ("가나", "kana"), ("그 밖의 기호", "other symbols"), ("그 밖의 그리스 문자", "other Greek letters"), ("확장 키릴 문자", "extended Cyrillic"), ("확장 라틴 문자", "extended Latin"),
            ("이 글자들의 OpenType 기능과 커닝", "OpenType features and kerning for these")), "Pretendard", VERSIONS["pretendard"], "길형진", "https://github.com/orioncactus/pretendard",
           NOTICES["pretendard"], ("한글, 가나, 그리스 문자, 기호", "Hangul, kana, Greek, symbols"), author_en="Kil Hyung-jin"),
    Origin((("한자(한국 자형이 기본)", "Hanja (Korean forms by default)"),), "Pretendard JP", VERSIONS["pretendardjp"], "길형진", "https://github.com/orioncactus/pretendard",
           NOTICES["pretendardjp"], ("한자", "Hanja"), author_en="Kil Hyung-jin"),
    Origin((("Pretendard와 Pretendard JP에 든 한글 · 한자의 바탕", "the origin of the Hangul and Hanja in Pretendard and Pretendard JP"),), "본고딕(Source Han Sans)", "", "Adobe, 산돌", "https://github.com/adobe-fonts/source-han-sans",
           NOTICES["source"], ("Pretendard의 한글과 한자 바탕", "Basis of the Hangul and Hanja in Pretendard"),
           name_en="Source Han Sans (Noto Sans CJK)", author_en="Adobe, Sandoll Communications"),
    Origin((("Pretendard에 든 가나의 바탕", "the origin of the kana in Pretendard"),), "M PLUS 1p", "", "Coji Morishita", "https://github.com/coz-m/MPLUS_FONTS",
           NOTICES["mplus"], ("Pretendard의 가나 바탕", "Basis of the kana in Pretendard")),
)

RFN = tuple(dict.fromkeys(m.strip("'") for v in NOTICES.values() for n in v for m in re.findall(r"with Reserved Font Name ('[^']+'|[^.]+)", n)))      # 원본의 예약 이름(저작권 줄에서 뽑는다)
RESERVED, RESERVED_WORDS = (tuple(dict.fromkeys(w for n in RFN for w in n.split() if (len(w) > 3) == long)) for long in (True, False))      # 그 낱말들: 하나하나도 글꼴 이름에 쓸 수 없다(FAQ 5.4). 짧은 것(JP)은 낱말로 떨어져 있을 때만 본다

# Pretendard 1.3.9 이름표 7번의 원문
TRADEMARK = ("Pretendard is a trademark of Kil Hyung-jin; Inter UI and Inter is a trademark of rsms; "
             "Source is a trademark of Adobe in the United States and/or other countries.")
# 부분마다 원본의 이름표 9번에 적힌 대로 옮긴다
DESIGNERS = ("Latin and basic Cyrillic glyphs from Allo by Josh Puckett, based on Inter by Rasmus Andersson; "
             "Extended Latin, Greek, extended Cyrillic and symbol glyphs composed from Allo or taken from Pretendard, based on Inter by Rasmus Andersson; "
             "Hangeul glyphs from Pretendard, based on Noto Sans CJK(Source Han Sans) by Jang Soo-young and Kang Joo-yeon, Sandoll Communications; "
             "Han glyphs from Pretendard JP, based on Noto Sans CJK(Source Han Sans) by Ryoko Nishizuka, Adobe; "
             "Kana glyphs from Pretendard, based on M PLUS 1p by Coji Morishita, UNDERFOREST DESIGN; "
             "Pretendard and Pretendard JP combined and redesigned by Kil Hyung-jin; "
             f"Resized, rounded and merged by the {FAMILY} project.")
ABOUT = ("An unofficial font that merges Allo with glyphs derived from Pretendard and Pretendard JP. The added glyphs were resized, matched in weight and rounded to go with Allo. "
         "It is not made, reviewed or endorsed by the authors of those fonts.")
LICENSE_URL = "https://openfontlicense.org"
LICENSE_NOTE = f"This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: {LICENSE_URL}"
OURS = f"Copyright {YEAR} The {FAMILY} Project Authors" + (f" ({URL})" if URL else "")

CHANGES = ((version_of(VERSION), DATE or "not released yet", (
    ("첫 번째 버전입니다.", "First release."),
    ("Allo 1.2.5의 라틴 문자에 Pretendard 1.3.9의 한글과 한자를 더했습니다.", "Adds the Hangul and Hanja of Pretendard 1.3.9 to the Latin of Allo 1.2.5."),
    ("9가지 굵기와 기울임꼴, 가변 글꼴(굵기, 옵티컬 사이즈, 둥글기)을 지원합니다.", "Nine weights with obliques, and a variable font with weight, optical size and roundness."),
    ("설치용 TTF와 OTF, 웹폰트를 제공합니다.", "Available as TTF, OTF and web fonts."))),)      # 판마다의 변경(새것부터): (판, 날짜, (한국어, 영어) …). CHANGELOG.md · FONTLOG.txt · 릴리스의 글(RELEASE.md)에 들어간다

# 같은 원본 · 같은 스크립트면 같은 바이트가 나오게, 글꼴과 묶음에 적히는 시각을 판의 날짜로 고정한다(fontTools도 이 환경 변수를 읽는다)
EPOCH = int(datetime.datetime.fromisoformat(f"{DATE or f'{YEAR}-01-01'}T00:00:00+00:00").timestamp())
os.environ["SOURCE_DATE_EPOCH"] = str(EPOCH)

FAMILY_IDS = {1, 3, 4, 6, 16, 18, 20, 21, 25}        # 글꼴 이름이 들어가는 칸
TEXTS = ROOT / "packaging"                           # 배포물에 넣는 안내 문서의 틀. {{이름}} 꼴의 자리를 fill이 채운다
OFL_FILE = ROOT / "OFL.txt"                          # 저장소의 라이선스 파일. 본문은 여기 것이 정본이다(머리말만 이 파일의 저작권 줄로 다시 쓴다)


def sha256(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()


def digest(files):
    """파일 여럿의 지문(이름과 내용)."""
    return hashlib.sha256("".join(f"{sha256(f)}  {Path(f).name}\n" for f in sorted(files, key=lambda f: Path(f).name)).encode()).hexdigest()


def mark_source(folder, *made_from):
    """폴더의 파일을 무엇에서 만들었는지(made_from: 글꼴 파일)와 지금의 내용을 적어 둔다. 다 만들고 검사까지 마친 뒤에만 부른다. made_from이 없으면 적어 둔 것을 지운다(만들기 시작할 때).
    묶을 때(package_allo) 판이 섞이거나 만들다 만 것이 들어가지 않게 source_off로 본다."""
    mark = Path(folder).with_suffix(".source")
    if made_from:
        mark.write_text(f"{digest(made_from)}\n{digest(inside(folder))}\n", encoding="utf-8")
    elif mark.exists():
        mark.unlink()


SCRIPTS = {f.name: f.read_text(encoding="utf-8") for f in Path(__file__).parent.glob("*.py")}      # 켜질 때의 스크립트. 몇 시간 도는 동안 파일을 고쳐도, 지문은 실제로 돈 코드의 것이다


def _uses(n, tables):
    """모듈의 맨 위에 있는 n(ast)이 쓰는 모듈의 이름들. 함수 안에서 만든 이름(지역 변수 · 인자)은 바깥에 같은 이름의 함수가 있어도 그 함수를 쓰는 것이 아니다."""
    if not isinstance(n, (ast.FunctionDef, ast.ClassDef)):
        return {x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load)}

    def of(t):
        return {s.get_name() for s in t.get_symbols() if s.is_referenced() and s.is_global() and (s.is_declared_global() or not (s.is_parameter() or s.is_assigned()))}.union(*map(of, t.get_children()))

    out = [*n.decorator_list, *(n.bases if isinstance(n, ast.ClassDef) else [d for d in (*n.args.defaults, *n.args.kw_defaults) if d])]      # 이름을 정할 때 바깥에서 셈하는 것
    return of(tables[n.name, n.lineno]).union(*(_uses(ast.Expr(d), tables) for d in out))


@functools.lru_cache(maxsize=None)
def code(*parts):
    """스크립트의 지문. 주석 · 설명 글 · 줄 바꿈은 빼고 코드만 본다. parts: 파일 이름이면 그 파일 전체, (파일 이름, 함수 이름 …)이면 그 함수들이 거쳐서라도 쓰는 것만(이름 앞에 -를 붙이면 거기서부터는 빼고).
    만든 뒤나 통과한 뒤에 그 코드가 바뀌었는지 볼 때 쓴다."""
    out = []
    for part in parts:
        name, *roots = (part,) if isinstance(part, str) else part
        tree, tops = ast.parse(SCRIPTS[name]), {}
        for n in ast.walk(tree):
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0].value, "value", None), str):
                n.body = n.body[1:] or [ast.Pass()]
        if not roots:
            out.append(ast.dump(tree))
            continue
        for n in tree.body:
            names = [n.name] if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else [a.asname or a.name for a in n.names] if isinstance(n, (ast.Import, ast.ImportFrom)) else \
                [x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)] if not isinstance(n, ast.If) else []
            for k in names:
                tops.setdefault(k, []).append(n)
        seen, todo = {k[1:] for k in roots if k.startswith("-")}, [k for k in roots if not k.startswith("-")]
        tables = {(t.get_name(), t.get_lineno()): t for t in symtable.symtable(SCRIPTS[name], name, "exec").get_children()}
        assert set(todo) <= set(tops) and seen <= set(tops), (name, roots)
        assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) for k in roots for n in tops[k.lstrip("-")]), (name, roots, "다른 파일에서 가져온 이름은 그 파일의 것으로 적는다")
        while todo:
            k = todo.pop()
            if k in tops and k not in seen:
                seen.add(k)
                out.append(k + "".join(map(ast.dump, tops[k])))
                todo += sorted(set().union(*(_uses(n, tables) for n in tops[k])))
    return hashlib.sha256("\n".join(sorted(out)).encode()).hexdigest()


def _rows(note):
    return [r.split() for r in note.read_text(encoding="utf-8").splitlines()] if note.exists() else []


def sealed(note, files, made_from, by, made=False, ok=None, kept=False):
    """파일들이 글꼴 made_from에서 만들어 검사까지 통과한 그대로인가를 숨은 파일 note에 적고 본다. made: 방금 다 만들었다, ok: 방금 한 검사의 결과: 주면 적어 둔다.
    만든 것과 통과한 것을 따로 적으므로, 걸린 까닭이 검사 쪽에 있었으면 검사만 고쳐 다시 통과시키면 된다(몇 시간 걸려 다시 만들지 않는다). 숨은 파일은 묶음의 내용으로 세지 않는다(inside).
    by: (만드는 코드, 검사하는 코드): code의 parts. 그때의 지문을 함께 적어 두고, 그 뒤에 바뀌었는지는 older가 본다. kept: 검사를 다시 돌리지 않았다(안내 글만 다시 썼다): 검사한 코드의 지문은 앞의 것이다."""
    rows = _rows(note)
    if made:
        rows = [[digest(made_from), code(*by[0])]]
    if ok is not None and rows:
        rows = rows[:1] + ([[digest(files), rows[1][1] if kept else code(*by[1])]] if ok else [])
    if made or ok is not None and rows:
        note.write_text("".join(" ".join(r) + "\n" for r in rows), encoding="utf-8")
    return bool(files) and all(Path(f).exists() for f in [*files, *made_from]) and [r[0] for r in rows] == [digest(made_from), digest(files)]


def older(note, by):
    """만들거나 통과한 뒤에 그 코드가 바뀌었는가. 바뀐 것의 이름(없으면 None). 결과가 달라지지 않는 수정일 수도 있어 이어 하기(--left)는 막지 않는다. 공개용 묶음만 막는다: 공개하는 스크립트가 내는 것과 바이트가 같아야 한다."""
    now = [code(*parts) for parts in by]
    return next((what for what, r, c in zip(("만드는 코드", "검사하는 코드"), _rows(note), now) if r[1:] != [c]), None)


def inside(folder):
    return [f for f in Path(folder).rglob("*") if f.is_file() and not f.name.startswith(".")]


def source_off(folder, *made_from):
    """폴더의 파일이 made_from에서 만들어 검사까지 마친 그대로인가. 아니면 까닭을 적는다(맞으면 None)."""
    mark = Path(folder).with_suffix(".source")
    if not Path(folder).exists() or not inside(folder):
        return "없다"
    if not mark.exists():
        return "만들다 말았거나, 검사를 하지 않았거나, 통과하지 못했다"
    was = mark.read_text(encoding="utf-8").split()
    if was[0] != digest(made_from):
        return "지금의 글꼴에서 나온 것이 아니다"
    return None if was[1:] == [digest(inside(folder))] else "만든 뒤에 바뀌었다"


# 가변 글꼴이 통과해야 하는 검사 {이름: (명령, 그 결과가 걸린 표)}. 공개용 묶음은 모두 통과한 글꼴만 담는다. 모양을 보는 검사는 몇 시간씩 걸리므로 이름표 · 배열 규칙만 바뀐 때는 앞의 결과를 쓴다
# 넷째는 검사하는 코드다(code의 parts). 통과한 뒤에 그 코드가 바뀌었으면 다시 돌려야 한다
SHAPES = ("glyf", "gvar", "hmtx", "HVAR", "cmap", "fvar", "avar")
RULER = ("measure.py", "bbox", "outline", "scan")
RULES = (("build_allo.py", "source_outline", "source_advance", "CLEAN_MAX", "stem_l", "_contours", "allow_out", "push_reach", "rule_at"), ("extra_glyphs.py", "slid"), RULER)      # 글자 전체 검증이 견주는 기준: 원본을 놓은 자리와 허용 범위
STARTED = time.time()      # 켜진 때. 검사하는 동안 글꼴이 바뀌면 통과로 적지 않는다(note_check)
BUILT, MAKERS = "만든 코드", (("build_allo.py", "build"), "rounding.py", "shapecheck.py", "extra_glyphs.py", "extra_layout.py", "extra_space.py", ("merge_overlaps.py", "overlapped"), ("identity.py", "apply"), RULER, "catalog.py")      # 가변 글꼴을 만든 코드의 지문도 checks.json에 적는다
# 처음 셋은 만드는 코드의 함수를 빌려 쓴다(extra_glyphs.movable · Seats …): 만드는 코드가 바뀌면 글꼴의 바이트가 같게 나와도 다시 검사한다
CHECKS = {"빌드": ("build_allo.py --check-only", None, ("build_allo.py", "check_only"), ("identity.py", "problems"), *MAKERS), "배열 규칙": ("verify_layout.py", None, "verify_layout.py", *MAKERS), "부품 · 도형": ("verify_parts.py", None, "verify_parts.py", *MAKERS),
          "두 원본과의 비교": ("compare_originals.py", "files", "compare_originals.py"),      # 표에 고정 굵기 · 웹용 파일의 크기와 수가 들어 있다
          **{f"글자 전체({k})": (f"verify_allo.py --kind {k}", SHAPES, "verify_allo.py", "shapecheck.py", *RULES) for k in ("wide", "latin")},
          "글자 전체(latin, 시각 크기 32)": ("verify_allo.py --kind latin --opsz 32 --step 100", SHAPES, "verify_allo.py", "shapecheck.py", *RULES),      # 소문자가 낮아지는 가장 큰 시각 크기에서 둥근 머리가 상하지 않았는가
          **{f"글자 전체({k})": (f"verify_allo.py --kind {k}", k, "verify_allo.py", "shapecheck.py", *RULES) for k in ("hangul", "han", "bracket")}}      # 그 글자들의 그림이 같으면 통과한 것이다(drawn)


@functools.lru_cache(maxsize=2)
def drawn(font):
    """{갈래: 한글 · 한자 · 괄호의 그림의 지문}: 축의 범위와, 글자마다 코드 · 점 · 폭 · 변화량. 이 글자들은 다른 글자의 그림을 빌려 쓰지 않으므로 지문이 같으면 모양을 보는 검증의 결과도 같다.
    글자 전체 검증은 한글 · 한자에서 프로세스 하나로 열 시간이 넘게 걸린다. 라틴 쪽만 바뀐 글꼴에서 되풀이하지 않으려고 따로 적는다."""
    from build_allo import kind_of, lean
    from fontTools.ttLib import TTFont

    f = lean(TTFont(font, lazy=True))
    glyf, gvar, hmtx, out = f["glyf"], f["gvar"].variations, f["hmtx"], {}
    axes = repr([(a.axisTag, a.minValue, a.defaultValue, a.maxValue, sorted(f["avar"].segments.get(a.axisTag, {}).items()) if "avar" in f else None) for a in f["fvar"].axes])
    for c, g in sorted(f.getBestCmap().items()):
        k = kind_of(c)
        if k:
            q, h = glyf[g], out.setdefault(k, hashlib.sha256(axes.encode()))
            assert not q.isComposite(), g      # 낱그림이어야 다른 글리프의 영향을 받지 않는다
            pts = (list(q.coordinates), [x & 1 for x in q.flags], list(q.endPtsOfContours)) if q.numberOfContours else ()
            h.update(repr((c, hmtx[g][0], pts, sorted((sorted(t.axes.items()), t.coordinates) for t in gvar.get(g, ())))).encode())
    return {k: h.hexdigest() for k, h in out.items()}


def _state(font, tables):
    if tables is None:
        return sha256(font)
    if tables == "files":            # 가변 글꼴과, 거기서 만든 고정 굵기 · 웹용 파일(mark_source가 적어 둔 것)
        at = Path(font).parent
        return hashlib.sha256("\n".join([sha256(font), *(f"{f.name} {f.read_text(encoding='utf-8')}" for g in ("*.source", "web/*.source") for f in sorted(at.glob(g)))]).encode()).hexdigest()
    if isinstance(tables, str):
        return drawn(str(font)).get(tables)
    from fontTools.ttLib import TTFont

    f = TTFont(font, lazy=True)
    return hashlib.sha256(b"".join(hashlib.sha256(f.reader[t]).digest() for t in tables if t in f.reader)).hexdigest()


def note_check(what, font, ok=True):
    """가변 글꼴이 검사 what을 통과했는지, 또는 (what이 BUILT면) 어떤 코드로 만들었는지 옆의 checks.json에 적는다: [글꼴의 지문, 코드의 지문]."""
    if what != BUILT and Path(font).stat().st_mtime > STARTED:
        raise SystemExit(f"{what}: 검사하는 동안 글꼴 파일이 바뀌었다: 통과로 적지 않는다. 다시 돌린다")
    f = Path(font).with_name("checks.json")
    _, kind, *parts = CHECKS.get(what, (None, None, *MAKERS))
    new = [_state(font, kind), code(*parts)] if ok else None
    with open(f.with_suffix(".lock"), "w") as lock:      # 여러 검사가 함께 끝나도 서로 적은 것을 지우지 않는다
        fcntl.flock(lock, fcntl.LOCK_EX)
        now = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        now.pop(what, None)
        if ok:
            now[what] = new
        f.write_text(json.dumps(now, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def unchecked(font):
    """가변 글꼴이 지금 그대로, 지금의 코드로 통과하지 않은 검사와, 만든 뒤에 만드는 코드가 바뀌었는지."""
    f = Path(font).with_name("checks.json")
    now, out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}, []
    state = {t: _state(font, t) for t in {None, *(t for _, t, *_ in CHECKS.values())}}
    if now.get(BUILT) != [state[None], code(*MAKERS)]:
        out.append("가변 글꼴을 만든 뒤에 만드는 스크립트가 바뀌었거나, 무엇으로 만들었는지 적혀 있지 않다: scripts/build_allo.py를 다시 돌린다")
    for what, (run, t, *parts) in CHECKS.items():
        was = now.get(what)
        if not isinstance(was, list) or was[0] != state[t]:
            out.append(f"{what}: 이 글꼴이 통과한 기록이 없다: 돌릴 것: scripts/{run}")
        elif was[1] != code(*parts):
            out.append(f"{what}: 통과한 뒤에 검사하는 코드가 바뀌었다: 다시 돌릴 것: scripts/{run}")
    return out


def notices():
    """저작권 줄 전부: 우리 것, 그 뒤에 원본의 것을 원문대로(같은 줄은 한 번)."""
    return list(dict.fromkeys([OURS] + [n for v in NOTICES.values() for n in v]))


def heads():
    """받아 둔 원본에 적힌 저작권 문장 {파일: [문장 …]}: 라이선스 파일의 머리말과 글꼴 파일의 저작권 칸(이름표 0번, 영어). 우리가 빠짐없이 원문대로 옮겼는지 볼 때 쓴다. 받아 두지 않은 파일은 빈 목록이다."""
    from fontTools.ttLib import TTFont

    from build_allo import JP_PATH, KR_PATH
    from catalog import FAMILIES, PRETENDARD_JP, path

    said = lambda text: [t.strip().rstrip(".") if "Portions" in text else t.strip() for t in re.split(r"(?<!^)(?:Portions )?(?=Copyright )", " ".join(text.split())) if t.strip()]
    out = {}
    for f in (FAMILIES["allo"]["license_files"][0], "pretendard/LICENSE", f"{PRETENDARD_JP}/LICENSE.txt"):
        p = ROOT / "sources" / f
        out[f] = said(p.read_text(encoding="utf-8").split("This Font Software is licensed")[0]) if p.exists() else []
    for p in map(Path, (path(FAMILIES["allo"]["variable"]), KR_PATH, JP_PATH)):
        out[p.name] = [t for r in TTFont(p, lazy=True)["name"].names if r.nameID == 0 and r.langID == 0x409 for t in said(r.toUnicode())] if p.exists() else []
    return out


def texts_off():
    """저장소의 OFL.txt가 우리 저작권 줄과 같은가, 받아 둔 원본의 저작권 문장이 빠짐없이 원문대로 들어 있는가. 반환: 어긋난 것."""
    ours = " ".join(notices())
    out = [] if OFL_FILE.exists() and OFL_FILE.read_text(encoding="utf-8") == ofl_text() else ["저장소의 OFL.txt가 이 파일의 저작권 줄과 다르다(scripts/identity.py --write로 다시 쓴다)"]
    for f, said in heads().items():
        out += [f"원본 {f}의 저작권 문장이 빠졌거나 다르다: {t}" for t in said if t not in ours] if said else [f"원본 {f}이 없어 저작권 문장을 견주지 못했다(scripts/fetch_sources.py로 받는다)"]
    return out


def ofl_body():
    text = OFL_FILE.read_text(encoding="utf-8")
    return text[text.index("This Font Software is licensed"):].strip() + "\n"


def ofl_text():
    """배포물마다 넣는 라이선스 파일: 저작권 줄 전부 + OFL 1.1 전문."""
    return "\n".join(notices()) + "\n\n" + ofl_body()


def css_banner(what="", more=()):
    """CSS 머리 주석. 느낌표로 시작하는 주석은 압축 도구가 남긴다. what: 이 CSS가 무엇인지(비우면 HTML 한 장에 넣는 것이라 옆의 OFL.txt를 가리키지 않는다). more: 끝에 덧붙일 줄."""
    rows = [f"{FAMILY} {version()}" + (f": {what}" if what else ""), "", *notices(), "", TRADEMARK, "", LICENSE_NOTE] + (["The full license text is in OFL.txt next to these files."] if what else []) + (["", *more] if more else [])
    return "/*!\n" + "\n".join(f" * {r}".rstrip() for r in rows) + "\n */\n"


def page_notice():
    """글꼴을 담은 HTML 한 장에 넣는 글: 저작권 줄 전부 + OFL 전문(파일 하나만 따로 돌아다녀도 라이선스를 볼 수 있게)."""
    return "\n".join([f"{FAMILY} {version()}", ABOUT, "", *notices(), "", TRADEMARK, "", ofl_body()])


def hanja(c):
    """한자인가(통합 한자 · 호환 한자 · 부수). 되풀이표 々와 숫자 〇는 부호로 센다. 안내 문서와 비교 표가 함께 쓴다."""
    return unicodedata.name(chr(c), "").startswith(("CJK UNIFIED", "CJK COMPAT", "KANGXI", "CJK RADICAL"))


def jamo(c):
    """한글 낱자인가(호환 낱자와 반각). 채움 문자는 세지 않는다. 안내 문서와 비교 표가 함께 쓴다."""
    n = unicodedata.name(chr(c), "")
    return n.startswith(("HANGUL LETTER", "HALFWIDTH HANGUL LETTER")) and "FILLER" not in n


def ksx1001():
    """한국 산업 표준 KS X 1001의 글자 8,227자: 부호 989자, 한글 2,350자, 한자 4,888자."""
    out = {0x3164, 0x327E}      # 파이썬의 euc_kr이 풀지 못하는 두 자리: 채움 문자(A4D4)와 2002년에 더한 우편 기호 ㉾(A2E8). 맥의 iconv가 푸는 것과 다른 것은 이 둘뿐이다
    for a in (*range(0xA1, 0xAD), *range(0xB0, 0xC9), *range(0xCA, 0xFE)):
        for b in range(0xA1, 0xFF):
            try:
                out.add(ord(bytes([a, b]).decode("euc_kr")))
            except UnicodeDecodeError:      # 비어 있는 자리
                pass
    return out


def facts():
    """안내 문서에 적는 수. 만든 가변 글꼴에서 센다."""
    from build_allo import OUT
    from fontTools.ttLib import TTFont

    font = TTFont(OUT, lazy=True)
    cm = font.getBestCmap()
    n = {"TOTAL": sum(1 for c in cm if unicodedata.category(chr(c)) != "Co"), "HANGUL": sum(1 for c in cm if 0xAC00 <= c <= 0xD7A3), "JAMO": sum(map(jamo, cm)), "HANJA": sum(map(hanja, cm)), "KS": len(ksx1001()), "KS_LACK": len(ksx1001() - set(cm)),
         "RAISED": sum(1 for g in font.getGlyphOrder() if g.endswith(".hang"))}
    return {k: f"{v:,}" for k, v in n.items()}


def columns(s):
    """글자만으로 된 글에서 차지하는 칸 수. 한글 · 한자는 두 칸이다."""
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def wrapped(head, text, width=100):
    """글을 폭에 맞춰 여러 줄로 나눈다. 둘째 줄부터는 head의 폭만큼 들여 쓴다."""
    rows = [head]
    for word in text.split(" "):
        gap = " " if rows[-1].strip() != head.strip() and rows[-1].strip() else ""
        if gap and columns(rows[-1] + gap + word) > width:
            rows.append(" " * columns(head))
            gap = ""
        rows[-1] += gap + word
    return "\n".join(rows)


def table(name, pattern):
    """안내 문서에서 줄이 pattern의 꼴인 표를 뽑는다 [(첫 칸, 둘째 칸)]. 그 표에 꼴이 다른 줄이 하나라도 있으면 멈춘다: 말없이 빠지지 않는다."""
    for t in re.findall(r"(?:^\|.*\n)+", (TEXTS / name).read_text(encoding="utf-8"), re.M):
        rows = {row: re.fullmatch(pattern, row) for row in t.splitlines()[2:]}      # 머리줄과 그 아래의 선은 뺀다
        if any(rows.values()):
            if not all(rows.values()):
                raise SystemExit(f"packaging/{name}: 표에서 뽑지 못한 줄이 있다: {[row for row, m in rows.items() if not m]}")
            return [m.groups() for m in rows.values()]
    raise SystemExit(f"packaging/{name}: 뽑을 표가 없다: {pattern}")


def moves():
    """Pretendard와 번호가 다른 기능. README.en.md의 표를 한 줄로 옮긴 것으로, FONTLOG.txt가 쓴다. 번호 대신 글을 적은 줄(ss05)은 뺀다."""
    rows = table("README.en.md", r"\| [^|`]+ \| ((?:`\w{4}` ?)+)\| ((?:`\w{4}` ?)+|[A-Z][a-z ]+)\|")
    return ", ".join(f"{' and '.join(a.split())} to {' and '.join(b.split())}".replace("`", "") for a, b in rows if "`" in b)


def unbold(text):
    """굵은 글씨가 되지 못하는 자리. 마크다운은 닫는 ** 바로 앞이 부호이고 바로 뒤가 글자이면(**이름(Name)**의), 여는 **도 거꾸로 그러면 별표를 그대로 보인다."""
    return [m.group() for m in re.finditer(r"(.?)\*\*([^*\n]+)\*\*(?=(.?))", text)
            if re.match(r"\w", m[1]) and re.match(r"[^\w\s]", m[2]) or re.search(r"[^\w\s]$", m[2]) and re.match(r"\w", m[3]) or m[2] != m[2].strip()]


KINDS = {"install", "otf", "web", "fixed", "rond", "static", "oblique", "big", "site", "npm", "host", "beta"}      # 틀의 줄 머리에 쓰는 표시: 묶음 셋(package_allo)과 꾸러미 넷(build_web), big은 나누지 않은 파일이 큰 꾸러미, site는 시험 페이지의 주소를 정한 때, npm과 host는 npm에 올린 뒤와 올리기 전, beta는 1.0.0보다 앞선 판


TERMS = (f"{KOREAN}은 [SIL 오픈 폰트 라이선스 1.1](OFL.txt)로 배포합니다. 글꼴 단독 판매를 제외한 상업적 이용과 수정, 재배포가 가능합니다. "
         "수정한 글꼴을 배포할 때는 같은 라이선스를 적용하고 [OFL.txt](OFL.txt)의 저작권 표시를 모두 유지해야 하며, 글꼴 이름에 " + ", ".join(RFN) + "를 사용할 수 없습니다.")
TERMS_EN = (f"{FAMILY} is released under the [SIL Open Font License 1.1](OFL.txt). You may use, modify and redistribute it, including commercially, but not sell it by itself. "
            "If you distribute a modified version, use the same license, keep every copyright notice in [OFL.txt](OFL.txt), and do not use the names " + f"{', '.join(RFN[:-1])} or {RFN[-1]}.")      # 안내 문서 넷(README 셋, README.txt)이 같은 문단을 쓴다. 조건을 골라 적으면 그것만 지키면 되는 것으로 읽힌다


def fill(name, only="", **more):
    """packaging/의 틀 하나를 채운다. 모르는 자리가 남으면 멈춘다. only: 줄 머리에 [이름 …]이 있는 줄은 only에 그 이름이 있을 때만 넣는다(묶음 셋의 README.txt와 꾸러미 넷의 README.md가 저마다 틀 하나에서 나온다)."""
    row = lambda o, name, author, brief: f"| [{name}]({o.url})" + (f" {o.version}" if o.version else "") + f" | {author} | {brief} |"
    parts = ["| 글꼴 | 저작자 | 사용한 부분 |", "|---|---|---|", *(row(o, o.name, o.author, o.brief[0]) for o in ORIGINS)]
    english = ["| Font | Author | Used for |", "|---|---|---|", *(row(o, o.name_en or o.name, o.author_en or o.author, o.brief[1]) for o in ORIGINS)]
    source = [f"  - {o.name_en or o.name}{f' {o.version}' if o.version else ''} by {o.author_en or o.author}\n    {o.url}\n    {o.use}" for o in ORIGINS]
    terms = [t if name.endswith(".md") else wrapped("  ", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t), 110) for t in (TERMS, TERMS_EN)]
    only += (" site" if SITE else "") + (" npm" if ON_NPM else " host") + (" beta" if VERSION < 1 else "")
    want = {"FAMILY": FAMILY, "KOREAN": KOREAN, "TERMS": terms[0], "TERMS_EN": terms[1], "SITE": SITE, "MOVES": moves(),
            "CODE_LICENSE": f"[{CODE_LICENSE}](packaging/LICENSE-{CODE_LICENSE}.txt)" if CODE_LICENSE else "(license of the scripts)", "VF": VARIABLE, "PS": PS_FAMILY, "NPM": NPM, "VERSION": version(), "URL": URL or "(repository address)", "LINE": "{{LINE}}",
            "NOTICES": "\n\n".join(notices()), "ORIGINS": "\n".join(parts), "ORIGINS_EN": "\n".join(english), "SOURCES": "\n".join(source),
            "CREDITS": DESIGNERS.replace("; ", ";\n"), "MAKER": MAKER or "(name of the maker)",
            "CHANGELOG": "\n\n".join(f"  {v} ({d})\n" + "\n".join(f"    - {en}" for _, en in rows) for v, d, rows in CHANGES), "HISTORY": "\n\n".join(f"## {v} ({d})\n\n" + "\n\n**English**\n\n".join("\n".join(f"- {r[k]}" for r in rows) for k in (0, 1)) for v, d, rows in CHANGES),
            "NEWS": "\n".join(f"- {ko}" for ko, _ in CHANGES[0][2]), "NEWS_EN": "\n".join(f"- {en}" for _, en in CHANGES[0][2]), "CDN": "https://cdn.jsdelivr.net/npm/" if ON_NPM else "/fonts/", "PIN": f"@{version()}" if ON_NPM else "", "JS": "" if ON_NPM else "./fonts/", **more}
    text = ""
    for row in (TEXTS / name).read_text(encoding="utf-8").splitlines(keepends=True):
        m = re.match(r"\[([^\]]*)\](?: |$)", row)
        if m and not set(m[1].split()) <= KINDS:
            raise SystemExit(f"packaging/{name}: 줄 머리에 모르는 표시가 있다: {row.strip()}")
        text += row if not m else row[m.end():] if set(only.split()) & set(m[1].split()) else ""
    want = {**want, **(facts() if re.search(r"\{\{(TOTAL|HANGUL|JAMO|HANJA|RAISED|KS|KS_LACK)\}\}", text) else {})}
    left = set(re.findall(r"\{\{(\w+)\}\}", text)) - set(want)
    if left:
        raise SystemExit(f"packaging/{name}: 모르는 자리 {sorted(left)}")
    closed = (ord(KOREAN[-1]) - 0xAC00) % 28 if "가" <= KOREAN[-1] <= "힣" else None      # 한국어 이름의 끝소리. 이름 뒤에 붙는 조사가 맞는지 본다. 라틴 문자로 적은 이름 뒤에는 조사를 바로 붙이지 않는다
    wrong = "은|는|이|가|을|를|과|와|로|으로" if closed is None else "은|이|을|과|으로" if not closed else "는|가|를|와|로"
    stuck = re.findall(r"\{\{(?:FAMILY|VF|PS|NPM|PACKAGE)\}\}(?:은|는|이|가|을|를|과|와|로|으로)(?![가-힣])", text) + re.findall(r"\{\{KOREAN\}\}(?:" + wrong + r")(?![가-힣])", text)
    if stuck:
        raise SystemExit(f"packaging/{name}: 이름 바로 뒤에 받침에 따라 달라지는 조사가 있다: {stuck}")
    text = re.sub(r"\{\{(\w+)\}\}", lambda m: want[m.group(1)], text)
    text = text if ON_NPM else re.sub(r"(?m); // npm install .*$", ";", text)
    text = re.sub(r"^(.+)\n\{\{LINE\}\}$", lambda m: f"{m.group(1)}\n{'=' * columns(m.group(1))}", text, flags=re.M)      # 제목 아래의 줄은 제목의 폭만큼
    if "{{" in text or "}}" in text:
        raise SystemExit(f"packaging/{name}: 채우지 못한 자리가 있다: {re.findall(r'.*(?:{{|}}).*', text)}")
    bare = [row for row in text.split("\n") if re.search(r"[가-힣]다\s*(?:\|\s*)?$", row)]
    if bare:
        raise SystemExit(f"packaging/{name}: 마침표가 없는 문장이 있다: {bare}")
    if re.search("[—–]", text):
        raise SystemExit(f"packaging/{name}: 긴 줄표가 있다(쉼표 · 쌍점 · 괄호 · 붙임표로 쓴다): {[row for row in text.split(chr(10)) if re.search('[—–]', row)]}")
    if name.endswith(".md") and unbold(text):
        raise SystemExit(f"packaging/{name}: 굵은 글씨가 되지 않는 자리가 있다: {unbold(text)}")
    return text


def version():
    """사람이 읽는 판. 글꼴의 판 1.309는 1.3.9다(소수 첫째 자리가 둘째 수, 나머지 두 자리가 셋째 수: Allo와 Pretendard가 읽는 방식). npm의 판도 이 값을 쓴다."""
    return version_of(VERSION)


def sentence(s):
    return s if s.endswith(".") else s + "."


def style_name(weight, oblique=False):
    """고정 굵기 글꼴의 모양 이름: Regular · Bold · Oblique · Bold Oblique …"""
    return STYLES[weight] if not oblique else "Oblique" if weight == 400 else f"{STYLES[weight]} Oblique"


def ps_name(weight, oblique=False):
    return f"{PS_FAMILY}-{style_name(weight, oblique).replace(' ', '')}"


def spare_names(font):
    """이름표의 256번 뒤에서 어느 표도 가리키지 않는 번호. 다른 글꼴의 축과 자리의 이름이 따라 들어온 것이다."""
    from fontTools.ttLib.tables._n_a_m_e import NameRecordVisitor

    seen = NameRecordVisitor()
    for t in ("GSUB", "GPOS", "fvar", "STAT"):
        if t in font:
            seen.visit(font[t].table.FeatureList if t[0] == "G" else font[t])
    return {r.nameID for r in font["name"].names if r.nameID > 255} - seen.seen


def nameless(font):
    """spare_names의 거꾸로: 표가 가리키는데 이름표에 없는 번호. 글꼴을 자르는 도구(hb-subset)가 256번 뒤의 이름을 스스로 남기는 데 기대고 있어, 묶음에 넣을 때 본다."""
    every = SimpleNamespace(names=[SimpleNamespace(nameID=i) for i in range(256, 0x8000)])      # 이름을 모두 가진 이름표에서 쓰이지 않는 것을 빼면 가리키는 번호가 남는다
    free = spare_names({"name": every, **{t: font[t] for t in ("GSUB", "GPOS", "fvar", "STAT") if t in font}})
    return {r.nameID for r in every.names} - free - {r.nameID for r in font["name"].names}


def korean(name):
    """이름표의 영어 칸에서 나오는 한국어 칸 {번호: 이름}."""
    return {r.nameID: r.toUnicode().replace(FAMILY, KOREAN) for r in name.names if r.nameID in KO_IDS and r.langID == EN}


def apply(font, weight=None, full=True, oblique=False):
    """글꼴 하나의 이름표 · 벤더 칸 · 판을 우리 것으로 쓴다. weight가 없으면 가변 글꼴이고, 있으면 그 굵기의 고정 글꼴이다(굵기 칸과 굵은 글꼴 · 기울임 표시까지 쓴다).
    full: 13번에 OFL 전문을 넣는다(거짓이면 안내 문장과 주소만)."""
    name, os2 = font["name"], font["OS/2"]
    fixed = {0: " ".join(map(sentence, notices())), 5: f"Version {VERSION:.3f}", 7: TRADEMARK, 8: MAKER, 9: DESIGNERS, 10: ABOUT, 11: URL, 12: URL,
             13: ofl_text() if full else LICENSE_NOTE, 14: LICENSE_URL}
    if weight is None:
        own = {f"{PS_FAMILY}VF": f"{PS_FAMILY}VF", VARIABLE: VARIABLE}          # 이미 우리 이름이면 그대로 둔다(나눈 웹 글꼴은 이름을 붙인 글꼴에서 다시 만든다)
        swap = {**own, "AlloVariable": f"{PS_FAMILY}VF", "Allo Variable": VARIABLE, "Allo": VARIABLE}
        for r in name.names:
            s = r.toUnicode()
            if r.nameID in FAMILY_IDS or r.nameID > 255 and "Allo" in s:
                r.string = re.sub("|".join(map(re.escape, swap)), lambda m: swap[m.group(0)], s)
        ps, fixed[4] = name.getDebugName(6), VARIABLE       # 맥은 전체 이름(4) 뒤에 자리의 이름을 붙인다: 바탕처럼 'Regular'까지 적어 두면 '… Regular Thin'이 된다
    else:
        style, bold, four = style_name(weight, oblique), weight == 700, weight in (400, 700)
        ps, full_name = ps_name(weight, oblique), f"{FAMILY} {style}"
        # 1 · 2번은 한 가족에 보통 · 굵게 · 기울임밖에 모르는 프로그램이 읽는다. 나머지 굵기는 저마다 한 가족으로 두고 16 · 17번에 본래 이름을 적는다
        short = " ".join((["Bold"] if bold else []) + (["Italic"] if oblique else [])) or "Regular"
        fixed.update({1: FAMILY if four else f"{FAMILY} {STYLES[weight]}", 2: short, 4: full_name, 6: ps,
                      16: FAMILY if short != style else "", 17: style if short != style else "", 18: "", 20: "", 21: "", 22: "", 25: ""})
        os2.usWeightClass, os2.panose.bWeight = weight, weight // 100 + 1      # panose의 무게: Thin 2 … Black 10(Pretendard와 같다. 글꼴이 없는 컴퓨터가 대신할 글꼴을 고를 때 본다)
        # 기울임(0) · 굵게(5) · 보통(6: 둘 다 아닐 때) · 비스듬히 기울인 글꼴(9)
        os2.fsSelection = os2.fsSelection & ~(1 << 0 | 1 << 5 | 1 << 6 | 1 << 9) | bold << 5 | (1 << 0 | 1 << 9 if oblique else 0 if bold else 1 << 6)
        font["head"].macStyle = bold | oblique << 1
    fixed[3] = f"{VERSION:.3f};{VENDOR.strip() or 'NONE'};{ps}"
    name.names = [r for r in name.names if r.nameID not in fixed and r.langID != KO]
    for i, s in fixed.items():
        if s:
            name.setName(s, i, 3, 1, EN)
    for i, s in korean(name).items() if full else ():      # 웹용 조각은 설치하는 글꼴이 아니라서 한국어 이름을 넣지 않는다
        name.setName(s, i, 3, 1, KO)
    os2.achVendID, os2.fsType = VENDOR, 0
    font["head"].fontRevision = VERSION


def name_items():
    """글꼴 이름에서 고쳐야 할 것. 어긋나면 빌드를 시작하지 않는다(build_allo: 네 시간 뒤에 알게 되지 않게)."""
    both = f"{FAMILY} {KOREAN}"
    words = [w.upper() for w in re.findall(r"[A-Za-z]+", both)]
    out = [f"글꼴 이름에 원본의 이름이 들어 있다: {n}" for n in RESERVED + AVOID if n.lower() in both.lower()]
    out += [f"글꼴 이름에 원본의 예약 이름에 든 낱말이 있다: {n}" for n in RESERVED_WORDS if n in words]
    for s in (f"{family}{more}" for family in (FAMILY, KOREAN) for more in (f" VF {LONGEST}", f" {max(STYLES.values(), key=len)}")):
        if len(s) > NAME_MAX:
            out.append(f"글꼴 이름이 윈도우의 한도 {NAME_MAX}자를 넘는다: {s}({len(s)}자)")
    return out


def open_items():
    """공개하기 전에 정하거나 고쳐야 할 것."""
    out = name_items()
    out += [f"비어 있는 칸: {label}" for label, v in (("만든 쪽의 이름(MAKER)", MAKER), ("저장소 주소(URL)", URL), ("공개하는 날(DATE)", DATE),
                                                       ("스크립트의 라이선스(CODE_LICENSE)", CODE_LICENSE)) if not v]
    for name in (FAMILY, KOREAN):
        day = NAME_CLEARED.get(name)
        if not day:
            out.append(f"상표 조회를 마친 기록(NAME_CLEARED)이 없는 이름: {name}")
        elif DATE and (datetime.date.fromisoformat(DATE) - day).days > CLEAR_DAYS:
            out.append(f"상표를 조회한 지({day}) 석 달이 넘었다: 다시 조회한다: {name}")
    if CODE_LICENSE and not (TEXTS / f"LICENSE-{CODE_LICENSE}.txt").exists():
        out.append(f"스크립트의 라이선스 전문이 없다: packaging/LICENSE-{CODE_LICENSE}.txt")
    elif CODE_LICENSE and MAKER not in (TEXTS / f"LICENSE-{CODE_LICENSE}.txt").read_text(encoding="utf-8"):
        out.append(f"packaging/LICENSE-{CODE_LICENSE}.txt의 저작권 줄에 만든 쪽의 이름({MAKER})이 없다")
    first = CHANGES[-1][1]
    if first[:4].isdigit() and first[:4] != str(YEAR):
        out.append(f"저작권 줄의 연도(YEAR {YEAR})가 첫 판을 공개한 해({first[:4]})와 다르다")
    return out


def problems(font, full=True):
    """글꼴 하나의 이름표 · 라이선스 표기에서 어긋난 것."""
    from fontTools.misc import timeTools

    rows = font["name"].names
    get = lambda i: [r.toUnicode() for r in rows if r.nameID == i and r.langID != KO]
    out, ko = [], {r.nameID: r.toUnicode() for r in rows if r.langID == KO}
    if ko != (korean(font["name"]) if full else {}):
        out.append(f"이름표의 한국어 칸이 다르다: {ko}")
    out += [f"쓰이지 않는 이름이 {len(n)}개 있다" for n in [spare_names(font)] if n]
    zero = " ".join(get(0))
    out += [f"저작권 칸(0)에 없는 줄: {n}" for n in notices() if n not in zero]
    if get(7) != [TRADEMARK]:
        out.append("상표 고지(7)가 원문과 다르다")
    if not get(13) or any(not s.startswith(ofl_text()[:60] if full else LICENSE_NOTE[:60]) for s in get(13)):
        out.append("라이선스 칸(13)이 없거나 다르다")
    if full and any(ofl_body().strip()[-200:] not in s for s in get(13)):
        out.append("라이선스 칸(13)에 OFL 전문이 없다")
    if get(14) != [LICENSE_URL]:
        out.append("라이선스 주소 칸(14)이 없거나 다르다")
    for i, v in ((8, MAKER), (11, URL), (12, URL), (9, DESIGNERS), (10, ABOUT)):      # 원저자의 이름 · 주소가 만든 쪽의 칸(8 · 11 · 12)에 남아 있지 않은지도 여기서 걸린다
        if get(i) != ([v] if v else []):
            out.append(f"이름표의 {i}번이 {v!r}이 아니다: {get(i)}")
    if font["head"].modified != timeTools.timestampSinceEpoch(EPOCH):
        out.append(f"만든 때(head.modified)가 이 판의 날짜 {DATE or f'{YEAR}-01-01'}가 아니다")
    names = [r.toUnicode() for r in rows if r.nameID in FAMILY_IDS or r.nameID > 255 and "-" in r.toUnicode()]
    out += [f"글꼴 이름에 원본의 이름이 있다: {s}" for s in names for n in RESERVED + AVOID if n.lower() in s.lower()]
    want = VARIABLE if "fvar" in font else FAMILY
    if (get(16) or get(1)) != [want]:
        out.append(f"가족 이름(16, 없으면 1)이 {want}이 아니다: {get(16) or get(1)}")
    if "fvar" in font and get(4) != get(1):
        out.append(f"가변 글꼴의 전체 이름(4)이 가족 이름(1)과 다르다: {get(4)} · {get(1)}")
    if "fvar" not in font:
        w, flags, lean = font["OS/2"].usWeightClass, font["OS/2"].fsSelection, font["post"].italicAngle != 0
        if get(4) != [f"{FAMILY} {style_name(w, lean)}"] or get(6) != [ps_name(w, lean)]:
            out.append(f"굵기 {w}의 이름(4 · 6)이 다르다: {get(4)} {get(6)}")
        if font["OS/2"].panose.bWeight != w // 100 + 1:
            out.append(f"굵기 {w}의 panose 무게가 다르다: {font['OS/2'].panose.bWeight}")
        short = {(0, 0): "Regular", (1, 0): "Bold", (0, 1): "Italic", (1, 1): "Bold Italic"}[w == 700, lean]
        if get(2) != [short] or (bool(flags & 32), bool(flags & 1), bool(flags & 64), bool(flags & 512)) != (w == 700, lean, short == "Regular", lean) or font["head"].macStyle != ((w == 700) | lean << 1):
            out.append(f"굵은 글꼴 · 기울임 표시가 어긋난다: 굵기 {w}, 이름 2 {get(2)}, fsSelection {flags:#x}, macStyle {font['head'].macStyle}")
    out += [f"가족 이름(1)이 {NAME_MAX}자를 넘는다: {s}" for s in get(1) if len(s) > NAME_MAX]
    if "fvar" in font:                                   # 가변 글꼴의 굵기마다 붙는 이름. 한도를 넘는지는 이름을 정할 때 본다(open_items)
        out += [f"가변 글꼴에 {LONGEST!r}보다 긴 굵기 이름이 있다: {s}" for s in sorted({font["name"].getDebugName(i.subfamilyNameID) for i in font["fvar"].instances}) if len(s) > len(LONGEST)]
    if font["OS/2"].achVendID != VENDOR:
        out.append(f"벤더 칸이 우리 것({VENDOR!r})이 아니다: {font['OS/2'].achVendID!r}")
    if font["OS/2"].fsType:
        out.append(f"심기 제한(fsType)이 0이 아니다: {font['OS/2'].fsType}")
    if abs(font["head"].fontRevision - VERSION) > 0.0005 or get(5) != [f"Version {VERSION:.3f}"]:
        out.append(f"판이 다르다: head {font['head'].fontRevision:.3f}, 이름표 {get(5)}")
    return out


def main(args):
    if "--write" in args:
        OFL_FILE.write_text(ofl_text(), encoding="utf-8")
        return print(f"→ {OFL_FILE.relative_to(ROOT)}")
    files = [a for a in args if not a.startswith("--")]
    if files:
        from fontTools.ttLib import TTFont

        bad = 0
        for f in files:
            ps = problems(TTFont(f, lazy=True), full="--slice" not in args)
            bad += len(ps)
            print(f"{f}: " + ("이상 없음" if not ps else " / ".join(ps)))
        raise SystemExit(1 if bad else 0)
    left = open_items() + texts_off()
    print("공개하기 전에 정하거나 고칠 것: " + ("없음" if not left else ""))
    for s in left:
        print(f"  - {s}")
    raise SystemExit(1 if left else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
