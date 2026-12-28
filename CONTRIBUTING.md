**한국어** | [English](#contributing)

# 기여하기

## 버그와 의견

[Issues](https://github.com/charlesahn0903/salmungothic/issues/new/choose)에 글자와 굵기, 사용한 앱을 적어 주세요. 스크린샷이 있으면 원인을 찾는 데 큰 도움이 됩니다.

한글의 기본 디자인은 [Pretendard](https://github.com/orioncactus/pretendard)를, 라틴 문자의 기본 디자인은 [Allo](https://github.com/joshpuckett/allo)를 그대로 따릅니다. 이 저장소에서는 두 글꼴을 맞추는 크기와 굵기, 높이, 간격, 둥글기를 수정합니다.

## 빌드

macOS에서 Python 3.9, [HarfBuzz](https://github.com/harfbuzz/harfbuzz), Google Chrome이 필요합니다.

```sh
brew install harfbuzz
python3 -m venv .venv
.venv/bin/pip install -r requirements.lock.txt

.venv/bin/python -I scripts/fetch_sources.py       # 원본 글꼴 내려받기
.venv/bin/python -I scripts/build_allo.py --check  # 가변 글꼴(4시간 이상)
.venv/bin/python -I scripts/build_static.py        # 굵기별 글꼴과 기울임꼴
.venv/bin/python -I scripts/build_web.py           # 웹폰트
.venv/bin/python -I scripts/package_allo.py        # 배포 파일
```

완성된 글꼴은 `build/`에, 배포 파일은 `dist/`에 저장됩니다.

## 수정

| 수정한 파일 | 테스트 |
|---|---|
| `rounding.py` | `qa_rounding.py`, `verify_allo.py --kind all` |
| `extra_glyphs.py`, `extra_space.py` | `verify_parts.py` |
| `extra_layout.py` | `verify_layout.py` |
| `build_web.py` | `build_web.py --check-only` |

README와 `CHANGELOG.md`, `FONTLOG.txt`는 `packaging/`의 원본에서 만들어집니다. 문서를 수정할 때는 `packaging/`의 파일을 고쳐 주세요.

기여한 글꼴 디자인에는 SIL 오픈 폰트 라이선스 1.1이, 그 밖의 파일에는 [MIT](packaging/LICENSE-MIT.txt) 라이선스가 적용됩니다.

---

# Contributing

## Bugs and suggestions

Open an [issue](https://github.com/charlesahn0903/salmungothic/issues/new/choose) with the character, the weight and the app you used. A screenshot helps a lot. Korean and English are both welcome.

The basic design of Hangul follows [Pretendard](https://github.com/orioncactus/pretendard), and that of Latin follows [Allo](https://github.com/joshpuckett/allo). What we change here is how the two fit together: size, weight, height, spacing and roundness.

## Building

You need macOS with Python 3.9, [HarfBuzz](https://github.com/harfbuzz/harfbuzz) and Google Chrome. The commands are listed [above](#빌드). Fonts are written to `build/` and release files to `dist/`. The variable font takes more than four hours.

## Making changes

The table [above](#수정) shows which test to run for each script. The README, `CHANGELOG.md` and `FONTLOG.txt` are generated from `packaging/`, so please edit the files there.

Contributed font designs are licensed under the SIL Open Font License 1.1, and everything else under [MIT](packaging/LICENSE-MIT.txt).
