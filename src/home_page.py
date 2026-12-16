"""The front page: three courses, progress, and how to study."""
from common import e, inline
from visuals import icon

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
    import course_sql
    bands = []
    for n, c in enumerate(courses):
        name, tag, text, cta, first = COPY[c.ID]
        if c.ID == "patterns":
            visual = c.hero_mosaic()
        elif c.ID == "sql":
            visual = f'<div class="beginner">{course_sql.picture(course_sql.LESSONS_D["where"])}</div>'
        else:
            visual = c.home_visual()
        bands.append(
            f'<section class="course-band c-{c.ID}" id="{c.ID}"><div class="cb-text">'
            f'<p class="tag">{icon(c.ICON, size=30)}<span>{tag}</span></p>'
            f'<h2><a href="{c.ID}/index.html">{c.TITLE_AR}</a></h2><p class="lead">{text}</p>'
            f'<div class="meter" data-course="{c.ID}" data-total="{len(c.LESSONS)}"><i></i><span></span></div>'
            f'<p class="actions"><a class="button" href="{c.ID}/{first}">{cta}</a><a class="button ghost" href="{c.ID}/index.html">كل الدروس</a></p>'
            f'</div><div class="cb-visual">{visual}</div></section>')
    steps = [("eye", "شوف الرسمة", "المشكلة والحل في صورة، وبتشغّلها خطوة خطوة."),
             ("code", "اقرا الكود الشغال", "كل مثال اتنفذ فعلًا، والـ output اللي قدامك هو الحقيقي."),
             ("flask", "جرّب بإيدك", "في SQL بتكتب الأمر وتشوف النتيجة، وفي الباقي تعدّل الكود وتقارن."),
             ("check", "اختبر نفسك", "3 أسئلة بعد كل درس، والتقدم بيتحفظ في المتصفح بتاعك.")]
    how = '<ol class="how">' + "".join(
        f'<li><span class="pi">{icon(i, size=36)}</span><span><b>{t}</b>{d}</span></li>' for i, t, d in steps) + "</ol>"
    return f"""<header class="home-top">
<img class="home-logo" src="assets/logo.png" alt="Egyptian Guru" width="150" height="208">
<div class="home-text"><h1>Egyptian Guru</h1>
<p class="lead">تتعلم الـ design patterns والـ SQL والـ refactoring بالمصري، والمصطلحات التقنية بالإنجليزي زي ما بتتقال في الشغل. كل نقطة ليها رسمة، وكل كود اتجرب.</p>
<p class="resume" hidden><a class="button" href="#"></a></p>
<p class="overall" hidden></p></div>
</header>
{"".join(bands)}
<section class="band"><h2>إزاي تذاكر</h2>{how}</section>"""
