# eddykang06.github.io

Personal website: https://eddykang06.github.io

## Editing

Everything you edit is in `content/`:

- `content/home.md`: the homepage (bio, links, research, news, projects). Keep the `#` headings. Papers go as `##` entries under `# Research` (after the interests paragraph); personal/smaller work goes under `# Projects`. Each entry is a `##` heading followed by `- Authors:`, `- Venue:`, `- Links:`, `- Description:` lines (optional `- Image: images/name.jpg`; optional `- Abstract:` adds an expandable "abstract" link; optional `- TLDR:` adds a short TL;DR panel at the top of that dropdown). End an author name with `*` (e.g. `Eddy Kang*`) to mark equal contribution; a "* Equal contribution" note then appears under the Research paragraph.
- `# Teaching` (end of `content/home.md`): one `- ` line per course, newest first, shown as a plain bulleted list (the term before ` - ` is bolded; markdown links work), e.g. `- Spring 2026 - [LS50b](https://ls50.hsites.harvard.edu/): Integrated Science`. The section is hidden while empty.
- `content/resume.md`: the resume page (`resume.html`, linked from the homepage). `# Heading` starts a section; `## Title | Dates` starts an entry (dates shown on the right, optional); the first plain line under an entry is shown in italics (role or degree) and `- ` lines become bullets. Text under a section before any `##` entry (e.g. Skills) is shown as written, and anything above the first `#` heading appears at the top of the page (e.g. a PDF link to a file in `images/`). The comment at the top of the file repeats this.
- `content/blog/*.md`: blog posts with `$...$` / `$$...$$` math. Start from `content/blog/_example.md`. Files starting with `_` are drafts and are not published.

Push to `main` and GitHub Actions runs `build.py` and deploys the site in about a minute.
To preview locally: `pip install markdown`, run `python build.py`, open `_site/index.html`.

## Analytics

Visits are counted by [GoatCounter](https://www.goatcounter.com) (free, no cookies). The site code is `GOATCOUNTER` at the top of `build.py`; the dashboard is at https://eddykang06.goatcounter.com.
To keep your own visits out of the counts, open https://eddykang06.github.io/#toggle-goatcounter once in each browser you use (open it again to undo). Local previews are never counted.

## Credit

This website is built on **[Jon Barron](https://jonbarron.info/)'s** academic website template.
The page layout, `stylesheet.css`, and thumbnail hover script come from his source code at
[github.com/jonbarron/jonbarron.github.io](https://github.com/jonbarron/jonbarron.github.io).
