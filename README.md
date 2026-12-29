<div align="center">

<img src="docs/logo.png" alt="Egyptian Guru logo" width="150">

# Egyptian Guru

**Learn programming in Egyptian Arabic: OOP, Design Patterns, SQL and Refactoring, with a drawing, working code and a quiz for every lesson.**

[English](README.md) · [العربية](README.ar.md)

[**Live site**](https://abdelrahmangafour.github.io/Egyptian-Guru/) · [Curriculum](docs/en/CURRICULUM.md) · [Architecture](docs/en/ARCHITECTURE.md) · [Design identity](docs/en/DESIGN.md) · [Content guide](docs/en/CONTENT-GUIDE.md) · [Contributing](CONTRIBUTING.md)

![Courses](https://img.shields.io/badge/courses-4-2b4a9b) ![Lessons](https://img.shields.io/badge/lessons-99-2f7d32) ![Quiz questions](https://img.shields.io/badge/quizzes-99-c2410c) ![Works offline](https://img.shields.io/badge/works-offline-132238) ![Code](https://img.shields.io/badge/code-MIT-blue) ![Content](https://img.shields.io/badge/content-CC%20BY--NC--SA%204.0-lightgrey)

<img src="docs/screenshots/home-full.png" alt="Home page of Egyptian Guru: one cartoon section per course" width="900">

</div>

---

## Why this project exists

Most programming material is in English, and the explanations assume you already think in English. **Egyptian Guru** explains the same ideas in the way Egyptian developers actually talk: Arabic sentences with the technical terms left in English (`interface`, `query`, `commit`), written right-to-left.

Every lesson follows the same rhythm, so you always know where you are:

1. **The problem** in a picture, then in a short story.
2. **The solution** in a picture you can play step by step.
3. **Real code** that was actually executed, with its real output.
4. **When to use it, and when not to.**
5. **A 3-question quiz** with an explanation for every answer.

## What you can learn

| Course | Lessons | What it covers |
|---|---:|---|
| **OOP** (البرمجة الكائنية) | 30 | Classes to SOLID, in the order of a classic OOP tutorial: classes and objects, encapsulation, inheritance and polymorphism, abstraction and interfaces, design relations, SOLID. You pick one of 7 languages first, then every lesson shows its text and code in that language only. One example grows from a program with a surprising result to a challenge: guess the output, watch the objects change line by line, and solve exercises that are checked automatically. There is a free playground page too. |
| **Design Patterns** (أنماط التصميم) | 22 | The classic GoF patterns: 5 creational, 7 structural, 10 behavioral. Examples in PHP, Python, JavaScript, TypeScript, Java, C# and C++. |
| **SQL from zero** (SQL من الصفر) | 33 | From `SELECT` to window functions, indexes, transactions and security, plus an in-browser playground. |
| **Refactoring** (Refactoring بالمصري) | 14 | Code smells and the techniques that fix them, each with before/after code. |

The full lesson list is in [docs/en/CURRICULUM.md](docs/en/CURRICULUM.md).

## A look inside

### Every pattern has its own illustration

<img src="docs/screenshots/patterns-catalog.png" alt="Catalog of behavioral patterns, each with its own illustration" width="900">

### Problem and solution, drawn

The problem and the solution of each lesson are small diagrams. The solution one can be played step by step.

<img src="docs/screenshots/pattern-problem.png" alt="Problem diagram for the Observer pattern" width="900">

### Every point has a vector strip

Each item in "who does what", "how to apply it", "how the code works", "when to use it" and "pros and cons" has its own small illustration, so you can learn by looking before you read.

<img src="docs/screenshots/pattern-points.png" alt="Vector strips next to each point of the Observer pattern" width="900">

### UML structure, then real code

<img src="docs/screenshots/pattern-structure.png" alt="UML class diagram of the Observer pattern" width="900">

<img src="docs/screenshots/pattern-code.png" alt="Language tabs (PHP, Python, JavaScript, TypeScript, Java, C#, C++) with real code and its real output" width="900">

The code has tabs for PHP, Python, JavaScript, TypeScript, Java, C# and C++ (your choice is remembered), a copy button, and the output that the code really printed when the site was built.

### Test yourself

<img src="docs/screenshots/pattern-quiz.png" alt="Three-question quiz with explanations" width="900">

Progress and quiz results are saved in your browser, and the sidebar shows how far you are in each course.

### SQL with a playground

<img src="docs/screenshots/sql-lesson.png" alt="SQL lesson: INNER JOIN" width="900">

<img src="docs/screenshots/sql-try.png" alt="Run the query in the browser" width="900">

<img src="docs/screenshots/sql-playground.png" alt="SQL playground" width="900">

### Refactoring, before and after

<img src="docs/screenshots/refactoring-solution.png" alt="Refactoring lesson: Extract Method" width="900">

### OOP in the language you choose

<img src="docs/screenshots/oop-lesson.png" alt="OOP lesson: a short program with a surprising result, guess the output first" width="900">

<img src="docs/screenshots/oop-challenge.png" alt="Challenge with a code editor, language tabs and automatic checking" width="900">

<img src="docs/screenshots/oop-playground.png" alt="Free playground for 7 languages" width="900">

### Dark mode and mobile

<p>
<img src="docs/screenshots/pattern-dark.png" alt="Dark mode" width="640">
<img src="docs/screenshots/mobile.png" alt="Mobile layout" width="200">
</p>

## Run it

It is a static website. There is nothing to install.

```text
git clone https://github.com/AbdelrahmanGafour/Egyptian-Guru.git
cd Egyptian-Guru
# open site/index.html in your browser
```

Everything (fonts, icons, the SQL engine) is bundled, so it works **offline**. You can also upload the `site/` folder to any static host.

## Build it from source

The site is generated by Python scripts from plain-text lesson files.

```text
# Python 3.10+, no third-party packages needed to build
PYTHONUTF8=1 python src/build.py      # Windows (PowerShell: $env:PYTHONUTF8=1)
python src/build.py                   # macOS / Linux
```

This rewrites `site/`. Details, including how the code examples are executed and how the checks run, are in [docs/en/DEVELOPMENT.md](docs/en/DEVELOPMENT.md).

## Repository map

```text
site/        the finished website (open site/index.html)
src/         the generator and all lesson content
  oop/         30 OOP lessons: text, 7-language code, challenges
  patterns/    22 design-pattern lessons: text, code, diagrams, illustrations
  sql/         33 SQL lessons and the practice database
  refactoring/ 14 refactoring lessons
  quizzes/     quiz questions as plain text
tools/       builds the in-browser SQL engine (SQLite as WebAssembly)
fonts/       Baloo Bhaijaan 2, JetBrains Mono
docs/        documentation (English and Arabic) and screenshots
```

## Good to know

- The SQL boxes run on SQLite in your browser, not on MariaDB/MySQL. Only lessons whose result was identical to a real MariaDB run have an in-lesson box. The other lessons show the real MariaDB output as text. The Playground accepts any SQLite-compatible SQL.
- Progress is stored in the browser (`localStorage`) on the same device.

## Contributing

Corrections, new lessons, better explanations and translations are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md) and the [content guide](docs/en/CONTENT-GUIDE.md). Spotted a mistake in a lesson? Open an issue and say which page it is on.

## License

- **Code** (the generator, scripts and styles): [MIT](LICENSE).
- **Content** (lesson text, quizzes, illustrations, diagrams): [CC BY-NC-SA 4.0](LICENSE-CONTENT.md). Share and adapt it for non-commercial use, with credit, under the same license.
- **Fonts** keep their own SIL Open Font License; see `site/assets/fonts/`.
- **Language logos** come from [Devicon](https://devicon.dev) (MIT); the logos are trademarks of their owners.
