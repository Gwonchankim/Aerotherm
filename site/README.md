# AeroTherm homepage

A static site in two languages: six pages and a data sheet in English (`*.html`) and the same seven in Korean (`ko/*.html`), sharing `assets/` (CSS, JavaScript, fonts, images). No framework and no build step. Open any file from disk or serve the folder from any static server. Pushing changes under `site/` to the default branch publishes them to GitHub Pages (`.github/workflows/pages.yml`).

```text
site/
├── index.html                home: navy hero whose 3D clip follows the scroll, the scroll-driven comparison scene, key figures, short technology and applications previews
├── technology.html           the three ways the board limits heat
├── product.html              specification, custom options (#custom), test data (#evidence), comparison with microporous boards (#compare), related standards (#standards)
├── applications.html         the five positions (#scope), cell formats (#cells), EV pack (#ev), ESS rack and container wall (#ess), scenarios (#scenarios), what to tell us (#fit)
├── resources.html            test documents and the data sheet (#documents), FAQ (#faq), news (#news)
├── company.html              about (#about), R&D (#rd), technical support (#support)
├── datasheet.html            the one-page preliminary data sheet (written by design-claude/source/datasheet.js)
├── ko/                       the same seven pages in Korean
├── assets/
│   ├── css/styles.css        design tokens (custom properties) and all styles
│   ├── css/datasheet.css     the data sheet on screen and in print (one A4 page)
│   ├── js/main.js            video playback and controls, the home scroll hero and scroll scene, menu, header, fade-in, EN/KO interface text
│   ├── fonts/                Manrope and Inter (WOFF2), Pretendard for Hangul, with their OFL licenses
│   ├── img/                  the logo, the favicon and the "AeroTherm™" word mark, WebP illustrations and application renders, the product still, the video posters
│   ├── video/                hero, comparison, radiation, Knudsen and application videos (WebM and MP4), rendered in design-claude/render3d
│   └── docs/                 the data sheet as PDF, one per language
└── review/                   screenshots of the built pages (taken by design-claude/source/review-shots.js)
```

Every page ends with the same contact section (`#contact`), so the header button "Contact us" works on all of them.

### Header and footer

The header and footer of all twelve pages come from one file, `design-claude/source/site-chrome.js`. To change the menu, the contact address or the footer, edit that file and run `node design-claude/source/site-chrome.js` from the repository root. It rewrites the blocks between the `<!-- chrome:header:… -->` and `<!-- chrome:footer:… -->` markers in each page. Do not edit those blocks by hand; the next run overwrites them.

The menu ends with a "Request a sample" button (`.site-nav__cta`, the Google Form in a new tab). It shows only where the menu is collapsed, below 1024 px, because the header's "Contact us" button is hidden there; before this a phone visitor had no inquiry button in the header. From 1024 to 1199 px the gaps between the links tighten, or the five English links wrapped onto a second line.

### Application figures

The five small line figures in the Applications strip (`#scope`) are drawn by `design-claude/source/application-figures.js`. Run `node design-claude/source/application-figures.js` from the repository root: it writes each figure as inline SVG between `<!-- fig:NAME:start -->` and `<!-- fig:NAME:end -->` in `applications.html` of both languages. Do not edit the SVG by hand.

- One figure per position (`scope-cell`, `scope-module`, `scope-pack`, `scope-rack`, `scope-container`). They sit next to their text and are hidden from screen readers. They carry no text, so both languages share them, and they are concept drawings with exaggerated board thickness.
- The four larger line figures (prismatic, pouch, rack, containers) are gone: the owner supplied photoreal renders for those places in December 2026 (see "Application renders"). The home page's applications strip no longer uses line figures either; it shows crops of the renders (`scope-*-480.webp`).

### Application renders

Nine photoreal concept renders illustrate Applications, the home strip and the product page's custom block. The files as received are in `design/assets/` (`application-*-render.webp`, 1672 × 941; the EV one is a PNG). `python design-claude/source/application_renders.py [scene ...]` (Pillow only) writes the page files `assets/img/application-<scene>-render-640.webp` and `-1280.webp`, and the five strip crops `assets/img/scope-<name>-480.webp` (480 × 264). For each render it measures the median colour of a 16 px border and scales the channels so that border becomes the page background `#F6F9FB`, capped at 7 % so the picture's colours do not shift; `pouch-detail` fills its frame and is left as it is.

| Scene | Where it is used |
| --- | --- |
| `ev` | Applications, prismatic-cell card (`#cells`) |
| `pouch` | Applications, pouch-cell card (`#cells`) |
| `pack-levels` | Applications, EV pack (`#ev`) |
| `ess-container` | Applications, ESS wide card (`#ess`); home strip, container |
| `ess-rack` | Applications, ESS rack card; home strip, rack |
| `ess-site` | Applications, neighbouring-container card |
| `pack-modules` | home strip, pack |
| `pouch-module` | home strip, module |
| `pouch-detail` | home strip, between cells; Product, custom block (`#custom`) |

