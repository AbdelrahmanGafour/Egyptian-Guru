# Design identity

Egyptian Guru mixes **ancient Egypt** with **software**, taking its colors from the logo (a raccoon pharaoh with a circuit-board headdress).

## Palette

| Token | Value | Use |
|---|---|---|
| `--sand` / `--papyrus` | `#faf1de` / `#fffaf0` | Page background / code captions, inputs, tables |
| `--kohl` | `#231714` | Text |
| `--gold` | `#e8a945` | Brand color: active item, borders |
| `--lapis` | `#1d4f9c` | Design Patterns, links, sidebar (`#16305f`) |
| `--malachite` | `#138a72` | SQL drawings; SQL text uses the darker `#0f7360` |
| `--carnelian` | `#c85338` | Refactoring drawings, progress bar; text uses `#b3412a` |

Text accents are darker than the logo colors so they reach WCAG AA (4.5:1) on sand. Filled buttons take their text color from `--on`.

Dark mode is a night-sky lapis (`#0b1226`) with gold and sand text.

## Motifs

- **Zigzag borders**: the "water" pattern under the sidebar logo, in section dividers and the footer.
- **Icon set**: `ankh`, `pyramid`, `obelisk`, `scarab`, `papyrus`, `cartouche`, `sun`, `lotus`, `horus` in `src/visuals.py` (`ICONS`). Sidebar course icons: pyramid (Patterns), papyrus (SQL), scarab (Refactoring).
- **Cartoon scenes** (`src/cartoons.py`): a papyrus UML scroll and stepped pyramid; golden-pyramidion database cylinders and a sandstone table tablet; tangled blocks turned into a tidy pyramid.

## Layout: a printed course book

- **No cards.** Content sits on the page. Sections, lists and the catalog are separated by 1px rules.
- **Figures** have no frame: drawing, ink rule, then a caption with a number ("رسمة 2"). `visuals.number_figures()` numbers them per page.
- **Catalogs** are an index: emblem, name, one line about it.
- **Lists**: numerals for steps, `+` and `−` for pros and cons. Only the hand-written strips in `point_art.txt` get a drawing; nothing picks an icon automatically.
- **Corners**: code, figures and tables are square; buttons and inputs are 4 to 5px.
- **Not used**: gradients, pill shapes, emoji as icons, tinted boxes around icons.

## Intensity

Strong identity on the home page, sidebar and page headers; lesson bodies stay clean so reading is never competing with decoration.

## Fonts

Baloo Bhaijaan 2 (text), JetBrains Mono (code). All bundled offline, SIL OFL.
