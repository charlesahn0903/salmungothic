**한국어** | [English](#english)

# {{PACKAGE}}

한글과 라틴 문자가 자연스럽게 어울리는 둥근 고딕, [{{KOREAN}}({{FAMILY}})]({{URL}})의 웹폰트 패키지입니다.

| 패키지 | 내용 | `font-family` |
|---|---|---|
| `{{NPM}}` | 가변 글꼴(굵기, 옵티컬 사이즈) | `{{VF}}` |
| `{{NPM}}-rond` | 가변 글꼴(굵기, 옵티컬 사이즈, 둥글기) | `{{VF}}` |
| `{{NPM}}-static` | 굵기별 글꼴 | `{{FAMILY}}` |
| `{{NPM}}-oblique` | 기울임꼴 | `{{FAMILY}}`, `{{VF}}` |

## 사용 방법

[host] 이 폴더를 서버의 `/fonts/`에 올리고 아래 코드를 추가하세요.
[oblique] 
[oblique] 기울임꼴만 들어 있으므로 굵기별 글꼴이나 가변 글꼴과 함께 사용하세요. 가변 글꼴과 함께 사용할 때는 `index.css` 대신 `variable.css`를 불러옵니다.

```html
[fixed rond static] <link rel="stylesheet" href="{{CDN}}{{PACKAGE}}{{PIN}}/index.css">
[oblique] <link rel="stylesheet" href="{{CDN}}{{NPM}}-static{{PIN}}/index.css">
[oblique] <link rel="stylesheet" href="{{CDN}}{{PACKAGE}}{{PIN}}/index.css">
```

```css
body {
  font-family: "{{USED}}", system-ui, sans-serif;
}
```

| 파일 | 내용 |
|---|---|
| `index.css` | 다이나믹 서브셋. 페이지에 필요한 부분만 내려받습니다. |
| `whole.css` | 전체 글꼴 |
[static oblique] | `100.css` … `900.css` | 한 가지 굵기의 다이나믹 서브셋 |
[static oblique] | `subset.css` | 자주 쓰는 한글 {{SYLLABLES}}자와 라틴 문자, 그리스 문자, 키릴 문자, 기호를 담은 서브셋. 한자와 가나는 들어 있지 않습니다. |
[oblique] | `variable.css` | 가변 글꼴과 함께 사용하는 기울임꼴 |

- 한국어 페이지에는 `<html lang="ko">`를 지정하세요. Safari에서 말줄임표의 높이를 한글에 맞추는 데 필요합니다.
- 영문만 사용하는 곳에서 문장 부호를 라틴 문자 높이에 두려면 `font-feature-settings: "ss20" 1`을 지정하세요.
[npm] - 주소의 버전은 고정해서 사용하세요. 버전이 섞이면 글자 모양이 서로 다를 수 있습니다.
[rond] - 둥글기는 `font-variation-settings: "ROND" 100`처럼 0부터 100까지 지정하며, 기본값은 50입니다.
[fixed] - 둥글기는 50으로 고정되어 있습니다. 조절하려면 `{{NPM}}-rond`를 사용하세요.
[fixed rond] - 옵티컬 사이즈는 글자 크기에 따라 자동으로 적용됩니다. 끄려면 `font-optical-sizing: none`을 지정하세요.
[fixed rond] - 기울임꼴을 사용하려면 `{{NPM}}-oblique`의 `variable.css`를 함께 불러오세요.
[static] - 기울임꼴을 사용하려면 `{{NPM}}-oblique`의 `index.css`를 함께 불러오세요.
[oblique] - 옵티컬 사이즈는 14, 둥글기는 50으로 고정되어 있습니다.
[big] - `whole.css`의 글꼴은 압축을 풀면 {{UNPACKED}}입니다. Chrome 144, 삼성 인터넷 30, Firefox 134 이하에서는 표시되지 않을 수 있습니다.
[fixed rond] - Next.js의 `next/font/local`에는 `files/{{FILE}}.woff2`를 사용하세요.
[static oblique] - Next.js의 `next/font/local`에는 `files/{{FILE}}.woff2`나 서브셋인 `files/{{FILE}}-subset.woff2`를 사용하세요.

## 라이선스

{{TERMS}}

---

## English

The web font package of [{{FAMILY}}]({{URL}}), a rounded sans-serif in which Korean and Latin sit naturally together.

| Package | Contents | `font-family` |
|---|---|---|
| `{{NPM}}` | Variable font (weight, optical size) | `{{VF}}` |
| `{{NPM}}-rond` | Variable font (weight, optical size, roundness) | `{{VF}}` |
| `{{NPM}}-static` | Static weights | `{{FAMILY}}` |
| `{{NPM}}-oblique` | Obliques | `{{FAMILY}}`, `{{VF}}` |

[host] Upload this folder to `/fonts/` on your server and add the code [above](#사용-방법).
[npm] Add the code [above](#사용-방법).
[oblique] 
[oblique] This package holds only the obliques, so use it with the static weights or the variable font. With the variable font, load `variable.css` instead of `index.css`.

| File | Contents |
|---|---|
| `index.css` | Subsets. A page downloads only the parts it needs. |
| `whole.css` | The whole font |
[static oblique] | `100.css` … `900.css` | Subsets of a single weight |
[static oblique] | `subset.css` | A subset with {{SYLLABLES}} common Hangul syllables, Latin, Greek, Cyrillic and symbols, without Hanja and kana |
[oblique] | `variable.css` | Obliques for use with the variable font |

- Set `<html lang="ko">` on Korean pages. Safari needs it to match the height of an ellipsis to Hangul.
- For text in English only, `font-feature-settings: "ss20" 1` puts punctuation at Latin height.
[npm] - Pin the version in the URL. Mixing versions can give characters different shapes.
[rond] - Set the roundness from 0 to 100, as in `font-variation-settings: "ROND" 100`. The default is 50.
[fixed] - Roundness is fixed at 50. To change it, use `{{NPM}}-rond`.
[fixed rond] - Optical size follows the font size automatically. To turn it off, set `font-optical-sizing: none`.
[fixed rond] - For obliques, also load `variable.css` of `{{NPM}}-oblique`.
[static] - For obliques, also load `index.css` of `{{NPM}}-oblique`.
[oblique] - The obliques are fixed at optical size 14 and roundness 50.
[big] - The font of `whole.css` unpacks to {{UNPACKED}} and may not display in Chrome 144, Samsung Internet 30, Firefox 134 or earlier.
[fixed rond] - With `next/font/local` of Next.js, use `files/{{FILE}}.woff2`.
[static oblique] - With `next/font/local` of Next.js, use `files/{{FILE}}.woff2`, or the subset `files/{{FILE}}-subset.woff2`.

## License

{{TERMS_EN}}

{{FAMILY}} is based on the fonts below and is not affiliated with their authors.

{{ORIGINS_EN}}

{{NOTICES}}

{{CREDIT}} The full text is in `LICENSE-Apache-2.0.txt`.
