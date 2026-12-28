#!/usr/bin/env python3
"""대상별 비교 시험 페이지(specimens/<대상>.html)를 만든다.

    .venv/bin/python scripts/build_specimens.py            # 전부(비교 페이지 셋 + 시험판 페이지)
    .venv/bin/python scripts/build_specimens.py allo       # 하나만
    .venv/bin/python scripts/build_specimens.py site       # 공개할 시험 페이지 → dist/site/ (웹 꾸러미가 먼저 있어야 한다)
    .venv/bin/python scripts/build_specimens.py pictures   # README 맨 위의 그림 → dist/pictures/ (묶을 때 저절로 만들어 dist/repo/images/에 넣는다)

- 틀은 specimens/template.html 하나이고, 대상별 설정(문장·크기·조절 축·후보)은 PAGES에 둔다.
- 글꼴은 페이지에 쓰는 글자만 남긴 WOFF2 조각으로 잘라(가변 축·OpenType 기능은 유지) HTML 안에 data: URL로 넣는다.
  Chrome은 file:// 페이지에서 바깥 글꼴 파일을 막으므로, 파일 하나로 두면 더블클릭으로 바로 열린다.
- 결과 HTML에는 원본 글꼴을 자른 조각이 들어 있으므로 커밋하지 않는다(.gitignore). 다시 만들려면 이 스크립트를 돌린다.
  비교 페이지 셋은 이 컴퓨터에서 보기만 한다: 원본의 예약 이름이 든 글꼴을 잘라 담아서 밖으로 내면 그 글꼴들의 조건(이름)에 어긋난다.
  시험판 페이지는 우리 글꼴만 담고 저작권 · 라이선스 표기(identity.py)를 함께 넣으므로 글꼴과 같이 내보낼 수 있다.
- 공개할 시험 페이지(site)는 시험판 페이지와 같은 틀이다. 글꼴을 담지 않고 나눈 웹 글꼴을 곁에 두어, 쓰인 글자가 든 파일만 받는다.
- README의 그림(pictures)은 틀 packaging/pictures.html을 화면 없는 크롬으로 찍은 것이다: 굵기와 둥근 정도, 기능 아홉 가지. 밝은 바탕과 어두운 바탕으로 두 장씩이다.
- 측정값은 data/metrics.json(scripts/measure.py)에서 읽는다.
"""
from __future__ import annotations

import base64
import io
import json
import shutil
import string
import subprocess
import sys
import tempfile
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import identity  # noqa: E402
from browser import CHROME  # noqa: E402
from catalog import FAMILIES, ROOT, available, path  # noqa: E402

TEMPLATE = ROOT / "specimens" / "template.html"
DRAFT_TEMPLATE = ROOT / "specimens" / "draft.html"
SHARED_CSS = ROOT / "specimens" / "specimen.css"
SHARED_JS = ROOT / "specimens" / "specimen.js"
METRICS = ROOT / "data" / "metrics.json"

LICENSE_NOTE = {  # 예약 이름
    "pretendard": "RFN Pretendard", "suit": "RFN SUIT", "nanumsquareneo": "RFN NanumSquareNeo",
    "notosanskr": "RFN Source", "notoserifkr": "RFN Source", "maruburi": "RFN MaruBuri",
    "nanummyeongjo": "RFN Nanum", "jejumyeongjo": "RFN Jeju Myeongjo",
}

PAGES = {
    "allo": {
        "title": "Allo + 한글 후보",
        "target": "allo",
        "role": "sans",
        "samples": [
            "Allo는 따뜻하지만 귀엽지 않은 글꼴입니다.",
            "설정 Settings · 계정 Account · 알림 3건",
            "로그인 -> 대시보드 => 완료 (12월 1일, 14:30)",
            "Hamburgefonstiv HxH 가나다 한글 0123456789",
            "동그라미와 오렌지 Good Morning 0O 영원 응용",
        ],
        "sizes": [13, 16, 20, 28, 44, 72],
        "ladder": "Hamburg 한글 HxH 가나다",
        "ladder_size": 28,
        "axes": ["wght", "ROND", "opsz"],
    },
    "geist-sans": {
        "title": "Geist Sans + 한글 후보",
        "target": "geist-sans",
        "role": "sans",
        "samples": [
            "Geist로 만든 화면에 한글을 더합니다.",
            "Deploy 배포 완료: Production 프로덕션 12.4s",
            "The quick brown fox 다람쥐 헌 쳇바퀴에 타고파",
            "Hamburgefonstiv HxH 가나다 한글 0123456789",
            "동그라미와 오렌지 Good Morning 0O 영원 응용",
        ],
        "sizes": [13, 16, 20, 28, 44, 72],
        "ladder": "Hamburg 한글 HxH 가나다",
        "ladder_size": 28,
        "axes": ["wght"],
    },
    "geist-serif": {
        "title": "Geist Serif + 명조 후보",
        "target": "geist-serif",
        "role": "serif",
        "samples": [
            "새로운 시작 A New Beginning",
            "읽는 빛, Light to read.",
            "Hi! 점 모양 i·j·?;: 한글의 점(·)과 ㅎ 꼭지",
            "Hamburgefonstiv HxH 가나다 한글",
        ],
        "sizes": [20, 28, 40, 64, 96, 128],
        "ladder": "Hamburg 한글 HxH 가나다",
        "ladder_size": 44,
        "axes": ["ELSH", "wght"],
    },
}


