# Development guide

## Requirements

| Task | Needs |
|---|---|
| Build the site (`src/build.py`) | Python 3.10+. No third-party packages. |
| Re-run the code examples | PHP 8+ (PHP examples), Python 3, Node.js 22.6+ (JavaScript and TypeScript examples; TypeScript runs through Node type stripping) and JDK 11+ (Java examples, run as single-file programs), .NET SDK 8+ (C# examples, built as a tiny project) and g++ with C++20 (C++ examples, e.g. MinGW-w64 / WinLibs on Windows). A missing toolchain is skipped with a notice. SQL examples need MariaDB 10.11 and `pymysql`. |
| Rebuild the SQL engine | Node.js and `npm install` inside `tools/` (installs `sql.js`). |
| Run the site checks | `pip install playwright` and `playwright install chromium`. |

You only need the first row to edit lessons and rebuild the site, because the saved outputs (`examples.json`, `results.json`) are committed.

## Build

```text
# macOS / Linux
python src/build.py

# Windows PowerShell (the sources are UTF-8)
$env:PYTHONUTF8 = 1
python src/build.py
```

The build wipes and recreates `site/`, then prints the page and scene counts and any lesson that has no quiz.

## Re-run the examples

Do this only when you change code in `src/*/code/` or SQL in a lesson.

```text
python src/oop/run_examples.py            # writes src/oop/examples.json (needs php, node, java, dotnet, g++)
python src/check_oop.py                       # validates the OOP course
python src/patterns/run_examples.py       # writes src/patterns/examples.json
python src/refactoring/run_examples.py    # writes src/refactoring/examples.json
python src/sql/run_examples.py            # writes src/sql/results.json (needs MariaDB)
```

The scripts exit with failures listed if any example errors, prints warnings, or (refactoring) if the before and after outputs differ.

## Rebuild the SQL engine

```text
cd tools
npm install
cd ..
python tools/make_engine.py     # writes src/assets/sqlengine.js
```

## Checks

| Script | What it verifies |
|---|---|
| `src/check_site.py` | Every internal link resolves, no horizontal overflow at 1280 px and 375 px, no script errors, the quiz, progress, search and playground work. |
| `src/check_scenes.py` | Every scene: no overlapping labels, nothing outside its frame, no arrow crossing a node. Also writes contact sheets to `shots/`. |
| `tools/check_playground.py` | The in-browser engine returns the same first result as real MariaDB for each lesson. |
| `src/shot.py` | Screenshots: `python src/shot.py patterns/observer.html@1280@full` |

## Update the README screenshots

The screenshots in `docs/screenshots/` are 1280 px wide captures of the built site. Re-take them after a visual change with `src/shot.py` (or any headless browser) and keep the file names, because both READMEs reference them.

## Project conventions

- Lesson text is Egyptian Arabic. Technical terms stay in English, wrapped in backticks when they are code.
- Every claim about code behaviour must come from the saved real output, never from memory.
- Read and write files as UTF-8.
