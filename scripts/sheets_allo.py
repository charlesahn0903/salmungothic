#!/usr/bin/env python3
"""만든 시험판 글꼴을 글자 전체에 대해 눈으로 볼 그림(여러 장)으로 만든다. 글꼴 파일을 Chrome이 글자로 그대로 그린다.

    .venv/bin/python -I scripts/sheets_allo.py --loc 900:100                   # 한자 전체 → build/allo/sheets/han-900-100/
    .venv/bin/python -I scripts/sheets_allo.py --kind hangul --loc 400:100
    .venv/bin/python -I scripts/sheets_allo.py --chars "國語辭典" --loc 900:100 --cell 500 --cols 2 --rows 2 --out DIR
    --marks build/allo/verify/han.json   규칙 검사(verify_allo.py)가 그 위치에서 잡은 곳에 동그라미를 친다
    --rings <json>                       눈 검수자가 짚은 자리에 점선 동그라미와 번호를 단다(확대해서 확인할 때)
    --opsz 32                            이 시각 크기로 그린다(없으면 기본값 14). --marks에는 같은 시각 크기에서 본 결과를 준다
    --plain                              겹쳐 그리지 않고 둥글린 모양만 검게
    --controls 0.08 --controls-out FILE  칸의 8%에 일부러 결함을 심는다(눈 검수가 결함을 잡아내는지 재는 대조).
                                         어느 칸에 무엇을 심었는지는 FILE에만 적는다(그림 폴더에는 남기지 않는다).
    --control-font OLD.ttf               대조 칸 일부를 다른 글꼴(결함이 알려진 예전 판)로 그린다

칸마다 같은 글자를 둥근 정도 0(붉은색)과 지정한 둥근 정도(푸른색)로 겹쳐 그린다(곱하기 섞기). 겹친 곳은 어둡게,
둥글리며 깎인 곳은 붉게, 더해진 곳은 푸르게 보인다. 칸 아래에 코드 포인트를 적는다.
장마다 PNG 하나, 어느 칸이 어느 글자인지는 index.json에 적는다.

심는 결함(대조): sharp = 볼록 모서리 하나를 둥글리지 않은 채로, notch = 곧은 변에 쐐기꼴 홈(둥글리며 깎인 곳처럼 붉게), bump = 곧은 변에 반원꼴 혹,
old = 칸 전체를 --control-font로. 크기는 그 굵기의 'ㅣ' 두께에 비례한다(홈 깊이 0.2배, 혹 반지름 0.14배).
"""
from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import subprocess
import sys
import tempfile
import time
from html import escape
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_allo as B  # noqa: E402
import shapecheck as S  # noqa: E402
from browser import CHROME  # noqa: E402

UPM = 2048
MID_Y = 775          # 칸 세로 가운데에 둘 글자 높이(한글·한자의 세로 가운데 어림)
LABEL_H = 16
HEAD_H = 18
C_SHARP, C_ROUND = "#ff4a3d", "#1f5cff"   # 둥근 정도 0 · 지정한 둥근 정도
C_BODY = "#1f1b3d"                        # 둘을 곱한 색(겹친 곳)
CONTROL_KINDS = ("sharp", "notch", "bump", "old")


def _poly(paths, x0, yb, k):
    """합친 테두리(격자 좌표) → SVG path. 글자 원점 (x0, yb), 1단위 = k px."""
    d = []
    for p in paths:
        d.append("M" + "L".join(f"{x0 + x / S.SC * k:.2f},{yb - y / S.SC * k:.2f}" for x, y in p) + "Z")
    return "".join(d)