They are concept renders, not photographs of a product or a test, and the notes under them say so. Known liberties: in the EV render the front busbar is drawn as one rail across several cells and the lifted board passes under it; in the rack render one module is drawn slid out only so the inside shows. The earlier ESS render (`application-ess-render-*.webp`, a small cabinet with a module pulled out like a drawer) was removed when the rack render replaced it.

### The scroll-driven hero on the home page

The home hero is navy, and its 3D clip follows the scroll: at the top the five cells stand alone; as the visitor scrolls, the four AeroTherm boards come down between them one by one and the cells close up. The owner asked for this in December 2026.

- It runs where the screen is at least 960 px wide and 680 px tall, motion is allowed and Save-Data is off. A short script in the `<head>` of both home pages checks that before the first paint and puts `scroll-hero` on `<html>`; the CSS then makes the hero 250vh tall and pins `.hero__pin` under the header. `main.js` (`initHeroScroll`) swaps the loop's sources for `assets/video/hero-dark-scrub.mp4`, keeps it paused, and moves it to the moment the scroll position stands for, easing toward it. A line under the clip names the step, and a thin bar shows how far it has run.
- `hero-dark-scrub.mp4` is frames 13 to 119 of the hero animation (0.5 to 4.9 s: the boards go in and the cells close up, with no fault), encoded with a keyframe every 3 frames. Until its first frame is ready the same frame shows as a still (`assets/img/hero-dark-start.webp`), so nothing flashes.
- If the pinned layout would not fit the screen (the text column taller than the pin), the script takes `scroll-hero` off again and the hero behaves as below. The same happens if the window is later resized too small or reduced motion is turned on. While pinned, the headline is capped at 8vh so the longer English text still fits a 1280 × 720 screen; at 1024 × 768 Korean pins and English falls back.
- Everywhere else (phones, short windows, reduced motion, Save-Data) the hero is one screen with the looping clip `hero-dark.webm` / `.mp4` and its play/pause button, as before: the whole 9 s story, including the fault that stops at the boards. Without JavaScript the poster `hero-dark-poster.webp` is the still.
- The frames are the same Blender render as the light clip, composited on the navy `#102A43` (`post.py --bg 102A43`). A CSS mask fades the edges of the clip, so a decoder that shows the navy a shade off leaves no visible rectangle.
- To check the scroll behaviour, serve the site from a server that answers Range requests (python's `http.server` does not), in a browser where reduced motion is off. On Windows, a browser reports reduced motion whenever Settings > Accessibility > Visual effects > Animation effects is off; the machine this was built on has it off, so the checks emulated `prefers-reduced-motion: no-preference` through the DevTools protocol.

### The scroll scene on the home page

On screens at least 900 px wide and 620 px tall, the "One fault, two outcomes" section stays in place while the visitor scrolls, and the scroll position plays both comparison videos together. It uses `assets/video/compare-with-scrub.mp4` and `compare-without-scrub.mp4`, copies encoded with a keyframe every 3 frames so they can be stepped smoothly (`ffmpeg -i IN -c:v libx264 -preset slow -crf 23 -g 3 -bf 0 -pix_fmt yuv420p -movflags +faststart OUT`). If the comparison videos are rendered again, make these two copies again. The current copies were encoded with those options straight from the frames of the 624 × 480, 9.25 s pouch-cell clips, with the same fades as the clips. On smaller screens, with reduced motion, or with data saving on, the section is the ordinary player with its own controls.

## Temporary values that need real AeroTherm data

Every fact that AeroTherm has not yet supplied is filled with a **temporary value**, made up so the layout can be judged with realistic content. None of them is a measurement or a confirmed fact. Each one is wrapped in `<span class="ph ph--temp" data-token="…">` and shows a dotted underline on the page; search the HTML files for `ph--temp` to find them all (`grep -rn "ph--temp" site --include=*.html`). The four large numbers in the navy band on the home page (token `figure`) repeat values from the product page and must change with them. Replace each with the real value and remove the `ph ph--temp` classes, or remove the item, before the page is published as fact.

| Token (`data-token`) | Where | Temporary value | What is needed |
| --- | --- | --- | --- |
| `thermal_conductivity` | Technology, conductivity panel; Product spec table | 0.020 W/m·K | AeroTherm's measured thermal conductivity |
| `test_conditions` | Technology, conductivity panel | 25 °C, heat flow meter, ASTM C518 | Conditions of that measurement |
| `conductivity_source` | Technology, conductivity panel | "published supplier data sheets…" | A citable source for the 0.011–0.023 W/m·K range, or remove the range |
| `material_grade` | Product spec table | AT-1000 | Grade or product designation |
| `thickness` | Product spec table; Product custom options; Applications, prismatic scenario | 1.0 to 5.0 mm | Board thickness or range |
| `dimensions` | Product spec table; Product custom options | Up to 300 × 150 mm, cut to cell size | Board sizes offered |
| `custom_shape` | Product custom options (thickness, size and shape); Applications, pouch-cell card and pouch scenario | Board for prismatic cells and a thin sheet for pouch cells; cut-outs for terminals and vents to the drawing | The forms actually supplied and the machining actually offered |
| `custom_finish` | Product custom options (surface finish); Applications, pouch scenario; FAQ answer on dust | Bare board, film-encapsulated, or with an adhesive layer | The finishes actually offered, with film and adhesive types |
| `wall_panel` | Product custom options (large areas); Applications, ESS container wall card and container scenario | Boards joined or layered into panels 10 to 30 mm thick | How wall, lid and barrier panels are really built, and their thickness |
| `density` | Product spec table | 250 kg/m³ | Density |
| `radiation_blocking` | Product spec table | 0.045 W/m·K at 800 °C | The measured figure |
| `temperature_range` | Product spec table | −40 to 1,000 °C | Service temperature range |
| `spec_methods` | Product spec table, "Test method" column | ASTM C303, C518, D5470, C177, C165; IEC 62631-3-1, IEC 60243-1; UL 94; in-house hot-plate test | The method actually used for each row |
| `spec_conductivity_pressed` | Product spec table; FAQ answer on compression | 0.026 W/m·K at 25 °C under 0.9 MPa | Conductivity measured under cell-stack pressure |
| `spec_hotplate` | Product spec table, the only row split by thickness | 245 / 180 / 140 °C for 1 / 2 / 3 mm after 10 minutes on a 600 °C hot plate | Measured cold-face temperatures; the 2 mm value must match `test_hotplate` |
| `spec_compression` | Product spec table | 15 % at 0.3 MPa, 27 % at 1.0 MPa | Measured compression; must agree with the compression chart |
| `spec_insulation_resistance` | Product spec table | ≥ 500 MΩ at 1,000 V DC for 60 s | Measured value and method |
| `spec_leakage_current` | Product spec table | ≤ 1 mA at 3,500 V DC for 60 s | Measured value and method |
| `spec_flammability` | Product spec table | V-0 (test planned) | The UL 94 result once tested; must agree with `certifications` |
| `spec_basis` | Product spec table, note under the table | Measured on the bare board, without film or adhesive | What the specimens actually were |
| `thermal_test_methods` | R&D, "Thermal evaluation" | ASTM C518, ASTM C177, 600 °C hot-plate test | Test methods actually used |
| `patents` | R&D, "Patents" | One Korean application in preparation | Real patent or application details, or remove the item |
| `certifications` | R&D, "Certifications" | Planned: UL 94 V-0, RoHS, REACH | Certifications held or really planned, or remove the item |
| `standards_status` | Product, related standards table (`#standards`), "Status" column | "Planned" for UL 94, ASTM C518 / C177 and RoHS / REACH; "Samples and data supplied" for UL 9540A, IEC 62619 and GB 38031 / UN GTR 20 | The real test plan and status for each standard; must agree with `certifications` and `spec_flammability` |
| `support` | Company, technical support (`#support`), "Samples" | Cut to the cell size in Pyeongtaek and sent | Where and how samples are really made and sent |
| `news_2_title`, `news_2_summary`, `news_2_date` | News, second card (Research) | First hot-plate evaluation, November 2026 | A real news item, or remove the card |
| `news_3_title`, `news_3_summary`, `news_3_date` | News, third card (Announcements) | Sample program opens, December 2026 | A real news item, or remove the card |

### Test data, comparison and FAQ (also temporary)

These sections were added for the redesign and are filled with temporary values in the same way (`ph--temp`, dotted underline). The Test data section also carries a visible tag saying so.

| Token (`data-token`) | Where | What is needed |
| --- | --- | --- |
| `test_hotplate`, `test_conductivity`, `test_compression` and their `…_conditions` | Test data, the key figure and the conditions line of each chart | Measured results, specimen and conditions |
| `test_methods` | Test data, "How the tests are run" | The methods actually used |
| `compare` | Comparison table, AeroTherm column | Measured AeroTherm values |
| `faq` | FAQ, the answers on sizes, on testing, on high temperature and on dust | Confirmed sizes and tests; data above 800 °C; what is done about dust |

- **The chart lines are temporary too.** The AeroTherm series and the "board without radiant-heat blocking" series are made up; only the still-air line is real (textbook values at atmospheric pressure). The data sits at the top of `design-claude/source/evidence-charts.js`. Put the measured points there and run `node design-claude/source/evidence-charts.js` from the repository root: it redraws the three charts and their value tables in `product.html` and `ko/product.html`, between the `<!-- chart:… -->` markers.
- **The microporous column of the comparison table is real, and each value carries a numbered source** listed under the table (the makers' public pages, read in December 2026): 0.020 to 0.025 W/m·K at room temperature (Flamebor, Promat), 0.035 to 0.039 W/m·K at 800 °C (Promat; Unicorn gives 0.038 or less), 350 kg/m³ (Flamebor), boards from 0.8 to 1 mm, UL 94 V-0 (Flamebor, Unicorn). The earlier range for 800 °C, 0.038 to 0.050, was replaced because no public page that could be linked gives 0.050. Check the values again before publishing. **With these sources the temporary AeroTherm value at 800 °C (0.045 W/m·K) is worse than the microporous range**, so the table now shows AeroTherm ahead on density only and level at room temperature; the row is the product's main claim, so the table should not be published as it stands until the measured value is in. No competitor wording, image or logo is used.
- **Scenarios** (Applications, `#scenarios`) are three hypothetical cases (prismatic module, pouch module, container wall), each as background, task, approach and expected effect. Every card is tagged "Scenario" and the section lead says they are not customer cases. Replace them with real cases only with the customer's consent.
- **Related standards** (Product, `#standards`) separates tests on the board itself (UL 94, ASTM C518 / C177, RoHS / REACH) from tests a customer runs on a pack or system (UL 9540A, IEC 62619, GB 38031 / UN GTR 20), for which AeroTherm can only supply specimens and data. The "Status" column is temporary (`standards_status`).
- **Technical support** (Company, `#support`) says drawings are reviewed, samples are cut to size and tests are supported. There are no certificates, patent numbers or facility photos on the page yet; add them when they exist.
- **Test video**: Resources lists it as "in preparation". Add the link when footage of a real test exists.
- **The data sheet** (`datasheet.html` and the PDFs in `assets/docs/`) is marked "Preliminary" and carries the same temporary values as the product page, with a visible note. It is generated: `node design-claude/source/datasheet.js --pdf` copies the specification table, its note and the test-method list out of `product.html` in each language and prints the PDFs with headless Edge or Chrome (one A4 page each). Run it again whenever the product page's values change; do not edit `datasheet.html` by hand. The PDFs are printed from a copy of the page whose logo is not a link, and the script throws away a PDF that holds a `file://` address: printed straight from disk, the logo's relative link became a `file://` address with the path of the local folder in it (the PDFs of the first December 2026 commit had this).
- The five positions in Applications and on the home page (between cells, between modules, pack, ESS rack, ESS container) describe where the board can go, not what has been tested. Between cells is marked "Core use" and the other four "Custom". Module, pack, rack and container-wall use have no test data yet; each is phrased as an aim, and the page says performance has to be confirmed by a test on that structure. Before publishing as fact, AeroTherm needs to confirm which positions it really offers, the container-wall build-up and thickness (`wall_panel`), and the fire test planned for it.

Not tokens, but still open:

- **Inquiries** go to a Google Form. The Contact section is a heading, one sentence, a single "Contact us" button that goes to the form in the same tab, and the email of the person in charge (contact@aerotherm.co.kr, a mailto link); the hero's "Request a sample" button opens the form in a new tab, and so do the button at the end of the collapsed menu and the one in Applications (`#fit`). All use the plain form link for now. When there is a pre-filled link with the inquiry type set to "샘플 요청" (form editor › ⋮ › Get pre-filled link), put it on the hero button. The English page uses the same, Korean form until there is an English one. The same email is in the footer and in the FAQ answer on samples. There is no street address or phone on the page; the footer names Pyeongtaek only.
- **Evidence for the radiation claim.** Infrared-shielding additives are also used in other high-temperature silica insulation, so the Radiation panel calls the feature a "core function", not a differentiator. Comparative data measured under the same conditions (high-temperature conductivity, or a cell-to-cell propagation test such as UL 9540A for ESS or the GB 38031 thermal propagation test for EVs) would let the page say more.
- The two pages are separate files. A change to the copy or markup has to be made in both, and text set by script (the comparison's stage labels and the button labels) is in the `TEXT` table at the top of `assets/js/main.js`.

## Where the page departs from the design, and why

**Copy (revised after the review of the live page)**

- Headings say what each section contains, without trailing periods or two-fragment slogans, and no section has an eyebrow label above its heading.
- The company name is written "AeroTherm" in text. The supplied trademark image spells it the same way ("AeroTherm™"); the supplied logo spells it "AEROTherm". Both are used as images, as received.
- The convection-and-radiation explanation appears once in the hero (short) and once in Technology (in full). The About callout that repeated it is gone, and so are "highly effective", "suppress or stop" and "also called Aerotherm".
- Claims are phrased as design intent ("designed to keep heat from spreading") until there is test data.
- The pages no longer show the board only between prismatic cells. At the owner's request (December 2026) they say it also goes between pouch cells, at module and pack level, in ESS racks and on ESS container walls, and that the position and shape are worked out with the customer. Lining the inner walls, ceiling and doors of a container, so that a fire in one container does less to the next, is now an application of its own; earlier the pages mentioned containers only as a consequence of stopping propagation between cells. It is written as an aim, not a result.
- The Knudsen panel says the effect is the drop in heat conduction through the gas, and states the conditions of the ~70 nm mean free path (room temperature, atmospheric pressure), so it is not read as the pore size.
- The conductivity panel is titled for room temperature, shows the range once, asks for a source and AeroTherm's own value with its test conditions, and notes that thermal-runaway performance is a separate test. The "more than twice styrofoam or glass wool" sentence is removed until it can name the specimens and method.
- Self-describing notes ("conceptual illustration", "placeholder", "not connected", the font licence line) are removed.
- The board's infrared feature is called "radiant-heat blocking" (복사열 차단 기능) on both pages, in the radiation panel's columns, its body text, the Technology lead and the Product text, instead of "infrared-shielding additive" (적외선 차폐 첨가제), at the owner's request. One tag, "How it works: an illustration, not test data", sits right under the comparison's title.

**Layout and components**

- The product specification is a full-width table under the introduction: property, test method, and values for 1, 2 and 3 mm boards. A value that does not depend on thickness spans the three columns. Below 720 px each row stacks (property, method, values), and the thickness labels come from the cells' `data-th` attribute. The layout follows the specification tables of microporous battery sheets (Flamebor Battery Insulation, read in December 2026), which give a test standard for every row and add electrical insulation, conductivity under pressure and compression.
- The product page's hero has two buttons, "Request a sample" (the Google Form, new tab) and "View test documents" (`resources.html#documents`). When the data sheet exists, point the second button at it.
- Technology leads with the radiation panel. Both comparison figures (radiation and Knudsen) are two columns with their labels in HTML, so the text stays 13 to 14 px on a phone; the columns of both are 3D loops.
- The comparison's controls sit above the two videos. Below 820 px only one video shows at a time, with a switch ("No board" / "With AeroTherm") that keeps the same moment.
- About shows three facts (founded, location, applications) instead of an icon row. The R&D lab render is removed until there are real sample or test photos.
- The hero's two buttons sit side by side. The Contact section is one button to the Google Form; the unconnected form, the place block and the contact details are removed.
- The header is sticky, and its links collapse into a menu below 1024 px.
- Applications is built around five positions, in the order a battery system is built up: between cells, between modules, pack, ESS rack, ESS container. One card (`.scope`) shows all five with a small figure each; it is also the applications block of the home page, with one line per position. It is five columns from 1200 px, two columns from 640 px (the core position spans the first row) and one column on a phone, with the figure beside the text. Under it, Applications has cell formats (prismatic and pouch), the EV pack, the ESS rack and container wall, and a short list of what to tell us with the sample button.
- Applications is illustrated with the owner's photoreal concept renders (see "Application renders"): one card each for prismatic and pouch cells, a wide card for the EV pack and one for the ESS container, each with its list of places beside the picture, and cards for the ESS rack and for protecting the neighbouring container. Under them, three scenario cards (`#scenarios`) each open with a looping 3D clip and set out background, task, approach and expected effect.
- The product page has a "custom options" block (`#custom`) between the specification and the test data: thickness, size and shape, surface finish, and large areas, beside a close-up render of the sheet between pouch cells. All four are temporary values.
- Under the comparison table the product page lists the three public sources by number and links to the FAQ; after it comes the related-standards table (`#standards`). Below 720 px that table turns into one block per standard (name and status on a line, then what it covers and what is tested) instead of scrolling sideways, where the status column started off screen; its parts carry ARIA table roles because the rows become grids.
- Resources offers the preliminary data sheet as a PDF and as a page, lists the test video as in preparation, and has three more FAQ answers (high temperature, dust, compression). Company has a technical-support section (`#support`).
- The home hero is navy, the second dark band on the home page besides the key figures. The header stays light above it.

**Unslop polish**

- Polished with the unslop skill (`.claude/skills/unslop`, by Damir Sokolovsky, CC BY 4.0), in its polish mode: the palette, type families, layout and visuals stay.
- Labels are sentence case at weight 500, with no wide tracking. Headings are weight 500; only h1 and h2 keep tight tracking. "Core function" is a quiet text label instead of an uppercase pill, and the product kicker is gone.
- Technology: the radiation card spans the row (diagram left, text right from 1100 px), and the other three principles share the next row.
- Icons are static and take the secondary text color; only the diagrams that explain a mechanism move.
- The hero text is centred against the video. The Product section shows the boards going in between the cells, not the hero's module.
- Spacing and sizes sit on the 4 px grid, inner panels use a 4 px radius inside 8 px cards, and transitions share one curve (`--ease`).

**How-it-works videos**

- The technology heading and its lead (Home `#technology`, and the Technology page with its two meta descriptions) show the product name as the supplied trademark image (`img/aerotherm-tm.webp`, alternative text "AeroTherm™") where they used to say "aerogel board" and "the AeroTherm board". The owner asked for the name and then for the image in December 2026, and sent the image a second time with a capital T ("AeroTherm™"), which is the one in use. `.wordmark` sets the image in the line of text: 0.85 em high, its letters on the text's baseline. A meta description cannot hold an image, so the two on the Technology page say "AeroTherm™" in text. Everywhere else the pages still say "AeroTherm board".
- The hero video and the two comparison clips replace the canvas animations, after feedback that the code-drawn cells looked unconvincing. They are 3D renders (Blender, Cycles) from `design-claude/render3d/scene.py`, put on the page colour by `post.py`; `design-claude/render3d/HANDOFF.md` has the timings, the choices made and the checks. They are concept illustrations, not test data, keep the "How it works (illustration)" tag, and contain no text, numbers or logos.
- `assets/video/hero-dark` (home hero, on navy) and `assets/video/hero` (the same frames on the page colour, now the clip of the prismatic scenario card on Applications): 1040 × 800, 24 fps, a 9 s loop. The boards drop in one by one, the cells close up on them, the middle cell runs away and the heat stops at the boards. `hero-dark-scrub.mp4` is the part the scroll drives (see "The scroll-driven hero"). `compare-without` and `compare-with`: 624 × 480, 24 fps, 9.25 s, one fixed camera and one clock, with five pouch cells standing on edge (in December 2026 the owner asked for pouch cells here in place of the prismatic ones; the hero and the prismatic scenario clip keep their prismatic cells). Both open with the boards going in (0.4 to 2.6 s): in the "with" clip four boards drop into the gaps one by one, and the other clip keeps its gaps empty. The owner asked for AeroTherm to be easier to see in the "with" clip, so the camera sits high, the gap is drawn at 8 mm and each board stands a few millimetres proud of the cells; the seated boards show as white strips between the cells. The middle cell runs away from 3.0 s; without boards the heat reaches the neighbours and then the outer cells. Each is WebM (VP9) first with MP4 (H.264) as the fallback: hero-dark 358 KB / 610 KB, hero 380 KB / 597 KB, with 98 KB / 134 KB, without 95 KB / 142 KB (the scrub copies are 816 KB and 769 KB). `hero-dark-scrub.mp4` is 869 KB and is fetched only where the hero pins.
- Every video starts and ends on its background colour (the page colour, or navy for the home hero), so the loop never jumps. For the hero that meant the poster was swapped for an empty frame when the clip first started, so `main.js` starts each fresh load of the hero clip at 0.5 s, where the cells are fully visible; the loops after that play in full.
- The `<video>` elements have no `autoplay` attribute and use `preload="none"`. `main.js` loads and plays a video only when JavaScript runs, reduced motion is off and the video is near the screen, and pauses it off screen. Without JavaScript, the poster (`assets/img/*-poster.webp`) is the still and no video data is downloaded: the hero shows the blocked state, the comparison shows each outcome. With reduced motion or Save-Data on, the videos also start on their posters, but their play buttons stay, so a visitor can choose to watch. If the browser refuses to start a video by itself (autoplay blocked, as on a phone in low-power mode), its button turns to Play and one tap starts it.
- The hero has a pause button, as WCAG 2.2.2 requires for a looping video. The comparison clips share the "with" clip's clock; the other is re-aligned whenever it drifts more than 0.08 s. The scrubber runs from 0 to 8.6 s, the outcome, and the stage labels in `main.js` are in seconds of the clips.
- With reduced motion, a one-line note under the comparison says the videos start as still frames and that Play shows them; the buttons and the scrubber stay.
- The Product still (`product-insert-640.webp`, `-960.webp`) is the insert render, cropped to 4:3.
- Radiation panel: `radiation-without` and `radiation-with` (640 × 448: the 640 × 440 render with 4 px of page colour added top and bottom; 24 fps, a seamless 4 s loop with no fade; WebM 122 KB / 105 KB, MP4 170 KB / 151 KB) from `design-claude/render3d/scene_ir.py`. A magnified board slice between a hot cell and its neighbour; infrared is drawn as orange wave packets, as in the earlier SVG. Without the additive they cross the board and flash on the neighbour. With it, blue-grey grains scatter them in a seeded walk (each hit turns a packet and multiplies its brightness by 0.45): of 25 paths, 7 are absorbed, 8 go back, 9 leave by the ends and one reaches the neighbour faintly, so the picture shows a strong reduction, not a total block. Grain size, spacing and wavelength are exaggerated. The two loops have no shared clock and share one play/pause button under the columns; they play while on screen, and with reduced motion, Save-Data or no JavaScript the poster, a long exposure of every path, is the still until Play is pressed.
- Knudsen panel: `knudsen-air` and `knudsen-pores` (480 × 368, 24 fps, a seamless 4 s loop with no fade; WebM 26 KB / 33 KB, MP4 44 KB / 48 KB) from `design-claude/render3d/scene_kn.py`, between the same hot cell (left) and neighbour (right) as the radiation panel. In open air, seven molecules: one that touches the hot face leaves fast and orange, hands its speed on when it meets another head-on (equal masses swap velocities), and the one that reaches the neighbour flashes there and comes back slow and blue; ten collisions and seven arrivals per loop. With pores, a block cut open through six round pores with one molecule in each: a molecule only hits its pore wall, the two by the hot face are warm (amber) and a little faster, the other four stay blue, the block is warm near the hot face and fades fast, and nothing flashes on the neighbour, so the picture shows much less heat crossing, not none. Molecule size, speed and spacing are exaggerated (a real air molecule is about 0.4 nm). The panel is small (152 px per column at 1440 px, 104 px near 1100 px, 126 px on a phone), so there are few, large molecules. Its two loops have their own play/pause button and behave like the radiation loops; the posters are frames from 1.5 s.
- Application clips: `app-pouch` and `app-container` (624 × 480, 24 fps, a 5 s loop that fades in and out on the page colour) from `design-claude/render3d/scene_apps.py`, in the scenario cards on Applications with a play/pause button each (WebM 134 KB and 87 KB, MP4 203 KB and 144 KB). Pouch: eight pouch cells on a cooling plate, seven sheets come down between them one by one, and the stack closes up. Container: a 20 ft ESS container at 1:20 with the roof off; the walls are drawn as outer skin, AeroTherm panel and inner liner, the near wall's skin is cut away over most of its length, and six panels come down against the liner one by one. The wall is drawn much thicker than a real one so the layers read, and the pouch cells are blue-grey so the white sheets read against them; both are illustrations, not a specified construction. The posters are frames with a sheet or a panel still on its way down (frame 40 of the pouch clip, 45 of the container clip).
- Every video's width and height are multiples of 16 (hero 1040 × 800, comparison and application clips 624 × 480, radiation 640 × 448, Knudsen 480 × 368). The owner saw pink bars along the top of the 640 × 492 comparison clips; the files decoded cleanly in software, so the cause is taken to be a hardware decoder padding a height that is not a multiple of 8. This could not be reproduced here (software decoding only), so it needs a look on the owner's browser after deploying.

**Landing on #links**

- The page scrolls smoothly, and the web fonts reflow the page after the first jump to a `#section` link, which could leave the heading under the sticky header. Once the fonts and the page have loaded, `main.js` settles on the target again, instantly, unless the visitor has already scrolled.

**Logo**

- `logo.webp` is the logo the owner supplied in December 2026 (a blue drop with a red circle, "AEROTherm", "Thermal Insulation"), cut to its edges and made smaller (581 × 144, transparent background). `favicon.png` is its symbol alone (96 × 96). `aerotherm-tm.webp` is the supplied "AeroTherm™" word mark, cut to its edges (672 × 104). The files as received are in `design/assets/` (`logo-aerotherm-received.webp`, `trademark-aerotherm-received.png`). All are raster images; replace them with vector artwork when it is available. The earlier logo files (`logo.svg`, `logo-stacked.svg`, `favicon.svg`, traced from an older raster logo) were removed.
- The header, the footer and the data sheet use the same horizontal logo: in the header 36 px high below 1024 px, 40 px from 1024 px and 46 px from 1200 px (the bar stays 72 px tall); 208 px wide in the footer; 160 px wide on the data sheet. The favicon is the symbol alone. The logo's blue, red and grey are its own; the page palette is unchanged.

**Korean page**

- KO and EN in the header link the two pages; those links carry `hreflang`.
- **No page, script or PDF names the site's own web address.** The owner had it taken out everywhere in December 2026. That removed the `canonical` and `hreflang` links from every page's head (they need a full address), the address line under the contact address on the data sheet, and the link on the logo in the data sheet PDFs. When the site has its own domain, put the `canonical` and `hreflang` links back with that address.
- Hangul is set in Pretendard (SIL OFL), split by Unicode range so a visitor downloads only the files the page uses. Lines break between words (`word-break: keep-all`).

**Color and contrast (WCAG AA)**

- Secondary text is `#566C7D` and blue text `#2A6FAB`; the brand blue `#438CCB` is kept for graphics only.
- The videos keep the heat ramp itself (amber, orange, red); the radiation loops' infrared renders about `#EE742C`. The remaining SVG diagrams use their own 3:1 line colours.

**Fonts**

- The variable TTFs are subset to Latin and converted to WOFF2. The licenses ship next to the font files in `assets/fonts/`.
- The two font preloads are added by a short inline script, and only when the page is served over HTTP.

## Checks run

- Both pages in Chromium at 390 and 1440 px: no console errors, no horizontal scrolling, and both HTML files have balanced tags.
- Opening `#technology` lands with the heading below the sticky header (136 px from the top at 390 px, below a 72 px header; 192 px at 1440 px, below a 96 px header).
- With the 3D videos (both pages, Chromium): the hero plays from the WebM source and its button pauses it and relabels itself; the two comparison clips play within 0.01 s of each other; moving the scrubber to 4 s pauses both at 4.00 s and shows the "Venting" stage; the switch shows one clip at a time below 820 px and changes `aria-pressed`. With reduced motion, and with JavaScript off, every video stays on its poster with no video data loaded (`readyState` 0).
- When videos do not start by themselves (both pages, all four groups: hero, comparison, radiation, Knudsen): with reduced motion they wait on their posters with the button reading Play, and one click starts them; with `play()` refused unless there is a user gesture (emulating a phone in low-power mode), the button turns to Play and one click starts them. No page errors.
- Radiation loops (both pages): both play while the panel is on screen at 1440 and 390 px; with reduced motion and with JavaScript off they stay on their posters with no video data loaded. On the decoded loops there are 4,689 strong-orange pixels per frame between the board and the neighbour without the additive and 25 with it; t = 0 and t = 4 s render identically.
- Knudsen loops (both pages): both play from the WebM source while the panel is on screen at 1440, 1100 and 390 px, with no console errors and no sideways scroll. The molecule positions at t = 0 and t = 4 s are identical, and the step from the last frame to the first equals every other frame step. On the frames, warm pixels in the gap beyond the first pore column: 992 per frame in open air, none with pores. The decoded WebM and MP4 match the frames at about 39 to 40 dB PSNR; a hot molecule renders about `#EA5A28`.
- On the decoded videos: every orange pixel in the hero is on the middle cell. In the comparison clips (decoded from both WebM and MP4), sampled on each cell's front face: in the "with" clip only the middle cell turns warm (from 3.38 s) and the other four stay blue to the end; in the "without" clip the faces start to glow at 3.38 s (middle), 5.08 s (neighbours) and 6.67 / 6.79 s (outer cells). Each video's first and last frames match the page colour within 5 levels, and no comparison frame has a pink pixel in its top 8 rows.
- The English Knudsen labels fit their columns, and the diagram labels render at 13 to 14 px on a 390 px screen.
- After the applications rework (both languages, Chromium, at 1440, 820 and 390 px): Home, Applications and Product have no console errors and no sideways scroll; Applications shows all nine figures and the home strip its five; the four larger figures carry their description in the page's language. Below 1024 px the open menu ends with the "Request a sample" button (full width, white on navy), and at 1440 px that button is hidden and "Contact us" shows. `product.html#custom` lands with the heading 88 px from the top, below the 72 px header. The hero clip starts at 0.50 s (`loadedmetadata`, `seeked` and `playing` all at 0.50 s), and the frame there shows all five cells.
- The local preview (`python -m http.server`) does not answer Range requests, so Chromium treats the videos as not seekable there: the hero then starts at 0 s and scrubbing does nothing. Check anything that seeks a video on a server that supports Range (GitHub Pages does).

- After the navy scroll hero, the application clips, the data sheet and the additions to Product, Resources and Company (December 2026). All fourteen pages, in headless Edge over the DevTools protocol, at 1440 × 900 and 390 × 844, once with motion allowed and once with reduced motion: no console errors, no failed or 4xx requests, no broken images, no sideways scroll. Every page has balanced tags and no duplicate ids, and every internal link, anchor and file it names exists.
- Scroll hero (Range server, motion allowed): at 1440 × 900 the pin stays 72 px from the top while the page scrolls 1,422 px and the clip moves from 0 to 4.41 s; the step line changes at the times set in `main.js`. Korean pins at 960 × 680, 1024 × 768, 1280 × 720 and 1440 × 900; English pins at 1280 × 720, 1366 × 768 and 1920 × 1080 and falls back to the looping hero at 1024 × 768 and 960 × 680. With reduced motion the hero is the poster with its Play button.
- Application clips: all three play from the WebM source while on screen; a click on a clip's button pauses it and the button reads Play, and a second click plays it again. On the decoded files of the new videos the first and last frames are within 2 levels of the background (navy for the hero, the page colour for the clips).
- The English header at 1024 px is one line and 72 px tall (it was 99 px with the menu wrapped). The standards table at 375 px does not scroll sideways, in either language.
- Data sheet PDFs: one page each. (This line used to say the only address in them was the contact address. That check read only the uncompressed bytes; the logo link sat in a compressed stream as a `file://` address. Fixed and checked again below.) The print layout was looked at with print media emulated at A4 size; the PDF files themselves were not rendered to images (no PDF renderer here, and the browser's own viewer does not show in a headless screenshot).
- The screenshots in `review/` come from `node design-claude/source/review-shots.js` (serve `site/` from a Range-capable server first). It starts Edge or Chrome headless with a throwaway profile, with implicit sign-in and sync turned off, and closes the browser over the protocol: on Windows, Edge otherwise signs a new profile in with the Windows account, and ending the launcher process leaves the browser running.
- After the contact address changed to `contact@aerotherm.co.kr` and the comparison clips were rendered again with pouch cells (December 2026): no page, script or PDF holds the old address; each PDF is one page and its only links are the public home page and the contact address, read from the compressed streams as well as the plain bytes. All fourteen pages at 1440 and 390 px, with motion allowed and with reduced motion: no console errors, failed requests, broken images or sideways scroll.
- Pouch comparison, on the decoded WebM, MP4 and scrub copies (222 frames each): first and last frames are within 2 levels of the page colour. Sampled on the top of each cell: in the "with" clip only the middle cell turns warm (3.75 s) and the other four never do; in the "without" clip the tops turn warm at 3.71 s (middle), 5.42 s (neighbours) and 7.0 s (outer cells). The posters are frame 150 ("with") and frame 200 ("without"). In a browser with motion allowed: at 1440 × 900 the home scroll scene moves both clips together from 0 to 8.58 s with the stage line changing; on Technology both clips play within 0.01 s of each other; at 375 px one clip shows at a time and plays.
- After the supplied logo, the "AeroTherm™" word mark (checked again after the image with the capital T replaced the first one) and the removal of the site's address (December 2026): all fourteen pages at 1440 and 390 px, with motion allowed and with reduced motion: no console errors, failed requests, broken images or sideways scroll. The header is 72 px tall and one line at 390, 1024 (English), 1200 and 1440 px, with the logo 36, 40, 46 and 46 px high. The word mark stands on the heading's baseline in both languages at 1440 and 390 px (heading on one line at 1440 px, two lines in Korean and three in English at 390 px). Each PDF is one page and its only link is the contact address, read from the compressed streams as well as the plain bytes; no file in the repository holds the site's address.

Not checked: Safari and Firefox (only Chromium was available), screen readers, and the scroll hero under a real mouse wheel or trackpad (scroll positions were set by script).
