// The header and footer shared by every page of the site, in both languages, and everything that names the
// site's own address: the canonical and hreflang links in each page's head, sitemap.xml and robots.txt.
// The pages are plain HTML files; this script keeps those parts identical.
// Change the menu, the contact address, the footer or the site's address HERE, then run from the repository root:
//   node design-claude/source/site-chrome.js
// The menu runs from Home to Contact us. Contact us is a page of its own (contact.html): it holds what the
// contact section at the foot of every page held until December 2026, when the owner asked for a Home tab,
// a company-centred home page and a Contact us tab. The header has no button any more, and the collapsed menu
// (below 1024 px) no "Technical inquiry" button: Contact us, the last menu item, is the way to both.
//
// Korean is the default language: its pages sit at the top of site/ and the English ones in site/en/ (the owner's
// request of 31 December 2026, so that the bare domain opens the Korean home page). Until then English was at the
// top and Korean in site/ko/; site/ko/ now holds seven small pages that send an old Korean address to its new one.
//
// It rewrites the blocks between <!-- chrome:head:start --> / <!-- chrome:head:end -->,
// <!-- chrome:header:start --> / <!-- chrome:header:end --> and <!-- chrome:footer:start --> / <!-- chrome:footer:end -->
// in every page listed in PAGES, the header and footer of site/404.html, and writes site/ko/*.html,
// site/sitemap.xml, site/robots.txt and site/hidden-pages.txt whole.
'use strict';
const fs = require('fs');
const path = require('path');

const ORIGIN = 'https://aerotherm.co.kr';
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

// Pages that are not public for now. A page named here keeps its files in site/, so it can still be opened and
// worked on locally, but it is left out of the menu, the footer, the sitemap and site/ko/, and its files are
// listed in site/hidden-pages.txt, which the deploy workflow (.github/workflows/pages.yml) reads to take them
// out of the published site. To publish a page again, take its name out of this list and run this script.
//   product: hidden on 31 December 2026 at the owner's request, until more test data is in.
const HIDDEN = ['product'];
const SHOWN = PAGES.filter(([page]) => !HIDDEN.includes(page));

// The addresses carry .nobr spans, so a line never breaks inside a street name or between the two unit numbers.
const T = {
  en: { skip: 'Skip to content', home: 'AeroTherm, home', menu: 'Open menu', nav: 'Main menu', lang: 'Language',
    koLabel: '한국어', enLabel: 'English, current language', footNav: 'Footer',
    address: 'Units 215 and 216, Papier Godeok, <span class="nobr">35 Godeokgukje 2-ro,</span> <span class="nobr">Pyeongtaek-si,</span> <span class="nobr">Gyeonggi-do,</span> <span class="nobr">Republic of Korea</span>' },
  ko: { skip: '본문으로 건너뛰기', home: 'AeroTherm, 홈으로', menu: '메뉴 열기', nav: '주 메뉴', lang: '언어',
    koLabel: '한국어, 현재 언어', enLabel: 'English', footNav: '바닥글 메뉴',
    address: '경기도 평택시 고덕국제2로 35, <span class="nobr">파피에르고덕 215·216호</span>' },
};

// The folder of a language's pages inside site/, and the way from one of its pages to assets/.
const folder = (lang) => (lang === 'en' ? 'en' : '');
const assets = (lang) => (lang === 'en' ? '../assets' : 'assets');
// The full address of a page. A home page is named by its folder, not by index.html.
const address = (lang, page) => `${ORIGIN}/${lang === 'en' ? 'en/' : ''}${page === 'index' ? '' : `${page}.html`}`;

// The page a missing address gets (site/404.html, in Korean with one line of English). GitHub Pages shows it at
// whatever address was asked for, in any folder, so every link and asset in it starts at the top of the site
// ("/…") instead of being relative. It is not in PAGES: no menu entry, no English twin, no canonical link, not
// in the sitemap. This script writes its header and footer only.
const NOT_FOUND = '404';
// Where a page's own links start, and the way from it to assets/.
const top = (page) => (page === NOT_FOUND ? '/' : '');
const assetsOf = (lang, page) => (page === NOT_FOUND ? '/assets' : assets(lang));

