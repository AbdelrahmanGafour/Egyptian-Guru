<div dir="rtl">

# المعمارية

**كود بالمصري** هو static site generator مكتوب بـ Python عادي. محتوى الدروس في ملفات نصية، وأمر واحد بيحوّلها لفولدر صفحات HTML بتشتغل من غير إنترنت.

</div>

```text
src/<course>/content/*.txt   نص الدروس         ─┐
src/<course>/code/*.txt      أمثلة الكود         │   run_examples.py       src/<course>/examples.json
src/quizzes/<course>.txt     أسئلة الاختبارات    ├─► (بينفّذ الكود) ───► (الكود + الـ output الحقيقي)
src/visuals.py + style.css   الأيقونات والرسمات  │                                  │
                                                ─┘                                  ▼
                                                                src/build.py ──► site/*.html
```

<div dir="rtl">

## الأجزاء

| الملف | مسؤوليته |
|---|---|
| `src/build.py` | نقطة البداية. بينسخ الخطوط والسكريبتات لـ `site/assets`، وبيرسم كل صفحة في كل كورس جوه الـ layout المشترك (الهيدر والـ sidebar والبحث والتنقل)، وبيبني فهرس البحث. |
| `src/course_patterns.py` و`course_sql.py` و`course_refactoring.py` | موديول لكل كورس. بيحمّل ملفات المحتوى، وبيعرّف قالب صفحة الدرس ومجموعات الـ sidebar ونتايج البحث. ليهم كلهم نفس الواجهة (`ID` و`ORDER` و`LESSONS` و`render(slug)` و`nav_groups()` و`title_of()` و`description()` و`search_entries()`). |
| `src/common.py` | أدوات مشتركة: الـ markup داخل النص (`` `code` `` و`**bold**` والروابط) وقوائم النقاط وبلوكات الاختبار وأزرار التقدّم. |
| `src/visuals.py` | نظام الرسم: مجموعة الأيقونات، ورسم الـ scenes (المشكلة والحل والتشبيه)، والشرائط الصغيرة لكل نقطة، والـ emblem لكل pattern. |
| `src/highlight.py` | تلوين الكود (PHP و Python و JavaScript و TypeScript و Java و C# و C++ و SQL) من غير أي مكتبات. |
| `src/home_page.py` | الصفحة الرئيسية: ترحيب وكارتين وقسم بالكارتون لكل كورس. |
| `src/cartoons.py` | رسمات الكارتون التلاتة في الصفحة الرئيسية (Design Patterns و SQL و Refactoring)، SVG جوه الصفحة وفيها شخصية اللوجو. |
| `src/style.css` و`src/app.js` و`src/theme.js` | الـ styles (فاتح/داكن وRTL) والسلوك (تشغيل الـ scenes خطوة خطوة والتابات والاختبار والتقدّم وواجهة البحث) وتهيئة الثيم. |
| `tools/make_engine.py` | بيجمّع sql.js (SQLite بـ WebAssembly) مع قاعدة بيانات التمرين ودوال مساعدة على طريقة MySQL في `src/assets/sqlengine.js`. |

## صفحة الدرس بتتركّب إزاي

صفحة الـ pattern (`course_patterns.pattern_page`) قالب ثابت بيتملي من أقسام الدرس:

</div>

```text
hero (emblem والاسم والـ intent)
├─ المشكلة       scene "<slug>.p" + فقرات
├─ الحل          scene "<slug>.s" (بتتشغّل) + فقرات + scene التشبيه "<slug>.a"
├─ الـ Structure  UML class diagram + نقاط «مين بيعمل إيه» + خطوات «تطبقه إزاي»
├─ الكود         تابات PHP / Python / JavaScript / TypeScript / Java / C# / C++ بالـ output الحقيقي + نقاط «الكود شغال إزاي»
├─ تستخدمه إمتى  نقاط use / avoid / pros / cons
├─ قريبة         روابط للـ patterns القريبة
└─ الاختبار + زر «علّم الدرس إنه خلص»
```

<div dir="rtl">

دروس SQL و refactoring ليها نفس الفكرة بأقسامها الخاصة.

## نظام الرسم

كل حاجة بصرية بتتولّد كـ SVG داخل الصفحة من specs نصية قصيرة، فالرسمات سهلة المراجعة في الـ diff، وبتاخد ألوان الصفحة (CSS variables)، ومش بتزوّد ملفات.

| الـ spec | الملف | بيرسمه | بيُستخدم في |
|---|---|---|---|
| Scenes | `src/<course>/content/scenes.txt` (للـ patterns) أو حقول `p`/`s`/`a` في الدرس | `visuals.scene()` | رسمات المشكلة والحل والتشبيه. العقد أيقونات بعناوين، والأسهم بين العقد. |
| Class diagrams | قسم `diagram` في الـ pattern | `course_patterns.diagram()` | رسمة الـ structure على طريقة UML. |
| شرائط النقاط | `src/patterns/content/point_art.txt` | `visuals.strip()` | رسمة صغيرة لكل نقطة في القوايم (353 نقطة). |
| Emblems | `src/patterns/content/emblems.txt` | `visuals.emblem()` | رسمة لكل pattern في الكتالوج والهيدر وقايمة القريبة وموزاييك الرئيسية. |
| الأيقونات | `ICONS` في `src/visuals.py` | `visuals.icon()` | حوالي 60 أيقونة كل اللي فوق متركّب منها. |

لو نقطة ملهاش شريط مرسوم، الـ build بيرجع لأيقونة واحدة بيختارها بالكلمات (`visuals.pick()`)، فنقص سطر مش بيكسر أي صفحة.

## الكود حقيقي

`src/patterns/run_examples.py` و`src/refactoring/run_examples.py` بيشغّلوا كل أمثلة الكود (PHP و Python، ومعاهم JavaScript و TypeScript و Java و C# و C++ في الـ patterns) (وفي refactoring بيتأكدوا إن نسخة *قبل* ونسخة *بعد* بيطبعوا نفس الحاجة). و`src/sql/run_examples.py` بيشغّل كل دروس SQL على سيرفر MariaDB مؤقت. النتايج بتتحفظ JSON جنب المحتوى والـ build بيحطها في الصفحات. عشان كده الـ output اللي تحت كل مثال هو اللي الكود طبعه فعلًا.

## محرك SQL في المتصفح

مربعات الدروس والـ Playground بيشغّلوا SQLite متحوّل لـ WebAssembly (sql.js). `tools/make_engine.py` بيحط المحرك وقاعدة بيانات التمرين ودوال مساعدة على طريقة MySQL في سكريبت واحد. الدرس مش بياخد مربع تشغيل غير لو نتيجته في المحرك طلعت زي نتيجة MariaDB الحقيقية (`tools/check_playground.py` بيتحقق من ده).

## الناتج والاستضافة

فولدر `site/` مكتفي بنفسه: روابط نسبية وخطوط متضمّنة ومفيش أي طلبات شبكة. التقدّم والثيم بيتحفظوا في `localStorage`. وGitHub Pages بيعرضه مباشرة من فرع `main`: ملف `index.html` اللي في الجذر بيحوّل لـ `site/index.html`.

</div>

## كورس OOP: الـ runner والـ playground

- `src/example_runner.py` هو الـ runner المشترك بين `src/patterns/run_examples.py` و `src/oop/run_examples.py`. بيشغّل كل مثال بـ 7 لغات (PHP و Python و JS و TS و Java و C# و C++)، ويفشل لو أي واحدة فيها error، وفي الـ OOP يفشل لو الناتج اختلف عن Python. النتايج بتتكتب في `examples.json`.
- كود الـ OOP في `src/oop/code/<slug>.txt`، ملف لكل درس، على شكل blocks `=== slug lang`. الدرس ليه `slug` (المثال) و `slug~ch` (التحدي). جوه `slug~ch` الأسطر بين `// >>> label` و `// <<<` (أو `# >>>` في Python) هي الجزء اللي الطالب بيكتبه: الـ runner بيحفظ الحل كامل كـ `slug~ch` وبيعمل starter فيه `TODO` كـ `slug~st`. الناتج المتوقع للتحدي هو اللي الحل طبعه.
- الدرس خطوة خطوة: النص في `src/oop/content/guide_*.txt` والكود في ملف الدرس نفسه على شكل blocks `slug#n` مكتوبة كتعريفات ثم سطر `@@` ثم أوامر الـ `main` (في Java و C# ممكن `@@` تانية بعدها الدوال اللي بتتحط جوه الـ class الرئيسي). الدالة `wrap()` في `example_runner.py` بتضيف الـ boilerplate لكل لغة، وبعدها كل خطوة بتتقسم زي التحدي لـ `slug#n` و`slug#n~st`. الدالة `guide_block()` في `course_oop.py` بترسم كل خطوة (بـ `div` مش `article`، لأن الـ layout بيحط الكويز قبل كل `</article>`).
- `src/playground.js` هو الـ component `.cbox` (editor وtabs اللغات وتشغيل وتلميح وحل وفحص تلقائي). JavaScript بيشتغل في Worker، وTypeScript بيتحوّل في المتصفح، وPython على Pyodide (الاتنين من jsDelivr). PHP و Java و C# و C++ بتروح لسيرفر Judge0 CE عام، فمحتاجين إنترنت.
- صفحة الدرس عبارة عن شاشات، في كل شاشة فكرة واحدة (المشكلة، الفكرة، شاشة لكل خطوة، الكود كامل، التحدي، الخلاصة ومعاها الاختبار). `lesson_page()` بيكتبها و`src/lesson.js` بيعرض واحدة واحدة، ومن غير JavaScript كلها بتظهر في الصفحة. الـ output بتاع كل مثال متغطي لحد ما المتعلم يدوس يكشفه.
- `python src/oop/make_traces.py` بيشغّل نسخة الـ Python من كل مثال سطر سطر، وبيحفظ المتغيرات والـ objects والـ output وجملة بالعربي لكل سطر في `src/oop/traces.json`، والعرض اللي في الدرس بيقرا منه. شغّله بعد `run_examples.py`.
- `python src/build.py --preview` بيعمل build في فولدر `preview/` (git بيتجاهله) ومعاه كورس الـ OOP، و`site/` بيفضل زي ما هو منشور.
- `python src/check_oop.py` بيفحص الكورس: كل الأقسام والاختبارات و7 لغات لكل مثال وتحدي والـ related links والأيقونات.
