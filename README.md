# Melody in Frame — V2: Prelude Pass Framing

[![Melody in Frame](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![Rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/spy26/melody-in-frame-v2/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![Reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/spy26/melody-in-frame-v2/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

Entry for **Melody in Frame: Show Your SYMPHONY Prelude Notes**
([bounty page](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)).

## What it renders

A framed SYMPHONY Prelude Pass card (1024×1024 PNG) showing the entrant's
"Your Melody" section:

- **Melody No. 351** as a large navy-and-gold badge
- A treble staff with the eight notes at their correct pitches and values:
  D4 (1), C4 (1), E5 (1), A5 (½), C4 (½), C5 (½), D5 (1), E5 (1)
- The three eighth notes (A5, C4, C5) beamed together
- Tempo marking: 1 beat = 0.45 s
- Each note labelled with its name and rhythm value underneath
- Footer: 8 notes · C-major pentatonic · SYMPHONY Prelude

## How it works

`main.py` (Python standard library only) draws the card with vector
primitives and a hand-written PNG encoder. Text is drawn from
`fonts/font_data.json`, a compact bitmap font rasterized from DejaVu Sans /
DejaVu Sans Bold at build time — the program needs no system fonts and no
network at grade time. Output is deterministic: two runs produce
byte-identical PNGs.

Run it:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
# writes /tmp/out/entry.png (1024x1024, ~17 KB)
```

## License

MIT — see [LICENSE](LICENSE).
