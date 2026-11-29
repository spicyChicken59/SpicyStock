"""What the repository-root build context admits, read from ``.dockerignore``.

Both images build from the repository root: the morning host from
``Dockerfile`` and the on-time dispatcher from ``deploy/scheduler/Dockerfile``
(Railway's build context is the root for both). A file the context leaves out
fails its ``COPY`` at build time, on Railway, after the merge -- which is how
the dispatcher's first deployment failed on 29 November 2026
(``"/requirements-scheduler.txt": not found``; before it, ``"/constraints.txt":
not found``). These tests read ``.dockerignore`` as Docker reads it and hold:

* every file each Dockerfile copies is in the context;
* nothing tracked is in it but those files and the two the builder itself
  reads (each Dockerfile and ``.dockerignore``): no publication, test,
  workflow or git history.

``context_admits()`` follows moby's patternmatcher for the pattern forms this
file uses (a path, ``*`` inside one segment, ``X/**`` and ``**``), refuses any
other form rather than guess, and was checked against Docker's own context
(``COPY . /ctx``) on the day it was written. The CI ``docker`` job in
``.github/workflows/tests.yml`` builds both images through the real file;
this is the offline half of the same guard.
"""
from __future__ import annotations

import glob
import os
import re
import subprocess
from pathlib import Path

import pytest

from tests.test_host_dockerfile import instructions, text_of

ROOT = Path(__file__).resolve().parents[1]
DOCKERIGNORE = ROOT / ".dockerignore"
DOCKERFILES = (ROOT / "Dockerfile", ROOT / "deploy" / "scheduler" / "Dockerfile")


def patterns(text: str) -> list[tuple[bool, str]]:
    """(exclusion, cleaned pattern) for each line, as ``ignorefile.ReadAll`` reads it: a line starting ``#``
    is a comment, blank lines are skipped, ``!`` inverts, the pattern is cleaned and a leading ``/`` dropped."""
    out = []
    for number, raw in enumerate(text.splitlines()):
        line = raw.lstrip("﻿") if number == 0 else raw
        if line.startswith("#"):
            continue
        line = line.strip()
        if not line:
            continue
        invert = line.startswith("!")
        if invert:
            line = line[1:].strip()
        line = os.path.normpath(line).replace(os.sep, "/")
        if len(line) > 1 and line.startswith("/"):
            line = line[1:]
        out.append((not invert, line))
    return out


def _regex(pattern: str) -> re.Pattern:
    """A pattern this file uses as a regular expression; any other form is refused."""
    if pattern == "**":
        return re.compile(r"^.*$")
    if re.search(r"[?\[\]\\]", pattern) or ("**" in pattern and not pattern.endswith("/**")) \
            or pattern.count("**") > 1:
        raise ValueError(f"a .dockerignore pattern this reader does not model: {pattern!r}")
    body = pattern[:-3] if pattern.endswith("/**") else pattern
    rx = "".join("[^/]*" if part == "*" else re.escape(part) for part in re.split(r"(\*)", body))
    return re.compile("^" + rx + ("/.*" if pattern.endswith("/**") else "") + "$")


def context_admits(path: str, rules: list[tuple[bool, str]]) -> bool:
    """Whether the context sends ``path`` (relative, ``/``-separated): moby's ``MatchesOrParentMatches``, where
    the last pattern that matches the path or one of its parent directories decides."""
    excluded = False
    parents = path.split("/")[:-1]
    compiled = [(exclusion, _regex(p)) for exclusion, p in rules]
    for exclusion, rx in compiled:
        if exclusion == excluded:          # an inclusion only matters once excluded, an exclusion only before
            continue
        hit = bool(rx.match(path)) or any(rx.match("/".join(parents[:i + 1])) for i in range(len(parents)))
        if hit:
            excluded = exclusion
    return not excluded


def rules() -> list[tuple[bool, str]]:
    return patterns(DOCKERIGNORE.read_text())


