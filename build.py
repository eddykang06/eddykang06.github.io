"""Build the website from Markdown.

    content/home.md       -> index.html (bio, links, updates), research.html, projects.html
    content/resume.md     -> resume.html
    content/blog/*.md     -> blog/<name>.html (linked as blog/<name>) and the list on blog/index.html

Output goes to _site/. Run `python build.py` (needs `pip install markdown`).
"""

import datetime
import html
import re
import shutil
from pathlib import Path
from urllib.parse import urljoin

import markdown

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"
OUT = ROOT / "_site"
OWNER = "Eddy Kang"  # bolded in project author lists

# Free visitor analytics from GoatCounter (https://www.goatcounter.com).
# Set to the site code you registered there; "" turns analytics off.
GOATCOUNTER = "eddykang06"


def fail(msg):
    raise SystemExit(f"Build failed: {msg}")


def read(path):
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def inline(text):
    """Markdown for a single line or paragraph, without the surrounding <p>."""
    out = markdown.markdown(text.strip())
    return re.sub(r"^<p>(.*)</p>$", r"\1", out, flags=re.S)


def sections(text, marker):
    """Split text on headings that start with `marker` ('# ' or '## ')."""
    parts, name = {}, None
    for line in text.split("\n"):
        if line.startswith(marker):
            name = line[len(marker):].strip()
            parts[name] = []
        elif name is not None:
            parts[name].append(line)
    return {k: "\n".join(v).strip() for k, v in parts.items()}


def bullets(text):
    return [line[2:].strip() for line in text.split("\n") if line.startswith("- ")]


def labeled(items):
    fields = {}
    for item in items:
        label, _, value = item.partition(":")
        fields[label.strip().lower()] = value.strip()
    return fields


# ---------- analytics ----------

def analytics():
    """GoatCounter tag. Visit the site with #toggle-goatcounter to stop counting your own browser."""
    if not GOATCOUNTER:
        return ""
    return f"""    <script>
      if (location.hash === '#toggle-goatcounter') {{
        if (localStorage.getItem('skipgc') === 't') {{
          localStorage.removeItem('skipgc');
          alert('GoatCounter will now count visits from this browser.');
        }} else {{
          localStorage.setItem('skipgc', 't');
          alert('GoatCounter will now ignore visits from this browser.');
        }}
      }}
      if (localStorage.getItem('skipgc') === 't') window.goatcounter = {{no_onload: true}};
    </script>
    <script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
"""


def render(template, **values):
    page = read(TEMPLATES / template).replace("{{analytics}}", analytics())
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    return page


def link_row(links, indent="            "):
    """The " / "-separated row of links under the bio."""
    return "".join(f"{indent}{link}{' &nbsp;/&nbsp;' if i < len(links) - 1 else ''}\n" for i, link in enumerate(links))


# Links leave off ".html": GitHub Pages serves research.html at /research.
NAV = [("research", "research"), ("projects", "projects"), ("resume", "resume"), ("blog", "blog/")]


def topbar(current="", root=""):
    """The bar at the top of every page: the name (links home) on the left, the page tabs on the right.
    `root` is the path back to the site root ("../" from the blog)."""
    tabs = "".join(
        f'          <a href="{root}{href}"' + (' aria-current="page"' if name == current else "") + f">{name}</a>\n"
        for name, href in NAV
    )
    return (f'      <header class="topbar">\n        <a class="topbar-name" href="{root or "./"}">Eddy Kang</a>\n'
            f'        <nav class="topbar-nav">\n{tabs}        </nav>\n      </header>\n')


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)  # comments are notes, never shown


# ---------- homepage ----------

def author(name):
    """One author on a card: OWNER is bolded; a trailing `*` (equal contribution) stays a literal asterisk."""
    star = "&#42;" if name.endswith("*") else ""  # an entity, so markdown doesn't read it as emphasis
    name = name.rstrip("*").strip()
    return (f"<strong>{name}</strong>" if name == OWNER else name) + star


