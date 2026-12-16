# Design identity

Egyptian Guru mixes **ancient Egypt** with **software**, taking its colors from the logo (a raccoon pharaoh with a circuit-board headdress).

## Palette

| Token | Value | Use |
|---|---|---|
| `--sand` / `--papyrus` | `#faf1de` / `#fffaf0` | Page and card backgrounds |
| `--kohl` | `#231714` | Text |
| `--gold` | `#e8a945` | Brand color: active item, borders, buttons' underline |
| `--lapis` | `#1d4f9c` | Design Patterns, headings, links, sidebar (`#16305f`) |
| `--malachite` | `#138a72` | SQL |
| `--carnelian` | `#c85338` | Refactoring |

Dark mode is a night-sky lapis (`#0b1226`) with gold and sand text.

## Motifs

- **Cartouche headings**: page titles sit in a gold rounded outline with a bar at the end.
- **Zigzag borders**: the "water" pattern under the sidebar logo, in section dividers and the footer.
- **Hieroglyph details**: real Unicode glyphs (𓂀 𓋹 𓆣 𓇳 ...) rendered with the bundled *Noto Sans Egyptian Hieroglyphs* font (class `.hiero`).
- **Icon set**: `ankh`, `pyramid`, `obelisk`, `scarab`, `papyrus`, `cartouche`, `sun`, `lotus`, `horus` in `src/visuals.py` (`ICONS`). Sidebar course icons: pyramid (Patterns), papyrus (SQL), scarab (Refactoring).
- **Cartoon scenes** (`src/cartoons.py`): a papyrus UML scroll and stepped pyramid; golden-pyramidion database cylinders and a hieroglyph table; tangled blocks turned into a tidy pyramid.

## Intensity

Strong identity on the home page, sidebar and page headers; lesson bodies stay clean so reading is never competing with decoration.

## Fonts

Baloo Bhaijaan 2 (text), JetBrains Mono (code), Noto Sans Egyptian Hieroglyphs (glyph accents). All bundled offline, SIL OFL.
