// The header and footer shared by every page of the site, in both languages.
// The pages are plain HTML files; this script keeps their header and footer identical.
// Change the menu, the contact address or the footer HERE, then run from the repository root:
//   node design-claude/source/site-chrome.js
// The menu runs from Home to Contact us. Contact us is a page of its own (contact.html): it holds what the
// contact section at the foot of every page held until December 2026, when the owner asked for a Home tab,
// a company-centred home page and a Contact us tab. The header has no button any more, and the collapsed menu
// (below 1024 px) no "Technical inquiry" button: Contact us, the last menu item, is the way to both.
// It rewrites the blocks between <!-- chrome:header:start --> / <!-- chrome:header:end -->
// and <!-- chrome:footer:start --> / <!-- chrome:footer:end --> in every page listed in PAGES.
'use strict';
const fs = require('fs');
const path = require('path');

const EMAIL = 'contact@aerotherm.co.kr';
const FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSeGKNxUqhjmuk2pWLAJkYr2NK5TtNXbAftReMm5hgQ-tCoKkw/viewform';

// [file name without .html, English menu label, Korean menu label], in menu order.
// "Contact us" is the owner's name for the tab and stays in English on the Korean pages.
const PAGES = [
  ['index', 'Home', '홈'],
  ['technology', 'Technology', '기술'],
  ['product', 'Product', '제품'],
  ['applications', 'Applications', '적용 분야'],
  ['resources', 'Resources', '자료실'],
  ['company', 'Company', '회사'],
  ['contact', 'Contact us', 'Contact us'],
];

// The addresses carry .nobr spans, so a line never breaks inside a street name or between the two unit numbers.
const T = {
  en: { skip: 'Skip to content', home: 'AeroTherm, home', menu: 'Open menu', nav: 'Main menu', lang: 'Language',
    koLabel: '한국어', enLabel: 'English, current language', footNav: 'Footer',
    address: 'Units 215 and 216, Papier Godeok, <span class="nobr">35 Godeokgukje 2-ro,</span> <span class="nobr">Pyeongtaek-si,</span> <span class="nobr">Gyeonggi-do,</span> <span class="nobr">Republic of Korea</span>' },
  ko: { skip: '본문으로 건너뛰기', home: 'AeroTherm, 홈으로', menu: '메뉴 열기', nav: '주 메뉴', lang: '언어',
    koLabel: '한국어, 현재 언어', enLabel: 'English', footNav: '바닥글 메뉴',
    address: '경기도 평택시 고덕국제2로 35, <span class="nobr">파피에르고덕 215·216호</span>' },
};

const assets = (lang) => (lang === 'ko' ? '../assets' : 'assets');
// A label the Korean menu keeps in English ("Contact us") is marked lang="en" there.
const links = (lang, page, indent, pages) => pages.map(([file, en, ko]) => {
  const attrs = (file === page ? ' aria-current="page"' : '') + (lang === 'ko' && ko === en ? ' lang="en"' : '');
  return `${indent}<li><a href="${file}.html"${attrs}>${lang === 'ko' ? ko : en}</a></li>`;
}).join('\n');

function header(lang, page) {
  const t = T[lang], a = assets(lang);
  const ko = lang === 'ko' ? `${page}.html` : `ko/${page}.html`;
  const en = lang === 'ko' ? `../${page}.html` : `${page}.html`;
  return `<a class="skip-link" href="#main">${t.skip}</a>

<header class="site-header">
  <div class="container site-header__inner">
    <a class="logo" href="index.html" aria-label="${t.home}"><img src="${a}/img/logo.webp" width="581" height="144" alt="AeroTherm"></a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">
      <span class="nav-toggle__bars" aria-hidden="true"></span>
      <span class="visually-hidden">${t.menu}</span>
    </button>
    <nav class="site-nav" id="site-nav" aria-label="${t.nav}">
      <ul>
${links(lang, page, '        ', PAGES)}
      </ul>
    </nav>
    <div class="lang" role="group" aria-label="${t.lang}">
      <a href="${ko}" lang="ko" hreflang="ko"${lang === 'ko' ? ' aria-current="true"' : ''} aria-label="${t.koLabel}">KO</a>
      <span aria-hidden="true">/</span>
      <a href="${en}" lang="en" hreflang="en"${lang === 'en' ? ' aria-current="true"' : ''} aria-label="${t.enLabel}">EN</a>
    </div>
  </div>
</header>`;
}

function footer(lang, page) {
  const t = T[lang], a = assets(lang);
  return `<footer class="site-footer">
  <div class="container">
    <div class="site-footer__inner">
      <div class="site-footer__brand">
        <a class="logo" href="index.html" aria-label="${t.home}"><img src="${a}/img/logo.webp" width="581" height="144" loading="lazy" alt="AeroTherm"></a>
        <address>${t.address}<br><a href="mailto:${EMAIL}">${EMAIL}</a></address>
      </div>
      <nav class="footer-nav" aria-label="${t.footNav}">
        <ul>
${links(lang, page, '          ', PAGES.slice(1))}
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