def hover(src):
    """The thumbnail's hover layer (`Hover:`): a muted looping video (played on hover by the page script) or an image."""
    src = html.escape(src)
    if src.endswith((".mp4", ".webm")):
        inner = f'<video src="{src}" muted loop playsinline preload="metadata"></video>'
    else:
        inner = f'<img src="{src}" alt="" width="160" height="160">'
    return f'            <div class="two">{inner}</div>\n'


def cards(text):
    """Render each `## Title` entry (with Authors/Venue/Links/... bullets) as a paper card."""
    out = ""
    for title, body in sections(text, "## ").items():
        f = labeled(bullets(body))
        names = [x.strip() for x in f.get("authors", "").split(",") if x.strip()]
        authors = ", ".join(author(a) for a in names)
        venue, _, year = f.get("venue", "").rpartition(", ")
        venue_html = f"<em>{inline(venue)}</em>, {year}" if venue else inline(year)
        image = f.get("image") or "images/placeholder.svg"
        out += (
            '      <article class="paper">\n'
            '        <div class="paper-media">\n'
            '          <div class="one">\n'
            f'            <img src="{html.escape(image)}" alt="{html.escape(title)}" width="160" height="160">\n'
            + (hover(f["hover"]) if f.get("hover") else "")
            + "          </div>\n"
            "        </div>\n"
            '        <div class="paper-info">\n'
            f'          <span class="papertitle">{inline(title)}</span>\n'
            f'          <div class="paper-authors">{inline(authors)}</div>\n'
            f'          <div class="paper-venue">{venue_html}</div>\n'
        )
        found = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", f.get("links", ""))
        anchors = [f'<a href="{html.escape(u)}">{html.escape(n)}</a>' for n, u in found]
        if f.get("abstract"):  # the "abstract" link expands the box below (as on Sarah Liaw's site)
            anchors.insert(0, '<a href="javascript:void(0)" onclick="this.parentElement.nextElementSibling.classList.toggle(\'open\')">abstract</a>')
        if anchors:
            out += f'          <div class="paper-links">{" / ".join(anchors)}</div>\n'
        if f.get("abstract"):
            # optional `- TLDR:` sits as a small panel at the top of the dropdown, above the abstract
            tldr = (f'<div class="tldr"><span class="tldr-label">TL;DR</span> {inline(f["tldr"])}</div>'
                    if f.get("tldr") else "")
            # box (animates its height) > clip (hides content while collapsed) > panel (the visible dropdown)
            out += (f'          <div class="abstract-box"><div class="abstract-clip"><div class="abstract-panel">'
                    f'{tldr}<div class="abstract-content">{inline(f["abstract"])}</div></div></div></div>\n')
        if f.get("description"):
            out += f'          <p class="paper-desc">{inline(f["description"])}</p>\n'
        out += "        </div>\n      </article>\n"
    return out


def build_home():
    text = strip_comments(read(CONTENT / "home.md"))
    home = sections(text, "# ")
    for name in ["Bio", "Links", "Research", "Projects"]:
        if name not in home:
            fail(f'content/home.md is missing the "# {name}" heading')
    # optional news list, headed "# Updates" or "# Recent News"; the page shows whichever is used
    news_title = next((n for n in ("Updates", "Recent News") if n in home), None)

    bio = ""
    for para in home["Bio"].split("\n\n"):
        lines = inline(para).split("\n")
        bio += "          <p>\n" + "".join(f"            {l.strip()}\n" for l in lines) + "          </p>\n"

    links = link_row([inline(item) for item in bullets(home["Links"])])

    news = ""
    for item in bullets(home[news_title]) if news_title else []:
        date, _, text = item.partition(":")
        news += (
            '          <div class="news-item">\n'
            f'            <span class="news-date">{html.escape(date.strip())}</span>\n'
            f'            <span class="news-text">{inline(text)}</span>\n'
            "          </div>\n"
        )

    if news:
        news = (f'      <section class="news">\n        <h2>{news_title}</h2>\n'
                f'        <div class="news-list">\n{news}        </div>\n      </section>\n\n')

    page = render(
        "home.html", nav=topbar(),
        bio=bio, links=links, news=news,
    )
    (OUT / "index.html").write_text(page, encoding="utf-8")

    build_research(home)
    build_projects(home)


