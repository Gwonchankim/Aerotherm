// Draws the chart of the HCS test (back-side temperature over time) as inline SVG, with its legend and a table of
// the values, and writes it into site/product.html (Korean) and site/en/product.html between <!-- chart:hcs:start --> and
// <!-- chart:hcs:end -->. Run from the repository root:  node design-claude/source/hcs-chart.js
//
// The data is design-claude/data/hcs-backside-temp-1s.csv, as the owner supplied it: one reading a second
// (seconds, 1st test in °C, re-heat test in °C). Both series are measured values.
'use strict';
const fs = require('fs');
const path = require('path');

const BLUE = '#438CCB', ORANGE = '#D95F1B', GRAY = '#7894A6', NAVY = '#102A43';
const GRID = '#DFE8EE', AXIS = '#CFDDE6';

const rows = fs.readFileSync(path.join(__dirname, '..', 'data', 'hcs-backside-temp-1s.csv'), 'utf8')
  .replace(/^\uFEFF/, '').trim().split(/\r?\n/).slice(1)
  .map((l) => l.split(',').map((v) => (v.trim() === '' ? null : Number(v))));
const column = (c) => rows.filter((r) => r[c] !== null).map((r) => [r[0], r[c]]);
const first = column(1), again = column(2);
const at = (pts, sec) => pts.find((p) => p[0] === sec)[1];
// The path takes every second reading and the last one; the marks and the tables use the exact readings.
const thin = (pts) => pts.filter((p, i) => p[0] % 2 === 0 || i === pts.length - 1);

const TEXT = {
  en: { first: '1st test (new specimen)', again: 'Re-heat test (same specimen)', y: 'Back-side temperature, °C',
        x: 'Elapsed time, min', min: 'min', lim2: '2-min limit ≤ 100 °C', lim10: '10-min limit ≤ 145 °C',
        show: 'Show the values as a table' },
  ko: { first: '1차 시험 (새 시편)', again: '재가열 시험 (같은 시편)', y: '배면 온도, °C',
        x: '경과 시간, 분', min: '분', lim2: '2분 기준 100 °C 이하', lim10: '10분 기준 145 °C 이하',
        show: '값을 표로 보기' },
};

const W = 400, H = 266, L = 46, R = 14, T = 28, B = 44;
const XMAX = Math.max(first[first.length - 1][0], again[again.length - 1][0]) / 60;   // minutes
const YMAX = 160;
const px = (min) => L + (min / XMAX) * (W - L - R);
const py = (v) => H - B - (v / YMAX) * (H - T - B);
const f = (n) => n.toFixed(1);
const deg = (v) => v.toFixed(1);

