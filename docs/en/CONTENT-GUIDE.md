# Content guide

How to change or add lessons. All content is plain text under `src/`. After any change run `python src/build.py` (see [DEVELOPMENT.md](DEVELOPMENT.md)).

> The fastest way to write a new lesson is to **copy an existing one** and replace its text. The formats below describe what each part means.

## 1. A design pattern

Files: `src/patterns/content/{creational,structural,behavioral}.txt`.

A pattern starts with a header line, followed by `## section` blocks:

```text
@ factory-method | Factory Method | دالة المصنع | creational | 1
## intent        one sentence: what the pattern is for
## problem       the story (paragraphs separated by a blank line)
## solution      how the pattern solves it
## analogy       an everyday comparison
## diagram       the UML structure, see "Class diagram" below
## parts         one line per participant:  Names :: role
## steps         one line per step of applying the pattern
## walk         one line per point of "how the code works"
## use           when to use it (one line each)
## avoid         when not to use it
## pros          what you gain
## cons          what you pay
## related       one line per related pattern:  slug :: why
```

Header fields: `slug | English name | Arabic name | family | difficulty 1-3`.

Inside text, `` `code` ``, `**bold**` and `[link](page.html)` are supported.

### Class diagram

```text
node N 0 0 a Notifier notify();createChannel()
node C 2 0 i Channel send()
edge EN N inh
edge E C impl
edge N C use
```

- `node KEY column row kind Name members`. Kind is `c` (class), `i` (interface) or `a` (abstract class). Members are separated by `;`.
- `edge FROM TO kind`. Kind is `inh` (inheritance), `impl` (implements), `use` (uses) or `has` (holds).

### Code examples

`src/patterns/code/*.txt`, one block per language:

```text
=== factory-method php
<?php ...
=== factory-method python
...
=== factory-method js
...
```

Languages: `php`, `python`, `js`, `ts`, `java`, `cs`, `cpp`. A pattern may have any subset, but every other language should print exactly what the Python version prints (the runner reports a `DIFF` otherwise). Rules that keep the examples runnable:

- **TypeScript** runs through Node's type stripping, so use only erasable syntax: no `enum`, no parameter properties (`constructor(private x: T)`), no namespaces.
- **Java** runs as a single source file (`java File.java`), so the **first** top-level class must be `Main` with `main`; helper classes and interfaces go below it, with no `public` modifier.
- **C#** is built as a .NET 8 console project: write top-level statements first, then the types, with explicit `using` lines (implicit usings are off; invariant culture is on).
- **C++** is compiled with `g++ -std=c++20 -Wall -Wextra -static`, so it must have a `main` and compile with no warnings; `std::format` is available.

Then run `python src/patterns/run_examples.py`. The output printed by your code becomes the "Output" box on the page.

### Scenes (problem / solution / analogy)

`src/patterns/content/scenes.txt`, three lines per pattern, with the suffix `.p` (problem), `.s` (solution, playable) and `.a` (analogy):

```text
builder.s = plane:flight() | hotel:hotel() | car:transfer() | check:build() ;; 1>2, 2>3, 3>4 ;; step by step, and at the end a complete object
```

Format: `columns ;; arrows ;; caption`.

- Columns are separated by `|`. Several nodes in one column are separated by `,`.
- A node is `icon:label`. In a label, `/` starts a new line.
- Arrows are `from>to` using the node numbers in reading order (starting at 1), with an optional `:text` on the arrow.

### Point strips

`src/patterns/content/point_art.txt`, one line per point of a list:

```text
observer.steps.3 = bell:Publisher > plus:subscribe, cross:unsubscribe
```

- The key is `pattern.section.N`, where section is `parts`, `steps`, `walk`, `use`, `avoid`, `pros` or `cons`, and N is the line number inside that section (starting at 1).
- `a > b` draws an arrow from a to b. `a, b` puts two icons side by side with no arrow.
- Keep it to 2–4 icons and labels of 12 characters or fewer, so it fits (the strip scales down if it is wider than about 330 px).

### Pattern emblem

`src/patterns/content/emblems.txt`:

```text
proxy = pair | shield | user,globe
```

Format: `slug = layout | main icon | helper icons`. Layouts: `fan`, `funnel`, `chain`, `pair`, `hub`, `rings`, `stack`, `loop`.

### Icons

The icon names usable everywhere above are the keys of `ICONS` in `src/visuals.py` (for example `user`, `box`, `gear`, `bell`, `shield`, `globe`). To add one, draw it on a 48×48 grid using the helper functions at the top of that file (`P` path, `R` rectangle, `C` circle, `L` line) and add it to `ICONS`.

## 2. An SQL lesson

Files: `src/sql/content/{beginner,intermediate,advanced}.txt`, practice data in `src/sql/practice.sql`.

