<div dir="rtl">

# دليل المحتوى

إزاي تعدّل درس أو تضيف درس جديد. كل المحتوى ملفات نصية جوه `src/`. بعد أي تعديل شغّل `python src/build.py` (شوف [DEVELOPMENT.md](DEVELOPMENT.md)).

> أسرع طريقة تكتب درس جديد إنك **تنسخ درس موجود** وتبدّل نصه. الصيغ اللي تحت بتشرح كل جزء معناه إيه.

## 1. design pattern

الملفات: `src/patterns/content/{creational,structural,behavioral}.txt`.

الـ pattern بيبدأ بسطر header وبعده بلوكات `## section`:

</div>

```text
@ factory-method | Factory Method | دالة المصنع | creational | 1
## intent        جملة واحدة: الـ pattern ده لإيه
## problem       الحدوتة (الفقرات بينها سطر فاضي)
## solution      الـ pattern بيحل المشكلة إزاي
## analogy       تشبيه من الحياة
## diagram       الـ UML structure، شوف «Class diagram» تحت
## parts         سطر لكل مشارك:  Names :: الدور
## steps         سطر لكل خطوة من خطوات التطبيق
## walk         سطر لكل نقطة في «الكود شغال إزاي»
## use           تستخدمه إمتى (سطر لكل حالة)
## avoid         تبعد عنه إمتى
## pros          هتكسب إيه
## cons          هتدفع إيه
## related       سطر لكل pattern قريب:  slug :: السبب
```

<div dir="rtl">

حقول الـ header: `slug | الاسم بالإنجليزي | الاسم بالعربي | family | الصعوبة من 1 لـ 3`.

جوه النص بتشتغل `` `code` `` و`**bold**` و`[link](page.html)`.

### الـ Class diagram

</div>

```text
node N 0 0 a Notifier notify();createChannel()
node C 2 0 i Channel send()
edge EN N inh
edge E C impl
edge N C use
```

<div dir="rtl">

- `node KEY column row kind Name members`. النوع `c` (class) أو `i` (interface) أو `a` (abstract class). الـ members بينهم `;`.
- `edge FROM TO kind`. النوع `inh` (وراثة) أو `impl` (implements) أو `use` (بيستخدم) أو `has` (شايل).

### أمثلة الكود

`src/patterns/code/*.txt`، بلوك لكل لغة:

</div>

```text
=== factory-method php
<?php ...
=== factory-method python
...
=== factory-method js
...
```

<div dir="rtl">

اللغات: `php` و`python` و`js` و`ts` و`java` و`cs` و`cpp`. أي لغة زيادة لازم تطبع نفس اللي نسخة Python بتطبعه بالظبط (الـ runner بيعرض `DIFF` لو فيه اختلاف). **TypeScript** بيشتغل بـ type stripping بتاع Node، فاستخدم syntax يتشال بس: من غير `enum` ولا parameter properties. **Java** بتشتغل كملف واحد (`java File.java`)، فأول class في الملف لازم يبقى `Main` فيه `main`، والباقي تحته من غير `public`. **C#** بتتبني كمشروع console على .NET 8: اكتب الـ top-level statements الأول وبعدها الـ types، وبـ `using` صريحة. **C++** بتتعمل compile بـ `g++ -std=c++20 -Wall -Wextra -static` فلازم يبقى فيها `main` وتتبني من غير warnings.

بعدين شغّل `python src/patterns/run_examples.py`. اللي كودك بيطبعه بيبقى مربع «الـ Output» في الصفحة.

### الـ Scenes (المشكلة / الحل / التشبيه)

`src/patterns/content/scenes.txt`، تلات سطور لكل pattern بالـ suffix `.p` (المشكلة) و`.s` (الحل، بتتشغّل) و`.a` (التشبيه):

</div>

```text
builder.s = plane:flight() | hotel:hotel() | car:transfer() | check:build() ;; 1>2, 2>3, 3>4 ;; خطوة خطوة، وفي الآخر object كامل
```

<div dir="rtl">

الصيغة: `أعمدة ;; أسهم ;; تعليق`.

- الأعمدة بينها `|`. لو في العمود الواحد أكتر من عقدة بينهم `,`.
- العقدة `icon:label`. جوه الـ label علامة `/` بتبدأ سطر جديد.
- السهم `من>إلى` بأرقام العقد بترتيب القراءة (من 1)، وممكن `:نص` على السهم.

### شرائط النقاط

