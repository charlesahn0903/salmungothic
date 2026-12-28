"""화면 없이 그림을 찍을 때 부르는 크롬. sheets_allo · pairs_allo · qa_rounding이 함께 쓴다.

정식 크롬은 --headless=new로 불러도 일반 앱으로 등록되어 한 번 찍을 때마다 독에 아이콘이 나왔다 사라진다.
창이 아예 없는 전용 크롬(chrome-headless-shell)이 있으면 그것을 쓰고, 없으면 정식 크롬으로 돌아간다.
두 크롬의 그림이 같은 것은 2026-12-24에 픽셀 단위로 확인했다(시트 23장 · 글자 짝 · 엔진 검사 · 획 끝 그림에서 다른 픽셀 0개).
웹 페이지를 사용자가 보는 그대로 확인할 때는 정식 크롬을 쓴다: 전용 크롬은 판이 낮아 글꼴 기능(calt)과 기본 글꼴이 다르다.
"""
from pathlib import Path

REGULAR = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def headless_shell(cache=Path.home() / "Library/Caches/ms-playwright"):
    """설치된 전용 크롬 가운데 번호가 가장 높은 것. 없으면 None."""
    found = {int(p.parent.parent.name.rsplit("-", 1)[1]): p for p in cache.glob("chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell")}
    return str(found[max(found)]) if found else None


CHROME = headless_shell() or REGULAR
