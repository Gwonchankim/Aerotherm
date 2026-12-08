# 3D visuals: where things stand

Branch: `claude/happy-bardeen-uu7t1b`. It reaches the default branch, and so the live site, only through pull
requests the owner asks for; the sections below are in the order the work was done.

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
  still. Keep the "concept" label. No measured figures, certifications or customers.

## Status at the end of the render session
- Done: v3 stills, the hero video, both comparison clips, posters, and the site changes in both languages (hero video,
  comparison clips on the existing scrubber, the Product still). Files are in `site/assets/video/` and `site/assets/img/`;
  `site/README.md` describes them and lists the checks run; `site/review/` has fresh screenshots.
- Not done: step 3 (Higgsfield photoreal pass, needs the connector in a new session) and the merge to the default
  branch, which deploys the site. A pull request is opened only when the owner asks.

## Comparison clips, second version (after the owner saw pink bars and asked for AeroTherm to show more)
- Pink bars along the top of the 640x492 clips on the owner's browser. The files decode cleanly in software, so the
  cause is taken to be a hardware decoder and a height that is not a multiple of 8 (the bar was split where VP9's
  two tile columns meet). Every video is now a multiple of 16 on both sides: comparison 624x480 (re-rendered),
  hero 1040x800 as before. Not reproducible here; the owner has to confirm on their browser.
- `scene.py compare-with|compare-without` now runs 9.25 s: the four boards drop into the gaps one by one
  (0.4-2.6 s, overlapping so two or three are in the air at once; the "without" clip keeps empty gaps), the middle
  cell runs away from 3.0 s, neighbours from 4.7 s and outer cells from 6.3 s without boards, hold to 8.6 s, fade
  8.6-9.2 s. `CMP_GAP` 9 mm and `CMP_CAM` (a little higher) make the seated boards read as white strips.
  222 frames, 20 samples, about 8 s a frame.
- On the decoded clips: with boards only the middle front face turns warm (3.38 s); without, 3.38 / 5.08 /
  6.67-6.79 s. The site's stage labels gained "Boards go in" and the scrubber runs to 8.6 s.

## Dark hero driven by scrolling, and the application clips (owner asked for both)
- Rendered with Blender 5.3 on Windows from the command line; no add-on or connector was used:
  `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python scene.py -- anim <dir> 1040 800 32 24`.
  The scripts take their arguments after `--` (and still work under the `bpy` module, where they follow the script
  name). `post.py` no longer needs numpy, only Pillow, takes folders, and `--bg RRGGBB` sets the background.
- Hero: the same 216 frames as before (`frame_params`, unchanged), rendered again and composited on the navy
  `102A43` (`post.py <raw> <dark> --bg 102A43`) for the home hero. The earlier `hero` clip, on the page colour, is
  unchanged and now sits in the prismatic scenario card on Applications. Fades are added when encoding, to the
  background colour: in 0-0.5 s, out 8.3-8.9 s.
- `hero-dark-scrub.mp4` was at first frames 13-119 (0.5-4.9 s: cells alone, the four boards come down one by one, the cells
  close up), H.264 with a keyframe every 3 frames and no B-frames, so a seek lands within a frame or two wherever
  the scroll position asks. There is no WebM of it: one file keeps the seek behaviour the same in every browser.
  The runaway was left out of that first scrub. The owner then asked for it to follow in the same scroll, so the
  scrub is now frames 13-175 (0.5-7.25 s: the above, then the middle cell runs away over 5.1-6.4 s and the blocked
  state holds), 6.79 s and 1.27 MB, from the same 216 rendered frames: nothing was rendered again. The page's hero
  is 320vh tall instead of 250vh, so a second of clip takes about as much scrolling as before.
  `hero-dark-start.webp` is frame 13, the still under the clip until it has loaded.
- `scene_apps.py pouch-anim | container-anim` (and `pouch | container` for a still at a given moment): 624x480,
  24 samples, 120 frames at 24 fps, the same lights, floor and board material as `scene.py`.
  - pouch: eight pouch cells standing on edge on a cooling plate, tabs at the near end (aluminium and copper,
    alternating from cell to cell). Seven 1 mm
    sheets come down between them from 0.3 s, 0.28 s apart, 1.1 s each; the stack closes from 8.5 mm gaps to
    4 mm over 3.2-4.0 s; the camera pushes in a little. The laminate is blue-grey, not silver, so the white
    sheets read against it.
  - container: a 20 ft container at 1:20, roof off, eight racks along the back wall. Walls are skin, panel and
    liner; the near wall's skin is cut away over 70 % of its length and six panels come down against the liner
    from 0.3 s, 0.42 s apart, 1.2 s each. Wall layers are several times thicker than to scale.
  No heat is shown in either: they show where the board goes, not a test.
