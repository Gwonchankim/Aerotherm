// Draws the line figures of the Applications content as inline SVG and writes them into the pages,
// between <!-- fig:NAME:start --> and <!-- fig:NAME:end -->. Run from the repository root:
//   node design-claude/source/application-figures.js
// The figures carry no text, so both languages share them; the labels and captions are in the HTML.
// They are concept drawings, not test data: board, sheet and lining thickness are exaggerated so they can be seen.
// Colors are the page tokens (cells blue, AeroTherm the pale aerogel blue with its crisp edge, one heat ramp).
'use strict';
const fs = require('fs');
const path = require('path');

const NAVY = '#102A43', CELL = '#438CCB', CELL_HI = '#6FA8DC', AERO = '#CCEAF4', EDGE = '#83B9CD';
const HOUSING = '#E8EFF4', METAL = '#CAD7E0', BG = '#F6F9FB', WHITE = '#FFFFFF', RULE = '#CFDDE6';
const AMBER = '#F3B044', ORANGE = '#EE742C', RED = '#B82C25';

const n = (v) => String(Math.round(v * 100) / 100);
const rect = (x, y, w, h, o = {}) =>
  `<rect x="${n(x)}" y="${n(y)}" width="${n(w)}" height="${n(h)}"${o.rx ? ` rx="${o.rx}"` : ''} fill="${o.fill || 'none'}"` +
  `${o.stroke ? ` stroke="${o.stroke}" stroke-width="${o.sw || 1.5}"` : ''}${o.op ? ` opacity="${o.op}"` : ''}/>`;
const line = (d, o = {}) =>
  `<path d="${d}" fill="none" stroke="${o.stroke || NAVY}" stroke-width="${o.sw || 1.5}"` +
  `${o.dash ? ` stroke-dasharray="${o.dash}"` : ''}${o.round ? ' stroke-linecap="round" stroke-linejoin="round"' : ''}/>`;
const circle = (cx, cy, r, o = {}) =>
  `<circle cx="${n(cx)}" cy="${n(cy)}" r="${n(r)}" fill="${o.fill || 'none'}"${o.stroke ? ` stroke="${o.stroke}" stroke-width="${o.sw || 1.5}"` : ''}/>`;
const svg = (w, h, body) => `<svg viewBox="0 0 ${w} ${h}" aria-hidden="true" focusable="false">${body}</svg>`;
// The heat ramp, top to bottom, for a cell in thermal runaway.
const heat = (id) =>
  `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${AMBER}"/>` +
  `<stop offset="0.55" stop-color="${ORANGE}"/><stop offset="1" stop-color="${RED}"/></linearGradient></defs>`;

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

/* ---------- Larger figures, 640 x 360 ---------- */

// Prismatic cells, side view: a board in each gap, one lifted out, one cell in thermal runaway.
function figPrismatic() {
  const N = 6, W = 62, H = 186, Y = 110, GAP = 14, X0 = 99, HOT = 3, LIFT = 0;
  let s = heat('heat-prismatic') + rect(88, 296, 464, 12, { rx: 3, fill: METAL, stroke: NAVY, sw: 2 });
  for (let i = 0; i < N; i++) {
    const x = X0 + i * (W + GAP);
    if (i < N - 1) {
      const bx = x + W + 3;
      s += rect(bx, i === LIFT ? 36 : 104, 8, 192, { fill: AERO, stroke: EDGE, sw: 2 });
      // the face of a board that looks at the hot cell is warm
      if (i === HOT - 1) s += rect(bx + 5, 106, 2, 188, { fill: AMBER, op: 0.7 });
      if (i === HOT) s += rect(bx + 1, 106, 2, 188, { fill: AMBER, op: 0.7 });
    }
    s += rect(x + 9, 100, 14, 10, { fill: METAL, stroke: NAVY, sw: 2 }) + rect(x + 39, 100, 14, 10, { fill: METAL, stroke: NAVY, sw: 2 });
    s += rect(x, Y, W, H, { rx: 5, fill: i === HOT ? 'url(#heat-prismatic)' : CELL, stroke: NAVY, sw: 2 });
  }
  return svg(640, 360, s);
}

