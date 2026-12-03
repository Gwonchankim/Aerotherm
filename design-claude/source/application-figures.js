// Draws the five small line figures of the Applications page's strip ("the five positions") as inline SVG and
// writes them into the page, between <!-- fig:NAME:start --> and <!-- fig:NAME:end -->. Run from the repository root:
//   node design-claude/source/application-figures.js
// The figures carry no text, so both languages share them; the labels are in the HTML.
// They are concept drawings, not test data: board, sheet and lining thickness are exaggerated so they can be seen.
// Colors are the page tokens (cells blue, AeroTherm the pale aerogel blue with its crisp edge).
// The larger figures this script used to draw (cell formats, ESS rack, containers) were replaced by renders;
// design-claude/source/application_renders.py prepares those.
'use strict';
const fs = require('fs');
const path = require('path');

const NAVY = '#102A43', CELL = '#438CCB', AERO = '#CCEAF4', EDGE = '#83B9CD';
const HOUSING = '#E8EFF4', METAL = '#CAD7E0', BG = '#F6F9FB';

const n = (v) => String(Math.round(v * 100) / 100);
const rect = (x, y, w, h, o = {}) =>
  `<rect x="${n(x)}" y="${n(y)}" width="${n(w)}" height="${n(h)}"${o.rx ? ` rx="${o.rx}"` : ''} fill="${o.fill || 'none'}"` +
  `${o.stroke ? ` stroke="${o.stroke}" stroke-width="${o.sw || 1.5}"` : ''}${o.op ? ` opacity="${o.op}"` : ''}/>`;
const line = (d, o = {}) =>
  `<path d="${d}" fill="none" stroke="${o.stroke || NAVY}" stroke-width="${o.sw || 1.5}"` +
  `${o.dash ? ` stroke-dasharray="${o.dash}"` : ''}${o.round ? ' stroke-linecap="round" stroke-linejoin="round"' : ''}/>`;
const svg = (w, h, body) => `<svg viewBox="0 0 ${w} ${h}" aria-hidden="true" focusable="false">${body}</svg>`;
/* ---------- The five positions: small figures, 200 x 110 ---------- */

// Between cells: five cells, a board in each gap.
function scopeCell() {
  let s = '';
  [18, 53, 88, 123, 158].forEach((x, i) => {
    s += rect(x, 26, 24, 66, { rx: 2, fill: CELL, stroke: NAVY }) + line(`M${x + 5} 26v-5h4v5M${x + 15} 26v-5h4v5`);
    if (i < 4) s += rect(x + 26.5, 24, 6, 68, { fill: AERO, stroke: EDGE });
  });
  return svg(200, 110, s);
}

// Between modules: three modules, a barrier board between them.
function scopeModule() {
  let s = '';
  [12, 74, 136].forEach((x, i) => {
    s += rect(x, 24, 52, 68, { rx: 3, fill: HOUSING, stroke: NAVY });
    for (let j = 0; j < 4; j++) s += rect(x + 6 + j * 10.5, 34, 8, 48, { rx: 2, fill: CELL, stroke: NAVY });
    if (i < 2) s += rect(x + 54, 22, 6, 72, { fill: AERO, stroke: EDGE });
  });
  return svg(200, 110, s);
}

// Pack, seen from above: the lining runs inside the enclosure, and a strip separates the two rows of modules.
function scopePack() {
  let s = rect(12, 20, 176, 76, { rx: 6, fill: HOUSING, stroke: NAVY });
  s += rect(17, 25, 166, 66, { rx: 4, fill: AERO, stroke: EDGE }) + rect(23, 31, 154, 54, { rx: 2, fill: BG, stroke: EDGE });
  s += rect(28, 56.5, 143.5, 3, { fill: AERO, stroke: EDGE, sw: 1 });
  for (const y of [35, 61]) {
    for (let i = 0; i < 4; i++) {
      const x = 28 + i * 37.5;
      s += rect(x, y, 31, 20, { rx: 2, fill: HOUSING, stroke: NAVY });
      for (let j = 0; j < 4; j++) s += rect(x + 3.5 + j * 6.3, y + 3.5, 4.6, 13, { fill: CELL });
    }
  }
  return svg(200, 110, s);
}

// ESS racks, front view: sheets between the stacked modules, panels between the racks.
function scopeRack() {
  let s = '';
  [22, 77, 132].forEach((x, i) => {
    s += rect(x, 12, 46, 88, { rx: 2, fill: HOUSING, stroke: NAVY }) + rect(x + 4, 16, 38, 7, { rx: 1, fill: METAL, stroke: NAVY, sw: 1 });
    s += rect(x + 5, 100, 6, 4, { fill: NAVY }) + rect(x + 35, 100, 6, 4, { fill: NAVY });
    for (let r = 0; r < 6; r++) {
      const y = 26.5 + r * 12;
      s += rect(x + 4, y, 38, 9, { rx: 1, fill: BG, stroke: NAVY, sw: 1 });
      for (let j = 0; j < 6; j++) s += rect(x + 6.5 + j * 5.7, y + 2, 4, 5, { fill: CELL });
      if (r < 5) s += rect(x + 4, y + 9.6, 38, 1.8, { fill: AERO, stroke: EDGE, sw: 0.6 });
    }
    if (i < 2) s += rect(x + 48.5, 10, 4, 92, { fill: AERO, stroke: EDGE, sw: 1 });
  });
  return svg(200, 110, s);
}

// ESS container, seen from above: the lining runs along the inner walls around a row of racks.
function scopeContainer() {
  let s = rect(10, 22, 168, 66, { rx: 2, fill: HOUSING, stroke: NAVY });
  s += rect(15, 27, 158, 56, { fill: AERO, stroke: EDGE }) + rect(21, 33, 146, 44, { fill: BG, stroke: EDGE });
  for (let i = 0; i < 8; i++) s += rect(25 + i * 17.6, 43, 14, 24, { rx: 1, fill: CELL, stroke: NAVY, sw: 1.2 });
  s += rect(180, 38, 10, 34, { rx: 1, fill: METAL, stroke: NAVY });
  s += line('M31 88v5M73 88v5M115 88v5M157 88v5');
  return svg(200, 110, s);
}

const FIGS = {
  'scope-cell': { draw: scopeCell },
  'scope-module': { draw: scopeModule },
  'scope-pack': { draw: scopePack },
  'scope-rack': { draw: scopeRack },
  'scope-container': { draw: scopeContainer },
};

function render(name, lang) {
  const fig = FIGS[name];
  if (!fig) throw new Error(`unknown figure "${name}"`);
  const out = fig.draw();
  return fig.alt ? out.replace('aria-hidden="true"', `role="img" aria-label="${fig.alt[lang]}"`) : out;
}

module.exports = { FIGS, render };

if (require.main === module) {
  const site = path.join(__dirname, '..', '..', 'site');
  const marker = /<!-- fig:([a-z0-9-]+):start -->[\s\S]*?<!-- fig:\1:end -->/g;
  for (const lang of ['en', 'ko']) {
    for (const page of ['applications']) {
      const file = path.join(site, lang === 'ko' ? 'ko' : '', `${page}.html`);
      let count = 0;
      const html = fs.readFileSync(file, 'utf8').replace(marker, (all, name) => {
        count += 1;
        return `<!-- fig:${name}:start -->${render(name, lang)}<!-- fig:${name}:end -->`;
      });
      if (!count) throw new Error(`${file}: no figure markers found`);
      fs.writeFileSync(file, html);
      console.log('wrote', path.relative(site, file), `(${count} figures)`);
    }
  }
}
