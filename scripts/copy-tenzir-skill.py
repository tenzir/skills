#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# ///
"""Copy the tenzir skill from the agent map that tenzir.com publishes.

The default documentation at ``/docs/`` carries an agent map at
``/docs/SKILL.md``: the skill's frontmatter and a condensed map of the docs,
whose relative links lead to their Markdown twins. This script downloads the
map and every twin it reaches, following links from page to page, and mirrors
them below the output directory.

The twins link each other with absolute URLs, such as
``https://tenzir.com/docs/reference/operators/where.md``, so the copy follows
absolute links below ``/docs/`` as well, except into the versioned docs of
other releases. It rejects redirects, so no page of another release or site
enters the skill.

The integration pages live outside the docs, at ``/product/integrations/``,
and follow no Tenzir version. The docs link them, so the copy follows those
links too and keeps the pages below ``integrations/``, next to their catalog
``integrations.md``.

The copy rewrites links to the pages it copied into paths relative to the
linking file, keeping their anchors, so the skill navigates offline. It leaves
links in code and links to other pages as they are.
"""

from __future__ import annotations

import argparse
import os
import posixpath
import re
import shutil
import sys
import tempfile
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urldefrag, urljoin

SKILL_MAP = "SKILL.md"
# The catalog of the integrations and the directory of their pages, which
# have these paths both below the website's /product/ and in the copy.
INTEGRATIONS = "integrations"
USER_AGENT = "tenzir-skills-sync (+https://github.com/tenzir/skills)"

# Pages of other corpora below a docs root, which the copy never follows.
OTHER_CORPUS = re.compile(r"^(?:v\d+\.\d+\.\d+|unreleased|latest)(?:/|\.md$)")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
CODE_SPAN = re.compile(r"(`+).*?\1")
INLINE_LINK = re.compile(r"(\]\(\s*<?)([^)\s>]+)")
AUTOLINK = re.compile(r"(?<!\\)(?<!\]\()<(https?://[^>\s]+)>")
# An inline link with a title, whose text is no Markdown.
TITLED_LINK = re.compile(r"""\]\([^)\s]*\s+(?:"[^"]*"|'[^']*')\)""")
DEFINITION = re.compile(r"^(\s{0,3}\[[^\]]+\]:\s*<?)([^\s>]+)")


class CopyError(Exception):
    pass