# 만든 시험판을 보는 페이지: 글꼴 전체를 넣고 직접 입력·크기 조절을 한다(틀 specimens/draft.html).
DRAFTS = {
    "allo-draft": {
        "title": f"{identity.KOREAN}({identity.FAMILY})",
        "family": "allo-draft",
        "samples": ["오늘은 Seoul에서 Busan까지 2시간 40분 걸립니다."] + PAGES["allo"]["samples"][1:] + [
            'Bergerdorff 씨가 "버거"를 드시고 계십니다.',
            "다람쥐 헌 쳇바퀴에 타고파.",
            "大韓民國은 民主共和國이다.",
            "〈가〉《나》「다」『라』【마】〔바〕〖사〗〘아〙〚자〛⦅차⦆",
        ],
        "size": 64,
        "size_range": (12, 240),
    },
}


def shared(html: str) -> str:
    """공용 모양·도우미를 틀에 넣는다."""
    return html.replace("/*__SHARED_CSS__*/", SHARED_CSS.read_text()).replace("/*__SHARED_JS__*/", SHARED_JS.read_text())


def woff2_full(src: Path) -> Path:
    """글꼴 전체를 WOFF2로(원본보다 오래된 것이 있으면 다시 만든다). 약 2분."""
    out = src.with_suffix(".woff2")
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        font = TTFont(src)
        font.flavor = "woff2"
        font.save(out)
    return out


def build_draft(page_id: str, out: Path | None = None, src: Path | None = None) -> Path:
    """src: 담을 글꼴(없으면 빌드가 만든 것). 이름표 · 라이선스 표기가 어긋난 글꼴은 담지 않는다."""
    cfg = DRAFTS[page_id]
    fam = FAMILIES[cfg["family"]]
    src = src or path(fam["variable"])
    if not src.exists():
        raise SystemExit(f"{src.relative_to(ROOT)}가 없다: 먼저 scripts/build_allo.py를 돌린다")
    f = TTFont(src, lazy=True)
    wrong = identity.problems(f)
    if wrong:
        raise SystemExit(f"{src.name}의 이름표 · 라이선스 표기가 어긋난다: " + " / ".join(wrong))
    w2 = woff2_full(src)
    ax = axes(f)
    b64 = base64.b64encode(w2.read_bytes()).decode()
    face = (f'@font-face{{font-family:"{fam["css"]}";src:url(data:font/woff2;base64,{b64}) format("woff2");'
            f'font-weight:{ax["wght"][0]:g} {ax["wght"][2]:g};font-style:normal;font-display:block}}')
    out = out or ROOT / "specimens" / f"{page_id}.html"
    out.write_text(draft_page(cfg, ax, fam["css"], identity.css_banner() + face))
    print(f"→ {out.relative_to(ROOT)} (글꼴 전체 {w2.stat().st_size / 1e6:.1f} MB, 페이지 {out.stat().st_size / 1e6:.1f} MB)")
    return out


def axes(font) -> dict:
    return {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes}


def draft_page(cfg: dict, ax: dict, css: str, faces: str, links=()) -> str:
    """틀 specimens/draft.html을 채운다. faces: 글꼴을 부르는 CSS, links: 꼬리에 둘 [(이름, 주소)]."""
    data = {
        "title": cfg["title"], "css": css, "samples": cfg["samples"],
        "size": cfg["size"], "sizeMin": cfg["size_range"][0], "sizeMax": cfg["size_range"][1],
        "wght": [ax["wght"][0], ax["wght"][2]], "rond": [ax["ROND"][0], ax["ROND"][2]], "rondDefault": ax["ROND"][1],
        "opsz": list(ax["opsz"]), "notice": identity.page_notice(), "links": list(links),
    }
    html = shared(DRAFT_TEMPLATE.read_text())
    html = html.replace("/*__FONTFACES__*/", faces)
    html = html.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
    return html.replace("__TITLE__", cfg["title"])