// A label the Korean menu keeps in English ("Contact us") is marked lang="en" there.
const links = (lang, page, indent, pages) => pages.map(([file, en, ko]) => {
  const attrs = (file === page ? ' aria-current="page"' : '') + (lang === 'ko' && ko === en ? ' lang="en"' : '');
  return `${indent}<li><a href="${top(page)}${file}.html"${attrs}>${lang === 'ko' ? ko : en}</a></li>`;
}).join('\n');

// The links that tell a search engine which address is the page's own and which page is its other language.
// A reader with no language preference (x-default) gets the Korean page.
// Ownership checks for the search consoles (the owner registered the site on 31 December 2026).
// Both services read the tag on the page at the top of the domain, so only the Korean home carries them.
// They have to stay on the page for as long as the site is registered.
const VERIFY = [
  ['google-site-verification', 'vVfMPdPFxbx9Pej7vbGW3dN63_SmXUw0g6D6N7TWhnc'],
  ['naver-site-verification', '2d24f97899a9469de37ea3a422fd616f8b808866'],
];

function head(lang, page) {
  const links = `<link rel="canonical" href="${address(lang, page)}">
<link rel="alternate" hreflang="ko" href="${address('ko', page)}">
<link rel="alternate" hreflang="en" href="${address('en', page)}">
<link rel="alternate" hreflang="x-default" href="${address('ko', page)}">`;
  if (lang !== 'ko' || page !== 'index') return links;
  return `${links}\n${VERIFY.map(([name, content]) => `<meta name="${name}" content="${content}">`).join('\n')}`;
}

