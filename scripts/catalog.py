"""측정·라이선스 확인·시험 페이지가 함께 쓰는 글꼴 목록.

각 항목은 sources/ 아래 파일 경로(fetch_sources.py가 받은 위치)와 굵기를 적는다.
가변 글꼴은 `variable`에 파일 하나, 고정 굵기만 있는 글꼴은 `statics`에 {굵기: 파일}을 둔다.
"""
from __future__ import annotations

from pathlib import Path

import identity

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources"

ALLO = "allo/Allo-{0}/Allo-{0}".format(identity.VERSIONS["allo"])
GEIST = "geist/geist-font-v{}/geist-font".format(identity.VERSIONS["geist"])
PRETENDARD = "pretendard/Pretendard-{}".format(identity.VERSIONS["pretendard"])
PRETENDARD_JP = "pretendardjp/PretendardJP-{}".format(identity.VERSIONS["pretendardjp"])      # 한자

FAMILIES: dict[str, dict] = {
    # ── 대상 라틴 글꼴 ──
    "allo": {
        "name": "Allo", "role": "target", "css": "Allo",
        "variable": f"{ALLO}/fonts/variable/AlloVariable.ttf",
        "fixed": f"{ALLO}/fonts/otf/Allo-{{style}}.otf",      # 고정 굵기 글꼴의 힌트를 가져온다(build_static)
        "license_files": [f"{ALLO}/OFL.txt"],
    },
    "geist-sans": {
        "name": "Geist Sans", "role": "target", "css": "Geist",
        "variable": f"{GEIST}/Geist/variable/Geist[wght].ttf",
        "variable_italic": f"{GEIST}/Geist/variable/Geist-Italic[wght].ttf",
        "license_files": ["geist/OFL.txt", f"{GEIST}/OFL.txt"],
    },
    "geist-serif": {
        "name": "Geist Serif", "role": "target", "css": "Geist Serif",
        "variable": f"{GEIST}/GeistSerif/variable/GeistSerif[ELSH].ttf",
        "license_files": ["geist/OFL.txt"],
    },
    # ── 산세리프 후보 ──
    "pretendard": {
        "name": "Pretendard", "role": "sans", "css": "Pretendard Variable",
        "variable": f"{PRETENDARD}/public/variable/PretendardVariable.ttf",
        "license_files": ["pretendard/LICENSE", f"{PRETENDARD}/LICENSE.txt"],
    },
    "suit": {
        "name": "SUIT", "role": "sans", "css": "SUIT Variable",
        "variable": "suit/SUIT-Variable-ttf/SUIT-Variable.ttf",
        "license_files": ["suit/LICENSE"],
    },
    "nanumsquareneo": {
        "name": "나눔스퀘어 네오", "role": "sans", "css": "NanumSquare Neo Variable",
        "variable": "nanumsquareneo/NaverNanumSquareNeo/NanumSquareNeo/NanumSquareNeo-Variable.ttf",
        "license_files": [],
    },
    "wantedsans": {
        "name": "Wanted Sans", "role": "sans", "css": "Wanted Sans Variable",
        "variable": "wantedsans/WantedSans-1.0.3/variable/WantedSansVariable.ttf",
        "license_files": ["wantedsans/OFL.txt", "wantedsans/WantedSans-1.0.3/OFL.txt"],
    },
    "lineseed": {
        "name": "LINE Seed Sans KR", "role": "sans", "css": "LINE Seed Sans KR",
        "statics": {
            100: "lineseed/LINE_Seed_Sans_KR/LINE_SeedKR_2023.09.06/TTF/LINESeedKR-Th.ttf",
            400: "lineseed/LINE_Seed_Sans_KR/LINE_SeedKR_2023.09.06/TTF/LINESeedKR-Rg.ttf",
            700: "lineseed/LINE_Seed_Sans_KR/LINE_SeedKR_2023.09.06/TTF/LINESeedKR-Bd.ttf",
        },
        "license_files": [],
    },
    "paperlogy": {
        "name": "페이퍼로지", "role": "sans", "css": "Paperlogy",
        "statics": {
            100 * i: f"paperlogy/Paperlogy-1.001/Paperlogy-{i}{n}.ttf"
            for i, n in enumerate(
                ["Thin", "ExtraLight", "Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold", "Black"], 1
            )
        },
        "license_files": ["paperlogy/OFL license.txt"],
    },
    "notosanskr": {
        "name": "Noto Sans KR", "role": "sans", "css": "Noto Sans KR Variable",
        "variable": "notosanskr/NotoSansKR[wght].ttf",
        "license_files": ["notosanskr/OFL.txt"],
    },
    # ── 명조 후보(참고용) ──
    "notoserifkr": {
        "name": "Noto Serif KR", "role": "serif", "css": "Noto Serif KR Variable",
        "variable": "notoserifkr/NotoSerifKR[wght].ttf",
        "license_files": ["notoserifkr/OFL.txt"],
    },
    "maruburi": {
        "name": "마루부리", "role": "serif", "css": "MaruBuri",
        "statics": {
            200: "maruburi/maruburi/마루 부리/MaruBuriTTF/MaruBuri-ExtraLight.ttf",
            300: "maruburi/maruburi/마루 부리/MaruBuriTTF/MaruBuri-Light.ttf",
            400: "maruburi/maruburi/마루 부리/MaruBuriTTF/MaruBuri-Regular.ttf",
            600: "maruburi/maruburi/마루 부리/MaruBuriTTF/MaruBuri-SemiBold.ttf",
            700: "maruburi/maruburi/마루 부리/MaruBuriTTF/MaruBuri-Bold.ttf",
        },
        "license_files": [],
    },
    "hahmlet": {
        "name": "함렛", "role": "serif", "css": "Hahmlet Variable",
        "variable": "hahmlet/Hahmlet[wght].ttf",
        "license_files": ["hahmlet/OFL.txt"],
    },
    "songmyung": {
        "name": "송명", "role": "serif", "css": "Song Myung",
        "statics": {400: "songmyung/SongMyung-Regular.ttf"},
        "license_files": ["songmyung/OFL.txt"],
    },
    "diphylleia": {
        "name": "산하엽", "role": "serif", "css": "Diphylleia",
        "statics": {400: "diphylleia/Diphylleia-Regular.ttf"},
        "license_files": ["diphylleia/OFL.txt"],
    },
    "jejumyeongjo": {
        "name": "제주명조", "role": "serif", "css": "Jeju Myeongjo",
        "statics": {400: "jejumyeongjo/JejuMyeongjo-Regular.ttf"},
        "license_files": ["jejumyeongjo/OFL.txt"],
    },
    "gowunbatang": {
        "name": "고운바탕", "role": "serif", "css": "Gowun Batang",
        "statics": {400: "gowunbatang/GowunBatang-Regular.ttf", 700: "gowunbatang/GowunBatang-Bold.ttf"},
        "license_files": ["gowunbatang/OFL.txt"],
    },
    "nanummyeongjo": {
        "name": "나눔명조", "role": "serif", "css": "Nanum Myeongjo",
        "statics": {
            400: "nanummyeongjo/NanumMyeongjo-Regular.ttf",
            700: "nanummyeongjo/NanumMyeongjo-Bold.ttf",
            800: "nanummyeongjo/NanumMyeongjo-ExtraBold.ttf",
        },
        "license_files": ["nanummyeongjo/OFL.txt"],
    },
    # ── 우리가 만든 시험판(build/ 아래, scripts/build_<대상>.py가 만든다. 파일이 없으면 측정·시험 페이지에서 빠진다) ──
    "allo-draft": {
        "name": identity.FAMILY, "role": "built", "target": "allo", "css": identity.FAMILY,
        "variable": f"build:allo/{identity.PS_FAMILY}[opsz,wght,ROND].ttf",
        "license_files": ["build:allo/OFL.txt"],
    },
}


def path(rel: str) -> Path:
    """sources/ 기준 경로. 'build:'로 시작하면 build/ 기준(우리가 만든 시험판)."""
    if rel.startswith("build:"):
        return ROOT / "build" / rel[len("build:"):]
    return SRC / rel


def available(fam: dict) -> bool:
    """시험판처럼 아직 만들지 않았을 수 있는 글꼴은 파일이 있을 때만 쓴다."""
    return representative_file(fam).exists()


def representative_file(fam: dict) -> Path:
    if "variable" in fam:
        return path(fam["variable"])
    statics = fam["statics"]
    w = 400 if 400 in statics else sorted(statics)[0]
    return path(statics[w])
