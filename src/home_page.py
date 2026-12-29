"""The front page: the courses, where the reader stopped, and the project on GitHub."""
from cartoons import SCENES
from common import e

# course -> (subtitle, text, first lesson, its title)
COPY = {
    "oop": ("30 درس من الـ class لحد SOLID",
            "اختار لغتك مرة واحدة، والكورس كله يمشي بيها. كل درس برنامج صغير بيكبر معاك، وتقدر تمشي في الكود سطر سطر وتشوف الـ objects بتتغيّر.",
            "what-is.html", "يعني إيه OOP؟"),
    "patterns": ("22 pattern، والمثال بـ 7 لغات",
                 "كل pattern بيبدأ بموقف هتحتاجه فيه، وبعده الحل في رسمة تمشي فيها خطوة خطوة، و class diagram، ومثال شغال بـ PHP و Python و JavaScript و TypeScript و Java و C# و C++.",
                 "what-is.html", "يعني إيه Design Pattern؟"),
    "sql": ("33 درس من أول SELECT لحد EXPLAIN",
            "هتشوف الجدول قبل الأمر وبعده، وتكتب الأمر بنفسك في المتصفح على نفس الـ data. مش محتاج تسطّب حاجة عشان تجرّب.",
            "select.html", "SELECT & FROM"),
    "refactoring": ("14 درس عن ريحة الكود الوحش وعلاجها",
                    "الكود قبل وبعد جنب بعض بـ PHP و Python، والـ output تحتهم واحد، فتعرف إن التنضيف ماغيّرش شغل البرنامج.",
                    "what-is.html", "يعني إيه Refactoring؟"),
}
REPO = "https://github.com/AbdelrahmanGafour/Egyptian-Guru"


def render(courses, all_lessons):
    sections = []
    for c in courses:
        tag, text, first, first_title = COPY[c.ID]
        name = c.TITLE_SIDE if c.ID != "sql" else "SQL"
        sections.append(
            f'<section class="feature c-{c.ID}" id="{c.ID}"><div class="fig">{SCENES[c.ID]("")}</div><div class="txt">'
            f'<h2><a href="{c.ID}/index.html" dir="ltr">{name}</a></h2><p class="lead">{tag}</p><p>{text}</p>'
            f'<div class="meter" data-course="{c.ID}" data-total="{len(c.LESSONS)}" hidden><i></i><span></span></div>'
            f'<p class="actions"><a class="cta" href="{c.ID}/index.html">افتح كورس <bdi>{name}</bdi></a></p>'
            f'<p class="first">أول درس: <a href="{c.ID}/{first}">{e(first_title)}</a></p></div></section>')
    first = COPY[courses[0].ID]
    return f"""<header class="hello">
<h1 dir="ltr">Hello, world!</h1>
<p class="lead"><strong>Egyptian Guru</strong> فيه {len(courses)} كورسات برمجة بالمصري: OOP و Design Patterns و SQL و Refactoring. المصطلحات سايبينها بالإنجليزي زي ما هتقابلها في الشغل.</p>
<p>هتلاقي {len(all_lessons)} درس. الدرس بيبدأ بمشكلة، وبعدها الحل مرسوم، وبعده كود شغّلناه وحطينا الـ output بتاعه تحته، وفي الآخر كام سؤال تختبر بيهم نفسك.</p>
</header>
<div class="duo">
<section class="progress"><h2>كمّل من حيث وقفت</h2>
<p>المتصفح بيحفظ الدروس اللي خلصتها، من غير حساب ولا إيميل.</p>
<p class="resume" hidden><a class="cta" href="#"></a></p><p class="overall" hidden></p>
<p class="newcomer">أول مرة هنا؟ ابدأ بدرس <a href="{courses[0].ID}/{first[2]}">{first[3]}</a></p></section>
<section class="github"><h2>لقيت غلطة؟</h2>
<p>الكود والمحتوى مفتوحين. افتح issue على <a href="{REPO}" rel="noopener">GitHub</a>، أو صلّحها وابعت pull request.</p></section>
</div>
{"".join(sections)}
<footer class="home-foot"><p>© 2026 Egyptian Guru. المحتوى تحت <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" rel="noopener">CC BY-NC-SA 4.0</a> والكود تحت MIT.</p>
<p><a href="{REPO}" rel="noopener">GitHub</a> · <a href="{REPO}/blob/main/CONTRIBUTING.md" rel="noopener">ساهم معانا</a> · <a href="patterns/glossary.html">قاموس المصطلحات</a></p></footer>"""