- Render times on this machine (CPU, Cycles): hero about 16-25 s a frame, the application clips about 10 s.
  Encodes as before (H.264 CRF 22, VP9 CRF 36 two-pass, bt709 tagged): `hero-dark` 610 KB MP4 / 358 KB WebM,
  the scrub copy 869 KB, `app-pouch` 203 / 134 KB, `app-container` 144 / 87 KB. The application clips fade in over
  0-0.4 s and out over 4.4-4.9 s, so the last two frames are plain page colour and the loop has no step.
- Checked on the decoded files: first and last frames within 2 levels of the background colour (navy for the
  hero, page colour for the application clips); the scrub copy's first frame matches `hero-dark-start.webp` and
  frame 169 of the loop matches `hero-dark-poster.webp` (mean difference about 2 levels).

## Comparison with pouch cells (December 2026: the owner asked for pouch cells in the comparison)
- `scene.py pouch-compare-with | pouch-compare-without` are the comparison clips on the site now. The files keep
  their names (`compare-with`, `compare-without`, the two `-scrub` copies, the two posters), so the pages and
  `main.js` did not change apart from the videos' descriptions. `compare-with | compare-without` still render the
  prismatic clips as before. The hero and the prismatic scenario clip are unchanged.
- The cell is the one of `scene_apps.py`: 11.5 x 200 x 95 mm, on its long edge, sealed flange, both tabs at the near
  end. Here the tabs are aluminium and nickel-plated copper (bare copper next to the glow reads as heat), the gap is
  8 mm, and the 1 mm board covers the whole face and stands 4 mm proud of the body (206 x 97 mm), so its edge shows
  as a white strip between the cells. Five cells stand on the floor, no cooling plate.
- Same clock as the prismatic clips (boards 0.4-2.74 s, middle cell from 3.0 s, neighbours from 4.7 s, outer cells
  from 6.3 s, hold to 8.6 s), so the stage labels and the scrubber fit. Camera `POUCH_CMP_CAM`, higher than the
  prismatic one so the board edges show.
- Heat: the laminate takes the wrap's heat field and colours, and stops being metallic where it is scorched. At
  heat 0 the hot material equals the plain laminate (same grain, no emission); the first hot frame differs from
  the last cool one by 0.35 levels on average, which is the denoiser.
- With boards, light linking as before, and two more things a pouch stack needs: the hot cell's own tabs and the
  floor are kept out of the glow. The tabs stand in front of the neighbours' ends, and the neighbours' tabs mirror
  the floor in front of the hot cell; an orange tab there reads as heat that got through. What is left on the
  right neighbour's tabs is dark (they mirror the dark gap), not a glow.
- A frame whose scene state equals an earlier frame's is copied, not rendered (the render is deterministic at a
  fixed seed, so the copy is the same picture). The "without" clip has no boards, so its first 3 s are one frame.
- 624x480, 20 samples, 222 frames each: 90 ("with") and 97 ("without") were rendered and the rest copied, about
  9 s a frame alone and 17-20 s with both clips rendering at once. Encodes as before with the comparison's fades
  (in 0-0.3 s, out 8.6-9.2 s): `compare-with` 134 KB MP4 / 98 KB WebM, `compare-without` 142 / 95 KB, the scrub
  copies 816 and 769 KB (encoded from the frames, not from the MP4s), posters frame 150 and frame 200.
- On the decoded files: first and last frames within 2 levels of the page colour. Sampled on the top of each cell,
  with boards only the middle cell turns warm (3.75 s; its near end glows earlier); without, 3.71 / 5.42 / 7.0 s.