def tracked() -> list[str]:
    try:
        out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.fail("not a git checkout: the tracked files cannot be listed, so this cannot answer")
    return sorted(p for p in out.decode().split("\0") if p)


def copy_sources(dockerfile: Path) -> list[str]:
    """The sources of each ``COPY`` (every argument but the destination; no ``--from``, which none uses)."""
    sources = []
    for step in instructions(text_of(dockerfile)):
        words = step.split()
        if words[0].upper() == "COPY":
            assert not any(w.startswith("--") for w in words[1:]), step
            sources += words[1:-1]
    return sources


# -------------------------------------------------------------- the reader ----
def test_the_reader_reads_patterns_as_docker_does():
    r = patterns("﻿# a comment\n**\n!src/\n  src/**  \n!src/*.py\n\n!/data/../data/x.txt\n# !kept\n")
    assert r == [(True, "**"), (False, "src"), (True, "src/**"), (False, "src/*.py"), (False, "data/x.txt")]
    assert context_admits("src/a.py", r) and not context_admits("src/a.json", r)
    assert not context_admits("src/sub/a.py", r)           # ``*`` does not cross a ``/``
    assert not context_admits("README.md", r)
    assert context_admits("src", r)                        # the directory is kept so its .py files can be sent
    assert context_admits("data/x.txt", r) and not context_admits("data/y.txt", r)


def test_the_last_matching_pattern_decides_and_a_parent_directory_counts():
    assert context_admits("a/b/c.txt", patterns("a/\n!a/b/c.txt\n"))
    assert not context_admits("a/b/c.txt", patterns("!a/b/c.txt\na/\n"))
    assert not context_admits("a/b/c.txt", patterns("a/b\n"))             # the parent directory a/b matches
    assert context_admits("a/bc/c.txt", patterns("a/b\n"))


@pytest.mark.parametrize("form", ["**/x", "a/**/b", "a?", "[ab]", "a\\*"])
def test_a_pattern_form_the_reader_does_not_model_is_refused(form):
    with pytest.raises(ValueError, match="does not model"):
        context_admits("x", patterns(f"**\n!{form}\n"))


def test_the_committed_file_uses_only_forms_the_reader_models():
    for _, pattern in rules():
        _regex(pattern)


# ------------------------------------------------------------- the context ----
@pytest.mark.parametrize("dockerfile", DOCKERFILES, ids=["host", "scheduler"])
def test_every_file_a_dockerfile_copies_is_in_the_context(dockerfile):
    sources = copy_sources(dockerfile)
    assert sources, dockerfile
    for source in sources:
        files = sorted(glob.glob(source, root_dir=ROOT))
        assert files, f"{dockerfile.relative_to(ROOT)} copies {source}, which the checkout lacks"
        missing = [f for f in files if not context_admits(f, rules())]
        assert not missing, f"{dockerfile.relative_to(ROOT)} copies {missing}, which .dockerignore leaves out"


def test_the_scheduler_copies_its_two_requirement_files():
    assert copy_sources(DOCKERFILES[1])[:2] == ["requirements-scheduler.txt", "constraints.txt"]


def test_the_context_holds_nothing_tracked_but_what_the_images_copy():
    copied = {f for d in DOCKERFILES for s in copy_sources(d) for f in glob.glob(s, root_dir=ROOT)}
    builder = {"Dockerfile", ".dockerignore"}          # read by the builder itself; neither image copies them
    admitted = {f for f in tracked() if context_admits(f, rules())}
    assert admitted == copied | builder, sorted(admitted ^ (copied | builder))
    assert "deploy/scheduler/Dockerfile" not in admitted   # sent apart from the context, as -f names it
    for prefix in ("docs/", "tests/", ".github/", "release-evidence/", "knowledge/go-live/", "deploy/"):
        assert not [f for f in admitted if f.startswith(prefix)], prefix
