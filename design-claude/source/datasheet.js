// Writes the one-page data sheet in both languages from the product page, so the values exist in one place:
//   site/datasheet.html, site/ko/datasheet.html    the sheet as a page (print styles in assets/css/datasheet.css)
//   site/assets/docs/aerotherm-at-1000-datasheet-{en,ko}.pdf   with --pdf, printed by headless Edge or Chrome
// It copies the specification table, its note and the test-method list out of product.html as they are, with their
// temporary-value spans, so a value replaced on the product page is replaced here on the next run.
// Run from the repository root:  node design-claude/source/datasheet.js [--pdf]
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const site = path.join(__dirname, '..', '..', 'site');
const ORIGIN = 'https://gwonchankim.github.io/Aerotherm/';
const EMAIL = 'contact@aerotherm.co.kr';

const T = {
  ko: {
    title: 'AT-1000 예비 데이터시트 | AeroTherm', desc: 'AeroTherm AT-1000 보드의 사양과 시험 조건을 한 장에 담은 예비 데이터시트입니다. 표기 값은 임시 값입니다.',
    kind: '예비 데이터시트', rev: '2026년 12월', sub: '배터리 셀 사이에 넣는 단열 보드',
    lead: '에어로겔로 만든 나노실리카 보드입니다. 각형·파우치 셀 사이에 넣고, 모듈·팩·ESS 컨테이너 벽체용으로도 맞춰 공급합니다. 에어로겔의 미세 기공 구조에 복사열 차단 기능을 더해, 고온의 복사열까지 줄이도록 설계했습니다.',
    stamp: '예비 자료입니다. 점선 밑줄이 있는 값은 임시 값이며, 실측한 뒤 교체합니다.',
    spec: '제품 사양', cond: '시험 조건', where: '적용 위치',
    whereText: '셀 사이(각형·파우치), 모듈 사이 격벽, 팩 덮개와 바닥, ESS 랙, ESS 컨테이너 벽체. 셀 사이 외의 위치는 고객사 설계에 맞춰 두께와 형상을 정합니다.',
    contact: '샘플 및 기술 문의',
    foot: 'AeroTherm · 경기도 평택 · 이 문서는 개념과 임시 값을 담은 예비 자료이며, 보증 사양이 아닙니다.',
    pdf: 'PDF 받기', back: '자료실로 돌아가기',
  },
  en: {
    title: 'AT-1000 preliminary data sheet | AeroTherm', desc: 'The specification and test conditions of the AeroTherm AT-1000 board on one page. The values are temporary.',
    kind: 'Preliminary data sheet', rev: 'December 2026', sub: 'Insulation board for between battery cells',
    lead: 'A nano-silica board made with aerogel. It goes between prismatic or pouch cells, and is also supplied to fit modules, packs and ESS container walls. Radiant-heat blocking is added to the fine pore structure of aerogel, so the board is designed to cut radiant heat at high temperature as well.',
    stamp: 'Preliminary. Values with a dotted underline are temporary and will be replaced once measured.',
    spec: 'Specification', cond: 'Test conditions', where: 'Where it goes',
    whereText: 'Between cells (prismatic or pouch), barriers between modules, pack lid and floor, ESS racks and ESS container walls. Outside the cell-to-cell position, thickness and shape are set to the customer’s design.',
    contact: 'Samples and technical questions',
    foot: 'AeroTherm · Pyeongtaek, Korea · This document holds concepts and temporary values; it is not a guaranteed specification.',
    pdf: 'Download PDF', back: 'Back to Resources',
  },
};

function pick(html, pattern, what) {
  const m = html.match(pattern);
  if (!m) throw new Error(`product page: ${what} not found`);
  return m[1];
}