def build_page(file, title, description, current, content):
    """research.html / projects.html: the top bar, then `content`."""
    page = render("page.html", nav=topbar(current), title=title, description=description, path=file.removesuffix(".html"),
                  content=content)
    (OUT / file).write_text(page, encoding="utf-8")


def build_research(home):
    blurb, _, rest = ("\n" + home["Research"]).partition("\n## ")
    # "* Equal contribution" note under the blurb, shown when any paper marks an author with `*`
    starred = any(line.startswith("- Authors:") and "*" in line for line in rest.split("\n"))
    note = '        <p class="equal-note">* Equal contribution</p>\n' if starred else ""
    content = (
        '      <section class="section-header">\n        <h2>Research</h2>\n'
        + (f"        <p>\n          {inline(blurb.strip())}\n        </p>\n" if blurb.strip() else "")
        + f"{note}      </section>\n\n"
        f'      <section class="papers">\n{cards("## " + rest) if rest else ""}      </section>\n\n'
    )

    # optional: plain `- ...` lines under `# Teaching`, shown as a simple list (links allowed)
    teaching = ""
    for item in bullets(home.get("Teaching", "")):
        term, sep, course = item.partition(" - ")  # the term before " - " is bolded
        if sep:
            item = f"**{term.strip()}** - {course.strip()}"
        teaching += f"          <li>{inline(item)}</li>\n"
    if teaching:
        content += ('      <section class="teaching">\n        <h2>Teaching</h2>\n'
                    f"        <ul>\n{teaching}        </ul>\n      </section>\n\n")
    build_page("research.html", "Research", "Research by Eddy Kang.", "research", content)


def build_projects(home):
    content = (
        '      <section class="section-header">\n        <h2>Projects</h2>\n      </section>\n\n'
        f'      <section class="papers">\n{cards(home["Projects"])}      </section>\n\n'
    )
    build_page("projects.html", "Projects", "Projects by Eddy Kang.", "projects", content)



# ---------- resume ----------

def build_resume():
    """content/resume.md -> resume.html: `# Section`, then `## Title | Dates` entries (see the note in that file)."""
    path = CONTENT / "resume.md"
    if not path.exists():
        return
    text = strip_comments(read(path))
    intro, _, rest = ("\n" + text).partition("\n# ")
    intro_html = (f'      <section class="section-header resume-intro">\n'
                  f'        {markdown.markdown(intro.strip())}\n      </section>\n\n') if intro.strip() else ""

    out = ""
    for name, body in sections("# " + rest, "# ").items() if rest else []:
        preamble, _, entries = ("\n" + body).partition("\n## ")
        out += f'      <section class="section-header resume-section">\n        <h2>{inline(name)}</h2>\n'
        if preamble.strip():
            out += f'        <div class="resume-text">{markdown.markdown(preamble.strip())}</div>\n'
        for title, entry in (sections("## " + entries, "## ").items() if entries else []):
            what, _, when = title.partition("|")
            out += ('        <div class="resume-entry">\n'
                    '          <div class="resume-head">'
                    f'<span class="resume-title">{inline(what)}</span>'
                    + (f'<span class="resume-when">{inline(when)}</span>' if when.strip() else "")
                    + "</div>\n")
            if entry.strip():
                # the first line (role or degree) is its own paragraph, shown in italics; what follows it
                # (e.g. a `**Coursework:** ...` line, or bullets) needs no blank line in between
                first, _, more = entry.strip().partition("\n")
                body_md = first + ("\n\n" + more.strip("\n") if more.strip() else "")
                body_md = re.sub(r"^([^-\n].*)\n(?=- )", r"\1\n\n", body_md, flags=re.M)
                out += f'          <div class="resume-body">{markdown.markdown(body_md)}</div>\n'
            out += "        </div>\n"
        out += "      </section>\n\n"

    page = render("resume.html", nav=topbar("resume"), intro=intro_html, sections=out)
    (OUT / "resume.html").write_text(page, encoding="utf-8")


# ---------- blog ----------

