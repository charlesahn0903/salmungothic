#!/usr/bin/env python3
"""data/metrics.json을 읽어 docs/metrics.md를 쓴다. 길이는 모두 1000 em 환산(UPM이 다른 글꼴끼리 견주려고)이다.

    .venv/bin/python scripts/report_metrics.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import ROOT  # noqa: E402
from measure import HANGUL_SAMPLE  # noqa: E402

DATA = ROOT / "data" / "metrics.json"
OUT = ROOT / "docs" / "metrics.md"

TARGET_CANDIDATES = {
    "allo": "sans",
    "geist-sans": "sans",
    "geist-serif": "serif",
}


def em(fam, v):
    if v is None:
        return None
    return round(v * 1000 / fam["vertical"]["upm"])


def fmt(v, d=0):
    if v is None:
        return "-"
    if isinstance(v, (int, float)) and d:
        return f"{v:.{d}f}"
    return str(round(v)) if isinstance(v, (int, float)) else str(v)


def w400(fam):
    ws = fam["weights"]
    return ws.get("400") or ws[sorted(ws, key=lambda k: abs(int(k) - 400))[0]]


def axes_str(fam):
    if not fam["axes"]:
        ws = ", ".join(sorted(fam["weights"], key=int))
        return f"고정 굵기 {ws}"
    return " · ".join(f"{a['tag']} {a['min']:g}-{a['max']:g}" for a in fam["axes"])


def stem(fam, w, key):
    e = fam["weights"].get(str(w))
    if not e:
        return None
    if key == "l":
        return em(fam, e["latin"].get("stem_l"))
    h = e.get("hangul") or {}
    if key == "stem_i_jamo" and h.get(key) is None:  # 낱자 'ㅣ'가 없으면(산하엽) '이' 속 ㅣ로 대신한다
        key = "stem_i_in_syllable"
    return em(fam, h.get(key))


def equal_stem_weight(cand, target_stem):
    """후보의 ㅣ 두께가 target_stem(1000 em)과 같아지는 굵기. 잰 굵기 사이는 선형 보간한다."""
    pts = []
    for w in sorted(cand["weights"], key=int):
        s = stem(cand, int(w), "stem_i_jamo")
        if s is not None:
            pts.append((int(w), s))
    if not pts or target_stem is None:
        return None
    if target_stem <= pts[0][1]:
        return f"≤{pts[0][0]}"
    if target_stem >= pts[-1][1]:
        return f"≥{pts[-1][0]}"
    for (w0, s0), (w1, s1) in zip(pts, pts[1:]):
        if s0 <= target_stem <= s1 and s1 != s0:
            return str(round(w0 + (target_stem - s0) * (w1 - w0) / (s1 - s0)))
    return None


def vertical_table(rows):
    lines = [
        "| 글꼴 | UPM | hhea 위·아래·간격 | typo 위·아래·간격 | win 위·아래 | USE_TYPO | 대문자 | 소문자 |",
        "|---|---:|---|---|---|:-:|---:|---:|",
    ]
    for f in rows:
        v = f["vertical"]
        lat = w400(f)["latin"]
        lines.append(
            f"| {f['name']} | {v['upm']} | {' / '.join(fmt(em(f, x)) for x in v['hhea'])} | "
            f"{' / '.join(fmt(em(f, x)) for x in v['typo'])} | {' / '.join(fmt(em(f, x)) for x in v['win'])} | "
            f"{'예' if v['useTypoMetrics'] else '아니오'} | {fmt(em(f, lat.get('capHeight')))} | {fmt(em(f, lat.get('xHeight')))} |"
        )
    return lines


def hangul_fit_table(target, cands):
    t = w400(target)["latin"]
    cap, xh = em(target, t["capHeight"]), em(target, t["xHeight"])
    tv = target["vertical"]
    lines = [
        f"기준: {target['name']} 대문자 높이 {cap}, 소문자 높이 {xh}, hhea {em(target, tv['hhea'][0])} / {em(target, tv['hhea'][1])}.",
        "",
        "| 후보 | 한글 잉크 위 | 한글 잉크 아래 | 한글 높이 ÷ 대문자 높이 | 한글 중심 − 대문자 중심 | hhea 위·아래 차이 | 음절 폭 | 음절 수 | 축 |",
        "|---|---:|---:|---:|---:|---|---|---:|---|",
    ]
    for c in cands:
        h = w400(c)["hangul"]
        top, bot = em(c, h["ink_top"]), em(c, h["ink_bottom"])
        ratio = (top - bot) / cap
        center = (top + bot) / 2 - cap / 2
        cv = c["vertical"]
        dha = em(c, cv["hhea"][0]) - em(target, tv["hhea"][0])
        dhd = em(c, cv["hhea"][1]) - em(target, tv["hhea"][1])
        syl = c["syllables"]
        if syl["mode_share"] >= 0.99:
            widths = f"{em(c, syl['mode'])}"
        else:
            widths = f"{em(c, syl['min'])}-{em(c, syl['max'])} (폭 {syl['distinct']}종, 최다 {em(c, syl['mode'])}이 {syl['mode_share']:.0%})"
        lines.append(
            f"| {c['name']} | {top} | {bot} | {ratio:.2f} | {round(center):+d} | {dha:+d} / {dhd:+d} | {widths} | "
            f"{syl['count']:,} | {axes_str(c)} |"
        )
    return lines


def stem_table(target, cands):
    head = "| 굵기 | " + target["name"] + " 'l' | " + " | ".join(f"{c['name']} 'ㅣ' (÷l)" for c in cands) + " |"
    sep = "|---:|---:|" + "---:|" * len(cands)
    lines = [head, sep]
    tws = sorted(target["weights"], key=int)
    for w in tws:
        ls = stem(target, int(w), "l")
        cells = []
        for c in cands:
            s = stem(c, int(w), "stem_i_jamo")
            cells.append("-" if s is None else f"{s} ({s / ls:.2f})")
        lines.append(f"| {w} | {ls} | " + " | ".join(cells) + " |")
    lines += ["", "같은 두께가 되는 후보 굵기(잰 굵기 사이는 선형 보간, ≤·≥는 잰 범위 밖):", ""]
    lines.append("| " + target["name"] + " 굵기 | " + " | ".join(c["name"] for c in cands) + " |")
    lines.append("|---:|" + "---:|" * len(cands))
    for w in tws:
        ls = stem(target, int(w), "l")
        lines.append(f"| {w} | " + " | ".join(fmt(equal_stem_weight(c, ls)) for c in cands) + " |")
    return lines


def contrast_table(target, cands):
    t = w400(target)["latin"]
    lines = [
        f"{target['name']}: 'o' 옆 ÷ 위아래 **{t['o_contrast']}** (옆 {em(target, t['o_thick'])}, 위아래 {em(target, t['o_thin'])}), "
        f"'H' 기둥 ÷ 가로대 **{t['H_contrast']}** (기둥 {em(target, t['H_stem'])}, 가로대 {em(target, t['H_bar'])}).",
        "",
        "한글 대비 = '이' 속 ㅣ 두께 ÷ '으' 속 ㅡ 두께. 같은 굵기의 라틴 'o' 대비를 옆에 둔다.",
        "",
        "| 후보 | 굵기 | 'ㅣ' | 'ㅡ' | 한글 대비 | 'o' 대비 | 'H' 대비 | 음절 수 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for c in cands:
        for w in sorted(c["weights"], key=int):
            e = c["weights"][w]
            h, lat = e.get("hangul") or {}, e["latin"]
            lines.append(
                f"| {c['name']} | {w} | {fmt(em(c, h.get('stem_i_in_syllable')))} | {fmt(em(c, h.get('bar_eu_in_syllable')))} | "
                f"{fmt(h.get('contrast_syllable'), 2)} | {fmt(lat.get('o_contrast'), 2)} | {fmt(lat.get('H_contrast'), 2)} | {c['syllables']['count']:,} |"
            )
    return lines


def text():
    """docs/metrics.md의 내용."""
    d = json.loads(DATA.read_text())
    targets = [d[k] for k in TARGET_CANDIDATES]
    out = [
        "# 메트릭 비교",
        "",
        "> `scripts/measure.py`가 재고 `scripts/report_metrics.py`가 만든 표다. 손으로 고치지 않고 스크립트를 다시 돌린다. 이 글꼴을 만들기 전에 견준 후보 글꼴까지 담은 조사 기록이다.",
        "> 길이는 모두 1000 em으로 환산해 정수로 반올림했다. UPM · 글자 수 · 축의 값 · 비율은 그대로 적는다. 가변 글꼴은 각 굵기 위치에서, Allo는 opsz 14·ROND 50(기본값)에서 쟀다.",
        "",
        "## 재는 법",
        "",
        "- 세로 치수: `OS/2`(typo·win·sxHeight·sCapHeight)와 `hhea` 표 값. USE_TYPO는 `fsSelection` 7번 비트다.",
        "- 대문자·소문자 높이: 'H'·'x' 윤곽의 실제 위 끝.",
        f"- 한글 잉크 위·아래: 표본 음절 {len(HANGUL_SAMPLE)}자({HANGUL_SAMPLE})의 윤곽 위·아래 평균.",
        "- 획 두께: 윤곽을 다각형으로 펴서 주사선과 겹치는 잉크 구간 길이. 라틴은 'l'을 소문자 높이 절반에서 가로로,",
        "  한글은 낱자 'ㅣ'(U+3163)를 글자 높이 절반에서 가로로 잰다. 대비용 가로획은 '으' 속 ㅡ를 세로로 잰다.",
        "  겹친 윤곽은 감김수(nonzero)로 하나로 합친다. 겹친 사각형·구멍·꼬리 달린 'l'로 판정이 맞는지 대조했다.",
        "- 'ㅣ' 낱자와 '이' 속 ㅣ의 두께 차이는 83건(후보×굵기) 중 최대 3(고운바탕 700)이었다(산하엽은 'ㅣ' 낱자가 없어 '이' 속 ㅣ로 대신했다).",
        "",
        "## 대상 라틴 글꼴",
        "",
        *vertical_table(targets),
        "",
        "| 글꼴 | 축 | GSUB 기능 | GPOS |",
        "|---|---|---|---|",
    ]
    for t in targets:
        out.append(f"| {t['name']} | {axes_str(t)} | {' '.join(t['gsub'])} | {' '.join(t['gpos'])} |")
    allo = d["allo"]
    caps = [em(allo, v["capHeight"]) for v in allo["opsz_profile"].values()]
    out += [
        "",
        "- Allo의 축 범위는 README와 fvar 모두 opsz **9**-32다(기본 14). 9는 14와 모양이 같고 간격만 넓다(README).",
        f"- Allo 'l' 두께는 ROND 0·100에서 같다. **opsz가 커지면 소문자 높이가 낮아지고 획이 가늘어진다**(대문자 높이는 거의 그대로: {min(caps)}-{max(caps)}. wght 400):",
        "",
        "  | opsz | 대문자 | 소문자 | 'l' |",
        "  |---:|---:|---:|---:|",
        *[f"  | {o} | {em(allo, v['capHeight'])} | {em(allo, v['xHeight'])} | {em(allo, v['stem_l'])} |" for o, v in allo["opsz_profile"].items()],
        "",
        "  브라우저는 opsz 자동일 때 글자 크기(px)를 opsz 값으로 쓰므로, 14px 이하 본문은 549, 32px 이상 제목은 511이 된다.",
        "- Allo 가변 글꼴에는 oblique가 없다. oblique는 고정 굵기 OTF 9종으로만 있다(곧은 글꼴을 9도 민 것: 1.2.5의 아홉 굵기에서 어긋남 1.1단위 이내).",
        "- Geist Serif ELSH 이름 붙은 값: Regular 0, Square 25, Triangle 50, Heart 100.",
        "- Geist Serif는 대문자·소문자 높이가 Geist Sans와 같다(710·530). 'd' 위 끝은 Serif 775, Sans 710.",
        "",
    ]
    for tid, role in TARGET_CANDIDATES.items():
        t = d[tid]
        cands = [f for f in d.values() if f["role"] == role]
        out += [f"## {t['name']}", "", "### 세로 위치와 폭", "", *hangul_fit_table(t, cands), ""]
        out += [
            "- 한글 높이 ÷ 대문자 높이: 1보다 크면 한글이 대문자보다 높다. 중심 차이: +면 한글 중심이 대문자 중심보다 위.",
            "- hhea 차이: 후보 hhea 위·아래 − 대상 hhea 위·아래. 0이 아니면 font-family로 이어 쓸 때 줄 높이가 달라질 수 있다(시험 페이지에서 실측).",
            "",
        ]
        if role == "serif":
            out += ["### 대비", "", *contrast_table(t, cands), ""]
            out += ["### 획 두께(굵기별)", "", *stem_table(t, cands), ""]
        else:
            out += ["### 획 두께(굵기별)", "", *stem_table(t, cands), ""]
        compat = [c for c in cands if c.get("interp_compat")]
        if compat:
            out += ["### 고정 굵기 후보의 보간 가능성", "",
                    "굵기 파일끼리 한글 음절의 윤곽 구조(명령 순서·점 수)가 모두 같은 비율. 같아야 굵기 사이를 가변으로 보간할 수 있다.",
                    "가변 글꼴 후보는 구조상 100%다.", "",
                    "| 후보 | 굵기 | 구조가 같은 음절 |", "|---|---|---:|"]
            for c in compat:
                ic = c["interp_compat"]
                out.append(f"| {c['name']} | {'·'.join(map(str, ic['weights']))} | {ic['compatible']:,} / {ic['syllables']:,} ({ic['compatible'] / ic['syllables']:.0%}) |")
            out.append("")
        out += ["### 후보 세로 치수", "", *vertical_table(cands), ""]
    return "\n".join(out) + "\n"


def main():
    OUT.write_text(text(), encoding="utf-8")
    print(f"→ {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