function sheet(lang) {
  const t = T[lang];
  const dir = lang === 'ko' ? 'ko/' : '';
  const A = lang === 'ko' ? '../assets/' : 'assets/';
  const product = fs.readFileSync(path.join(site, dir, 'product.html'), 'utf8').replace(/\r\n/g, '\n');
  const table = pick(product, /(<table role="table" aria-labelledby="spec-title">[\s\S]*?<\/table>)/, 'specification table')
    .replace(' role="table" aria-labelledby="spec-title"', ' aria-labelledby="sheet-spec"').replace(/ role="(rowgroup|row|columnheader|rowheader|cell)"/g, '')
    .replace(/ data-th="[^"]*"/g, '').replace(/\n {8}/g, '\n    ');
  const note = pick(product, /<p class="spec__note">([\s\S]*?)<\/p>/, 'specification note');
  const methods = pick(product, /<article class="card methods">[\s\S]*?<dl>\n([\s\S]*?)\n\s*<\/dl>/, 'test methods').replace(/^ +/gm, '          ');
  const pdf = `aerotherm-at-1000-datasheet-${lang}.pdf`;
  const html = `<!doctype html>
<html lang="${lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${t.title}</title>
<meta name="description" content="${t.desc}">
<meta name="theme-color" content="#FFFFFF">
<link rel="canonical" href="${ORIGIN}${dir}datasheet.html">
<link rel="alternate" hreflang="ko" href="${ORIGIN}ko/datasheet.html">
<link rel="alternate" hreflang="en" href="${ORIGIN}datasheet.html">
<link rel="alternate" hreflang="x-default" href="${ORIGIN}datasheet.html">
<link rel="stylesheet" href="${A}fonts/pretendard/pretendard.css">
<link rel="stylesheet" href="${A}css/styles.css">
<link rel="stylesheet" href="${A}css/datasheet.css">
<link rel="icon" href="${A}img/favicon.svg" type="image/svg+xml">
</head>
<body class="sheet-page">
<!-- Written by design-claude/source/datasheet.js from product.html. Do not edit by hand: change the product page and run the script. -->
<main class="sheet">
  <header class="sheet__head">
    <a href="index.html"><img src="${A}img/logo.svg" width="204" height="44" alt="AeroTherm"></a>
    <div>
      <p class="sheet__kind">${t.kind}</p>
      <p class="sheet__rev">${t.rev}</p>
    </div>
  </header>
  <h1>AT-1000 <span>${t.sub}</span></h1>
  <p class="sheet__lead">${t.lead}</p>
  <p class="sheet__stamp">${t.stamp}</p>

  <h2 id="sheet-spec">${t.spec}</h2>
  <div class="sheet__spec">
    ${table}
  </div>
  <p class="sheet__note">${note}</p>

  <div class="sheet__cols">
    <section>
      <h2>${t.cond}</h2>
      <dl>
${methods}
      </dl>
    </section>
    <section>
      <h2>${t.where}</h2>
      <p>${t.whereText}</p>
      <h2>${t.contact}</h2>
      <p><a href="mailto:${EMAIL}">${EMAIL}</a><br>${ORIGIN.replace('https://', '')}</p>
    </section>
  </div>
  <p class="sheet__foot">${t.foot}</p>
</main>
<p class="sheet__actions">
  <a class="btn btn--primary" href="${A}docs/${pdf}" download>${t.pdf}</a>
  <a class="btn btn--outline" href="resources.html#documents">${t.back}</a>
</p>
</body>
</html>
`;
  const file = path.join(site, dir, 'datasheet.html');
  fs.writeFileSync(file, html.replace(/\n/g, '\r\n'));
  console.log('wrote', path.relative(site, file));
  return { file, pdf: path.join(site, 'assets', 'docs', pdf), home: `${ORIGIN}${dir}index.html` };
}

// Every file:// address inside a PDF, also in its compressed streams. A page printed from disk turns its relative
// links into file:// addresses that carry the path of the folder it was printed from.
function localLinks(pdf) {
  const text = fs.readFileSync(pdf).toString('latin1');
  const found = new Set(text.match(/file:\/\/\/[^)\s]*/g) || []);
  for (const m of text.matchAll(/stream\r?\n([\s\S]*?)endstream/g)) {
    try {
      const plain = require('zlib').inflateSync(Buffer.from(m[1], 'latin1')).toString('latin1');
      (plain.match(/file:\/\/\/[^)\s]*/g) || []).forEach(u => found.add(u));
    } catch (e) { /* not a deflate stream */ }
  }
  return [...found];
}

function browser() {
  const found = [process.env.BROWSER, 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
    'C:/Program Files/Google/Chrome/Application/chrome.exe', '/usr/bin/google-chrome', '/usr/bin/chromium',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].find(p => p && fs.existsSync(p));
  if (!found) throw new Error('no Edge or Chrome found; set BROWSER to the path of one');
  return found;
}

const sheets = ['en', 'ko'].map(sheet);
if (process.argv.includes('--pdf')) {
  fs.mkdirSync(path.join(site, 'assets', 'docs'), { recursive: true });
  // A profile of its own, or a browser that is already open takes the request over and prints nothing.
  const profile = fs.mkdtempSync(path.join(require('os').tmpdir(), 'datasheet-print-'));
  const pause = ms => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
  for (const { file, pdf, home } of sheets) {
    fs.rmSync(pdf, { force: true });
    // Printed from a copy beside the page whose logo links to the public home page: printed as it is, that relative
    // link becomes a file:// address in the PDF, with the path of the folder this ran in.
    const copy = file.replace(/\.html$/, '.print.html');
    fs.writeFileSync(copy, fs.readFileSync(file, 'utf8').replace('<a href="index.html"><img', `<a href="${home}"><img`));
    let size = -1;
    try {
      // msImplicitSignin off: Edge otherwise signs a new profile in with the Windows account and turns sync on.
      execFileSync(browser(), ['--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--virtual-time-budget=5000',
        '--no-first-run', '--disable-sync', '--disable-features=msImplicitSignin',
        `--user-data-dir=${profile}`, `--print-to-pdf=${pdf}`, 'file:///' + copy.replace(/\\/g, '/')], { stdio: 'ignore' });
      // On Windows the launcher returns before the page is printed, so wait for the file and for its size to settle.
      for (let i = 0; i < 80; i += 1) {
        const now = fs.existsSync(pdf) ? fs.statSync(pdf).size : 0;
        if (now > 0 && now === size) break;
        size = now; pause(500);
      }
    } finally {
      fs.rmSync(copy, { force: true });
    }
    if (!size) throw new Error(`${pdf}: the browser printed nothing`);
    const local = localLinks(pdf);
    if (local.length) { fs.rmSync(pdf, { force: true }); throw new Error(`${pdf}: holds a local address (${local.length}); not kept`); }
    console.log('printed', path.relative(site, pdf), Math.round(size / 1024) + ' KB');
  }
  // The browser can hold the profile for a moment after printing; a leftover temp folder is harmless.
  pause(1000);
  try { fs.rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 }); } catch (e) { /* left in the temp folder */ }
}