def fetch(url: str) -> tuple[str, bytes]:
    """The final URL after redirects and the body of a GET request."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.geturl(), response.read()
        except urllib.error.HTTPError as error:
            if error.code < 500 or attempt == 2:
                raise
        except OSError:
            # Connection failures, such as resets and timeouts.
            if attempt == 2:
                raise
        time.sleep(2**attempt)
    raise AssertionError("unreachable")


def map_links(markdown: str, href_map: Callable[[str], str]) -> str:
    """A Markdown text with its link destinations outside code mapped.

    Inline links and reference definitions get the mapped destination. An
    autolink can only hold an absolute URL, so one whose destination the
    mapping changes becomes an inline link that shows its new destination.
    A URL in angle brackets that is escaped or part of a link's title is text
    and stays.
    """
    out: list[str] = []
    fence = None
    for line in markdown.splitlines(keepends=True):
        if match := FENCE.match(line):
            marker = match.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            out.append(line)
            continue
        if fence is not None:
            out.append(line)
            continue
        if DEFINITION.match(line):
            # What follows the destination is the title, which is text.
            out.append(
                DEFINITION.sub(lambda m: m.group(1) + href_map(m.group(2)), line)
            )
            continue
        prose, last = [], 0
        for span in CODE_SPAN.finditer(line):
            prose.append(map_prose(line[last : span.start()], href_map))
            prose.append(span.group(0))
            last = span.end()
        prose.append(map_prose(line[last:], href_map))
        out.append("".join(prose))
    return "".join(out)


def map_prose(text: str, href_map: Callable[[str], str]) -> str:
    def autolink(match: re.Match[str]) -> str:
        if any(start <= match.start() < end for start, end in titles):
            return match.group(0)
        mapped = href_map(match.group(1))
        if mapped == match.group(1):
            return match.group(0)
        label = re.sub(r"([\\\[\]])", r"\\\1", mapped)
        # Only angle brackets hold a destination with parentheses whole.
        if re.search(r"[()]", mapped):
            return f"[{label}](<{mapped}>)"
        return f"[{label}]({mapped})"

    # Inline links first, so that the links autolinks become are not mapped
    # a second time.
    text = INLINE_LINK.sub(lambda m: m.group(1) + href_map(m.group(2)), text)
    titles = [match.span() for match in TITLED_LINK.finditer(text)]
    return AUTOLINK.sub(autolink, text)


def links(markdown: str) -> list[str]:
    """The link destinations of a Markdown text outside code."""
    found: list[str] = []

    def record(href: str) -> str:
        found.append(href)
        return href

    map_links(markdown, record)
    return found


def docs_path(href: str, page_url: str, root: str) -> str | None:
    """The path of a link below the docs root, if it leads to a twin."""
    url = urldefrag(urljoin(page_url, href)).url.split("?")[0]
    if not url.endswith(".md") or not url.startswith(root):
        return None
    path = url[len(root) :]
    if path == SKILL_MAP or OTHER_CORPUS.match(path) or not safe_path(path):
        return None
    return path


def is_integration(path: str) -> bool:
    return path == f"{INTEGRATIONS}.md" or path.startswith(f"{INTEGRATIONS}/")


def product_root(root: str) -> str:
    """The address of the product pages of the website with this docs root."""
    return root.removesuffix("docs/") + "product/"


def integration_path(href: str, page_url: str, root: str) -> str | None:
    """The path of a link in the copy, if it leads to an integration page.

    The docs link the integration pages themselves, without `.md`, and the
    twins link each other.
    """
    url = urldefrag(urljoin(page_url, href)).url.split("?")[0].rstrip("/")
    product = product_root(root)
    if not url.startswith(product):
        return None
    path = url[len(product) :]
    if not path.endswith(".md"):
        if "." in posixpath.basename(path):
            return None
        path += ".md"
    return path if is_integration(path) and safe_path(path) else None


def copy_path(href: str, page_url: str, root: str) -> str | None:
    """The path of a link in the copy, if it leads to a page the copy takes."""
    path = docs_path(href, page_url, root)
    if path is None:
        return integration_path(href, page_url, root)
    # The copy keeps the integrations there; see `reserved_url`.
    return None if is_integration(path) else path


def reserved_url(href: str, page_url: str, root: str) -> str | None:
    """The address of a linked docs page where the copy keeps the integrations."""
    path = docs_path(href, page_url, root)
    return root + path if path and is_integration(path) else None


def source_url(path: str, root: str) -> str:
    """The address the copy downloads a path from."""
    return (product_root(root) if is_integration(path) else root) + path


def safe_path(path: str) -> bool:
    """Whether a path stays below the directory it is relative to."""
    parts = path.split("/")
    return not any(
        part in ("", ".", "..") or "\\" in part or "\0" in part or ":" in part
        for part in parts
    )


def crawl(root: str, jobs: int = 8) -> dict[str, bytes]:
    """The agent map below a docs root and every twin it reaches, by path."""
    map_url = root + SKILL_MAP
    try:
        final, skill_map = fetch(map_url)
    except urllib.error.HTTPError as error:
        raise CopyError(f"no agent map at {map_url} (HTTP {error.code})")
    except OSError as error:
        raise CopyError(f"cannot download {map_url}: {error}")
    if final != map_url:
        raise CopyError(f"{map_url} redirects to {final}, outside the docs")
    text = skill_map.decode()
    if not re.match(r"---\r?\nname: tenzir\r?\n", text):
        raise CopyError(f"{map_url} is not the tenzir skill: no `name: tenzir`")

    files = {SKILL_MAP: skill_map}
    # The map's links must resolve; the archive build checks that they do.
    # The integration pages are not part of the docs, so a missing one
    # only costs the skill that page.
    required = {
        path for href in links(text) if (path := docs_path(href, map_url, root))
    }
    linked = {
        path for href in links(text) if (path := copy_path(href, map_url, root))
    }
    if not required:
        raise CopyError(f"{map_url} links no Markdown twins")
    skipped: list[str] = []
    pending = sorted(linked)
    seen = set(pending)
    reserved = {
        url for href in links(text) if (url := reserved_url(href, map_url, root))
    }

    def get(path: str) -> tuple[str, bytes | None]:
        url = source_url(path, root)
        try:
            final, body = fetch(url)
        except urllib.error.HTTPError as error:
            # Only a page that does not exist is a broken link; any other
            # error would publish an incomplete copy.
            if error.code not in (404, 410) or path in required:
                raise CopyError(f"cannot download {url}: HTTP {error.code}")
            skipped.append(f"a broken link to {url} (HTTP {error.code})")
            return path, None
        except OSError as error:
            raise CopyError(f"cannot download {url}: {error}")
        if final != url:
            if path in required:
                raise CopyError(f"{url} redirects to {final}, outside the docs")
            skipped.append(f"{url}, which redirects to {final} outside the docs")
            return path, None
        return path, body

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        while pending:
            batch, pending = pending, []
            for path, body in pool.map(get, batch):
                if body is not None:
                    files[path] = body
            for path in batch:
                if path not in files:
                    continue
                for href in links(files[path].decode()):
                    target = copy_path(href, source_url(path, root), root)
                    if target and target not in seen:
                        seen.add(target)
                        pending.append(target)
                    if url := reserved_url(href, source_url(path, root), root):
                        reserved.add(url)
    # A link alone takes no path: only a docs page that exists would have to
    # share it with the integrations.
    for url in sorted(reserved):
        try:
            final, _ = fetch(url)
        except urllib.error.HTTPError as error:
            missing = error.code in (404, 410)
            if not missing or url.removeprefix(root) in required:
                raise CopyError(f"cannot download {url}: HTTP {error.code}")
            skipped.append(f"a broken link to {url} (HTTP {error.code})")
            continue
        except OSError as error:
            raise CopyError(f"cannot download {url}: {error}")
        if final != url:
            if url.removeprefix(root) in required:
                raise CopyError(f"{url} redirects to {final}, outside the docs")
            skipped.append(f"{url}, which redirects to {final} outside the docs")
            continue
        raise CopyError(
            f"{url} is a docs page where the copy keeps the integrations"
        )
    for reason in sorted(skipped):
        print(f"warning: skipped {reason}", file=sys.stderr)
    return files


def localize(files: dict[str, bytes], root: str) -> dict[str, bytes]:
    """The files with absolute links to copied pages made relative."""
    return {
        path: map_links(
            body.decode(), lambda href, path=path: local_href(href, path, files, root)
        ).encode()
        for path, body in files.items()
    }


def local_href(href: str, path: str, files: dict[str, bytes], root: str) -> str:
    """A link of a copied page, relative to it if it leads to a copied page."""
    if not urldefrag(href).url:
        return href
    target = copy_path(href, source_url(path, root), root)
    if target is None or target not in files:
        return href
    relative = posixpath.relpath(target, posixpath.dirname(path) or ".")
    fragment = urldefrag(href).fragment
    return f"{relative}#{fragment}" if fragment else relative


def write(files: dict[str, bytes], output_dir: Path) -> None:
    """Replace the output directory with the copied files."""
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(dir=output_dir.parent, prefix=".copy-"))
    try:
        for path, body in files.items():
            target = (staging / path).resolve()
            if not safe_path(path) or not target.is_relative_to(staging.resolve()):
                raise CopyError(f"refusing to write {path!r} outside {output_dir}")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(body)
        if output_dir.exists():
            shutil.rmtree(output_dir)
        os.replace(staging, output_dir)
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--base-url", default="https://tenzir.com", help="website to copy from"
    )
    parser.add_argument(
        "--output-dir", type=Path, default=Path("skills/tenzir"), help="skill directory"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="list the files instead of writing them"
    )
    args = parser.parse_args()
    try:
        root = args.base_url.rstrip("/") + "/docs/"
        files = localize(crawl(root), root)
        if args.dry_run:
            print("\n".join(sorted(files)))
        else:
            write(files, args.output_dir)
    except CopyError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    verb = "Would copy" if args.dry_run else "Copied"
    print(f"{verb} {len(files)} files from {root}{SKILL_MAP}", file=sys.stderr)
    if output := os.environ.get("GITHUB_OUTPUT"):
        with open(output, "a") as file:
            print(f"source={root}{SKILL_MAP}", file=file)
    return 0


if __name__ == "__main__":
    sys.exit(main())
