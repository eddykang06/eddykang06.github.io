"""Build the website from Markdown.

    content/home.md       -> index.html (bio, links, updates), research.html, projects.html
    content/resume.md     -> resume.html
    content/blog/<name>/main.tex -> blog/<name>/index.html (via Pandoc) and the list on blog/index.html

Output goes to _site/. Run `python build.py` (needs `pip install markdown` and Pandoc);
`python build.py --drafts` also builds the blog drafts (folders starting with _) to preview them.
"""

import datetime
import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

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


def blog_folders():
    """Posts to build: folders with a main.tex. Drafts (leading _) only with `python build.py --drafts`."""
    drafts = "--drafts" in sys.argv
    return [f for f in (CONTENT / "blog").iterdir()
            if f.is_dir() and (drafts or not f.name.startswith("_")) and (f / "main.tex").is_file()]


def topbar(current="", root=""):
    """The bar at the top of every page: the name (links home) on the left, the page tabs on the right.
    `root` is the path back to the site root ("../" from the blog)."""
    tabs = "".join(
        f'          <a href="{root}{href}"' + (' aria-current="page"' if name == current else "") + f">{name}</a>\n"
        for name, href in NAV if name != "blog" or blog_folders()  # no tab (or page) until a post is live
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


def cards(text, marker="## "):
    """Render each entry (a `marker` heading with Authors/Venue/Links/... bullets) as a paper card.
    Projects use "### " entries, since they sit under `## Group` headings."""
    out = ""
    for title, body in sections(text, marker).items():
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
    """One heading and card list per `## Group` under `# Projects`, in the order they're written."""
    content = "".join(
        f'      <section class="section-header">\n        <h2>{inline(group)}</h2>\n      </section>\n\n'
        f'      <section class="papers">\n{cards(body, "### ")}      </section>\n\n'
        for group, body in sections(home["Projects"], "## ").items()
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
# Each post is a folder under content/blog/ holding main.tex (written in Overleaf) and its
# figures. Pandoc turns main.tex into HTML; the rest of this section numbers equations,
# figures and tables the way LaTeX does, then fills in templates/post.html.
# Folders whose name starts with "_" are drafts and aren't published.

PANDOC_TEMPLATE = "$title$\n<!--DATE-->\n$date$\n<!--BODY-->\n$body$\n"
ASSETS = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".mp4", ".webm"}  # copied next to the page


def pandoc():
    """The pandoc executable: on the PATH, or where the Windows installer puts it."""
    found = shutil.which("pandoc") or shutil.which(str(Path.home() / "AppData/Local/Pandoc/pandoc.exe"))
    if not found:
        fail("Pandoc isn't installed (see https://pandoc.org/installing.html)")
    return found


def tex_without_comments(text):
    return re.sub(r"(?<!\\)%.*", "", text)


def split_rows(body):
    """Split an align/gather body into rows at top-level \\\\ (not inside a nested environment)."""
    rows, depth, start = [], 0, 0
    for m in re.finditer(r"\\begin\{|\\end\{|\\\\", body):
        if m.group() == "\\begin{":
            depth += 1
        elif m.group() == "\\end{":
            depth -= 1
        elif depth == 0:
            rows.append(body[start:m.start()])
            start = m.end()
    rows.append(body[start:])
    return rows


def number_equations(page, labels):
    """KaTeX can't follow \\label/\\eqref, so number display equations here, as LaTeX would:
    each row of equation/align/gather gets \\tag{n} unless it has \\nonumber or \\notag."""
    count = 0
    numbered = ("equation", "align", "gather", "multline", "flalign", "alignat")

    def env(m):
        nonlocal count
        name, body = m.group(1), m.group(2)
        rows = split_rows(body) if name != "equation" and name != "multline" else [body]
        anchor = ""
        for i, row in enumerate(rows):
            label = re.search(r"\\label\{([^}]*)\}", row)
            row = re.sub(r"\\label\{[^}]*\}", "", row)
            if re.search(r"\\(nonumber|notag)\b", row):
                row = re.sub(r"\\(nonumber|notag)\b", "", row)
            elif row.strip():
                count += 1
                row += f" \\tag{{{count}}}"
                if label:
                    labels[label.group(1)] = f"({count})"
                    anchor = anchor or label.group(1)
            rows[i] = row
        joined = "\\\\".join(rows) if name not in ("equation", "multline") else rows[0]
        return f"\\begin{{{name}*}}{joined}\\end{{{name}*}}", anchor

    def block(m):
        inner = m.group(1)
        found = re.match(r"\s*\\begin\{(" + "|".join(numbered) + r")\}(.*)\\end\{\1\}\s*$", inner, re.S)
        if not found:
            return m.group(0)
        tex, anchor = env(found)
        ident = f' id="{html.escape(anchor)}"' if anchor else ""
        return f'<span class="math display"{ident}>\\[{tex}\\]</span>'

    return re.sub(r'<span class="math display">\\\[(.*?)\\\]</span>', block, page, flags=re.S)


def number_figures(page, labels):
    """Label captions "Figure 1." / "Table 1." as LaTeX does, and remember \\label ids for \\ref."""
    for kind, tag in (("Figure", "figcaption"), ("Table", "caption")):
        count = 0

        def caption(m):
            nonlocal count
            count += 1
            # the label sits on the enclosing figure/table/div; find the nearest id before the caption
            before = page[:m.start()]
            opener = "<figure" if kind == "Figure" else "<table"
            start = before.rfind(opener)
            ident = re.search(r'id="([^"]+)"', before[before.rfind("<div", 0, start) if kind == "Table" else start:])
            if ident:
                labels[ident.group(1)] = str(count)
            return f"<{tag}><strong>{kind} {count}.</strong> "

        page = re.sub(f"<{tag}>", caption, page)
    return page


def number_sections(page, labels):
    """Remember each numbered heading's number (1, 1.1, 1.1.1) so \\ref can print it.
    The numbers themselves are drawn by stylesheet.css."""
    counts = [0, 0, 0]
    for m in re.finditer(r'<h([234])( class="[^"]*")? id="([^"]+)"', page):
        if m.group(2) and "unnumbered" in m.group(2):
            continue
        level = int(m.group(1)) - 2
        counts[level] += 1
        counts[level + 1:] = [0] * (2 - level)
        labels[m.group(3)] = ".".join(str(c) for c in counts[:level + 1])


def resolve_refs(page, labels):
    """Replace Pandoc's "[label]" placeholders for \\ref and \\eqref with the numbers."""
    def ref(m):
        target = m.group(2)
        text = labels.get(target, "??")
        if m.group(1) == "eqref" and not text.startswith("("):
            text = f"({text})"
        return f'<a href="#{html.escape(target)}">{text}</a>'
    return re.sub(r'<a href="#[^"]*" data-reference-type="(\w+)" data-reference="([^"]+)">[^<]*</a>', ref, page)


def bib_authors(bib_text):
    """Surnames for \\citet, by key, from refs.bib: "Ho", "Ho and Jain" or "Ho et al." (as natbib prints them)."""
    names = {}
    for entry in re.split(r"\n(?=@)", bib_text):
        key = re.match(r"\s*@\w+\s*\{\s*([^,\s]+)\s*,", entry)
        author = re.search(r"\bauthor\s*=\s*\{(.*?)\}\s*,?\s*\n", entry, re.S)
        if not key or not author:
            continue
        people = [a.strip() for a in re.split(r"\s+and\s+", " ".join(author.group(1).split()))]
        last = [(a.split(",")[0] if "," in a else a.split()[-1]).strip("{} ") for a in people]
        names[key.group(1)] = (last[0] if len(last) == 1 else f"{last[0]} and {last[1]}" if len(last) == 2
                               else f"{last[0]} et al.")
    return names


def expand_citet(source, names):
    """With numbered references Pandoc prints \\citet{key} as a bare [1], where natbib prints
    "Ho et al. [1]". Rewrite each \\citet as the authors' surnames plus \\citep, so the web page matches."""
    def one(m):
        opts, keys = m.group(1) or "", [k.strip() for k in m.group(2).split(",")]
        return ", ".join(f"{names.get(k, k)}~\\citep{opts}{{{k}}}" for k in keys)
    return re.sub(r"\\citet(\[[^\]]*\])?\{([^}]*)\}", one, source)


def parse_post(folder, template_file):
    path = folder / "main.tex"
    tex = tex_without_comments(read(path))
    if not re.search(r"\\title\{", tex) or not re.search(r"\\date\{", tex):
        fail(f"{folder.name}/main.tex needs \\title{{...}} and \\date{{YYYY-MM-DD}} (see content/blog/_example)")
    # Pandoc can't find \input{macros} by itself, so paste macros.tex in where the post loads it.
    source = re.sub(r"\\input\{macros(\.tex)?\}", lambda m: read(CONTENT / "blog" / "macros.tex"), read(path))
    source = expand_citet(source, bib_authors(read(CONTENT / "blog" / "refs.bib")))
    # LaTeX numbers \nocite{a, b} entries in the order listed, where the \nocite is; Pandoc would
    # number them in refs.bib order. Cite them there instead, inside markers that are removed below.
    source = re.sub(r"\\nocite\{([^}*]*)\}", lambda m: "NOCITESTART " + " ".join(
        f"\\citep{{{k.strip()}}}" for k in m.group(1).split(",") if k.strip()) + " NOCITEEND", source)
    result = subprocess.run(
        [pandoc(), "--from=latex", f"--resource-path=.{os.pathsep}..", "--to=html5", "--math-method=mathjax", "--citeproc",
         "--shift-heading-level-by=1", "--wrap=none", f"--template={template_file}",
         "--metadata=reference-section-title:References", "--metadata=link-citations:true",
         f"--csl={CONTENT / 'blog' / 'eddyblog.csl'}"],  # numbered [1] citations, as in the PDF
        input=source, cwd=folder, capture_output=True, text=True, encoding="utf-8",
    )
    if result.returncode != 0:
        fail(f"Pandoc couldn't read {folder.name}/main.tex:\n{result.stderr}")
    title, _, rest = result.stdout.partition("<!--DATE-->")
    date_text, _, body = rest.partition("<!--BODY-->")
    body = re.sub(r"(<p>)?NOCITESTART.*?NOCITEEND(</p>)?", "", body, flags=re.S)
    try:
        date = datetime.date.fromisoformat(date_text.strip())
    except ValueError:
        fail(f"{folder.name}/main.tex: \\date must look like 2026-11-21, not '{date_text.strip()}'")
    image = re.search(r"\\blogimage\{([^}]*)\}", tex)
    image = image.group(1).strip() if image else ""
    if image and not (folder / image).is_file():
        fail(f"{folder.name}/main.tex: \\blogimage file '{image}' isn't in the post's folder")

    # Pandoc writes \DeclareMathOperator macros as \mathop{\mathrm{argmin}}, which KaTeX
    # sets with the subscript beside it; \operatorname* puts it underneath, as LaTeX does.
    body = re.sub(r"\\mathop\{\\mathrm\{([^{}]*)\}\}(?=\s*_)", r"\\operatorname*{\1}", body)
    labels = {}
    body = number_equations(body, labels)
    body = number_figures(body, labels)
    number_sections(body, labels)
    body = resolve_refs(body, labels)
    return {"slug": folder.name.lstrip("_"), "folder": folder, "title": title.strip(), "date": date,
            "image": image, "body": body.strip()}


def post_card(p):
    """One entry in the blog list: the image on the left (as on the research page), title and date on the right."""
    href = f'{p["slug"]}/'
    image = f'{p["slug"]}/{p["image"]}' if p["image"] else "../images/placeholder.svg"
    return (
        '      <article class="paper">\n'
        '        <div class="paper-media">\n'
        f'          <a class="one" href="{href}"><img src="{html.escape(image)}" alt="" width="160" height="160"></a>\n'
        "        </div>\n"
        '        <div class="paper-info">\n'
        f'          <a class="papertitle" href="{href}">{p["title"]}</a>\n'
        f'          <div class="paper-venue">{p["date"]:%b %Y}</div>\n'
        "        </div>\n"
        "      </article>\n"
    )


def build_blog():
    folders = blog_folders()
    if not folders:
        return
    out = OUT / "blog"
    out.mkdir()
    template_file = OUT / "pandoc-template.html"
    template_file.write_text(PANDOC_TEMPLATE, encoding="utf-8")
    posts = sorted((parse_post(f, template_file) for f in folders), key=lambda p: p["date"], reverse=True)
    template_file.unlink()

    for p in posts:
        d, page_dir = p["date"], out / p["slug"]
        page_dir.mkdir()
        og_image = (f'    <meta property="og:image" content="https://eddykang.com/blog/{p["slug"]}/{html.escape(p["image"])}">\n'
                    if p["image"] else "")
        page = render(
            "post.html", nav=topbar("blog", "../../"),
            title=p["title"], plain_title=html.escape(re.sub(r"<[^>]+>", "", p["title"])),
            slug=p["slug"], og_image=og_image,
            date=f"{d:%B} {d.day}, {d.year}",
            body=p["body"],
        )
        (page_dir / "index.html").write_text(page, encoding="utf-8")
        for f in p["folder"].rglob("*"):  # figures and other files saved with the post
            if f.is_file() and f.suffix.lower() in ASSETS:
                target = page_dir / f.relative_to(p["folder"])
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(f, target)

    listing = ('      <section class="papers">\n' + "".join(post_card(p) for p in posts) + "      </section>\n") if posts else ""
    empty = "" if posts else "        <p>Coming soon!</p>\n"
    (out / "index.html").write_text(
        render("blog.html", nav=topbar("blog", "../"), empty=empty, posts=listing), encoding="utf-8")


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
