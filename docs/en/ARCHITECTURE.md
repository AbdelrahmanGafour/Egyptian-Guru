# Architecture

Egyptian Guru is a **static site generator** written in plain Python. Lesson content lives in text files; one command turns it into a folder of HTML pages that works offline.

```text
src/<course>/content/*.txt   lesson text      ─┐
src/<course>/code/*.txt      code examples     │   run_examples.py      src/<course>/examples.json
src/quizzes/<course>.txt     quiz questions    ├─► (executes code) ───► (real code + real output)
src/visuals.py + style.css   icons, scenes     │                                  │
                                              ─┘                                  ▼
                                                              src/build.py ──► site/*.html
```

## The pieces

| File | Responsibility |
|---|---|
| `src/build.py` | Entry point. Copies fonts and scripts into `site/assets`, renders every page of every course into the shared layout (header, sidebar, search, pager), builds the search index. |
| `src/course_oop.py`, `course_patterns.py`, `course_sql.py`, `course_refactoring.py` | One module per course. Each loads its content files, defines the page template of a lesson, the sidebar groups and the search entries. They all expose the same interface (`ID`, `ORDER`, `LESSONS`, `render(slug)`, `nav_groups()`, `title_of()`, `description()`, `search_entries()`). |
| `src/common.py` | Shared helpers: inline markup (`` `code` ``, `**bold**`, links), point lists, quiz blocks, progress buttons. |
| `src/visuals.py` | The drawing system: the icon set, the scene renderer (problem / solution / analogy diagrams), the per-point strips, and the per-pattern emblems. |
| `src/highlight.py` | Syntax highlighting for the PHP, Python, JavaScript, TypeScript, Java, C#, C++ and SQL code blocks, with no dependencies. |
| `src/home_page.py` | The home page: greeting, two cards, and one cartoon section per course. |
| `src/cartoons.py` | The cartoon scenes of the home page, one per course, drawn as inline SVG with the logo mascot as the character. |
| `src/style.css`, `src/app.js`, `src/theme.js` | Styles (light/dark, RTL), behaviour (step-by-step scenes, tabs, quiz, progress, search UI) and theme bootstrap. |
| `tools/make_engine.py` | Bundles sql.js (SQLite as WebAssembly) with the practice database and MySQL-style helper functions into `src/assets/sqlengine.js`. |

## How a lesson page is assembled

A pattern page (`course_patterns.pattern_page`) is a fixed template filled from the lesson's sections:

```text
hero (emblem, name, intent)
├─ Problem        scene "<slug>.p" + paragraphs
├─ Solution       scene "<slug>.s" (playable) + paragraphs + analogy scene "<slug>.a"
├─ Structure      UML class diagram + "who does what" points + "how to apply" steps
├─ Code           PHP / Python / JavaScript / TypeScript / Java / C# / C++ tabs with real output + "how the code works" points
├─ When           use / avoid / pros / cons points
├─ Related        links to neighbouring patterns
└─ Quiz + "mark lesson as done"
```

SQL and refactoring lessons use the same idea with their own sections.

## The drawing system

Everything visual is generated as inline SVG from short text specs, so illustrations are diffable, themeable (they use the page's CSS variables) and cost no extra files.

| Spec | File | Rendered by | Used for |
|---|---|---|---|
| Scenes | `src/<course>/content/scenes.txt` (patterns) or the `p`/`s`/`a` fields of a lesson | `visuals.scene()` | Problem, solution and analogy diagrams. Nodes are icons with labels, edges are arrows. |
| Class diagrams | the `diagram` section of a pattern | `course_patterns.diagram()` | UML-style structure diagram. |
| Point strips | `src/patterns/content/point_art.txt` | `visuals.strip()` | One small illustration for each point of a list (353 points). |
| Emblems | `src/patterns/content/emblems.txt` | `visuals.emblem()` | One illustration per pattern for the catalog, header, related list and home mosaic. |
| Icons | `ICONS` in `src/visuals.py` | `visuals.icon()` | The 60-odd icons all of the above are made from. |

If a point has no hand-made strip, the build falls back to a single icon picked by keyword (`visuals.pick()`), so a missing entry never breaks a page.

## Code examples are real

`src/patterns/run_examples.py` and `src/refactoring/run_examples.py` run every code example (PHP, Python, plus JavaScript, TypeScript, Java, C# and C++ for patterns) (and, for refactoring, check that the *before* and *after* versions print the same thing). `src/sql/run_examples.py` runs every SQL lesson on a throw-away MariaDB server. The results are saved as JSON next to the content, and the build embeds those saved outputs. That is why the output you see under each example is what the code really printed.

## The in-browser SQL engine

The lesson boxes and the Playground run SQLite compiled to WebAssembly (sql.js). `tools/make_engine.py` inlines the engine, the practice database and some MySQL-style helper functions into one script. A lesson only gets a runnable box if its result in the engine matched the real MariaDB result (`tools/check_playground.py` verifies this).

## Output and hosting

`site/` is self-contained: relative links, bundled fonts, no network requests. Progress and theme are stored in `localStorage`. GitHub Pages serves it straight from the `main` branch: the root `index.html` redirects to `site/index.html`.

## OOP course: runner and playground

- `src/example_runner.py` is the shared runner behind `src/patterns/run_examples.py` and `src/oop/run_examples.py`. It runs every example in 7 languages (PHP, Python, JS, TS, Java, C#, C++), fails on any error and, for OOP, on any output that differs from Python. Results go to `examples.json`.
- OOP code lives in `src/oop/code/<slug>.txt`, one file per lesson, as `=== slug lang` blocks. A lesson has `slug` (the example) and `slug~ch` (the challenge). Inside `slug~ch`, the lines between `// >>> label` and `// <<<` (`# >>>` in Python) are the part the learner writes: the runner saves the clean solution as `slug~ch` and an auto-made starter with a `TODO` as `slug~st`. The expected output of a challenge is what the solution printed.
- The step-by-step guide: text in `src/oop/content/guide_*.txt`, code in the lesson's own file as `slug#n` blocks written as declarations, a line `@@`, then the statements of `main` (Java and C# may add a second `@@` followed by functions that belong to the main class). `wrap()` in `example_runner.py` adds the per-language boilerplate, then each step is split like a challenge into `slug#n` and `slug#n~st`. `guide_block()` in `course_oop.py` renders every step (a `div`, never an `article`, because the layout injects the quiz before each `</article>`).
- `src/playground.js` is the `.cbox` component (editor, language tabs, run, hint, solution, auto-check). JavaScript runs in a Worker, TypeScript is transpiled in the browser and Python runs on Pyodide (both from jsDelivr); PHP, Java, C# and C++ go to a public Judge0 CE server, so they need internet.
- A lesson page is a row of screens with one idea on each (problem, idea, one per guide step, whole code, challenge, summary with the quiz). `lesson_page()` writes them, `src/lesson.js` shows one at a time; without JavaScript they are all on the page. The output of every example is covered until the learner clicks to reveal it.
- `python src/oop/make_traces.py` runs the Python version of every example line by line and saves the variables, the objects, the output and an Arabic sentence per line to `src/oop/traces.json`. The player in the lesson reads it. Run it after `run_examples.py`.
- `python src/build.py --preview` builds into `preview/` (ignored by git) with the OOP course included, so `site/` stays as published.
- `python src/check_oop.py` validates the course: all sections, quizzes, 7 languages for every example and challenge, related links and icons.
