# Cutest Puppy — Draw the Cutest Puppy

[![make.fun · u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/Shanumameyra/cutest-puppy-code-38/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/Shanumameyra/cutest-puppy-code-38/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

Entry for the make.fun bounty **Draw the Cutest Puppy**
(`u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8`, $2, deadline 7 Dec 2026 03:35 WIB).

## What it draws

A cartoon puppy built to say "aww" at first glance: a big round cream head,
floppy brown ears, one brown eye patch, oversized glossy eyes, pink blush
cheeks, a happy tongue sticking out, a red collar with a gold bell, tiny
front paws with toes, and a wagging tail with a cream tip. It sits on a
sunny meadow with a bone toy, daisies, floating hearts and sparkles.

## How it works

`main.py` is pure Python stdlib (`math`, `os`, `struct`, `zlib` — no Pillow,
no network). It rasterises the puppy with a small signed-distance canvas
(ellipses, polygons, thick bezier strokes, all anti-aliased), encodes the
PNG by hand with `zlib`, and writes `/output/entry.png`.

- Deterministic: fixed-seed LCG (`SEED = 20261206`) drives every scattered
  detail; two runs produce a byte-identical PNG.
- Output: `768×768` PNG, ~51 KB (gate: ≤1 MiB, ≤1024×1024).
- If `/output` is missing or read-only, the program falls back to writing
  `entry.png` in the current directory instead of crashing.

## Run

```sh
python3 main.py            # writes /output/entry.png (or ./entry.png fallback)
ENTRY_OUT=/tmp/out.png python3 main.py   # custom path (local testing)
```

## License

MIT — see `LICENSE`.
