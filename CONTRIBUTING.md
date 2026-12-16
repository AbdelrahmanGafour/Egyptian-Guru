# Contributing · المساهمة

Thank you for helping Arabic learners. This project is a learning resource first, so **accuracy and clarity matter more than volume**.

شكرًا إنك بتساعد متعلمين العربي. المشروع مرجع تعليمي قبل أي حاجة، فالدقة والوضوح أهم من الكمّ.

## Ways to help · إزاي تساعد

- **Report a mistake** in a lesson, a quiz answer or an example. Open an issue and include the page (for example `patterns/observer.html`) and what is wrong.
- **Improve an explanation** that was hard to follow. Short, concrete, with a picture in mind.
- **Add a lesson** (a pattern, an SQL topic, a refactoring) by following the [content guide](docs/en/CONTENT-GUIDE.md) · [دليل المحتوى](docs/ar/CONTENT-GUIDE.md).
- **Improve the visuals**: better icon choices for a point strip, a new icon, a clearer scene.
- **Translate** the documentation or the READMEs.

## Before you open a pull request · قبل الـ PR

1. Edit the **sources in `src/`**, never the generated files in `site/` by hand.
2. Rebuild: `python src/build.py` (on Windows set `PYTHONUTF8=1`).
3. If you changed code examples or SQL, re-run the matching `run_examples.py` so the saved outputs match the code.
4. Open the pages you changed in a browser, in light and dark mode and at phone width.
5. Commit the sources **and** the rebuilt `site/`, so the repository always contains a working site.

## Rules for content · قواعد المحتوى

- Egyptian Arabic, technical terms in English.
- Every code example must run, and the page must show what it really prints.
- Say when a technique should **not** be used.
- Illustrations must be original. Please do not copy artwork, text or code from other websites or books.
- By contributing you agree that your code is released under [MIT](LICENSE) and your lessons and illustrations under [CC BY-NC-SA 4.0](LICENSE-CONTENT.md).

## Commit messages

Short and in the imperative: `Fix Observer quiz answer`, `Add Extract Class lesson`.

## Behaviour

Be kind and patient. Many contributors are students. Assume good faith, explain your reasoning, and keep feedback about the work, not the person.
