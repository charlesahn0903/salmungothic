#!/usr/bin/env python3
"""배포 묶음을 만든다 → dist/

    .venv/bin/python -I scripts/package_allo.py               # 시험 묶음(정할 것이 남아 있어도 만들고, 무엇이 남았는지 적는다)
    .venv/bin/python -I scripts/package_allo.py --no-test     # 시험 HTML은 빼고(2분쯤 덜 걸린다)
    .venv/bin/python -I scripts/package_allo.py --release     # 공개용: 정할 것이나 어긋난 것이 하나라도 있으면 만들지 않는다
    .venv/bin/python -I scripts/package_allo.py --check-only  # 만든 묶음을 검사만

dist/<글꼴>/                설치용 묶음을 푼 모습 + 시험 HTML(직접 입력해 보는 페이지. 글꼴을 HTML 안에 넣어 더블클릭으로 열린다. 묶음에는 넣지 않는다)
dist/<글꼴>-<판>.zip        설치용: static/(고정 굵기 아홉과 그 기울임, TTF) · variable/(가변 글꼴)
dist/<글꼴>-otf-<판>.zip    고정 굵기를 OTF로 받으려는 사람용(TTF와 이름이 같아 하나만 설치한다)
dist/<글꼴>-web-<판>.zip    웹용: npm 꾸러미와 같은 파일
                            묶음마다 README.txt · FONTLOG.txt · OFL.txt와, 그 안의 글꼴 파일의 해시(SHA256SUMS)가 함께 든다
dist/SHA256SUMS             묶음 셋의 해시
dist/RELEASE.md             릴리스에 적을 글
dist/repo/                  공개 저장소의 맨 위에 그대로 옮길 파일(PUBLIC과 채운 안내 문서). 글꼴 파일, 작업 메모, 사용자의 말이 든 문서는 담지 않는다

- 글꼴은 build_allo.py(가변) · build_static.py(고정 굵기) · build_web.py(웹용)가 먼저 만들어 둔 것을 담는다. 고정 굵기와 웹용이 지금의 가변 글꼴에서 나온 것이 아니거나, 만들다 말았거나,
  검사를 통과한 뒤에 바뀌었으면 멈춘다(identity.source_off).
- 임시 이름으로 묶어 다시 열어 본 뒤에 제자리에 둔다. 어긋난 것이 있으면 앞서 만든 묶음을 그대로 둔다.
- 공개용(--release)은 이름 · 날짜처럼 정할 것이 남았거나, 저작권 줄이 받아 둔 원본의 문장과 다르거나(identity.texts_off), 가변 글꼴이
  지금 그대로 모든 검사를 통과한 기록이 없거나(identity.unchecked), 만든 뒤나 통과한 뒤에 그 코드가 바뀌었으면(older) 만들지 않는다.
- 묶음은 파이썬으로 만든다: 파일의 차례 · 시각 · 권한을 고정해 같은 글꼴이면 같은 바이트가 나오고, 맥이 끼워 넣는 파일(__MACOSX · .DS_Store)이 들지 않는다.
- dist/는 커밋하지 않는다. 이 스크립트가 만든 것만 지우고 다시 만든다.
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_static  # noqa: E402
import build_web  # noqa: E402
import identity  # noqa: E402
from build_allo import OUT  # noqa: E402
from catalog import FAMILIES, ROOT, path  # noqa: E402

DIST = ROOT / "dist"
NAME = f"{identity.PS_FAMILY}-{identity.version()}"
FOLDER = DIST / identity.PS_FAMILY
ZIPS = {"install": DIST / f"{NAME}.zip", **{k: DIST / f"{identity.PS_FAMILY}-{k}-{identity.version()}.zip" for k in ("otf", "web")}}
SUMS, REPO = DIST / "SHA256SUMS", DIST / "repo"
PUBLIC = (".github/ISSUE_TEMPLATE/*.yml", "scripts/*.py", "scripts/*.json", "scripts/samples/*", "packaging/*", "specimens/template.html", "specimens/draft.html", "specimens/specimen.*",
          "requirements.txt", "requirements.lock.txt")      # 조사 기록과 비교 · 측정 표(docs/, data/)는 만드는 쪽의 작업 자료라 담지 않는다
IGNORE = ".venv/\n__pycache__/\n*.pyc\nsources/\nbuild/\ndist/\nspecimens/*.html\n!specimens/template.html\n!specimens/draft.html\n.DS_Store\n"      # 공개 저장소의 .gitignore
FONTS = (".ttf", ".otf", ".woff2")
INNER = re.compile(r"decisions\.md|release\.md|CLAUDE\.md|families/|(?<![\w./-])work/")      # 담지 않는 문서와 폴더. 담는 파일이 이것을 가리키면 끊긴 안내가 된다


def contents():
    """묶음마다 담을 것 {묶음: {묶음 안의 자리: 파일이나 글}}."""
    out = {"install": {f"variable/{identity.PS_FAMILY}VF.ttf": OUT, **{f"static/{f.name}": f for f in (build_static.file_of(w, "ttf", o) for w, o in build_static.FACES)}},
           "otf": {f.name: f for f in (build_static.file_of(w, "otf", o) for w, o in build_static.FACES)}, "web": {}}
    for kind in build_web.PACKS:
        folder = build_web.OUT_DIR / build_web.slug(kind)
        out["web"].update({f"{folder.name}/{f.relative_to(folder).as_posix()}": f for f in folder.rglob("*") if f.is_file() and not f.name.startswith(".")})
    for kind, items in out.items():
        sums = "".join(f"{identity.sha256(f)}  {name}\n" for name, f in sorted(items.items()) if name.endswith(FONTS))
        items.update({"OFL.txt": identity.ofl_text(), "README.txt": identity.fill("README.txt", only=kind), "FONTLOG.txt": identity.fill("FONTLOG.txt"), SUMS.name: sums})
    return out


PAGES = (("VAR", "가변", "fixed", "index.css"), ("ROND", "가변 + 둥근 정도", "rond", "index.css"), ("STATIC", "굵기 하나(400)", "static", "400.css"))      # 받는 양을 재는 것: (안내 문서의 자리, 비교 표의 이름, 꾸러미, CSS)


PREAMBLE = (ROOT / "scripts/samples/constitution.txt").read_text(encoding="utf-8").strip()


def files():
    """안내 문서에 적는 파일의 크기 {자리: 값}. 만든 파일에서 잰다. only는 그 크기일 때만 넣는 줄을 고르는 것이다(identity.fill)."""
    def span(files):
        s = [f.stat().st_size / 1e6 for f in files]
        return "-".join(dict.fromkeys(f"{v:.1f}" for v in (min(s), max(s)))) + "MB"

    whole, big = {k: build_web.wholes(k) for k in ("fixed", "rond", "static")}, max(map(build_web.unpacked, build_web.wholes("rond")))
    return {"only": "big" if big > build_web.UNPACK_MAX else "", "UNPACKED": f"{big / 1e6:.0f}MB",
            "SIZE_VAR": span([OUT]), "WHOLE_VAR": span(whole["fixed"]), "WHOLE_ROND": span(whole["rond"]), "WHOLE_STATIC": span(whole["static"]),
            **{f"SIZE_{x.upper()}": span([build_static.file_of(w, x, o) for w, o in build_static.FACES]) for x in ("ttf", "otf")}}


def samples():
    """페이지 하나가 받는 양을 잴 글 둘 {이름: 글}: 대한민국헌법 전문, 한국어 README. 안내 문서(README)와 비교 표(compare_originals)가 같은 글을 재고 같은 글자 수를 적는다."""
    return {"헌법 전문": PREAMBLE, "안내 문서": identity.fill("README.md", **sizes())}


@functools.lru_cache(maxsize=None)
def sizes():
    """안내 문서에 적는 크기 {자리: 값}: 파일의 크기와, 그 글을 보일 때 받는 양.
    README는 자기를 보일 때 받는 양을 자기 안에 적는다. 적은 값으로 다시 재어 값이 그대로일 때까지 되풀이한다."""
    say = lambda v: f"{v / 1e6:.1f}MB" if v >= 1e6 else f"{v / 1e3:.0f}KB"
    cost = lambda t, text: {f"COST_{key}{t}": say(build_web.page(kind, [css], text)[1]) for key, _, kind, css in PAGES}
    out, long = {**files(), "SHORT": f"{len(PREAMBLE):,}", **cost("", PREAMBLE)}, PREAMBLE
    for _ in range(5):
        was = long
        out.update(LONG=f"{len(long):,}", **cost("_LONG", long))
        long = identity.fill("README.md", **out)
        if long == was:
            return out
    raise SystemExit("README에 적는 크기가 정해지지 않는다: 적은 값에 따라 받는 양이 달라진다")


def compared():
    """비교 표(docs/comparison.md)가 지금의 안내 문서와 글자 묶음으로 잰 것인가. 안내 글만 고친 뒤에는 글꼴이 그대로여도 표의 숫자가 낡는다. 반환: 어긋난 것."""
    doc = ROOT / "docs/comparison.md"
    said = doc.read_text(encoding="utf-8") if doc.exists() else ""
    want = [f"| {what}({len(text):,}자, {len({c for c in text if c > ' '}):,}가지) | {name} | {size / 1e3:,.0f}KB · {n}개 |"
            for what, text in samples().items() for _, name, kind, css in PAGES for n, size in [build_web.page(kind, [css], text)]]
    return [] if all(w in said for w in want) else ["docs/comparison.md의 '한 페이지를 보일 때 받는 양'이 없거나 지금의 안내 문서로 잰 것이 아니다: scripts/compare_originals.py를 --slices와 함께 돌린다"]


def measured():
    """잰 값의 표(docs/metrics.md)가 지금의 원본 라틴과 지금의 글꼴에서 나온 것인가. 반환: 어긋난 것."""
    import report_metrics

    seen = json.loads((ROOT / "data/metrics.json").read_text(encoding="utf-8"))
    out = [f"data/metrics.json: {k}의 값이 지금의 파일에서 잰 것이 아니다: scripts/measure.py {k}, scripts/report_metrics.py를 돌린다" for k in ("allo", "allo-draft")
           if seen.get(k, {}).get("sha256") != identity.sha256(path(FAMILIES[k]["variable"]))]
    return out or ([] if report_metrics.OUT.exists() and report_metrics.OUT.read_text(encoding="utf-8") == report_metrics.text() else ["docs/metrics.md가 data/metrics.json과 다르다: scripts/report_metrics.py를 돌린다"])


def behind():
    """묶지 않아도 알 수 있는 어긋남: 앞 글꼴에서 잰 값, 앞 원본의 판을 적은 문서, 앞 안내 문서로 잰 비교 표. 몇 분 걸려 묶은 뒤가 아니라 묶기 전에 본다."""
    if not (ROOT / "docs/licenses.md").exists():      # 공개 저장소를 받아 만드는 사람에게는 이 자료가 없다
        return []
    rows = (ROOT / "docs/licenses.md").read_text(encoding="utf-8").split("\n")
    return measured() + compared() + [f"docs/licenses.md의 표에 {o.name} {o.version}가 없다: 지금 쓰는 원본의 판으로 고친다" for o in identity.ORIGINS if o.version and not any(r.startswith(f"| {o.name} | {o.version}") for r in rows)]


def repo(release=False):
    """공개 저장소에 담을 파일을 dist/repo/에 모은다. 반환: 어긋난 것(없는 파일, 담지 않는 문서를 가리키는 곳, 끊긴 링크, 공개할 때는 개인 정보도).
    개인 정보는 평소에는 알리기만 한다: 공개된 스크립트로 만들어 보는 사람의 계정 이름이 user나 min이면 어느 줄에나 있다."""
    from build_specimens import pictures

    size, git = sizes(), lambda key: subprocess.run(["git", "config", key], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    items = {f.relative_to(ROOT).as_posix(): f.read_bytes() for pat in PUBLIC for f in sorted(ROOT.glob(pat)) if f.is_file() and not f.name.startswith(".")}
    items.update({name: text.encode("utf-8") for name, text in {**{n: identity.fill(n, **size) for n in ("README.md", "README.en.md", "CHANGELOG.md", "CONTRIBUTING.md", "FONTLOG.txt")},
                                                                "AUTHORS.txt": identity.fill("AUTHORS.txt"), "OFL.txt": identity.ofl_text(), ".gitignore": IGNORE}.items()})
    items.update({f"images/{f.name}": f.read_bytes() for f in pictures()})
    mine, bad = [w for w in {str(Path.home()), Path.home().name, os.environ.get("USER", ""), git("user.name"), git("user.email")} if len(w) > 2], [f"dist/repo에 담을 파일이 없다: {p}" for p in PUBLIC if not any(ROOT.glob(p))]
    said, own = [w for w in (identity.URL, identity.SITE, identity.MAKER) if w], []      # 공개하기로 정한 주소와 이름 · 이 컴퓨터의 이름이나 경로가 든 줄
    for name, data in items.items():
        if name.endswith(".png"):
            continue
        for i, row in enumerate(data.decode("utf-8").split("\n"), 1):
            low = row
            for w in said:
                low = low.replace(w, "")
            own += [f"dist/repo/{name}:{i}: 개인 정보가 있다"] if str(Path.home()) in row or any(w.lower() in low.lower() for w in mine) else []      # 만든 쪽의 이름이 집 폴더와 같아도 경로는 걸러야 한다
            bad += [f"dist/repo/{name}:{i}: 긴 줄표가 있다"] if re.search("[\u2014\u2013]", row) and name.endswith((".md", ".txt", ".yml")) else []
            bad += [f"dist/repo/{name}:{i}: 담지 않는 문서나 폴더를 가리킨다"] if INNER.search(row) and not name.endswith("package_allo.py") else []
            bad += [f"dist/repo/{name}:{i}: 그림의 주소가 전체 주소가 아니다(GitHub 앱처럼 상대 주소를 풀지 않는 곳에서는 그림이 나오지 않는다)"] if re.search(r"(?:src|srcset)=\"(?!https?:|\{\{)", row) and name.endswith(".md") else []
            bad += [f"dist/repo/{name}:{i}: 저장소에 없는 파일 {t}" for t in re.findall(re.escape(identity.URL + "/raw/main/") + r"([^)#\s\"]+)", row) if t not in items]
            bad += [f"dist/repo/{name}:{i}: 끊긴 링크 {t}" for t in re.findall(r"(?:\]\(|src=\"|srcset=\")(?!https?:|#|\()([^)#\s\"]+)", row) if name.endswith(".md") and os.path.normpath(os.path.join("" if name.startswith("packaging/") else os.path.dirname(name), t)) not in items and "{{" not in t]      # 틀은 저장소의 맨 위에서 읽힌다(npm 누리집도 README의 링크를 저장소의 맨 위에서 찾는다)
    if REPO.exists():
        shutil.rmtree(REPO)
    for name, data in items.items():
        (REPO / name).parent.mkdir(parents=True, exist_ok=True)
        (REPO / name).write_bytes(data)
    (DIST / "RELEASE.md").write_text(identity.fill("RELEASE.md", **{f"ZIP_{k.upper()}": f"{f.stat().st_size / 1e6:.0f}MB" for k, f in ZIPS.items()}), encoding="utf-8")
    print(f"dist/repo  파일 {len(items):,}개, {sum(map(len, items.values())) / 1e6:.1f}MB, 이 컴퓨터의 이름이나 경로가 든 줄 {len(own)}개" + "".join(f"\n  {t}" for t in own[:5]))
    return bad + (own if release else [])


def missing():
    """담기 전에 어긋난 것: 없는 파일, 지금의 가변 글꼴에서 나오지 않은 고정 굵기 · 웹용 파일."""
    if not OUT.exists():
        return [f"{OUT.relative_to(ROOT)}가 없다: 먼저 scripts/build_allo.py를 돌린다"]
    why = {("고정 굵기", "build_static.py"): identity.source_off(build_static.OUT_DIR, OUT)}
    if not why["고정 굵기", "build_static.py"]:
        why.update({(f"웹용({k})", f"build_web.py --only {k}"): build_web.off(k) for k in build_web.PACKS})
    return [f"{what} 파일: {t}: scripts/{script}를 돌린다" for (what, script), t in why.items() if t]


def pack(file, top, items):
    """zip 하나를 쓴다. 같은 내용이면 늘 같은 바이트가 나온다."""
    stamp = time.gmtime(identity.EPOCH)[:6]
    with zipfile.ZipFile(file, "w") as z:
        for name in sorted(items):
            v = items[name]
            info = zipfile.ZipInfo(f"{top}/{name}", stamp)
            info.create_system, info.external_attr = 3, 0o100644 << 16
            info.compress_type = zipfile.ZIP_STORED if name.endswith(".woff2") else zipfile.ZIP_DEFLATED      # WOFF2는 이미 압축된 파일이다
            z.writestr(info, v.encode("utf-8") if isinstance(v, str) else v.read_bytes(), compresslevel=9)


def check(todo, at):
    """만든 묶음(at: {묶음: 파일})을 다시 열어 본다: 들어 있어야 할 것이 지금 만든 그대로 들어 있는가, 글꼴마다 이름표 · 라이선스 표기가 맞는가, 바탕 글꼴의 이름이 다 적혀 있는가. 반환: (어긋난 것, 적을 해시)."""
    from fontTools.ttLib import TTFont

    bad, sums = [], {}
    for kind, items in todo.items():
        file = ZIPS[kind]
        if not at[kind].exists():
            bad.append(f"{file.name}이 없다")
            continue
        with zipfile.ZipFile(at[kind]) as z:
            if z.testzip():
                bad.append(f"{file.name}: 깨진 파일 {z.testzip()}")
            names = z.namelist()
            tops = {n.split("/", 1)[0] for n in names}
            inside = {n.split("/", 1)[1] for n in names}
            if tops != {file.stem}:
                bad.append(f"{file.name}: 맨 위 폴더가 {sorted(tops)}이다")
            if inside != set(items):
                bad.append(f"{file.name}: 빠진 것 {sorted(set(items) - inside)[:4]}, 더 든 것 {sorted(inside - set(items))[:4]}")
            fonts = {}
            for n in sorted(names):
                data, want = z.read(n), items.get(n.split("/", 1)[1])
                if want is not None and data != (want.encode("utf-8") if isinstance(want, str) else want.read_bytes()):
                    bad.append(f"{n}: 지금 만든 것과 다르다")
                if n.endswith(FONTS):
                    fonts[n.split("/", 1)[1]] = hashlib.sha256(data).hexdigest()
                if n.endswith((".ttf", ".otf")):
                    font = TTFont(io.BytesIO(data), lazy=True)
                    bad += [f"{n}: {p}" for p in identity.problems(font)] + [f"{n}: 표가 가리키는 이름이 없다 {sorted(i)[:4]}" for i in [identity.nameless(font)] if i]
                    want = font["name"].getDebugName(6) + n[-4:] if "fvar" not in font else f"{identity.PS_FAMILY}VF.ttf"
                    if n.rsplit("/", 1)[1] != want:
                        bad.append(f"{n}: 파일 이름이 글꼴의 이름({want})과 다르다")
                elif n.endswith("OFL.txt") and data.decode("utf-8") != identity.ofl_text():
                    bad.append(f"{n}: 라이선스 파일이 다르다")
                elif n.endswith((".txt", ".md", ".css", ".json")) and "{{" in data.decode("utf-8"):
                    bad.append(f"{n}: 채우지 않은 자리가 있다")
                elif n.endswith("/README.txt") and "SIL Open Font License" not in data.decode("utf-8"):
                    bad.append(f"{n}: 라이선스의 이름이 없다")
                elif n.endswith("FONTLOG.txt"):      # README.txt가 바탕 글꼴을 이 파일로 안내한다
                    bad += [f"{n}: 바탕 글꼴 {o.name}이 적혀 있지 않다" for o in identity.ORIGINS if (o.name_en or o.name) not in data.decode("utf-8")]
            if f"{file.stem}/{SUMS.name}" in names and z.read(f"{file.stem}/{SUMS.name}").decode("utf-8") != "".join(f"{h}  {n}\n" for n, h in sorted(fonts.items())):
                bad.append(f"{file.name}: 그 안의 {SUMS.name}가 든 글꼴과 다르다")
        sums[file.name] = identity.sha256(at[kind])
        print(f"{file.relative_to(ROOT)}  {at[kind].stat().st_size / 1e6:.1f}MB, 파일 {len(names):,}개", flush=True)
    return bad, "".join(f"{h}  {n}\n" for n, h in sorted(sums.items()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--release", action="store_true")
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--no-test", action="store_true")
    a = ap.parse_args()
    left, lack = identity.open_items() + identity.texts_off(), missing() or ([] if a.check_only else behind())
    left += [] if lack else identity.unchecked(OUT) + build_static.older() + build_web.older()
    left += [] if build_web.DEFS.exists() else [f"웹 글자 묶음의 정의({build_web.DEFS.relative_to(ROOT)})가 없다: scripts/fetch_sources.py로 받는다"]
    if lack or a.release and left:
        raise SystemExit("묶을 수 없다:\n" + "\n".join(f"  - {s}" for s in lack + (left if a.release else [])))
    todo = contents()
    at = ZIPS if a.check_only else {k: f.with_suffix(".part") for k, f in ZIPS.items()}
    if not a.check_only:
        DIST.mkdir(exist_ok=True)
        for kind, items in todo.items():
            pack(at[kind], ZIPS[kind].stem, items)
    bad, sums = check(todo, at)
    if a.check_only:
        bad += [] if SUMS.exists() and SUMS.read_text(encoding="utf-8") == sums else ["SHA256SUMS가 묶음과 다르다"]
    elif bad:
        for f in at.values():
            f.unlink()
    else:
        for kind, f in at.items():
            f.replace(ZIPS[kind])
        SUMS.write_text(sums, encoding="utf-8")
        if FOLDER.exists():
            shutil.rmtree(FOLDER)
        for name, v in todo["install"].items():
            f = FOLDER / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(v, encoding="utf-8") if isinstance(v, str) else shutil.copy2(v, f)
        if not a.no_test and not a.release:
            from build_specimens import build_draft

            build_draft("allo-draft", out=FOLDER / f"{identity.PS_FAMILY}-test.html")
    if not a.check_only and not bad:
        bad = repo(a.release)
    print("묶음 검사: " + ("이상 없음" if not bad else " / ".join(bad[:12])))
    if left:
        print("공개하기 전에 정할 것: " + " / ".join(left))
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