`src/patterns/content/point_art.txt`، سطر لكل نقطة في قايمة:

</div>

```text
observer.steps.3 = bell:Publisher > plus:subscribe, cross:unsubscribe
```

<div dir="rtl">

- المفتاح `pattern.section.N`، والـ section هو `parts` أو `steps` أو `walk` أو `use` أو `avoid` أو `pros` أو `cons`، والـ N رقم السطر جوه القسم (من 1).
- `a > b` بترسم سهم من a لـ b. و`a, b` بتحط أيقونتين جنب بعض من غير سهم.
- خليها من 2 لـ 4 أيقونات وعناوين 12 حرف أو أقل عشان تتحط (الشريط بيصغّر نفسه لو عرضه زاد عن حوالي 330 بكسل).

### الـ Emblem

`src/patterns/content/emblems.txt`:

</div>

```text
proxy = pair | shield | user,globe
```

<div dir="rtl">

الصيغة: `slug = layout | الأيقونة الأساسية | الأيقونات المساعدة`. الـ layouts: `fan` و`funnel` و`chain` و`pair` و`hub` و`rings` و`stack` و`loop`.

### الأيقونات

أسامي الأيقونات اللي تقدر تستخدمها في كل اللي فوق هي مفاتيح `ICONS` في `src/visuals.py` (مثلًا `user` و`box` و`gear` و`bell` و`shield` و`globe`). لو عايز تضيف واحدة، ارسمها على شبكة 48×48 بدوال المساعدة اللي في أول الملف (`P` مسار و`R` مستطيل و`C` دايرة و`L` خط) وضيفها في `ICONS`.

## 2. درس SQL

الملفات: `src/sql/content/{beginner,intermediate,advanced}.txt`، وبيانات التمرين في `src/sql/practice.sql`.

الـ header: `@ slug | العنوان بالإنجليزي | عنوان فرعي بالعربي | الصعوبة`. الأقسام فيها الحدوتة والرسمات (سطور `p` و`s` و`a`) والشرح والـ queries اللي هتتشغّل والأخطاء الشائعة والنصايح وتمرين وإجابته. انسخ درس خلصان زي `select` كقالب.

بعد ما تعدّل الـ queries شغّل `python src/sql/run_examples.py` (محتاج MariaDB)، وبعدها `python tools/check_playground.py` عشان تعرف أنهي دروس ينفع يبقى ليها مربع تشغيل في المتصفح.

## 3. درس refactoring

الملفات: `src/refactoring/content/{smells,techniques}.txt` وكود قبل/بعد في `src/refactoring/code/`.

الـ header: `@ slug | العنوان بالإنجليزي | الاسم بالعربي | smells أو techniques | الصعوبة`. في ملفات الكود كل مثال من جزأين بينهم سطر `--- after`:

</div>

```text
=== long-method php
<النسخة بريحتها>
--- after
<النسخة بعد الـ refactoring>
```

<div dir="rtl">

`python src/refactoring/run_examples.py` بيفشل لو النسختين مطبعوش نفس الناتج، وده أصل الـ refactoring.

## 4. الاختبار

`src/quizzes/<course>.txt`:

</div>

```text
@ select
? أنهي query بترجّع عمودين بس من customers؟
+ الإجابة الصح
- إجابة غلط
- إجابة غلط تانية
! ليه الإجابة الصح صح
```

<div dir="rtl">

كل سؤال محتاج إجابتين غلط على الأقل وتفسير (`!`). الـ build بيخلط ترتيب الاختيارات عشان الإجابة الصح مش تفضل في نفس المكان.

## 5. أسلوب الكتابة

- مصري، ودود ومباشر. سيب مصطلحات زي `class` و`query` و`commit` بالإنجليزي.
- ابدأ بـ **مشكلة** القارئ يقدر يتخيلها، وبعدين وريه الحل.
- قول تبعد عنه إمتى. كل pattern فيه قسم «avoid» لسبب.
- فكرة واحدة في كل سطر في قوايم النقاط. الشرائط مبنية على سطور قصيرة.

</div>

## كتابة درس OOP

المتعلم بيختار لغة واحدة ومبيشوفش غيرها، فاكتب نص الدرس للـ 7 لغات:

- `[[python: نص | java,cs: نص | *: نص]]` بيسيب الجزء بتاع لغة المتعلم (`*` يعني الباقي، والسطر اللي يطلع فاضي بيتشال). متذكرش اسم لغة تانية أبدًا.
- اكتب الأسماء جوه `code` زي نسخة JavaScript (`car.speed` و`this.name` و`describe()`)، وهي بتتحول لكل لغة (`$car->speed` و`self.name` و`Describe()`).
- مثال واحد في الدرس بيكبر من المشكلة لحد التحدي. النموذج هو `classes-objects`. كود `slug#0`: برنامج قصير لسه فيه المشكلة، بيظهر في أول شاشة وبيطبع ناتج مفاجئ، و`## after` هو الكلام اللي بيظهر بعد ما المتعلم يكشف الـ output.
- بعد أي تغيير في الكود شغّل `python src/oop/run_examples.py <slug>` و`python src/oop/make_traces.py` و`python src/check_oop.py`. و`python src/oop/trace_coverage.py --why` بيقولك أنهي أمثلة ملهاش عرض سطر سطر في لغة معينة.

الدروس في `src/oop/content/<family>.txt` (اسم الملف مش مهم: مجموعة الدرس هي `family` في الـ header: `classes` و`encap` و`inherit` و`abstract` و`relations` و`solid`، وترتيب الكورس هو `SEQ` في `src/course_oop.py`)، كل درس block بالشكل `@ slug | العنوان بالإنجليزي | العنوان بالعربي | family | level`، وفيه نفس أقسام درس الـ pattern ومعاها `challenge` (المطلوب بالعربي) و`hint` (3 أسطر بتظهر واحد واحد).

الكود في `src/oop/code/<slug>.txt`، ملف لكل درس، على شكل blocks `=== slug lang` للـ 7 لغات (`php python js ts java cs cpp`)، ومعاهم `=== slug~ch lang` للتحدي. علّم الجزء اللي الطالب بيكتبه بـ `// >>> المطلوب` و `// <<<` (أو `# >>>` في Python). القواعد: كل اللغات لازم تطبع نفس النص بالظبط (اطبع الـ boolean ككلمة زي `yes`/`no` واستخدم أرقام صحيحة)؛ الـ C# يفضل C# 7.3 (`class Program { static void Main() }` الكلاسيكي)؛ أول class في Java هو `public class Main`؛ الـ C++ بـ C++17 ولازم يتكمبل من غير warnings؛ والـ TypeScript لازم يشتغل في Node بوضع strip-only (من غير enums ولا parameter properties).

### الدرس خطوة خطوة (كل درس محتاج 3 خطوات أو أكتر)

كل درس فيه قسم «الدرس خطوة خطوة»: خطوات صغيرة، كل خطوة فيها شرح قصير، ونفس الكود بالـ 7 لغات مع ناتجه الحقيقي، وتمرين «كمّل الناقص» بيتصحح أوتوماتيك.

- **النص** في `src/oop/content/guide_*.txt`: `@ slug`، وبعدها `# عنوان الخطوة` لكل خطوة، وأسطر `- ` (فكرة في كل سطر)، و`? التمرين` (سطر واحد)، و`! تلميح 1 | تلميح 2 | تلميح 3`.
- **الكود** في ملف الدرس نفسه `src/oop/code/<slug>.txt` على شكل blocks `=== slug#1 lang` (الأرقام `#1` و`#2`... بتطابق الخطوات). اكتب التعريفات الأول، وبعدها سطر `@@`، وبعدها أوامر الـ `main`. في Java و C# الدوال اللي برا أي class بتتكتب بعد `@@` تانية، وبتتحط جوه الـ class الرئيسي. الـ runner بيضيف الـ boilerplate (`<?php` و`import java.util.*;` و`public class Main` و`using System;` و`#include <iostream>` و`int main()`) وبيطلّع أسطر `import`/`using`/`#include` بتوعك لفوق. حط علامات `>>>`/`<<<` حوالين التمرين: الطالب بياخد starter فيه `TODO` مكانه.
- خلّي الـ starter يفشل: لو شلت كود التمرين لازم الناتج يتغيّر (فحص المتصفح بيتأكد إن الحل بينجح والـ starter لأ).
- ماتستخدمش كلمات محجوزة كأسماء (`print` عادي كاسم method، لكن `double` أو `Fn` في PHP لأ)، وخلّي الناتج واحد في الـ 7 لغات.

بعدين شغّل `python src/oop/run_examples.py --jobs 8` (وممكن تديله slugs عشان يشغّل دروس معينة)، وزوّد 3 أسئلة في `src/quizzes/oop.txt`، وشغّل `python src/check_oop.py` (وهو بيفحص خطوات الدرس كمان).
