# AeroTherm homepage

A static single page in two languages: `index.html` (English) and `ko/index.html` (Korean), sharing `assets/` (CSS, JavaScript, fonts, images). No framework and no build step. Open either file from disk or serve the folder from any static server. Pushing changes under `site/` to the default branch publishes them to GitHub Pages (`.github/workflows/pages.yml`).

```text
site/
├── index.html                English page
├── ko/index.html             Korean page (same structure, translated text)
├── assets/
│   ├── css/styles.css        design tokens (custom properties) and all styles
│   ├── js/main.js            video playback and controls, menu, landing on #links, EN/KO interface text
│   ├── fonts/                Manrope and Inter (WOFF2), Pretendard for Hangul, with their OFL licenses
│   ├── img/                  logo and favicon (SVG), WebP illustrations, the product still, the video posters
│   └── video/                hero, comparison, radiation and Knudsen videos (WebM and MP4), rendered in design-claude/render3d
└── review/                   screenshots of the built pages
```

## Placeholders that need real AeroTherm data

Every unfilled fact is a visible `{{token}}` with a dashed outline. Search `index.html` and `ko/index.html` for `{{` to find them all; both pages use the same tokens.

| Token | Where | What is needed |
| --- | --- | --- |
| `{{thermal_conductivity}}` | Technology, "Thermal conductivity at room temperature" panel; Product spec table | AeroTherm's measured thermal conductivity, with unit |
| `{{test_conditions}}` | Technology, conductivity panel | Conditions of that measurement: temperature, method or standard |
| `{{conductivity_source}}` | Technology, conductivity panel | A citable source for the 0.011–0.023 W/m·K range of nano-silica insulation boards, or remove the range |
| `{{material_grade}}` | Product spec table | Grade or product designation |
| `{{thickness}}` | Product spec table | Board thickness or range |
| `{{dimensions}}` | Product spec table | Board sizes offered |
| `{{density}}` | Product spec table | Density, with unit |
| `{{radiation_blocking}}` | Product spec table, "Radiation-blocking performance" row | The measured figure and its test method |
| `{{temperature_range}}` | Product spec table | Service temperature range |
| `{{thermal_test_methods}}` | R&D, "Thermal evaluation" | Test methods or standards used |
| `{{patents}}` | R&D, "Patents" | Patent or application details, or remove the item |
| `{{certifications}}` | R&D, "Certifications" | Certifications held, or remove the item |
| `{{news_2_title}}`, `{{news_2_summary}}`, `{{news_2_date}}` | News, second card (Research) | A real news item, or remove the card |
| `{{news_3_title}}`, `{{news_3_summary}}`, `{{news_3_date}}` | News, third card (Announcements) | A real news item, or remove the card |

Not tokens, but still open:

- **Inquiries** go to a Google Form. The Contact section is a heading, one sentence and a single "Contact us" button that goes to the form in the same tab; the hero's "Request a sample" button opens the form in a new tab. Both use the plain form link for now. When there is a pre-filled link with the inquiry type set to "샘플 요청" (form editor › ⋮ › Get pre-filled link), put it on the hero button. The English page uses the same, Korean form until there is an English one. There is no address, phone or email on the page; the footer names Pyeongtaek only.
- **Evidence for the radiation claim.** Infrared-shielding additives are also used in other high-temperature silica insulation, so the Radiation panel calls the feature a "core function", not a differentiator. Comparative data measured under the same conditions (high-temperature conductivity, or a cell-to-cell propagation test such as UL 9540A for ESS or the GB 38031 thermal propagation test for EVs) would let the page say more.
- The two pages are separate files. A change to the copy or markup has to be made in both, and text set by script (the comparison's stage labels and the button labels) is in the `TEXT` table at the top of `assets/js/main.js`.

## Where the page departs from the design, and why

**Copy (revised after the review of the live page)**

- Headings say what each section contains, without trailing periods or two-fragment slogans, and no section has an eyebrow label above its heading.
- The name is written "AeroTherm" everywhere, as in the logo.
- The convection-and-radiation explanation appears once in the hero (short) and once in Technology (in full). The About callout that repeated it is gone, and so are "highly effective", "suppress or stop" and "also called Aerotherm".
- Claims are phrased as design intent ("designed to keep heat from spreading") until there is test data. ESS containers are mentioned as a consequence of stopping propagation between cells, not as a direct effect of the board.
- The Knudsen panel says the effect is the drop in heat conduction through the gas, and states the conditions of the ~70 nm mean free path (room temperature, atmospheric pressure), so it is not read as the pore size.
- The conductivity panel is titled for room temperature, shows the range once, asks for a source and AeroTherm's own value with its test conditions, and notes that thermal-runaway performance is a separate test. The "more than twice styrofoam or glass wool" sentence is removed until it can name the specimens and method.
- Self-describing notes ("conceptual illustration", "placeholder", "not connected", the font licence line) are removed.
- The board's infrared feature is called "radiant-heat blocking" (복사열 차단 기능) on both pages, in the radiation panel's columns, its body text, the Technology lead and the Product text, instead of "infrared-shielding additive" (적외선 차폐 첨가제), at the owner's request. One tag, "How it works: an illustration, not test data", sits right under the comparison's title.

**Layout and components**

- Technology leads with the radiation panel. Both comparison figures (radiation and Knudsen) are two columns with their labels in HTML, so the text stays 13 to 14 px on a phone; the columns of both are 3D loops.
- The comparison's controls sit above the two videos. Below 820 px only one video shows at a time, with a switch ("No board" / "With AeroTherm") that keeps the same moment.
- About shows three facts (founded, location, applications) instead of an icon row. The R&D lab render is removed until there are real sample or test photos.
- The hero's two buttons sit side by side. The Contact section is one button to the Google Form; the unconnected form, the place block and the contact details are removed.
- The header is sticky, and its links collapse into a menu below 1200 px. The two application images are photoreal cutaway renders (`design/assets/application-*-render.png`, generated from `prompts/aerotherm-application-renders.md`) in a shared 16:9 frame. `design-claude/source/application_renders.py` makes the page's WebP files: it scales the ESS rack to 87.5% so both renders have the same margins, and maps their background to the page background. The one-line legend names the pale blue boards and the orange cell in thermal runaway, which could otherwise read as a cell in orange film. Known liberties in the renders: the front busbar is drawn as one rail across several cells (real modules link neighbouring terminals), and the lifted board passes under it.

**Unslop polish**

- Polished with the unslop skill (`.claude/skills/unslop`, by Damir Sokolovsky, CC BY 4.0), in its polish mode: the palette, type families, layout and visuals stay.
- Labels are sentence case at weight 500, with no wide tracking. Headings are weight 500; only h1 and h2 keep tight tracking. "Core function" is a quiet text label instead of an uppercase pill, and the product kicker is gone.
- Technology: the radiation card spans the row (diagram left, text right from 1100 px), and the other three principles share the next row.
- Icons are static and take the secondary text color; only the diagrams that explain a mechanism move.
- The hero text is centred against the video. The Product section shows the boards going in between the cells, not the hero's module.
- Spacing and sizes sit on the 4 px grid, inner panels use a 4 px radius inside 8 px cards, and transitions share one curve (`--ease`).

**How-it-works videos**

- The hero video and the two comparison clips replace the canvas animations, after feedback that the code-drawn cells looked unconvincing. They are 3D renders (Blender, Cycles) from `design-claude/render3d/scene.py`, put on the page colour by `post.py`; `design-claude/render3d/HANDOFF.md` has the timings, the choices made and the checks. They are concept illustrations, not test data, keep the "How it works (illustration)" tag, and contain no text, numbers or logos.
- `assets/video/hero`: 1040 × 800, 24 fps, a 9 s loop. The boards drop in one by one, the cells close up on them, the middle cell runs away and the heat stops at the boards. `compare-without` and `compare-with`: 624 × 480, 24 fps, 9.25 s, one fixed camera and one clock. Both open with the boards going in (0.4 to 2.6 s): in the "with" clip four boards drop into the gaps one by one, and the other clip keeps its gaps empty. The owner asked for AeroTherm to be easier to see in the "with" clip, so the camera also sits a little higher than the hero's and the gap is drawn at 9 mm; the seated boards show as white strips between the cells. The middle cell runs away from 3.0 s; without boards the heat reaches the neighbours and then the outer cells. Each is WebM (VP9) first with MP4 (H.264) as the fallback: hero 380 KB / 597 KB, with 135 KB / 159 KB, without 114 KB / 146 KB.
- Every video starts and ends on the page colour, so the loop never jumps.
- The `<video>` elements have no `autoplay` attribute and use `preload="none"`. `main.js` loads and plays a video only when JavaScript runs, reduced motion is off and the video is near the screen, and pauses it off screen. Without JavaScript, the poster (`assets/img/*-poster.webp`) is the still and no video data is downloaded: the hero shows the blocked state, the comparison shows each outcome. With reduced motion or Save-Data on, the videos also start on their posters, but their play buttons stay, so a visitor can choose to watch. If the browser refuses to start a video by itself (autoplay blocked, as on a phone in low-power mode), its button turns to Play and one tap starts it.
- The hero has a pause button, as WCAG 2.2.2 requires for a looping video. The comparison clips share the "with" clip's clock; the other is re-aligned whenever it drifts more than 0.08 s. The scrubber runs from 0 to 8.6 s, the outcome, and the stage labels in `main.js` are in seconds of the clips.
- With reduced motion, a one-line note under the comparison says the videos start as still frames and that Play shows them; the buttons and the scrubber stay.
- The Product still (`product-insert-640.webp`, `-960.webp`) is the insert render, cropped to 4:3.
- Radiation panel: `radiation-without` and `radiation-with` (640 × 448: the 640 × 440 render with 4 px of page colour added top and bottom; 24 fps, a seamless 4 s loop with no fade; WebM 122 KB / 105 KB, MP4 170 KB / 151 KB) from `design-claude/render3d/scene_ir.py`. A magnified board slice between a hot cell and its neighbour; infrared is drawn as orange wave packets, as in the earlier SVG. Without the additive they cross the board and flash on the neighbour. With it, blue-grey grains scatter them in a seeded walk (each hit turns a packet and multiplies its brightness by 0.45): of 25 paths, 7 are absorbed, 8 go back, 9 leave by the ends and one reaches the neighbour faintly, so the picture shows a strong reduction, not a total block. Grain size, spacing and wavelength are exaggerated. The two loops have no shared clock and share one play/pause button under the columns; they play while on screen, and with reduced motion, Save-Data or no JavaScript the poster, a long exposure of every path, is the still until Play is pressed.
- Knudsen panel: `knudsen-air` and `knudsen-pores` (480 × 368, 24 fps, a seamless 4 s loop with no fade; WebM 26 KB / 33 KB, MP4 44 KB / 48 KB) from `design-claude/render3d/scene_kn.py`, between the same hot cell (left) and neighbour (right) as the radiation panel. In open air, seven molecules: one that touches the hot face leaves fast and orange, hands its speed on when it meets another head-on (equal masses swap velocities), and the one that reaches the neighbour flashes there and comes back slow and blue; ten collisions and seven arrivals per loop. With pores, a block cut open through six round pores with one molecule in each: a molecule only hits its pore wall, the two by the hot face are warm (amber) and a little faster, the other four stay blue, the block is warm near the hot face and fades fast, and nothing flashes on the neighbour, so the picture shows much less heat crossing, not none. Molecule size, speed and spacing are exaggerated (a real air molecule is about 0.4 nm). The panel is small (152 px per column at 1440 px, 104 px near 1100 px, 126 px on a phone), so there are few, large molecules. Its two loops have their own play/pause button and behave like the radiation loops; the posters are frames from 1.5 s.
- Every video's width and height are multiples of 16 (hero 1040 × 800, comparison 624 × 480, radiation 640 × 448, Knudsen 480 × 368). The owner saw pink bars along the top of the 640 × 492 comparison clips; the files decoded cleanly in software, so the cause is taken to be a hardware decoder padding a height that is not a multiple of 8. This could not be reproduced here (software decoding only), so it needs a look on the owner's browser after deploying.

**Landing on #links**

- The page scrolls smoothly, and the web fonts reflow the page after the first jump to a `#section` link, which could leave the heading under the sticky header. Once the fonts and the page have loaded, `main.js` settles on the target again, instantly, unless the visitor has already scrolled.

**Logo**

- `logo.svg`, `logo-stacked.svg` and `favicon.svg` are vector traces of the supplied raster logo; replace them with the original vector artwork when it is available.
- The header uses the mark and wordmark side by side; the footer uses the stacked arrangement; the favicon is the mark alone. The logo's slate and orange differ slightly from the page palette, which is unchanged.

**Korean page**

- KO and EN in the header link the two pages, and both pages declare each other with `hreflang` links.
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

Not checked: Safari and Firefox (only Chromium was available), and screen readers.