// Pouch cells, side view: thin cells between two end plates under pressure, a thin sheet in each gap.
function figPouch() {
  const N = 12, W = 24, H = 176, Y = 128, STEP = 33, X0 = 126, HOT = 7, LIFT = 2;
  let s = heat('heat-pouch') + rect(100, 304, 440, 10, { rx: 3, fill: METAL, stroke: NAVY, sw: 2 });
  s += rect(108, 112, 14, 192, { rx: 3, fill: HOUSING, stroke: NAVY, sw: 2 }) + rect(517, 112, 14, 192, { rx: 3, fill: HOUSING, stroke: NAVY, sw: 2 });
  for (let i = 0; i < N; i++) {
    const x = X0 + i * STEP;
    if (i < N - 1) {
      const sx = x + W + 2;
      s += rect(sx, i === LIFT ? 62 : 122, 5, 182, { fill: AERO, stroke: EDGE });
      if (i === HOT - 1) s += rect(sx + 3, 124, 1.5, 178, { fill: AMBER, op: 0.8 });
      if (i === HOT) s += rect(sx + 0.5, 124, 1.5, 178, { fill: AMBER, op: 0.8 });
    }
    s += rect(x + 8, 110, 8, 22, { fill: METAL, stroke: NAVY });
    s += rect(x, Y, W, H, { rx: 11, fill: i === HOT ? 'url(#heat-pouch)' : CELL, stroke: NAVY, sw: 2 });
    if (i !== HOT) s += rect(x + 6, Y + 14, 12, H - 28, { rx: 6, fill: CELL_HI, op: 0.6 });
  }
  // the pressure that holds the stack
  s += line('M62 216H96M88 208l8 8-8 8', { sw: 2, round: true }) + line('M578 216H544M552 208l-8 8 8 8', { sw: 2, round: true });
  return svg(640, 360, s);
}

// ESS rack, front view, with one module enlarged in section on the right.
function figRack() {
  const MODS = 8, MH = 26, STEP = 33, Y0 = 70, PICK = 3;
  let s = heat('heat-rack');
  s += rect(64, 20, 172, 316, { rx: 4, fill: HOUSING, stroke: NAVY, sw: 2 });
  s += rect(78, 336, 22, 8, { fill: NAVY }) + rect(200, 336, 22, 8, { fill: NAVY });
  // control box
  s += rect(76, 30, 148, 30, { rx: 3, fill: METAL, stroke: NAVY }) + rect(194, 38, 20, 14, { rx: 2, fill: BG, stroke: NAVY }) + circle(90, 45, 3.5, { fill: CELL });
  for (let i = 0; i < MODS; i++) {
    const y = Y0 + i * STEP;
    s += rect(76, y, 148, MH, { rx: 3, fill: BG, stroke: NAVY });
    s += rect(84, y + 9, 14, 8, { rx: 4, stroke: NAVY }) + rect(162, y + 9, 14, 8, { rx: 4, stroke: NAVY });
    s += line(`M110 ${y + 9}h40M110 ${y + 13}h40M110 ${y + 17}h40`, { stroke: RULE });
    if (i < MODS - 1) s += rect(76, y + MH + 2, 148, 3, { fill: AERO, stroke: EDGE, sw: 1 });
  }
  // jumper cables from one module front to the next, then the connectors they plug into
  for (let i = 0; i < MODS - 1; i++) {
    const y = Y0 + i * STEP + MH / 2;
    s += line(`M208 ${n(y)}C228 ${n(y)} 228 ${n(y + STEP)} 208 ${n(y + STEP)}`, { stroke: ORANGE, sw: 2.5, round: true });
  }
  for (let i = 0; i < MODS; i++) {
    const y = Y0 + i * STEP + MH / 2;
    s += circle(192, y, 4.5, { fill: METAL, stroke: NAVY }) + circle(208, y, 4.5, { fill: METAL, stroke: NAVY });
  }
  // the enlarged module
  const py = Y0 + PICK * STEP;
  s += rect(71, py - 4, 158, MH + 8, { rx: 5, stroke: '#2A6FAB', sw: 2 });
  s += line(`M229 ${py - 4}L300 84M229 ${py + MH + 4}L300 276`, { stroke: EDGE, dash: '5 5' });
  s += rect(300, 84, 300, 192, { rx: 8, fill: WHITE, stroke: RULE });
  s += rect(316, 112, 268, 136, { rx: 6, fill: HOUSING, stroke: NAVY, sw: 2 });
  const N = 9, W = 20, GAP = 8, X0 = 328, HOT = 5;
  for (let i = 0; i < N; i++) {
    const x = X0 + i * (W + GAP);
    if (i < N - 1) {
      s += rect(x + W + 2, 124, 4, 112, { fill: AERO, stroke: EDGE });
      if (i === HOT - 1) s += rect(x + W + 4.5, 126, 1.2, 108, { fill: AMBER, op: 0.8 });
      if (i === HOT) s += rect(x + W + 2.3, 126, 1.2, 108, { fill: AMBER, op: 0.8 });
    }
    s += rect(x + 3, 123, 5, 6, { fill: METAL, stroke: NAVY, sw: 1 }) + rect(x + 12, 123, 5, 6, { fill: METAL, stroke: NAVY, sw: 1 });
    s += rect(x, 128, W, 104, { rx: 3, fill: i === HOT ? 'url(#heat-rack)' : CELL, stroke: NAVY });
  }
  return svg(640, 360, s);
}

