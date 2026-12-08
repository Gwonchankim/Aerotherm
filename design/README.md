# Aerotherm visual concept

The design handoff is in this folder. Start with `style-notes.md`. The two full-page concept images, the preview sheet, the three principle animations and two of the icons were removed in December 2026 at the owner's request.

## Requested files

```text
design/
├── propagation-without.gif
├── propagation-with.gif
├── loading.gif
├── style-notes.md
└── icons/
    ├── rnd.gif
    ├── barrier.gif
    ├── ev.gif
    └── ess.gif
```

## Supporting files

```text
design/
├── README.md
├── generation-prompts.json
├── verification.json
├── assets/
│   ├── hero-frame-32.png
│   ├── board-material.png
│   ├── application-ev.png
│   ├── application-ess.png
│   ├── application-ev-diagram.png       earlier site images (flat zoom diagrams)
│   ├── application-ess-diagram.png
│   ├── application-ev-render.png        current site images (photoreal cutaway renders)
│   ├── application-ess-render.png
│   └── lab-concept.png
└── fonts/
    ├── Manrope.ttf
    ├── Manrope-OFL.txt
    ├── Inter.ttf
    └── Inter-OFL.txt
```

The propagation GIFs and `assets/hero-frame-32.png` were replaced with the version in `design-claude/` (renderer source, review stills and checks are there). Each GIF contains exactly 64 frames at 1200 × 675 px, with 50 ms frame timing and a 1500 ms additional hold on frame 60, then a four-frame fade-out. The hero PNG is an exact decode of protected frame 32. Scientific animations, applications and lab imagery are illustrative; no test results, certification marks, customer logos or unsupplied specs are asserted.

The built-in image generator was used for visual exploration and source illustrations. It did not expose a GPT Image 2.6 selector. Final page typography and scientific motion were assembled as raster artwork; no HTML or CSS is included. See `generation-prompts.json` for the prompts and `style-notes.md` for all timing, geometry, typography and palette details.
