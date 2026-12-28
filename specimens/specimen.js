// 시험 페이지 공용 도우미. scripts/build_specimens.py가 각 틀의 공용 JS 자리 표시에 넣는다.
function h(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "style") e.style.cssText = v;
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (v !== null && v !== undefined && v !== false) e.setAttribute(k, v === true ? "" : v);
  }
  for (const k of kids.flat()) if (k !== null && k !== undefined) e.append(k);
  return e;
}
// 조절 막대 하나: 이름표·막대·값. onInput(값)을 부른다.
function makeSlider(label, min, max, step, value, onInput, extra) {
  const out = h("output", {}, String(value));
  const input = h("input", { type: "range", min, max, step, value, "aria-label": label,
    oninput: (e) => { out.textContent = e.target.value; onInput(+e.target.value); } });
  return { el: h("div", { class: "ctl" }, h("label", {}, label), input, out, extra || null), input, out };
}