def sheet_svg(cells, fonts, w, r, cell, cols, rows, title, marks, plain, rings=None, opsz=14):
    fs = cell * 0.9
    k = fs / UPM
    W, H = cols * cell, HEAD_H + rows * (cell + LABEL_H)
    css = "".join(f'@font-face{{font-family:"{fam}";src:url("{url}")}}' for fam, url in fonts.items())
    css += (f'.g{{font-size:{fs}px}}'
            f'.s{{fill:{C_SHARP};font-variation-settings:"opsz" {opsz:g},"wght" {w},"ROND" 0}}'      # 시각 크기를 적지 않으면 브라우저가 칸의 글자 크기(px)를 쓴다: 라틴 크기의 글자가 늘 시각 크기 32로 그려진다
            f'.r{{fill:{"#111" if plain else C_ROUND};font-variation-settings:"opsz" {opsz:g},"wght" {w},"ROND" {r};{"" if plain else "mix-blend-mode:multiply"}}}'
            '.lb{font:11px Menlo,monospace;fill:#555}.hd{font:12px Menlo,monospace;fill:#888}'
            '.bx{fill:none;stroke:#ddd}.mk{fill:none;stroke:#0a0;stroke-width:1.5}'
            '.rg{fill:none;stroke:#d0d;stroke-width:2;stroke-dasharray:5 3}.rt{font:bold 13px Menlo,monospace;fill:#d0d}')
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><style>{css}</style><rect width="100%" height="100%" fill="#fff"/>',
           f'<text class="hd" x="4" y="13">{escape(title)}</text>']
    body = "#111" if plain else C_BODY
    for n, c in enumerate(cells):
        ox, oy = (n % cols) * cell, HEAD_H + (n // cols) * (cell + LABEL_H)
        x0 = (cell - c["adv"] * k) / 2
        yb = cell / 2 + MID_Y * k
        ch = escape(c["char"])
        fam = c.get("font", "V")
        out.append(f'<g transform="translate({ox},{oy})"><rect class="bx" width="{cell}" height="{cell + LABEL_H}"/>')
        if not plain:
            out.append(f'<text class="g s" font-family="{fam}" x="{x0:.2f}" y="{yb:.2f}">{ch}</text>')
        out.append(f'<text class="g r" font-family="{fam}" x="{x0:.2f}" y="{yb:.2f}">{ch}</text>')
        ov = c.get("overlay")
        if ov:
            fill = {"sharp": body, "notch": "#fff" if plain else C_SHARP, "bump": "#111" if plain else C_ROUND}[ov["kind"]]
            out.append(f'<path d="{_poly(ov["paths"], x0, yb, k)}" fill="{fill}"/>')
        for gx, gy in marks.get(c["name"], ()):
            out.append(f'<circle class="mk" cx="{x0 + gx * k:.1f}" cy="{yb - gy * k:.1f}" r="{max(5, cell * 0.035):.1f}"/>')
        for n_ring, (fx, fy) in enumerate((rings or {}).get(c["label"], ()), 1):
            rad = max(9, cell * 0.07)
            out.append(f'<circle class="rg" cx="{fx * cell:.1f}" cy="{fy * cell:.1f}" r="{rad:.1f}"/>'
                       f'<text class="rt" x="{fx * cell + rad * 0.75:.1f}" y="{fy * cell - rad * 0.75:.1f}">{n_ring}</text>')
        out.append(f'<text class="lb" x="4" y="{cell + 12}">{c["label"]}</text></g>')
    out.append("</svg>")
    return "".join(out), W, H


def shoot(job):
    svg, W, H, png = job
    png = Path(png)
    svgp = png.with_suffix(".svg")
    svgp.write_text(svg, encoding="utf-8")
    prof = tempfile.mkdtemp(prefix="font-chrome-")
    try:
        # SVG를 <img>로 넣으면 바깥 글꼴을 못 읽는다 → SVG 파일을 바로 연다. 프로필은 장마다 따로(쓰는 중인 Chrome과 섞이지 않게)
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                        "--force-device-scale-factor=1", f"--user-data-dir={prof}", f"--window-size={W},{H}",
                        "--virtual-time-budget=15000", f"--screenshot={png}", f"file://{svgp}"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    finally:
        shutil.rmtree(prof, ignore_errors=True)
    ok = png.exists() and png.stat().st_size > 2000
    if ok:
        svgp.unlink(missing_ok=True)
    return png.name, ok


def load_marks(path, loc, opsz, home):
    """verify_allo.py 결과에서 그 위치의 뾰족한·덜 둥근 모서리·홈·평평한 획 끝 자리 {글리프 이름: [(x, y)…]}. 결과를 낸 시각 크기가 그릴 것(opsz, 기본값 home)과 다르면 멈춘다: 자리가 어긋난 표시를 그리게 된다."""
    if not path:
        return {}
    data = json.loads(Path(path).read_text())
    seen = data["meta"].get("opsz") or home
    if seen != opsz:
        raise SystemExit(f"검증 결과는 시각 크기 {seen:g}의 것인데 그릴 것은 {opsz:g}이다: {path}")
    out = {}
    for g in data["glyphs"]:
        e = g["round"].get(loc)
        if e:
            pts = [(p[0], p[1]) for key in ("sharp_at", "under_at", "notch_at", "reach_at", "bulge_at") for p in e.get(key, [])]
            pts += [(p[0], p[1]) for p in e.get("flat_at", []) if p[4] >= 1]     # 평평한 획 끝은 옆 변이 끝 변보다 긴 것만
            if pts:
                out[g["name"]] = pts
    return out


# ── 대조(일부러 심는 결함) ──
def _disc(cx, cy, rad, n=48):
    return [(round((cx + rad * math.cos(2 * math.pi * i / n)) * S.SC), round((cy + rad * math.sin(2 * math.pi * i / n)) * S.SC)) for i in range(n)]


def _clip(a, b, op):
    pc = S.pyclipper.Pyclipper()
    pc.AddPaths(a, S.pyclipper.PT_SUBJECT, True)
    pc.AddPaths(b, S.pyclipper.PT_CLIP, True)
    return pc.Execute(op, S.pyclipper.PFT_NONZERO, S.pyclipper.PFT_NONZERO)


def _straight(UR, need, rnd):
    """둥글린 테두리에서 길이 need 넘는 곧은 변의 가운데 (점, 접선, 안쪽 법선)을 하나 고른다. 없으면 None."""
    cands = []
    for path in UR:
        wk = S._Walk(path)
        if wk.n < 3:
            continue
        for i in range(wk.n):
            if wk.seg[i] >= need:
                (ax, ay), (bx, by) = wk.q[i], wk.q[(i + 1) % wk.n]
                ux, uy = (bx - ax) / wk.seg[i], (by - ay) / wk.seg[i]
                cands.append((((ax + bx) / 2, (ay + by) / 2), (ux, uy), (-uy, ux)))   # 잉크가 진행 방향 왼쪽 → 왼쪽 법선이 안쪽
    return rnd.choice(cands) if cands else None


def make_control(kind, font, name, gs0, gsr, stem, rnd):
    """대조 결함 하나의 덧그림 {"kind", "paths", "at": (x, y)}. 만들 수 없으면 None."""
    U0 = S._union(B._contours(font, name, gs0))
    UR = S._union(B._contours(font, name, gsr))
    if not U0 or not UR:
        return None
    if kind == "sharp":
        rho = 0.45 * stem
        good = []
        for c in S.sharp_corners(U0, min_deg=60.0):
            tip = _clip(U0, [_disc(c["x"], c["y"], rho)], S.pyclipper.CT_INTERSECTION)
            lost = S._area(S._diff(tip, UR))
            if lost >= 0.012 * stem * stem:      # 눈에 띄게 둥글려진 모서리만(되돌리면 차이가 보이는 곳)
                good.append((c, tip))
        if not good:
            return None
        c, tip = rnd.choice(good)
        return {"kind": "sharp", "paths": tip, "at": (c["x"], c["y"])}
    pick = _straight(UR, 0.8 * stem, rnd)
    if not pick:
        return None
    (px, py), (ux, uy), (nx, ny) = pick
    if kind == "notch":
        b, depth = 0.25 * stem, 0.2 * stem
        tri = [(px - ux * b / 2 - nx * 1.5, py - uy * b / 2 - ny * 1.5), (px + ux * b / 2 - nx * 1.5, py + uy * b / 2 - ny * 1.5),
               (px + nx * depth, py + ny * depth)]
        return {"kind": "notch", "paths": [[(round(x * S.SC), round(y * S.SC)) for x, y in tri]], "at": (round(px, 1), round(py, 1))}
    if kind == "bump":
        blob = S._diff([_disc(px, py, 0.14 * stem)], UR)
        return {"kind": "bump", "paths": blob, "at": (round(px, 1), round(py, 1))} if blob else None
    return None


def add_controls(cells, font, w, r, rate, seed, control_font, only=(), opsz=14):
    """칸의 rate만큼을 골라 결함을 심는다. 돌려주는 값: 심은 목록 [{"label", "kind", "at"}]."""
    from verify_allo import stems_of

    rnd = random.Random(seed)
    default = {**{a.axisTag: a.defaultValue for a in font["fvar"].axes}, "opsz": opsz}
    stem = stems_of(font, default)[w] if w in (100, 250, 400, 650, 900) else None
    if stem is None:
        raise SystemExit("대조는 굵기 100·250·400·650·900에서만 심는다")
    gs0 = font.getGlyphSet(location={**default, "wght": w, "ROND": 0}, normalized=False)
    gsr = font.getGlyphSet(location={**default, "wght": w, "ROND": r}, normalized=False)
    kinds = [k for k in CONTROL_KINDS if (k != "old" or control_font) and (not only or k in only)]
    picked = rnd.sample(range(len(cells)), max(1, round(len(cells) * rate)))
    made = []
    for n, i in enumerate(sorted(picked)):
        c = cells[i]
        order = kinds[n % len(kinds):] + kinds[: n % len(kinds)]
        for kind in order:
            if kind == "old":
                c["font"] = "W"
                made.append({"label": c["label"], "char": c["char"], "kind": "old", "at": None})
                break
            ov = make_control(kind, font, c["name"], gs0, gsr, stem, rnd)
            if ov:
                c["overlay"] = ov
                made.append({"label": c["label"], "char": c["char"], "kind": kind, "at": ov["at"]})
                break
    return made


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", default="han", choices=["all", *B.LABEL, "made"], help="made: 부품으로 짠 글자")
    ap.add_argument("--loc", default="900:100", help="굵기:둥근 정도")
    ap.add_argument("--opsz", type=float, default=0, help="그릴 시각 크기(없으면 글꼴의 기본값)")
    ap.add_argument("--font", default=str(B.OUT))
    ap.add_argument("--out", default="")
    ap.add_argument("--chars", default="")
    ap.add_argument("--limit", type=int, default=0, help="고르게 이만큼만")
    ap.add_argument("--skip", type=int, default=0, help="앞의 이만큼은 건너뛴다(--limit 전에)")
    ap.add_argument("--cell", type=int, default=200)
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--rows", type=int, default=5)
    ap.add_argument("--marks", default="")
    ap.add_argument("--rings", default="", help='눈 검수자가 짚은 자리 {"U+XXXX": [[x, y]…]}(칸 안 비율)에 점선 동그라미와 번호')
    ap.add_argument("--plain", action="store_true")
    ap.add_argument("--controls", type=float, default=0.0, help="결함을 심을 칸의 비율")
    ap.add_argument("--controls-out", default="", help="심은 목록을 적을 파일(그림 폴더 밖에 둔다)")
    ap.add_argument("--control-font", default="", help="대조 칸 일부를 이 글꼴로 그린다")
    ap.add_argument("--control-seed", type=int, default=11)
    ap.add_argument("--control-kinds", default="", help="심을 결함 종류(쉼표로, 비우면 전부): sharp,notch,bump,old")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    t0 = time.time()
    w, r = (int(v) for v in a.loc.split(":"))
    from fontTools.ttLib import TTFont
    font = TTFont(a.font)
    cm = font.getBestCmap()
    hm, home = font["hmtx"], next(x.defaultValue for x in font["fvar"].axes if x.axisTag == "opsz")
    opsz = a.opsz or home
    plan, ctx_items = B.extra_plan()
    ctx_items = ctx_items + [(n, "kr", v[0], v[1], "made") for n, v in plan.comps.items()]
    if a.chars:
        by = {c: it for it in ctx_items for c in it[3]}
        items = [by[ord(ch)] for ch in a.chars if ord(ch) in by]
    else:
        items = [it for it in ctx_items if a.kind in ("all", it[4])][a.skip:]
        if a.limit and len(items) > a.limit:
            items = items[:: max(1, len(items) // a.limit)][: a.limit]
    cells = []
    for it in items:
        if it[0] not in hm.metrics or it[3] and cm.get(it[3][0]) != it[0]:
            continue
        cells.append({"name": it[0], "char": B.shown(it), "label": f"U+{it[3][0]:04X}" if it[3] else it[0], "adv": hm[it[0]][0], "kind": it[4]})
    out = Path(a.out) if a.out else B.OUT_DIR / "sheets" / f"{a.kind}-{w}-{r}{'' if opsz == home else f'-opsz{opsz:g}'}"
    out = out.resolve()
    marks = load_marks(a.marks, f"{w}:{r}", opsz, home)
    rings = json.loads(Path(a.rings).read_text()) if a.rings else None      # 읽을 것을 다 읽은 뒤에 먼저 만든 그림을 지운다
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    def url(p):
        return "file://" + str(Path(p).resolve()).replace("[", "%5B").replace("]", "%5D")

    fonts = {"V": url(a.font)}
    made = []
    if a.controls > 0:
        if not a.controls_out:
            raise SystemExit("--controls에는 --controls-out이 필요하다")
        if a.control_font:
            fonts["W"] = url(a.control_font)
        made = add_controls(cells, font, w, r, a.controls, a.control_seed, a.control_font,
                            tuple(k for k in a.control_kinds.split(",") if k), opsz)
    per = a.cols * a.rows
    jobs, index, where = [], [], {}
    for n in range(0, len(cells), per):
        chunk = cells[n: n + per]
        name = f"s{n // per + 1:04d}.png"
        title = f"{a.kind} · 굵기 {w} · 둥근 정도 {r}{'' if opsz == home else f' · 시각 크기 {opsz:g}'} · {name[:-4]} ({chunk[0]['label']}-{chunk[-1]['label']})"
        svg, W, H = sheet_svg(chunk, fonts, w, r, a.cell, a.cols, a.rows, title, marks, a.plain, rings, opsz)
        jobs.append((svg, W, H, str(out / name)))
        for c in chunk:
            where[c["label"]] = name
        index.append({"sheet": name, "cells": [{"label": c["label"], "char": c["char"], "name": c["name"], "row": i // a.cols + 1, "col": i % a.cols + 1}
                                               for i, c in enumerate(chunk)]})
    with Pool(a.jobs) as pool:
        done = list(pool.imap(shoot, jobs))
    bad = [n for n, ok in done if not ok]
    (out / "index.json").write_text(json.dumps({"kind": a.kind, "wght": w, "ROND": r, "opsz": opsz, "cell": a.cell, "cols": a.cols, "rows": a.rows,
                                                "plain": a.plain, "marks": bool(a.marks), "sheets": index}, ensure_ascii=False) + "\n")
    if made:
        for m in made:
            m["sheet"] = where[m["label"]]
        Path(a.controls_out).write_text(json.dumps({"loc": a.loc, "dir": str(out), "controls": made}, ensure_ascii=False) + "\n")
    print(f"→ {out} (글자 {len(cells):,}자, {len(jobs)}장, 못 만든 장 {len(bad)}{(' ' + ' '.join(bad[:5])) if bad else ''}"
          + (f", 대조 {len(made)}칸" if made else "") + f", {time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
