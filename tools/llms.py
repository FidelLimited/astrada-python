"""Writes the files for developers' AI agents next to the pdoc reference site.

    python tools/llms.py SITE_DIR [README.md]

SITE_DIR is the pdoc output (the public repository's docs.yml builds it, then runs this, so this file
is part of the public export). It writes:
    SITE_DIR/llms.txt          the llmstxt.org index: what the SDK is, then links to markdown pages
    SITE_DIR/md/guide/*.md     an Overview page (the README's introduction) and one page per README
                               section; a link to a README heading points at the page holding it,
                               a relative link at the file in the public repository on GitHub, and
                               a relative image at the raw file there
    SITE_DIR/md/reference/*.md one page per documented module and per public class, from pdoc's own
                               model of the package (the docstrings and signatures the HTML shows),
                               inherited members of the SDK's own base classes included
    SITE_DIR/llms-full.txt     every linked page in one file
It exits 1 when a link in llms.txt or a guide page points at a page that was not written or a file
the public repository does not have, when a guide has a link this script does not check (one with a
title, or a reference definition), when the guides, modules or classes come out empty (a changed
pdoc or README layout), or when scripts/public-export.sh has no ALLOWLIST it can read.
    LLMS_BASE_URL   where the site is served (default https://fidellimited.github.io/astrada-python/)
"""

import os
import re
import shutil
import sys
from pathlib import Path

# The package from this checkout, as the pdoc command sees it (run from the repository root).
sys.path.insert(0, os.getcwd())

import pdoc.doc  # noqa: E402

MODULES = ["astrada", "astrada.banking", "astrada.sandbox", "astrada.testing", "astrada.pagination",
           "astrada.webhooks", "astrada.environments"]
"""The modules the reference site documents: the same list as the pdoc command in docs.yml and
python.yml (scripts/test/test_llms.py checks that they agree)."""
SKIP = {"support", "license", "versions"}


