# 3D visuals: where things stand

Branch: `claude/happy-bardeen-uu7t1b` (not merged into the default branch, so nothing is live yet).

## Done
- `scene.py` second pass, from the product photos the owner supplied:
  - Board: matte white sheet with a cool hint (`#EEF2F5`), faint fibre grain and mottling, **1.2 mm thick**
    (owner: 1-1.5 mm). **No film**: the clear film in the photos is packaging, per the owner.
  - Cells: aluminium can rim above the blue wrap, a wrap overlap seam, a laser-weld bead around the lid, a vent
    disc and a fill port. Both terminals are aluminium, so orange appears only where there is heat. (An etched
    2D-code patch on the lids was tried in v2 and removed at the owner's request; the v2 stills still show it.)
  - Hero: ribbed end plates, two steel straps per side (owner: keep them), busbars with stress-relief humps and weld lines.
  - Block: an uneven heat front from an orange centre to red corners, an open vent, and boards whose face toward the
    hot cell glows amber while the far face stays white. Light linking keeps the hot cell's light off the other
    cells, so no orange glint lands on a neighbour.
  - Tone: the shots are matched on the blue wrap (median luminance 0.610, 0.611 and 0.596 for hero, insert and block); the studio dims only
    slightly during heat.
- `drafts/v2/`: hero, insert and block at 1600x900, plus `compare-v1-v2.jpg`.

## Next: step 3 (needs the Higgsfield connector)
Higgsfield was not connected in the session that made v2 (status "connect_incomplete"). Connect it at
claude.ai/customize/connectors, then open a new session. Use the v2 renders as reference images for a
photoreal pass and lay each one beside its 3D source. Reject any output where:
- a board is missing, doubled, or not sitting inside a gap between two cells (4 boards, 5 cells);
- a board is thicker than a thin sheet, glossy or filmed, or not white;
- any neighbour cell shows orange, red or glow (only the middle cell may be hot, plus the amber face of its two boards);
- letters, numbers, logos or a readable code appear anywhere;
- the cell count, terminal count or layout changes.

## Animatic (step 4, first pass)
- Owner's choices: no code patch, keep the straps, video at 1.30:1 (the hero figure on the page is 880x675).
- `drafts/animatic/animatic-624x480-12fps.mp4`: 9 s. Boards drop in one by one leaning slightly in their own plane
  (0.5-3.1 s), the cells close up (3.7-4.7 s), the middle cell runs away with the heat spreading from its centre
  (5.1-6.4 s), the blocked state holds, and 8.3-8.9 s fades to the page colour, so the last frame matches the first and the loop does not jump.
- The animation has its own framing (`ANIM_START`, `ANIM_END`) and a key light from the front right (`ANIM_KEY`):
  with the stills' front-left key, the falling white boards were the same brightness as the page and disappeared.
  If the owner likes it, re-render the stills with the same key so stills and video match.
- `post.py` now feathers alpha toward the frame edges, so floor shadows never meet the edge of the image.

## Final pass (step 4, owner approved flow, timing and camera)
- Stills and video now share one light set: a large key from the front right (`KEY`) and the fill on the opposite
  side, so floor shadows are soft. Stills re-rendered without the lid code patch: `drafts/v3/`.
- Fixed: the wrap's seam strip measured the heat field from its own centre, so at heat onset it lit up alone as a
  red rectangle. Its heat field is now measured from the wrap. The heat front uses `heat ** 0.4`, so the glow still
  reaches the visible narrow face early in the 5.1-6.4 s phase; the end state is unchanged.
- Video: 1040x800, 24 fps, 216 frames, 32 samples (about 30 s a frame on 4 CPU cores), rendered to
  `drafts/final/`.
- Heat colour: the wrap used to turn brown just ahead of the glow, which read as a muddy phase between blue and
  orange (worst in the comparison clips). The scorch is now dark red, starts where the glow starts, and carries a
  small red emission floor, so the change reads blue -> red -> orange -> amber, like the site's existing palette.
- Comparison (owner chose two short videos): `scene.py compare-with|compare-without`, 7 s, same fixed camera
  (the video's end framing). Middle cell 0.8-2.1 s; without boards the neighbours follow 2.5-3.8 s and the outer
  cells 4.1-5.4 s, with no light linking (the glow reaching them is the point); hold to 6.3 s, fade 6.3-6.9 s.
  Rendered at 640x492, 20 samples.
- Product section: the owner chose the insert still.
- Neighbour check on the final frames: the right neighbour's terminal top carried a faint warm cast (R-B +9 against
  -5 on the other terminals), a glossy reflection of the glow that light linking does not stop. The hot cell and the
  warm board faces are now hidden from glossy rays (`visible_glossy = False`) in shots with boards; the terminal
  reads -13 after the fix. Hero frames 124-216 and the "with" clip were re-rendered for it.
- Encodes: H.264 CRF 22 and VP9 CRF 36 (two-pass) are visually identical to the frames (RGB PSNR about 40 dB for
  both, mostly from 4:2:0 chroma); the hero is about 600 KB as MP4 and 390 KB as WebM.

## Then: step 5
- Site changes go in both `site/index.html` and `site/ko/index.html`: the hero video (autoplay, muted, small file;
  a still for reduced motion and no-JS), the "without board / with AeroTherm" comparison, and the product-section
  still. Keep the "how it works, concept" label. No measured figures, certifications or customers.

## Status at the end of the render session
- Done: v3 stills, the hero video, both comparison clips, posters, and the site changes in both languages (hero video,
  comparison clips on the existing scrubber, the Product still). Files are in `site/assets/video/` and `site/assets/img/`;
  `site/README.md` describes them and lists the checks run; `site/review/` has fresh screenshots.
- Not done: step 3 (Higgsfield photoreal pass, needs the connector in a new session) and the merge to the default
  branch, which deploys the site. A pull request is opened only when the owner asks.

## Radiation panel (after the first deploy)
- Owner chose: a magnified board slice, a faint residual transmission with the additive, a short flash where infrared
  lands on the neighbour, and the convection wisps kept.
- `scene_ir.py`: infrared as orange wave packets (renders about #EE742C); blue-grey grains in a staggered lattice so
  no straight line crosses the board untouched; a seeded isotropic walk, brightness x0.45 per hit, absorbed below
  0.13. Of 25 paths: 7 absorbed, 8 back, 9 out the ends, 1 to the neighbour at 0.2. After a hit a packet fades once it
  is outside the board, except the one that reaches the neighbour. Weak packets fade by coverage, not by darkening.
- 640x440, 24 fps, a 4 s loop with no fade (t = 0 and t = 4 s render identically). Posters are long exposures of
  every path. In the site both loops play while on screen; reduced motion, Save-Data and no-JS show the posters.
- The panel is small (315 px wide per column at 1440, 126 px on a phone); the shapes were sized for that.
