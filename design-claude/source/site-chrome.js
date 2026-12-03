// The header and footer shared by every page of the site, in both languages.
// The pages are plain HTML files; this script keeps their header and footer identical.
// Change the menu, the contact address or the footer HERE, then run from the repository root:
//   node design-claude/source/site-chrome.js
// The menu ends with a "Request a sample" button that shows only in the collapsed menu (below 1024 px),
// where the header's "Contact us" button is hidden.
// It rewrites the blocks between <!-- chrome:header:start --> / <!-- chrome:header:end -->
// and <!-- chrome:footer:start --> / <!-- chrome:footer:end --> in every page listed in PAGES.
'use strict';
const fs = require('fs');
const path = require('path');

const EMAIL = 'contact@aerotherm.co.kr';
const FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSeGKNxUqhjmuk2pWLAJkYr2NK5TtNXbAftReMm5hgQ-tCoKkw/viewform';

// [file name without .html, English menu label, Korean menu label]; index is the home page and is not in the menu.
const PAGES = [
  ['index', 'Home', '홈'],
  ['technology', 'Technology', '기술'],
  ['product', 'Product', '제품'],
  ['applications', 'Applications', '적용 분야'],
  ['resources', 'Resources', '자료실'],
  ['company', 'Company', '회사'],
];

const T = {
  en: { skip: 'Skip to content', home: 'AeroTherm, home', menu: 'Open menu', nav: 'Main menu', lang: 'Language',
    koLabel: '한국어', enLabel: 'English, current language', contact: 'Contact us', footNav: 'Footer',
    sample: 'Request a sample', sampleNote: ' (opens a Google Form in a new tab)',
    address: 'Pyeongtaek, Gyeonggi-do, Republic of Korea' },
  ko: { skip: '본문으로 건너뛰기', home: 'AeroTherm, 홈으로', menu: '메뉴 열기', nav: '주 메뉴', lang: '언어',
    koLabel: '한국어, 현재 언어', enLabel: 'English', contact: '문의하기', footNav: '바닥글 메뉴',
    sample: '샘플 요청', sampleNote: ' (새 창에서 구글 폼 열기)',
    address: '대한민국 경기도 평택' },
};

// The arrow of a button that opens a new tab, as on the hero's "Request a sample".
const ARROW_OUT = '<svg class="btn__arrow" viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 10L10 4M5 4h5v5"/></svg>';

const assets = (lang) => (lang === 'ko' ? '../assets' : 'assets');
const links = (lang, page, indent) => PAGES.slice(1).map(([file, en, ko]) =>
  `${indent}<li><a href="${file}.html"${file === page ? ' aria-current="page"' : ''}>${lang === 'ko' ? ko : en}</a></li>`).join('\n');

function header(lang, page) {
  const t = T[lang], a = assets(lang);
  const ko = lang === 'ko' ? `${page}.html` : `ko/${page}.html`;
  const en = lang === 'ko' ? `../${page}.html` : `${page}.html`;
  return `<a class="skip-link" href="#main">${t.skip}</a>

<header class="site-header">
  <div class="container site-header__inner">
    <a class="logo" href="index.html" aria-label="${t.home}"><img src="${a}/img/logo.svg" width="204" height="44" alt="AeroTherm"></a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">
      <span class="nav-toggle__bars" aria-hidden="true"></span>
      <span class="visually-hidden">${t.menu}</span>
    </button>
    <nav class="site-nav" id="site-nav" aria-label="${t.nav}">
      <ul>
${links(lang, page, '        ')}
      </ul>
      <a class="btn btn--primary site-nav__cta" href="${FORM}" target="_blank" rel="noopener">${t.sample}<span class="visually-hidden">${t.sampleNote}</span>${ARROW_OUT}</a>
    </nav>
    <div class="lang" role="group" aria-label="${t.lang}">
      <a href="${ko}" lang="ko" hreflang="ko"${lang === 'ko' ? ' aria-current="true"' : ''} aria-label="${t.koLabel}">KO</a>
      <span aria-hidden="true">/</span>
      <a href="${en}" lang="en" hreflang="en"${lang === 'en' ? ' aria-current="true"' : ''} aria-label="${t.enLabel}">EN</a>
    </div>
    <a class="btn btn--primary btn--header" href="#contact">${t.contact}</a>
  </div>
</header>`;
}

function footer(lang, page) {
  const t = T[lang], a = assets(lang);
  return `<footer class="site-footer">
  <div class="container">
    <div class="site-footer__inner">
      <div class="site-footer__brand">
        <a class="logo" href="index.html" aria-label="${t.home}"><img src="${a}/img/logo-stacked.svg" width="132" height="100" loading="lazy" alt="AeroTherm"></a>
        <address>${t.address}<br><a href="mailto:${EMAIL}">${EMAIL}</a></address>
      </div>
      <nav class="footer-nav" aria-label="${t.footNav}">
        <ul>
${links(lang, page, '          ')}
        </ul>
      </nav>
      <div class="site-footer__legal">
        <p>© 2026 AeroTherm</p>
      </div>
    </div>
  </div>
</footer>`;
}

const wrap = (name, html) => `<!-- chrome:${name}:start -->\n${html}\n<!-- chrome:${name}:end -->`;

module.exports = { PAGES, EMAIL, FORM, header, footer, wrap, assets };

if (require.main === module) {
  const site = path.join(__dirname, '..', '..', 'site');
  for (const lang of ['en', 'ko']) {
    for (const [page] of PAGES) {
      const file = path.join(site, lang === 'ko' ? 'ko' : '', `${page}.html`);
      let html = fs.readFileSync(file, 'utf8');
      for (const [name, make] of [['header', header], ['footer', footer]]) {
        const a = `<!-- chrome:${name}:start -->`, b = `<!-- chrome:${name}:end -->`;
        const i = html.indexOf(a), j = html.indexOf(b);
        if (i < 0 || j < 0) throw new Error(`${file}: ${name} markers not found`);
        html = html.slice(0, i) + wrap(name, make(lang, page)) + html.slice(j + b.length);
      }
      // The blocks above are written with LF; a page that uses CRLF keeps CRLF on every line.
      fs.writeFileSync(file, html.includes('\r\n') ? html.replace(/\r?\n/g, '\r\n') : html);
      console.log('wrote', path.relative(site, file));
    }
  }
}
