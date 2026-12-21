# Enterprise ALM for Power Platform diagram sources

Generated SVG diagrams in `docs/assets/diagrams/` are built from the sources in this
directory. The diagrams share the Modern Technical Press visual identity and Systems
Blueprint language: a light canvas, deep navy and teal stage shapes with amber gate
accents, thin connectors, mono labels and serif titles.

## Requirements

- Python 3.10+ (standard library only)
- [D2](https://d2lang.com) v0.11.0 or newer for the `.d2` sources. Put `d2` on PATH or
  set `D2_BIN` to the executable path.

## Regenerate

Run from this directory:

```powershell
python generate_icons.py   # writes icons/*.svg
python generate.py         # renders *.d2 to ../../docs/assets/diagrams/*.svg
python generate_svg.py     # builds the custom lifecycle SVG
python generate_sequences.py  # builds the sequence-flow SVGs
python generate_branch_diagrams.py  # builds the Git branch strategy SVGs
python generate_pro_code_diagrams.py  # builds the briefing infographic SVGs
python generate_topic_diagrams.py  # builds stack, ownership, comparison and release-story SVGs
```

`generate.py` uses D2 theme 104 as a structural base, then applies the guide's palette
map and centres title text with overflow enabled so fallback SVG fonts do not clip the
last character. Each node that carries an icon uses `label.near: top-center` and
`icon.near: bottom-center` so labels and icons never overlap.

## Files

- `icons/` — line icons in primary blue and light variants for dark cards.
- `*.d2` — structural and comparison diagrams.
- `generate_svg.py` - hand-composed lifecycle overview diagram.
- `generate_sequences.py` - hand-composed sequence-flow diagrams.
- `generate_branch_diagrams.py` - hand-composed Git branch strategy diagrams pairing branches with development environments.
- `generate_pro_code_diagrams.py` - hand-composed briefing infographics: support matrix, guardrail ladder, review funnel, adoption roadmap, team measures, agent authority matrix and confirmation fatigue.
- `generate_topic_diagrams.py` - hand-composed chapter concept diagrams: solution layer stacks, publisher ownership, component inclusion modes, release flows, decision grids and coverage comparisons.
- `generate_icons.py` - icon source definitions, including the briefing icons for agents, code, mentoring and scale.
- `generate.py` - D2 batch renderer and SVG post-processing.

Do not edit files under `docs/assets/diagrams/` by hand; edit the source and regenerate.
