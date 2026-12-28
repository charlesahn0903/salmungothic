#!/usr/bin/env python3
"""둥글리기 엔진의 표본 검사(글꼴을 빌드하지 않고 마스터 윤곽만 만들어 본다).

    .venv/bin/python -I scripts/qa_rounding.py                         # 한글 300 · 한자 300 · CJK 괄호 20
    .venv/bin/python -I scripts/qa_rounding.py --kind han -n 500 --seed 7 --json out.json
    .venv/bin/python -I scripts/qa_rounding.py --chars "했쒆" --sheet out.png --what under --weight 900   # 잡힌 모서리 확대 그림
    .venv/bin/python -I scripts/qa_rounding.py --chars "한글國" --contact out.png --locs 100:100,400:100,900:100 [--under]
    --impl DIR   DIR/rounding.py를 엔진으로 쓴다(후보 엔진을 견줄 때. 없으면 scripts/rounding.py)

보는 것(scripts/shapecheck.py: 결과 모양만 본다):
- 점 구조: 굵기 × 둥근 정도 마스터 9곳의 점 개수·on/off·윤곽 끝이 같은가(가변 글꼴이 되려면 같아야 한다).
- 둥근 정도 0이 원본 그대로인가(한쪽을 0.75단위 부풀려도 다른 쪽이 밖으로 나가는 넓이: 정수 반올림은 봐준다).
- 둥근 정도 100: 획이 붙음·끊김·구멍 수 변화·허용 범위 밖으로 나감, 뾰족한 볼록 모서리, 덜 둥근 모서리, 새로 생긴 홈, 평평한 획 끝,
  옆으로 부푼 곳, 다른 획에 붙은 획 끝이 둥근 머리인가. 다른 획에 붙은 획 끝을 엔진이 밀어도 되는 자리(shapecheck.push_zones)는
  밖으로 나간 것 · 부푼 것으로 치지 않는다.
- 둥근 정도 50: 뾰족한 볼록 모서리(창 1단위), 덜 둥근 모서리, 새로 생긴 홈.
- --mid: 마스터 사이 한가운데 굵기(100-400 사이를 250, 400-900 사이를 650이라 부른다: 점을 반씩 섞은 모양, 글꼴의 보간과 같다)에서도
  같은 검사를 한다. 마스터마다 모서리 모양을 따로 정하면 사이 굵기에서 어긋날 수 있어서 본다.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import random
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from browser import CHROME  # noqa: E402

KINDS = ("hangul", "han", "bracket", "wide", "latin")
_M = {}


def load(impl):
    """엔진을 고른다: impl 폴더가 있으면 그 안의 rounding.py가 scripts/의 것보다 먼저 잡힌다."""
    if "B" not in _M:
        sys.path.insert(0, str(HERE))
        if impl:
            sys.path.insert(0, str(Path(impl).resolve()))
        import rounding  # 먼저 가져온다: build_allo가 scripts/를 경로 맨 앞에 다시 넣어도 이미 가져온 엔진을 쓴다
        import shapecheck
        import build_allo
        _M.update(B=build_allo, R=rounding, S=shapecheck)
    return _M["B"], _M["R"], _M["S"]


def context(B):
    """빌드와 같은 준비 자료(크기 비율 · 굵기 대응 · Allo 규칙 · 글자 목록). 2초면 되므로 저장해 두지 않는다: 저장해 둔 옛 값으로 검사하는 일이 없다."""
    return {k: v for k, v in B.prepare().items() if k in ("allo", "default", "maps", "rule", "items")}


def pick(C, kind, n, seed, chars):
    items = C["items"]
    if chars:
        by = {c: it for it in items for c in it[3]}
        return [by[ord(ch)] for ch in chars if ord(ch) in by]
    out = []
    for k in (KINDS if kind == "all" else (kind,)):
        sel = [it for it in items if it[4] == k]
        out += sel if len(sel) <= n else random.Random(seed).sample(sel, n)
    return out


def group_of(it):
    """크기 · 굵기의 기준이 같은 묶음: 한글 크기(기준 획은 'ㅣ')와 라틴 크기(기준 획은 Allo의 'l')."""
    return "la" if it[1] in ("la", "lk") else "kr"


def extract(B, C, sel):
    """반환: 마스터 굵기별 윤곽 자료, {묶음: 기준 획 두께}."""
    need = {"kr": {"uni3163"}}
    for it in sel:
        need.setdefault(it[1], set()).add(it[2])
    raw = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for key, names in need.items():
            raw[key], _ = B.extract(B.SOURCES[key], names, C["maps"][key], key)
    stems = {"kr": {w: B.stem_of(raw["kr"]["uni3163"][w], C["maps"]["kr"].scale) for w in B.MASTER_WEIGHTS},
             "la": {w: B.stem_l(C["allo"], {**C["default"], "wght": w}) for w in B.MASTER_WEIGHTS}}
    return raw, stems


def _init(impl, scale, rule, stems, mid=False, knots=()):
    B, _, _ = load(impl)
    ws = sorted(set(B.MASTER_WEIGHTS) | set(knots))
    if knots:   # 마스터 사이 굵기도 직접 둥글린다: 그 굵기의 획 두께·규칙을 갖춘다
        stems = {w: B.stem_at(stems, w) for w in ws}
        rule = B.rule_at(rule, ws)
    _M.update(scale=scale, rule=rule, stems=stems, mid=mid, weights=ws)


def masters_of(raw, cps=()):
    """cps: 그 글자의 코드 포인트들: 문장 부호면 글자 전체를 한 묶음으로 둥글린다(build_allo.one_stroke, 빌드와 같은 판정)."""
    B, R, _ = _M["B"], _M["R"], _M["S"]
    sharp = B.sharp_masters(raw, _M["scale"], _M["stems"] if B.one_stroke(cps) else None, _M["stems"])
    if not sharp[400]:
        return None, None, []
    problems = []
    ws = _M.get("weights", B.MASTER_WEIGHTS)
    sharp = {w: B.sharp_at(sharp, w) for w in ws}
    masters, _info = B.glyph_masters(sharp, _M["rule"], _M["stems"], problems, weights=ws, whole=B.one_stroke(cps))
    return sharp, masters, problems


MID = {250: (100, 400), 650: (400, 900)}  # 사이 굵기 이름: 양옆 마스터(한가운데)


def _mixc(a, b):
    """점 구조가 같은 두 각진 윤곽 목록 [[(x, y, on), …], …]을 반씩 섞는다."""
    return [[((xa + xb) / 2, (ya + yb) / 2, on) for (xa, ya, on), (xb, yb, _) in zip(ca, cb)] for ca, cb in zip(a, b)]


def _mix(a, b):
    """점 구조가 같은 두 마스터를 반씩 섞는다(글꼴의 보간과 같다)."""
    (ca, ea, fa), (cb, _eb, _fb) = a, b
    return [((xa + xb) / 2, (ya + yb) / 2) for (xa, ya), (xb, yb) in zip(ca, cb)], ea, fa


def _at(masters, w, r):
    """(굵기, 둥근 정도) 윤곽. 사이 굵기면 양옆 마스터를 섞는다."""
    if (w, r) in masters:
        return masters[(w, r)]
    a, b = MID[w]
    return _mix(masters[(a, r)], masters[(b, r)])


def _audit(m0, m50, m100, allow, stem, src=None, ends=None, reach=0.0, exact=True):
    """한 굵기의 둥근 정도 0·50·100 윤곽을 검사한다. src(그 굵기의 원본 각진 윤곽)가 있고 exact면 둥근 정도 0이 원본 그대로인지도 본다
    (사이 굵기는 양옆을 섞은 윤곽이라 exact=False로 건너뛴다).
    ends(가장 가는 굵기의 원본 윤곽에서 찾은 획 끝: shapecheck.end_nodes의 (곧은 끝, 굽은 끝까지))가 있으면 다른 획에 붙은 획 끝이 둥근지도 재고,
    그런 획 끝을 밀어도 되는 자리(reach = 미는 한도 ÷ 머리 반지름)는 밖으로 나간 것 · 부푼 것으로 치지 않는다."""
    R, S = _M["R"], _M["S"]
    s0 = R.split_contours(*m0)
    U0, U50, U100 = S.union_of(s0), S.union_of(R.split_contours(*m50)), S.union_of(R.split_contours(*m100))
    zones = S.push_zones(S.pushable_ends(src, ends[1]), reach, floor=allow) if src is not None and ends else []
    q = S.compare_unions(U0, U100, allow, stem, zones=zones)
    r0 = 0.0
    if src is not None and exact:
        Usrc = S.union_of(src)
        r0 = round(S._area(S._diff(U0, S.fatten(Usrc, 0.75))) + S._area(S._diff(Usrc, S.fatten(U0, 0.75))), 1)
    return {"merged": q["merged"], "split": q["split"], "holes": q["holes"], "spike": round(q["spike"]),
            "removed": q["removed"] / q["area"] if q["area"] else 0, "added": q["added"] / q["area"] if q["area"] else 0,
            "r0": r0, "sharp": q["sharp"], "under": q["under"], "notch": q["notch"], "ends": q["ends"], "flat": q["flat"],
            "sharp50": S.true_corners(U50, win=1.0), "under50": S.under_rounded(U0, U50, stem, 0.5, walks=S.true_walks(U50)),
            "notch50": S.notches(U0, U50, win=1.0, shift=stem),
            "bulge": [(c["x"], c["y"], c["a"], c["d"]) for c in S.bulges(U0, U100, stem, allow, zones=zones) if c["d"] >= 6],
            "att": S.attached_ends(src, ends[0], U100, stem) if src is not None and ends else []}


def qa_glyph(task):
    name, ch, kind, raw, cps = task
    B = _M["B"]
    t0 = time.time()
    try:
        sharp, masters, problems = masters_of(raw, cps)
    except Exception as e:  # 엔진 오류도 결과다
        return {"name": name, "char": ch, "kind": kind, "error": f"{type(e).__name__}: {e}"}
    if masters is None:
        return None
    rule, stems = _M["rule"], _M["stems"]
    res = {"name": name, "char": ch, "kind": kind, "ms": (time.time() - t0) * 1000, "overlap": len(problems),
           "compat": len({(tuple(m[1]), tuple(m[2])) for m in masters.values()}) == 1, "w": {}}
    lo = min(sharp)   # 획 끝은 가장 가는 굵기의 원본 윤곽에서 한 번 찾아 점 번호로 다른 굵기에 옮긴다
    ends = tuple(_M["S"].end_nodes(sharp[lo], stems[lo], bent=b) for b in (False, True))
    for w in _M.get("weights", B.MASTER_WEIGHTS):
        res["w"][w] = _audit(masters[(w, 0)], masters[(w, 50)], masters[(w, 100)], B.allow_out(rule, stems, w), stems[w], sharp[w], ends,
                             B.push_reach(rule, w))
    if _M.get("mid") and res["compat"]:
        for m, (a, b) in MID.items():
            res["w"][m] = _audit(*(_at(masters, m, r) for r in (0, 50, 100)),
                                 max(B.allow_out(rule, stems, a), B.allow_out(rule, stems, b)), (stems[a] + stems[b]) / 2,
                                 _mixc(sharp[a], sharp[b]), ends, max(B.push_reach(rule, a), B.push_reach(rule, b)), exact=False)
    return res


def run(impl, C, sel, raw, stems, jobs, mid=False, knots=()):
    B, out = _M["B"], []
    for grp in stems:
        tasks = [(it[0], B.shown(it), it[4], raw[it[1]][it[2]], B.meaning(it)) for it in sel if group_of(it) == grp]
        args = (impl, C["maps"][grp].scale, C["rule"], stems[grp], mid, knots)
        if not tasks:
            continue
        if jobs <= 1 or len(tasks) < 8:
            _init(*args)
            out += [r for r in map(qa_glyph, tasks) if r]
            continue
        with Pool(jobs, initializer=_init, initargs=args) as pool:
            out += [r for r in pool.imap(qa_glyph, tasks, chunksize=8) if r]
    return out


def summarize(results, weights):
    total = {}
    for kind in KINDS:
        rs = [r for r in results if r["kind"] == kind]
        if not rs:
            continue
        err = [r for r in rs if "error" in r]
        ok = [r for r in rs if "error" not in r]
        print(f"{_M['B'].LABEL[kind]} {len(rs)}자" + (f": 엔진 오류 {len(err)}자: {err[0]['char']} {err[0]['error']}" if err else ""))
        if not ok:
            continue
        bad = [r["char"] for r in ok if not r["compat"]]
        ov = [r["char"] for r in ok if r["overlap"]]
        cnt = lambda key: [r["char"] for r in ok if any(q[key] for q in r["w"].values())]  # noqa: E731
        sp = [r["char"] for r in ok if any(q["spike"] > 40 for q in r["w"].values())]
        r0 = max(q["r0"] for r in ok for q in r["w"].values())
        print(f"  점 구조 불일치 {len(bad)}자, 모서리 곡선 겹침 {len(ov)}자, 붙음 {len(cnt('merged'))}자 · 끊김 {len(cnt('split'))}자 · "
              f"구멍 변화 {len(cnt('holes'))}자 · 밖으로 나감 {len(sp)}자, 둥근 정도 0에서 원본 밖으로 나간 넓이 최대 {r0:g}단위²")
        for key, title in (("sharp", "뾰족한 볼록 모서리(둥근 정도 100)"), ("under", "덜 둥근 모서리(둥근 정도 100)"),
                           ("sharp50", "뾰족한 볼록 모서리(둥근 정도 50)"), ("under50", "덜 둥근 모서리(둥근 정도 50)")):
            parts, tot = [], 0
            for w in weights:
                n = sum(len(r["w"][w][key]) for r in ok if w in r["w"])
                g = sum(1 for r in ok if w in r["w"] and r["w"][w][key])
                tot += n
                parts.append(f"굵기 {w}: {n}곳({g}자)")
            total[(kind, key)] = tot
            print(f"  {title}: " + " · ".join(parts))
        parts = []
        for w in weights:
            n = sum(len(r["w"][w]["flat"]) for r in ok if w in r["w"])
            long = sum(1 for r in ok if w in r["w"] for c in r["w"][w]["flat"] if c["side"] >= 1)
            parts.append(f"굵기 {w}: {n}곳({sum(1 for r in ok if w in r['w'] and r['w'][w]['flat'])}자, 옆 변이 끝 변보다 긴 것 {long}곳) / 획 끝 {sum(r['w'][w]['ends'] for r in ok if w in r['w'])}곳")
            total[(kind, "flat")] = total.get((kind, "flat"), 0) + n
        print("  평평한 획 끝(둥근 정도 100): " + " · ".join(parts))
        parts = []
        for w in weights:
            bl = [c for r in ok if w in r["w"] for c in r["w"][w]["bulge"]]
            parts.append(f"굵기 {w}: {sum(1 for c in bl if c[3] >= 12)}곳({sum(1 for r in ok if w in r['w'] and any(c[3] >= 12 for c in r['w'][w]['bulge']))}자) + {sum(1 for c in bl if c[3] < 12)}곳")
            total[(kind, "bulge")] = total.get((kind, "bulge"), 0) + sum(1 for c in bl if c[3] >= 12)
            total[(kind, "bulge6")] = total.get((kind, "bulge6"), 0) + sum(1 for c in bl if c[3] < 12)
        print("  옆으로 부푼 곳(둥근 정도 100, 12단위 넘게 + 6-12단위): " + " · ".join(parts))
        rem = sorted(q["removed"] for r in ok for q in r["w"].values())
        add = sorted(q["added"] for r in ok for q in r["w"].values())
        ms = sorted(r["ms"] for r in ok)
        print(f"  깎인 넓이 중앙값 {rem[len(rem) // 2] * 100:.1f}%·최대 {rem[-1] * 100:.1f}%, 더해진 넓이 중앙값 {add[len(add) // 2] * 100:.1f}%·"
              f"최대 {add[-1] * 100:.1f}%, 글자당 {ms[len(ms) // 2]:.0f} ms(중앙값)")
    hard = sum(1 for r in results if "error" in r or not r["compat"] or r["overlap"]
               or any(q[k] for q in r["w"].values() for k in ("merged", "split", "holes")))
    print(f"합계: 뾰족 {sum(v for (k, key), v in total.items() if key == 'sharp')}곳 · 덜 둥긂 {sum(v for (k, key), v in total.items() if key == 'under')}곳 · "
          f"평평한 획 끝 {sum(v for (k, key), v in total.items() if key == 'flat')}곳 · "
          f"둥근 정도 50 뾰족 {sum(v for (k, key), v in total.items() if key == 'sharp50')}곳 · 덜 둥긂 {sum(v for (k, key), v in total.items() if key == 'under50')}곳 · "
          f"옆으로 부푼 곳 {sum(v for (k, key), v in total.items() if key == 'bulge')}곳(6-12단위 {sum(v for (k, key), v in total.items() if key == 'bulge6')}곳) · "
          f"밖으로 나간 글자 {sum(1 for r in results if 'error' not in r and any(q['spike'] > 40 for q in r['w'].values()))}자 · "
          f"구조·모양 결함 글자 {hard}자")
    # 다른 획에 붙은 획 끝(둥근 정도 100): 둥근 머리인가: 결과 모양만 보고 잰다(shapecheck.attached_ends)
    att = {}
    for r in results:
        if "error" not in r:
            for q in r["w"].values():
                for a in q.get("att", ()):
                    key = a["kind"] if a["kind"] != "unknown" else "unknown:" + a.get("why", "")
                    att[key] = att.get(key, 0) + 1
    if att:
        na = sum(att.values())
        unk = sum(v for k, v in att.items() if k.startswith("unknown"))
        print(f"다른 획에 붙은 획 끝 {na}곳: 둥근 머리 {att.get('round', 0)} · 꼭대기 가까이에서 붙어 가릴 수 없음 {att.get('near', 0)} · "
              f"평평 {att.get('flat', 0)} · 눌림 {att.get('pinch', 0)} · 붙는 곳 없이 둥긂 {att.get('free', 0)} · 못 잼 {unk}"
              f" (옆 변 못 찾음 {att.get('unknown:start', 0)} · 오목한 꺾임 없음 {att.get('unknown:open', 0)} · 옆 변에서 만남 {att.get('unknown:side', 0)})")
    # 옮겨 간 구석(다른 획에 붙은 획 끝을 둥근 머리로 만들어 두 획이 만나는 구석이 옮겨 간 곳)은 홈으로 세지 않고 따로 적는다
    cuts = {key: [c for r in results if "error" not in r for q in r["w"].values() for c in q[key]] for key in ("notch", "notch50")}
    nt = {key: sum(1 for c in v if not c.get("moved")) for key, v in cuts.items()}
    mv = {key: sum(1 for c in v if c.get("moved")) for key, v in cuts.items()}
    ng = sum(1 for r in results if "error" not in r and any(not c.get("moved") for q in r["w"].values() for c in q["notch"] + q["notch50"]))
    print(f"새로 생긴 홈(오목한 꺾임): 둥근 정도 100 {nt['notch']}곳 · 둥근 정도 50 {nt['notch50']}곳 ({ng}자): "
          f"따로 센 '옮겨 간 구석': {mv['notch']}곳 · {mv['notch50']}곳")


# ── 그림 ──
def _path(cs):
    from fontTools.pens.pointPen import PointToSegmentPen
    from fontTools.pens.svgPathPen import SVGPathPen
    sp = SVGPathPen(None)
    pp = PointToSegmentPen(sp)
    for c in cs:
        if len(c) < 2:
            continue
        pp.beginPath()
        for i, (x, y, on) in enumerate(c):
            pp.addPoint((x, y), ("line" if c[i - 1][2] else "qcurve") if on else None)
        pp.endPath()
    return sp.getCommands()


def _shoot(svg_body, W, H, out):
    out = Path(out).resolve()
    svg = out.with_suffix(".svg")
    svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="100%" height="100%" fill="#fff"/>{svg_body}</svg>')
    html = out.with_suffix(".html")
    html.write_text(f'<!doctype html><meta charset="utf-8"><body style="margin:0;background:#fff"><img src="{svg.name}" style="display:block">')
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--force-device-scale-factor=1",
                    f"--window-size={W},{H}", "--virtual-time-budget=8000", f"--screenshot={out}", f"file://{html}"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    html.unlink()
    print(f"→ {out} ({W}x{H})")


def sheet(results, sel, raw, out, what, weight, limit, half, cols=4, cell=400):
    """잡힌 모서리 둘레 확대 그림. 회색 = 둥글린 윤곽(겹치면 진해진다), 빨간 선 = 각진 윤곽, 파란 원 = 잡힌 곳."""
    R = _M["R"]
    rond = 50 if what.endswith("50") else 100
    by = {it[0]: it for it in sel}
    picks, seen = [], set()
    for r in results:
        if "error" in r:
            continue
        for w, q in r["w"].items():
            if weight and w != weight:
                continue
            for c in q[what]:
                key = (r["name"], w, round(c["x"] / (half * 0.8)), round(c["y"] / (half * 0.8)))
                if key not in seen:
                    seen.add(key)
                    picks.append((r, w, c))
    picks = picks[:limit]
    parts = []
    for n, (r, w, c) in enumerate(picks):
        it = by[r["name"]]
        sharp, masters, _ = masters_of(raw[it[1]][it[2]], it[3])
        rcs, s0 = R.split_contours(*_at(masters, w, rond)), R.split_contours(*_at(masters, w, 0))
        k = cell / (2 * half)
        ox, oy = (n % cols) * (cell + 10), (n // cols) * (cell + 24)
        g = [f'<g transform="translate({ox},{oy})"><clipPath id="c{n}"><rect width="{cell}" height="{cell}"/></clipPath>'
             f'<rect width="{cell}" height="{cell}" fill="#fff" stroke="#ccc"/><g clip-path="url(#c{n})">'
             f'<g transform="translate({cell / 2},{cell / 2}) scale({k},{-k}) translate({-c["x"]},{-c["y"]})">']
        g += [f'<path d="{_path([cc])}" fill="#000" fill-opacity="0.22" stroke="#000" stroke-width="{0.6 / k}"/>' for cc in rcs]
        g.append(f'<path d="{_path(s0)}" fill="none" stroke="#e22" stroke-width="{0.8 / k}"/>')
        for c2 in r["w"][w][what]:
            if abs(c2["x"] - c["x"]) < half and abs(c2["y"] - c["y"]) < half:
                g.append(f'<circle cx="{c2["x"]}" cy="{c2["y"]}" r="{9 / k}" fill="none" stroke="#06f" stroke-width="{1.6 / k}"/>')
        extra = f' t={c["t"]:g} got={c["got"]:g}°' if "t" in c else ""
        what_c = f'끝 변 {c["c"]:g} 곧은 구간 {c["flat"]:g}' if "flat" in c else f'{c["deg"]:.0f}°'
        g.append(f'</g></g><text x="4" y="{cell + 15}" font-size="13" font-family="monospace" fill="#333">'
                 f'{r["char"]} {r["name"]} w{w} ({c["x"]:.0f},{c["y"]:.0f}) {what_c}{extra} ±{half:g}</text></g>')
        parts.append("".join(g))
    if not picks:
        print("그릴 모서리가 없다")
        return
    rows = (len(picks) + cols - 1) // cols
    _shoot("".join(parts), cols * (cell + 10), rows * (cell + 24), out)


def contact(sel, raw, out, locs, under, width=1800):
    """글자 전체 그림: 줄마다 (굵기:둥근 정도) 마스터 하나. --under면 각진 모양을 빨갛게 밑에 깐다."""
    R = _M["R"]
    ms = [masters_of(raw[it[1]][it[2]], it[3])[1] for it in sel]
    cellw = 2100
    parts, y = [], 0
    for w, r in locs:
        for n, m in enumerate(ms):
            if m is None:
                continue
            tr = f'transform="translate({n * cellw + 30},{y + 1800}) scale(1,-1)"'
            if under:
                parts.append(f'<path fill="#f33" {tr} d="{_path(R.split_contours(*_at(m, w, 0)))}"/>')
            parts.append(f'<path fill="#111" {tr} d="{_path(R.split_contours(*_at(m, w, r)))}"/>')
        parts.append(f'<text x="20" y="{y + 2330}" font-size="100" fill="#888" font-family="monospace">굵기 {w} · 둥근 정도 {r}</text>')
        y += 2400
    W = len(ms) * cellw + 60
    sc = width / W
    _shoot(f'<g transform="scale({sc})">' + "".join(parts) + "</g>", width, int(y * sc) + 4, out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--impl", default="", help="rounding.py가 든 폴더(후보 엔진)")
    ap.add_argument("--kind", default="all", choices=["all", *KINDS])
    ap.add_argument("-n", type=int, default=300)
    ap.add_argument("--seed", type=int, default=5)
    ap.add_argument("--chars", default="")
    ap.add_argument("--json", default="", help="글자별 결과를 적을 파일")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--mid", action="store_true", help="마스터 사이 한가운데 굵기(250·650)에서도 검사한다(양옆 마스터를 섞은 모양)")
    ap.add_argument("--knots", default="", help="이 굵기들도 직접 둥글려 검사한다(예: 200,300,500,600,700,800). 엔진에 마스터와 함께 한꺼번에 준다")
    ap.add_argument("--sheet", default="", help="잡힌 모서리 확대 그림(PNG)")
    ap.add_argument("--what", default="sharp", choices=["sharp", "under", "notch", "flat", "sharp50", "under50", "notch50"])
    ap.add_argument("--weight", type=int, default=0)
    ap.add_argument("--limit", type=int, default=16)
    ap.add_argument("--half", type=float, default=110)
    ap.add_argument("--contact", default="", help="글자 전체 그림(PNG)")
    ap.add_argument("--locs", default="100:100,400:100,900:100")
    ap.add_argument("--under", action="store_true")
    a = ap.parse_args()
    B, _, _ = load(a.impl)
    C = context(B)
    sel = pick(C, a.kind, a.n, a.seed, a.chars)
    raw, stems = extract(B, C, sel)
    knots = tuple(int(v) for v in a.knots.split(",") if v)
    one = lambda: {group_of(it) for it in sel}  # noqa: E731 그림은 한 묶음만 그린다
    if (a.contact or a.sheet) and len(one()) > 1:
        raise SystemExit("그림에는 한글 크기의 글자와 라틴 크기의 글자를 함께 넣을 수 없다(--kind나 --chars로 나눈다)")
    ready = lambda: _init(a.impl, C["maps"][min(one())].scale, C["rule"], stems[min(one())], knots=knots)  # noqa: E731
    if a.contact:
        ready()
        contact(sel, raw, a.contact, [tuple(int(v) for v in s.split(":")) for s in a.locs.split(",")], a.under)
        return
    t0 = time.time()
    results = run(a.impl, C, sel, raw, stems, a.jobs, a.mid, knots)
    summarize(results, sorted(set(B.MASTER_WEIGHTS) | set(knots) | (set(MID) if a.mid else set())))
    print(f"({len(results)}자, {time.time() - t0:.0f}s, 엔진 {Path(_M['R'].__file__).parent})")
    if a.json:
        Path(a.json).write_text(json.dumps(results, ensure_ascii=False))
    if a.sheet:
        ready()
        sheet(results, sel, raw, a.sheet, a.what, a.weight, a.limit, a.half)


if __name__ == "__main__":
    main()