def build_site() -> Path:
    """공개할 시험 페이지. 폴더째로 정적 호스팅에 올리면 된다."""
    import build_web

    pack, out = build_web.OUT_DIR / build_web.slug("rond"), ROOT / "dist" / "site"
    why = build_web.off("rond")
    if why:
        raise SystemExit(f"웹 꾸러미가 {why}: 먼저 scripts/build_web.py --only rond를 돌린다")
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(pack / "files", out / "font" / "files", ignore=shutil.ignore_patterns(f"{identity.PS_FAMILY}VF.*"))      # 나누지 않은 파일은 뺀다
    for name in ("index.css", "OFL.txt", build_web.APACHE):
        shutil.copy2(pack / name, out / "font" / name)
    links = [("내려받기", f"{identity.URL}/releases/latest"), ("쓰는 법", identity.URL)] if identity.URL else []
    ax = axes(TTFont(build_web.B.OUT, lazy=True))
    (out / "index.html").write_text(draft_page(DRAFTS["allo-draft"], ax, identity.VARIABLE, '@import url("font/index.css");', links))
    total = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"→ {out.relative_to(ROOT)}/ (파일 {sum(1 for f in out.rglob('*') if f.is_file())}개, {total / 1e6:.1f} MB)")
    return out


PICTURES = {"type": (800, 500), "why": (800, 266), "cards": (800, 348), "features": (800, 418), "social": (1280, 640)}      # README의 그림 {이름: 크기(CSS px)}. 두 배로 찍는다. social은 저장소의 주소를 붙였을 때 나오는 그림이라 밝은 바탕 하나를 제 크기로 찍는다


def pictures(out: Path = ROOT / "dist" / "pictures") -> list[Path]:
    """README 맨 위의 그림을 찍는다. 쓰인 글자만 담은 글꼴을 틀에 넣어, 누가 만들어도 같은 그림이 나온다."""
    html, src, made = identity.fill("pictures.html"), path(FAMILIES["allo-draft"]["variable"]), []
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        text, page = Path(d) / "text.txt", Path(d) / "page.html"
        text.write_text("".join(sorted(set(html))), encoding="utf-8")
        faces = []
        for name, file in {"K": src, "A": path(FAMILIES["allo"]["variable"]), "P": path(FAMILIES["pretendard"]["variable"])}.items():      # 뒤의 둘은 이어 쓴 모습을 견주는 그림에만 쓴다
            font = Path(d) / f"{name}.ttf"
            subprocess.run(["hb-subset", str(file), f"--text-file={text}", "--layout-features=*", "-o", str(font)], check=True)
            w = axes(TTFont(font, lazy=True))["wght"]
            faces.append(f'@font-face{{font-family:{name};src:url(data:font/ttf;base64,{base64.b64encode(font.read_bytes()).decode()});font-weight:{w[0]:g} {w[2]:g}}}')
        page.write_text(html.replace("/*__FONTFACES__*/", "\n".join(faces)), encoding="utf-8")
        for name, size in PICTURES.items():
            for dark in ("", "-dark") if name != "social" else ("",):
                png = out / f"{name}{dark}.png"
                png.unlink(missing_ok=True)
                subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--force-device-scale-factor={1 if name == 'social' else 2}", f"--user-data-dir={d}/profile", f"--window-size={size[0]},{size[1]}",
                                "--virtual-time-budget=8000", f"--screenshot={png}", f"file://{page}?of={name}{'&dark' if dark else ''}"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)      # 한 장에 몇 초면 되지만, 메모리가 모자라 묶음째 세워 둔 동안에도 시간은 간다
                if not png.exists():
                    raise SystemExit(f"그림을 찍지 못했다: {png.name}")
                made.append(png)
    print(f"→ {out.relative_to(ROOT)}/ (그림 {len(made)}장, {sum(f.stat().st_size for f in made) / 1e3:.0f} KB)")
    return made


def woff2_subset(src: Path, text: str) -> str:
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]  # calt·clig 화살표, ss·cv 등 원본 기능을 그대로 남긴다
    opts.hinting = False
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    font = TTFont(src)
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def font_faces(fid: str, fam: dict, text: str) -> tuple[list[str], int]:
    css_name = f"K-{fid}"
    faces, total = [], 0
    if "variable" in fam:
        f = TTFont(path(fam["variable"]), lazy=True)
        wght = next((a for a in f["fvar"].axes if a.axisTag == "wght"), None) if "fvar" in f else None
        wr = f"{wght.minValue:g} {wght.maxValue:g}" if wght else "400"
        b64 = woff2_subset(path(fam["variable"]), text)
        total += len(b64)
        faces.append(
            f'@font-face{{font-family:"{css_name}";src:url(data:font/woff2;base64,{b64}) format("woff2");'
            f"font-weight:{wr};font-style:normal;font-display:block}}"
        )
    else:
        for w, rel in sorted(fam["statics"].items()):
            b64 = woff2_subset(path(rel), text)
            total += len(b64)
            faces.append(
                f'@font-face{{font-family:"{css_name}";src:url(data:font/woff2;base64,{b64}) format("woff2");'
                f"font-weight:{w};font-style:normal;font-display:block}}"
            )
    return faces, total