function draw(lang) {
  const t = TEXT[lang];
  let s = `<svg class="chart__svg" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="chart-hcs-title" aria-describedby="chart-hcs-note">`;
  s += `<text x="0" y="12">${t.y}</text>`;
  for (const v of [0, 40, 80, 120, 160]) {
    s += `<path d="M${L} ${f(py(v))}H${W - R}" stroke="${v === 0 ? AXIS : GRID}" stroke-width="1"/>`;
    s += `<text x="${L - 8}" y="${f(py(v) + 4)}" text-anchor="end">${v}</text>`;
  }
  for (const m of [0, 2, 4, 6, 8, 10]) s += `<text x="${f(px(m))}" y="${H - B + 18}" text-anchor="middle">${m}</text>`;
  s += `<text x="${f((L + W - R) / 2)}" y="${H - 6}" text-anchor="middle">${t.x}</text>`;
  // the two limits: 100 °C at 2 minutes, 145 °C at 10 minutes
  for (const [m, v, label] of [[2, 100, t.lim2], [10, 145, t.lim10]]) {
    s += `<path d="M${L} ${f(py(v))}H${f(px(m))}" fill="none" stroke="${GRAY}" stroke-width="1.5" stroke-dasharray="5 4"/>`;
    s += `<path d="M${f(px(m))} ${f(py(v))}V${f(py(0))}" stroke="${GRID}" stroke-width="1"/>`;
    s += `<text x="${L + 4}" y="${f(py(v) - 6)}">${label}</text>`;
  }
  for (const [pts, color] of [[first, BLUE], [again, ORANGE]]) {
    const d = thin(pts).map((p, i) => (i ? 'L' : 'M') + f(px(p[0] / 60)) + ' ' + f(py(p[1]))).join('');
    s += `<path d="${d}" fill="none" stroke="${color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;
  }
  // marks and value labels at 2 and 10 minutes
  const lab = (x, y, anchor, text) => `<text x="${f(x)}" y="${f(y)}" text-anchor="${anchor}" style="fill:${NAVY};font-weight:500">${text}</text>`;
  for (const sec of [120, 600]) {
    for (const [pts, color] of [[first, BLUE], [again, ORANGE]]) {
      s += `<circle cx="${f(px(sec / 60))}" cy="${f(py(at(pts, sec)))}" r="4" fill="${color}" stroke="#fff" stroke-width="2"/>`;
    }
  }
  s += lab(px(2) - 8, py(at(again, 120)) - 9, 'end', `${deg(at(again, 120))} °C`);
  s += lab(px(2) + 8, py(at(first, 120)) + 17, 'start', `${deg(at(first, 120))} °C`);
  s += lab(px(10) + 2, py(at(again, 600)) - 9, 'end', `${deg(at(again, 600))} °C`);
  s += lab(px(10) + 2, py(at(first, 600)) + 19, 'end', `${deg(at(first, 600))} °C`);
  // hover titles, one a minute
  for (let m = 0; m <= 10; m++) {
    for (const [pts, color, name] of [[first, BLUE, t.first], [again, ORANGE, t.again]]) {
      s += `<circle cx="${f(px(m))}" cy="${f(py(at(pts, m * 60)))}" r="11" fill="transparent"><title>${name}: ${m} ${t.min}, ${deg(at(pts, m * 60))} °C</title></circle>`;
    }
  }
  return s + '</svg>';
}

function legend(lang) {
  const t = TEXT[lang];
  return '<ul class="chart__legend">' +
    `<li><span class="chart__key" style="--key:${BLUE}"></span>${t.first}</li>` +
    `<li><span class="chart__key" style="--key:${ORANGE}"></span>${t.again}</li></ul>`;
}

function table(lang) {
  const t = TEXT[lang];
  let s = `<table class="chart__table"><thead><tr><th scope="col">${t.x}</th><th scope="col">${t.first}, °C</th><th scope="col">${t.again}, °C</th></tr></thead><tbody>`;
  for (let m = 1; m <= 10; m++) s += `<tr><th scope="row">${m}</th><td>${deg(at(first, m * 60))}</td><td>${deg(at(again, m * 60))}</td></tr>`;
  return s + '</tbody></table>';
}

for (const [file, lang] of [['site/en/product.html', 'en'], ['site/product.html', 'ko']]) {
  const p = path.join(__dirname, '..', '..', file);
  let html = fs.readFileSync(p, 'utf8');
  const a = '<!-- chart:hcs:start -->', b = '<!-- chart:hcs:end -->';
  const i = html.indexOf(a), j = html.indexOf(b);
  if (i < 0 || j < 0) throw new Error(`${file}: markers not found`);
  const block = `\n${legend(lang)}\n${draw(lang)}\n<details class="chart__details"><summary>${TEXT[lang].show}</summary>${table(lang)}</details>\n`;
  html = html.slice(0, i + a.length) + block + html.slice(j);
  // The block is written with LF; a page that uses CRLF keeps CRLF on every line.
  fs.writeFileSync(p, html.includes('\r\n') ? html.replace(/\r?\n/g, '\r\n') : html);
  console.log('wrote', file);
}