def slug(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def gh_anchor(title: str) -> str:
    """The anchor GitHub gives a README heading (before the -1, -2 a repeated heading gets), from its
    rendered text: a link or image shows only its text."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", title)
    return re.sub(r"[^\w -]", "", text.lower()).replace(" ", "-")


def readme_parts(path: Path):
    """The introduction (text before the first "## "), the sections, split outside code fences, and
    every heading's GitHub anchor with the index of the section that holds it (-1 for the introduction).
    Like GitHub (github-slugger), a repeated heading gets -1, -2 ..., skipping any anchor already
    taken, so "Example", "Example", "Example 1" give example, example-1 and example-1-1."""
    intro, sections, anchors, current, fence = [], [], {}, None, None
    for line in path.read_text(encoding="utf-8").split("\n"):
        # A fence is three or more ` or ~ (an info string may follow), closed by a line of only the
        # same character, at least as long (CommonMark; CODE below uses the same rule).
        opens = None if fence else re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        closes = re.match(r"^ {0,3}(`{3,}|~{3,})[ \t]*$", line) if fence else None
        in_code = bool(fence or opens)
        if opens:
            fence = opens.group(1)
        elif closes and closes.group(1)[0] == fence[0] and len(closes.group(1)) >= len(fence):
            fence = None
        heading = None if in_code else re.match(r"^(#{1,6}) (.+)$", line)
        if heading and heading.group(1) == "##":
            current = {"title": heading.group(2).strip(), "lines": []}
            sections.append(current)
        if heading:
            anchor = result = gh_anchor(heading.group(2).strip())
            n = 1
            while result in anchors:
                result, n = f"{anchor}-{n}", n + 1
            anchors[result] = len(sections) - 1
            if heading.group(1) == "##":
                continue
        if current is not None:
            current["lines"].append(line)
        elif not line.startswith("# "):
            intro.append(line)
    return "\n".join(intro).strip(), sections, anchors


CODE = re.compile(r"^ {0,3}(`{3,}|~{3,})[^\n]*\n[\s\S]*?(?:^ {0,3}\1(?:(?<=`)`*|(?<=~)~*)[ \t]*$|(?![\s\S]))"
                  r"|(?<!`)(`+)(?!`)(?:[^\n]|\n(?!\n))*?(?<!`)\2(?!`)", re.M)
"""Fenced blocks (three or more ` or ~, to a closing fence of the same character at least as long, or
to the end) and inline code spans (a run of backticks to a run of the same length, within a
paragraph): links are never read inside them (`handlers[kind](event)`). Indented code blocks are not
recognised; the README does not use them."""


UNCHECKED_LINK = re.compile(r"\]\([^)\s]+[ \t]+[\"'(]|^ {0,3}\[(?!\^)[^\]\n]+\]:[ \t]*\S", re.M)
"""A link with a title or a reference definition: fix_links reads only [text](target). A footnote
([^1]: note) is not a link and passes."""


def split_code(text: str) -> list:
    """Text and code in turn: even indexes are text, odd ones code."""
    parts, last = [], 0
    for m in CODE.finditer(text):
        parts += [text[last:m.start()], m.group(0)]
        last = m.end()
    return parts + [text[last:]]


def outside_code(text: str, change) -> str:
    """change() applied to the parts of text that are not code."""
    return "".join(part if i % 2 else change(part) for i, part in enumerate(split_code(text)))


def read_allowlist(source: str) -> list:
    """The entries of a bash ALLOWLIST=( ... ) array: they may be quoted, end in / or be followed by
    a # comment, and the array may be on one line. Empty when there is no array this can read.
    Entries are literal paths (a glob matches nothing), and a quoted entry may not contain " #"."""
    start = re.search(r"^[ \t]*(?:declare[ \t]+-a[ \t]+)?ALLOWLIST=\(", source, re.M)
    if not start:
        return []
    body = ""
    for line in source[start.end():].split("\n"):
        code = re.sub(r"(^|\s)#.*$", "", line)
        close = code.find(")")
        if close >= 0:
            entries = f"{body} {code[:close]}".split()
            entries = [re.sub(r"/+$", "", re.sub(r"^(['\"])(.*)\1$", r"\2", e).removeprefix("./")) for e in entries]
            return [e for e in entries if e]
        body += f" {code}"
    return []


def exported(readme_dir: Path):
    """The paths the public repository receives, from scripts/public-export.sh's ALLOWLIST, or None
    when there is no export script (in the public repository every file there is exported)."""
    script = readme_dir / "scripts" / "public-export.sh"
    if not script.exists():
        return None
    return read_allowlist(script.read_text(encoding="utf-8"))


def repo_url(readme_dir: Path) -> str:
    """The public repository, where the README's relative links live: the Repository URL in the
    pyproject.toml next to the README, else (with a warning) the known one."""
    pyproject = readme_dir / "pyproject.toml"
    match = pyproject.exists() and re.search(r'^Repository = "(.*)"', pyproject.read_text(encoding="utf-8"), re.M)
    if match:
        return match.group(1).rstrip("/")
    print(f"llms: no Repository URL in {pyproject}; linking files at FidelLimited/astrada-python", file=sys.stderr)
    return "https://github.com/FidelLimited/astrada-python"


def signature(obj) -> str:
    try:
        return str(obj.signature)
    except Exception as error:  # a pdoc regression should be visible, not silent
        print(f"llms: no signature for {obj.fullname}: {type(error).__name__}", file=sys.stderr)
        return "(...)"


def own_api(member) -> bool:
    """A member defined by the SDK (on this class or one of its astrada.* bases), not by pydantic,
    urllib3 or the standard library."""
    module = (member.taken_from or ("",))[0] or ""
    return module == "astrada" or module.startswith("astrada.")


def class_page(cls, include_note: str) -> str:
    lines = [f"# class {cls.fullname}", "", (cls.docstring.strip() or "(no description)"), ""]
    for member in cls.members.values():
        if (member.name.startswith("_") and member.name != "__init__") or not own_api(member):
            continue
        if isinstance(member, pdoc.doc.Function):
            name = cls.name if member.name == "__init__" else member.name
            lines += [f"## {name}{signature(member)}", "", member.docstring.strip(), ""]
        elif isinstance(member, pdoc.doc.Variable):
            lines += [f"## {member.name}{member.annotation_str or ''}", "", member.docstring.strip(), ""]
    return expand_includes("\n".join(lines), include_note).rstrip() + "\n"


def expand_includes(text: str, note: str) -> str:
    """pdoc expands ".. include::" only when rendering HTML; the markdown pages point at the guides."""
    return re.sub(r"^\.\. include:: .*$", note, text, flags=re.M)


def module_page(module, class_links, include_note) -> str:
    lines = [f"# module {module.fullname}", "", module.docstring.strip(), ""]
    functions = [m for m in module.members.values() if isinstance(m, pdoc.doc.Function) and not m.name.startswith("_")]
    if class_links:
        lines += ["## Classes", ""] + [f"- [{name}]({link})" for name, link in class_links] + [""]
    if functions:
        lines += ["## Functions", ""]
        for fn in functions:
            lines += [f"### {fn.name}{signature(fn)}", "", fn.docstring.strip(), ""]
    return expand_includes("\n".join(lines), include_note).rstrip() + "\n"


def main() -> int:
    site = Path(sys.argv[1] if len(sys.argv) > 1 else "site")
    readme = Path(sys.argv[2] if len(sys.argv) > 2 else "README.md")
    base = os.environ.get("LLMS_BASE_URL", "https://fidellimited.github.io/astrada-python/").rstrip("/") + "/"
    version = re.search(r'^version = "(.*)"', Path("pyproject.toml").read_text(), re.M)
    version = version.group(1) if version else "unknown"

    guide_dir = site / "md" / "guide"
    ref_dir = site / "md" / "reference"
    for directory in (guide_dir, ref_dir):
        if directory.exists():
            shutil.rmtree(directory)
        directory.mkdir(parents=True)

    def url(path: str) -> str:
        return base + path

    # Guides: the introduction as Overview, then each section; "](#slug)" links point at the pages.
    intro, sections, anchors = readme_parts(readme)
    kept = [s for s in sections if slug(s["title"]) not in SKIP]
    pages = {id(s): f"md/guide/{slug(s['title'])}.md" for s in kept}
    login = next((pages[id(s)] for s in kept if slug(s["title"]) == "log-in"), None)
    readme_dir = readme.resolve().parent
    # Files link to the main branch: the public repository publishes from main only.
    repository = repo_url(readme_dir)
    blob, raw = repository + "/blob/main/", repository + "/raw/main/"
    allowlist = exported(readme_dir)
    if allowlist == []:
        print(f"llms: {readme_dir / 'scripts' / 'public-export.sh'} has no ALLOWLIST=( ... ) this script can read; "
              "has the export script changed?", file=sys.stderr)
        return 1
    problems = []

    def in_public_repo(file: str) -> bool:
        """The export writes CHANGELOG.md and copies public-repo/ to the public repository's root. Files
        are looked up in the working tree, but the export takes only committed files (git archive
        HEAD): in a clean checkout, as in CI, the two are the same."""
        if ".." in file.split("/"):  # outside the repository
            return False
        if file == "CHANGELOG.md" or (readme_dir / "public-repo" / file).exists():
            return True
        if not (readme_dir / file).exists():
            return False
        return allowlist is None or any(file == a or file.startswith(a + "/") for a in allowlist)

    def fix_images(part: str, page: str) -> str:
        """A relative image points at the file itself in the public repository, so it shows on the page."""
        def replace(m):
            target = m.group(2)
            if re.match(r"^[a-z]+:", target, re.I) or target.startswith("#"):
                return m.group(0)
            file = re.sub(r"[?#].*$", "", target).removeprefix("./")
            if not in_public_repo(file):
                problems.append(f"{page}: shows {file}, which the public repository does not have")
            return f"{m.group(1)}{raw}{file})"
        return re.sub(r"(!\[[^\]\n]*\]\()([^)\s]+)\)", replace, part)

    def fix_links(text: str, page: str) -> str:
        """A link to a README heading (#x, README.md#x or ./README.md#x) points at the page holding it
        (a section left out, such as Support, at the README on GitHub); any other relative link at the
        file in the public repository. Only [text](target) links are read, so a link with a title
        ([x](y "t")) or a reference definition ([x]: y) fails rather than go unchecked."""
        def check(part: str) -> str:
            return re.sub(r"\]\(([^)\s]+)\)", replace, fix_images(part, page))

        def replace(m):
            link = m.group(1)
            if re.match(r"^[a-z]+:", link, re.I):
                return m.group(0)
            local = link.startswith(f"{readme.name}#") or link.startswith(f"./{readme.name}#")
            target = link[link.index("#"):] if local else link
            if target.startswith("#"):
                index = anchors.get(target[1:])
                if index is None:
                    problems.append(f"{page}: link to {target} matches no README heading")
                    return m.group(0)
                if index == -1:
                    return f"]({url('md/guide/overview.md')})"
                path = pages.get(id(sections[index]))
                return f"]({url(path) if path else blob + 'README.md' + target})"
            file = re.sub(r"[?#].*$", "", target).removeprefix("./")
            if not in_public_repo(file):
                problems.append(f"{page}: links to {file}, which the public repository does not have")
            return f"]({blob}{target.removeprefix('./')})"
        # The whole text with code blanked out, so ^ is the start of a line, not the end of a code span.
        code_blanked = "".join(re.sub(r"[^\n]", " ", part) if i % 2 else part
                               for i, part in enumerate(split_code(text)))
        if UNCHECKED_LINK.search(code_blanked):
            problems.append(f"{page}: has a link with a title or a reference definition, which this script "
                            "does not check; write it as [text](target)")
        return outside_code(text, check)

    guides = [("Overview", "md/guide/overview.md")]
    (site / "md/guide/overview.md").write_text(f"# Overview\n\n{fix_links(intro, 'overview')}\n", encoding="utf-8")
    for section in kept:
        name = slug(section["title"])
        body = fix_links("\n".join(section["lines"]).strip(), name)
        # Pages whose examples use the client made in "Log in" say where it comes from.
        if login and name != "log-in" and re.search(r"\bclient\.", body):
            body = f"The examples use the `client` made in [Log in]({url(login)}).\n\n{body}"
        (site / pages[id(section)]).write_text(f"# {section['title']}\n\n{body}\n", encoding="utf-8")
        guides.append((section["title"], pages[id(section)]))

    include_note = f"The package overview and guides: [Overview]({url('md/guide/overview.md')})."
    modules, classes, written = [], [], {}
    for name in MODULES:
        module = pdoc.doc.Module.from_name(name)
        links = []
        for member in module.members.values():
            if isinstance(member, pdoc.doc.Class) and not member.name.startswith("_"):
                # One page per class object: a class re-exported by several modules is written once.
                key = id(member.obj)
                if key not in written:
                    path = f"md/reference/{member.fullname}.md"
                    written[key] = path
                    (site / path).write_text(class_page(member, include_note), encoding="utf-8")
                    origin = getattr(member.obj, "__module__", "") or ""
                    classes.append((member.fullname, path, ".models." in origin))
                links.append((member.name, url(written[key])))
        path = f"md/reference/{name}.md"
        (site / path).write_text(module_page(module, links, include_note), encoding="utf-8")
        modules.append((name, path))
    classes.sort()

    if not guides[1:] or not modules or not classes:
        print(f"llms: nothing to list (guides {len(guides) - 1}, modules {len(modules)}, classes {len(classes)}); "
              "has the README or pdoc layout changed?", file=sys.stderr)
        return 1

    def link(title: str, path: str, note: str = "") -> str:
        return f"- [{title}]({url(path)})" + (f": {note}" if note else "")

    llms = "\n".join([
        "# astrada",
        "",
        "> The Astrada Python SDK (`pip install astrada`, Python 3.10 or later) is the backend client for the "
        "Astrada API: one `astrada.Astrada` client for subaccounts, enrollment links, cards and card "
        "subscriptions, transactions and their messages, webhooks (verify, parse and replay), the Banking API "
        "(`client.banking`) and the sandbox simulations (`client.sandbox`), with typed errors, retries and a mock "
        "for tests. It has no card-enrollment methods: card enrollment happens in the browser with the Unified "
        "Enrollment SDK v2 or an enrollment link. An approved direct-API partner that sends card data through "
        "`client.request` has it pass through its own server, in its own PCI scope.",
        "",
        f"Every page below is markdown generated from the same sources as the HTML reference at {base}astrada.html, "
        f"for version {version} of the package.",
        "",
        "## Guides",
        "",
        *[link(t, p) for t, p in guides],
        "",
        "## API reference",
        "",
        *[link(t, p, "the module's docstring, its classes and functions") for t, p in modules],
        *[link(t, p) for t, p, model in classes if not model],
        "",
        "## Astrada documentation",
        "",
        "- [Astrada docs for AI agents](https://docs.astrada.co/llms.txt): the whole API documentation as an llms.txt index",
        "- [Backend SDKs](https://docs.astrada.co/docs/backend-sdks): how the TypeScript, Python and Java SDKs fit with the API",
        "",
        "## Optional",
        "",
        *[link(t, p) for t, p, model in classes if model],
        "",
    ])
    (site / "llms.txt").write_text(llms, encoding="utf-8")

    linked = []
    # Each text part on its own, so removing code joins no link.
    for target in [t for part in split_code(llms)[::2] for t in re.findall(r"\]\((\S+?)\)", part)]:
        if not target.startswith(base):
            continue
        path = target[len(base):]
        if (site / path).exists():
            linked.append(path)
        else:
            problems.append(f"llms.txt: {path} was not written")
    if problems:
        print("llms: broken links:\n  " + "\n  ".join(problems), file=sys.stderr)
        return 1
    full = [llms] + [f"\n\n---\n\nSource: {base}{p}\n\n" + (site / p).read_text(encoding="utf-8") for p in linked]
    (site / "llms-full.txt").write_text("".join(full), encoding="utf-8")
    models = sum(1 for c in classes if c[2])
    print(f"llms: {len(guides)} guide pages, {len(modules)} modules, {len(classes)} classes "
          f"({models} models under Optional); {len(linked)} links checked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