def em(m, v):
    return None if v is None else v / m["vertical"]["upm"]


def family_data(fid: str, m: dict) -> dict:
    fam = FAMILIES[fid]
    weights = sorted(int(w) for w in m["weights"])
    stems_l, stems_i, tops, bots = {}, {}, [], []
    for w in weights:
        e = m["weights"][str(w)]
        if e["latin"].get("stem_l") is not None:
            stems_l[w] = em(m, e["latin"]["stem_l"])
        h = e.get("hangul")
        if h:
            si = h.get("stem_i_jamo") if h.get("stem_i_jamo") is not None else h.get("stem_i_in_syllable")
            if si is not None:  # 낱자 'ㅣ'가 없으면(산하엽) '이' 속 ㅣ로 잰다
                stems_i[w] = em(m, si)
            tops.append(em(m, h["ink_top"]))
            bots.append(em(m, h["ink_bottom"]))
    w400 = m["weights"].get("400") or m["weights"][str(weights[0])]
    lat = w400["latin"]
    syl = m.get("syllables") or {}
    return {
        "id": fid,
        "name": m["name"],
        "css": f"K-{fid}",
        "variable": "variable" in fam,
        "built": fam["role"] == "built",  # 합친 시험판: 라틴·한글이 한 파일이라 대상 글꼴을 앞에 두지 않는다
        "axes": m["axes"],
        "weights": weights,
        "cap": em(m, lat.get("capHeight")),
        "xh": em(m, lat.get("xHeight")),
        "hhea": [em(m, m["vertical"]["hhea"][0]), em(m, m["vertical"]["hhea"][1])],
        "hangulTop": sum(tops) / len(tops) if tops else None,
        "hangulBottom": sum(bots) / len(bots) if bots else None,
        "stemL": stems_l,
        "stemI": stems_i,
        "syllables": syl.get("count"),
        "rfn": LICENSE_NOTE.get(fid),
        "instances": m.get("instances", []),
        "opsz": {k: {"cap": em(m, v["capHeight"]), "xh": em(m, v["xHeight"])} for k, v in m.get("opsz_profile", {}).items()},
    }


def build(page_id: str, metrics: dict) -> Path:
    cfg = PAGES[page_id]
    tid = cfg["target"]
    built = [fid for fid, f in FAMILIES.items()
             if f["role"] == "built" and f.get("target") == tid and available(f) and fid in metrics]
    cands = built + [fid for fid, f in FAMILIES.items() if f["role"] == cfg["role"]]
    text = "".join(cfg["samples"]) + cfg["ladder"] + string.printable + "→⇒↔·—–…“”‘’"
    faces, sizes = [], {}
    for fid in [tid, *cands]:
        f, n = font_faces(fid, FAMILIES[fid], text)
        faces += f
        sizes[fid] = round(n * 3 / 4 / 1024)  # base64 → 바이트 → KB
    data = {
        "page": page_id,
        "title": cfg["title"],
        "samples": cfg["samples"],
        "sizes": cfg["sizes"],
        "ladder": cfg["ladder"],
        "ladderSize": cfg["ladder_size"],
        "axes": cfg["axes"],
        "target": family_data(tid, metrics[tid]),
        "candidates": [family_data(c, metrics[c]) for c in cands],
    }
    html = shared(TEMPLATE.read_text())
    html = html.replace("/*__FONTFACES__*/", "\n".join(faces))
    html = html.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
    html = html.replace("__TITLE__", cfg["title"])
    out = ROOT / "specimens" / f"{page_id}.html"
    out.write_text(html)
    total = sum(sizes.values())
    print(f"→ {out.relative_to(ROOT)} (글꼴 {len(sizes)}종 {total:,} KB)")
    return out


def main():
    metrics = json.loads(METRICS.read_text())
    ids = sys.argv[1:] or [*PAGES, *DRAFTS]
    for i, pid in enumerate(ids, 1):
        print(f"[{i}/{len(ids)}] {pid}")
        if pid == "site":
            build_site()
        elif pid == "pictures":
            pictures()
        elif pid in DRAFTS:
            build_draft(pid)
        else:
            build(pid, metrics)


if __name__ == "__main__":
    main()