function header(lang, page) {
  const t = T[lang], a = assetsOf(lang, page);
  // The not-found page has no twin in the other language: its switch leads to the two home pages.
  const lost = page === NOT_FOUND;
  const ko = lost ? '/index.html' : lang === 'ko' ? `${page}.html` : `../${page}.html`;
  const en = lost ? '/en/index.html' : lang === 'ko' ? `en/${page}.html` : `${page}.html`;
  return `<a class="skip-link" href="#main">${t.skip}</a>

<header class="site-header">
  <div class="container site-header__inner">
    <a class="logo" href="${top(page)}index.html" aria-label="${t.home}"><img src="${a}/img/logo.webp" width="581" height="144" alt="AeroTherm"></a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">
      <span class="nav-toggle__bars" aria-hidden="true"></span>
      <span class="visually-hidden">${t.menu}</span>
    </button>
    <nav class="site-nav" id="site-nav" aria-label="${t.nav}">
      <ul>
${links(lang, page, '        ', SHOWN)}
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
  const t = T[lang], a = assetsOf(lang, page);
  return `<footer class="site-footer">
  <div class="container">
    <div class="site-footer__inner">
      <div class="site-footer__brand">
        <a class="logo" href="${top(page)}index.html" aria-label="${t.home}"><img src="${a}/img/logo.webp" width="581" height="144" loading="lazy" alt="AeroTherm"></a>
        <address>${t.address}<br><a href="mailto:${EMAIL}">${EMAIL}</a></address>
      </div>
      <nav class="footer-nav" aria-label="${t.footNav}">
        <ul>
${links(lang, page, '          ', SHOWN.filter(([file]) => file !== 'index'))}
        </ul>
      </nav>
      <div class="site-footer__legal">
        <p>© 2026 AeroTherm</p>
      </div>
    </div>
  </div>
</footer>`;
}

// The page left at an old Korean address (site/ko/<page>.html): it sends the reader on to the same page at the
// top of the site, keeping the #section of the address, and names the new address as its canonical one.
function moved(page) {
  const to = `../${page}.html`;
  return `<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AeroTherm</title>
<link rel="canonical" href="${address('ko', page)}">
<meta http-equiv="refresh" content="0; url=${to}">
<script>location.replace('${to}' + location.hash);</script>
</head>
<body>
<p>이 페이지는 <a href="${to}">새 주소</a>로 옮겨졌습니다.</p>
</body>
</html>
`;
}

// Every public page in both languages, each with its other language, for search engines.
function sitemap() {
  const urls = [];
  for (const [page] of SHOWN) {
    for (const lang of ['ko', 'en']) {
      urls.push(`  <url>
    <loc>${address(lang, page)}</loc>
    <xhtml:link rel="alternate" hreflang="ko" href="${address('ko', page)}"/>
    <xhtml:link rel="alternate" hreflang="en" href="${address('en', page)}"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="${address('ko', page)}"/>
  </url>`);
    }
  }
  return `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
${urls.join('\n')}
</urlset>
`;
}

// Every page may be read by every crawler; the file is there to name the sitemap.
const robots = () => `User-agent: *\nAllow: /\n\nSitemap: ${ORIGIN}/sitemap.xml\n`;

// The files of the hidden pages, as paths from the top of site/, for the deploy workflow to take out.
const hiddenFiles = () => HIDDEN.flatMap((page) => ['ko', 'en'].map((lang) => path.posix.join(folder(lang), `${page}.html`)));

const wrap = (name, html) => `<!-- chrome:${name}:start -->\n${html}\n<!-- chrome:${name}:end -->`;

module.exports = { PAGES, HIDDEN, SHOWN, ORIGIN, EMAIL, FORM, address, head, header, footer, wrap, assets, folder, hiddenFiles };

if (require.main === module) {
  const site = path.join(__dirname, '..', '..', 'site');
  const rewrite = (file, lang, page, blocks) => {
    let html = fs.readFileSync(file, 'utf8');
    for (const [name, make] of blocks) {
      const a = `<!-- chrome:${name}:start -->`, b = `<!-- chrome:${name}:end -->`;
      const i = html.indexOf(a), j = html.indexOf(b);
      if (i < 0 || j < 0) throw new Error(`${file}: ${name} markers not found`);
      html = html.slice(0, i) + wrap(name, make(lang, page)) + html.slice(j + b.length);
    }
    // The blocks above are written with LF; a page that uses CRLF keeps CRLF on every line.
    fs.writeFileSync(file, html.includes('\r\n') ? html.replace(/\r?\n/g, '\r\n') : html);
    console.log('wrote', path.relative(site, file));
  };
  const blocks = [['head', head], ['header', header], ['footer', footer]];
  for (const lang of ['ko', 'en']) {
    for (const [page] of PAGES) rewrite(path.join(site, folder(lang), `${page}.html`), lang, page, blocks);
  }
  // The not-found page has no head block: it names no address of its own.
  rewrite(path.join(site, `${NOT_FOUND}.html`), 'ko', NOT_FOUND, blocks.slice(1));
  fs.mkdirSync(path.join(site, 'ko'), { recursive: true });
  for (const [page] of PAGES) {
    const stub = path.join(site, 'ko', `${page}.html`);
    if (HIDDEN.includes(page)) {
      // An old address must not send the reader on to a page that is not published.
      fs.rmSync(stub, { force: true });
      continue;
    }
    fs.writeFileSync(stub, moved(page));
    console.log('wrote', path.join('ko', `${page}.html`));
  }
  fs.writeFileSync(path.join(site, 'sitemap.xml'), sitemap());
  fs.writeFileSync(path.join(site, 'robots.txt'), robots());
  // One path a line, LF only: the deploy workflow reads this file line by line.
  fs.writeFileSync(path.join(site, 'hidden-pages.txt'), hiddenFiles().map((file) => `${file}\n`).join(''));
  console.log('wrote sitemap.xml, robots.txt and hidden-pages.txt');
}
