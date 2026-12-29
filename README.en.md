[한국어](README.md) | **English**

# Salmun

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/charlesahn0903/salmungothic/raw/main/images/type-dark.png">
  <img src="https://github.com/charlesahn0903/salmungothic/raw/main/images/type.png" width="800" alt="Salmun preview">
</picture>

Salmun (삶은고딕) is a rounded sans-serif in which Korean and Latin sit naturally together. It adds the Hangul and Hanja of [Pretendard](https://github.com/orioncactus/pretendard) to the Latin of [Allo](https://github.com/joshpuckett/allo), and matches them in size, weight, height and roundness.

It comes in nine weights with obliques, and as a variable font.

## Download

### [Download the latest version](https://github.com/charlesahn0903/salmungothic/releases/latest)

Shapes and widths may change before version 1.0.0.

## Features

### Korean and Latin in harmony

When you pair a Latin font with a Korean one in `font-family`, their sizes, heights and punctuation rarely line up. Salmun matches all of them within a single font, so there is nothing left to adjust.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/charlesahn0903/salmungothic/raw/main/images/why-dark.png">
  <img src="https://github.com/charlesahn0903/salmungothic/raw/main/images/why.png" width="800" alt="Left: Allo and Pretendard used together. Right: Salmun alone">
</picture>

### Adjustable roundness

The `ROND` axis of the variable font takes corners from sharp to round. It applies to Hangul and Hanja as well as Latin.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/charlesahn0903/salmungothic/raw/main/images/cards-dark.png">
  <img src="https://github.com/charlesahn0903/salmungothic/raw/main/images/cards.png" width="800" alt="A bill set at roundness 0, 50 and 100">
</picture>

### Character set

21,689 characters, including 11,172 Hangul syllables and 7,720 Hanja, along with Latin, Greek, Cyrillic, kana and symbols.

Hanja follow the Korean forms. Old Hangul and vertical writing are not supported, and 291 characters of KS X 1001, such as ㉠, ⑴, ♀ and ☎, are not included.

## Install

Download `Salmun-0.1.0.zip` from the [latest release](https://github.com/charlesahn0903/salmungothic/releases/latest), unzip it and install the fonts in the folder you need. The two have different names, so you can install both.

| Folder | Contents | Font name |
|---|---|---|
| `static` | One font per weight (TTF), for documents and general use | Salmun |
| `variable` | Variable font (TTF), for apps that support it, such as Figma | Salmun VF |

If you need OTF, install the fonts in `Salmun-otf-0.1.0.zip` instead of the `static` folder.

## Web fonts

Download `Salmun-web-0.1.0.zip` from the [latest release](https://github.com/charlesahn0903/salmungothic/releases/latest) and upload the folder of the package you need to your server. The examples below assume `/fonts/`. Salmun is not on npm or a CDN yet.

| Package | Contents | `font-family` |
|---|---|---|
| `salmun` | Variable font (weight, optical size) | `Salmun VF` |
| `salmun-rond` | Variable font (weight, optical size, roundness) | `Salmun VF` |
| `salmun-static` | Static weights | `Salmun` |
| `salmun-oblique` | Obliques | `Salmun`, `Salmun VF` |

Every package is split into subsets, so a page downloads only the parts it needs.

### Variable font

```html
<link rel="stylesheet" href="/fonts/salmun/index.css">
```

```css
body {
  font-family: "Salmun VF", system-ui, sans-serif;
}
```

Optical size follows the font size automatically. To keep the ratio of Latin to Hangul the same at every size, set `font-optical-sizing: none`.

### Roundness

Load `salmun-rond` instead of `salmun`. 0 is sharp, 100 is round, and the default is 50.

```html
<link rel="stylesheet" href="/fonts/salmun-rond/index.css">
```

```css
h1 {
  font-variation-settings: "ROND" 100;
}
```

### Static weights

This is the lightest choice for a page that uses one or two weights. `index.css` covers all nine, or you can load only the ones you need.

```html
<link rel="stylesheet" href="/fonts/salmun-static/400.css">
<link rel="stylesheet" href="/fonts/salmun-static/700.css">
```

```css
body {
  font-family: "Salmun", system-ui, sans-serif;
}
```

### Obliques

Load `index.css` with the static weights, or `variable.css` with the variable font, and they apply to `font-style: italic`.

```html
<link rel="stylesheet" href="/fonts/salmun/index.css">
<link rel="stylesheet" href="/fonts/salmun-oblique/variable.css">
```

The obliques are fixed at optical size 14 and roundness 50.

### Size

This is how much font data one page downloads.

| Package | Preamble of the Korean constitution (433 characters) | Korean README (8,249 characters) |
|---|---|---|
| `salmun-static` (one weight) | 176KB | 384KB |
| `salmun` | 627KB | 1.3MB |
| `salmun-rond` | 1.4MB | 2.9MB |

### Notes

- Set `<html lang="ko">` on Korean pages. Safari needs it to match the height of an ellipsis to Hangul.
- With subsets, kerning and the height of punctuation may not adjust between characters in different files. If a page uses a lot of accented Latin, such as Polish or Vietnamese, load `whole.css`, which holds the whole font, instead of `index.css`. It is 10.9MB for the variable font (25.5MB for `salmun-rond`) and 2.7-3.5MB for each static weight.
- The whole font of `salmun-rond` unpacks to 64MB and may not display in Chrome 144, Samsung Internet 30, Firefox 134 or earlier.
- The `unicode-range` lists in the CSS are based on Google's definitions and are licensed under the [Apache License 2.0](packaging/LICENSE-Apache-2.0.txt).

## Axes

| Axis | Tag | Range | Default |
|---|---|---|---|
| Weight | `wght` | 100-900 | 400 |
| Optical size | `opsz` | 9-32 | 14 |
| Roundness | `ROND` | 0-100 | 50 |

Optical size follows the font size automatically. It does not change the shapes of Hangul or Hanja.

## OpenType features

Typed arrows, tabular figures, fractions, easily confused characters told apart, and more.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/charlesahn0903/salmungothic/raw/main/images/features-dark.png">
  <img src="https://github.com/charlesahn0903/salmungothic/raw/main/images/features.png" width="800" alt="Text before and after applying OpenType features">
</picture>

On the web, turn features on or off with `font-feature-settings`.

```css
.price {
  font-feature-settings: "tnum" 1;
}
```

### Feature list

| Feature | Effect |
|---|---|
| `calt` `rclt` | Contextual alternates (on by default). Punctuation follows the height of its neighbors, and an x between figures, as in `3x4`, becomes ×. |
| `clig` | Typed arrows (on by default). `->`, `=>` and `<->` become →, ⇒ and ↔. |
| `liga` | Ligatures (on by default). tt, ff, tf and ft share a crossbar. |
| `kern` | Kerning (on by default) |
| `cpsp` | Capital spacing |
| `tnum` `pnum` | Tabular figures, proportional figures |
| `frac` `numr` `dnom` | Fractions, numerators, denominators |
| `sups` `subs` `sinf` `ordn` | Superscript, subscript, scientific inferiors, ordinals |
| `case` | Case-sensitive punctuation |
| `zero` `cv02` | Slashed zero |
| `cv05` | Dotted zero |
| `ss01` `ss07` `cv11` | Single-story a |
| `ss02` | Disambiguation: serifed I, tailed l, footed 1 and slashed zero |
| `ss03` | Open 4, 6 and 9 |
| `cv16` `cv17` `cv18` | Open 4, open 6, open 9 |
| `ss04` | $ and ¢ with the stroke only above and below |
| `ss05` | Round dots. The dots of i, periods, commas and quotes stay round even below roundness 50. |
| `ss06` | High legibility |
| `cv01` `cv13` | Footed 1 |
| `cv14` | Flat-flag 1 |
| `cv03` | Tailed l |
| `cv04` `cv08` | Serifed I |
| `cv07` | Alternate ß |
| `cv09` `ss08` | Flat-top 3 |
| `cv10` | G with spur |
| `cv12` `cv15` | Vertically centered ellipsis, vertically centered colon |
| `salt` | Stylistic alternates, such as G with spur and tailed l, all at once |
| `aalt` | Access to all alternates, for picking glyphs in an app |
| `dlig` | Discretionary ligatures. ?! becomes ‽ and ¡¿ becomes ⸘. |
| `ss10` `ss15` | Medium symbols, small symbols |
| `ss11` `ss12` `ss13` `ss14` | Outlined symbols, circle symbols, square symbols, filled symbols |
| `fwid` `pwid` | Full width, proportional width |
| `ccmp` `mark` `mkmk` | Combining marks (on by default) |
| `locl` | Localized forms for Catalan, Romanian, Bulgarian, Serbian and Macedonian. On the web they follow the `lang` attribute. |

### Notes

- Browsers do not apply arrows and ligatures when `letter-spacing` is set.
- In Chrome, x may not become × in text with `letter-spacing` or in figures that follow Hangul. Type × directly in those cases.
- Arrows typed against Latin letters, figures or punctuation, as in `a->b`, are left as they are.
- To turn off the height adjustment of punctuation as well, set `font-feature-settings: "calt" 0, "rclt" 0`. Safari ignores this setting.

### Moving from Pretendard

These features have different numbers.

| Feature | Pretendard | Salmun |
|---|---|---|
| Flat-flag 1 | `cv01` | `cv14` |
| Open 4 | `cv02` `ss02` | `cv16` |
| Open 6 | `cv03` | `cv17` |
| Open 9 | `cv04` | `cv18` |
| Tailed l | `cv05` | `cv03` |
| Open 6 and 9 | `ss01` | `cv17` `cv18` |
| Vertically centered colon | `ss03` | `cv15` |
| Punctuation at Hangul height | `ss05` | Always on |

`ss16` (icons) of Pretendard and the Japanese forms of Pretendard JP (`jp78`, `jp83`, `jp90`, `nlck`) are not supported.

## Credits

| Font | Author | Used for |
|---|---|---|
| [Allo](https://github.com/joshpuckett/allo) 1.2.5 | Josh Puckett | Latin, Cyrillic, figures, punctuation |
| [Inter](https://github.com/rsms/inter) | Rasmus Andersson | Basis of the Latin in Allo and Pretendard |
| [Pretendard](https://github.com/orioncactus/pretendard) 1.3.9 | Kil Hyung-jin | Hangul, kana, Greek, symbols |
| [Pretendard JP](https://github.com/orioncactus/pretendard) 1.3.9 | Kil Hyung-jin | Hanja |
| [Source Han Sans (Noto Sans CJK)](https://github.com/adobe-fonts/source-han-sans) | Adobe, Sandoll Communications | Basis of the Hangul and Hanja in Pretendard |
| [M PLUS 1p](https://github.com/coz-m/MPLUS_FONTS) | Coji Morishita | Basis of the kana in Pretendard |

Salmun is an unofficial font based on the fonts above and is not affiliated with their authors. See [FONTLOG.txt](FONTLOG.txt) for what was changed.

## License

Salmun is released under the [SIL Open Font License 1.1](OFL.txt). You may use, modify and redistribute it, including commercially, but not sell it by itself. If you distribute a modified version, use the same license, keep every copyright notice in [OFL.txt](OFL.txt), and do not use the names Pretendard, Pretendard JP or Source.

The build scripts and documents are licensed under [MIT](packaging/LICENSE-MIT.txt).

## Feedback

Please report bugs and suggestions in [Issues](https://github.com/charlesahn0903/salmungothic/issues). To build or modify the font yourself, see [CONTRIBUTING.md](CONTRIBUTING.md).