// Three ESS containers seen from above, a fire in the middle one: the lining runs along every inner wall.
function figContainers() {
  const X = 104, W = 400, H = 84, TOPS = [28, 138, 248], RACK = [AMBER, ORANGE, ORANGE, RED, RED, ORANGE, ORANGE, AMBER];
  let s = `<defs><radialGradient id="heat-cavity" cx="0.5" cy="0.5" r="0.6"><stop offset="0" stop-color="${ORANGE}" stop-opacity="0.5"/>` +
    `<stop offset="1" stop-color="${AMBER}" stop-opacity="0.22"/></radialGradient></defs>`;
  TOPS.forEach((top, k) => {
    const fire = k === 1;
    s += rect(X, top, W, H, { rx: 3, fill: HOUSING, stroke: NAVY, sw: 2 });
    s += rect(X + 5, top + 5, W - 10, H - 10, { fill: AERO, stroke: EDGE });
    s += rect(X + 14, top + 14, W - 28, H - 28, { fill: BG, stroke: fire ? AMBER : EDGE, sw: fire ? 2 : 1.5 });
    if (fire) s += rect(X + 15, top + 15, W - 30, H - 30, { fill: 'url(#heat-cavity)' });
    for (let i = 0; i < 8; i++) s += rect(X + 23.5 + i * 45, top + 24, 38, 36, { rx: 2, fill: fire ? RACK[i] : CELL, stroke: NAVY });
    // cooling unit on the end wall, door posts along one long side
    s += rect(X + W + 4, top + 14, 18, 56, { rx: 2, fill: METAL, stroke: NAVY }) + circle(X + W + 13, top + 42, 6, { stroke: NAVY, sw: 1.2 });
    s += line(`M${X + 50} ${top + H}v6M${X + 150} ${top + H}v6M${X + 250} ${top + H}v6M${X + 350} ${top + H}v6`);
  });
  return svg(640, 360, s);
}

const FIGS = {
  'scope-cell': { draw: scopeCell },
  'scope-module': { draw: scopeModule },
  'scope-pack': { draw: scopePack },
  'scope-rack': { draw: scopeRack },
  'scope-container': { draw: scopeContainer },
  'cell-prismatic': { draw: figPrismatic, alt: {
    en: 'Side view of six prismatic cells: a pale blue AeroTherm board sits in each gap, and one board is lifted out. The fourth cell is orange, in thermal runaway; the cells on either side stay blue.',
    ko: '각형 셀 여섯 개를 옆에서 본 그림: 셀 사이마다 옅은 파란색 AeroTherm 보드가 들어가 있고, 보드 한 장은 위로 들어 올려져 있습니다. 네 번째 셀은 열폭주를 나타내는 주황색이고 양옆 셀은 파란색입니다.' } },
  'cell-pouch': { draw: figPouch, alt: {
    en: 'Side view of twelve pouch cells: thin cells stand face to face between two end plates, with a thin AeroTherm sheet in each gap. One sheet is lifted out and the eighth cell is orange, in thermal runaway. The arrows at both ends are the pressure on the stack.',
    ko: '파우치 셀 열두 개를 옆에서 본 그림: 양쪽 끝판 사이에 얇은 셀이 붙어 서 있고, 셀 사이마다 얇은 AeroTherm 시트가 들어가 있습니다. 시트 한 장은 위로 들어 올려져 있고, 여덟 번째 셀은 열폭주를 나타내는 주황색입니다. 양쪽 화살표는 스택을 누르는 압력입니다.' } },
  'ess-rack': { draw: figRack, alt: {
    en: 'Front view of an ESS rack: eight modules stacked in a tall frame, linked in turn by orange cables, with a pale blue AeroTherm sheet between each pair of modules. On the right, an enlarged section of one module: nine blue cells with an AeroTherm board in each gap, and one cell orange, in thermal runaway.',
    ko: 'ESS 랙 정면 그림: 키 큰 프레임에 모듈 여덟 개가 세로로 쌓여 있고 주황색 케이블이 모듈을 차례로 잇습니다. 모듈 사이마다 옅은 파란색 AeroTherm 시트가 있습니다. 오른쪽은 모듈 하나를 확대한 단면으로, 파란 셀 아홉 개 사이마다 AeroTherm 보드가 있고 셀 하나가 열폭주를 나타내는 주황색입니다.' } },
  'ess-containers': { draw: figContainers, alt: {
    en: 'Three ESS containers seen from above: each holds a row of eight racks, with a pale blue band of AeroTherm lining the inner walls. The middle container is orange and red, on fire; the racks in the containers on either side stay blue.',
    ko: 'ESS 컨테이너 세 대를 위에서 본 그림: 컨테이너마다 랙 여덟 개가 줄지어 있고 내벽을 따라 옅은 파란색 AeroTherm 띠가 둘러져 있습니다. 가운데 컨테이너는 화재를 나타내는 주황색과 빨간색이고, 위아래 컨테이너의 랙은 파란색 그대로입니다.' } },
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
    for (const page of ['index', 'applications']) {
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
