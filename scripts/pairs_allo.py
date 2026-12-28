"""'그 글자가 맞는가'를 눈으로 보는 시트: 만든 글꼴(검정, 둥근 정도 0)과 독립된 기준 글꼴(파랑)을 글자마다 나란히 그린다.

verify_allo.py의 3번(Noto Sans KR과 넓이 견줌)이 못 다루는 코드 포인트(Noto Sans KR에 없는 일본 쪽 한자)를 위한 것이다.
기준 글꼴은 이 맥의 시스템 글꼴(기본 Hiragino Sans)을 화면에 그리기만 한다: 파일을 복사하거나 산출물에 넣지 않는다.

    .venv/bin/python -I scripts/pairs_allo.py                       # Noto Sans KR에 없는 한자 전부 → build/allo/pairs/
    .venv/bin/python -I scripts/pairs_allo.py --chars "戶戸" --size 200 --cols 2

대조(--controls N): 닮았지만 다른 글자 쌍(未/末, 土/士 …)을 N칸 섞는다. 왼쪽은 그 칸의 글자, 오른쪽은 닮은 다른 글자다.
어느 칸인지는 --controls-out 파일에만 적는다(시트 폴더 밖에 둔다: 보는 쪽이 모르게).
"""
import argparse
import json
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_allo as B  # noqa: E402
from browser import CHROME  # noqa: E402
from verify_allo import NOTO_KR  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

# 닮았지만 다른 글자(양성 대조용 시험 자료): 획 하나·점 하나·길이만 다른 쌍
CONFUSABLE = ["未末", "土士", "己已", "已巳", "日曰", "千干", "大太", "大犬", "鳥烏", "人入", "刀力", "王玉", "住往", "徴微",
              "幣弊", "壁璧", "萩荻", "栗粟", "崇祟", "侯候", "戍戌", "杮柿", "冶治", "析折", "宜宣", "官宮", "末抹", "衰哀"]


def cell_h(size):
    """칸 높이: 글자 줄 + 이름표 한 줄."""
    return int(size * 1.3) + 16


def page(cells, font_path, ref_family, ref_weight, cols, size):
    def cell(c):
        left, right, label = c
        return (f'<div class=c><span class=o>{left}</span><span class=h>{right}</span><i>{label}</i></div>')

    return f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:O;src:url('file://{Path(font_path).resolve()}')}}
body{{margin:6px;background:#fff}} .g{{display:grid;grid-template-columns:repeat({cols},1fr);gap:4px}}
.c{{border:1px solid #bbb;text-align:center;height:{cell_h(size)}px;box-sizing:border-box;white-space:nowrap;overflow:hidden;position:relative}}
.c i{{position:absolute;left:0;right:0;bottom:1px;font:11px/14px Menlo,monospace;color:#444}}
.o,.h{{line-height:{cell_h(size) - 16}px}}
.o{{font-family:O;font-weight:400;font-size:{size}px;font-variation-settings:'ROND' 0;color:#000}}
.h{{font-family:'{ref_family}';font-weight:{ref_weight};font-size:{size}px;color:#0a3d91}}
</style><div class=g>{''.join(cell(c) for c in cells)}</div>"""


def shoot(html, png, w, h):
    png = Path(png)
    src = png.with_suffix(".html")
    src.write_text(html, encoding="utf-8")
    prof = tempfile.mkdtemp(prefix="font-chrome-")
    try:
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                        "--force-device-scale-factor=1", f"--user-data-dir={prof}", f"--window-size={w},{h}",
                        "--virtual-time-budget=15000", f"--screenshot={png}", f"file://{src}"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    finally:
        shutil.rmtree(prof, ignore_errors=True)
    ok = png.exists() and png.stat().st_size > 2000
    if ok:
        src.unlink(missing_ok=True)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", default=str(B.OUT))
    ap.add_argument("--ref", default="Hiragino Sans", help="기준 글꼴(시스템 글꼴 이름)")
    ap.add_argument("--ref-weight", type=int, default=300)
    ap.add_argument("--chars", default="", help="이 글자들만. 비우면 Noto Sans KR에 없는 한자 전부")
    ap.add_argument("--out", default=str(B.OUT_DIR / "pairs"))
    ap.add_argument("--size", type=int, default=96)
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--rows", type=int, default=5)
    ap.add_argument("--controls", type=int, default=0, help="닮은 다른 글자 쌍을 이만큼 섞는다")
    ap.add_argument("--controls-out", default="", help="대조 칸 목록을 적을 파일(시트 폴더 밖)")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    cm = TTFont(a.font).getBestCmap()
    if a.chars:
        cps = [ord(c) for c in a.chars]
    else:
        ncm = TTFont(str(NOTO_KR)).getBestCmap()
        ctx = B.prepare()
        cps = sorted(c for it in ctx["items"] if it[4] == "han" for c in it[3] if c not in ncm)
    lab = lambda c: f"U+{c:04X}"
    cells = [(chr(c), chr(c), lab(c)) for c in cps if c in cm]
    controls = []
    if a.controls:
        rnd = random.Random(a.seed)
        pool = [(x, y) for p in CONFUSABLE for x, y in (p, p[::-1]) if ord(x) in cm]
        rnd.shuffle(pool)
        for x, y in pool[: a.controls]:
            at = rnd.randrange(len(cells) + 1)
            cells.insert(at, (x, y, lab(ord(x))))
            controls.append({"label": lab(ord(x)), "left": x, "right": y})
    out = Path(a.out).resolve()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    per = a.cols * a.rows
    index, bad = {}, []
    for k in range(0, len(cells), per):
        part = cells[k: k + per]
        name = f"{k // per + 1:03d}.png"
        rows = -(-len(part) // a.cols)
        w, h = 12 + a.cols * (2 * a.size + 10), 12 + rows * (cell_h(a.size) + 4)
        html = page(part, a.font, a.ref, a.ref_weight, a.cols, a.size)
        if not any(shoot(html, out / name, w, h) for _ in range(3)):  # 기계가 바쁘면 Chrome이 제때 못 끝낸다 → 세 번까지
            bad.append(name)
        index[name] = [{"label": c[2], "char": c[0]} for c in part]
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False) + "\n")
    if a.controls_out:
        sheet_of = {(c["label"], c["char"]): s for s, cs in index.items() for c in cs}
        for c in controls:
            c["sheet"] = sheet_of.get((c["label"], c["left"]))
        Path(a.controls_out).write_text(json.dumps({"dir": str(out), "controls": controls}, ensure_ascii=False) + "\n")
    print(f"{len(cells):,}칸(대조 {len(controls)}칸) · {len(index)}장 → {out}" + (f" · 실패 {bad}" if bad else ""))


if __name__ == "__main__":
    main()
