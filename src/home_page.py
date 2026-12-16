"""The front page: three courses, progress, and how to study."""
from common import e, inline
from visuals import icon
from cartoons import SCENES

COPY = {
    "patterns": ("Design Patterns", "22 pattern من بتوع الـ OOP",
                 "كل pattern بيبدأ بمشكلة حقيقية، وبعدين الحل في رسمة بتتشغل خطوة خطوة، وdiagram، ومثال PHP و Python شغال.",
                 "ابدأ من الصفر", "what-is.html"),
    "sql": ("SQL", "33 درس من أول SELECT لحد EXPLAIN",
            "كل درس بيوريك شكل الـ data قبل وبعد، والكود بنتيجته الحقيقية، وتجرب الأمر بنفسك في المتصفح.",
            "ابدأ أول درس", "select.html"),
    "refactoring": ("Refactoring", "ريحة الكود الوحش وإزاي تظبطه",
                    "كل درس كود قبل وبعد، بنفس الـ output بالظبط، عشان تتأكد إن الـ behavior ماتغيرش وإنت بتنضف.",
                    "ابدأ الكورس", "what-is.html"),
}


def render(courses, all_lessons):
    sections = []
    glyphs = {"patterns": "𓉴 𓋹 𓇳", "sql": "𓏞 𓂀 𓈖", "refactoring": "𓆣 𓊹 𓋹"}
    for c in courses:
        name, tag, text, cta, first = COPY[c.ID]
        sections.append(
            f'<div class="glyph-rule" aria-hidden="true"><span class="hiero">{glyphs[c.ID]}</span></div>'
            f'<section class="feature c-{c.ID}" id="{c.ID}"><div class="fig">{SCENES[c.ID]("")}</div><div class="txt">'
            f'<h2><a href="{c.ID}/index.html" dir="ltr">{name}</a></h2><p class="lead">{tag}</p><p>{text}</p>'
            f'<div class="meter" data-course="{c.ID}" data-total="{len(c.LESSONS)}"><i></i><span></span></div>'
            f'<p class="actions"><a class="cta" href="{c.ID}/index.html">اعرف أكتر عن {name} »</a>'
            f'<a class="plain" href="{c.ID}/{first}">{cta}</a></p></div></section>')
    return f"""<header class="hello">
<p class="eyebrow hiero" aria-hidden="true">𓇳 𓂀 𓋹 𓆣</p>
<h1 dir="ltr">Hello, world!</h1>
<p class="lead"><strong>Egyptian Guru</strong> بيسهّل عليك تفهم كل اللي محتاج تعرفه عن الـ design patterns والـ SQL والـ refactoring، بالمصري، ومن غير ما تضيع بين الكتب والفيديوهات.</p>
<p>الموقع ده بيوريك الصورة الكبيرة: إزاي المواضيع دي بتتقاطع وبتشتغل مع بعض. أغلبها اتخترع من سنين وسنين، ولسه شغال، بس الرابط بينها لسه لغز عند أغلب المبرمجين. وده بالظبط اللي الموقع بيحاول يحله.</p>
<p class="ps"><b>P.S.</b> المحتوى بيتحدّث باستمرار. كل نقطة ليها رسمة، وكل كود اتجرّب فعلًا، وتقدر تتابع المشروع وتساهم فيه على GitHub.<span class="sign">— Egyptian Guru<small>الرسمات والمحتوى أصليين</small></span></p>
</header>
<div class="duo">
<section class="card progress"><h2>{icon("flag", size=28)} كمّل من حيث وقفت</h2>
<p>تقدّمك بيتحفظ في المتصفح بتاعك، من غير حساب ولا إيميل. ابدأ من أي كورس تحت.</p>
<p class="resume" hidden><a class="button" href="#"></a></p><p class="overall" hidden></p>
<p><a class="cta" href="patterns/what-is.html">ابدأ من الصفر »</a></p></section>
<section class="card github"><h2>{icon("code", size=28)} المشروع على GitHub</h2>
<p>الكود والمحتوى مفتوحين. لو لقيت غلطة أو عايز تضيف درس، افتح issue أو ابعت pull request.</p>
<p><a class="cta" href="https://github.com/AbdelrahmanGafour/Egyptian-Guru" rel="noopener">افتح الريبو على GitHub »</a></p></section>
</div>
{"".join(sections)}
<footer class="home-foot"><p>© 2026 Egyptian Guru. المحتوى تحت <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" rel="noopener">CC BY-NC-SA 4.0</a> والكود تحت MIT.</p>
<p><a href="https://github.com/AbdelrahmanGafour/Egyptian-Guru" rel="noopener">GitHub</a> · <a href="https://github.com/AbdelrahmanGafour/Egyptian-Guru/blob/main/CONTRIBUTING.md" rel="noopener">ساهم معانا</a> · <a href="patterns/glossary.html">قاموس المصطلحات</a></p>
<p class="credit">كل الرسمات أصلية ومرسومة خصيصًا للموقع.</p><span class="hiero" aria-hidden="true">𓂀 𓋹 𓆣 𓇳 𓂀</span></footer>"""
