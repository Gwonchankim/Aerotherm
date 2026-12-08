// Draws the three charts of the "Test data" section as inline SVG and writes them into
// site/product.html and site/ko/product.html, between <!-- chart:NAME:start --> and <!-- chart:NAME:end -->.
// Run from the repository root:  node design-claude/source/evidence-charts.js
//
// THE AEROTHERM AND COMPARISON-SPECIMEN SERIES BELOW ARE TEMPORARY, MADE-UP VALUES.
// Replace them with measured data, run the script again, and remove the ph--temp marks in the HTML.
// The still-air series is the textbook conductivity of air at atmospheric pressure.
'use strict';
const fs = require('fs');
const path = require('path');

const BLUE = '#438CCB', ORANGE = '#D95F1B', GRAY = '#7894A6';
const GRID = '#DFE8EE', AXIS = '#CFDDE6';

const rise = (t0, d, tau) => (t) => Math.round(t0 + d * (1 - Math.exp(-t / tau)));
const minutes = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10];

const CHARTS = {
  hotplate: {
    x: { min: 0, max: 10, ticks: [0, 2, 4, 6, 8, 10] },
    y: { min: 0, max: 400, ticks: [0, 100, 200, 300, 400] },
    fx: (v) => v, fy: (v) => String(v),
    unit: { en: ['min', '°C'], ko: ['분', '°C'] },
    axis: { en: 'Time on the 600 °C hot plate, minutes', ko: '600 °C 열판 위 경과 시간, 분' },
    series: [
      { key: 'without', color: ORANGE, pts: minutes.map((t) => [t, rise(25, 285, 1.8)(t)]), mark: 2 },
      { key: 'aero', color: BLUE, pts: minutes.map((t) => [t, rise(25, 157, 2.2)(t)]), mark: 2 },
    ],
  },
  conductivity: {
    x: { min: 0, max: 800, ticks: [0, 200, 400, 600, 800] },
    y: { min: 0, max: 0.08, ticks: [0, 0.02, 0.04, 0.06, 0.08] },
    fx: (v) => v, fy: (v) => v.toFixed(3),
    unit: { en: ['°C', 'W/m·K'], ko: ['°C', 'W/m·K'] },
    axis: { en: 'Mean temperature, °C', ko: '평균 온도, °C' },
    series: [
      { key: 'air', color: GRAY, dash: '5 4', pts: [[25, 0.026], [200, 0.039], [400, 0.052], [600, 0.062], [800, 0.071]], mark: 1 },
      { key: 'without', color: ORANGE, pts: [[25, 0.021], [200, 0.027], [400, 0.037], [600, 0.050], [800, 0.066]], mark: 1 },
      { key: 'aero', color: BLUE, pts: [[25, 0.020], [200, 0.024], [400, 0.030], [600, 0.037], [800, 0.045]], mark: 1 },
    ],
  },
  compression: {
    x: { min: 0, max: 40, ticks: [0, 10, 20, 30, 40] },
    y: { min: 0, max: 2, ticks: [0, 0.5, 1, 1.5, 2] },
    fx: (v) => v, fy: (v) => v.toFixed(2),
    unit: { en: ['%', 'MPa'], ko: ['%', 'MPa'] },
    axis: { en: 'Compression, % of thickness', ko: '압축률, 두께 대비 %' },
    series: [
      { key: 'aero', color: BLUE, pts: [[0, 0], [5, 0.05], [10, 0.15], [15, 0.32], [20, 0.55], [25, 0.85], [30, 1.25], [35, 1.75]], mark: 1 },
    ],
  },
};

const NAMES = {
  en: { aero: 'AeroTherm™', without: 'Comparison specimen', air: 'Still air' },
  ko: { aero: 'AeroTherm™', without: '비교 시편', air: '정지 공기' },
};
// In the legend and the table head "AeroTherm™" is the word-mark image, as in the pages' running text (tail is
// what must stay on its line with it); the point titles inside the SVG stay text.
const ASSETS = { en: 'assets/', ko: '../assets/' };
const shown = (lang, key, tail = '') => (key !== 'aero' ? NAMES[lang][key] + tail
  : `<span class="nobr"><img class="wordmark" src="${ASSETS[lang]}img/aerotherm-tm.webp" width="672" height="104" alt="AeroTherm™">${tail}</span>`);
const SHOW = { en: 'Show the values as a table', ko: '값을 표로 보기' };