## The five positions, as stills (December 2026: the owner asked for a showier first card on Applications)
- `scene_scope.py cell | module | pack | rack | container | all`: five stills made as a set for the card "Five
  places in a battery system" on Applications; the home page's strip shows them too. It imports `scene.py` and `scene_apps.py`, so the lights, the floor shadow and the
  board material are theirs, and every still uses one camera direction (32 degrees round from the front, 24 degrees
  up; only the distance and the lens change). In each, most boards are in place and one is on its way in.
  - cell: `scene.py`'s prismatic cells, six of them (`S.N = 6`) with 12 mm gaps; three boards in, two coming down.
  - module: three modules of twelve cells at 1:2.5 on a tray, with single terminals, busbars, a sensing harness,
    ribbed end plates and straps. A 3 mm board stands in one gap and another hovers above the second gap. A trial
    with that board only part-way down read as a tall board, so it is clear of the modules.
  - pack: a navy tray with twelve modules at about 1:4 (3 x 4, cross members between the rows), white lining on
    the floor and inside all four walls, and the cover turned up behind the tray, 100 degrees open and lifted
    clear, so the lining on its inner face is the largest white area. At this size the modules have no lids,
    terminals or bolts and are blue from above, or they would not stand out from the lining.
  - rack: three racks of six drawer modules with a control unit on top; a sheet lies on each module and a panel
    stands between the racks. One sheet and one panel are drawn part-way out to the front.
  - container: `scene_apps.py`'s container with the last two wall panels still above their places.
- The owner saw the module still on navy and on the page colour and chose the page colour.
- 1920x1440 (4:3), 96 samples: 100 to 170 s a still. `post.py <raw>/<name>.png <light>/<name>.png` composites
  each on the page colour; `design-claude/source/scope_renders.py <light>` writes
  `site/assets/img/scope-<name>-3d-{360,720,1440}.webp` and stops if a still is not 4:3 or its corners are not the
  page colour. Every subject stays inside 10 to 90 % of the frame, because `post.py` fades the outer 7 %.

## R&D stills on the Company page (December 2026: the owner asked for Blender pictures in place of the icons)

- `scene_rd.py research | thermal | patent | cert`: four small stills for the R&D section of the Company page
  (`#rd`), where four line icons stood. Each is one bold object, because it shows at 96 to 128 px:
  - research: a conical flask with blue liquid and four light-blue particles, and a cut piece of the pale
    material beside it.
  - thermal: the 600 °C hot-plate test. A dark heater with a glowing plate, a white specimen on it, a strip of
    tape and a thermocouple wire.
  - patent: a sheet on a blue-grey folder, with the arrangement drawn at its top (hot cell, insulation, blue
    cell), four bars for text and a scalloped seal with two ribbons.
  - cert: a navy shield with a blue face and a white check mark.
  No text, numbers or logos. They are concept pictures, not photographs of equipment, of a granted patent or of
  a certificate.
- Lights, floor shadow and the matte white material come from `scene_apps.py` (imported as `A`; the shot, the
  output file, the size and the samples are read from the command line there). The hot plate has its own hot colours
  (`HOT`: base 0.80 / 0.09 / 0.02, glow 1.0 / 0.13 / 0.015 at strength 1.05): under
  'Khronos PBR Neutral' a lighter base or a stronger emission washes out to peach.
- The flask is not refracting glass. A film-transparent render cannot carry a tint through glass, so its wall
  is a Transparent BSDF mixed with a metallic Principled shader by the viewing angle (Layer Weight, Facing):
  the page colour stays behind it, and it still has an edge and highlights.
- What the first drafts got wrong: the objects filled about half of the frame (now lenses of 112 to 148 mm at
  1 m); white particles and a white sheet were lost against the page colour (now light-blue particles, a pale
  piece and a folder behind the sheet); the hot plate rendered peach (now the `HOT` colours); the check mark
  bulged at its joint (now two straight tubes with a ball at each end).
- `blender -b --factory-startup --python scene_rd.py -- <shot> <out>.png 800 800 160`, 36 to 51 s a still (CPU).
  `post.py <raw> <out>` with its defaults puts each on `#F6F9FB`, the colour of the tinted section they stand
  on, and fades the outer 7 %. Scaled with Pillow (Lanczos) to 384 and 192 px and saved as WebP at quality 84,
  method 6: `site/assets/img/rd-<name>-{192,384}.webp`, 1.8 to 5.6 KB each; the corner pixels are
  (246, 249, 251).
- On the page (`.rd-item__img` in `styles.css`): 96 px beside the text below 1200 px and 128 px above it from
  1200 px, with a small negative margin because each picture has empty room around its object. Decorative
  (`alt=""`): each sits beside the heading that names it.

## Removed in December 2026
- The sections on the four loops made for the Technology page's principle cards were taken out of this file,
  and their scripts and drafts out of the repository, at the owner's request, with the cards themselves.