Header: `@ slug | English title | short Arabic subtitle | difficulty`. The sections include the story, diagrams (`p`, `s`, `a` scene lines), explanation, the queries to run, common mistakes, tips, an exercise and its answer. Copy a finished lesson such as `select` as the template.

After editing queries run `python src/sql/run_examples.py` (needs MariaDB), then `python tools/check_playground.py` to see which lessons can have a runnable in-browser box.

## 3. A refactoring lesson

Files: `src/refactoring/content/{smells,techniques}.txt` and the before/after code in `src/refactoring/code/`.

Header: `@ slug | English title | Arabic name | smells or techniques | difficulty`. In the code files each example has two parts separated by a `--- after` line:

```text
=== long-method php
<the smelly version>
--- after
<the refactored version>
```

`python src/refactoring/run_examples.py` fails if the two versions do not print the same output, which is the whole point of a refactoring.

## 4. A quiz

`src/quizzes/<course>.txt`:

```text
@ select
? Which query returns only two columns from customers?
+ the correct answer
- a wrong answer
- another wrong answer
! why the correct answer is correct
```

Each lesson needs at least 2 wrong answers and an explanation (`!`). The build shuffles the options so the right answer is not always in the same place.

## 5. Writing style

- Egyptian Arabic, friendly and direct. Keep terms like `class`, `query` and `commit` in English.
- Start from a **problem** the reader can picture, then show the solution.
- Say when **not** to use something. Every pattern has an "avoid" section for a reason.
- One idea per line in the point lists. The strips assume short lines.

## Writing an OOP lesson

The learner picks one language and sees that one only, so write lesson text for all seven:

- `[[python: text | java,cs: text | *: text]]` keeps the part for the learner's language (`*` is everyone else; a line that ends up empty is dropped). Never name another language.
- Write names in `code` as in the JavaScript version (`car.speed`, `this.name`, `describe()`). They are rewritten for each language (`$car->speed`, `self.name`, `Describe()`).
- One example per lesson, growing from the problem to the challenge. `classes-objects` is the model. The `slug#0` code is a short program with the problem still in it, shown on the first screen (it runs and prints a surprising result), and `## after` is what the learner reads once they have revealed its output.
- After changing code run `python src/oop/run_examples.py <slug>`, `python src/oop/make_traces.py` and `python src/check_oop.py`. `python src/oop/trace_coverage.py --why` lists the examples that have no line-by-line player in some language.

Lessons live in `src/oop/content/<family>.txt` (any file name: the group of a lesson is the `family` in its header: `classes`, `encap`, `inherit`, `abstract`, `relations`, `solid`; the order of the course is `SEQ` in `src/course_oop.py`), one `@ slug | English title | Arabic title | family | level` block each, with the same sections as a pattern lesson plus `challenge` (the task, in Arabic) and `hint` (3 lines, shown one by one).

Code goes in `src/oop/code/<slug>.txt`, one file per lesson, as `=== slug lang` blocks for all 7 languages (`php python js ts java cs cpp`), plus `=== slug~ch lang` for the challenge. Mark the part the learner writes with `// >>> what to write` and `// <<<` (`# >>>` in Python). Rules: every language must print exactly the same text (print booleans as words like `yes`/`no`, use integers); C# must stay C# 7.3 (classic `class Program { static void Main() }`); Java's first class is `public class Main`; C++ is C++17 and must compile with no warnings; TypeScript must run in Node strip-only mode (no enums, no parameter properties).

### The step-by-step guide (every lesson needs 3 or more steps)

Each lesson also has a "Step by step" section: small steps, each with a short explanation, the same code in 7 languages with its real output, and a fill-in-the-blank exercise that is checked automatically.

- **Text** goes in `src/oop/content/guide_*.txt`: `@ slug`, then one `# step title` per step, `- ` bullet lines (one idea each), `? the exercise` (one line) and `! hint 1 | hint 2 | hint 3`.
- **Code** goes in the lesson's own file, `src/oop/code/<slug>.txt`, as `=== slug#1 lang` blocks (`#1`, `#2`, ... match the steps). Write the declarations, then a line `@@`, then the statements of `main`. In Java and C#, functions outside any class go after a second `@@` and end up in the main class. The runner adds the boilerplate (`<?php`, `import java.util.*;`, `public class Main`, `using System;`, `#include <iostream>`, `int main()`), and hoists your own `import`/`using`/`#include` lines. Put the `>>>`/`<<<` markers around the exercise: the learner gets a starter with a `TODO` in its place.
- Make the starter fail: if the exercise code is removed, the output must change (the check in the browser verifies that the solution passes and the starter does not).
- Avoid reserved words as names (`print` is fine as a method, but not `double` or `Fn` in PHP), and keep the output identical in all 7 languages.

Then run `python src/oop/run_examples.py --jobs 8` (optionally with slugs to run only those lessons), add 3 quiz questions to `src/quizzes/oop.txt`, and run `python src/check_oop.py` (it also checks the guide steps).
