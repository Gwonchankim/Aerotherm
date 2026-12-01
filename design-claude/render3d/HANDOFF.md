# 3D visuals: where things stand

Branch: `claude/happy-bardeen-uu7t1b` (not merged; `site/` is untouched so far).

## Done
- `scene.py` second pass, from the product photos the owner supplied:
  - Board: matte white sheet with a cool hint (`#EEF2F5`), faint fibre grain and mottling, **1.2 mm thick**
    (owner: 1-1.5 mm). **No film**: the clear film in the photos is packaging, per the owner.
  - Cells: aluminium can rim above the blue wrap, a wrap overlap seam, a laser-weld bead around the lid, a vent
    disc, a fill port and an etched 2D-code patch (random dots, encodes nothing, no characters). Both terminals are
    aluminium, so orange appears only where there is heat.
  - Hero: ribbed end plates, two steel straps per side, busbars with stress-relief humps and weld lines.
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

## Then: step 4 and step 5
- The animatic comes after the owner picks a direction. Note that the hero figure on the page is 880x675
  (about 1.30:1), not 16:9, so the hero video should be rendered at that aspect.
- Site changes go in both `site/index.html` and `site/ko/index.html`: the hero video (autoplay, muted, small file;
  a still for reduced motion and no-JS), the "without board / with AeroTherm" comparison, and the product-section
  still. Keep the "how it works, concept" label. No measured figures, certifications or customers.