MATH = re.compile(r"\$\$.+?\$\$|(?<![\\$])\$(?!\s)[^$\n]+?(?<!\s)\$", re.S)


def render_post(text):
    """Markdown to HTML, leaving $...$ and $$...$$ untouched for KaTeX."""
    saved = []

    def stash(m):
        saved.append(m.group(0))
        return f"MATHPLACEHOLDER{len(saved) - 1}X"

    body = markdown.markdown(MATH.sub(stash, text), extensions=["fenced_code", "tables"])
    return re.sub(r"MATHPLACEHOLDER(\d+)X", lambda m: html.escape(saved[int(m.group(1))], quote=False), body)


def parse_post(path):
    text = read(path)
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        fail(f"{path.name} needs a header with title and date (see content/blog/_example.md)")
    meta = dict(line.split(":", 1) for line in m.group(1).split("\n") if ":" in line)
    meta = {k.strip().lower(): v.strip() for k, v in meta.items()}
    if "title" not in meta or "date" not in meta:
        fail(f"{path.name} needs both 'title:' and 'date:' in its header")
    try:
        date = datetime.date.fromisoformat(meta["date"])
    except ValueError:
        fail(f"{path.name}: date must look like 2026-11-21")
    # optional `image:` — a file saved next to the post (content/blog/latents.png) or under images/
    image = meta.get("image", "")
    if image and not ((CONTENT / "blog" / image).is_file() or (ROOT / image).is_file()):
        fail(f"{path.name}: image '{image}' not found in content/blog/ or the site folder")
    return {"slug": path.stem, "title": meta["title"], "date": date, "image": image, "body": m.group(2)}


def post_image(p):
    """The post's image as a path from blog/, or the placeholder when it has none."""
    image = p["image"] or "images/placeholder.svg"
    return image if (CONTENT / "blog" / image).is_file() else "../" + image


def post_card(p):
    """One entry in the blog list: the image on the left (as on the research page), title and date on the right."""
    title, href = html.escape(p["title"]), p["slug"]
    return (
        '      <article class="paper">\n'
        '        <div class="paper-media">\n'
        f'          <a class="one" href="{href}"><img src="{html.escape(post_image(p))}" alt="" width="160" height="160"></a>\n'
        "        </div>\n"
        '        <div class="paper-info">\n'
        f'          <a class="papertitle" href="{href}">{title}</a>\n'
        f'          <div class="paper-venue">{p["date"]:%b %Y}</div>\n'
        "        </div>\n"
        "      </article>\n"
    )


def build_blog():
    out = OUT / "blog"
    out.mkdir()
    posts = sorted(
        (parse_post(p) for p in (CONTENT / "blog").glob("*.md") if not p.name.startswith("_")),
        key=lambda p: p["date"],
        reverse=True,
    )

    for p in posts:
        d = p["date"]
        page = render(
            "post.html", nav=topbar("blog", "../"),
            title=html.escape(p["title"]),
            slug=p["slug"],
            og_image=(f'    <meta property="og:image" content="{html.escape(urljoin("https://eddykang.com/blog/", post_image(p)))}">\n'
                      if p["image"] else ""),
            date=f"{d:%B} {d.day}, {d.year}",
            body=render_post(p["body"]),
        )
        (out / f"{p['slug']}.html").write_text(page, encoding="utf-8")

    listing = ('      <section class="papers">\n' + "".join(post_card(p) for p in posts) + "      </section>\n") if posts else ""
    empty = "" if posts else "        <p>Coming soon!</p>\n"
    (out / "index.html").write_text(
        render("blog.html", nav=topbar("blog", "../"), empty=empty, posts=listing), encoding="utf-8")

    # images and other files saved next to posts
    for f in (CONTENT / "blog").iterdir():
        if f.is_file() and f.suffix != ".md":
            shutil.copy(f, out / f.name)


if __name__ == "__main__":
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copy(ROOT / "stylesheet.css", OUT)
    shutil.copytree(ROOT / "images", OUT / "images")
    build_home()
    build_resume()
    build_blog()
    print(f"Built site in {OUT}")
