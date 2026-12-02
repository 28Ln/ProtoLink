# Set A reference asset pack

Extracted from `design/p8/set-a/index.html`. Do not hand-edit; the canonical
source remains `design/p8/set-a/index.html`. The historical extractor is archived
under `dist/archive/convergence-2026-12-02/scripts/` and is not part of the active toolchain.

## What is here

- `set-a.css` — full reference CSS, including design tokens and component styles.
- `tokens.json` — dark/light CSS variables extracted from `:root` and `body.light`.
- `pages.json` — 16 page records: key, name, group, icon, tabs, link, actions.
- `icons.json` — page key → prototype text icon.
- `logo-pl.svg` — portable SVG version of the prototype's `PL` brand mark.
- `waveform-sample.svg` — rendered Set A waveform sample (when Chrome is available).
- `waveform-template-*.txt` — the JS SVG template; a source artifact,
  not a standalone renderable SVG.
- `manifest.json` — source hash, counts, missing-asset declaration.

## Important: there were no external assets to download

Set A is a self-contained HTML prototype. It contains **0 `<img>` tags and 0
`url(...)` assets**, and **no `@font-face`**. The visual 'assets' are:

1. CSS tokens and component rules;
2. Unicode text icons from `PAGES`;
3. one dynamically generated inline SVG waveform;
4. the PNG reference screenshots under `design/p8/set-a/shots/`.

Fonts are Windows system fonts (Segoe UI / Microsoft YaHei / Cascadia Mono /
Consolas). They cannot be redistributed as project assets; the production app
must use the same font stack or an approved open-source substitute.

## Reference screenshots

The 145-shot canonical set remains at `design/p8/set-a/shots/` and is indexed by
`design/p8/set-a/shots/manifest.json`. Current status is in `docs/STATUS.md`. This pack
does not duplicate the screenshot set.
