"""Build the GitHub Pages site from the repository README.

Reads README.md from the repository root and writes a single styled
``build/index.html`` file with the README rendered to HTML. The renderer is
a minimal Markdown subset implemented with the Python standard library only:
headings, emphasis, lists, code blocks, tables, and paragraphs.
"""

from __future__ import annotations

import html
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
BUILD_DIR = ROOT / "build"
OUTPUT = BUILD_DIR / "README.html"

CSS = """
:root { color-scheme: dark; }
* { box-sizing: border-box; }
body {
  margin: 0 auto;
  max-width: 52rem;
  padding: 2.5rem 1.5rem 4rem;
  background: #101418;
  color: #d7dde4;
  font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  line-height: 1.65;
}
header { border-bottom: 1px solid #2a323b; margin-bottom: 2rem; padding-bottom: 1rem; }
h1 { color: #7ee787; font-size: 2rem; margin: 0; }
h2 { color: #d7dde4; border-bottom: 1px solid #2a323b; padding-bottom: 0.3rem; margin-top: 2.2rem; }
h3 { color: #d7dde4; margin-top: 1.6rem; }
a { color: #58a6ff; text-decoration: none; }
a:hover { text-decoration: underline; }
code {
  background: #1c232b; border: 1px solid #2a323b; border-radius: 4px;
  padding: 0.1em 0.35em; font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  font-size: 0.9em;
}
pre {
  background: #1c232b; border: 1px solid #2a323b; border-radius: 6px;
  padding: 0.9rem 1rem; overflow-x: auto;
}
pre code { background: none; border: 0; padding: 0; }
ul { padding-left: 1.4rem; }
table { border-collapse: collapse; margin: 1rem 0; }
th, td { border: 1px solid #2a323b; padding: 0.4rem 0.8rem; text-align: left; }
th { background: #1c232b; }
blockquote { border-left: 3px solid #2a323b; margin: 1rem 0; padding: 0.2rem 1rem; color: #9aa4af; }
hr { border: 0; border-top: 1px solid #2a323b; }
footer { margin-top: 3rem; color: #6e7883; font-size: 0.85rem; }
"""

HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
FENCE = re.compile(r"^```(\w*)\s*$")
HR = re.compile(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$")


def inline(text: str) -> str:
    """Render inline Markdown (code spans, links, bold, italic) to HTML."""
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            out.append(f"<code>{html.escape(part[1:-1])}</code>")
            continue
        chunk = html.escape(part)
        chunk = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', chunk)
        chunk = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", chunk)
        chunk = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", chunk)
        out.append(chunk)
    return "".join(out)


def render(markdown_text: str) -> str:
    """Convert a Markdown subset into an HTML body fragment."""
    lines = markdown_text.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        fence = FENCE.match(line)
        if fence:
            i += 1
            code: list[str] = []
            while i < len(lines) and not FENCE.match(lines[i]):
                code.append(lines[i])
                i += 1
            i += 1
            out.append(f"<pre><code>{html.escape(chr(10).join(code))}</code></pre>")
            continue
        heading = HEADING.match(line)
        if heading:
            level = len(heading.group(1))
            out.append(f"<h{level}>{inline(heading.group(2))}</h{level}>")
            i += 1
            continue
        if HR.match(line):
            out.append("<hr>")
            i += 1
            continue
        if line.lstrip().startswith("|"):
            table: list[str] = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                table.append(lines[i].strip())
                i += 1
            rows = [row for row in table if not re.match(r"^\|[\s:|-]+\|$", row)]
            cells = [[c.strip() for c in row.strip("|").split("|")] for row in rows]
            head = "".join(f"<th>{inline(c)}</th>" for c in cells[0])
            body = "".join(
                "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>"
                for row in cells[1:]
            )
            out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
            continue
        if re.match(r"^\s*[-*]\s+", line):
            items: list[str] = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(f"<li>{inline(re.sub(r'^\s*[-*]\s+', '', lines[i]))}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        if line.strip():
            para: list[str] = []
            while i < len(lines) and lines[i].strip() and not HEADING.match(lines[i]):
                para.append(lines[i].strip())
                i += 1
            out.append(f"<p>{inline(' '.join(para))}</p>")
            continue
        i += 1
    return "\n".join(out)


def game_page() -> str:
    """Build the game page from the pygbag 0.9.3 template.

    Rewrite the template defaults that do not fit this site: the light
    background, the xterm measuring div that forces horizontal scroll,
    and the runtime canvas sizing.  Then fill the cookiecutter
    placeholders the pygbag runtime reads.  The template references a
    browserfs.min.js the CDN no longer serves; the pygbag runtime only
    checks for it and logs a diagnostic, so the reference is left in
    place and does not affect the game.
    """
    resp = urllib.request.urlopen("https://pygame-web.github.io/cdn/0.9.3/default.tmpl")
    text = resp.read().decode("utf-8")
    text = text.replace("background-color:powderblue;", "background-color:#1e1e2e;")
    text = text.replace(
        'platform.document.body.style.background = "#7f7f7f"',
        'platform.document.body.style.background = "#1e1e2e"'
    )
    # pygbag resizes the canvas to fill the viewport on every resize event.
    # The flag leaves canvas layout to the page stylesheet below.
    text = text.replace("user_canvas_managed : 0,", "user_canvas_managed : 1,")
    # Hide the xterm measuring div that extends 50000px and causes horizontal scroll
    text = text.replace(
        '</head>',
        '<style>'
        '.xterm-rows > div:nth-child(1) { display: none !important; }'
        '#infobox { color: #d7dde4; background: #1c232b; border: 1px solid #2a323b; }'
        'canvas.emscripten { width: auto; height: auto; margin: auto;'
        ' max-width: 100vw; max-height: 100vh; }'
        '</style>\n</head>'
    )
    # pygbag 0.9.3 only substitutes its own cookiecutter keys, so the page
    # keeps raw placeholders.  Fill the ones the runtime actually uses.
    text = text.replace("{{cookiecutter.cdn}}", "https://pygame-web.github.io/cdn/0.9.3/")
    text = text.replace("{{cookiecutter.PYBUILD}}", "3.12")
    text = text.replace("{{cookiecutter.archive}}", "web")
    text = text.replace("{{cookiecutter.title}}", "Super Snake")
    text = text.replace("{{cookiecutter.width}}", "1280")
    text = text.replace("{{cookiecutter.height}}", "720")
    text = text.replace("{{cookiecutter.directory}}", "web")
    text = text.replace("{{cookiecutter.authors}}", "pgw")
    text = text.replace("{{cookiecutter.version}}", "0.9.3")
    text = text.replace("{{cookiecutter.spdx}}", "MIT")
    text = text.replace("{{cookiecutter.xtermjs}}", "1")
    text = text.replace("{{cookiecutter.ume_block}}", "0")
    text = text.replace("{{cookiecutter.can_close}}", "0")
    text = text.replace("{{cookiecutter.autorun}}", "0")
    text = text.replace("{{cookiecutter.comment}}", "")
    return text


def main() -> None:
    """Read the README and write build/index.html."""
    body = render(README.read_text(encoding="utf-8"))
    title = "Super Snake"
    page = (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{title}</title>\n"
        f"<style>{CSS}</style>\n"
        "</head>\n"
        "<body>\n"
        "<header><h1>Super Snake</h1></header>\n"
        f"<main>\n{body}\n</main>\n"
        "<footer>Generated from README.md by the pages build workflow.</footer>\n"
        "</body>\n"
        "</html>\n"
    )
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(page, encoding="utf-8")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
