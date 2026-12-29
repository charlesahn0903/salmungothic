**한국어** | [English](README.en.md)

# 삶은고딕

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/charlesahn0903/salmungothic/raw/main/images/type-dark.png">
  <img src="https://github.com/charlesahn0903/salmungothic/raw/main/images/type.png" width="800" alt="삶은고딕 미리보기">
</picture>

삶은고딕(Salmun)은 한글과 라틴 문자가 자연스럽게 어울리는 둥근 고딕입니다. [Allo](https://github.com/joshpuckett/allo)의 라틴 문자에 [Pretendard](https://github.com/orioncactus/pretendard)의 한글과 한자를 더하고, 크기와 굵기, 높이, 모서리의 둥글기를 하나로 맞췄습니다.

9가지 굵기와 기울임꼴을 지원하며, 가변 글꼴로도 제공합니다.

## 다운로드

### [최신 버전 다운로드](https://github.com/charlesahn0903/salmungothic/releases/latest)

정식 버전(1.0.0) 전까지 글자의 모양과 폭이 바뀔 수 있습니다.

## 특징

### 한글과 라틴 문자의 조화

라틴 글꼴과 한글 글꼴을 `font-family`로 함께 사용하면 글자의 크기와 높이, 문장 부호의 위치가 어긋나기 쉽습니다. 삶은고딕은 하나의 글꼴 안에서 이를 모두 맞췄기 때문에 따로 보정하지 않아도 됩니다.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/charlesahn0903/salmungothic/raw/main/images/why-dark.png">
  <img src="https://github.com/charlesahn0903/salmungothic/raw/main/images/why.png" width="800" alt="왼쪽은 Allo와 Pretendard를 함께 사용한 글, 오른쪽은 삶은고딕만 사용한 글">
</picture>

### 둥글기 조절

가변 글꼴의 `ROND` 축으로 모서리를 각지게 하거나 둥글게 할 수 있습니다. 라틴 문자뿐만 아니라 한글과 한자에도 함께 적용됩니다.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/charlesahn0903/salmungothic/raw/main/images/cards-dark.png">
  <img src="https://github.com/charlesahn0903/salmungothic/raw/main/images/cards.png" width="800" alt="둥글기 0, 50, 100을 적용한 요금 안내 카드">
</picture>

### 지원 문자

한글 11,172자와 한자 7,720자를 포함해 모두 21,689자를 지원합니다. 라틴 문자, 그리스 문자, 키릴 문자, 가나와 여러 기호가 들어 있습니다.

한자는 한국 자형을 기준으로 합니다. 옛한글과 세로쓰기는 지원하지 않으며, KS X 1001의 글자 가운데 ㉠, ⑴, ♀, ☎ 등 291자는 들어 있지 않습니다.

## 설치

[최신 릴리스](https://github.com/charlesahn0903/salmungothic/releases/latest)에서 `Salmun-0.1.0.zip`을 내려받아 압축을 풀고, 사용할 폴더의 글꼴을 설치하세요. 두 글꼴은 이름이 달라 함께 설치할 수 있습니다.

| 폴더 | 내용 | 글꼴 이름 |
|---|---|---|
| `static` | 굵기별 글꼴(TTF). 문서 작성 등 일반적인 용도에 적합합니다. | 삶은고딕(Salmun) |
| `variable` | 가변 글꼴(TTF). Figma처럼 가변 글꼴을 지원하는 앱에 적합합니다. | 삶은고딕 VF(Salmun VF) |

OTF가 필요하면 `static` 폴더 대신 `Salmun-otf-0.1.0.zip`의 글꼴을 설치하세요.

## 웹폰트

[최신 릴리스](https://github.com/charlesahn0903/salmungothic/releases/latest)에서 `Salmun-web-0.1.0.zip`을 내려받아 사용할 패키지의 폴더를 서버에 올리세요. 아래 예시는 `/fonts/`에 올린 경우입니다. npm과 CDN은 아직 지원하지 않습니다.

| 패키지 | 내용 | `font-family` |
|---|---|---|
| `salmun` | 가변 글꼴(굵기, 옵티컬 사이즈) | `Salmun VF` |
| `salmun-rond` | 가변 글꼴(굵기, 옵티컬 사이즈, 둥글기) | `Salmun VF` |
| `salmun-static` | 굵기별 글꼴 | `Salmun` |
| `salmun-oblique` | 기울임꼴 | `Salmun`, `Salmun VF` |

모든 패키지에 다이나믹 서브셋을 적용해 페이지에 필요한 부분만 내려받습니다.

### 가변 글꼴

```html
<link rel="stylesheet" href="/fonts/salmun/index.css">
```

```css
body {
  font-family: "Salmun VF", system-ui, sans-serif;
}
```

옵티컬 사이즈는 글자 크기에 따라 자동으로 적용됩니다. 모든 크기에서 라틴 문자와 한글의 비율을 같게 유지하려면 `font-optical-sizing: none`을 지정하세요.

### 둥글기

`salmun` 대신 `salmun-rond`를 불러오세요. 0에 가까울수록 각지고 100에 가까울수록 둥글며, 기본값은 50입니다.

```html
<link rel="stylesheet" href="/fonts/salmun-rond/index.css">
```

```css
h1 {
  font-variation-settings: "ROND" 100;
}
```

### 굵기별 글꼴

한두 가지 굵기만 사용한다면 용량이 가장 작습니다. `index.css`는 9가지 굵기를 모두 포함하며, 필요한 굵기만 불러올 수도 있습니다.

```html
<link rel="stylesheet" href="/fonts/salmun-static/400.css">
<link rel="stylesheet" href="/fonts/salmun-static/700.css">
```

```css
body {
  font-family: "Salmun", system-ui, sans-serif;
}
```

### 기울임꼴

굵기별 글꼴에는 `index.css`를, 가변 글꼴에는 `variable.css`를 함께 불러오면 `font-style: italic`에 적용됩니다.

```html
<link rel="stylesheet" href="/fonts/salmun/index.css">
<link rel="stylesheet" href="/fonts/salmun-oblique/variable.css">
```

기울임꼴의 옵티컬 사이즈는 14, 둥글기는 50으로 고정되어 있습니다.

### 용량

페이지를 표시할 때 내려받는 글꼴의 용량입니다.

| 패키지 | 대한민국헌법 전문(433자) | README(8,249자) |
|---|---|---|
| `salmun-static`(굵기 1개) | 176KB | 384KB |
| `salmun` | 627KB | 1.3MB |
| `salmun-rond` | 1.4MB | 2.9MB |

### 참고 사항

- 한국어 페이지에는 `<html lang="ko">`를 지정하세요. Safari에서 말줄임표의 높이를 한글에 맞추는 데 필요합니다.
- 다이나믹 서브셋에서는 서로 다른 파일에 있는 글자 사이에 커닝과 문장 부호의 높이 맞춤이 적용되지 않을 수 있습니다. 폴란드어나 베트남어처럼 부호가 붙은 라틴 문자를 많이 사용한다면 `index.css` 대신 전체 글꼴을 담은 `whole.css`를 사용하세요. 용량은 가변 글꼴이 10.9MB(`salmun-rond`는 25.5MB), 굵기별 글꼴이 하나에 2.7-3.5MB입니다.
- `salmun-rond`의 전체 글꼴은 압축을 풀면 64MB입니다. Chrome 144, 삼성 인터넷 30, Firefox 134 이하에서는 표시되지 않을 수 있습니다.
- CSS의 `unicode-range` 목록은 Google의 정의를 바탕으로 만들어 [Apache License 2.0](packaging/LICENSE-Apache-2.0.txt)을 적용합니다.

## 가변 축

| 축 | 태그 | 범위 | 기본값 |
|---|---|---|---|
| 굵기(Weight) | `wght` | 100-900 | 400 |
| 옵티컬 사이즈(Optical Size) | `opsz` | 9-32 | 14 |
| 둥글기(Roundness) | `ROND` | 0-100 | 50 |

옵티컬 사이즈는 글자 크기에 따라 자동으로 바뀌며, 한글과 한자의 모양에는 영향을 주지 않습니다.

## OpenType 기능

화살표 합자, 고정폭 숫자, 분수, 혼동하기 쉬운 글자의 구분 등을 지원합니다.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/charlesahn0903/salmungothic/raw/main/images/features-dark.png">
  <img src="https://github.com/charlesahn0903/salmungothic/raw/main/images/features.png" width="800" alt="OpenType 기능을 적용하기 전과 후">
</picture>

웹에서는 `font-feature-settings`로 기능을 켜거나 끕니다.

```css
.price {
  font-feature-settings: "tnum" 1;
}
```

### 기능 목록

| 기능 | 설명 |
|---|---|
| `calt` `rclt` | 문맥 대체(기본 적용). 문장 부호의 높이를 앞뒤 글자에 맞추고, `3x4`처럼 숫자 사이에 쓴 x를 ×로 바꿉니다. |
| `clig` | 화살표 합자(기본 적용). `->`, `=>`, `<->`를 →, ⇒, ↔로 바꿉니다. |
| `liga` | 합자(기본 적용). tt, ff, tf, ft의 가로획을 잇습니다. |
| `kern` | 커닝(기본 적용) |
| `cpsp` | 대문자 자간 |
| `tnum` `pnum` | 고정폭 숫자, 비례폭 숫자 |
| `frac` `numr` `dnom` | 분수, 분자, 분모 |
| `sups` `subs` `sinf` `ordn` | 위 첨자, 아래 첨자, 화학식 아래 첨자, 서수 |
| `case` | 대문자에 맞춘 문장 부호 |
| `zero` `cv02` | 슬래시 0 |
| `cv05` | 점 0 |
| `ss01` `ss07` `cv11` | 단층 구조 a |
| `ss02` | 글자 구분. 세리프가 있는 I와 1, 꼬리가 있는 l, 슬래시 0을 적용합니다. |
| `ss03` | 열린 4, 6, 9 |
| `cv16` `cv17` `cv18` | 열린 4, 열린 6, 열린 9 |
| `ss04` | 세로획이 위아래에만 있는 $, ¢ |
| `ss05` | 둥근 점. 둥글기가 50보다 낮아도 i의 점과 마침표, 쉼표, 따옴표를 둥글게 유지합니다. |
| `ss06` | 가독성 향상 |
| `cv01` `cv13` | 세리프가 있는 1 |
| `cv14` | 윗획이 평평한 1 |
| `cv03` | 꼬리가 있는 l |
| `cv04` `cv08` | 세리프가 있는 I |
| `cv07` | 대체 ß |
| `cv09` `ss08` | 윗부분이 평평한 3 |
| `cv10` | 스퍼가 있는 G |
| `cv12` `cv15` | 가운데 높이의 말줄임표, 가운데 높이의 쌍점 |
| `salt` | 모양 대체. 스퍼가 있는 G, 꼬리가 있는 l 등을 한꺼번에 적용합니다. |
| `aalt` | 전체 대체 자형. 앱의 글리프 목록에서 선택할 때 사용합니다. |
| `dlig` | 임의 합자. ?!를 ‽로, ¡¿를 ⸘로 바꿉니다. |
| `ss10` `ss15` | 중간 크기 기호, 작은 크기 기호 |
| `ss11` `ss12` `ss13` `ss14` | 테두리 기호, 원형 기호, 사각형 기호, 채운 기호 |
| `fwid` `pwid` | 전각, 비례폭 |
| `ccmp` `mark` `mkmk` | 결합 문자(기본 적용) |
| `locl` | 언어별 자형. 카탈루냐어, 루마니아어, 불가리아어, 세르비아어, 마케도니아어를 지원하며 웹에서는 `lang` 속성에 따라 적용됩니다. |

### 참고 사항

- `letter-spacing`을 지정하면 브라우저가 화살표와 합자를 적용하지 않습니다.
- Chrome에서는 자간을 지정한 글이나 한글 뒤에 이어지는 숫자에서 x가 ×로 바뀌지 않을 수 있습니다. 이럴 때는 ×를 직접 입력하세요.
- `a->b`처럼 라틴 문자나 숫자, 문장 부호에 붙여 쓴 화살표는 바뀌지 않습니다.
- 문장 부호의 높이 맞춤까지 끄려면 `font-feature-settings: "calt" 0, "rclt" 0`을 지정하세요. Safari에서는 적용되지 않습니다.

### Pretendard에서 전환하기

다음 기능은 번호가 다릅니다.

| 기능 | Pretendard | Salmun |
|---|---|---|
| 윗획이 평평한 1 | `cv01` | `cv14` |
| 열린 4 | `cv02` `ss02` | `cv16` |
| 열린 6 | `cv03` | `cv17` |
| 열린 9 | `cv04` | `cv18` |
| 꼬리가 있는 l | `cv05` | `cv03` |
| 열린 6, 9 | `ss01` | `cv17` `cv18` |
| 가운데 높이의 쌍점 | `ss03` | `cv15` |
| 한글에 맞춘 문장 부호 | `ss05` | 항상 적용 |

Pretendard의 `ss16`(아이콘)과 Pretendard JP의 일본 자형 기능(`jp78`, `jp83`, `jp90`, `nlck`)은 지원하지 않습니다.

## 크레딧

| 글꼴 | 저작자 | 사용한 부분 |
|---|---|---|
| [Allo](https://github.com/joshpuckett/allo) 1.2.5 | Josh Puckett | 라틴 문자, 키릴 문자, 숫자, 문장 부호 |
| [Inter](https://github.com/rsms/inter) | Rasmus Andersson | Allo와 Pretendard의 라틴 문자 바탕 |
| [Pretendard](https://github.com/orioncactus/pretendard) 1.3.9 | 길형진 | 한글, 가나, 그리스 문자, 기호 |
| [Pretendard JP](https://github.com/orioncactus/pretendard) 1.3.9 | 길형진 | 한자 |
| [본고딕(Source Han Sans)](https://github.com/adobe-fonts/source-han-sans) | Adobe, 산돌 | Pretendard의 한글과 한자 바탕 |
| [M PLUS 1p](https://github.com/coz-m/MPLUS_FONTS) | Coji Morishita | Pretendard의 가나 바탕 |

삶은고딕은 위 글꼴을 바탕으로 만든 비공식 글꼴이며, 원저작자와는 관련이 없습니다. 자세한 변경 내용은 [FONTLOG.txt](FONTLOG.txt)에 있습니다.

## 라이선스

삶은고딕은 [SIL 오픈 폰트 라이선스 1.1](OFL.txt)로 배포합니다. 글꼴 단독 판매를 제외한 상업적 이용과 수정, 재배포가 가능합니다. 수정한 글꼴을 배포할 때는 같은 라이선스를 적용하고 [OFL.txt](OFL.txt)의 저작권 표시를 모두 유지해야 하며, 글꼴 이름에 Pretendard, Pretendard JP, Source를 사용할 수 없습니다.

빌드 스크립트와 문서에는 [MIT](packaging/LICENSE-MIT.txt) 라이선스를 적용합니다.

## 의견 나누기

버그나 개선 의견은 [Issues](https://github.com/charlesahn0903/salmungothic/issues)에 남겨 주세요. 직접 빌드하거나 수정하는 방법은 [CONTRIBUTING.md](CONTRIBUTING.md)에 있습니다.