const W = 400, H = 266, L = 46, R = 14, T = 28, B = 44;
const f = (n) => n.toFixed(1);
const tick = (c, t) => (t === 0 ? '0' : c.fy(t).replace(/(\.\d*?)0+$/, '$1').replace(/\.$/, ''));

function draw(name, lang) {
  const c = CHARTS[name];
  const px = (v) => L + (v - c.x.min) / (c.x.max - c.x.min) * (W - L - R);
  const py = (v) => H - B - (v - c.y.min) / (c.y.max - c.y.min) * (H - T - B);
  let s = `<svg class="chart__svg" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="chart-${name}-title" aria-describedby="chart-${name}-note">`;
  s += `<text x="0" y="12">${c.unit[lang][1]}</text>`;
  for (const t of c.y.ticks) {
    s += `<path d="M${L} ${f(py(t))}H${W - R}" stroke="${t === c.y.min ? AXIS : GRID}" stroke-width="1"/>`;
    s += `<text x="${L - 8}" y="${f(py(t) + 4)}" text-anchor="end">${tick(c, t)}</text>`;
  }
  for (const t of c.x.ticks) s += `<text x="${f(px(t))}" y="${H - B + 18}" text-anchor="middle">${c.fx(t)}</text>`;
  s += `<text x="${f((L + W - R) / 2)}" y="${H - 6}" text-anchor="middle">${c.axis[lang]}</text>`;
  for (const se of c.series) {
    const d = se.pts.map((p, i) => (i ? 'L' : 'M') + f(px(p[0])) + ' ' + f(py(p[1]))).join('');
    s += `<path d="${d}" fill="none" stroke="${se.color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"${se.dash ? ` stroke-dasharray="${se.dash}"` : ''}/>`;
  }
  for (const se of c.series) {
    se.pts.forEach((p, i) => {
      if (i % se.mark) return;
      const x = f(px(p[0])), y = f(py(p[1]));
      if (!se.dash) s += `<circle cx="${x}" cy="${y}" r="4" fill="${se.color}" stroke="#fff" stroke-width="2"/>`;
      s += `<circle cx="${x}" cy="${y}" r="11" fill="transparent"><title>${NAMES[lang][se.key]}: ${c.fx(p[0])} ${c.unit[lang][0]}, ${c.fy(p[1])} ${c.unit[lang][1]}</title></circle>`;
    });
  }
  return s + '</svg>';
}

function table(name, lang) {
  const c = CHARTS[name];
  const order = c.series.slice().reverse();
  const xs = [...new Set(c.series.flatMap((se) => se.pts.map((p) => p[0])))].filter((x) => name !== 'hotplate' || x % 2 === 0);
  const head = [c.axis[lang]].concat(order.map((se) => `${shown(lang, se.key, ',')} ${c.unit[lang][1]}`));
  let s = `<table class="chart__table"><thead><tr>${head.map((h) => `<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>`;
  for (const x of xs) {
    s += `<tr><th scope="row">${c.fx(x)}</th>` + order.map((se) => {
      const p = se.pts.find((q) => q[0] === x);
      return `<td>${p ? c.fy(p[1]) : ''}</td>`;
    }).join('') + '</tr>';
  }
  return s + '</tbody></table>';
}

function legend(name, lang) {
  const c = CHARTS[name];
  if (c.series.length < 2) return '';
  return '<ul class="chart__legend">' + c.series.slice().reverse().map((se) =>
    `<li><span class="chart__key${se.dash ? ' is-dashed' : ''}" style="--key:${se.color}"></span>${shown(lang, se.key)}</li>`).join('') + '</ul>';
}

for (const [file, lang] of [['site/product.html', 'en'], ['site/ko/product.html', 'ko']]) {
  const p = path.join(__dirname, '..', '..', file);
  let html = fs.readFileSync(p, 'utf8');
  for (const name of Object.keys(CHARTS)) {
    const a = `<!-- chart:${name}:start -->`, b = `<!-- chart:${name}:end -->`;
    const i = html.indexOf(a), j = html.indexOf(b);
    if (i < 0 || j < 0) throw new Error(`${file}: markers for ${name} not found`);
    const block = `\n${legend(name, lang)}\n${draw(name, lang)}\n<details class="chart__details"><summary>${SHOW[lang]}</summary>${table(name, lang)}</details>\n`;
    html = html.slice(0, i + a.length) + block + html.slice(j);
  }
  // The blocks above are written with LF; a page that uses CRLF keeps CRLF on every line.
  fs.writeFileSync(p, html.includes('\r\n') ? html.replace(/\r?\n/g, '\r\n') : html);
  console.log('wrote', file);
}
