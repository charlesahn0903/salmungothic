#!/usr/bin/env python3
"""원본·후보 글꼴을 scripts/sources.json 목록대로 sources/<id>/에 내려받는다.

    .venv/bin/python -I scripts/fetch_sources.py              # 글꼴을 만드는 데 드는 것(목록의 "build")만. 이미 있으면 다시 받지 않고 기록과 견준다
    .venv/bin/python -I scripts/fetch_sources.py --all        # 비교 · 시험에 쓴 후보 글꼴까지
    .venv/bin/python -I scripts/fetch_sources.py --only allo  # 하나만
    .venv/bin/python -I scripts/fetch_sources.py --force      # 다시 받는다
    .venv/bin/python -I scripts/fetch_sources.py --update-lock --only allo   # 판을 올린 뒤: 새 파일의 sha256을 기록에 적는다
    .venv/bin/python -I scripts/fetch_sources.py --check-latest  # GitHub 최신 릴리스와 고정 판 대조(받지 않는다)

- 받은 파일의 sha256이 scripts/sources.lock.json의 기록과 다르거나 기록에 없으면 쓰지 않고 실패로 끝낸다(종료코드 1). 기록은 --update-lock을 준 때만 바뀐다:
  같은 주소의 파일이 바뀐 것을 모르고 글꼴을 만들면 같은 스크립트로 다른 글꼴이 나온다. 목록의 주소를 바꾸고 기록을 바꾸지 않은 것도 실패다: 파일 이름이 같으면 앞 판의 파일을 새 판으로 알게 된다.
- 압축은 sources/<id>/<zip 이름>/ 아래에 푼다. 경로가 폴더 밖으로 나가는 항목은 건너뛴다. 풀어 둔 파일도 압축 속의 것과 같은지(크기 · CRC-32) 본다.
- 받은 파일은 자료로만 다룬다. 그 안의 스크립트는 실행하지 않는다.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "scripts" / "sources.json"
LOCK = ROOT / "scripts" / "sources.lock.json"
DEST = ROOT / "sources"
UA = "font-source-fetcher/1.0"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, out: Path, want: str | None) -> str:
    """받아서 기록(want)과 견준 뒤에만 제자리에 둔다. want가 없으면 그대로 받는다. 반환: sha256."""
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(out.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r, tmp.open("wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    digest = sha256(tmp)
    if want and digest != want:
        tmp.unlink()
        raise ValueError(f"sha256이 기록과 다르다(받은 것 {digest[:16]}…, 기록 {want[:16]}…)")
    tmp.replace(out)
    return digest


def crc32(path: Path) -> int:
    v = 0
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            v = zlib.crc32(chunk, v)
    return v


def altered(zpath: Path, outdir: Path) -> list[str]:
    """풀어 둔 파일 가운데 압축 속의 것과 다르거나 없는 것."""
    out = []
    with zipfile.ZipFile(zpath) as z:
        for info in z.infolist():
            name = member_name(info)
            if info.is_dir() or name.startswith("__MACOSX/") or name.endswith(".DS_Store"):
                continue
            f = outdir / name
            if outdir.resolve() in f.resolve().parents and (not f.exists() or f.stat().st_size != info.file_size or crc32(f) != info.CRC):
                out.append(name)
    return out


def member_name(info: zipfile.ZipInfo) -> str:
    """UTF-8 표시(bit 11)가 없는 항목은 zipfile이 cp437로 읽는다. 네이버 배포 압축은 cp949라 되돌려 읽는다."""
    if info.flag_bits & 0x800:
        return info.filename
    raw = info.filename.encode("cp437")
    for enc in ("utf-8", "cp949"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return info.filename


def safe_unzip(zpath: Path, outdir: Path, depth: int = 0) -> int:
    """압축을 풀고, 안에 든 압축(마루부리처럼 TTF·OTF를 따로 묶은 것)은 한 단계 더 푼다."""
    outdir.mkdir(parents=True, exist_ok=True)
    base = outdir.resolve()
    n = 0
    nested = []
    with zipfile.ZipFile(zpath) as z:
        for info in z.infolist():
            name = member_name(info)
            if name.startswith("__MACOSX/") or name.endswith(".DS_Store"):
                continue
            target = (outdir / name).resolve()
            if base not in target.parents and target != base:
                print(f"  ! 폴더 밖 경로라 건너뜀: {name}")
                continue
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, target.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            n += 1
            if target.suffix.lower() == ".zip" and depth == 0:
                nested.append(target)
    for inner in nested:
        n += safe_unzip(inner, inner.with_suffix(""), depth + 1)
    return n


def filename_of(url: str) -> str:
    return urllib.parse.unquote(url.rstrip("/").split("/")[-1])


def check_latest(sources: list[dict]) -> None:
    for s in sources:
        repo = s.get("github")
        if not repo:
            print(f"{s['id']:16} 고정 {s['version']:20} (GitHub 릴리스 없음: 배포처에서 직접 확인)")
            continue
        try:
            out = subprocess.run(
                ["gh", "api", f"repos/{repo}/releases/latest", "--jq", ".tag_name"],
                capture_output=True, text=True, check=True,
            ).stdout.strip()
        except Exception as e:  # gh가 없거나 릴리스가 없는 저장소
            out = f"확인 실패({e.__class__.__name__})"
        mark = "" if out.lstrip("v") == s["version"].lstrip("v") else "  ← 다름"
        print(f"{s['id']:16} 고정 {s['version']:20} 최신 {out}{mark}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="받을 id")
    ap.add_argument("--all", action="store_true", help="비교 · 시험에 쓴 후보 글꼴까지")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--update-lock", action="store_true", help="받은 파일의 sha256을 기록에 적는다(판을 올릴 때만)")
    ap.add_argument("--check-latest", action="store_true")
    args = ap.parse_args()

    sources = json.loads(MANIFEST.read_text())["sources"]
    if args.only:
        unknown = set(args.only) - {s["id"] for s in sources}
        if unknown:
            ap.error(f"목록에 없는 id: {', '.join(sorted(unknown))}")
        sources = [s for s in sources if s["id"] in args.only]
    elif not args.all:
        sources = [s for s in sources if s.get("build")]
    if args.check_latest:
        check_latest(sources)
        return 0

    lock = json.loads(LOCK.read_text()) if LOCK.exists() else {}
    failed = []
    for i, s in enumerate(sources, 1):
        sdir = DEST / s["id"]
        print(f"[{i}/{len(sources)}] {s['id']} ({s['name']} {s['version']})")
        for f in s["files"]:
            url = f["url"]
            out = sdir / filename_of(url)
            key = f"{s['id']}/{out.name}"
            was = lock.get(key, {})
            want = None if args.update_lock else was.get("sha256")
            if not want and not args.update_lock:
                print(f"  ✗ 기록에 없는 파일: {key}: 판을 올린 것이면 --update-lock으로 적는다")
                failed.append(key)
                continue
            moved = was.get("url") not in (None, url)
            if moved and not args.update_lock:
                print(f"  ✗ 목록의 주소가 기록과 다르다: {key}: 판을 올린 것이면 --update-lock으로 적는다")
                failed.append(key)
                continue
            fresh = args.force or moved or not out.exists()
            try:
                digest = download(url, out, want) if fresh else sha256(out)
            except Exception as e:
                print(f"  ✗ 실패 {url}: {e}")
                failed.append(key)
                continue
            if want and digest != want:
                print(f"  ✗ sha256이 기록과 다르다: {key}: 지우고 다시 받거나, 판을 올린 것이면 --update-lock으로 적는다")
                failed.append(key)
                continue
            print(f"  {'↓' if fresh else '='} {out.name} ({out.stat().st_size:,} B): sha256 {'적음' if args.update_lock else '기록과 같음'}")
            if args.update_lock:
                lock[key] = {"url": url, "sha256": digest, "bytes": out.stat().st_size}
            if f.get("unzip"):
                xdir = sdir / out.stem
                if xdir.exists() and fresh:
                    shutil.rmtree(xdir)
                if not xdir.exists():
                    n = safe_unzip(out, xdir)
                    print(f"  ⇢ 압축 해제 {n}개 → {xdir.relative_to(ROOT)}")
                off = altered(out, xdir)
                if off:
                    print(f"  ✗ 풀어 둔 파일이 압축 속의 것과 다르다 {len(off)}개: {', '.join(off[:4])}: {xdir.relative_to(ROOT)}를 지우고 다시 돌린다")
                    failed.append(key)
    if args.update_lock:
        listed = {f"{s['id']}/{filename_of(f['url'])}" for s in json.loads(MANIFEST.read_text())["sources"] for f in s["files"]}
        lock = {k: v for k, v in lock.items() if k in listed}        # 목록에서 빠진 파일(앞 판)의 기록은 남기지 않는다
        LOCK.write_text(json.dumps(dict(sorted(lock.items())), ensure_ascii=False, indent=2) + "\n")
    if failed:
        print(f"실패 {len(failed)}건")
        return 1
    print("완료")
    return 0


if __name__ == "__main__":
    sys.exit(main())
