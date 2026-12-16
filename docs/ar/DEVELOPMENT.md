<div dir="rtl">

# دليل التطوير

## المتطلبات

| المهمة | محتاج إيه |
|---|---|
| تبني الموقع (`src/build.py`) | Python 3.10+ ومفيش أي مكتبات خارجية. |
| تعيد تشغيل أمثلة الكود | PHP 8+ (لأمثلة PHP) و Python 3 و Node.js 22.6+ (لأمثلة JavaScript و TypeScript، والـ TypeScript بيشتغل بـ type stripping بتاع Node) و JDK 11+ (لأمثلة Java كملف واحد) و .NET SDK 8+ (لأمثلة C#) و g++ بدعم C++20 (لأمثلة C++). لو أداة ناقصة بيتخطاها مع تنبيه. أمثلة SQL محتاجة MariaDB 10.11 و`pymysql`. |
| تعيد بناء محرك SQL | Node.js وأمر `npm install` جوه `tools/` (بينزّل `sql.js`). |
| تشغّل فحوصات الموقع | `pip install playwright` ثم `playwright install chromium`. |

أول صف بس كفاية عشان تعدّل الدروس وتبني الموقع، لإن النتايج المحفوظة (`examples.json` و`results.json`) موجودة في الريبو.

## البناء

</div>

```text
# macOS / Linux
python src/build.py

# Windows PowerShell (الملفات UTF-8)
$env:PYTHONUTF8 = 1
python src/build.py
```

<div dir="rtl">

الـ build بيمسح `site/` ويعمله من جديد، وبيطبع عدد الصفحات والـ scenes وأي درس ملهوش اختبار.

## إعادة تشغيل الأمثلة

اعمل ده بس لما تغيّر كود في `src/*/code/` أو SQL في درس.

</div>

```text
python src/oop/run_examples.py            # بيكتب src/oop/examples.json (محتاج php و node و java و dotnet و g++)
python src/check_oop.py                       # بيفحص كورس الـ OOP
python src/patterns/run_examples.py       # بيكتب src/patterns/examples.json
python src/refactoring/run_examples.py    # بيكتب src/refactoring/examples.json
python src/sql/run_examples.py            # بيكتب src/sql/results.json (محتاج MariaDB)
```

<div dir="rtl">

السكريبتات بتطبع الأمثلة اللي فشلت لو مثال ضرب error أو طبع warnings، أو (في refactoring) لو ناتج قبل وبعد اختلف.

## إعادة بناء محرك SQL

</div>

```text
cd tools
npm install
cd ..
python tools/make_engine.py     # بيكتب src/assets/sqlengine.js
```

<div dir="rtl">

## الفحوصات

| السكريبت | بيتأكد من إيه |
|---|---|
| `src/check_site.py` | كل الروابط الداخلية شغالة، ومفيش overflow أفقي عند 1280 و375 بكسل، ومفيش أخطاء سكريبت، والاختبار والتقدّم والبحث والـ playground شغالين. |
| `src/check_scenes.py` | كل scene: مفيش عناوين فوق بعض، ومفيش حاجة برا الإطار، ومفيش سهم بيعدّي على عقدة. وبيكتب contact sheets في `shots/`. |
| `tools/check_playground.py` | محرك المتصفح بيرجّع نفس أول نتيجة اللي MariaDB الحقيقية بترجّعها لكل درس. |
| `src/shot.py` | لقطات شاشة: `python src/shot.py patterns/observer.html@1280@full` |

## تحديث لقطات الشاشة في الـ README

اللقطات في `docs/screenshots/` عرضها 1280 بكسل من الموقع المبني. أعد تصويرها بعد أي تغيير شكلي بـ `src/shot.py` (أو أي متصفح headless) وسيب أسامي الملفات زي ما هي، لإن الـ README بالعربي والإنجليزي بيشاوروا عليها.

## قواعد المشروع

- نص الدروس بالمصري. المصطلحات التقنية بتفضل بالإنجليزي، وبين backticks لو كود.
- أي كلام عن سلوك كود لازم يطلع من الـ output الحقيقي المحفوظ، مش من الذاكرة.
- اقرا واكتب الملفات بـ UTF-8.

</div>
