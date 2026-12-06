# Strategy — Draw the Cutest Puppy

## Goal
Win the pairwise AI judge on first-glance cuteness. The judge weighs, in
order: (1) cuteness at first glance, (2) craft — composition, colour and
detail, (3) originality, (4) fit to the theme. Every design choice below
serves that order.

## 1. Cuteness first (the deciding factor)
- **Baby proportions:** one big round cream head filling most of the frame,
  oversized glossy eyes with white highlights, tiny body mostly hidden
  behind the head — the classic "aww" silhouette, readable in under a second.
- **Floppy brown ears** framing the face, one brown eye patch for character.
- **Happy signals:** pink tongue sticking out, pink blush cheeks, a wagging
  tail with a cream tip, floating hearts and sparkles around the pup.
- **Warm palette:** cream + warm brown + soft pink + sunny yellow meadow.
  No cold or muted tones that would dull the first impression.

## 2. Craft
- Composition: puppy centred, head large, eyes at the upper third; sun,
  clouds, daisies and a bone toy fill the meadow without competing with the
  face. Nothing is cropped awkwardly at the edges.
- Detail where the judge looks: glossy eye highlights, collar with a gold
  bell, tiny front paws with toes, bezier tail curve (reworked over three
  iterations until the tail read as one wagging curve, not blobs).
- Pure code: `main.py` is Python stdlib only (`math`, `os`, `struct`,
  `zlib`), rasterising with a small signed-distance canvas (ellipses,
  polygons, thick bezier strokes, all anti-aliased) and hand-encoding the
  PNG. No photo, no external asset, no network.

## 3. Originality
A hand-built cartoon pup in a sunny meadow with a bone toy — not a traced
photo, not a generic stock pose. The one-eye-patch + red collar + gold bell
combination is a distinctive, memorable character rather than a plain puppy
outline.

## 4. Fit to the theme
Exactly one puppy, drawn entirely with code, delivered as a single
768×768 PNG (50,646 bytes, under the ≤1 MiB / ≤1024×1024 gate).

## Determinism & reliability
- Fixed-seed LCG (`SEED = 20261206`) drives every scattered detail:
  two runs produce a byte-identical PNG
  (sha256 `0767f8f1c48e1c01a8ec01c5b58ccb9234cf972cc81fbb214a57c3f13ba5b234`).
- Runtime ~2 s per run. If `/output` is missing or read-only, the program
  falls back to writing `entry.png` in the current directory instead of
  crashing.
