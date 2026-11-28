# SUBMISSION — melody-in-frame-v2 (builder V2)

- Competition: `u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2`
  ("Melody in Frame: Show Your SYMPHONY Prelude Notes", $10 USDC, entries
  close 2 Dec 2026 15:00 WIB; Round-1 blind cutoff 29 Nov 23:00 WIB)
- Repo: https://github.com/spy26/melody-in-frame-v2
- Variant: **V2** — V1 treble-staff core + Prelude Pass framing/annotation
- Proposed title: "Your Melody, framed as a Prelude Pass — eight notes, No. 351"

## Verified facts rendered (do not recompute)

- Melody No. **351** — shown exactly once, as "Melody No. 351" in the badge.
- Melody (8 notes, rhythms in beats): D4 (1), C4 (1), E5 (1), A5 (1/2),
  C4 (1/2), C5 (1/2), D5 (1), E5 (1). Tempo 1 beat = 0.45 s.
  C-major pentatonic.
- Pitches on the treble staff (lines E4 G4 B4 D5 F5): D4 below the staff,
  C4 one ledger line below, E5 top space, A5 ledger line above, C5 third
  space, D5 fourth line. The three eighth notes (A5, C4, C5) are beamed
  together with a slanted beam (correct for the wide A5→C4 interval).
- Annotations: "SYMPHONY — PRELUDE PASS" header, "Melody No. 351" badge,
  "Tempo: 1 beat = 0.45 s" with a quarter-note icon, "YOUR MELODY" section
  label, per-note names + rhythm values (1, 1, 1, ½, ½, ½, 1, 1), footer
  "8 notes · C-major pentatonic · SYMPHONY Prelude".

## Build process (strict transcripts)

1. Read the kit's RULES.txt "Before you submit" + "Enter" sections first.
2. Created the GitHub repo first, then started recording — the kit refused:
   `makefun record` exited HTTP 400: this competition "does not take
   recorded transcripts: its entries upload their transcripts (a bundle or
   loose files)". No anchor line was printed. The coordinator bundles the
   transcripts at submit time (per RULES.txt, bundle upload path).
3. Wrote `main.py` fresh in this session (message 1), then a genuine
   revision pass in a later message (message 2): fixed a real pitch bug
   (E5/C5 were swapped — E5 is the top space, C5 the third space),
   widened/tallened the badge pill (the 509 px text block overflowed the
   480 px pill and the "351" digits protruded 4 px above it), and eased
   the beam slope (392→477 became 408→470).
4. Also fixed a real build-time bug: the font rasterizer flushed bitmap
   bits only at the end of a glyph instead of per row (IndexError on first
   run); regenerated `fonts/font_data.json` after the fix.
5. Ran `main.py` twice, byte-identical output (see Validation).
6. README + SUBMISSION.md + LICENSE (MIT, SPDX line) committed; `makefun
   check` run (see below). No bundling, no submitting — coordinator's job.

## Implementation

- `main.py`: stdlib only (`base64`, `json`, `os`, `struct`, `zlib`).
  Vector drawing (lines, ellipses, polygons, rounded rects), a bitmap-font
  text renderer, and a hand-written PNG encoder (filter 0 rows, zlib 9).
- `fonts/font_data.json` (63,795 bytes): DejaVu Sans / DejaVu Sans Bold
  glyphs rasterized at build time with PIL into packed bitmaps (sizes
  bold 96/44/34, regular 30/26) + ascent/descent. No system fonts and no
  network at grade time. The treble clef is drawn from vector primitives
  (DejaVu has no U+1D11E glyph).
- Runtime ~0.2 s for 1024×1024. No timestamps, no randomness, no dict-order
  dependence in output bytes.

## Validation (local, 28 Nov 2026 ~15:25 WIB)

- `MAKEFUN_OUTPUT_DIR=/tmp/melody-v2-out python3 main.py` → entry.png
  **17,137 bytes** (≤ 1,048,576), **1024×1024**, PNG signature + IHDR + IEND
  verified.
- Determinism: two runs byte-identical, sha256
  `19da5e4844e8478db23bf9e058fe967ac8e5e54cf3b8fd6f3e2788f1d011784e`
  (both runs).
- Visual inspection (read the PNG): all 8 note names + rhythms legible;
  "Melody No. 351" large and fully inside the badge pill (gold "351" ink
  bbox 572–759 × 144–216 inside pill 230–794 × 132–260); pitches verified
  against the staff reference after the E5/C5 fix; beam, ledger lines,
  clef, tempo line and footer all render cleanly.

## Legibility self-assessment (honest)

- Strong: "351" is the dominant element; note names (34 px bold) and
  rhythm values (30 px) are crisp at 1024 px; high-contrast cream/navy/
  gold throughout; nothing cropped.
- Weaknesses: the beamed group's slant is steep (unavoidable for the
  A5→C4 octave-plus interval, but it draws the eye); the hand-drawn
  treble clef is stylized — its top hook is slightly quirky at full zoom,
  though it reads clearly as a clef at judging size; ~70 px of empty cream
  below the footer is breathing room, slightly bottom-heavy whitespace.
- The extra annotation helps more than it clutters: the badge, tempo and
  per-note labels are all secondary in size to the staff and the number.

## makefun check

(See commit / report — run after committing; coordinator bundles
transcripts at submit time. `record --finish` does not apply: no recording
was started, per the HTTP 400 above.)

## NOT done (coordinator / parent)

- No bundle, no submit, no claim, no purchase, no spend of any kind.
- Entry v2 / payout wallet is the coordinator's job at submit time.
