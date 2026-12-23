"""The strategy page (src/strategy_page.py, tools/build_strategy_page.py).

Every rule the page states is read off the built page and held to the code
driven for that rule: a sentence is found by the words it opens with, read
whole, and the code it speaks of is run at the boundary the sentence names.
Around those, the file holds the page to the record it was built from: every
archived rule the page reads prints in its own sentence and moves it
(``KEY_SENTENCES``), a rule the record does not archive is marked as the
code's or said not to have existed, the record's own sentences are quoted
verbatim, nothing a record carries reaches the page as markup, no record of
any shape breaks the build, and the module types no number of its own."""
from __future__ import annotations

import ast
import contextlib
import copy
import hashlib
import json
import math
import re
import subprocess
from datetime import date, datetime, timedelta, timezone
from html import escape as escape_html, unescape
from pathlib import Path
from string import Formatter

import pytest

from src import (admission, allocation, breadth, candidate_checks, earnings_risk, event_risk, funnel as funnel_rules,
                 go_live, grader, inputs, morning, orders, pipeline, plan, quality, reader_authority, reader_coverage,
                 record, review_selection, scans, strategy_page as sp, universe, watchlist)

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
FIXTURES = ROOT / "tests" / "fixtures" / "page"
RAW = (DOCS / "data.json").read_bytes()
SHEET = (ROOT / "knowledge" / "rules.md").read_text()
SOURCE = (ROOT / "src" / "strategy_page.py").read_text()


def fixture(name: str) -> dict:
    return json.loads((FIXTURES / f"{name}.json").read_text())


FULL = fixture("full")
THIN = fixture("thin")
DEGRADED = fixture("degraded")
RED = fixture("red")
YELLOW = fixture("yellow")
NAMED = {"full": FULL, "thin": THIN, "degraded": DEGRADED, "red": RED, "yellow": YELLOW}

INLINE = re.compile(r"</?(?:code|strong|em|q|span|a|wbr)\b[^>]*>")
BLOCK_END = re.compile(r"</(?:p|li|h1|h2|h3|tr|td|th)>")
MISSING = object()


def text_of(markup: str) -> str:
    """Markup as a reader sees it: inline tags vanish, every other tag is a space, and a script's or a style's
    own text is no text a reader sees."""
    unseen = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", markup, flags=re.S)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", INLINE.sub("", unseen)))).strip()


def body_of(data: dict) -> str:
    return sp.render(data)[0]


def section_html(data: dict, anchor: str) -> str:
    found = re.findall(rf'<section class="sc-section" id="{re.escape(anchor)}">(.*?)</section>', body_of(data), re.S)
    assert len(found) == 1, anchor
    return found[0].split("</h2>", 1)[1]            # the section's own body, under its eyebrow and heading


def section_text(data: dict, anchor: str) -> str:
    return text_of(section_html(data, anchor))


def lines_of(data: dict, anchor: str) -> list[str]:
    """A section's blocks -- paragraphs, list items, headings and table cells -- each as its own line of text."""
    return [line for line in (text_of(part) for part in BLOCK_END.split(section_html(data, anchor))) if line]


def line(data: dict, anchor: str, opens: str) -> str:
    """The one block of a section that opens with ``opens``, whole."""
    found = [ln for ln in lines_of(data, anchor) if ln.startswith(opens)]
    assert len(found) == 1, (anchor, opens, found)
    return found[0]


def items(data: dict, anchor: str) -> list[str]:
    return [text_of(li) for li in re.findall(r"<li>(.*?)</li>", section_html(data, anchor), re.S)]


def tables(markup: str) -> dict:
    """Every table of a piece of markup by its spoken label: (its header cells, its rows of cells)."""
    out = {}
    for label, head, body in re.findall(r'<div class="sc-table-scroll" role="region" aria-label="([^"]*)" tabindex="0">'
                                        r'<table class="[^"]*"><thead><tr>(.*?)</tr></thead><tbody>(.*?)</tbody>'
                                        r'</table></div>', markup, re.S):
        assert unescape(label) not in out, label
        out[unescape(label)] = ([text_of(h) for h in re.findall(r"<th[^>]*>(.*?)</th>", head, re.S)],
                                [[text_of(c) for c in re.findall(r"<td>(.*?)</td>", row, re.S)]
                                 for row in re.findall(r"<tr>(.*?)</tr>", body, re.S)])
    return out


def table(data: dict, anchor: str, label: str) -> list[list[str]]:
    return tables(section_html(data, anchor))[label][1]


def sources_text(data: dict) -> str:
    return section_text(data, "sources")


def rules_above(data: dict) -> str:
    """The page above its sources note: every rule sentence, and none of the note's lists of key names."""
    return text_of(body_of(data).split('<section class="sc-section" id="sources">')[0])


@contextlib.contextmanager
def edited(data, path: tuple, value=MISSING):
    """``data`` with the value at ``path`` replaced (or, with no value, removed), put back on the way out."""
    target = data
    for step in path[:-1]:
        target = target[step]
    last = path[-1]
    had = last in target if isinstance(target, dict) else True
    old = target[last] if had else None
    try:
        if value is MISSING:
            del target[last]
        else:
            target[last] = value
        yield data
    finally:
        if had:
            target[last] = old
        elif isinstance(target, dict):
            target.pop(last, None)


@contextlib.contextmanager
def edits(data, *changes):
    """Several ``edited()`` at once: each change a ``(path, value)`` or a ``(path,)`` to remove."""
    with contextlib.ExitStack() as stack:
        for change in changes:
            stack.enter_context(edited(data, *change))
        yield data


def bound(holds_at_the_line: bool, inclusive: str, exclusive: str) -> str:
    """The word a boundary earns: the code driven exactly at a rule's line says which."""
    return inclusive if holds_at_the_line else exclusive


def _strings(value, out: list) -> list:
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, dict):
        for v in value.values():
            _strings(v, out)
    elif isinstance(value, list):
        for v in value:
            _strings(v, out)
    return out


PYTHON_WORD = re.compile(r"\bNone\b|\bnan\b|\bNaN\b|\bTrue\b|\bFalse\b|\binf\b|\bInfinity\b")


def python_words(text: str, data) -> list[str]:
    """The words only Python writes (None, True, nan, inf) in a page's text, outside the strings the record
    itself wrote, which the page quotes verbatim."""
    quoted = [s for s in _strings(data, []) if PYTHON_WORD.search(s)]
    for s in sorted(quoted, key=len, reverse=True):
        text = text.replace(re.sub(r"\s+", " ", s).strip(), " ")
    return PYTHON_WORD.findall(text)


# ------------------------------------------------------------ the page and its record ----
def test_the_committed_page_is_what_the_code_and_the_committed_record_write():
    assert sp.check(DOCS) == []
    assert (DOCS / sp.FILE).read_text() == sp.build(RAW)


def test_the_intro_names_the_record_it_was_built_from_and_binds_its_bytes():
    raw = json.dumps(FULL, separators=(",", ":")).encode()
    page = sp.build(raw)
    dek = text_of(re.search(r'<p class="sc-dek">(.*?)</p>', page, re.S).group(1))
    run = FULL["run"]
    assert run["session"] != run["published_at"][:10] or run["session"] in run["published_at"]
    assert dek.startswith(f"Generated from the record for {run['session']} (published {run['published_at']}, "
                          f"rules version {FULL['app']['rules_version']}).")
    # the digest is of the installed bytes, never of a re-serialised record
    spaced = json.dumps(FULL, indent=1).encode()
    assert sp.record_digest(page) == hashlib.sha256(raw).hexdigest() != hashlib.sha256(spaced).hexdigest()
    assert sp.record_digest(sp.build(spaced)) == hashlib.sha256(spaced).hexdigest()
    assert f'content="version {sp.VERSION}; record sha256 ' in page


def test_the_page_says_it_states_rules_and_decides_and_places_nothing():
    # over each page fixture, never the rolling record: the words are the page's own whatever a night carried
    for name, data in NAMED.items():
        page = sp.build(json.dumps(data).encode())
        dek = text_of(re.search(r'<p class="sc-dek">(.*?)</p>', page, re.S).group(1))
        assert dek.endswith("This page states rules: it decides nothing and places nothing, and the owner places "
                            "every order. The broker notes it prints are labelled as SpicyStock's advice on entering "
                            "an order."), name
        # the page does print advice (the broker notes), so it never says it recommends or advises nothing
        whole = text_of(page).lower()
        assert "recommends nothing" not in whole and "advises nothing" not in whole, name


def test_building_the_page_reaches_no_network_and_writes_no_file(monkeypatch, tmp_path):
    """It states rules and places nothing: a build is a pure function of the record's bytes."""
    import socket

    def refuse(*args, **kwargs):
        raise AssertionError("the page reached for the network")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.chdir(tmp_path)
    assert sp.build(RAW) == sp.build(RAW) and list(tmp_path.iterdir()) == []


def test_the_contents_list_reaches_every_section_once_in_the_pages_order():
    page = sp.build(RAW)
    nav = re.search(r'<nav class="sc-toc" aria-label="Contents">(.*?)</nav>', page, re.S).group(1)
    links = re.findall(r'<a href="#([^"]+)">(.*?)</a>', nav)
    sections = re.findall(r'<section class="sc-section" id="([^"]+)"><p class="sc-eyebrow[^"]*">.*?</p><h2>(.*?)</h2>',
                          page, re.S)
    assert links == sections and len(sections) == len({a for a, _ in sections}) == len(sp.SECTIONS) + 1


SHEET_SECTIONS = ("when", "universe", "coverage", "market", "discovery", "checklist", "admission", "reader", "gates",
                  "ticket", "size", "events", "setting-up", "allocation", "fills", "exits", "stops", "scorecard")


def test_the_page_follows_the_rule_sheet_section_by_section():
    """The rule sheet numbers its sections in the order the run applies the rules; the page's rule
    sections stand in that order, after the table of whose each part is and before the handoff."""
    numbered = re.findall(r"^## (\d+)\. (.+)$", SHEET, re.M)
    assert [int(n) for n, _ in numbered] == list(range(len(numbered))) and len(numbered) == len(SHEET_SECTIONS)
    anchors = [a for a, _, _, _ in sp.SECTIONS]
    assert anchors[0] == "whose" and anchors[1:1 + len(SHEET_SECTIONS)] == list(SHEET_SECTIONS)
    assert anchors[-3:] == ["handoff", "go-live", "funnel"]


def test_the_evening_writes_the_page_last_and_removes_one_it_cannot_write(tmp_path, monkeypatch):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "data.json").write_bytes(RAW)
    pipeline.publish_strategy(docs)
    assert (docs / sp.FILE).read_text() == sp.build(RAW) and sp.check(docs) == []
    # the page is public, as every other file under docs/ is: never the private mode of a temporary file
    assert (docs / sp.FILE).stat().st_mode & 0o777 == 0o644

    def boom(raw):
        raise ValueError("unreadable")

    monkeypatch.setattr(sp, "build", boom)
    pipeline.publish_strategy(docs)
    assert not (docs / sp.FILE).exists()
    assert list(docs.iterdir()) == [docs / "data.json"]


def test_a_stale_or_missing_page_is_named_and_the_tool_says_stale(tmp_path, capsys):
    from tools import build_strategy_page as tool
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "data.json").write_bytes(RAW)
    assert sp.check(docs) == [f"{sp.FILE} is missing"]
    (docs / sp.FILE).write_text(sp.build(RAW) + "\n")           # one byte more than the page
    assert sp.check(docs) == [f"{sp.FILE} is not what the code and the committed record write"]
    assert tool.main(["--docs", str(docs), "--check"]) == 1
    assert capsys.readouterr().err.startswith("stale: ")
    assert tool.main(["--docs", str(docs)]) == 0 and tool.main(["--docs", str(docs), "--check"]) == 0
    assert (docs / sp.FILE).stat().st_mode & 0o777 == 0o644


class _Raises:
    """A stand-in for ``build()`` that raises whatever it is given."""

    def __init__(self, exc):
        self.exc = exc

    def __call__(self, raw):
        raise self.exc


@pytest.mark.parametrize("exc", [ValueError("x"), KeyError("k"), OverflowError("too large"), RecursionError("deep"),
                                 ZeroDivisionError("zero"), AttributeError("a"), TypeError("t"),
                                 UnicodeDecodeError("utf-8", b"\xff", 0, 1, "bad")],
                         ids=lambda e: type(e).__name__)
def test_check_names_whatever_the_build_raised_by_its_type_and_never_raises(tmp_path, monkeypatch, capsys, exc):
    from tools import build_strategy_page as tool
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "data.json").write_bytes(RAW)
    (docs / sp.FILE).write_text("x")
    monkeypatch.setattr(sp, "build", _Raises(exc))
    assert sp.check(docs) == [f"{sp.FILE} cannot be built from data.json: {type(exc).__name__}"]
    assert tool.main(["--docs", str(docs), "--check"]) == 1
    assert capsys.readouterr().err.strip() == f"stale: {sp.FILE} cannot be built from data.json: {type(exc).__name__}"


@pytest.mark.parametrize("content, named", [
    (None, "FileNotFoundError"), (b"[1]", "ValueError"), (b"{", "JSONDecodeError"), (b"\x80\x81", "UnicodeDecodeError"),
    (b"[" * 100_000, "RecursionError"),
], ids=["no record", "a list", "half a record", "not text", "nested past the decoder"])
def test_check_names_a_record_it_cannot_build_from(tmp_path, content, named):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / sp.FILE).write_text("x")
    if content is not None:
        (docs / "data.json").write_bytes(content)
    assert sp.check(docs) == [f"{sp.FILE} cannot be built from data.json: {named}"]


def test_check_names_a_page_it_cannot_read(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "data.json").write_bytes(RAW)
    (docs / sp.FILE).write_bytes(b"\xff\xfe\xff")
    assert sp.check(docs) == [f"{sp.FILE} cannot be read: UnicodeDecodeError"]
    (docs / sp.FILE).unlink()
    (docs / sp.FILE).mkdir()
    assert sp.check(docs) == [f"{sp.FILE} cannot be read: IsADirectoryError"]


def test_ci_checks_the_page():
    workflow = (ROOT / ".github" / "workflows" / "tests.yml").read_text()
    assert "          python tools/build_strategy_page.py --check\n" in workflow


def test_the_method_view_links_the_page():
    app = (ROOT / "docs" / "app.js").read_text()
    assert "[['strategy.html', 'The full strategy, rule by rule', true]" in app and "'data-strategy-page': ''" in app


def test_the_gate_serves_the_page_bound_to_the_committed_record_and_refuses_a_link_or_an_oversized_page(tmp_path, monkeypatch):
    from tools import publish_dashboard as gate
    root = tmp_path
    docs = root / "docs"
    docs.mkdir()
    (docs / "data.json").write_bytes(RAW)
    assert gate.strategy_files(root) == ()
    (docs / sp.FILE).write_text(sp.build(RAW))
    assert gate.strategy_files(root) == (sp.FILE,)
    with edited(FULL, ("run", "session"), "2000-01-03"):
        (docs / sp.FILE).write_text(sp.build(json.dumps(FULL).encode()))     # another record's page
    with pytest.raises(RuntimeError, match="not bound to the committed data.json"):
        gate.strategy_files(root)
    (docs / sp.FILE).write_text("x")
    with pytest.raises(RuntimeError, match="not bound"):
        gate.strategy_files(root)
    # the bound is on the bytes read: a page past it is refused before it is searched, one at it is read
    page = sp.build(RAW).encode()
    pad = b"<!-- " + b"x" * (gate.MAX_STRATEGY_BYTES - len(page) - len(b"<!--  -->")) + b" -->"
    (docs / sp.FILE).write_bytes(page + pad)
    assert (docs / sp.FILE).stat().st_size == gate.MAX_STRATEGY_BYTES and gate.strategy_files(root) == (sp.FILE,)
    (docs / sp.FILE).write_bytes(page + pad + b" ")
    with pytest.raises(RuntimeError, match="larger than its bound"):
        gate.strategy_files(root)
    # and a file far past the bound is never read whole: the gate asks for one byte past the bound, once
    (docs / sp.FILE).write_bytes(page + pad + pad + pad)
    asked, opened = [], Path.open

    class Counted:
        def __init__(self, handle):
            self.handle = handle

        def read(self, size=-1):
            asked.append(size)
            return self.handle.read(size)

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            self.handle.close()

    with monkeypatch.context() as patched:
        patched.setattr(Path, "open", lambda self, *a, **k: Counted(opened(self, *a, **k)) if self.name == sp.FILE
                        else opened(self, *a, **k))
        with pytest.raises(RuntimeError, match="larger than its bound"):
            gate.strategy_files(root)
    assert asked == [gate.MAX_STRATEGY_BYTES + 1]
    (docs / sp.FILE).unlink()
    (docs / sp.FILE).mkdir()
    with pytest.raises(RuntimeError, match="not a file"):
        gate.strategy_files(root)
    (docs / sp.FILE).rmdir()
    (docs / sp.FILE).symlink_to(root / "elsewhere.html")
    with pytest.raises(RuntimeError, match="symlink"):
        gate.strategy_files(root)


def test_the_gates_bound_leaves_room_over_every_page_this_checkout_can_build():
    """The bound is a named number with room: every page fixture's page and the committed page are
    under a tenth of it, so a night's page is never refused for its size and a file that is not a
    page is never read whole."""
    from tools import publish_dashboard as gate
    sizes = [len((DOCS / sp.FILE).read_bytes())]
    for path in sorted(FIXTURES.glob("*.json")):
        data = json.loads(path.read_text())
        if isinstance(data, dict) and "rules" in data:
            sizes.append(len(sp.build(path.read_bytes()).encode()))
    assert len(sizes) > len(NAMED) and max(sizes) * 10 < gate.MAX_STRATEGY_BYTES
# ------------------------------------------------------ the module types no number ----
#: every number word the guard knows: cardinals, fractions and multiples, and ordinals
NUMBER_WORD = re.compile(
    r"(?<![A-Za-z])(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|"
    r"sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|"
    r"million|billion|half|halves|halve|halved|halving|third|thirds|quarter|quarters|twice|thrice|double|doubled|"
    r"doubles|triple|tripled|dozen|couple|pair|pairs|both|once|single|first|second|fourth|fifth|sixth|seventh|"
    r"eighth|ninth|tenth|eleventh|twelfth)(?![A-Za-z])", re.I)
#: why a number word may stand in the module's own text though no test drives it: it names a thing, it counts none
NAME = "a name, not a count"
#: every phrase of the module's own text that carries a number word, and what holds it: the test that drives
#: the code for the rule the phrase states, or ``NAME`` with the thing it names. A number word outside these
#: phrases fails the guard, and so does a phrase here the module no longer prints or a test that does not exist.
NUMBER_WORDS = {
    # names
    "th:first-child": NAME, "td:first-child": NAME,            # CSS selectors
    "third party's": NAME, "third-party": NAME,                # the source class the mark T names
    "one-triggers-the-other": NAME,                            # the order type (``plan.OTO``)
    "one-sitting": NAME,                                       # the protocol's own name
    "the sell-half level": NAME, "the sell-half day": NAME,    # the exit rule's level and day, by its key's name
    # the rule sheet's own words, compared with it cell for cell
    "from one machine transcription": "test_the_whose_table_and_the_classes_say_what_the_rule_sheet_says",
    "on a single day": "test_the_whose_table_and_the_classes_say_what_the_rule_sheet_says",
    # rules, each held by the test that drives the code for it
    "a partial half": "test_a_passed_letter_earns_its_weight_and_a_partial_half_of_it",
    ", once: half sold at that level": "test_each_walk_step_books_what_its_words_say",
    "half not yet sold: half sold at the close": "test_each_walk_step_books_what_its_words_say",
    "a position of one share cannot be halved: the half-sale step sells it all":
        "test_a_position_of_one_share_is_sold_whole_and_an_odd_one_sells_the_larger_half",
    "always reads exactly minus one R": "test_what_the_model_books_at_a_stop",
    "by exactly one of the checks above": "test_the_listing_line_the_dry_volume_and_the_ranking_are_as_their_rows_say",
}


def _phrases_covering(text: str) -> list[tuple[int, int]]:
    spans = []
    for phrase in NUMBER_WORDS:
        start = text.find(phrase)
        while start >= 0:
            spans.append((start, start + len(phrase)))
            start = text.find(phrase, start + 1)
    return spans


#: the HTML scaffolding and fixed display formats a string may carry a digit in
SCAFFOLD = re.compile(r"</?h[123][ >]|\bh[123] \{|16x16 32x32 48x48|utf-8|initial-scale=1|sha256|\[0-9a-f\]\{64\}|"
                      r'tabindex="0"|var\(--sc-s3\)')
#: the format specs with a digit the module may use: dollars and cents, and whole dollars
SPECS = (",.2f", ",.0f")
#: builtins that make a number out of nothing the record or the code's rules carry
MAKERS = ("ord", "int", "float", "complex", "chr", "hash", "id", "pow", "divmod", "sum", "range", "enumerate",
          "bytes", "bytearray", "round", "abs", "bool", "max", "min")
#: what a string literal may be asked: to join the parts handed to it, and nothing that reads or reshapes its text
LITERAL_METHODS = ("join",)


def real_keys() -> set[str]:
    """Every key a record or the code's rules really carry: an identifier with a
    digit in the module's text must be one of these, never a number in disguise."""
    class Membership:
        identity = None
    found = {"sha256"}

    def walk(value):
        if isinstance(value, dict):
            for k, v in value.items():
                found.update(str(k).split("."))
                walk(v)
        elif isinstance(value, list):
            for v in value:
                walk(v)
    walk(pipeline.build_rules(Membership()))
    walk(FULL)
    found.update(c["key"] for b in FULL["bursts"] for c in b["quality"]["checks"])
    for rule in plan.EXIT_RULES:
        found.add(rule["key"])
        found.update(name for field in ("when", "rule") for _, name, _, _ in Formatter().parse(rule[field]) if name)
    return found


def _numbers_typed(source: str, keys: set[str] | None = None) -> list:
    """Every way the module's own text could put a number on the page that no
    record and no rule of the code carries. Refused: a digit in a string
    outside the HTML scaffolding (``SCAFFOLD``) and the two money formats
    (``SPECS``); an identifier-like word with a digit that is no real key; a
    number literal that is not the index of a first or last item, the unit
    ``PERCENT`` or the page's ``VERSION``, each assigned once; a bytes or
    complex literal; a number character that is no digit (a fraction, a
    superscript, but for the name R²); a number word outside the registered
    phrases (``NUMBER_WORDS``); arithmetic on a yes-or-no value; ``len()`` of
    anything but a local name; a builtin that makes a number (``MAKERS``); any
    method of a string literal but ``join``; a docstring read back; and
    ``PERCENT`` or ``VERSION`` used as anything but the unit and the meta tag's
    version. Not held, because no static read can: a number word split across
    two literals, or a count taken of a local list built from literals."""
    import unicodedata
    keys = real_keys() if keys is None else keys
    tree = ast.parse(source)
    found = []
    docstrings = {id(node.body[0].value) for node in ast.walk(tree)
                  if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(node)}
    specs = {id(c) for node in ast.walk(tree) if isinstance(node, ast.FormattedValue) and node.format_spec is not None
             for c in ast.walk(node.format_spec) if isinstance(c, ast.Constant)}
    indexes = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Subscript):
            if isinstance(node.slice, ast.Constant):
                indexes[id(node.slice)] = node.slice.value
            elif isinstance(node.slice, ast.UnaryOp) and isinstance(node.slice.op, ast.USub) \
                    and isinstance(node.slice.operand, ast.Constant):
                indexes[id(node.slice.operand)] = -node.slice.operand.value
    declared = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and [getattr(t, "id", None) for t in node.targets] in (["PERCENT"], ["VERSION"]):
            declared.setdefault(node.targets[0].id, []).append(node.value)
    for name, values in declared.items():
        if len(values) != 1 or not isinstance(values[0], ast.Constant) or type(values[0].value) is not int:
            found.append(f"{name} is assigned {len(values)} times, or not to a whole number")
        elif name == "PERCENT" and values[0].value != 100:
            found.append("PERCENT is not a hundred")
    allowed_numbers = {id(values[0]) for values in declared.values() if len(values) == 1}
    module_names = {t.id for node in tree.body if isinstance(node, (ast.Assign, ast.AnnAssign))
                    for t in (node.targets if isinstance(node, ast.Assign) else [node.target]) if isinstance(t, ast.Name)}
    parents = {id(child): node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and id(node) not in docstrings:
            value = node.value
            if isinstance(value, (bytes, complex)):
                found.append(value)
            elif isinstance(value, str) and id(node) in specs:
                if re.search(r"\d", value) and value not in SPECS:
                    found.append(f"format spec {value}")
            elif isinstance(value, str):
                # a placeholder or a whole word that is a real key is a name: the number it stands for is printed
                # from the record, never from this text
                rest = re.sub(r"\{([a-z][a-z0-9_]*)\}", lambda m: "" if m.group(1) in keys else m.group(0),
                              SCAFFOLD.sub("", value))
                if re.fullmatch(r"[a-z][a-z0-9_]*", value):
                    if value not in keys and (re.search(r"\d", value) or NUMBER_WORD.search(value)):
                        found.append(value)
                    continue
                if re.search(r"\d", rest):
                    found.append(value)
                if any(unicodedata.numeric(ch, None) is not None and not ch.isascii() for ch in rest.replace("R²", "")):
                    found.append(value)
                spans = _phrases_covering(rest)
                for m in NUMBER_WORD.finditer(rest):
                    if not any(a <= m.start() and m.end() <= b for a, b in spans):
                        found.append(f"{m.group(0)!r} in {rest[max(m.start() - 30, 0):m.end() + 30]!r}")
            elif isinstance(value, (int, float)) and not isinstance(value, bool):
                if id(node) in indexes:
                    if indexes[id(node)] not in (0, -1):
                        found.append(f"index {indexes[id(node)]}")
                elif id(node) not in allowed_numbers:
                    found.append(value)
        elif isinstance(node, (ast.BinOp, ast.AugAssign)):
            sides = [node.left, node.right] if isinstance(node, ast.BinOp) else [node.value]
            if any(isinstance(s, ast.Constant) and isinstance(s.value, bool) for s in sides):
                found.append("arithmetic on a yes-or-no value")
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd, ast.Invert)) \
                and isinstance(node.operand, ast.Constant) and isinstance(node.operand.value, bool):
            found.append("arithmetic on a yes-or-no value")
        elif isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id in MAKERS:
                found.append(f"{func.id}()")
            elif isinstance(func, ast.Name) and func.id == "len":
                arg = node.args[0] if len(node.args) == 1 and not node.keywords else None
                if not (isinstance(arg, ast.Name) and arg.id not in module_names):
                    found.append("len() of something that is not a local name")
            elif isinstance(func, ast.Attribute) and isinstance(func.value, (ast.Constant, ast.JoinedStr)) \
                    and func.attr not in LITERAL_METHODS:
                found.append(f"a string literal's .{func.attr}()")
        elif isinstance(node, ast.Attribute) and node.attr in ("__doc__", "__len__"):
            found.append(node.attr)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in ("PERCENT", "VERSION"):
            parent = parents.get(id(node))
            if node.id == "PERCENT":
                if not isinstance(parent, ast.BinOp):
                    found.append("PERCENT used as something other than the unit")
            else:
                joined = parents.get(id(parent))
                texts = [c.value for c in getattr(joined, "values", []) if isinstance(c, ast.Constant)]
                if not (isinstance(parent, ast.FormattedValue) and any("spicystock-strategy" in t for t in texts)):
                    found.append("VERSION used outside the page's meta tag")
    return found


def test_the_module_types_no_number_of_its_own():
    assert _numbers_typed(SOURCE) == []
    assert sp.PERCENT == 100


#: where a smuggled number is put: after a module-level constant, or after a small function
ANCHOR = 'UNRECORDED = "not recorded"\n'
FN = 'def _d(value) -> dict:\n    return value if isinstance(value, dict) else {}\n'
SMUGGLED = {
    "digits in a module-level table string": (ANCHOR, 'CAVEATS = ("Never risk more than 3% of one name.",)\n'),
    "an f-string with the digit in its text": (FN, '\n\ndef _cap(x) -> str:\n    return f"at most 4 slots, {x}"\n'),
    "an f-string with a number expression": (FN, '\n\ndef _cap(x) -> str:\n    return f"at most {4} slots, {x}"\n'),
    "a format spec .3f": (FN, '\n\ndef _cap(x) -> str:\n    return f"{x:.3f}"\n'),
    "a format spec of width 4": (FN, '\n\ndef _cap(x) -> str:\n    return f"{x:>4}"\n'),
    "a %-format": (FN, '\n\ndef _cap(x) -> str:\n    return "%.1f" % x\n'),
    "a default argument": (FN, '\n\ndef _cap(x, slots=4) -> str:\n    return f"{slots} {x}"\n'),
    "len() of a literal tuple": (ANCHOR, 'MAX_SLOTS = len(("a", "b", "c", "d"))\n'),
    "len() of a string literal": (ANCHOR, 'STOP_LINE_PCT = len("four")\n'),
    "len() of a module-level tuple": (ANCHOR, 'MAX_SLOTS = len(LIGHTS)\n'),
    "a number as a dict key": (ANCHOR, 'SLOT_WORDS = {4: "slots"}\n'),
    "arithmetic on yes-or-no values": (ANCHOR, 'MAX_SLOTS = True + True + True + True\n'),
    "a bytes literal decoded": (ANCHOR, 'CAVEAT = b"Never risk more than 3% of one name.".decode()\n'),
    "a spelled-out number": (ANCHOR, 'CAVEAT = "Never risk more than three percent of one name."\n'),
    "a spelled-out ordinal": (ANCHOR, 'CAVEAT = "Only the fourth slot is free."\n'),
    "a spelled-out fraction": (ANCHOR, 'CAVEAT = "Sell a quarter of it."\n'),
    "an identifier-like word with a digit": (ANCHOR, 'CAVEAT = "top" + "5"\nNAME = "top5"\n'),
    "a word stripped down to its digit": (ANCHOR, 'STOP = "x4" .lstrip("x") + "%"\n'),
    "a subscript that picks the number": (ANCHOR, 'MAX_SLOTS = tuple(range(len("xxxxxxxxxx")))[4]\n'),
    "a complex literal": (ANCHOR, 'MAX_SLOTS = int((4j).imag)\n'),
    "the declared unit reused as a rule": (FN, '\n\ndef _cap(x) -> str:\n    return f"at least {PERCENT:,} shares, {x}"\n'),
    "the page's version reused as a rule": (FN, '\n\ndef _cap(x) -> str:\n    return f"the last {VERSION} sessions, {x}"\n'),
    "a second assignment of the unit": (ANCHOR, 'PERCENT = 4\n'),
    "a literal's own length": (ANCHOR, 'MAX_SLOTS = int("four".__len__())\n'),
    "scaffolding stripped down to its digit": (ANCHOR, 'CAVEAT = "at most <h3>" .strip("<h>") + " slots"\n'),
    "a slice bound": (FN, '\n\ndef _cap(x) -> str:\n    return x[:4]\n'),
    "a fraction character": (ANCHOR, 'CAVEAT = "risk ½% a name"\n'),
    "a superscript that is not R squared": (ANCHOR, 'CAVEAT = "up to x³ a name"\n'),
    "a docstring read back": (FN, '\n\ndef _cap(x) -> str:\n    """at most 4 slots"""\n    return _cap.__doc__\n'),
    "a division of lengths": (ANCHOR, 'HALF = len("a") / len("ab")\n'),
    "a negative index used as a value": (FN, '\n\ndef _cap(x) -> int:\n    return -1\n'),
    "an index taken with a yes-or-no value added": (ANCHOR, 'MAX_SLOTS = "abcd".index("d") + True\n'),
    "an index past the first and last": (FN, '\n\ndef _cap(x) -> str:\n    return x[2]\n'),
}


@pytest.mark.parametrize("name", SMUGGLED)
def test_the_guard_refuses_a_number_however_it_is_typed(name):
    anchor, added = SMUGGLED[name]
    assert SOURCE.count(anchor) == 1
    text = SOURCE.replace(anchor, anchor + added)
    compile(text, "strategy_page", "exec")
    assert _numbers_typed(text) != [], name


@pytest.mark.parametrize("added", [
    'CAVEAT = "Never risk more than the cap."\n',
    'CAVEAT = "at most {max_stop_pct}% of the limit, by the rule " + "sell_half_8pct"\n',
    'def _first(values):\n    return values[0], values[-1], len(values)\n',
])
def test_the_guard_lets_through_text_that_types_no_number(added):
    text = SOURCE.replace(ANCHOR, ANCHOR + added)
    compile(text, "strategy_page", "exec")
    assert _numbers_typed(text) == []


def test_every_number_word_the_module_keeps_is_a_name_or_held_by_a_test_that_drives_the_code():
    tree = ast.parse(SOURCE)
    docstrings = {id(node.body[0].value) for node in ast.walk(tree)
                  if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(node)}
    texts = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
             and id(n) not in docstrings]
    for phrase, held_by in NUMBER_WORDS.items():
        assert NUMBER_WORD.search(phrase), phrase
        assert any(phrase in t for t in texts), f"the module no longer prints {phrase!r}"
        assert held_by == NAME or (held_by.startswith("test_") and callable(globals().get(held_by))), (phrase, held_by)


#: a constant of the code the page reads without naming it as a fallback or a service rule, and why it may
CODE_CONSTANTS_READ_BARE = {
    "cross_check.SIP_CONTRADICTION": "compared with the block rule the record archived, to print that version's sentence; never printed as the record's",
    "funnel.REACTION_STAGES_BY_VERSION": "looked up by the funnel version the record archived, to print that version's stage names",
    "go_live.VERSION": "printed as the code's own version, in the sentence that says so",
    "grader.SKIP": "the name of the grade a veto gives, which the record's own rows carry",
    "inputs.FIRST_SESSIONS_VERSION": "compared with the tolerance version the record archived; never printed",
    "plan.BURST_TRIGGER_RULE": "compared with the record's rule to name a rule the code has moved; never printed as the record's",
    "plan.LEGACY_BURST_TRIGGER_RULE": "the name of the rule a record that archives none was made under",
    "plan.LIMIT_RULE": "compared with the limit rule the record archived; never printed as the record's",
    "plan.EXIT_RULES": "the exit table's words, named on the page as the code's",
    "plan.ORDER_TERM_DAY": "a ticket term's words, named on the page as plan.order_terms()",
    "plan.ORDER_TERM_ABOVE_LIMIT": "a ticket term's words, named on the page as plan.order_terms()",
    "plan.ORDER_TERM_BELOW_SKIP": "a ticket term's words, named on the page as plan.order_terms()",
    "plan.ORDER_TERM_STOP": "a ticket term's words, named on the page as plan.order_terms()",
    "quality.LETTERS": "the checklist's letters, each printed with the record's own row",
    "quality.EXTRA_CHECKS": "the checklist's letters, each printed with the record's own row",
    "quality.WEIGHTS": "the letters that carry a weight; each weight is read from the record by its key",
    "quality.RULES": "the names of the checklist's constants; each value is read from the record by its key",
    "quality.VETO_NAMES": "the vetoes' names, which the record's own rows carry",
    "quality.VETO_UP_DAYS_NAME": "a veto's name",
    "quality.VETO_NOT_LINEAR": "a veto's name",
    "reader_authority.VERSION": "compared with the authority version the record archived, and printed as the code's",
    "review_selection.BLOCKERS_BY_POLICY": "looked up by the policy the record archived",
}


def test_a_constant_of_the_code_reaches_the_page_only_as_a_named_fallback_or_a_named_service_rule():
    """Every ``module.CONSTANT`` the page module reads is the fallback of a rule read from the record
    (``Rules.get()``, ``Rules.flag()``: the record's value prints, and the code's only where the record
    archives none, marked), or a service rule named where it is read (``Rules.code()``, under the
    constant's own name), or one of the few read bare for a stated reason. So a section cannot print
    the code's number where the record's belongs without failing here."""
    tree = ast.parse(SOURCE)
    parents = {id(c): n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}
    aliases = {a.asname or a.name: a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module == "src"
               for a in n.names}

    def argument_of(node):
        child, parent = node, parents.get(id(node))
        while parent is not None:
            if isinstance(parent, ast.Call) and child in parent.args:
                return parent, parent.args.index(child)
            child, parent = parent, parents.get(id(parent))
        return None, None

    bare, misnamed = set(), []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in aliases
                and re.fullmatch(r"[A-Z][A-Z0-9_]*", node.attr)):
            continue
        name = f"{aliases[node.value.id]}.{node.attr}"
        call, index = argument_of(node)
        held = False
        while call is not None and not held:
            f = call.func
            mine = isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "r"
            if mine and f.attr in ("get", "flag") and index == 2:
                held = True
            elif mine and f.attr == "code" and index == 1:
                held = True
                if not (isinstance(call.args[0], ast.Constant) and call.args[0].value == name):
                    misnamed.append((name, ast.unparse(call.args[0])))
            else:
                call, index = argument_of(call)
        if not held:
            bare.add(name)
    assert misnamed == []
    assert bare == set(CODE_CONSTANTS_READ_BARE), (sorted(bare - set(CODE_CONSTANTS_READ_BARE)),
                                                    sorted(set(CODE_CONSTANTS_READ_BARE) - bare))
# ------------------------------------- every archived rule, in its own sentence ----
#: every archived rule the page reads over the full fixture, but for ``SPECIAL``: (family, key, another value
#: for the record to carry, and where that value then prints: the section and the words around it). Made by
#: moving each value in turn and read line by line against the code before it was kept; a row says which
#: sentence a rule belongs to, and the tests below that drive the code say whether the sentence is true.
KEY_SENTENCES = (
    ('admission', 'burst_routes', ['burst', 'both', 'qzx'], (
        ('admission', 'scan found (a route of burst, both, qzx) is admitted.'),
    )),
    ('admission', 'dollar_checks', ['RE', 'VOL', 'qzx'], (
        ('admission', '(range expansion) and VOL (higher volume) and qzx passed. A check that could'),
    )),
    ('admission', 'policy', 'burst_route_or_dollar_expansion_v1_qzx', (
        ('admission', "burst_route_or_dollar_expansion_v1_qzx (version 1), the owner's decision."),
    )),
    ('admission', 'version', 4, (
        ('admission', "burst_route_or_dollar_expansion_v1 (version 4), the owner's decision."),
    )),
    ('anticipation', 'narrow_lookback', 10, (
        ('setting-up', 'of narrow days: of the last 10 sessions, those whose range is'),
    )),
    ('anticipation', 'range_norm_sessions', 23, (
        ('setting-up', 'is under the median of the 23 before them -- a proxy,'),
    )),
    ('breadth', 'burst_pct', 4.37, (
        ('market', "today's down-4.37% count reaches 700, scaled"),
        ('market', 'down 4.37% today at or over 3.4'),
        ('market', 'Up 4.37%: the close at least 4.37% over the previous close, on'),
        ('market', "more than the previous session's. Down 4.37% is the mirror, with the"),
    )),
    ('breadth', 'down25_quarter_oversold', 203, (
        ('market', 'their 65-session high than the scaled 203 is an oversold flag.'),
    )),
    ('breadth', 'down4_alarm', 703, (
        ('market', "today's down-4% count reaches 703, scaled"),
        ('market', '4% today at or over 3.4 (703 of 6,500 scaled to 32'),
    )),
    ('breadth', 'ma_sessions', 43, (
        ('market', 'and the share closing above their 43-session average.'),
    )),
    ('breadth', 'min_dollar_volume_20', 250003, (
        ('market', '20 sessions to be at least $250,003.'),
    )),
    ('breadth', 'min_month_price', 5.37, (
        ('market', 'when that close was at least $5.37.'),
    )),
    ('breadth', 'min_volume', 100003, (
        ('market', 'the previous close, on at least 100,003 shares and more than the'),
    )),
    ('breadth', 'month_big_move_pct', 50.37, (
        ('market', 'more than 20 names up 50.37% within a month, scaled'),
        ('market', 'up 50.37% in a month over 0.1'),
        ('market', 'a month: the close 25%, or 50.37%, or more away from the'),
    )),
    ('breadth', 'month_move_pct', 25.37, (
        ('market', 'or down a month: the close 25.37%, or 50%, or more away'),
    )),
    ('breadth', 'month_sessions', 23, (
        ('market', 'or more away from the close 23 sessions earlier, when that close'),
        ('market', 'times the average volume over those 23 sessions to be at least'),
    )),
    ('breadth', 'move_13_pct', 13.37, (
        ('market', 'and part of no rule: stocks 13.37% or more off their lowest'),
    )),
    ('breadth', 'penny', 0.08, (
        ('market', 'the last 65 sessions, measured with $0.08 added to each price (the'),
    )),
    ('breadth', 'quarter_move_pct', 25.37, (
        ('market', 'down off an extreme: the close 25.37% or more over the lowest'),
        ('market', 'never the verdict: fewer stocks down 25.37% off their 65-session high than'),
        ('market', 'Tonight: 0 stocks down 25.37% off their 65-session high against'),
    )),
    ('breadth', 'quarter_sessions', 68, (
        ('market', 'under the highest, of the last 68 sessions, measured with $0.01 added'),
        ('market', 'fewer stocks down 25% off their 68-session high than the scaled 200'),
        ('market', '0 stocks down 25% off their 68-session high against the scaled 1:'),
    )),
    ('breadth', 'ratio_long_sessions', 13, (
        ('market', 'the 13-session ratio is under 1'),
        ('market', 'the 13-session ratio is under 2'),
        ('market', '13-session up/down ratio under 1'),
        ('market', '2.75 (11 up, 4 down over 13 sessions)'),
        ('market', '13-session ratio under 2'),
        ('market', '2.75 (11 up, 4 down over 13 sessions)'),
        ('market', 'the down counts across 5 and 13 sessions, each rounded to 2'),
    )),
    ('breadth', 'ratio_short_sessions', 8, (
        ('market', 'the 8-session ratio is under 0.5 and'),
        ('market', "8-session ratio under 0.5 while today's"),
        ('market', '4 (8 up, 2 down over 8 sessions); today 0 down, 5'),
        ('market', 'counts over the down counts across 8 and 10 sessions, each rounded'),
    )),
    ('breadth', 'red_ratio_10d', 1.37, (
        ('market', 'the 10-session ratio is under 1.37'),
    )),
    ('breadth', 'red_ratio_5d', 0.57, (
        ('market', "the 5-session ratio is under 0.57 and today's down count is"),
    )),
    ('breadth', 'reference_universe', 6503, (
        ('market', "counts over his reference universe of 6,503 names, scaled to tonight's measurable"),
        ('market', 'threshold is his reading over about 6,503 stocks, so it is scaled'),
    )),
    ('breadth', 'sessions_34', 37, (
        ('market', 'or highest close of the last 37 sessions (with the same guard),'),
    )),
    ('breadth', 'up50_month_hot', 23, (
        ('market', 'more than 23 names up 50% within a'),
        ('market', '50% in a month over 0.1 (23 of 6,500 scaled)'),
    )),
    ('breadth', 'yellow_ratio_10d', 2.37, (
        ('market', 'the 10-session ratio is under 2.37'),
    )),
    ('breakdown', 'max_ratio', 1.03, (
        ('discovery', "burst's mirror: the close at most 1.03× the previous close, on more"),
    )),
    ('breakdown', 'min_volume', 100003, (
        ('discovery', "the previous session's and at least 100,003 shares. The setting-up list counts"),
    )),
    ('breakdown', 'volume_above_prior', False, (
        ('discovery', 'close at most 0.96× the previous close and at least 100,000 shares.'),
    )),
    ('burst', 'min_ratio', 1.41, (
        ('discovery', 'The 41% burst scan: the close at least 1.41× the previous close, volume above'),
    )),
    ('burst', 'min_volume', 100003, (
        ('discovery', "the previous session's, and at least 100,003 shares."),
    )),
    ('burst', 'volume_above_prior', False, (
        ('discovery', 'at least 1.04× the previous close, and at least 100,000 shares.'),
    )),
    ('calendar', 'completion_buffer_minutes', 18, (
        ('when', 'complete at its scheduled close plus 18 minutes, on the XNYS calendar'),
    )),
    ('calendar', 'exchange', 'XNYS_qzx', (
        ('when', 'close plus 15 minutes, on the XNYS_qzx calendar (exchange_calendars 4.13.2, version 1,'),
    )),
    ('calendar', 'library', 'exchange_calendars_qzx', (
        ('when', '15 minutes, on the XNYS calendar (exchange_calendars_qzx 4.13.2, version 1, America/New_York).'),
    )),
    ('calendar', 'library_version', '4.13.2_qzx', (
        ('when', 'minutes, on the XNYS calendar (exchange_calendars 4.13.2_qzx, version 1, America/New_York).'),
    )),
    ('calendar', 'timezone', 'America/New_York_qzx', (
        ('when', 'XNYS calendar (exchange_calendars 4.13.2, version 1, America/New_York_qzx).'),
    )),
    ('calendar', 'version', 4, (
        ('when', 'the XNYS calendar (exchange_calendars 4.13.2, version 4, America/New_York).'),
    )),
    ('candidate_checks', 'max_names', 83, (
        ('events', "Up to 83 of the night's candidates, taken"),
    )),
    ('candidate_checks', 'policy', 'flag_only_qzx', (
        ('events', 'from the other feed, as flags (flag_only_qzx, version 1; unknown is never_clearance).'),
    )),
    ('candidate_checks', 'unknown_policy', 'never_clearance_qzx', (
        ('events', 'flags (flag_only, version 1; unknown is never_clearance_qzx). A flag changes no plan,'),
    )),
    ('candidate_checks', 'version', 4, (
        ('events', 'other feed, as flags (flag_only, version 4; unknown is never_clearance). A flag'),
    )),
    ('cross_check', 'feed', 'iex_qzx', (
        ('events', 'bar is read again from the iex_qzx feed. A ticket is blocked'),
    )),
    ('cross_check', 'max_names', 23, (
        ('events', 'For up to 23 tickets (version 2), the signal-day'),
    )),
    ('cross_check', 'price_pct', 0.57, (
        ('events', "venue prints. A price more than 0.57% off the record's bar, or"),
    )),
    ('cross_check', 'version', 4, (
        ('events', 'For up to 20 tickets (version 4), the signal-day bar is read'),
    )),
    ('cross_check', 'volume_basis', 'ratio_to_prior_session_qzx', (
        ('events', 'more than 10% apart (compared as ratio_to_prior_session_qzx), is recorded as a flag'),
    )),
    ('cross_check', 'volume_pct', 10.37, (
        ('events', 'or a volume reading more than 10.37% apart (compared as ratio_to_prior_session), is'),
    )),
    ('dollar', 'min_move', 0.97, (
        ('discovery', "dollar scan: the close at least $0.97 over the session's own open"),
    )),
    ('dollar', 'min_volume_exclusive', 100003, (
        ('discovery', 'the gap excluded), on more than 100,003 shares. It asks nothing of'),
    )),
    ('dt', 'low_sessions', 255, (
        ('discovery', 'the lowest low of the last 255 sessions, that prior volume at'),
    )),
    ('dt', 'min_prior_volume', 100003, (
        ('discovery', 'sessions, that prior volume at least 100,003 shares.'),
    )),
    ('dt', 'min_ratio', 2.17, (
        ('discovery', 'DT: the close at least 2.17× the lowest low of the'),
    )),
    ('earnings_risk', 'coverage', 'sec_results_filings_derived_qzx', (
        ('events', "the SEC filing flags' own. Coverage: sec_results_filings_derived_qzx; unknown is never_clearance. The warning"),
    )),
    ('earnings_risk', 'current_report_forms', ['8-K', '8-K/A', 'qzx'], (
        ('events', "lists the issuer's current reports (8-K, 8-K/A, qzx) of the last 14 days,"),
    )),
    ('earnings_risk', 'estimate_slack_days', 10, (
        ('events', "is projected 364 days on, with 10 days' slack either way, and"),
    )),
    ('earnings_risk', 'foreign_forms', ['6-K', '6-K/A', '20-F', '20-F/A', '40-F', '40-F/A', 'qzx'], (
        ('events', 'forms (6-K, 6-K/A, 20-F, 20-F/A, 40-F, 40-F/A, qzx) and no results filing gets'),
    )),
    ('earnings_risk', 'matching', 'one_to_one_qzx', (
        ('events', 'are read back 416 days (matching one_to_one_qzx, at most 8 tickets). An'),
    )),
    ('earnings_risk', 'material_items', ['1.01', '1.03', '2.01', '3.01', '5.01', 'qzx'], (
        ('events', 'material items 1.01, 1.03, 2.01, 3.01, 5.01, qzx. A material item among them'),
    )),
    ('earnings_risk', 'max_current_reports', 11, (
        ('events', 'the last 14 days, at most 11, marking the material items 1.01,'),
    )),
    ('earnings_risk', 'max_tickets', 11, (
        ('events', '416 days (matching one_to_one, at most 11 tickets). An estimate whose range'),
    )),
    ('earnings_risk', 'overdue_days', 48, (
        ('events', 'reads overdue, for estimates up to 48 days (plus the slack) before'),
    )),
    ('earnings_risk', 'policy', 'warn_only_qzx', (
        ('events', 'Each ticket carries an earnings warning (warn_only_qzx, version 2): estimated from the'),
    )),
    ('earnings_risk', 'projection_days', 367, (
        ('events', "of last year's reports is projected 367 days on, with 7 days'"),
    )),
    ('earnings_risk', 'reach_days', 419, (
        ('events', 'signal session); filings are read back 419 days (matching one_to_one, at most'),
    )),
    ('earnings_risk', 'recent_report_days', 17, (
        ('events', 'reports (8-K, 8-K/A) of the last 17 days, at most 8, marking'),
    )),
    ('earnings_risk', 'results_form', '8-K_qzx', (
        ('events', "issuer's SEC results filings (sec_edgar_submissions, form 8-K_qzx item 2.02). Each of last"),
    )),
    ('earnings_risk', 'results_item', '2.02_qzx', (
        ('events', "results filings (sec_edgar_submissions, form 8-K item 2.02_qzx). Each of last year's reports"),
    )),
    ('earnings_risk', 'source', 'sec_edgar_submissions_qzx', (
        ('events', "from the issuer's SEC results filings (sec_edgar_submissions_qzx, form 8-K item 2.02). Each"),
    )),
    ('earnings_risk', 'unknown_policy', 'never_clearance_qzx', (
        ('events', "flags' own. Coverage: sec_results_filings_derived; unknown is never_clearance_qzx. The warning withholds nothing from"),
    )),
    ('earnings_risk', 'version', 5, (
        ('events', "carries an earnings warning (warn_only, version 5): estimated from the issuer's SEC"),
    )),
    ('earnings_risk', 'window', 'plan.final_exit_day sessions after the signal session_qzx', (
        ('events', 'window (plan.final_exit_day sessions after the signal session_qzx); filings are read back 416'),
    )),
    ('ep', 'avg_volume_sessions', 53, (
        ('discovery', '3× the average volume of the 53 sessions before and at least'),
    )),
    ('ep', 'min_ratio_exclusive', 1.41, (
        ('discovery', 'episodic pivot: the close more than 1.41× the previous close, on more'),
    )),
    ('ep', 'min_volume', 300003, (
        ('discovery', '50 sessions before and at least 300,003 shares; and a volume-only variant,'),
    )),
    ('ep', 'volume_mult_exclusive', 6, (
        ('discovery', 'the previous close, on more than 6× the average volume of the'),
    )),
    ('ep_9m', 'min_price', 3.37, (
        ('discovery', 'at a price of at least $3.37.'),
    )),
    ('ep_9m', 'min_volume', 9000003, (
        ('discovery', "of the day's gain: at least 9,000,003 shares at a price of"),
        ('exits', '(the episodic pivot on at least 9,000,003 shares), carried over by this'),
    )),
    ('event_risk', 'coverage', 'manual_known_events_only_qzx', (
        ('events', 'nothing from that date on. Coverage: manual_known_events_only_qzx: the registry lists pending cash'),
    )),
    ('event_risk', 'policy', 'unresolved_cash_acquisitions_withhold_new_entries_qzx', (
        ('events', 'research and no ticket is offered (unresolved_cash_acquisitions_withhold_new_entries_qzx, version 1). An entry with'),
    )),
    ('event_risk', 'registry_sha256', '66926faa7715277d1103c79a8225e1ec8fcc0e643b9b7c5da7f890cc949a0660_qzx', (
        ('events', "been cleared. This record's registry (digest 66926faa7715277d1103c79a8225e1ec8fcc0e643b9b7c5da7f890cc949a0660_qzx) was reviewed on 2026-11-25 and"),
    )),
    ('event_risk', 'version', 4, (
        ('events', 'no ticket is offered (unresolved_cash_acquisitions_withhold_new_entries, version 4). An entry with a resolution'),
    )),
    ('funnel', 'policy', 'candidate_funnel_v1_qzx', (
        ('funnel', "The record's funnel (candidate_funnel_v1_qzx, version 3)."),
    )),
    ('go_live', 'morning_due_ct', '08:45_qzx', (
        ('go-live', 'that ran (observed, partial, no_tickets) by 08:45_qzx Chicago time on the session'),
    )),
    ('go_live', 'on_time_sessions', 13, (
        ('go-live', 'on_time_sessions: the 13 sessions up to the session'),
    )),
    ('go_live', 'publish_by_et', '19:00_qzx', (
        ('go-live', 'none missing, were each published by 19:00_qzx New York time on the'),
    )),
    ('grading', 'discovery_version', 4, (
        ('reader', 'apply to it (discovery contract version 4).'),
    )),
    ('grading', 'reader_authority_version', 4, (
        ('reader', 'its criterion allows (reader authority version 4, request version 3). A reply'),
        ('reader', 'grade stands and no ticket follows. This code holds reader authority version 1, so what that version let a criterion cite is not listed.'),
    )),
    ('grading', 'reader_request_version', 6, (
        ('reader', '(reader authority version 1, request version 6). A reply that does not'),
    )),
    ('inputs', 'version', 4, (
        ('coverage', 'The input ledger (version 4) reconciles every intended stock to'),
    )),
    ('intraday', 'adjustment', 'split_qzx', (
        ('fills', "that session's 1Min bars (sip feed, split_qzx-adjusted) are read (first_window_minute_v1, version 1;"),
    )),
    ('intraday', 'feed', 'sip_qzx', (
        ('fills', "it later: that session's 1Min bars (sip_qzx feed, split-adjusted) are read (first_window_minute_v1,"),
    )),
    ('intraday', 'holdback_minutes', 19, (
        ('fills', "each when its session's close plus 19 minutes has passed."),
    )),
    ('intraday', 'max_picks_per_run', 11, (
        ('fills', 'stop_sequence are read again, at most 11 plans a run, each when'),
    )),
    ('intraday', 'policy', 'first_window_minute_v1_qzx', (
        ('fills', "bars (sip feed, split-adjusted) are read (first_window_minute_v1_qzx, version 1; the record's fill"),
    )),
    ('intraday', 'resolvable', ['trigger_timing', 'stop_sequence', 'qzx'], (
        ('fills', 'left it. Only the reasons trigger_timing, stop_sequence, qzx are read again, at most'),
    )),
    ('intraday', 'timeframe', '1Min_qzx', (
        ('fills', "and reaches it later: that session's 1Min_qzx bars (sip feed, split-adjusted) are"),
    )),
    ('intraday', 'version', 4, (
        ('fills', "feed, split-adjusted) are read (first_window_minute_v1, version 4; the record's fill rule first_window_minute_v1)."),
    )),
    ('intraday', 'window_minutes', 33, (
        ('fills', 'rule first_window_minute_v1). The earliest minute within 33 minutes of the open whose'),
    )),
    ('lre', 'max_prior_ratio_exclusive', 1.39, (
        ('discovery', '1.05, the session before closing under 1.39× the session before that, a'),
    )),
    ('lre', 'min_price', 3.37, (
        ('discovery', 'that, a price of at least $3.37 and prior volume of at'),
    )),
    ('lre', 'min_prior_volume', 100003, (
        ('discovery', 'and prior volume of at least 100,003 shares; and a day that'),
    )),
    ('lre', 'min_ti65', 1.42, (
        ('discovery', 'a trend-intensity ratio of at least 1.42, the session before closing under'),
    )),
    ('mdt', 'avg_sessions', 129, (
        ('discovery', 'the average close of the last 129 sessions, that prior volume more'),
    )),
    ('mdt', 'min_prior_volume_exclusive', 100003, (
        ('discovery', 'sessions, that prior volume more than 100,003 shares.'),
    )),
    ('mdt', 'min_ratio_exclusive', 1.56, (
        ('discovery', 'MDT: the close more than 1.56× the average close of the'),
    )),
    ('pipeline', 'delivery_primary_et', '18:16_qzx', (
        ('when', 'It is scheduled for 18:16_qzx New York time, with a'),
    )),
    ('pipeline', 'delivery_recovery_until', 'next_session_open_qzx', (
        ('when', 'still publish a missed session until next_session_open_qzx (delivery version 1).'),
    )),
    ('pipeline', 'delivery_retry_et', '20:16_qzx', (
        ('when', 'York time, with a retry at 20:16_qzx; a late run may still'),
    )),
    ('pipeline', 'delivery_version', 4, (
        ('when', 'the next session opens (delivery version 4).'),
    )),
    ('pipeline', 'fetch_budget_seconds', 903, (
        ('coverage', 'The fetch has a budget of 903 seconds; past it the run'),
    )),
    ('pipeline', 'input_tolerance_version', 6, (
        ('coverage', 'are named in full (tolerance version 6). A stock whose request window'),
    )),
    ('pipeline', 'lookback_days', 263, (
        ('coverage', 'Daily bars over 263 sessions, from Alpaca (sip feed,'),
    )),
    ('pipeline', 'max_error_fraction', 0.12, (
        ('coverage', 'names raising inside the scan than 12% of them is a code'),
    )),
    ('pipeline', 'max_reads', 15, (
        ('reader', 'the chart reader reads, at most 15 a night.'),
    )),
    ('pipeline', 'min_coverage_fraction', 0.57, (
        ('coverage', 'session before it. If fewer than 57% of the intended stocks have'),
    )),
    ('pipeline', 'reader_policy', 'accepted_required_v1_qzx', (
        ('reader', 'What a read is needed for (accepted_required_v1_qzx): a burst ticket needs an'),
    )),
    ('pipeline', 'reader_refusal_fraction', 0.32, (
        ('reader', "Status only: refused replies up to 32% of the night's reads, rounded"),
    )),
    ('pipeline', 'reader_refusal_min', 4, (
        ('reader', 'rounded down -- or up to 4 where that is more, a'),
    )),
    ('pipeline', 'scorecard_reading_version', 4, (
        ('scorecard', "record's own reading of it (version 4):"),
    )),
    ('pipeline', 'seed_stale_version', 4, (
        ('coverage', 'directory, is named (seed check version 4).'),
    )),
    ('pipeline', 'stale_names_max', 103, (
        ('coverage', 'before the signal session; up to 103 are named in full (tolerance'),
    )),
    ('pipeline', 'stale_sessions_max', 8, (
        ('coverage', '(rounded down) and each ends within 8 sessions before the signal session;'),
        ('coverage', 'sessions it missed again, the newest 8 at most.'),
    )),
    ('pipeline', 'stale_tolerance_fraction', 0.08, (
        ('coverage', 'plan, that tail is at most 8% of the intended stocks (rounded'),
    )),
    ('plan', 'abnormal_day_pct', 10.37, (
        ('exits', 'at or above the abnormal-close level (+10.37%)'),
    )),
    ('plan', 'allocation_policy', 'combined_stages_reserved_principal_v1_qzx', (
        ('allocation', 'combined_stages_reserved_principal_v1_qzx. Bursts and setting-up tickets draw'),
    )),
    ('plan', 'assumed_slippage_pct', 1.37, (
        ('ticket', 'Indicative entry: the close plus 1.37%, capped at the limit and'),
    )),
    ('plan', 'default_equity', 10000.37, (
        ('size', "record's account overrides the code's defaults ($10,000.37 at 0.5%, 25% a name,"),
    )),
    ('plan', 'default_max_open_positions', 7, (
        ('size', '($10,000.00 at 0.5%, 25% a name, 7 slots). Settlement takes 1 business'),
    )),
    ('plan', 'default_max_position_pct', 25.37, (
        ('size', "the code's defaults ($10,000.00 at 0.5%, 25.37% a name, 4 slots). Settlement"),
    )),
    ('plan', 'default_risk_pct', 0.57, (
        ('size', "overrides the code's defaults ($10,000.00 at 0.57%, 25% a name, 4 slots)."),
    )),
    ('plan', 'entry_above_pct', 4.37, (
        ('ticket', 'Limit (stop_constrained): the close plus 4.37% (the outer extension line), narrowed'),
        ('ticket', 'burst already failing), or more than 4.37% over it (the follow-through spent'),
    )),
    ('plan', 'entry_below_pct', 2.37, (
        ('ticket', 'Skip lines: an open more than 2.37% under the burst close (a'),
    )),
    ('plan', 'entry_day', 4, (
        ('whose', 'The stop before day 4 closes'),
        ('whose', 'it at the close of day 4 when it is higher.'),
        ('events', 'estimate whose range ended before day 4 with no results filing since'),
        ('setting-up', 'catalyst check before entry. A day 4 that never reaches the buy'),
        ('fills', 'Day 4 opens at or over the'),
        ('fills', 'Day 4 never reaches the buy stop,'),
        ('fills', 'Day 4 opens under the buy stop'),
        ('exits', 'the close of day 4'),
        ('stops', 'A day 4 that opened under the buy'),
    )),
    ('plan', 'entry_window', 'first 30 minutes_qzx', (
        ('when', 'entry window is the first 30 minutes_qzx after the open, and orders'),
        ('ticket', "plan's entry is the first 30 minutes_qzx: if it has not filled"),
    )),
    ('plan', 'entry_window_minutes', 33, (
        ('ticket', "Entry window: the 33 minutes from the session's open."),
    )),
    ('plan', 'extension_hazard_pct', 20.37, (
        ('size', 'more, or a close more than 20.37% over its 20-session average (a'),
    )),
    ('plan', 'extension_sessions', 23, (
        ('size', 'close more than 20% over its 23-session average (a day that is'),
    )),
    ('plan', 'final_exit_day', 8, (
        ('fills', 'still holds its slot until its 8-day window ends.'),
        ('exits', 'day 8 close'),
    )),
    ('plan', 'gain_ceiling_pct', 15.37, (
        ('size', 'either hazard: a burst day up 15.37% or more, or a close'),
    )),
    ('plan', 'gap_exit_pct', 20.37, (
        ('exits', 'at or above the gap-exit level (+20.37%) after entry'),
    )),
    ('plan', 'gap_ok_pct', 2.37, (
        ('setting-up', 'no skip line; a gap over 2.37% asks for a catalyst check'),
    )),
    ('plan', 'hazard_multiplier', 0.57, (
        ('size', '2% of the limit, and times 0.57 for either hazard: a burst'),
    )),
    ('plan', 'high_price_band_usd', 40.37, (
        ('ticket', 'of its own; a close over $40.37 adds dollar levels beside them,'),
    )),
    ('plan', 'high_price_target_high_usd', 25.37, (
        ('ticket', 'dollar levels beside them, $5.00 and $25.37 over the indicative entry. A'),
    )),
    ('plan', 'high_price_target_low_usd', 5.37, (
        ('ticket', '$40.00 adds dollar levels beside them, $5.37 and $25.00 over the indicative'),
    )),
    ('plan', 'ideal_stop_pct', 2.37, (
        ('size', '0.5 for a stop wider than 2.37% of the limit, and times'),
        ('size', 'stop, so its stop sits between 2.37% and 4% under the limit.'),
        ('setting-up', '(0.5 for a stop wider than 2.37% of the limit). There are'),
    )),
    ('plan', 'low_price_band_usd', 5.37, (
        ('ticket', 'the indicative entry. A close under $5.37 adds a note that such'),
    )),
    ('plan', 'low_price_target_high_pct', 40.37, (
        ('ticket', 'such bursts can run 20% to 40.37%, and no level of its'),
    )),
    ('plan', 'low_price_target_low_pct', 20.37, (
        ('ticket', 'note that such bursts can run 20.37% to 40%, and no level'),
    )),
    ('plan', 'max_stop_pct', 4.37, (
        ('ticket', 'which the stop is still within 4.37% of the limit.'),
        ('ticket', 'under the buy stop and within 4.37% of the limit, else the'),
        ('size', 'its stop sits between 2% and 4.37% under the limit.'),
        ('setting-up', '3 sessions; a stop more than 4.37% under the limit withholds the'),
    )),
    ('plan', 'no_breakeven_before_day', 8, (
        ('exits', 'the stop to break-even before day 8 just because it is green'),
        ('exits', '29.8% to 7.25%; delaying to day 8 restores it); the +8% raise'),
    )),
    ('plan', 'no_progress_day', 6, (
        ('exits', 'day 6 closes at or below the'),
    )),
    ('plan', 'open_entry_top_n', 5, (
        ('setting-up', 'an open entry for the top 5 names only.'),
    )),
    ('plan', 'risk_pct_band_high', 1.37, (
        ('size', "His risk band is 0.25% to 1.37% of equity. The record's account"),
    )),
    ('plan', 'risk_pct_band_low', 0.32, (
        ('size', 'His risk band is 0.32% to 1% of equity. The'),
    )),
    ('plan', 'sell_half_day', 6, (
        ('exits', 'day 6 close'),
    )),
    ('plan', 'sell_half_pct', 8.37, (
        ('exits', 'the price reaches the sell-half level (+8.37% from the fill)'),
        ('exits', 'to day 5 restores it); the +8.37% raise above is a different'),
    )),
    ('plan', 'settlement_days', 4, (
        ('size', 'a name, 4 slots). Settlement takes 4 business day(s).'),
    )),
    ('plan', 'sizing_basis', 'order_limit_qzx', (
        ('size', 'Size: shares at the limit (order_limit_qzx) risking 0.5% of the $10,000'),
    )),
    ('plan', 'skip_gap_pct', 8.37, (
        ('ticket', 'follow-through spent before the fill; over 8.37% it is an entry the'),
    )),
    ('plan', 'stop_lookback_sessions', 6, (
        ('setting-up', 'the lowest low of the last 6 sessions; a stop more than'),
    )),
    ('plan', 'stop_risk_multiplier', 0.57, (
        ('size', "account times the light's multiplier, times 0.57 for a stop wider than"),
        ('setting-up', "light's multiplier and the stop-risk multiplier (0.57 for a stop wider than"),
    )),
    ('plan', 'target_high_pct', 20.37, (
        ('ticket', 'sizing price. Targets: always 8% and 20.37% over the indicative entry. A'),
    )),
    ('plan', 'target_low_pct', 8.37, (
        ('ticket', 'not the sizing price. Targets: always 8.37% and 20% over the indicative'),
    )),
    ('plan', 'trail_cents', 0.32, (
        ('exits', "half and move the stop to 32-50 cents under that day's high"),
    )),
    ('plan', 'trail_cents_max', 0.57, (
        ('exits', "half and move the stop to 25-57 cents under that day's high"),
    )),
    ('plan', 'trail_from_day', 6, (
        ('whose', 'trail from the close of day 6 is a reading of his'),
        ('exits', 'from the close of day 6'),
    )),
    ('plan', 'trigger_cents', 0.09, (
        ('ticket', 'burst close plus the larger of $0.09 and 0.1% of the close.'),
        ('setting-up', "box's high plus the larger of $0.09 and 0.1% of the close."),
    )),
    ('plan', 'trigger_fraction', 0.071, (
        ('ticket', 'plus the larger of $0.02 and 7.1% of the close.'),
        ('setting-up', 'plus the larger of $0.02 and 7.1% of the close. Limit: the'),
    )),
    ('plan', 'trigger_limit_pct', 1.37, (
        ('setting-up', 'close. Limit: the buy stop plus 1.37%.'),
    )),
    ('prior_volume', 'sessions', 6, (
        ('discovery', 'the lowest volume of the prior 6 sessions:'),
    )),
    ('provenance', 'grade_bands', [[9.37, 'A+'], [8.0, 'A'], [6.5, 'B'], [5.0, 'C']], (
        ('checklist', 'a partial half. Bands: A+ from 9.37, A from 8, B from'),
    )),
    ('provenance', 'quality_gate_letters', ['2', 'H', 'qzx'], (
        ('checklist', '(A+, A) need 2 and H and qzx passed outright or the grade'),
    )),
    ('quality', 'a_plus_close_pos', 0.97, (
        ('checklist', 'A close position of at least 0.97.'),
        ('checklist', 'min_close_pos = 0.8; a_plus_close_pos = 0.97; partial_close_pos = 0.7'),
    )),
    ('quality', 'a_plus_max_giveback', 0.32, (
        ('checklist', 'inside the base, giveback at most 0.32, tightness at most 0.7, and'),
        ('checklist', '0.96; max_giveback = 0.34; a_plus_max_giveback = 0.32; max_tightness = 1.0; a_plus_max_tightness ='),
    )),
    ('quality', 'a_plus_max_tightness', 0.77, (
        ('checklist', "at most 0.25, tightness at most 0.77, and the base's average volume"),
        ('checklist', '0.25; max_tightness = 1.0; a_plus_max_tightness = 0.77; tightness_norm_sessions = 60'),
    )),
    ('quality', 'a_plus_max_volume_rank', 6, (
        ('checklist', 'Its volume ranks in the top 6 of the last 60 sessions.'),
        ('checklist', '50; volume_rank_sessions = 60; a_plus_max_volume_rank = 6; cv_base_sessions_exclusive = 21; cv_min_volume ='),
    )),
    ('quality', 'base_max', 23, (
        ('checklist', 'C: The base is 3 to 23 sessions long, its breakdown days'),
        ('checklist', 'at least 2, or longer than 23, that meets the rest is'),
        ('checklist', 'base_min = 3; base_max = 23; partial_base_min = 2; max_breakdowns ='),
    )),
    ('quality', 'base_min', 6, (
        ('checklist', 'C: The base is 6 to 20 sessions long, its'),
        ('checklist', 'before it. A base shorter than 6 sessions but of at least'),
        ('checklist', 'base_min = 6; base_max = 20; partial_base_min ='),
    )),
    ('quality', 'base_search_sessions', 43, (
        ('checklist', 'of the highest high of the 43 sessions before the burst --'),
    )),
    ('quality', 'breakdown_ratio', 1.03, (
        ('checklist', 'days (a close at or under 1.03× the previous close, whatever its'),
        ('checklist', '2; max_breakdowns = 1; breakdown_ratio = 1.03; max_giveback = 0.34; a_plus_max_giveback ='),
    )),
    ('quality', 'breakout_min_close_pos', 0.77, (
        ('checklist', 'a close position of at least 0.77. The move begins at the'),
        ('checklist', 'max_prior_breakouts = 1; breakout_min_close_pos = 0.77; burst_ratio = 1.04; move_search_sessions ='),
    )),
    ('quality', 'burst_ratio', 1.41, (
        ('checklist', 'a day that closed at least 1.41× the previous close, on more'),
        ('checklist', '1; breakout_min_close_pos = 0.7; burst_ratio = 1.41; move_search_sessions = 60; move_sma_sessions ='),
    )),
    ('quality', 'cv_base_sessions_exclusive', 24, (
        ('checklist', 'When the base is longer than 24 sessions, it must also be'),
        ('checklist', '60; a_plus_max_volume_rank = 3; cv_base_sessions_exclusive = 24; cv_min_volume = 1.5'),
    )),
    ('quality', 'cv_min_volume', 1.87, (
        ('checklist', 'it must also be at least 1.87× the average of the 50'),
        ('checklist', '3; cv_base_sessions_exclusive = 21; cv_min_volume = 1.87'),
    )),
    ('quality', 'extension_sma_sessions', 23, (
        ('checklist', 'Extension over the 23-session average, and the run-up over'),
    )),
    ('quality', 'fast_leg_max_sessions', 13, (
        ('checklist', 'leg of 15% or more in 13 sessions or fewer.'),
    )),
    ('quality', 'fast_leg_min_gain_pct', 15.37, (
        ('checklist', 'A leg of 15.37% or more in 10 sessions'),
    )),
    ('quality', 'high_gain_pct', 15.37, (
        ('checklist', '$5.00, and a burst day up 15.37% or more.'),
    )),
    ('quality', 'history_follow_sessions', 6, (
        ('checklist', '60 sessions, how many closed higher 6 sessions later.'),
    )),
    ('quality', 'history_max_breakouts', 7, (
        ('checklist', 'Of the last 7 earlier burst days in 60'),
    )),
    ('quality', 'history_sessions', 63, (
        ('checklist', 'last 4 earlier burst days in 63 sessions, how many closed higher'),
    )),
    ('quality', 'leg_search_sessions', 63, (
        ('checklist', 'of the lowest close of the 63 sessions before the base, to'),
    )),
    ('quality', 'low_price_exclusive', 5.37, (
        ('checklist', 'A price under $5.37, and a burst day up'),
    )),
    ('quality', 'max_breakdowns', 4, (
        ('checklist', 'whatever its volume) number at most 4, it gave back at most'),
        ('checklist', '20; partial_base_min = 2; max_breakdowns = 4; breakdown_ratio = 0.96; max_giveback ='),
    )),
    ('quality', 'max_giveback', 0.41, (
        ('checklist', "1, it gave back at most 0.41 of the leg (the base's"),
        ('checklist', '1; breakdown_ratio = 0.96; max_giveback = 0.41; a_plus_max_giveback = 0.25; max_tightness ='),
    )),
    ('quality', 'max_prior_breakouts', 4, (
        ('checklist', 'the move began number at most 4. A breakout is a day'),
        ('checklist', 'max_prior_breakouts = 4; breakout_min_close_pos = 0.7; burst_ratio ='),
    )),
    ('quality', 'max_tightness', 1.37, (
        ('checklist', 'its average range is at most 1.37× that of the 60 sessions'),
        ('checklist', '0.34; a_plus_max_giveback = 0.25; max_tightness = 1.37; a_plus_max_tightness = 0.7; tightness_norm_sessions ='),
    )),
    ('quality', 'max_up_run', 4, (
        ('checklist', 'more than 1% number at most 4. A smaller rise is flat:'),
        ('checklist', 'max_up_run = 4; up_day_pct_exclusive = 1.0; veto_up_days ='),
    )),
    ('quality', 'min_a_plus_letters', 7, (
        ('checklist', 'skip under 5. A+ also needs 7 checks at their A+ standard,'),
    )),
    ('quality', 'min_close_pos', 0.87, (
        ('checklist', 'its high -- of at least 0.87. Above the open and from'),
        ('checklist', 'min_close_pos = 0.87; a_plus_close_pos = 0.9; partial_close_pos ='),
    )),
    ('quality', 'min_er', 0.47, (
        ('checklist', 'daily moves -- is at least 0.47, or the fit of a'),
        ('checklist', 'min_er = 0.47; min_r2 = 0.55; min_leg_sessions ='),
        ('checklist', "prior leg's efficiency ratio is under 0.47 and its R² under 0.55"),
    )),
    ('quality', 'min_leg_sessions', 8, (
        ('checklist', '0.55. A leg of fewer than 8 sessions is unmeasured. At its'),
        ('checklist', '0.4; min_r2 = 0.55; min_leg_sessions = 8'),
        ('checklist', 'passes; a leg of fewer than 8 sessions is unmeasured, and no'),
    )),
    ('quality', 'min_r2', 0.62, (
        ('checklist', 'log closes (R²) is at least 0.62. A leg of fewer than'),
        ('checklist', 'min_er = 0.4; min_r2 = 0.62; min_leg_sessions = 5'),
        ('checklist', 'under 0.4 and its R² under 0.62 (either at its line passes;'),
    )),
    ('quality', 'min_range_expansion', 1.37, (
        ('checklist', 'of its close, is at least 1.37× the largest of the prior'),
        ('checklist', '5; re_window_long = 10; min_range_expansion = 1.37'),
    )),
    ('quality', 'move_search_sessions', 63, (
        ('checklist', 'at the lowest close of the 63 sessions before the burst, preferring'),
        ('checklist', '0.7; burst_ratio = 1.04; move_search_sessions = 63; move_sma_sessions = 50'),
    )),
    ('quality', 'move_sma_sessions', 53, (
        ('checklist', 'preferring a close under its own 53-session average. At its A+ standard:'),
        ('checklist', '1.04; move_search_sessions = 60; move_sma_sessions = 53'),
    )),
    ('quality', 'narrow_norm_sessions', 23, (
        ('checklist', 'under the median range of the 23 sessions before it.'),
        ('checklist', 'narrow_range_pct_exclusive = 2.0; narrow_norm_sessions = 23'),
    )),
    ('quality', 'narrow_range_pct_exclusive', 2.37, (
        ('checklist', 'down, or its range is under 2.37% of its close. At its'),
        ('checklist', 'narrow_range_pct_exclusive = 2.37; narrow_norm_sessions = 20'),
    )),
    ('quality', 'partial_base_min', 5, (
        ('checklist', '3 sessions but of at least 5, or longer than 20, that'),
        ('checklist', '3; base_max = 20; partial_base_min = 5; max_breakdowns = 1; breakdown_ratio ='),
    )),
    ('quality', 'partial_close_pos', 0.77, (
        ('checklist', '0.8. Above the open and from 0.77 it is a partial. At'),
        ('checklist', '0.8; a_plus_close_pos = 0.9; partial_close_pos = 0.77'),
    )),
    ('quality', 're_window', 8, (
        ('checklist', "1× the largest of the prior 8 sessions'. At its A+ standard:"),
        ('checklist', 're_window = 8; re_window_long = 10; min_range_expansion ='),
    )),
    ('quality', 're_window_long', 13, (
        ('checklist', "A+ standard: Also of the prior 13 sessions'."),
        ('checklist', 're_window = 5; re_window_long = 13; min_range_expansion = 1.0'),
    )),
    ('quality', 'run_up_sessions', 23, (
        ('checklist', '20-session average, and the run-up over 23 sessions.'),
    )),
    ('quality', 'tightness_norm_sessions', 63, (
        ('checklist', 'at most 1× that of the 63 sessions before it. A base'),
        ('checklist', '1.0; a_plus_max_tightness = 0.7; tightness_norm_sessions = 63'),
    )),
    ('quality', 'up_day_pct_exclusive', 1.37, (
        ('checklist', 'the days that rose more than 1.37% number at most 1. A'),
        ('checklist', 'max_up_run = 1; up_day_pct_exclusive = 1.37; veto_up_days = 3'),
    )),
    ('quality', 'veto_up_days', 6, (
        ('checklist', '1; up_day_pct_exclusive = 1.0; veto_up_days = 6'),
        ('checklist', 'Vetoes (up_days, not_linear): up_days at 6 or more rising closes in'),
    )),
    ('quality', 'volume_avg_sessions', 53, (
        ('checklist', "leg's and under that of the 53 sessions before the burst."),
        ('checklist', 'least 1.5× the average of the 53 sessions before the burst. At'),
        ('checklist', 'volume_avg_sessions = 53; volume_rank_sessions = 60; a_plus_max_volume_rank ='),
    )),
    ('quality', 'volume_rank_sessions', 63, (
        ('checklist', 'the top 3 of the last 63 sessions.'),
        ('checklist', 'volume_avg_sessions = 50; volume_rank_sessions = 63; a_plus_max_volume_rank = 3; cv_base_sessions_exclusive ='),
    )),
    ('quiet', 'max_abs_pct', 1.37, (
        ('discovery', "day -- the day's change within 1.37% either way -- that passes"),
    )),
    ('record', 'benchmark', 'SPY_qzx', (
        ('scorecard', 'The benchmark SPY_qzx over the same days is'),
    )),
    ('record', 'intraday_fill', 'first_window_minute_v1_qzx', (
        ('fills', "version 1; the record's fill rule first_window_minute_v1_qzx). The earliest minute within 30"),
    )),
    ('record', 'known_fill', 'open_inside_zone_qzx', (
        ('fills', 'the limit: filled at that open (open_inside_zone_qzx). This assumes the buy order'),
    )),
    ('record', 'open_plan_sessions', 8, (
        ('scorecard', 'counted; a plan is followed for 8 sessions.'),
    )),
    ('record', 'scorecard_min_plans', 23, (
        ('scorecard', 'and averages are printed only from 23 settled plans; under that the'),
    )),
    ('record', 'scorecard_sessions', 63, (
        ('scorecard', 'Plans picked in the last 63 sessions are counted; a plan'),
    )),
    ('review_selection', 'feasibility', 'private per-candidate plan before reader and combined allocation_qzx', (
        ('reader', 'per-candidate plan before reader and combined allocation_qzx.'),
    )),
    ('review_selection', 'grade_order', ['A+', 'A', 'B', 'C', 'skip', 'qzx'], (
        ('reader', 'A over B over C over skip over qzx). A candidate is feasible when'),
    )),
    ('review_selection', 'order', 'mechanical_grade,descending_score,ticker_qzx', (
        ('reader', 'before any other, in the order mechanical_grade,descending_score,ticker_qzx (grades ranked A+ over A'),
    )),
    ('review_selection', 'policy', 'account_feasible_first_research_v2_qzx', (
        ('reader', 'account_feasible_first_research_v2_qzx (version 2) chooses which candidates'),
        ('reader', "over B over C over skip). This code does not know that policy, so what made a candidate feasible under it is not listed. In the record's words, feasibility"),
    )),
    ('review_selection', 'ranked_research', 4, (
        ('reader', 'Then at most 2 research reads, 4 by rank and the rest'),
    )),
    ('review_selection', 'research_max', 5, (
        ('reader', 'Then at most 5 research reads, 1 by rank'),
    )),
    ('review_selection', 'research_pool', 'infeasible mechanical pipeline.trade_grades, discovery admitted_qzx', (
        ('reader', 'the pool: infeasible mechanical pipeline.trade_grades, discovery admitted_qzx. A research read cannot produce'),
    )),
    ('review_selection', 'rotation', 'sha256(policy|measured_session|ticker),ticker_qzx', (
        ('reader', 'and the rest by the rotation sha256(policy|measured_session|ticker),ticker_qzx, from the pool: infeasible mechanical'),
    )),
    ('review_selection', 'version', 5, (
        ('reader', 'account_feasible_first_research_v2 (version 5) chooses which candidates the chart'),
    )),
    ('sec_flags', 'forms', ['SC TO-T', 'SC TO-T/A', 'SC 14D9', 'SC 14D9/A', 'DEFM14A', 'DEFM14A/A', 'PREM14A', 'PREM14A/A', 'qzx'], (
        ('events', '14D9, SC 14D9/A, DEFM14A, DEFM14A/A, PREM14A, PREM14A/A, qzx and for current reports carrying'),
    )),
    ('sec_flags', 'items', ['1.01', '2.01', '3.01', '5.01', 'qzx'], (
        ('events', 'the items 1.01, 2.01, 3.01, 5.01, qzx, filed in the last 30'),
    )),
    ('sec_flags', 'max_names', 23, (
        ('events', 'For up to 23 ticketed and listed names (version'),
    )),
    ('sec_flags', 'version', 4, (
        ('events', '20 ticketed and listed names (version 4), the SEC filing list is'),
    )),
    ('sec_flags', 'window_days', 33, (
        ('events', '3.01, 5.01, filed in the last 33 days. A flagged or unknown'),
    )),
    ('ti65', 'long_sessions', 68, (
        ('discovery', 'than 1.05× that of the last 68, that prior volume more than'),
    )),
    ('ti65', 'min_prior_volume_exclusive', 100003, (
        ('discovery', '65, that prior volume more than 100,003 shares.'),
    )),
    ('ti65', 'min_ratio_exclusive', 1.42, (
        ('discovery', 'the last 7 sessions more than 1.42× that of the last 65,'),
    )),
    ('ti65', 'short_sessions', 10, (
        ('discovery', 'the average close of the last 10 sessions more than 1.05× that'),
    )),
    ('timing', 'prepare_before_et', '09:28_qzx', (
        ('when', 'are asked to be ready by 09:28_qzx. An early close moves the'),
    )),
    ('timing', 'regular_close_et', '16:00_qzx', (
        ('when', 'opens at 09:30 and closes at 16:00_qzx New York time; the entry'),
    )),
    ('timing', 'regular_open_et', '09:30_qzx', (
        ('when', 'day itself. The session opens at 09:30_qzx and closes at 16:00 New'),
    )),
    ('universe', 'directory_quote_filter', True, (
        ('universe', "row's own price and volume are a gate."),
    )),
    ('universe', 'max_discovery', 8003, (
        ('universe', 'At most 8,003 stocks are selected.'),
    )),
    ('universe', 'price_exempt', 'seed and explicit_qzx', (
        ('universe', "at least $3.00; exempt: seed and explicit_qzx. The directory row's own price"),
    )),
    ('universe', 'session_min_price', 3.37, (
        ('universe', 'to the cent, is at least $3.37; exempt: seed and explicit. The'),
    )),
    ('watchlist', 'adr_sessions', 23, (
        ('setting-up', 'of the average range of the 23 sessions ending the day before;'),
    )),
    ('watchlist', 'also_n', 13, (
        ('setting-up', 'then the tightest compression. Up to 13 more are shown as also-quiet'),
    )),
    ('watchlist', 'box_max_sessions', 13, (
        ('setting-up', 'the longest run of 3 to 13 sessions ending today whose highs'),
    )),
    ('watchlist', 'box_min_sessions', 6, (
        ('setting-up', 'A box: the longest run of 6 to 10 sessions ending today'),
    )),
    ('watchlist', 'box_spread_adrs', 1.37, (
        ('setting-up', 'ending today whose highs lie within 1.37 times the average range, as'),
    )),
    ('watchlist', 'breakdown_lookback', 13, (
        ('setting-up', 'The breakdown days in the last 13 sessions number at most 1.'),
    )),
    ('watchlist', 'compress_base_sessions', 63, (
        ('setting-up', '7 sessions, over that of the 63 before them, is at most'),
    )),
    ('watchlist', 'compress_recent_sessions', 10, (
        ('setting-up', 'the average range of the last 10 sessions, over that of the'),
    )),
    ('watchlist', 'extension_sessions', 23, (
        ('setting-up', 'is at most 1.1 times its 23-session average.'),
    )),
    ('watchlist', 'max_breakdowns', 4, (
        ('setting-up', 'last 10 sessions number at most 4.'),
    )),
    ('watchlist', 'max_compress', 0.82, (
        ('setting-up', '60 before them, is at most 0.82.'),
    )),
    ('watchlist', 'max_extension', 1.47, (
        ('setting-up', 'The close is at most 1.47 times its 20-session average.'),
    )),
    ('watchlist', 'max_risk_pct', 4.37, (
        ('setting-up', 'of the close) is at most 4.37% above the lowest low of'),
    )),
    ('watchlist', 'max_up_run', 5, (
        ('setting-up', 'row ending today number at most 5.'),
    )),
    ('watchlist', 'min_compress', 0.37, (
        ('setting-up', 'pinned: that compression is at least 0.37. Under it the price is'),
    )),
    ('watchlist', 'min_tight', 6, (
        ('setting-up', 'are all tight, or at least 6 of the last 10 are.'),
    )),
    ('watchlist', 'stop_sessions', 6, (
        ('setting-up', 'the lowest low of the last 6 sessions is listed.'),
    )),
    ('watchlist', 'tight_fraction_exclusive', 0.77, (
        ('setting-up', 'tight when its range is under 0.77 of the average range of'),
    )),
    ('watchlist', 'tight_lookback', 13, (
        ('setting-up', 'at least 3 of the last 13 are. A run of 2'),
    )),
    ('watchlist', 'top_n', 8, (
        ('setting-up', 'The list keeps the top 8: the names whose latest days'),
        ('setting-up', 'Which names: the top 8 of the setting-up list, measured'),
    )),
    ('watchlist', 'trigger_cents', 0.09, (
        ('setting-up', 'box high plus the larger of $0.09 and 0.1% of the close)'),
    )),
    ('watchlist', 'trigger_fraction', 0.071, (
        ('setting-up', 'plus the larger of $0.02 and 7.1% of the close) is at'),
    )),
    ('watchlist', 'tt_sessions', 5, (
        ('setting-up', 'last 10 are. A run of 5 tight days in a row'),
    )),
    ('watchlist', 'ttt_sessions', 6, (
        ('setting-up', 'ending the day before; the last 6 days are all tight, or'),
    )),
    ('watchlist', 'vol_dry_base_sessions', 53, (
        ('setting-up', 'sessions under that of the last 53, those sessions among them --'),
    )),
    ('watchlist', 'vol_dry_recent_sessions', 8, (
        ('setting-up', 'the average volume of the last 8 sessions under that of the'),
    )),
)
#: the archived rules the table leaves out, and the test that holds each: a rule whose value the page
#: reads as a version or a name it must know, or prints in a table cell with no words around it
SPECIAL = {
    'breadth.size_multiplier': 'test_what_each_light_admits_is_the_records_and_the_planners',
    'pipeline.trade_grades': 'test_what_each_light_admits_is_the_records_and_the_planners',
    'pipeline.yellow_grades': 'test_what_each_light_admits_is_the_records_and_the_planners',
    'quality.weight_2': 'test_a_passed_letter_earns_its_weight_and_a_partial_half_of_it',
    'quality.weight_l': 'test_a_passed_letter_earns_its_weight_and_a_partial_half_of_it',
    'quality.weight_y': 'test_a_passed_letter_earns_its_weight_and_a_partial_half_of_it',
    'quality.weight_n': 'test_a_passed_letter_earns_its_weight_and_a_partial_half_of_it',
    'quality.weight_c': 'test_a_passed_letter_earns_its_weight_and_a_partial_half_of_it',
    'quality.weight_h': 'test_a_passed_letter_earns_its_weight_and_a_partial_half_of_it',
    'provenance.quality_gate_cap': 'test_the_bands_and_the_gate_letters_are_the_records_and_grade_as_the_checklist_does',
    'candidate_checks.roles': 'test_the_candidate_checks_take_their_names_in_the_records_order_of_roles',
    'funnel.version': 'test_the_gates_name_their_stages_under_the_funnel_version_the_record_archived',
    'go_live.version': 'test_the_go_live_gate_is_read_under_the_version_the_record_archived',
    'pipeline.reads_version': 'test_the_reads_causes_are_the_archived_versions',
    'plan.burst_trigger_rule': 'test_the_buy_stop_rule_is_the_one_the_record_was_made_under',
    'plan.limit_rule': 'test_the_limit_rule_is_the_one_the_record_archived',
    'event_risk.registry': 'test_the_registry_table_is_the_records_own_registry',
    'cross_check.block_rule': 'test_the_cross_check_blocks_only_on_a_contradiction_and_reads_each_record_under_its_version',
}


def _read_and_archived(data: dict) -> set[str]:
    _, r = sp.render(data)
    return r.read & sp.archived_keys(r)


def test_the_table_and_the_special_cases_cover_every_archived_rule_the_page_reads():
    table = {f"{family}.{key}" for family, key, _, _ in KEY_SENTENCES}
    assert len(table) == len(KEY_SENTENCES) and not table & set(SPECIAL)
    assert table | set(SPECIAL) == _read_and_archived(FULL)
    for name, held_by in SPECIAL.items():
        assert callable(globals().get(held_by)), (name, held_by)


@pytest.mark.parametrize("family, key, value, phrases", KEY_SENTENCES, ids=[f"{f}.{k}" for f, k, _, _ in KEY_SENTENCES])
def test_an_archived_rule_prints_in_its_own_sentences_and_moves_them(family, key, value, phrases):
    """The record's value is what prints, in the sentence the rule belongs to: with another value in the
    record, each of the rule's sentences carries it, where no line of that section did before."""
    assert phrases and type(value) is type(FULL["rules"][family][key]) and value != FULL["rules"][family][key]
    anchors = sorted({anchor for anchor, _ in phrases})
    before = {anchor: lines_of(FULL, anchor) for anchor in anchors}
    with edited(FULL, ("rules", family, key), value):
        after = {anchor: lines_of(FULL, anchor) for anchor in anchors}
        moved = [name for name, _, _ in sp.render(FULL)[1].differ]
        note = sources_text(FULL)
    for anchor, phrase in phrases:
        assert any(phrase in ln for ln in after[anchor]), (anchor, phrase)
        assert not any(phrase in ln for ln in before[anchor]), (anchor, phrase)
    # and the code's own value, now another, is named beside it as moved -- never printed in its place
    name = f"{family}.{key}"
    if name in sp.NOT_COMPARED:
        assert name not in moved and f"{name} (record " not in note
    else:
        assert moved == [name] and f"{name} (record " in note and "The code has moved since this record." in note


def test_no_archived_rule_is_left_unread_and_unnamed():
    """A rule the record archives is read by a sentence, or named as one the page leaves out and why;
    one a section stopped reading -- printing the code's constant in its place -- is named here."""
    for data in NAMED.values():
        _, r = sp.render(data)
        assert sp.unread_keys(r) == set()
        assert "Archived by this record and stated by no rule above" not in sources_text(data)
    assert not set(sp.OMITTED) & _read_and_archived(FULL)
    with edited(FULL, ("rules", "plan", "a_rule_added_later"), 7):
        assert "Archived by this record and stated by no rule above: plan.a_rule_added_later." in sources_text(FULL)


# ------------- what the record does not archive: the code's, marked, or said not to have existed ----
FROM_CODE = " (the code's; this record archived none)"
CLOSING_ALL = "Every rule above is the rule this record archived in its rules, which is what its tickets were made under."
CLOSING_SOME = ("Each rule above is the rule this record archived in its rules, which is what its tickets were made "
                "under, except the values marked as the code's where they are printed: this record archives none of "
                "those, and they are listed below.")


def from_code_list(note: str) -> list[str]:
    found = re.search(r"Read from the code because this record archives no such rule, and marked where each is "
                      r"printed: ([^ ]+(?:, [^ ]+)*)\.", note)
    return found.group(1).split(", ") if found else []


def absent_list(note: str) -> list[str]:
    found = re.search(r"Not archived by this record, and said where each would stand not to have existed when it "
                      r"was made: ([^ ]+(?:, [^ ]+)*)\.", note)
    return found.group(1).split(", ") if found else []


def test_the_closing_sentence_claims_every_rule_only_when_nothing_was_read_from_the_code():
    assert sp.FROM_CODE == FROM_CODE
    for data in NAMED.values():
        note = sources_text(data)
        assert note.startswith(CLOSING_ALL) and FROM_CODE not in rules_above(data) and from_code_list(note) == []
    with edited(FULL, ("rules", "plan", "max_stop_pct")):
        note = sources_text(FULL)
        assert note.startswith(CLOSING_SOME) and CLOSING_ALL not in note
        assert from_code_list(note) == ["plan.max_stop_pct"]
    # the same for a whole family the page fills from the code
    with edited(FULL, ("rules", "dollar")):
        note = sources_text(FULL)
        assert note.startswith(CLOSING_SOME) and from_code_list(note) == ["dollar.min_move", "dollar.min_volume_exclusive"]


def test_a_rule_read_from_the_code_prints_the_codes_value_marked_in_each_of_its_sentences(monkeypatch):
    monkeypatch.setattr(plan, "MAX_STOP_PCT", 4.75)
    with edited(FULL, ("rules", "plan", "max_stop_pct")):
        marked = f"4.75%{FROM_CODE}"
        assert f"which the stop is still within {marked} of the limit." in line(FULL, "ticket", "Limit (")
        assert f"under the buy stop and within {marked} of the limit" in line(FULL, "ticket", "Stop:")
        assert f"a stop more than {marked} under the limit withholds the ticket" in line(FULL, "setting-up", "Stop:")
        assert f"and {marked} under the limit." in line(FULL, "size", "Every burst ticket takes")
    # with the rule archived the code's value prints nowhere: the record's does, and the code's is named as moved
    above = rules_above(FULL)
    assert "4.75" not in above and FROM_CODE not in above
    assert f"plan.max_stop_pct (record {json.dumps(FULL['rules']['plan']['max_stop_pct'])}, code 4.75)" in sources_text(FULL)


@pytest.mark.parametrize("family, key, value, phrases", KEY_SENTENCES, ids=[f"{f}.{k}" for f, k, _, _ in KEY_SENTENCES])
def test_a_rule_the_record_does_not_archive_is_marked_as_the_codes_or_said_absent_never_printed_bare(
        family, key, value, phrases):
    name = f"{family}.{key}"
    anchors = sorted({anchor for anchor, _ in phrases})
    before = {anchor: lines_of(FULL, anchor) for anchor in anchors}
    with edited(FULL, ("rules", family, key)):
        _, r = sp.render(FULL)
        above, note = rules_above(FULL), sources_text(FULL)
        after = {anchor: lines_of(FULL, anchor) for anchor in anchors}
    assert not (name in r.from_code and name in r.absent)
    for anchor in anchors:
        assert after[anchor] != before[anchor], f"{name} is not archived and {anchor} still reads as if it were"
    if name in r.from_code:
        # the code's value, marked where it prints, listed, and the closing claim withdrawn
        assert r.from_code == [name] == from_code_list(note) and note.startswith(CLOSING_SOME)
        for anchor in anchors:
            marks = sum(ln.count(FROM_CODE) for ln in after[anchor])
            assert marks >= sum(1 for a, _ in phrases if a == anchor), (name, anchor, marks)
    else:
        # nothing of the code's stands in its place: the line says the rule did not exist, or the page's own
        # word for a value the record does not carry
        assert r.from_code == [] and FROM_CODE not in above and note.startswith(CLOSING_ALL)
        if name in r.absent:
            assert f"This record's rules archive no {name}:" in above and name in absent_list(note)
            assert "did not exist when it was made." in above
        else:
            changed = [ln for anchor in anchors for ln in after[anchor] if ln not in before[anchor]]
            assert changed and all(re.search(r"not recorded|unrecorded|archive no|cannot read|not stated here|"
                                             r"the rules archive no|does not implement|does not know", ln) for ln in changed), changed


#: what the page says when a whole family is gone from the rules: the names it says did not exist when the
#: record was made (the family, or the keys of it whose rule arrived later). A family not listed here has
#: always been archived, so every rule of it the page prints is then the code's, marked.
FAMILY_ABSENT = {
    "admission": ["admission"], "calendar": ["calendar"], "candidate_checks": ["candidate_checks"],
    "cross_check": ["cross_check"], "earnings_risk": ["earnings_risk"], "event_risk": ["event_risk"],
    "funnel": ["funnel"], "go_live": ["go_live"], "inputs": ["inputs"], "intraday": ["intraday"],
    "review_selection": ["review_selection"], "sec_flags": ["sec_flags"], "timing": ["timing"],
    "universe": ["universe"],
    "grading": ["grading.discovery_version", "grading.reader_authority_version"],
    "pipeline": ["pipeline.delivery_primary_et", "pipeline.stale_tolerance_fraction", "pipeline.seed_stale_version",
                 "pipeline.reader_policy", "pipeline.reader_refusal_fraction"],
    "plan": ["plan.limit_rule", "plan.allocation_policy"],
    "record": ["record.intraday_fill"],
}


@pytest.mark.parametrize("family", sorted(FULL["rules"]))
def test_a_family_the_record_does_not_archive_is_marked_or_said_absent_and_never_filled_in_silently(family):
    read_before = {name for name in _read_and_archived(FULL) if name.split(".")[0] == family}
    with edited(FULL, ("rules", family)):
        _, r = sp.render(FULL)
        above, note = rules_above(FULL), sources_text(FULL)
    mine = [name for name in r.absent if name.split(".")[0] == family]
    assert sorted(mine) == sorted(FAMILY_ABSENT.get(family, [])), mine
    assert [name for name in r.absent if name.split(".")[0] != family] == []
    for name in mine:
        words = f"{name} family" if "." not in name else name
        assert f"This record's rules archive no {words}:" in above and name in absent_list(note)
    # a family said absent as a whole is never filled from the code
    if family in mine:
        assert r.from_code == [] and FROM_CODE not in above
    else:
        # every rule of it the page still reads is the code's, marked and listed
        still = sorted(name for name in read_before if name in r.read and name not in mine)
        assert sorted(r.from_code) == sorted(name for name in still if name in r.from_code)
        assert set(r.from_code) <= read_before and (FROM_CODE in above) == bool(r.from_code)
        assert from_code_list(note) == r.from_code
        if not mine:
            assert sorted(r.from_code) == sorted(read_before), sorted(read_before - set(r.from_code))


def test_a_code_constant_that_moved_since_the_record_is_named_and_never_printed_as_the_records(monkeypatch):
    monkeypatch.setattr(quality, "MIN_ER", 0.45)
    monkeypatch.setattr(sp, "_CODE_RULES", {})
    archived = FULL["rules"]["quality"]["min_er"]
    above, note = rules_above(FULL), sources_text(FULL)
    assert f"is at least {archived:g}, or the fit" in above and "0.45" not in above
    assert f"quality.min_er (record {archived}, code 0.45)" in note and "The code has moved since this record." in note
    # a value read by Rules.rule() -- the record's alone -- is compared with what the code archives now
    monkeypatch.setattr(sp, "_CODE_RULES", {"cross_check": {"price_pct": 0.9}})
    assert f"cross_check.price_pct (record {FULL['rules']['cross_check']['price_pct']}, code 0.9)" in sources_text(FULL)


def test_the_code_has_moved_note_writes_values_as_json_does():
    with edits(FULL, (("rules", "burst", "volume_above_prior"), False), (("rules", "burst", "min_volume"), None)):
        note = sources_text(FULL)
    assert "burst.volume_above_prior (record false, code true)" in note
    assert "burst.min_volume (record null, code 100000)" in note
    assert python_words(note, FULL) == []


def test_a_registry_review_alone_moves_nothing_on_the_page(monkeypatch, tmp_path):
    """The event registry is data, not a rule: a review of it changes the code's archived copy and its digest
    (CI forces one every week or two), and the page -- which prints what the RECORD archived of the registry --
    is byte for byte what it was, so ``--check`` stays current."""
    registry = json.loads(event_risk.REGISTRY_PATH.read_text())
    reviewed = copy.deepcopy(registry)
    reviewed["reviewed_on"] = "2031-01-02"
    reviewed["events"][0]["review_due"] = "2031-02-03"
    path = tmp_path / "event-risk.json"
    path.write_text(json.dumps(reviewed))
    assert reviewed != registry and json.loads(path.read_text())["events"][0]["review_due"] == "2031-02-03"
    raw = json.dumps(FULL, separators=(",", ":")).encode()
    before = sp.build(raw)
    assert FULL["rules"]["event_risk"]["registry"]["reviewed_on"] != "2031-01-02"
    moved = {**event_risk.RULES, "event_risk.registry": reviewed,
             "event_risk.registry_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    monkeypatch.setattr(event_risk, "RULES", moved)
    monkeypatch.setattr(sp, "_CODE_RULES", {})
    assert sp._code_rules()["event_risk"]["registry"]["reviewed_on"] == "2031-01-02"
    assert sp.build(raw) == before
    # the page still prints the record's registry, and a registry the RECORD archives differently does move it
    with edited(FULL, ("rules", "event_risk", "registry", "reviewed_on"), "2031-01-02"):
        assert sp.build(json.dumps(FULL, separators=(",", ":")).encode()) != before
        assert "was reviewed on 2031-01-02" in section_text(FULL, "events")
    # and it is the named exception that does it: with the registry compared like a rule, the review moves the page
    assert sp.NOT_COMPARED == ("event_risk.registry", "event_risk.registry_sha256")
    monkeypatch.setattr(sp, "NOT_COMPARED", ())
    after = sp.build(raw)
    assert after != before and "event_risk.registry_sha256 (record " in text_of(after)


def test_the_nightly_universe_identity_is_read_by_no_rule_and_compared_with_nothing():
    """The other archived value that moves every night: it is named as left out, and no night's identity
    moves the page."""
    assert "universe.identity" in sp.OMITTED
    raw = sp.render(FULL)[0]
    with edited(FULL, ("rules", "universe", "identity"), "0" * 64):
        assert sp.render(FULL)[0] == raw


# --------------------------------------------- the versions the record archived ----
PUBLICATIONS = (
    "7380a97605c7f16eb902421486c491a95b957cd7",   # 11 Sep 2026: the first real record
    "43dcb8d7c6eb0d63c1825198aa161fc4d4caec80",   # 9 Oct 2026
    "a0d9172e0a1a8077f0fc954349fe99c713d5feae",   # 4 Nov 2026
    "35dc2cc087e67802e9b49dcc3666b4235b9f3db8",   # 18 Nov 2026
    "f969d2f7cdbb8a613bae0d2ad3d22e3a34eb5979",   # 20 Nov 2026: the go-live gate's version 1
    "1ef7d0844d4893b18f788b99e722e4be4f84d5c0",   # 25 Nov 2026: the gate's version 2, and the candidate checks
)
FIRST, GATE_V1, GATE_V2 = PUBLICATIONS[0], PUBLICATIONS[4], PUBLICATIONS[5]


@pytest.fixture(scope="module")
def publications():
    """Real records, read from git by whole object id. A shallow checkout -- CI's -- carries only its tip, so
    the named commits are fetched, exactly those and once; when they cannot be had the test fails with the
    reason, and is never skipped."""
    def present(c):
        return subprocess.run(["git", "cat-file", "-e", f"{c}^{{commit}}"], cwd=ROOT, capture_output=True).returncode == 0
    missing = [c for c in PUBLICATIONS if not present(c)]
    if missing:
        done = subprocess.run(["git", "fetch", "--quiet", "--no-tags", "--depth=1", "origin", *missing],
                              cwd=ROOT, capture_output=True, text=True)
        assert done.returncode == 0 and all(present(c) for c in missing), \
            f"{len(missing)} publications are not in this checkout and could not be fetched: {done.stderr.strip()}"
    return {c: json.loads(subprocess.check_output(["git", "show", f"{c}:docs/data.json"], cwd=ROOT))
            for c in PUBLICATIONS}


def test_the_publications_are_named_by_whole_object_id():
    assert all(re.fullmatch(r"[0-9a-f]{40}", c) for c in PUBLICATIONS) and len(set(PUBLICATIONS)) == len(PUBLICATIONS)


@pytest.mark.parametrize("commit", PUBLICATIONS, ids=[c[:8] for c in PUBLICATIONS])
def test_over_a_real_publication_nothing_is_passed_off_as_that_records_rule(publications, commit):
    data = publications[commit]
    body, r = sp.render(data)
    above, note = rules_above(data), sources_text(data)
    assert python_words(text_of(body), data) == [] and "{" not in above and "}" not in above
    # what the record never archived is said so where it would stand, and none of it is filled from the code
    assert absent_list(note) == r.absent
    for name in r.absent:
        words = f"{name} family" if "." not in name else name
        assert f"This record's rules archive no {words}:" in above
        assert not [k for k in r.from_code if k == name or k.startswith(f"{name}.")]
    # what was read from the code is marked where it prints, and the closing claim is made only without any
    assert from_code_list(note) == r.from_code and (FROM_CODE in above) == bool(r.from_code)
    assert note.startswith(CLOSING_SOME if r.from_code else CLOSING_ALL)
    # a rule that record archived and this code no longer states is named, never dropped
    left_out = re.search(r"Archived by this record and stated by no rule above: (.+?)\.(?: |$)", note)
    assert sorted(sp.unread_keys(r)) == (left_out.group(1).split(", ") if left_out else [])


def test_the_first_real_record_is_read_under_what_it_archived(publications):
    """11 September 2026: no admission, no accepted-review requirement, no registry, no funnel, no stale
    tolerance, the limit at the outer line, the buy stop at the close, no gate to go live by."""
    data = publications[FIRST]
    assert not set(data["rules"]) & {"admission", "event_risk", "funnel", "go_live", "review_selection"}
    gates = items(data, "gates")
    assert gates[2] == ("This record's rules archive no admission family: the discovery admission did not exist "
                        "when it was made. It was no gate for this record.")
    assert gates[3].endswith("the accepted-review requirement did not exist when it was made. It was no gate for "
                             "this record.")
    assert gates[5] == "Its risk budget buys a whole share at the limit; the ticket rule sizes the ticket as it writes it."
    assert gates[6].endswith("the event registry did not exist when it was made. It was no gate for this record.")
    # the budget is not called no gate: that record's own code had one, which this code does not state
    assert gates[7] == ("This record's rules archive no plan.allocation_policy: the allocation that bursts and "
                        "setting-up tickets share did not exist when it was made. The model budget that record's "
                        "own code applied in its place is not stated here.")
    assert line(data, "ticket", "Buy stop (").endswith("the rule this record was made under): the burst close itself.")
    assert line(data, "ticket", "Limit:") == (
        "Limit: This record's rules archive no plan.limit_rule: the limit set from the stop did not exist when it "
        f"was made. The limit was the outer extension line itself: the close plus {data['rules']['plan']['entry_above_pct']:g}%.")
    assert "A night with any stock's bars ending early was degraded." in section_text(data, "coverage")
    assert "this record's rules archive no gate this code can read" in section_text(data, "go-live")


def test_the_buy_stop_rule_is_the_one_the_record_was_made_under():
    close = 50.0
    cents, fraction = FULL["rules"]["plan"]["trigger_cents"], FULL["rules"]["plan"]["trigger_fraction"]
    assert FULL["rules"]["plan"]["burst_trigger_rule"] == plan.BURST_TRIGGER_RULE == "close_plus_cushion"
    assert line(FULL, "ticket", "Buy stop (") == (
        f"Buy stop (close_plus_cushion, the rule this record was made under): the burst close plus the larger of "
        f"${cents:,.2f} and {fraction * 100:g}% of the close.")
    assert plan.burst_trigger(close, "close_plus_cushion") == round(close + max(cents, close * fraction), 2) > close
    assert "the buy stop a cushion over the burst close" in table(FULL, "whose", "Whose each part is")[0][1]
    for change in ((("rules", "plan", "burst_trigger_rule"), "close"), (("rules", "plan", "burst_trigger_rule"),)):
        with edited(FULL, *change):
            assert plan.archived_burst_trigger_rule(FULL["rules"]) == plan.LEGACY_BURST_TRIGGER_RULE == "close"
            assert line(FULL, "ticket", "Buy stop (") == (
                "Buy stop (close, the rule this record was made under): the burst close itself.")
            whose = table(FULL, "whose", "Whose each part is")[0][1]
            assert "the buy stop at the burst close itself" in whose and "cushion" not in whose
            assert "plan.burst_trigger_rule (record close, code close_plus_cushion)" in sources_text(FULL)
    assert plan.burst_trigger(close, "close") == close
    # a rule this code does not implement is named as the record wrote it, and never read as one it knows
    with edited(FULL, ("rules", "plan", "burst_trigger_rule"), "close_minus_a_cent"):
        with pytest.raises(ValueError):
            plan.archived_burst_trigger_rule(FULL["rules"])
        bought = line(FULL, "ticket", "Buy stop (")
        assert bought == ("Buy stop (close_minus_a_cent, the rule this record was made under): not stated here: this "
                          "code does not implement the rule this record archives.")
        assert "the buy stop under a rule this code does not implement" in table(FULL, "whose", "Whose each part is")[0][1]


def _burst(close=100.0, low=97.0, high=100.5, **more):
    account = plan.Account(equity=30000, risk_pct=0.5, max_position_pct=25, max_open_positions=4)
    return plan.burst_plan(ticker="T", close=close, low=low, high=high, open_=low, prev_close=close / 1.05,
                           gain_pct=5.0, account=account, trigger_rule=plan.BURST_TRIGGER_RULE, **more)


def test_the_limit_rule_is_the_one_the_record_archived():
    rules = FULL["rules"]["plan"]
    assert rules["limit_rule"] == plan.LIMIT_RULE == "stop_constrained"
    above, max_stop = rules["entry_above_pct"], rules["max_stop_pct"]
    assert line(FULL, "ticket", "Limit (") == (
        f"Limit (stop_constrained): the close plus {above:g}% (the outer extension line), narrowed to the highest "
        f"price at which the stop is still within {max_stop:g}% of the limit.")
    # the code: a stop near the close leaves the limit at the outer line, a stop further off narrows it to the
    # highest price that keeps the stop inside his line
    near, far = _burst(low=99.9), _burst(low=97.0)
    assert near["limit"] == near["day2_spent_above"] == round(100.0 * (1 + above / 100), 2)
    assert far["limit"] < far["day2_spent_above"] and far["limit_basis"] == "stop_line"
    assert (far["limit"] - far["stop"]) / far["limit"] * 100 <= max_stop < (far["limit"] + 0.01 - far["stop"]) / (far["limit"] + 0.01) * 100
    assert "the limit set from the stop" in table(FULL, "whose", "Whose each part is")[0][1]
    assert any(i.startswith("Every burst ticket takes the stop-risk multiplier") for i in items(FULL, "size"))
    with edited(FULL, ("rules", "plan", "limit_rule")):
        assert line(FULL, "ticket", "Limit:") == (
            "Limit: This record's rules archive no plan.limit_rule: the limit set from the stop did not exist when it "
            f"was made. The limit was the outer extension line itself: the close plus {above:g}%.")
        assert "the limit at the outer extension line" in table(FULL, "whose", "Whose each part is")[0][1]
        # with the limit at the outer line a stop need not be past the ideal line: no such bullet is printed
        assert not any("stop-risk multiplier: its limit is set from its stop" in i for i in items(FULL, "size"))
    with edited(FULL, ("rules", "plan", "limit_rule"), "limit_at_the_moon"):
        assert line(FULL, "ticket", "Limit (") == ("Limit (limit_at_the_moon): not stated here: this code does not "
                                                   "implement the limit rule this record archives.")
        assert "the limit under a rule this code does not implement" in table(FULL, "whose", "Whose each part is")[0][1]


PAPER = ("This code reads a go-live gate as live only under version {code} (orders.live_ready()); this record's rules "
         "archive {theirs}, so an orders.json made from this record is paper whatever its conditions read.")


def _conditions(data: dict, opens: str) -> list[str]:
    """The keys of the conditions listed under the paragraph that opens with ``opens``."""
    markup = section_html(data, "go-live")
    listed = re.search(r"<ul>(.*?)</ul>", markup[markup.index(opens):], re.S).group(1)
    return [text_of(li).split(":")[0] for li in re.findall(r"<li>(.*?)</li>", listed, re.S)]


def test_the_go_live_gate_is_read_under_the_version_the_record_archived(publications):
    code = go_live.VERSION
    # the record's own version is the code's: its conditions are the gate's, and until they hold the file is paper
    for data in (FULL, publications[GATE_V2]):
        assert go_live.archived_version(data["rules"]) == code
        text = section_text(data, "go-live")
        assert text.startswith(f"Whether an execution agent may treat orders.json as live rather than paper (version "
                               f"{code}). It is true only when every condition holds:")
        assert _conditions(data, "It is true only when every condition holds") == list(go_live.CRITERIA_BY_VERSION[code])
        assert "Until it is true, orders.json is paper only." in text and "This code reads a go-live gate" not in text
        assert "This code reads a go-live gate" not in section_text(data, "handoff")
        assert "No outcome is a condition: not a settled-plan count, a win rate, an expectancy or a study." in text
    # an older version: its conditions are listed as the record's, the code's own beside them and named as the
    # code's, and both sections say the file this code would write from that record is paper
    old = publications[GATE_V1]
    theirs = go_live.archived_version(old["rules"])
    assert theirs == 1 != code
    text, paper = section_text(old, "go-live"), PAPER.format(code=code, theirs=f"version {theirs}")
    assert text.startswith("Whether an execution agent may treat orders.json as live rather than paper (version 1). "
                           "The gate this record's rules archive read true only when every condition held:")
    assert _conditions(old, "The gate this record") == list(go_live.CRITERIA_BY_VERSION[theirs])
    assert "This version also asked about outcomes: a settled-plan count and the committed ablation." in text
    # each of that version's own conditions with the record's own number, in its own place
    theirs_rules = old["rules"]["go_live"]
    assert theirs_rules["min_settled_forward"] != theirs_rules["on_time_sessions"]
    listed = items(old, "go-live")
    assert listed.count(f"settled_forward_plans: at least {theirs_rules['min_settled_forward']} model plans settled, "
                        "each picked since the archived rules last changed, from a forward publication.") == 1
    assert listed.count("ablation_report: the pre-registered ablation's results are committed under the committed "
                        "spec they name.") == 1
    assert [ln for ln in listed if ln.startswith("on_time_sessions: the ")][0].startswith(
        f"on_time_sessions: the {theirs_rules['on_time_sessions']} sessions up to the session before tonight's")
    assert paper + " The code's own gate, named as the code's and not this record's, holds these conditions:" in text
    assert _conditions(old, "This code reads a go-live gate") == list(go_live.CRITERIA_BY_VERSION[code])
    assert "No outcome is among the code's conditions: not a settled-plan count, a win rate, an expectancy or a study." in text
    assert "Until it is true, orders.json is paper only." not in text
    assert paper in section_text(old, "handoff")
    # the code agrees: with every one of that record's conditions met, the file is still paper
    met = copy.deepcopy(old)
    for criterion in met["run"]["go_live"]["criteria"]:
        criterion["met"] = True
    met["run"]["go_live"].update(ready=True, reasons=[])
    assert orders.live_ready(met)["value"] is False and orders.live_ready(old)["value"] is False
    # a version this code cannot read lists nothing as the record's; no gate at all says it did not exist
    with edited(FULL, ("rules", "go_live", "version"), code + 3):
        text = section_text(FULL, "go-live")
        assert f"This record archives go-live version {code + 3}, which this code cannot read: no condition of it is listed." in text
        assert PAPER.format(code=code, theirs=f"version {code + 3}") in text
        assert PAPER.format(code=code, theirs=f"version {code + 3}") in section_text(FULL, "handoff")
        assert orders.live_ready(FULL)["value"] is False
    with edited(FULL, ("rules", "go_live")):
        text = section_text(FULL, "go-live")
        assert text.startswith("This record's rules archive no go_live family: the go-live gate did not exist when it was made.")
        assert PAPER.format(code=code, theirs="no gate this code can read") in text
        assert PAPER.format(code=code, theirs="no gate this code can read") in section_text(FULL, "handoff")
        assert orders.live_ready(FULL)["value"] is False


def test_a_gate_whose_conditions_all_hold_reads_live_only_under_the_codes_version():
    """What "it is true only when every condition holds" and "until it is true, paper" rest on: the code makes
    the file live exactly when a gate of its own version says every one of its conditions holds."""
    from tests.test_go_live import _live, _unmet
    assert orders.live_ready(FULL)["value"] is False
    assert orders.live_ready(_live(copy.deepcopy(FULL)))["value"] is True
    for key in go_live.CRITERIA:
        short = orders.live_ready(_unmet(_live(copy.deepcopy(FULL)), key))
        assert short["value"] is False and short["reasons"] == [key]


def test_the_reads_causes_are_the_archived_versions():
    for version, causes in reader_coverage.FAILURES_BY_VERSION.items():
        with edited(FULL, ("rules", "pipeline", "reads_version"), version):
            said = line(FULL, "reader", "The night's reads (")
        assert said == (f"The night's reads (version {version}) count a name without an accepted reading by its cause: "
                        + ", ".join(causes) + ".")
        # the code counts by exactly those words under that version
        block = reader_coverage.reads([], admitted_grades=("A+",), refusal_fraction=0.25, version=version)
        assert tuple(block["causes"]) == causes and block["version"] == version
    unknown = max(reader_coverage.FAILURES_BY_VERSION) + 3
    with edited(FULL, ("rules", "pipeline", "reads_version"), unknown):
        assert line(FULL, "reader", "This record's reads are of version") == (
            f"This record's reads are of version {unknown}, which this code cannot read: no cause is listed.")
    # rules that archive no reads version: the block's own version says which causes it counted
    own = FULL["run"]["reads"]["version"]
    with edited(FULL, ("rules", "pipeline", "reads_version")):
        assert line(FULL, "reader", "The night's reads (") == (
            f"The night's reads (the rules archive no reads version; this record's own block is version {own}) count "
            "a name without an accepted reading by its cause: "
            + ", ".join(reader_coverage.FAILURES_BY_VERSION[own]) + ".")


def test_the_stale_tolerance_is_stated_under_the_version_the_record_archived():
    rules = FULL["rules"]["pipeline"]
    version, first_from = rules["input_tolerance_version"], inputs.FIRST_SESSIONS_VERSION
    said = line(FULL, "coverage", "Status only, never a gate:")
    first_words = ("A stock whose request window holds no bar before the signal session is counted beside that tail "
                   "against the same limit.")
    assert version >= first_from and first_words in said and f"(tolerance version {version})" in said
    with edited(FULL, ("rules", "pipeline", "input_tolerance_version"), first_from - 1):
        older = line(FULL, "coverage", "Status only, never a gate:")
        assert first_words not in older and f"(tolerance version {first_from - 1})" in older
    # before the longer bound: a stale frame one session behind, and no bound to print
    with edited(FULL, ("rules", "pipeline", "stale_sessions_max")):
        first = line(FULL, "coverage", "Status only, never a gate:")
        assert ("each ends on the session before the signal session (This record's rules archive no "
                "pipeline.stale_sessions_max: a longer bound did not exist when it was made.)") in first
        assert "reads the session it missed again." in first and "the newest" not in first
    with edited(FULL, ("rules", "pipeline", "stale_tolerance_fraction")):
        assert line(FULL, "coverage", "This record's rules archive no pipeline.stale_tolerance_fraction") == (
            "This record's rules archive no pipeline.stale_tolerance_fraction: the stale tolerance did not exist when "
            "it was made. A night with any stock's bars ending early was degraded.")
        assert "Status only, never a gate" not in section_text(FULL, "coverage")
    with edited(FULL, ("rules", "pipeline", "input_tolerance_version")):
        own = FULL["run"]["input_tolerance"]["version"]
        assert f"(the rules archive no tolerance version; this record's own block is version {own})" in line(
            FULL, "coverage", "Status only, never a gate:")


def test_the_earnings_warning_lists_current_reports_only_under_rules_that_archive_them():
    current = ("current_report_forms", "recent_report_days", "max_current_reports", "material_items")
    assert set(current) <= {k.split(".", 1)[1] for k in earnings_risk.RULES}
    said = line(FULL, "events", "Each ticket carries an earnings warning")
    assert "It also lists the issuer's current reports (" in said and "holds the ticket for a person's review" in said
    with edits(FULL, *((("rules", "earnings_risk", key),) for key in current)):
        older = line(FULL, "events", "Each ticket carries an earnings warning")
        assert "It also lists the issuer's current reports" not in older and "material item" not in older.replace(
            "earnings_risk.material_items", "")
        assert ("This record's rules archive no earnings_risk.material_items: the reading of each ticket's recent "
                "current reports did not exist when it was made.") in older
        assert older.startswith("Each ticket carries an earnings warning (")


def test_the_feasible_conditions_are_the_archived_policys_own(publications):
    """The review selection's first policy had no discovery admission to ask; the page lists what a candidate
    needed under the policy the record archived, and the code agrees for a name the admission stops."""
    v1, v2 = review_selection.POLICY_V1, review_selection.POLICY
    assert FULL["rules"]["review_selection"]["policy"] == v2
    route = sp.FEASIBLE_WORDS[review_selection.ROUTE_BLOCKER]
    assert route == "the discovery admission admits it" and route in line(FULL, "reader", "The feasible candidates")
    stopped = {"ticker": "T", "grade_mechanical": "A+", "vetoes": [], "admission": {"admitted": False},
               "plan": {"eligible": True, "shares": 5, "action": "buy", "event_risk": {"blocked": False}}}
    assert review_selection.ROUTE_BLOCKER in review_selection.blockers(stopped, ("A+", "A"), policy=v2)
    assert review_selection.ROUTE_BLOCKER not in review_selection.blockers(stopped, ("A+", "A"), policy=v1)
    older = publications[PUBLICATIONS[1]]
    assert older["rules"]["review_selection"]["policy"] == v1
    said = line(older, "reader", "The feasible candidates")
    assert route not in said
    for blocker in review_selection.BLOCKERS_BY_POLICY[v1]:
        assert sp.FEASIBLE_WORDS[blocker] in said
    with edited(FULL, ("rules", "review_selection", "policy"), "another_policy"):
        said = line(FULL, "reader", "The feasible candidates")
        assert ("This code does not know that policy, so what made a candidate feasible under it is not listed."
                in said) and route not in said


def test_the_gates_name_their_stages_under_the_funnel_version_the_record_archived():
    labels = FULL["funnel"]["labels"]
    for version, stages in funnel_rules.REACTION_STAGES_BY_VERSION.items():
        with edited(FULL, ("rules", "funnel", "version"), version):
            named = [gate.split("The funnel names a candidate stopped here: ")[1] if "The funnel names" in gate else ""
                     for gate in items(FULL, "gates")[:len(sp.GATES)]]
        want = ["; ".join(labels[s] for s in shown if s in stages and s in labels) for _, _, _, _, shown in sp.GATES]
        assert named == [w + "." if w else "" for w in want]
        for newer in (s for s in funnel_rules.REACTION_STAGES if s not in stages):
            assert not any(labels[newer] in gate for gate in named), (version, newer)
    assert set(funnel_rules.REACTION_STAGES_BY_VERSION[1]) < set(funnel_rules.REACTION_STAGES_BY_VERSION[funnel_rules.VERSION])
    unknown = max(funnel_rules.REACTION_STAGES_BY_VERSION) + 3
    with edited(FULL, ("rules", "funnel", "version"), unknown):
        text = section_text(FULL, "gates")
        assert "This record's funnel is of a version this code cannot read. No stage names are printed beside the gates." in text
        assert "The funnel names a candidate stopped here" not in text
    with edited(FULL, ("rules", "funnel")):
        text = section_text(FULL, "gates")
        assert ("This record's rules archive no funnel family: the candidate funnel did not exist when it was made. "
                "No stage names are printed beside the gates.") in text
        assert "The funnel names a candidate stopped here" not in text


# ------------------------------------------------------- whose each part is ----
NUMBER_NAMES = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}
CLASS_LIST = r"(?:PRIMARY|LATER BONDE|B\*|V|SECONDARY|DERIVED|P|R)"
CLASS_NOTE = re.compile(rf" \(({CLASS_LIST}(?:, {CLASS_LIST})*)\)")


def sheet_table(heading: str) -> list[list[str]]:
    """The rows of the first table under a heading of the rule sheet, cells as written."""
    part = SHEET.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
    rows = [ln for ln in part.splitlines() if ln.startswith("| ")]
    return [[c.strip() for c in ln.strip("|").split(" | ")] for ln in rows[1:]]


def test_the_whose_table_and_the_classes_say_what_the_rule_sheet_says():
    """The rule sheet is where the project says whose each part is. The page says the same, cell for
    cell: the sheet's sentence with its class notes lifted into the page's third column, the day
    numbers and the letter count it spells out printed from the record's rules, and one date left out."""
    rules = FULL["rules"]
    entry_day, trail_day = rules["plan"]["entry_day"], rules["plan"]["trail_from_day"]
    gate_letters = rules["provenance"]["quality_gate_letters"]
    spelled = [(f"day {NUMBER_NAMES[entry_day]}", f"day {entry_day}"), (f"day {NUMBER_NAMES[trail_day]}", f"day {trail_day}"),
               (f"{NUMBER_NAMES[len(gate_letters)]} letters", "the gate letters"),
               ("the two red ratio rules", "the red ratio rules"), (" of 4 November 2026", "")]
    sheet, page = sheet_table("What is Bonde's and what is this project's"), table(FULL, "whose", "Whose each part is")
    assert len(sheet) == len(page) == len(sp.WHOSE)
    for (part, whose), (page_part, page_whose, page_classes) in zip(sheet, page):
        classes = [c for note in CLASS_NOTE.findall(whose) for c in note.split(", ")]
        said = CLASS_NOTE.sub("", whose)
        for old, new in spelled:
            part, said = part.replace(old, new), said.replace(old, new)
        assert (page_part, page_whose) == (part, said)
        # every class the sheet gives the row, in its order, and no other
        assert re.findall(rf"(?<![A-Za-z*]){CLASS_LIST}(?![A-Za-z*])", page_classes) == classes, part
    # the two reds are the light's own: the page's count-free words stand for exactly two ratio rules
    assert [tier for tier, rule in table(FULL, "market", "The light's rules") if "ratio" in rule].count("red") == 2
    lifted = [("Bonde's own dated post, its text inspected (`knowledge/reaction-discovery.md`, "
               "`knowledge/consolidation-quality.md`, the operating contract of 28 September 2026).",
               "Bonde's own dated post, its text inspected."),
              ("in `knowledge/method.md` or in a module comment", "in the method notes or a module comment"),
              ("His video of 2018,", "His video,")]
    meanings = []
    for name, meaning in sheet_table("Provenance classes"):
        for old, new in lifted:
            meaning = meaning.replace(old, new)
        meanings.append([name, meaning])
    assert table(FULL, "whose", "The provenance classes") == meanings and "`" not in str(meanings)


def test_the_source_marks_mean_what_the_plan_module_says_they_mean():
    marks = dict(re.findall(r"^\* \(([BPTR])\) (.+?)(?=^\* \(|\Z)", plan.__doc__.split("Source marks on every constant:")[1]
                            .split("Three conventions")[0], re.S | re.M))
    said = dict(m.split(": ", 1) for m in line(FULL, "whose", "A rule's source mark").split("): ", 1)[1]
                .rstrip(".").split("; "))
    flat = {k: re.sub(r"\s+", " ", v) for k, v in marks.items()}
    assert list(said) == ["B", "P", "T", "R"] == list(sp.SOURCE_MARKS)
    assert flat["T"].startswith(said["T"] + ":") and flat["R"].startswith(said["R"] + ",")
    assert flat["B"].startswith("Bonde's own number,") and said["B"] == "Bonde's own number or rule"
    assert "provisional" in flat["P"] and "a reading of a rule he states in words with no figure" in flat["P"]
    assert said["P"] == "this project's provisional reading of a rule he states without a figure"
    # and the marks on the page's own tables are the modules', rule by rule
    assert [row[-1] for row in table(FULL, "exits", "The exit rules")] == [rule["source"] for rule in plan.EXIT_RULES]


# ------------------------------------------------------------------- when ----
def test_a_session_is_complete_at_its_close_plus_the_buffer_and_the_run_is_scheduled_at_its_slots():
    from src import delivery, sessions
    calendar, rules = FULL["rules"]["calendar"], FULL["rules"]["pipeline"]
    buffer = calendar["completion_buffer_minutes"]
    assert line(FULL, "when", "The run reads the signal session's") == (
        "The run reads the signal session's finished daily bars after its close. A session is complete at its "
        f"scheduled close plus {buffer} minutes, on the {calendar['exchange']} calendar ({calendar['library']} "
        f"{calendar['library_version']}, version {calendar['version']}, {calendar['timezone']}).")
    for day in (date(2026, 11, 25), date(2026, 11, 27)):                 # an ordinary close, and an early one
        closes = sessions.hours(day)[1]
        assert sessions.completion_at(day) - closes == timedelta(minutes=buffer)
        assert sessions.run_decision(closes + timedelta(minutes=buffer - 1), None)["outcome"] == "session_incomplete"
        assert sessions.run_decision(closes + timedelta(minutes=buffer), None)["outcome"] == "ready"
    primary, retry = rules["delivery_primary_et"], rules["delivery_retry_et"]
    assert line(FULL, "when", "It is scheduled for") == (
        f"It is scheduled for {primary} New York time, with a retry at {retry}; a late run may still publish a "
        f"missed session until the next session opens (delivery version {rules['delivery_version']}).")
    session = date(2026, 11, 25)
    first, second = delivery.slots(session)
    assert (first.strftime("%H:%M"), second.strftime("%H:%M")) == (primary, retry) and primary != retry
    assert str(first.tzinfo) == "America/New_York"
    # "until the next session opens": the code calls a publication late for its session from that open on
    opens = sessions.hours(sessions.next_sessions(session, 1)[0])[0]
    before = delivery.block(session, (opens - timedelta(seconds=1)).isoformat())
    at = delivery.block(session, opens.isoformat())
    assert before["before_next_open"] is True and at["before_next_open"] is False
    assert rules["delivery_recovery_until"] == "next_session_open" and sp.RECOVERY_WORDS == {
        "next_session_open": "the next session opens"}


def test_every_plan_is_for_the_next_session_and_an_early_close_moves_only_the_close():
    from src import sessions, timing
    rules, plan_rules = FULL["rules"]["timing"], FULL["rules"]["plan"]
    opens, closes, ready = rules["regular_open_et"], rules["regular_close_et"], rules["prepare_before_et"]
    assert line(FULL, "when", "Every plan is for") == (
        "Every plan is for the next session after the signal session, never the burst day itself. The session "
        f"opens at {opens} and closes at {closes} New York time; the entry window is the {plan_rules['entry_window']} "
        f"after the open, and orders are asked to be ready by {ready}. An early close moves the close, never the "
        "window.")
    minutes = plan_rules["entry_window_minutes"]
    assert str(minutes) in plan_rules["entry_window"]
    for measured in (date(2026, 11, 24), date(2026, 11, 25)):           # the second is for the early-close Friday
        applicable = plan.next_sessions(measured, 1)[0]
        block = timing.plan_timing(measured, applicable, window=plan_rules["entry_window"], window_minutes=minutes)
        assert block["applicable_session"] == applicable.isoformat() > measured.isoformat()
        start, cutoff = datetime.fromisoformat(block["opens_at"]), datetime.fromisoformat(block["cutoff_at"])
        assert start.strftime("%H:%M") == opens and cutoff - start == timedelta(minutes=minutes)
        assert datetime.fromisoformat(block["prepare_by"]).strftime("%H:%M") == ready
        with pytest.raises(ValueError):
            timing.plan_timing(measured, measured, window=plan_rules["entry_window"], window_minutes=minutes)
    early = sessions.hours(date(2026, 11, 27))
    assert early[2] is True and early[1].strftime("%H:%M") != closes and early[0].strftime("%H:%M") == opens
    assert sessions.hours(date(2026, 11, 25))[1].strftime("%H:%M") == closes


def test_a_night_that_is_not_a_session_publishes_nothing_new():
    from src import sessions
    assert line(FULL, "when", "A night that is not a session") == (
        "A night that is not a session publishes nothing new: the previous publication stands, its tickets carried.")
    for closed in (date(2026, 11, 26), date(2026, 11, 28)):             # Thanksgiving, and a Saturday
        evening = datetime(closed.year, closed.month, closed.day, 23, 30, tzinfo=sessions.calendar().tz
                           if hasattr(sessions.calendar(), "tz") else None)
        decision = sessions.run_decision(datetime.fromisoformat(f"{closed.isoformat()}T18:30:00-05:00"), None)
        assert decision["outcome"] == "no_session" and decision["published"] is False and evening
    # and the record of such a night is the previous publication's, its session an earlier one
    closed = fixture("closed")
    assert closed["run"]["status"] == "closed" or closed["run"]["session"] < closed["run"]["timing"]["applicable_session"]


def test_tonights_timing_line_is_each_of_the_records_instants_in_its_place():
    timing = {"applicable_session": "2031-03-04", "opens_at": "2031-03-04T09:31:00-05:00",
              "prepare_by": "2031-03-04T09:27:00-05:00", "cutoff_at": "2031-03-04T10:02:00-05:00"}
    with edits(FULL, *((("run", "timing", key), value) for key, value in timing.items())):
        assert line(FULL, "when", "Tonight: the plans are for") == (
            "Tonight: the plans are for 2031-03-04; the session opens at 2031-03-04T09:31:00-05:00, orders are asked "
            "to be ready by 2031-03-04T09:27:00-05:00 and the window ends at 2031-03-04T10:02:00-05:00.")
    with edited(FULL, ("run", "timing")):
        assert "Tonight: this record carries no timing block." in lines_of(FULL, "when")


# --------------------------------------------------------------- the universe ----
def _row(symbol="ABCD", name="Abcd Corp Common Stock", sector="Technology", industry="Software", country="United States"):
    return {"symbol": symbol, "name": name, "sector": sector, "industry": industry, "country": country,
            "lastsale": "$10.00", "volume": "100000"}


def test_the_directory_admits_common_stock_and_refuses_what_the_page_lists():
    said = items(FULL, "universe")[0]
    assert said.startswith("A row of the stock directory is a candidate only when its name reads as common stock. "
                           "Depositary shares, preferred shares, warrants, rights, units, notes, funds, shares of "
                           "beneficial interest, blank-check companies and rows with no sector or industry are refused "
                           "(universe.classify(), the code's as it stands: no record archives the classifier).")
    assert said.endswith("A symbol on the hand-kept seed list data/symbols.txt is always kept.")
    assert universe.SEED_FILE.relative_to(ROOT).as_posix() == "data/symbols.txt"
    assert universe.classify(_row(), set()) is None
    refused = {"Depositary shares": "Abcd Plc American Depositary Shares", "preferred shares": "Abcd Corp Preferred Stock",
               "warrants": "Abcd Corp Warrants", "rights": "Abcd Corp Rights", "units": "Abcd Corp Units",
               "notes": "Abcd Corp 6% Notes due 2030", "funds": "Abcd Income Fund Common Stock",
               "shares of beneficial interest": "Abcd Trust Common Shares of Beneficial Interest",
               "blank-check companies": "Abcd Acquisition Corp Class A Common Stock",
               "a name that does not read as common stock": "Abcd Corp"}
    for words, name in refused.items():
        assert words in said or words.startswith("a name")
        assert universe.classify(_row(name=name), set()) is not None, words
        # the seed list keeps it whatever its name reads as
        assert universe.classify(_row(name=name), {"ABCD"}) is None
    assert universe.classify(_row(industry="Blank Checks"), set()) == "blank check company"
    assert universe.classify(_row(sector=""), set()) == universe.classify(_row(industry=""), set()) == "unknown industry"


def test_biotech_and_foreign_are_flags_and_never_exclude():
    assert items(FULL, "universe")[1] == "biotech and foreign are warnings on a stock; they never exclude it."
    assert (universe.BIOTECH_FLAG, universe.FOREIGN_FLAG) == ("biotech", "foreign")
    row = _row(sector="Health Care", industry="Biotechnology: Pharmaceutical Preparations", country="Israel")
    assert universe.flags_for(row) == {"biotech", "foreign"} and universe.classify(row, set()) is None
    symbols, _, flags, _ = universe.admit([row, _row("PLAIN")], [])
    assert symbols == ["ABCD", "PLAIN"] and flags == {"ABCD": {"biotech", "foreign"}, "PLAIN": set()}


def test_a_stock_is_measured_at_the_session_price_floor_and_the_selection_is_capped(monkeypatch):
    from types import SimpleNamespace
    from tests.test_breadth import frame as closes
    rules = FULL["rules"]["universe"]
    floor = rules["session_min_price"]
    assert items(FULL, "universe")[2] == (
        f"A stock is measured only when its session close, rounded to the cent, is at least ${floor:,.2f}; exempt: "
        f"{rules['price_exempt']}. The directory row's own price and volume are no gate.")
    uni = SimpleNamespace(price_exempt=(), source=universe.SOURCE_LIVE, symbols=[])
    frames = {"AT": closes([5.0, floor]), "ROUNDS": closes([5.0, floor - 0.004]), "UNDER": closes([5.0, floor - 0.006])}
    kept, excluded = universe.session_eligible(frames, uni)
    assert sorted(kept) == ["AT", "ROUNDS"] and list(excluded) == ["UNDER"]
    assert sorted(universe.session_eligible(frames, uni, exempt=("UNDER",))[0]) == ["AT", "ROUNDS", "UNDER"]
    seeded = SimpleNamespace(price_exempt=(), source=universe.SOURCE_SEED, symbols=["UNDER"])
    assert "UNDER" in universe.session_eligible(frames, seeded)[0]
    # the directory's own quote is no gate: a row quoted under the floor on thin volume is still admitted
    cheap = {**_row("CHEAP"), "lastsale": "$0.50", "volume": "10"}
    assert rules["directory_quote_filter"] is False and universe.admit([cheap], [])[0] == ["CHEAP"]
    cap = rules["max_discovery"]
    assert items(FULL, "universe")[3] == f"At most {cap:,} stocks are selected." and cap == universe.MAX_DISCOVERY
    monkeypatch.setattr(universe, "MAX_DISCOVERY", 3)
    rows = [{**_row("S" + "ABCDE"[i]), "volume": str(1000 * (i + 1))} for i in range(5)]
    symbols, _, _, counts = universe.admit(rows, [])
    assert len(symbols) == 3 and counts[universe.CAPACITY_REASON] == 2


def test_a_record_made_under_the_directory_quote_gate_says_so():
    """The first records archived the directory's own quote gate and no session-close rule."""
    first = {"min_price": 3.25, "min_volume": 125_000, "max_discovery": 8000, "identity": "0" * 16}
    with edited(FULL, ("rules", "universe"), first):
        said = items(FULL, "universe")[2]
    assert said == ("A directory row was selected only when its own quote was at least $3.25 on at least 125,000 "
                    "shares. This record's rules archive no universe.session_min_price: the session-close price rule "
                    "did not exist when it was made.")
    # a record that archives neither says only that, and what it does archive of the quote gate
    with edits(FULL, (("rules", "universe", "session_min_price"),), (("rules", "universe", "directory_quote_filter"), True)):
        assert items(FULL, "universe")[2] == (
            "This record's rules archive no universe.session_min_price: the session-close price rule did not exist "
            "when it was made. The directory row's own price and volume are a gate.")


def test_tonights_universe_lines_are_the_records_label_and_its_own_counts():
    label = FULL["run"]["universe"]["label"]
    assert lines_of(FULL, "universe")[-2] == f"Tonight, in the record's words: {label}"
    selection = {"kind": "directory", "listed": 7141, "security_admitted": 4801, "security_excluded": 2340,
                 "intended": 4797, "seed_overrides": {"count": 5}, "seed_added": {"count": 3},
                 "capacity_excluded": {"count": 12}}
    with edited(FULL, ("run", "universe", "selection"), selection):
        tonight = lines_of(FULL, "universe")[-1]
    # each count stands by its own word: no two of them are exchanged
    assert tonight == ("Tonight: of 7,141 listed rows, 4,801 read as common stock and 2,340 were refused; the seed "
                       "list kept 5 of the refused and added 3 the directory does not list; 12 were cut at the "
                       "capacity; 4,797 stocks were intended.")
    kind = FULL["run"]["universe"]["selection"]["kind"]
    assert kind != "directory" and f"(a selection of kind {kind})" in lines_of(FULL, "universe")[-1]
    with edited(FULL, ("run", "universe", "label")):
        assert "Tonight: this record carries no universe label." in lines_of(FULL, "universe")


# ------------------------------------------------------------ bars and coverage ----
def test_the_bars_are_the_records_own_basis_and_a_night_under_half_coverage_is_an_outage():
    from tests.test_breadth import frame as closes
    basis, rules = FULL["run"]["input_basis"], FULL["rules"]["pipeline"]
    assert items(FULL, "coverage")[0] == (
        f"Daily bars over {rules['lookback_days']} sessions, from Alpaca ({basis['feed']} feed, "
        f"{basis['adjustment']}-adjusted, {basis['timeframe']}).")
    with edited(FULL, ("run", "input_basis", "feed"), "another"):
        assert "(another feed, " in items(FULL, "coverage")[0]
    minimum = rules["min_coverage_fraction"]
    assert items(FULL, "coverage")[1] == (
        "A stock is measured only with a bar on the signal session and on the session before it. If fewer than "
        f"{minimum * 100:g}% of the intended stocks have a usable bar, nothing is published.")
    session = date(2026, 9, 10)
    fresh, stale = closes([5.0, 5.0], end="2026-09-10"), closes([5.0, 5.0], end="2026-09-09")
    half = {"A": fresh, "B": stale}
    assert minimum == 0.5 and pipeline.session_state(half, session)[0] == "open"            # at the line: enough
    assert pipeline.session_state({**half, "C": stale}, session)[0] == "outage"             # fewer: nothing published


def test_the_scan_stops_the_run_only_past_its_error_fraction(monkeypatch):
    from types import SimpleNamespace
    from tests.test_scans import flat, frame
    rules = FULL["rules"]["pipeline"]
    fraction = rules["max_error_fraction"]
    assert items(FULL, "coverage")[2] == (
        f"The fetch has a budget of {rules['fetch_budget_seconds']} seconds; past it the run continues with what it "
        f"has. More names raising inside the scan than {fraction * 100:g}% of them is a code fault, and stops the run.")
    real, quiet = scans.scan_all, frame(flat(70))

    def scan(names):
        frames = {f"S{i:02d}": quiet for i in range(20)}
        monkeypatch.setattr(scans, "scan_all", lambda df, at=-1: real(df, at) if not names else names.pop() and 1 / 0)
        return pipeline.scan_frames(frames, SimpleNamespace(names={}, flags={}), pipeline.RunReport())

    assert fraction == 0.05
    assert scan(["a"])[2] == 1                                           # one of twenty is at the line: it runs on
    with pytest.raises(RuntimeError, match="a code fault"):
        scan(["a", "b"])                                                 # more than that stops it


def _tolerance(fraction=None, *, stale=None, ending=None, ledger=None, **over):
    """``inputs.stale_tolerance()`` over the thin night's own ledger -- a hundred intended stocks, one stale --
    with the stale count, where the stale frames end, or another count of the ledger changed."""
    run = THIN["run"]
    cov, tol = copy.deepcopy(run["coverage"]), run["input_tolerance"]
    names = list(tol["names"])
    if stale is not None:
        cov["stale"], names = stale, [f"Q{i:02d}" for i in range(stale)]
    evaluated = cov["sessions"]["evaluated"]
    if ending is not None:
        cov["sessions"]["latest_bar_dates"] = {ending: len(names), evaluated: 100}
    cov.update(ledger or {})
    args = dict(names=names, benchmark=tol["benchmark"], names_max=FULL["rules"]["pipeline"]["stale_names_max"],
                endings={name: ending or tol["previous"] for name in names}, sessions_max=tol["sessions_max"],
                first=[], version=tol["version"])
    args.update(over)
    return inputs.stale_tolerance(cov, tol["fraction"] if fraction is None else fraction, **args)


def test_the_stale_tolerance_tolerates_what_the_page_says_and_nothing_else():
    from src import sessions
    rules = FULL["rules"]["pipeline"]
    fraction, behind, named = rules["stale_tolerance_fraction"], rules["stale_sessions_max"], rules["stale_names_max"]
    assert line(FULL, "coverage", "Status only, never a gate:") == (
        "Status only, never a gate: a night is not called degraded for a tail of stocks whose bars end early, when "
        "those stale frames are the night's only gap, none of them is under an unfinished open model plan, that tail "
        f"is at most {fraction * 100:g}% of the intended stocks (rounded down) and each ends within {behind} sessions "
        f"before the signal session; up to {named} are named in full (tolerance version "
        f"{rules['input_tolerance_version']}). A stock whose request window holds no bar before the signal session is "
        "counted beside that tail against the same limit. A stale stock is never measured, and the next session's "
        f"run reads the sessions it missed again, the newest {behind} at most.")
    tol = THIN["run"]["input_tolerance"]
    assert (tol["fraction"], tol["sessions_max"]) == (fraction, behind) and tol["stale_stocks"] == 1
    assert _tolerance()["verdict"] == "tolerated" == tol["verdict"]      # one stale stock of a hundred: at the line
    over = _tolerance(stale=2)
    assert over["verdict"] == "not_tolerated" and over["reasons"] == ["over_limit"]
    # rounded down: a share that comes to one stock and nine tenths still tolerates one
    assert _tolerance(0.019, stale=2)["reasons"] == ["over_limit"] and _tolerance(0.02, stale=2)["verdict"] == "tolerated"
    evaluated = date.fromisoformat(tol["evaluated"])
    back = sessions.sessions_before(evaluated, behind + 1)                # oldest first
    assert _tolerance(ending=back[1].isoformat())["verdict"] == "tolerated"          # exactly the bound back
    assert _tolerance(ending=back[0].isoformat())["reasons"] == ["behind_more"]      # one session further
    assert _tolerance(held=("QAA",))["reasons"] == ["open_plan"]         # a stale stock under an unfinished plan
    assert _tolerance(ledger={"no_bars": 1})["reasons"] == ["other_exceptions"]      # another gap beside the tail
    # a stock with no bar before the session counts against the same limit, from the version that has the rule
    newer, older = inputs.FIRST_SESSIONS_VERSION, inputs.FIRST_SESSIONS_VERSION - 1
    gapped = {"gapped": 1}
    assert _tolerance(0.02, ledger=gapped, first=["NEW"], version=newer)["verdict"] == "tolerated"
    assert _tolerance(ledger=gapped, first=["NEW"], version=newer)["reasons"] == ["over_limit"]
    assert _tolerance(0.02, ledger=gapped, first=["NEW"], version=older)["reasons"] == ["other_exceptions"]
    assert named == pipeline.STALE_NAMES_MAX and _tolerance()["names"] == tol["names"]
    assert _tolerance(names_max=0)["names"] is None                      # past the bound the names are not carried


def test_the_seed_check_and_the_ledger_are_stated_with_the_versions_the_record_archived():
    rules = FULL["rules"]
    assert items(FULL, "coverage")[4] == ("A stale stock on the seed list alone, not in the directory, is named (seed "
                                          f"check version {rules['pipeline']['seed_stale_version']}).")
    assert items(FULL, "coverage")[5] == (f"The input ledger (version {rules['inputs']['version']}) reconciles every "
                                          "intended stock to its outcome.")
    # the code: a stale stock the seed alone asked for is the one named
    tolerance = {"names": ["GONE", "LATE"], "stale_stocks": 2}
    selection = {"kind": "directory", "seed_added": {"count": 1, "sample": ["GONE"]}}
    block = inputs.seed_stale(tolerance, selection)
    assert block["names"] == ["GONE"] and block["version"] == rules["pipeline"]["seed_stale_version"]
    with edited(FULL, ("rules", "pipeline", "seed_stale_version")):
        assert items(FULL, "coverage")[4] == ("This record's rules archive no pipeline.seed_stale_version: the seed "
                                              "check of the stale stocks did not exist when it was made.")
    with edited(FULL, ("rules", "inputs")):
        assert items(FULL, "coverage")[5] == ("This record's rules archive no inputs family: the input ledger that "
                                              "reconciles every intended stock did not exist when it was made.")


def test_tonights_coverage_line_names_each_of_its_three_words_and_its_two_counts():
    """The run's status, the ledger's acceptance and the tolerance's verdict are three words: on the thin
    night they differ, and each stands under its own name."""
    run = THIN["run"]
    words = (run["status"], run["coverage"]["acceptance"]["status"], run["input_tolerance"]["verdict"])
    ready, intended = run["coverage"]["acceptance"]["ready_stocks"], run["coverage"]["acceptance"]["intended_stocks"]
    assert len(set(words)) == 3 and ready != intended
    assert line(THIN, "coverage", "Tonight: the run's own status") == (
        f"Tonight: the run's own status is {words[0]}; the input ledger's acceptance is {words[1]}; the stale "
        f"tolerance's verdict is {words[2]}; {ready:,} of {intended:,} intended stocks had usable bars.")


# ----------------------------------------------------------- the market light ----
LIGHT_ROWS = "Tonight's light, rule by rule"


def light(days) -> tuple[dict, list[list[str]], str]:
    """``breadth.regime()`` over ``days``, and the page built over a record that carries it: the regime's
    block, the page's rule-by-rule rows, and the light the page names."""
    block = json.loads(json.dumps(breadth.regime(days)))
    with edited(FULL, ("breadth", "regime"), block):
        said = re.match(r"Tonight's light is (\S+)\.", lines_of(FULL, "market")[0]).group(1)
        return block, table(FULL, "market", LIGHT_ROWS), said


def _five(up, down, up_today, down_today):
    """Ten days whose last five sum to ``up`` and ``down`` with today's own counts given, and whose first
    five keep the ten-session ratio far over every line."""
    assert (up - up_today) % 4 == 0 and (down - down_today) % 4 == 0
    return ([5000] * 5 + [(up - up_today) // 4] * 4 + [up_today], [1] * 5 + [(down - down_today) // 4] * 4 + [down_today])


#: one rule of the light at its own boundary: its row, its tier, the ten days' up and down counts (and
#: today's other columns), and whether the code fires it there. No other rule of its tier is near its line,
#: so the code's own verdict says whether this one fired.
REFERENCE = breadth.REFERENCE_UNIVERSE
BOUNDARIES = [
    ("the alarm at its scaled line", 0, "red", ([5000] * 10, [1] * 9 + [breadth.DOWN4_ALARM]), {}, True),
    ("the alarm one short of it", 0, "red", ([5000] * 10, [1] * 9 + [breadth.DOWN4_ALARM - 1]), {}, False),
    ("the ten-session ratio at the red line", 1, "red", ([100] * 10, [100] * 10), {}, False),
    ("the ten-session ratio under the red line", 1, "red", ([99] * 10, [100] * 10), {}, True),
    ("the five-session ratio under its line on a selling day", 2, "red", _five(48, 100, 12, 20), {}, True),
    ("the five-session ratio at its line on a selling day", 2, "red", _five(50, 100, 10, 20), {}, False),
    ("the five-session ratio under its line, today's down count equal to its up count", 2, "red",
     _five(48, 100, 20, 20), {}, False),
    ("the five-session ratio under its line, today's down count one over its up count", 2, "red",
     _five(48, 104, 20, 24), {}, True),
    ("the ten-session ratio at the yellow line", 3, "yellow", ([200] * 10, [100] * 10), {}, False),
    ("the ten-session ratio under the yellow line", 3, "yellow", ([199] * 10, [100] * 10), {}, True),
    ("the ten-session ratio a thousandth under the yellow line, which rounds onto it", 3, "yellow",
     ([200] * 9 + [199], [100] * 10), {}, False),
    ("the month's big movers at the hot mark", 4, "yellow", ([5000] * 10, [1] * 10),
     {"up50_month": breadth.UP50_MONTH_HOT}, False),
    ("the month's big movers one over the hot mark", 4, "yellow", ([5000] * 10, [1] * 10),
     {"up50_month": breadth.UP50_MONTH_HOT + 1}, True),
]


@pytest.mark.parametrize("name, row, tier, counts, today, fires", BOUNDARIES, ids=[b[0] for b in BOUNDARIES])
def test_each_rule_of_the_light_reads_fired_or_clear_as_the_code_decides_at_its_boundary(name, row, tier, counts, today, fires):
    from tests.test_breadth import days
    block, rows, said = light(days(*counts, **today))
    # the code's verdict is this rule's own: nothing else of its tier is near its line
    assert (block["verdict"] == tier) is fires, block["reasons"]
    assert rows[row][:2] == [tier, "fired" if fires else "clear"] and said == block["verdict"]
    # and no rule of the other rows of a red tier reads fired unless the code went red
    if block["verdict"] != "red":
        assert [r[1] for r in rows if r[0] == "red"] == ["clear"] * 3
    if block["verdict"] == "green":
        assert [r[1] for r in rows] == ["clear"] * 5


def test_tonights_rows_print_the_regimes_own_thresholds_and_inputs_each_in_its_place():
    from tests.test_breadth import days
    block, rows, said = light(days([30, 31, 32, 33, 34, 35, 36, 37, 38, 39], [11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
                                   up50_month=12, universe=3250))
    t, i = block["thresholds"], block["inputs"]
    rules = FULL["rules"]["breadth"]
    assert len({i["up4_10d"], i["down4_10d"], i["up4_5d"], i["down4_5d"], i["up4"], i["down4"], i["up50_month"]}) == 7
    assert rows == [
        ["red", "clear", f"down {rules['burst_pct']:g}% today at or over {t['down4_alarm']:g} ({rules['down4_alarm']:g} of "
                         f"{t['reference_universe']:,} scaled to {t['universe']:,} names)", f"{i['down4']:g}"],
        ["red", "clear", f"{rules['ratio_long_sessions']}-session up/down ratio under {t['ratio_10d_red']:g}",
         f"{i['ratio_10d']:g} ({i['up4_10d']:,} up, {i['down4_10d']:,} down over {rules['ratio_long_sessions']} sessions)"],
        ["red", "clear", f"{rules['ratio_short_sessions']}-session ratio under {t['ratio_5d_red']:g} while today's down "
                         "count exceeds its up count",
         f"{i['ratio_5d']:g} ({i['up4_5d']:,} up, {i['down4_5d']:,} down over {rules['ratio_short_sessions']} sessions); "
         f"today {i['down4']:g} down, {i['up4']:g} up"],
        ["yellow", "clear", f"{rules['ratio_long_sessions']}-session ratio under {t['ratio_10d_yellow']:g}",
         f"{i['ratio_10d']:g} ({i['up4_10d']:,} up, {i['down4_10d']:,} down over {rules['ratio_long_sessions']} sessions)"],
        ["yellow", "fired", f"up {rules['month_big_move_pct']:g}% in a month over {t['up50_month_hot']:g} "
                            f"({rules['up50_month_hot']:g} of {t['reference_universe']:,} scaled)", f"{i['up50_month']:g}"],
    ]
    assert said == "yellow"


def test_red_wins_over_yellow_and_green_is_what_is_left():
    from tests.test_breadth import days
    assert lines_of(FULL, "market")[0] == (
        f"Tonight's light is {FULL['breadth']['regime']['verdict']}. Red on any red rule, yellow on any yellow rule, "
        "green otherwise. The count thresholds are Bonde's counts over his reference universe of "
        f"{FULL['rules']['breadth']['reference_universe']:,} names, scaled to tonight's measurable universe; the ratios "
        "are not scaled. This gate is this project's reading of his Market Monitor; it is not shown here to improve "
        "outcomes.")
    both, rows, said = light(days([99] * 10, [100] * 10))               # a red rule and a yellow rule fire together
    assert (rows[1][1], rows[3][1]) == ("fired", "fired") and both["verdict"] == said == "red"
    yellow, rows, said = light(days([199] * 10, [100] * 10))
    assert [r[1] for r in rows] == ["clear", "clear", "clear", "fired", "clear"] and yellow["verdict"] == said == "yellow"
    green, rows, said = light(days([5000] * 10, [1] * 10))
    assert [r[1] for r in rows] == ["clear"] * 5 and green["verdict"] == said == "green"


def test_a_ratio_with_no_down_count_is_undefined_and_fires_no_rule():
    from tests.test_breadth import days
    assert items(FULL, "market")[5].endswith("A ratio with no down count is undefined and fires no rule.")
    block, rows, said = light(days([0] * 10, [0] * 9 + [0]))
    assert block["inputs"]["ratio_10d"] is None and block["inputs"]["ratio_5d"] is None and block["verdict"] == "green"
    assert [r[1] for r in rows] == ["clear"] * 5 and said == "green"
    assert rows[1][3] == rows[3][3] == "undefined (0 up, 0 down over 10 sessions)"
    assert rows[2][3] == "undefined (0 up, 0 down over 5 sessions); today 0 down, 0 up"


@pytest.mark.parametrize("missing, rows_not_read", [
    ("down4", [0]), ("ratio_10d", [1, 3]), ("ratio_5d", [2]), ("up50_month", [4]),
])
def test_a_rule_whose_input_the_record_does_not_carry_reads_not_read_never_clear(missing, rows_not_read):
    """A record that lacks an input cannot say the rule was clear: the page says it could not read it."""
    regime = copy.deepcopy(FULL["breadth"]["regime"])
    regime["inputs"].pop(missing)
    with edited(FULL, ("breadth", "regime"), regime):
        rows = table(FULL, "market", LIGHT_ROWS)
    assert [n for n, r in enumerate(rows) if r[1] == "not read"] == rows_not_read
    assert all(r[1] in ("clear", "fired") for n, r in enumerate(rows) if n not in rows_not_read)
    # a threshold the record lacks is the same: the row is not read
    regime = copy.deepcopy(FULL["breadth"]["regime"])
    regime["thresholds"].pop("up50_month_hot")
    with edited(FULL, ("breadth", "regime"), regime):
        assert table(FULL, "market", LIGHT_ROWS)[4][1] == "not read"


def test_the_standing_rules_are_the_records_archived_numbers_in_the_codes_own_comparisons():
    rules = FULL["rules"]["breadth"]
    long_n, short_n = rules["ratio_long_sessions"], rules["ratio_short_sessions"]
    assert table(FULL, "market", "The light's rules") == [
        ["red", f"today's down-{rules['burst_pct']:g}% count reaches {rules['down4_alarm']:g}, scaled"],
        ["red", f"the {long_n}-session ratio is under {rules['red_ratio_10d']:g}"],
        ["red", f"the {short_n}-session ratio is under {rules['red_ratio_5d']:g} and today's down count is larger than "
                "its up count"],
        ["yellow", f"the {long_n}-session ratio is under {rules['yellow_ratio_10d']:g}"],
        ["yellow", f"more than {rules['up50_month_hot']:g} names up {rules['month_big_move_pct']:g}% within a month, scaled"],
    ]
    # "reaches", "under", "larger than" and "more than" are the code's comparisons: the boundary cases above
    # fire the alarm at its line, the ratios only under theirs, and the count rules only past theirs
    fired = {name: fires for name, _, _, _, _, fires in BOUNDARIES}
    assert fired["the alarm at its scaled line"] and not fired["the ten-session ratio at the red line"]
    assert not fired["the five-session ratio under its line, today's down count equal to its up count"]
    assert not fired["the month's big movers at the hot mark"] and not fired["the ten-session ratio at the yellow line"]


def test_what_each_light_admits_is_the_records_and_the_planners():
    rules = FULL["rules"]
    multipliers, trade, yellow = rules["breadth"]["size_multiplier"], rules["pipeline"]["trade_grades"], rules["pipeline"]["yellow_grades"]

    def want(multipliers, trade, yellow):
        return [[name, f"{multipliers[name]:g}", ", ".join(reader_coverage.admitted(name, trade, yellow)) or "none"]
                for name in ("green", "yellow", "red")]
    assert table(FULL, "market", "What each light admits") == want(multipliers, trade, yellow)
    assert reader_coverage.admitted("red", trade, yellow) == () and multipliers == breadth.SIZE_MULTIPLIER
    # another record's lights: each multiplier and each band in its own row
    other = ({"green": 0.9, "yellow": 0.4, "red": 0.1}, ["A+", "A", "B"], ["A"])
    with edits(FULL, (("rules", "breadth", "size_multiplier"), other[0]), (("rules", "pipeline", "trade_grades"), other[1]),
               (("rules", "pipeline", "yellow_grades"), other[2])):
        assert table(FULL, "market", "What each light admits") == [
            ["green", "0.9", "A+, A, B"], ["yellow", "0.4", "A"], ["red", "0.1", "none"]] == want(*other)
        # the setting-up ticket is sized by the same multipliers, and names the red light's own
        assert "so the red light's (0.1) gives it no shares" in section_text(FULL, "setting-up")
    # the multiplier the code sizes a night by is its light's
    from tests.test_breadth import days
    for counts, verdict in ((([99] * 10, [100] * 10), "red"), (([199] * 10, [100] * 10), "yellow"),
                            (([5000] * 10, [1] * 10), "green")):
        assert breadth.regime(days(*counts))["size_multiplier"] == breadth.SIZE_MULTIPLIER[verdict]


def test_the_counts_are_made_as_the_page_says():
    from tests.test_breadth import LIQUID, one
    rules = FULL["rules"]["breadth"]
    said = items(FULL, "market")
    pct, floor = rules["burst_pct"], rules["min_volume"]
    assert said[0] == (f"Up {pct:g}%: the close at least {pct:g}% over the previous close, on at least {floor:,} shares "
                       f"and more than the previous session's. Down {pct:g}% is the mirror, with the same volume tests.")
    at, short = 100 * (1 + pct / 100), 100 * (1 + pct / 100) - 0.01
    assert one([100, at], [floor - 1, floor]).up4 == 1 and one([100, short], [floor - 1, floor]).up4 == 0
    assert one([100, at], [floor - 2, floor - 1]).up4 == 0             # under the share floor
    assert one([100, at], [floor, floor]).up4 == 0                      # not more than the session before
    assert one([100, 100 * (1 - pct / 100)], [floor - 1, floor]).down4 == 1
    span, move = rules["quarter_sessions"], rules["quarter_move_pct"]
    penny = rules["penny"]
    assert said[1] == (f"Up or down off an extreme: the close {move:g}% or more over the lowest close, or under the "
                       f"highest, of the last {span} sessions, measured with ${penny:,.2f} added to each price (the "
                       "published formula's guard against a price near nothing).")

    def off(close, extreme=100.0):
        return 100 * ((close + penny) - (extreme + penny)) / (extreme + penny)
    # with the guard, a close exactly a quarter over the low is a hair short, and two cents more is over
    assert off(100 + move) < move <= off(100 + move + 0.02)
    assert one([100] * (span - 1) + [100 + move]).up25_quarter == 0
    assert one([100] * (span - 1) + [100 + move + 0.02]).up25_quarter == 1
    assert off(100 - move - 0.02) <= -move and one([100] * (span - 1) + [100 - move - 0.02]).down25_quarter == 1
    assert one([60] + [100] * (span - 1) + [100 + move]).up25_quarter == 0         # a low outside the window is not read
    assert one([60] + [100] * (span - 2) + [100 + move]).up25_quarter == 1         # the same low, inside it
    month, big, price = rules["month_sessions"], rules["month_big_move_pct"], rules["min_month_price"]
    assert said[2] == (f"Up or down a month: the close {rules['month_move_pct']:g}%, or {big:g}%, or more away from the "
                       f"close {month} sessions earlier, when that close was at least ${price:,.2f}.")
    quarter = one([100] * month + [100 + rules["month_move_pct"]])
    half = one([100] * month + [100 + big])
    assert (quarter.up25_month, quarter.up50_month) == (1, 0) and (half.up25_month, half.up50_month) == (1, 1)
    assert one([price] * month + [price * 2]).up50_month == 1 and one([price - 0.01] * month + [price * 2]).up50_month == 0
    dollars = rules["min_dollar_volume_20"]
    assert said[3] == ("The off-an-extreme and month counts need the average close times the average volume over those "
                       f"{month} sessions to be at least ${dollars:,.0f}.")
    thin = one([100] * month + [100 + big], [dollars / 100 / 2] * (month + 1))
    assert LIQUID * 100 >= dollars and (thin.up50_month, thin.up25_quarter) == (0, 0)
    assert said[4] == (f"Counted, shown and part of no rule: stocks {rules['move_13_pct']:g}% or more off their lowest or "
                       f"highest close of the last {rules['sessions_34']} sessions (with the same guard), and the share "
                       f"closing above their {rules['ma_sessions']}-session average.")
    short = rules["sessions_34"] - 1
    assert one([100] * short + [100 + rules["move_13_pct"]]).up13_34d == 0          # the guard again
    assert one([100] * short + [100 + rules["move_13_pct"] + 0.02]).up13_34d == 1
    above = one([100] * (rules["ma_sessions"] - 1) + [101])
    assert above.pct_above_40ma == 100.0 and one([100] * rules["ma_sessions"]).pct_above_40ma == 0.0


def test_the_counts_the_page_calls_no_rule_move_no_verdict_and_the_oversold_flag_is_informational():
    from tests.test_breadth import days
    rules = FULL["rules"]["breadth"]
    calm = ([5000] * 10, [1] * 10)
    base = breadth.regime(days(*calm))
    loud = breadth.regime(days(*calm, up13_34d=6000, down13_34d=6000, pct_above_40ma=1.0, up25_quarter=6000,
                               up25_month=6000, down25_month=6000, down50_month=6000))
    assert (loud["verdict"], loud["reasons"]) == (base["verdict"], base["reasons"])
    span, move, line_at = rules["quarter_sessions"], rules["quarter_move_pct"], rules["down25_quarter_oversold"]
    assert items(FULL, "market")[7] == (f"Informational, never the verdict: fewer stocks down {move:g}% off their "
                                        f"{span}-session high than the scaled {line_at:g} is an oversold flag.")
    for count, flagged in ((line_at - 1, True), (line_at, False)):       # fewer than the line, and at it
        block = json.loads(json.dumps(breadth.regime(days(*calm, down25_quarter=count))))
        assert block["oversold_extreme"] is flagged and block["verdict"] == base["verdict"]
        with edited(FULL, ("breadth", "regime"), block):
            assert line(FULL, "market", "Tonight: ") == (
                f"Tonight: {count} stocks down {move:g}% off their {span}-session high against the scaled "
                f"{block['thresholds']['down25_quarter_oversold']:g}: the oversold flag is {'on' if flagged else 'off'}.")


def test_ratios_are_rounded_and_compared_as_rounded_and_count_thresholds_are_scaled():
    from tests.test_breadth import days
    rules = FULL["rules"]["breadth"]
    short_n, long_n = rules["ratio_short_sessions"], rules["ratio_long_sessions"]
    assert items(FULL, "market")[5] == (
        f"The ratios: the up counts over the down counts across {short_n} and {long_n} sessions, each rounded to "
        f"{breadth.RATIO_DECIMALS} places and compared as rounded. A ratio with no down count is undefined and fires no "
        "rule.")
    sample = days([200] * 9 + [199], [100] * 10)
    up, down, ratio = breadth.ratios(sample, long_n)
    assert (up, down) == (1999, 1000) and ratio == round(up / down, breadth.RATIO_DECIMALS) == rules["yellow_ratio_10d"]
    assert up / down < rules["yellow_ratio_10d"] and breadth.regime(sample)["verdict"] == "green"
    reference = rules["reference_universe"]
    assert items(FULL, "market")[6] == (
        f"A count threshold is his reading over about {reference:,} stocks, so it is scaled before it is compared: the "
        f"threshold times tonight's measured stocks over the reference, rounded to {breadth.THRESHOLD_DECIMALS} place. "
        "Ratios are never scaled.")
    alarm = rules["down4_alarm"]
    assert breadth.scaled_threshold(alarm, reference // 2) == alarm / 2
    assert breadth.scaled_threshold(alarm, 33) == round(alarm * 33 / reference, breadth.THRESHOLD_DECIMALS) != alarm * 33 / reference
    small = breadth.regime(days([5000] * 10, [1] * 10, universe=33))["thresholds"]
    assert small["down4_alarm"] == breadth.scaled_threshold(alarm, 33)
    assert (small["ratio_10d_red"], small["ratio_5d_red"], small["ratio_10d_yellow"]) == (
        rules["red_ratio_10d"], rules["red_ratio_5d"], rules["yellow_ratio_10d"])


def test_the_records_notes_beside_the_counts_are_quoted_as_written():
    notes = [n["text"] for n in FULL["breadth"]["notes"]]
    assert len(notes) > 1 and line(FULL, "market", "The record's own notes beside the counts") == (
        "The record's own notes beside the counts, in the record's words: " + "; ".join(notes) + ".")
    with edited(FULL, ("breadth", "notes"), []):
        assert not [ln for ln in lines_of(FULL, "market") if ln.startswith("The record's own notes")]


# ------------------------------------------------------------------ discovery ----
def test_the_two_reaction_scans_fire_as_the_page_says():
    from tests.test_scans import bar, burst_frame, dollar_frame, frame
    rules = FULL["rules"]
    ratio, floor = rules["burst"]["min_ratio"], rules["burst"]["min_volume"]
    assert items(FULL, "discovery")[0] == (
        f"The {round((ratio - 1) * 100):g}% burst scan: the close at least {ratio:g}× the previous close, volume above "
        f"the previous session's, and at least {floor:,} shares.")
    at = 100 * ratio
    assert scans.burst_4pct(burst_frame(c=at, v=floor, v1=floor - 1)) is not None      # every term at its line
    assert scans.burst_4pct(burst_frame(c=at - 0.01, v=floor, v1=floor - 1)) is None
    assert scans.burst_4pct(burst_frame(c=at, v=floor - 1, v1=floor - 2)) is None      # under the share floor
    assert scans.burst_4pct(burst_frame(c=at, v=floor + 5, v1=floor + 5)) is None      # volume equal, not above
    move, shares = rules["dollar"]["min_move"], rules["dollar"]["min_volume_exclusive"]
    assert items(FULL, "discovery")[1] == (
        f"The dollar scan: the close at least ${move:,.2f} over the session's own open (the day's body, the gap "
        f"excluded), on more than {shares:,} shares. It asks nothing of the day's gain, its range, the previous "
        "session's volume or the price.")
    assert scans.dollar_breakout(dollar_frame(c=23.0 + move, v=shares + 1)) is not None
    assert scans.dollar_breakout(dollar_frame(c=23.0 + move - 0.01, v=shares + 1)) is None
    assert scans.dollar_breakout(dollar_frame(c=23.0 + move, v=shares)) is None            # more than, not at least
    # it asks nothing of the gain, the previous volume or the price: a day that gapped down under a far
    # higher previous close, on a tenth of the previous session's volume, is found by its body alone
    gapped = frame([bar(500.0, v=shares * 10)] * 2 + [bar(23.0 + move, o=23.0, v=shares + 1)])
    assert scans.dollar_breakout(gapped) is not None and scans.burst_4pct(gapped) is None


def test_a_breakdown_day_is_the_bursts_mirror_and_a_found_name_is_not_an_admitted_one():
    from tests.test_scans import burst_frame, dollar_frame
    rules = FULL["rules"]["breakdown"]
    ratio, floor = rules["max_ratio"], rules["min_volume"]
    said = items(FULL, "discovery")[2]
    assert said == (f"A breakdown day, the burst's mirror: the close at most {ratio:g}× the previous close, on more "
                    f"volume than the previous session's and at least {floor:,} shares. The setting-up list counts "
                    "these. The checklist's base counts a breakdown on the price alone: every close at or under its "
                    "own breakdown ratio of the previous close, whatever its volume.")
    at = 100 * ratio
    assert scans.breakdown_4pct(burst_frame(c=at, v=floor, v1=floor - 1)) is not None
    assert scans.breakdown_4pct(burst_frame(c=at + 0.01, v=floor, v1=floor - 1)) is None
    assert scans.breakdown_4pct(burst_frame(c=at, v=floor + 5, v1=floor + 5)) is None
    assert scans.breakdown_4pct(burst_frame(c=at, v=floor - 1, v1=floor - 2)) is None
    assert items(FULL, "discovery")[3] == ("Each candidate records its route: which of the scans found it. Being found "
                                           "is not being admitted and is not a grade.")
    found = scans.scan_all(dollar_frame(c=23.0 + FULL["rules"]["dollar"]["min_move"], v=floor + 1))
    assert found["dollar"] is not None and found["burst"] is None
    row = {"ticker": "T", "scan": "dollar", "quality": {"checks": [
        {"letter": letter, "key": key, "passed": False, "status": "FAIL", "partial": False}
        for letter, key in (("RE", "range_expansion"), ("VOL", "volume"))]}}
    assert admission.block(row)["admitted"] is False and "grade" not in admission.block(row)


def test_the_setting_up_pool_is_a_quiet_day_passing_a_momentum_test():
    from tests.test_scans import anticipation_frame, bar, dt_frame, flat, frame, mdt_frame, ti65_frame
    rules = FULL["rules"]
    quiet, prior = rules["quiet"]["max_abs_pct"], rules["prior_volume"]["sessions"]
    assert line(FULL, "discovery", "A quiet day --") == (
        f"A quiet day -- the day's change within {quiet:g}% either way -- that passes any of these momentum tests, "
        f"each asking the lowest volume of the prior {prior} sessions:")
    for close, is_quiet in ((100 + quiet, True), (100 + quiet + 0.01, False), (100 - quiet, True), (100 - quiet - 0.01, False)):
        assert scans.quiet_day(frame(flat(3) + [bar(close)])) is is_quiet
    assert scans.anticipation(anticipation_frame("dt")) is not None
    loud = anticipation_frame("dt")
    loud.iloc[-1, loud.columns.get_loc("Close")] = 100 + quiet + 1
    assert scans.anticipation(loud) is None                              # the same momentum, on a day that is not quiet
    dt, ti, mdt = rules["dt"], rules["ti65"], rules["mdt"]
    said = items(FULL, "discovery")
    assert said[4] == (f"DT: the close at least {dt['min_ratio']:g}× the lowest low of the last {dt['low_sessions']} "
                       f"sessions, that prior volume at least {dt['min_prior_volume']:,} shares.")
    low = 50.0
    assert scans.double_trouble(dt_frame(c=low * dt["min_ratio"], low=low)) is not None
    assert scans.double_trouble(dt_frame(c=low * dt["min_ratio"] - 0.01, low=low)) is None
    assert said[5] == (f"TI65: the average close of the last {ti['short_sessions']} sessions more than "
                       f"{ti['min_ratio_exclusive']:g}× that of the last {ti['long_sessions']}, that prior volume more "
                       f"than {ti['min_prior_volume_exclusive']:,} shares.")
    line_at = 100 * ti["min_ratio_exclusive"]
    assert scans.trend_intensity(ti65_frame(line_at + 0.5)) is not None and scans.trend_intensity(ti65_frame(line_at)) is None
    assert scans.trend_intensity(ti65_frame(line_at + 0.5, v=ti["min_prior_volume_exclusive"])) is None
    assert said[6] == (f"MDT: the close more than {mdt['min_ratio_exclusive']:g}× the average close of the last "
                       f"{mdt['avg_sessions']} sessions, that prior volume more than "
                       f"{mdt['min_prior_volume_exclusive']:,} shares.")
    line_at = 100 * mdt["min_ratio_exclusive"]
    assert scans.modified_double_trouble(mdt_frame(line_at + 0.5)) is not None
    assert scans.modified_double_trouble(mdt_frame(line_at)) is None


def test_the_scans_that_decide_nothing_are_stated_as_the_code_computes_them():
    from tests.test_scans import ep_frame, lre_frame
    rules = FULL["rules"]
    ep, big, lre = rules["ep"], rules["ep_9m"], rules["lre"]
    said = items(FULL, "discovery")
    assert said[7] == (
        f"The episodic pivot: the close more than {ep['min_ratio_exclusive']:g}× the previous close, on more than "
        f"{ep['volume_mult_exclusive']:g}× the average volume of the {ep['avg_volume_sessions']} sessions before and at "
        f"least {ep['min_volume']:,} shares; and a volume-only variant, which asks nothing of the day's gain: at "
        f"least {big['min_volume']:,} shares at a price of at least ${big['min_price']:,.2f}.")
    over = 100 * ep["min_ratio_exclusive"] + 0.01
    quiet_volume = ep["min_volume"] // ep["volume_mult_exclusive"] - 10_000        # so the share floor is the line read
    assert scans.episodic_pivot(ep_frame(c=over, v=ep["min_volume"], prior_v=quiet_volume)) is not None
    assert scans.episodic_pivot(ep_frame(c=over - 0.01, v=ep["min_volume"], prior_v=quiet_volume)) is None
    assert scans.episodic_pivot(ep_frame(c=over, v=ep["min_volume"] - 1, prior_v=quiet_volume)) is None
    usual = ep["min_volume"]                                              # so the multiple is the line read
    assert scans.episodic_pivot(ep_frame(c=over, v=usual * ep["volume_mult_exclusive"], prior_v=usual)) is None
    assert scans.episodic_pivot(ep_frame(c=over, v=usual * ep["volume_mult_exclusive"] * 1.01, prior_v=usual)) is not None
    flat_day = 100.0                                                      # the variant asks nothing of the gain
    assert scans.ep_9m(ep_frame(c=flat_day, v=big["min_volume"], prior_v=usual)) is not None
    assert scans.ep_9m(ep_frame(c=flat_day, v=big["min_volume"] - 1, prior_v=usual)) is None
    assert scans.ep_9m(ep_frame(c=big["min_price"], c1=big["min_price"], v=big["min_volume"])) is not None
    assert scans.ep_9m(ep_frame(c=big["min_price"] - 0.01, c1=big["min_price"], v=big["min_volume"])) is None
    assert said[8] == (
        f"The trend-intensity low-risk entry: a trend-intensity ratio of at least {lre['min_ti65']:g}, the session "
        f"before closing under {lre['max_prior_ratio_exclusive']:g}× the session before that, a price of at least "
        f"${lre['min_price']:,.2f} and prior volume of at least {lre['min_prior_volume']:,} shares; and a day that "
        "closes over its own open and over the previous close, on a larger change than the session before made.")
    assert scans.ti65_low_risk_entry(lre_frame()) is not None
    assert scans.ti65_low_risk_entry(lre_frame(o=103.5)) is None         # closes under its own open
    assert scans.ti65_low_risk_entry(lre_frame(c=101.5, o=100.9)) is None  # a smaller change than the day before made
    assert scans.ti65_low_risk_entry(lre_frame(c1=100.0 * lre["max_prior_ratio_exclusive"], c=104.5, o=103.0)) is None
    assert line(FULL, "discovery", "Computed, and deciding nothing") == "Computed, and deciding nothing"


# ------------------------------------------------------------------ the checklist ----
CHECKLIST_LETTERS = quality.LETTERS + quality.EXTRA_CHECKS


def q(key: str):
    return FULL["rules"]["quality"][key]


def asks(letter: str, data: dict | None = None) -> tuple[str, str]:
    """A letter's line under 'What each letter asks': (its ordinary standard, its A+ standard)."""
    found = [li for li in items(FULL if data is None else data, "checklist") if li.startswith(f"{letter}: ")]
    assert len(found) == 1, letter
    ordinary, a_plus = found[0][len(letter) + 2:].split(" At its A+ standard: ")
    return ordinary, a_plus


def test_the_fixture_archives_the_checklist_the_code_runs():
    """Every checklist sentence below is driven through ``quality.assess()``: the numbers the page prints are
    the record's, so the drive is of the record's rules only while the code's are the same."""
    assert {k: v for k, v in quality.RULES.items() if k.startswith("quality.")} == \
        {f"quality.{k}": v for k, v in FULL["rules"]["quality"].items()}


def test_the_base_and_the_leg_are_located_as_the_page_says():
    from tests.test_quality import bar, ideal_bars, run
    base, leg = q("base_search_sessions"), q("leg_search_sessions")
    assert line(FULL, "checklist", "Every reaction candidate is measured.") == (
        "Every reaction candidate is measured. The base and the leg are located before anything is measured, and "
        "where each begins is this project's reading. The base runs from the session after the earliest print of "
        f"the highest high of the {base} sessions before the burst -- the last of them is not searched, so the "
        "session before the burst never opens the base -- through the session before the burst. The leg runs from "
        f"the latest print of the lowest close of the {leg} sessions before the base, to that high.")
    bars = ideal_bars()
    t = len(bars) - 1
    searched = range(t - base, t - 1)                 # the sessions before the burst, the last of them left out
    top = max(bars[i][1] for i in searched)
    peak = min(i for i in searched if bars[i][1] == top)
    a = run(bars)
    assert (a.base["start"], a.base["end"], a.base["high"]) == (peak + 1, t - 1, top)
    again = [list(b) for b in bars]
    again[peak + 4][1] = top                           # the top printed a second time: the earliest print opens it
    assert run(again).base["start"] == peak + 1
    again = [list(b) for b in bars]
    again[t - 1][1] = top + 5                          # a higher high on the session before the burst: not searched
    assert run(again).base["start"] == peak + 1
    again = [list(b) for b in bars]
    again[t - base - 1][1] = top + 5                   # and one a session before the window
    assert run(again).base["start"] == peak + 1
    again[t - base][1] = top + 5                       # the window's first session is searched
    assert run(again).base["start"] == t - base + 1
    # the leg: from the LATEST print of the lowest close of the sessions before the base, to the base's high
    closes = [b[3] for b in bars]
    window = range(a.base["start"] - leg, peak + 1)
    low = min(closes[i] for i in window)
    assert (a.leg["start"], a.leg["end"]) == (max(i for i in window if closes[i] == low), peak)
    assert len([i for i in window if closes[i] == low]) > 1, "the floor prints more than once, so latest decides"
    again = [list(b) for b in bars]
    out = a.base["start"] - leg - 1
    again[out] = bar(again[out][0], again[out][1], 50.0, 60.0, again[out][4])   # a lower close before the window
    assert run(again).leg["start"] == a.leg["start"]


def test_the_checklist_table_is_the_records_own_words_letter_by_letter():
    recorded = {}
    for burst in FULL["bursts"]:
        for c in burst["quality"]["checks"]:
            recorded.setdefault(c["letter"], c)
    assert list(recorded) == list(CHECKLIST_LETTERS)
    rows = table(FULL, "checklist", "The checklist, in the record's words")
    assert rows == [[letter, recorded[letter]["label"],
                     f"{q('weight_' + letter.lower()):g}" if letter in quality.LETTERS
                     else "no points (counts toward the A+ tally only)", recorded[letter]["threshold"]]
                    for letter in CHECKLIST_LETTERS]
    assert len({row[1] for row in rows}) == len(rows) == len({row[3] for row in rows})
    with edited(FULL, ("bursts",), []):
        rows = table(FULL, "checklist", "The checklist, in the record's words")
        assert all(row[1] == row[3] == "(no candidate tonight recorded its words)" for row in rows)


def test_a_passed_letter_earns_its_weight_and_a_partial_half_of_it():
    from tests.test_quality import _check
    said = line(FULL, "checklist", "A passed letter earns its points")
    assert said.startswith("A passed letter earns its points, a partial half. Bands: ")
    assert said.endswith("The weighting is this project's: Bonde publishes no weights or pass count.")
    points = {row[0]: row[2] for row in table(FULL, "checklist", "The checklist, in the record's words")}
    for letter in quality.LETTERS:
        weight = q("weight_" + letter.lower())
        assert points[letter] == f"{weight:g}"
        assert quality.score_of([_check(letter, True)])[0] == weight          # the code pays what the page prints
        assert quality.score_of([_check(letter, False, partial=True)])[0] == weight / 2
        assert quality.score_of([_check(letter, False)])[0] == 0
    for letter in quality.EXTRA_CHECKS:
        assert points[letter] == "no points (counts toward the A+ tally only)"
        score, passes, a_plus = quality.score_of([_check(letter, True, True)])
        assert (score, passes, a_plus) == (0, 0, 1)
    # each letter prints its own weight, not a neighbour's: no two alike once the record's are told apart
    distinct = {letter: 1.25 + n * 0.5 for n, letter in enumerate(quality.LETTERS)}
    with edits(FULL, *[(("rules", "quality", "weight_" + k.lower()), w) for k, w in distinct.items()]):
        rows = table(FULL, "checklist", "The checklist, in the record's words")
        assert {row[0]: row[2] for row in rows if row[0] in distinct} == {k: f"{w:g}" for k, w in distinct.items()}


def test_the_second_day_letter_counts_as_the_page_says():
    from tests.test_quality import check, ideal_bars, others_pass, run, up_days
    up, most = q("up_day_pct_exclusive"), q("max_up_run")
    ordinary, a_plus = asks("2")
    assert ordinary == ("Counting back from the session before the burst until a close that fell, the days that "
                        f"rose more than {up:g}% number at most {most}. A smaller rise is flat: it is not counted "
                        "and does not end the count.")
    assert a_plus == "No such day."
    over = round(up + 0.1, 1)

    def two(pcts):
        bars = ideal_bars()
        up_days(bars, pcts)
        a = run(bars)
        others_pass(a, "2")
        return check(a, "2")
    at = two([up])                                     # a rise of exactly the line is flat: more than, not at least
    assert (at.value["prior_day_pct"], at.value["up_run"], at.passed, at.a_plus) == (up, 0, True, True)
    one = two([over] * most)
    assert (one.value["up_run"], one.passed, one.a_plus) == (most, True, False)      # at most: the line passes
    assert two([over] * (most + 1)).passed is False
    flat = two([over] * (most + 1) + [0.5])            # a smaller rise neither counts nor ends the count
    assert (flat.value["up_run"], flat.passed) == (most + 1, False)
    fell = two([over] * (most + 1) + [-0.5] + [over] * most)                         # a close that fell ends it
    assert (fell.value["up_run"], fell.passed) == (most, True)


#: leg shapes that read exactly at and just under each of L's two lines, measured before they were written down
L_ER_AT = [100.0, 105.0, 102.0, 105.0, 106.0, 103.0, 108.0]
L_ER_UNDER = [100.0, 105.0, 113.0, 108.0, 102.0, 106.0, 114.0]
L_R2_AT = [100.0, 105.0, 103.0, 106.0, 102.0, 103.0, 107.0, 104.0, 109.0, 110.0]
L_R2_UNDER = [100.0, 104.0, 108.0, 103.0, 109.0, 107.0, 104.0, 110.0, 112.0, 110.0]


def test_the_linearity_letter_passes_on_either_line_and_is_unmeasured_on_a_short_leg():
    from tests.test_quality import ZIGZAG_R2_ONLY, check, ideal_bars, run, steps_from
    er, r2, shortest = q("min_er"), q("min_r2"), q("min_leg_sessions")
    ordinary, a_plus = asks("L")
    assert ordinary == ("The leg's efficiency ratio -- its net move over the sum of its daily moves -- is at least "
                        f"{er:g}, or the fit of a straight line to its log closes (R²) is at least {r2:g}. A leg of "
                        f"fewer than {shortest} sessions is unmeasured.")
    assert a_plus == "The ratio and the fit each at its line."

    def leg(closes):
        return check(run(ideal_bars(leg_steps=steps_from(closes))), "L")
    for closes, want_er, want_r2, passed in ((L_ER_AT, er, None, True), (L_ER_UNDER, round(er - 0.01, 2), None, False),
                                             (L_R2_AT, None, r2, True), (L_R2_UNDER, None, round(r2 - 0.01, 2), False)):
        got = leg(closes)
        assert got.value["er"] == want_er if want_er is not None else got.value["er"] < er, got.line()
        assert got.value["r2"] == want_r2 if want_r2 is not None else got.value["r2"] < r2, got.line()
        assert got.passed is passed and got.a_plus is False, got.line()               # at least: each line passes
    # the ratio is the net move over the sum of the daily moves
    moves = [abs(b - a) for a, b in zip(ZIGZAG_R2_ONLY, ZIGZAG_R2_ONLY[1:])]
    assert leg(ZIGZAG_R2_ONLY).value["er"] == round((ZIGZAG_R2_ONLY[-1] - ZIGZAG_R2_ONLY[0]) / sum(moves), 2)
    both = check(run(ideal_bars()), "L")
    assert both.value["er"] >= er and both.value["r2"] >= r2 and both.a_plus is True
    # a leg of fewer sessions than the line is unmeasured, and one of exactly that many is measured
    short = run(ideal_bars(leg_steps=[5.0] * (shortest - 2)))
    assert short.leg["length"] == shortest - 1 and check(short, "L").passed is None and short.vetoes == []
    exact = run(ideal_bars(leg_steps=[5.0] * (shortest - 1)))
    assert exact.leg["length"] == shortest and check(exact, "L").passed is True


def test_the_young_trend_letter_counts_earlier_breakouts_as_the_page_says():
    from tests.test_quality import bar, breakout_leg, check, high_for, ideal_bars, run
    most, pos, ratio = q("max_prior_breakouts"), q("breakout_min_close_pos"), q("burst_ratio")
    search, sma = q("move_search_sessions"), q("move_sma_sessions")
    ordinary, a_plus = asks("Y")
    assert ordinary == (f"The earlier breakouts since the move began number at most {most}. A breakout is a day that "
                        f"closed at least {ratio:g}× the previous close, on more volume than the previous session's, "
                        f"at a close position of at least {pos:g}. The move begins at the lowest close of the "
                        f"{search} sessions before the burst, preferring a close under its own {sma}-session average.")
    assert a_plus == "No earlier breakout."
    assert ratio == scans.BURST_RATIO                  # the checklist counts a breakout on the scan's own ratio

    def young(count, edit=None):
        steps, vols = breakout_leg(count)
        bars = ideal_bars(leg_steps=steps, leg_vols=vols)
        if edit:
            edit(bars, 80 + 4)                         # the first breakout bar of the leg
        return check(run(bars), "Y")
    none, one, two = check(run(ideal_bars()), "Y"), young(most), young(most + 1)
    assert (none.value["breakouts_in_move"], none.passed, none.a_plus) == (0, True, True)
    assert (one.value["breakouts_in_move"], one.passed, one.a_plus) == (most, True, False)
    assert (two.value["breakouts_in_move"], two.passed) == (most + 1, False)

    def close_at(position):
        def edit(bars, i):
            o, h, l, c, v = bars[i]
            bars[i] = bar(o, high_for(l, c, position), l, c, v)
        return edit

    def ratio_at(times):
        def edit(bars, i):
            o, h, l, c, v = bars[i]
            c = round(bars[i - 1][3] * times, 2)
            bars[i] = bar(o, c, l, c, v)               # closes on its high, so only the ratio decides
            assert round(c / bars[i - 1][3], scans.RATIO_DECIMALS) == round(times, scans.RATIO_DECIMALS)
        return edit

    def volume_of(prior):
        def edit(bars, i):
            bars[i][4] = bars[i - 1][4] + prior
        return edit
    assert young(1, close_at(pos)).value["breakouts_in_move"] == 1                   # at least: the line counts
    assert young(1, close_at(round(pos - 0.01, 2))).value["breakouts_in_move"] == 0
    assert young(1, ratio_at(ratio)).value["breakouts_in_move"] == 1
    assert young(1, ratio_at(ratio - 0.002)).value["breakouts_in_move"] == 0
    assert young(1, volume_of(0)).value["breakouts_in_move"] == 0                     # more volume, not as much
    assert young(1, volume_of(1)).value["breakouts_in_move"] == 1
    # the move begins at the lowest close of the window that sits under its own average, not at the lowest close
    bars = ideal_bars()
    closes = [94.0] * 52 + [95.0] + [101.0] * 17 + [96.0] + [101.0] * 9
    for i, c in enumerate(closes):
        bars[i] = bar(c, c + 0.8, c - 0.8, c, bars[i][4])
    t = len(bars) - 1
    y = check(run(bars), "Y")
    window = [b[3] for b in bars][t - search:t]
    assert min(window) == 95.0 and 95.0 > sum(b[3] for b in bars[52 - sma + 1:53]) / sma    # over its own average
    assert y.value["sessions_since_move_start"] == t - 70                             # the dip to 96, under its own


def test_the_day_before_letter_is_a_down_close_or_a_narrow_range():
    from statistics import median
    from tests.test_quality import check, ideal_bars, prior_day, run
    narrow, norm = q("narrow_range_pct_exclusive"), q("narrow_norm_sessions")
    ordinary, a_plus = asks("N")
    assert ordinary == f"The session before the burst closed down, or its range is under {narrow:g}% of its close."
    assert a_plus == f"It closed down and its range is under the median range of the {norm} sessions before it."

    def day(change, range_pct):
        bars = ideal_bars()
        prior_day(bars, round(bars[-3][3] + change, 2), range_pct)
        return bars, check(run(bars), "N")
    _, at = day(+0.2, narrow)                          # an up close at exactly the line is not narrow: under
    assert (at.value["prior_range_pct"], at.value["negative"], at.passed) == (narrow, False, False)
    _, under = day(+0.2, round(narrow - 0.1, 1))
    assert (under.value["negative"], under.passed, under.a_plus) == (False, True, False)   # narrow alone passes
    _, wide = day(-0.2, narrow + 0.5)
    assert (wide.value["negative"], wide.value["narrow"], wide.passed, wide.a_plus) == (True, False, True, False)
    bars, both = day(-0.2, 1.5)                        # down and narrow, but not under the median before it
    before = median(round(100 * (b[1] - b[2]) / b[3], 1) for b in bars[-2 - norm:-2])
    assert both.value["median_range_pct"] == before < 1.5 and both.passed is True and both.a_plus is False
    ideal = check(run(ideal_bars()), "N")
    assert ideal.value["negative"] and ideal.value["prior_range_pct"] < ideal.value["median_range_pct"] and ideal.a_plus


def test_the_base_letter_asks_what_the_page_says():
    from tests.test_quality import (bars_with_tightness, base_with_breakdowns, check, frame, ideal_bars, peak_close,
                                    run, spike_low)
    low, high, part = q("base_min"), q("base_max"), q("partial_base_min")
    downs, ratio, give, tight, norm = (q("max_breakdowns"), q("breakdown_ratio"), q("max_giveback"),
                                       q("max_tightness"), q("tightness_norm_sessions"))
    plus_give, plus_tight, avg = q("a_plus_max_giveback"), q("a_plus_max_tightness"), q("volume_avg_sessions")
    ordinary, a_plus = asks("C")
    assert ordinary == (
        f"The base is {low} to {high} sessions long, its breakdown days (a close at or under {ratio:g}× the previous "
        f"close, whatever its volume) number at most {downs}, it gave back at most {give:g} of the leg (the base's "
        f"high less its low, over the base's high less the leg's low), and its average range is at most {tight:g}× "
        f"that of the {norm} sessions before it. A base shorter than {low} sessions but of at least {part}, or longer "
        f"than {high}, that meets the rest is a partial.")
    assert a_plus == (f"No breakdown day and no day up the burst ratio inside the base, giveback at most "
                      f"{plus_give:g}, tightness at most {plus_tight:g}, and the base's average volume under the "
                      f"leg's and under that of the {avg} sessions before the burst.")

    def length(sessions):
        closes = [round(peak_close() * 0.995, 2)] * (sessions - 1) if sessions <= low else None
        a = run(ideal_bars(base_quiet=sessions - 1, base_closes=closes))
        assert a.base["length"] == sessions
        return check(a, "C").status
    assert [length(n) for n in (low, high, high + 1, part, part - 1)] == ["PASS", "PASS", "PARTIAL", "PARTIAL", "FAIL"]
    assert part == low - 1, "so 'shorter than the band but of at least the partial line' is one length"

    def broken(count):
        return check(run(ideal_bars(leg_steps=[3.0] * 15, base_closes=base_with_breakdowns(count))), "C")
    one = broken(downs)
    assert (one.value["breakdowns"], one.passed, one.a_plus) == (downs, True, False)   # at most; and no A+ with one
    assert broken(downs + 1).passed is False
    # a breakdown day is counted on the price alone: these fall on the same volume as the session before, which the
    # breakdown scan would not count, and one a hair over the ratio is not a breakdown
    bars = ideal_bars(leg_steps=[3.0] * 15, base_closes=base_with_breakdowns(1))
    drop = 80 + 15 + 3
    assert bars[drop][4] == bars[drop - 1][4] and scans.breakdown_4pct(frame(bars[:drop + 1])) is None
    assert round(bars[drop][3] / bars[drop - 1][3], scans.RATIO_DECIMALS) == ratio
    bars[drop][3] = round(bars[drop - 1][3] * (ratio + 0.0005), 2)
    assert check(run(bars), "C").value["breakdowns"] == 0

    def gave(target):
        bars = ideal_bars()
        spike_low(bars, target)
        a = run(bars)
        c = check(a, "C")
        assert c.value["giveback"] == target == round((a.base["high"] - a.base["low"])
                                                       / (a.base["high"] - a.leg["low"]), 2)
        return c
    assert gave(give).passed is True and gave(round(give + 0.01, 2)).passed is False
    assert gave(plus_give).a_plus is True and gave(round(plus_give + 0.01, 2)).a_plus is False

    def ranged(target):
        bars = bars_with_tightness(target)
        a = run(bars)
        start = a.base["start"]
        pcts = [100 * (b[1] - b[2]) / b[3] for b in bars]
        mean = lambda xs: sum(xs) / len(xs)
        by_hand = mean([round(p, 1) for p in pcts[start:a.base["end"] + 1]]) / mean([round(p, 1) for p in pcts[start - norm:start]])
        c = check(a, "C")
        assert c.value["tightness"] == target == round(by_hand, 2)
        return c
    assert ranged(tight).passed is True and ranged(round(tight + 0.01, 2)).passed is False
    assert ranged(plus_tight).a_plus is True and ranged(round(plus_tight + 0.01, 2)).a_plus is False
    # no day up the burst ratio inside the base, and the base's volume under the leg's and under the average's
    closes = base_with_breakdowns(0)
    closes[5] = round(closes[4] * 0.97, 2)
    closes[6] = round(closes[5] * 1.042, 2)
    for i in range(7, 16):
        closes[i] = round(closes[6] + (0.1 if i % 2 else -0.1), 2)
    burst = check(run(ideal_bars(leg_steps=[3.0] * 15, base_closes=closes)), "C")
    assert (burst.value["bursts_in_base"], burst.value["breakdowns"], burst.passed, burst.a_plus) == (1, 0, True, False)
    loud = check(run(ideal_bars(base_vol=1_600_000)), "C")
    assert loud.value["base_volume_vs_leg"] >= 1 and loud.passed and not loud.a_plus
    mid = check(run(ideal_bars(base_vol=1_300_000)), "C")
    assert mid.value["base_volume_vs_leg"] < 1 <= mid.value["base_volume_vs_avg"] and not mid.a_plus
    level = check(run(ideal_bars(base_vol=1_500_000, pre_vol=1_500_000)), "C")
    assert level.value["base_volume_vs_leg"] == level.value["base_volume_vs_avg"] == 1.0 and not level.a_plus  # under
    assert check(run(ideal_bars(base_vol=1_200_000)), "C").a_plus is True


def test_the_close_letter_reads_the_close_position_and_the_open():
    from tests.test_quality import bar, check, ideal_bars, run
    line_, plus, part = q("min_close_pos"), q("a_plus_close_pos"), q("partial_close_pos")
    ordinary, a_plus = asks("H")
    assert ordinary == ("The close is above the open, at a close position -- where the close sits in the day's "
                        f"range, from its low to its high -- of at least {line_:g}. Above the open and from {part:g} "
                        "it is a partial.")
    assert a_plus == f"A close position of at least {plus:g}."

    def close(position):
        bars = ideal_bars(close_pos=position)
        o, h, l, c, v = bars[-1]
        got = check(run(bars), "H")
        assert got.value["close_pos"] == position == round((c - l) / (h - l), 2)       # from its low to its high
        return got.status, got.a_plus
    under = lambda x: round(x - 0.01, 2)
    assert [close(p) for p in (plus, under(plus), line_, under(line_), part, under(part))] == [
        ("PASS", True), ("PASS", False), ("PASS", False), ("PARTIAL", False), ("PARTIAL", False), ("FAIL", False)]
    bars = ideal_bars()
    o, h, l, c, v = bars[-1]
    bars[-1] = bar(c, h, l, c, v)                      # the same close position, opened where it closed
    flat = check(run(bars), "H")
    assert flat.value["close_pos"] >= plus and flat.value["close_above_open"] is False
    assert flat.passed is False and not flat.partial


def test_the_range_letter_compares_the_days_range_with_the_sessions_before_it():
    from tests.test_quality import bar, check, ideal_bars, run
    short, long_, times = q("re_window"), q("re_window_long"), q("min_range_expansion")
    ordinary, a_plus = asks("RE")
    assert ordinary == (f"The burst day's range, as a share of its close, is at least {times:g}× the largest of the "
                        f"prior {short} sessions'.")
    assert a_plus == f"Also of the prior {long_} sessions'."
    bars = ideal_bars(base_range=1.2, prior_range=1.2, burst_range_pct=1.4)
    pcts = [round(100 * (b[1] - b[2]) / b[3], 1) for b in bars]
    at = check(run(bars), "RE")
    assert pcts[-1] == max(pcts[-1 - short:-1]) and at.value["vs_prior_5"] == times                 # as a share of its close
    assert at.passed is True and at.a_plus is True                                                  # at least: the line
    under = check(run(ideal_bars(base_range=1.2, prior_range=1.2, burst_range_pct=1.3)), "RE")
    assert under.value["vs_prior_5"] < times and under.passed is False
    bars = ideal_bars(burst_range_pct=1.5)
    wide = len(bars) - 1 - long_ + 1                   # inside the longer window and outside the shorter
    assert len(bars) - 1 - long_ <= wide < len(bars) - 1 - short
    c = bars[wide][3]
    bars[wide] = bar(bars[wide - 1][3], round(c * 1.01, 2), round(c * 0.99, 2), c, bars[wide][4])
    only = check(run(bars), "RE")
    assert only.value["vs_prior_5"] >= times > only.value["vs_prior_10"] and only.passed is True and only.a_plus is False


def test_the_volume_letter_asks_more_than_the_session_before_and_more_over_a_long_base():
    from tests.test_quality import check, ideal_bars, run
    long_base, times, avg, top, rank = (q("cv_base_sessions_exclusive"), q("cv_min_volume"), q("volume_avg_sessions"),
                                        q("a_plus_max_volume_rank"), q("volume_rank_sessions"))
    ordinary, a_plus = asks("VOL")
    assert ordinary == (f"Volume is above the previous session's. When the base is longer than {long_base} sessions, "
                        f"it must also be at least {times:g}× the average of the {avg} sessions before the burst.")
    assert a_plus == f"Its volume ranks in the top {top} of the last {rank} sessions."
    same = check(run(ideal_bars(burst_vol=600_000)), "VOL")
    assert same.value["volume_vs_prior"] == 1.0 and same.passed is False                 # above, not as much
    assert check(run(ideal_bars(burst_vol=600_001)), "VOL").passed is True

    def over_a_base_of(sessions, volume):
        bars = ideal_bars(base_quiet=sessions - 1, burst_vol=volume)
        a = run(bars)
        assert a.base["length"] == sessions
        return bars, check(a, "VOL")
    bars, at = over_a_base_of(long_base + 1, 1_461_000)
    mean = sum(b[4] for b in bars[-1 - avg:-1]) / avg                                    # the sessions before the burst
    assert bars[-1][4] == times * mean and at.value["cv_required"] is True and at.passed is True   # at least
    _, under = over_a_base_of(long_base + 1, 1_450_000)
    assert under.value["volume_vs_prior"] > 1 and under.value["volume_vs_avg50"] < times and under.passed is False
    _, exact = over_a_base_of(long_base, 700_000)                                        # longer than, not as long
    assert exact.value["cv_required"] is False and exact.passed is True
    for loud, ranked in ((top - 1, True), (top, False)):
        vols = [1_500_000.0] * 15
        vols[:loud] = [5_000_000.0] * loud
        v = check(run(ideal_bars(leg_vols=vols)), "VOL")
        assert v.value["volume_rank_60"] == loud + 1 and v.passed and v.a_plus is ranked
    # the last sessions, the burst day among them: a louder bar that many sessions back is outside the count
    vols = [5_000_000.0] * (top - 1) + [1_500_000.0] * (15 - top + 1)
    for back, want in ((rank, top), (rank - 1, top + 1)):
        bars = ideal_bars(leg_vols=vols)
        bars[len(bars) - 1 - back][4] = 5_000_000.0
        assert check(run(bars), "VOL").value["volume_rank_60"] == want


def test_the_constants_table_lists_each_letters_archived_constants():
    rows = table(FULL, "checklist", "The constants behind each letter")
    assert [row[0] for row in rows] == list(CHECKLIST_LETTERS)
    for (letter, cell), keys, (ordinary, a_plus) in zip(rows, sp.LETTER_KEYS, sp.LETTER_WORDS):
        assert cell == "; ".join(f"{key} = {json.dumps(q(key))}" for key in keys), letter
        named = {name for template in (ordinary, a_plus) for _, name, _, _ in Formatter().parse(template) if name}
        # a letter's row lists the constants its own sentences print (the base's A+ borrows the volume letter's
        # average, and the second-day letter's veto line is printed with the vetoes)
        assert named - {"volume_avg_sessions"} <= set(keys) <= named | {"veto_up_days"}, letter
    assert len({key for keys in sp.LETTER_KEYS for key in keys}) == sum(len(keys) for keys in sp.LETTER_KEYS)


def test_the_bands_and_the_gate_letters_are_the_records_and_grade_as_the_checklist_does():
    bands = [tuple(b) for b in FULL["rules"]["provenance"]["grade_bands"]]
    gates, cap = FULL["rules"]["provenance"]["quality_gate_letters"], FULL["rules"]["provenance"]["quality_gate_cap"]
    need = q("min_a_plus_letters")
    said = line(FULL, "checklist", "A passed letter earns its points")
    (top_floor, top), (_, second) = bands[0], bands[1]
    assert said == (
        "A passed letter earns its points, a partial half. Bands: "
        + ", ".join(f"{grade} from {floor:g}" for floor, grade in bands) + f", {grader.SKIP} under {bands[-1][0]:g}. "
        f"{top} also needs {need} checks at their A+ standard, and is {second} without them; the top bands "
        f"({', '.join(g for _, g in bands[:[g for _, g in bands].index(cap)])}) need {' and '.join(gates)} passed "
        f"outright or the grade is capped at {cap}. The weighting is this project's: Bonde publishes no weights or "
        "pass count.")
    assert bands == [tuple(b) for b in grader.GRADE_BANDS] and tuple(gates) == quality.GRADE_GATE_LETTERS
    assert cap == quality.GATE_CAP and need == quality.MIN_A_PLUS_LETTERS
    every = len(CHECKLIST_LETTERS)
    for floor, grade in bands:                         # from: a band's floor earns the band, a step under it does not
        assert quality.grade_of(floor, every, False) == grade
        assert quality.grade_of(floor - 0.25, every, False) != grade
    assert quality.grade_of(bands[-1][0] - 0.25, every, False) == grader.SKIP
    assert quality.grade_of(top_floor, need, False) == top and quality.grade_of(top_floor, need - 1, False) == second
    gated = [g for _, g in bands[:[g for _, g in bands].index(cap)]]
    for floor, grade in bands:                         # the gate letters guard the bands over the cap, and no other
        assert quality.grade_of(floor, every, False, False) == (cap if grade in gated else grade)
    # the gate is those letters passed outright: a partial close on a frame that scores into the top band is capped
    from tests.test_quality import check, ideal_bars, run, up_days
    partial = run(ideal_bars(close_pos=round(q("min_close_pos") - 0.05, 2)))
    assert check(partial, "H").status == "PARTIAL" and partial.score >= top_floor and partial.grade == cap
    bars = ideal_bars()
    up_days(bars, [1.1] * (q("max_up_run") + 1))
    failed = run(bars)
    assert check(failed, "2").passed is False and failed.vetoes == [] and failed.score >= bands[1][0]
    assert failed.grade == cap
    # the record's own bands, letters and cap print, each in its place
    with edits(FULL, (("rules", "provenance", "grade_bands"), [[9.5, "A+"], [8.25, "A"], [7, "B"], [5.5, "C"]]),
               (("rules", "provenance", "quality_gate_letters"), ["L", "Y"]),
               (("rules", "provenance", "quality_gate_cap"), "A"),
               (("rules", "quality", "min_a_plus_letters"), 6)):
        moved = line(FULL, "checklist", "A passed letter earns its points")
        assert ("Bands: A+ from 9.5, A from 8.25, B from 7, C from 5.5, skip under 5.5. A+ also needs 6 checks at "
                "their A+ standard, and is A without them; the top bands (A+) need L and Y passed outright or the "
                "grade is capped at A.") in moved


def test_the_two_vetoes_fire_as_the_page_says_and_make_the_grade_skip():
    from tests.test_quality import CHOP_BOTH_FAIL, check, ideal_bars, run, steps_from, up_days
    closes, er, r2, shortest = q("veto_up_days"), q("min_er"), q("min_r2"), q("min_leg_sessions")
    recorded = {}
    for burst in FULL["bursts"]:
        for c in burst["quality"]["checks"]:
            recorded.setdefault(c["key"], c)
    assert line(FULL, "checklist", "Vetoes (") == (
        f"Vetoes ({', '.join(quality.VETO_NAMES)}): {quality.VETO_UP_DAYS_NAME} at {closes} or more rising closes in a "
        f"row into the burst, of any size; {quality.VETO_NOT_LINEAR} when the prior leg's efficiency ratio is under "
        f"{er:g} and its R² under {r2:g} (either at its line passes; a leg of fewer than {shortest} sessions is "
        f"unmeasured, and no veto). A veto makes the grade {grader.SKIP} whatever the score. Tonight's records state "
        f"them as: 2 — {recorded['two_days']['threshold']}; L — {recorded['linearity']['threshold']}.")

    def rising(count):
        bars = ideal_bars()
        up_days(bars, [0.2] * count)                   # of any size: none of these counts as an up day for letter 2
        return run(bars)
    vetoed, clear = rising(closes), rising(closes - 1)
    assert check(vetoed, "2").value["up_closes"] == closes and check(vetoed, "2").passed is True
    assert vetoed.vetoes == [quality.VETO_UP_DAYS_NAME] and vetoed.grade == grader.SKIP
    assert vetoed.score == sum(quality.WEIGHTS.values()), "whatever the score: this frame scores every point"
    assert clear.vetoes == [] and clear.grade != grader.SKIP
    chop = run(ideal_bars(leg_steps=steps_from(CHOP_BOTH_FAIL)))
    assert chop.vetoes == [quality.VETO_NOT_LINEAR] and chop.grade == grader.SKIP
    for either in (L_ER_AT, L_R2_AT):                  # either at its line passes, and is no veto
        assert run(ideal_bars(leg_steps=steps_from(either))).vetoes == []
    for neither in (L_ER_UNDER, L_R2_UNDER):
        assert run(ideal_bars(leg_steps=steps_from(neither))).vetoes == [quality.VETO_NOT_LINEAR]
    short = run(ideal_bars(leg_steps=[5.0] * (shortest - 2)))
    assert check(short, "L").passed is None and short.vetoes == []
    assert quality.grade_of(sum(quality.WEIGHTS.values()), len(CHECKLIST_LETTERS), True) == grader.SKIP
    with edited(FULL, ("bursts",), []):                # no candidate, so no recorded words to quote
        assert line(FULL, "checklist", "Vetoes (").endswith("A veto makes the grade skip whatever the score.")


def test_what_is_noted_on_each_row_is_noted_as_the_page_says_and_decides_nothing():
    from tests.test_quality import breakout_leg, ideal_bars, run
    said = items(FULL, "checklist")[-4:]
    sma, run_up = q("extension_sma_sessions"), q("run_up_sessions")
    cheap, gain = q("low_price_exclusive"), q("high_gain_pct")
    last, within, later = q("history_max_breakouts"), q("history_sessions"), q("history_follow_sessions")
    fast, quick = q("fast_leg_min_gain_pct"), q("fast_leg_max_sessions")
    assert said == [
        f"Extension over the {sma}-session average, and the run-up over {run_up} sessions.",
        f"A price under ${cheap:,.2f}, and a burst day up {gain:g}% or more.",
        f"Of the last {last} earlier burst days in {within} sessions, how many closed higher {later} sessions later.",
        f"A leg of {fast:g}% or more in {quick} sessions or fewer."]
    assert lines_of(FULL, "checklist")[-5] == "Noted on each row, deciding nothing"
    bars = ideal_bars()
    closes = [b[3] for b in bars]
    extension = round(100 * (closes[-1] / (sum(closes[-sma:]) / sma) - 1), 1)
    ran = round(100 * (closes[-1] / closes[-1 - run_up] - 1), 1)
    ideal = run(bars)
    assert f"extension: close {extension}% vs its {sma}-SMA, {ran}% over {run_up} sessions" in ideal.notes
    at, under = run(ideal_bars(burst_gain=gain)), run(ideal_bars(burst_gain=round(gain - 0.1, 1)))
    assert at.burst["gain_pct"] == gain and any("worst cell" in n for n in at.notes)             # or more
    assert not any("worst cell" in n for n in under.notes)
    assert (at.grade, at.score, at.vetoes) == (under.grade, under.score, under.vetoes)             # deciding nothing

    def priced(close):
        scale = close / bars[-1][3]
        return run([[round(x * scale, 4) if i < 4 else x for i, x in enumerate(b)] for b in bars])
    assert any("explosive" in n for n in priced(cheap - 0.01).notes)
    assert not any("explosive" in n for n in priced(cheap).notes)                                  # under, not at
    steps, vols = breakout_leg(2)
    worked = run(ideal_bars(leg_steps=steps, leg_vols=vols))
    assert any(n.startswith(f"prior breakouts worked 2 of 2 (closed higher {later} sessions later, last {last} in "
                            f"{within} sessions)") for n in worked.notes)
    assert not any(n.startswith("prior breakouts") for n in ideal.notes)
    quick_leg = run(ideal_bars(leg_steps=[2.0] * (quick - 1)))
    assert quick_leg.leg["length"] == quick and quick_leg.leg["gain_pct"] >= fast
    assert any("first leg of" in n for n in quick_leg.notes)                                       # or fewer
    longer = run(ideal_bars(leg_steps=[2.2] * quick))
    assert longer.leg["length"] == quick + 1 and longer.leg["gain_pct"] >= fast
    assert not any("first leg of" in n for n in longer.notes)
    slower = run(ideal_bars(leg_steps=[1.5] * (quick - 1)))
    assert slower.leg["gain_pct"] < fast and not any("first leg of" in n for n in slower.notes)


# ---------------------------------------------------------------------- admission ----
def _routed(scan: str, **passed) -> dict:
    """A candidate row as the admission reads one: its route and its two expansion checks."""
    return {"ticker": "T", "scan": scan, "quality": {"checks": [
        {"letter": letter, "key": key, "passed": passed.get(letter, True)} for letter, key in admission.DOLLAR_CHECKS]}}


def test_the_admission_admits_the_burst_routes_and_a_dollar_day_with_both_checks():
    rules = FULL["rules"]["admission"]
    lines = lines_of(FULL, "admission")
    assert lines[0] == f"{rules['policy']} (version {rules['version']}), the owner's decision."
    said = items(FULL, "admission")
    assert said == [
        f"A candidate the burst scan found (a route of {', '.join(rules['burst_routes'])}) is admitted.",
        "A candidate only the dollar scan found is admitted only when its checklist checks RE (range expansion) and "
        "VOL (higher volume) passed. A check that could not be read is not a pass.",
        "A candidate that is not admitted keeps its checklist grade as research. It gets no plan, no ticket and no "
        "chart read. Admission is never a grade."]
    assert rules["dollar_checks"] == [letter for letter, _ in admission.DOLLAR_CHECKS] == ["RE", "VOL"]
    assert dict(admission.DOLLAR_CHECKS) == {"RE": "range_expansion", "VOL": "higher_volume"}
    for route in rules["burst_routes"]:                # a burst route is admitted whatever its checks
        assert admission.block(_routed(route, RE=False, VOL=False))["admitted"] is True
    dollar = admission.DOLLAR_ROUTE
    assert dollar not in rules["burst_routes"]
    assert admission.block(_routed(dollar))["admitted"] is True
    for letter in rules["dollar_checks"]:              # each check alone stops it, failed or unread
        assert admission.block(_routed(dollar, **{letter: False}))["admitted"] is False
        assert admission.block(_routed(dollar, **{letter: None}))["admitted"] is False
    assert admission.block({"ticker": "T", "scan": dollar, "quality": {"checks": []}})["admitted"] is False


def test_a_name_the_admission_stops_keeps_its_grade_and_gets_no_plan_and_no_read():
    session = date.fromisoformat(FULL["run"]["session"])
    ticket = copy.deepcopy(next(b for b in FULL["bursts"] if b["ticker"] in FULL["trades"]))
    stopped = copy.deepcopy(ticket)
    stopped["scan"] = admission.DOLLAR_ROUTE
    for c in stopped["quality"]["checks"]:
        if c["letter"] == "RE":
            c["passed"], c["status"] = False, "FAIL"
    stopped["admission"] = admission.block(stopped)
    assert stopped["admission"]["admitted"] is False
    grade = stopped["grade"]
    band = tuple(FULL["rules"]["pipeline"]["trade_grades"])
    for row, planned in ((ticket, True), (stopped, False)):
        trades, _, _ = pipeline._make_plans([row], plan.Account(), FULL["breadth"]["regime"], 0, session,
                                            require_reader=True)
        assert (row["plan"] is not None) is planned and (trades == [row["ticker"]]) is planned
    assert stopped["grade"] == grade and "grade" not in stopped["admission"]          # admission is never a grade
    decisions, chosen = review_selection.select([stopped], session, max_reads=FULL["rules"]["pipeline"]["max_reads"],
                                                admitted=band, research_grades=band)
    assert chosen == [] and decisions[stopped["ticker"]]["research_pool"] is False     # no chart read, research or not
    assert decisions[stopped["ticker"]]["blockers"] == [review_selection.ROUTE_BLOCKER]


def test_a_record_from_before_the_admission_says_it_did_not_exist():
    with edited(FULL, ("rules", "admission")):
        assert lines_of(FULL, "admission") == [
            "This record's rules archive no admission family: the discovery admission did not exist when it was made, "
            "and none of the code's numbers for it are printed."]


# -------------------------------------------------------------------- chart reads ----
from tests.test_grader import claude  # noqa: E402,F401  the scripted chart-reader double, a fixture


def _feasible(ticker: str, grade: str = "A+", score: float = 9.0) -> dict:
    """A row the review selection reads as feasible: in the band, no veto, admitted, a preview with an order."""
    row = {"ticker": ticker, "grade_mechanical": grade, "grade": grade, "score": score, "vetoes": [],
           "scan": admission.BURST_ROUTES[0], "quality": {"checks": []},
           "plan": {"kind": "burst", "eligible": True, "shares": 5, "action": plan.ORDER_ACTIONS[0],
                    "event_risk": {"blocked": False}}}
    row["admission"] = admission.block(row)
    return row


def _dollar_only(row: dict) -> None:
    row["scan"] = admission.DOLLAR_ROUTE
    row["admission"] = admission.block(row)


#: what fails each condition of a feasible candidate, stated in the row's own fields
INFEASIBLE = {
    "grade_not_admitted": lambda row: row.update(grade_mechanical="B", grade="B"),
    "quality_veto": lambda row: row.update(vetoes=[quality.VETO_UP_DAYS_NAME]),
    "route_not_admitted": _dollar_only,
    "preview_unavailable": lambda row: row.update(plan=None),
    "known_event": lambda row: row["plan"].update(event_risk={"blocked": True}),
    "plan_withheld": lambda row: row["plan"].update(eligible=False),
    "no_whole_share": lambda row: row["plan"].update(shares=0),
    "no_order": lambda row: row["plan"].update(action="no_order"),
}


def _selection(rows, *, reads=None, admitted=None, research=None, policy=None):
    rules = FULL["rules"]
    band = tuple(rules["pipeline"]["trade_grades"])
    return review_selection.select(
        rows, FULL["run"]["session"], max_reads=rules["pipeline"]["max_reads"] if reads is None else reads,
        admitted=band if admitted is None else admitted, research_grades=band if research is None else research,
        policy=policy or rules["review_selection"]["policy"])


def test_the_selection_reads_feasible_candidates_first_in_the_records_order_up_to_the_budget():
    rules, budget = FULL["rules"]["review_selection"], FULL["rules"]["pipeline"]["max_reads"]
    assert lines_of(FULL, "reader")[0] == (f"{rules['policy']} (version {rules['version']}) chooses which candidates "
                                           f"the chart reader reads, at most {budget} a night.")
    conditions = [sp.FEASIBLE_WORDS[b] for b in review_selection.BLOCKERS_BY_POLICY[rules["policy"]]]
    assert items(FULL, "reader")[0] == (
        f"The feasible candidates come before any other, in the order {rules['order']} (grades ranked "
        f"{' over '.join(rules['grade_order'])}). A candidate is feasible when all of these hold: "
        f"{'; '.join(conditions)} (review_selection.blockers()). In the record's words, feasibility is: "
        f"{rules['feasibility']}.")
    assert rules["order"] == "mechanical_grade,descending_score,ticker"
    # the order: the better mechanical grade, then the higher score, then the ticker; a name that is not feasible
    # waits behind every feasible one whatever it scored
    rows = [_feasible("Z", "A+", 8.0), _feasible("M", "A+", 9.5), _feasible("C", "A+", 9.5), _feasible("B", "A", 9.9),
            _feasible("R", "A+", 9.9)]
    INFEASIBLE["quality_veto"](rows[-1])
    decisions, chosen = _selection(rows)
    assert chosen == ["C", "M", "Z", "B", "R"] and decisions["R"]["feasible"] is False
    assert rules["grade_order"] == list(grader.GRADES)
    # each condition, alone, is what makes a candidate infeasible, and the page lists the policy's own
    assert review_selection.blockers(_feasible("T"), ("A+", "A"), policy=rules["policy"]) == []
    assert list(INFEASIBLE) == list(review_selection.BLOCKERS_BY_POLICY[rules["policy"]]) == list(sp.FEASIBLE_WORDS)
    for blocker, fail in INFEASIBLE.items():
        row = _feasible("T")
        fail(row)
        assert review_selection.blockers(row, ("A+", "A"), policy=rules["policy"]) == [blocker], blocker
    # at most the budget: the feasible candidates past it are not read, and no research read is added to them
    many = [_feasible(f"T{n:02d}") for n in range(budget + 2)] + [_feasible("VETO")]
    INFEASIBLE["quality_veto"](many[-1])
    decisions, chosen = _selection(many)
    assert chosen == [f"T{n:02d}" for n in range(budget)]
    assert decisions[f"T{budget:02d}"]["selected"] is False and decisions["VETO"]["selected"] is False


def test_the_research_reads_are_the_ranked_one_and_the_rotation_and_make_no_ticket_by_themselves():
    rules = FULL["rules"]["review_selection"]
    most, ranked = rules["research_max"], rules["ranked_research"]
    assert items(FULL, "reader")[1] == (
        f"Then at most {most} research reads, {ranked} by rank and the rest by the rotation {rules['rotation']}, "
        f"from the pool: {rules['research_pool']}. A research read cannot produce a ticket by itself.")
    assert rules["rotation"] == "sha256(policy|measured_session|ticker),ticker" and (most, ranked) == (2, 1)
    session, policy = FULL["run"]["session"], rules["policy"]
    digest = lambda t: hashlib.sha256(f"{policy}|{session}|{t}".encode()).hexdigest()
    # six names of the pool, scored so that the rank and the rotation disagree about every one of them
    by_digest = sorted(("QA", "QB", "QC", "QD", "QE", "QF"), key=lambda t: (digest(t), t))
    pool = [_feasible(t, "A+", 9.0 - n / 10) for n, t in enumerate(reversed(by_digest))]
    for row in pool:
        INFEASIBLE["plan_withheld"](row)
    decisions, chosen = _selection(pool)
    rotated = by_digest[:most - ranked]
    assert chosen == [row["ticker"] for row in pool[:ranked]] + rotated and len(chosen) == most
    assert rotated != [row["ticker"] for row in pool[ranked:most]], "the rank would have chosen another name"
    assert [decisions[t]["purpose"] for t in chosen] == ["research_ranked"] + ["research_rotating"] * (most - ranked)
    # the pool: an infeasible name whose mechanical grade is a trade grade and that the admission admits
    band = tuple(FULL["rules"]["pipeline"]["trade_grades"])
    yellow = tuple(FULL["rules"]["pipeline"]["yellow_grades"])
    below = next(g for g in band if g not in yellow)
    out_of_band, stopped, low = _feasible("BAND", below), _feasible("ROUTE"), _feasible("LOW", "B")
    _dollar_only(stopped)
    INFEASIBLE["plan_withheld"](low)
    decisions, chosen = _selection([out_of_band, stopped, low], admitted=yellow)
    assert {t: d["research_pool"] for t, d in decisions.items()} == {"BAND": True, "ROUTE": False, "LOW": False}
    assert chosen == ["BAND"]
    # a research read is of a name some gate already stops, and the planner asks that gate again after the read
    session_date = date.fromisoformat(session)
    ticket = copy.deepcopy(next(b for b in FULL["bursts"] if b["ticker"] in FULL["trades"]))
    assert reader_coverage.accepted(ticket)
    vetoed = copy.deepcopy(ticket)
    vetoed["vetoes"] = [quality.VETO_UP_DAYS_NAME]
    for row, planned in ((ticket, True), (vetoed, False)):
        pipeline._make_plans([row], plan.Account(), FULL["breadth"]["regime"], 0, session_date, require_reader=True)
        assert (row["plan"] is not None) is planned


def test_a_ticket_needs_an_accepted_review_and_the_reader_can_only_lower_a_grade(claude, tmp_path):
    from tests.test_analyst_prompt import planner_asks
    from tests.test_grader import SYSTEM, _metrics_of, metrics
    policy = FULL["rules"]["pipeline"]["reader_policy"]
    assert line(FULL, "reader", "What a read is needed for") == (
        f"What a read is needed for ({policy}): a burst ticket needs an accepted review. The reader sees a chart and "
        "the recorded measurements; it may confirm a grade or lower it and never raise it (grader.final_grade()). A "
        "name with no accepted review keeps its grade as research and gets no ticket.")
    for n, mechanical in enumerate(grader.GRADES):     # confirm or lower, never raise
        for m, returned in enumerate(grader.GRADES):
            assert grader.final_grade(mechanical, returned) == grader.GRADES[max(n, m)]
    assert planner_asks(reviewed=True)[0] == "ticket_rule" and planner_asks(reviewed=False) == ["allocation"]
    unread = copy.deepcopy(next(b for b in FULL["bursts"] if b["ticker"] in FULL["trades"]))
    unread["claude"] = {**unread["claude"], "source": grader.SOURCE_FALLBACK, "error": "RuntimeError: scripted"}
    grade = unread["grade"]
    trades, _, _ = pipeline._make_plans([unread], plan.Account(), FULL["breadth"]["regime"], 0,
                                        date.fromisoformat(FULL["run"]["session"]), require_reader=True)
    assert trades == [] and unread["plan"] is None and unread["grade"] == grade
    # what the reader is sent: the chart, and the recorded measurements
    chart = tmp_path / "AAA.png"
    chart.write_bytes(b"\x89PNG\r\n\x1a\n a chart's bytes: the request carries them, the double never looks")
    sent = metrics()
    grader.grade_candidate("AAA", sent, str(chart), SYSTEM)
    content = claude.calls[0]["messages"][0]["content"]
    assert content[0]["type"] == "image" and _metrics_of(claude.calls[0]) == sent


def test_the_request_names_the_scan_that_found_the_candidate_and_which_rules_apply():
    from src import discovery
    version = FULL["rules"]["grading"]["discovery_version"]
    assert line(FULL, "reader", "The request tells the reader") == (
        "The request tells the reader which scan found the candidate and which of that scan's rules apply to it "
        f"(discovery contract version {version}).")
    assert version == discovery.VERSION
    found = {burst["scan"]: burst for burst in FULL["bursts"]}
    assert admission.DOLLAR_ROUTE in found, "the fixture night has a name only the dollar scan found"
    only = discovery.contract(found[admission.DOLLAR_ROUTE])
    assert only["admitted_by"] == ["dollar"] and set(only["applicable_rules"]) == {"dollar"}
    assert set(only["inapplicable_rules"]) == {"burst"}                   # the burst scan's rules do not apply to it
    assert discovery.instruction(only) and "dollar" in discovery.instruction(only)


def _finding(criterion: str, letter: str, status: str = "FAIL") -> dict:
    source, _ = reader_authority.CRITERIA[criterion]
    return {"criterion": criterion, "source": source, "observation": reader_authority.OBSERVATIONS[criterion][0],
            "evidence": [{"path": f"checks.{letter}.status", "value": status}]}


def _evidence(status: str = "FAIL") -> dict:
    return {"quality_grade": "A+", "reader_evidence": {"version": reader_authority.VERSION, "checks": {
        letter: {"status": status, "values": {}} for letter in CHECKLIST_LETTERS}}}


def test_a_reply_that_lowers_a_grade_cites_only_what_its_criterion_may_and_is_refused_whole_otherwise(claude, tmp_path):
    from tests.test_reader_hae_retained import PUBLICATIONS as RETAINED, metrics_of, reply_of, row_of
    grading = FULL["rules"]["grading"]
    assert line(FULL, "reader", "A reply that lowers a grade") == (
        "A reply that lowers a grade must cite recorded evidence its criterion allows (reader authority version "
        f"{grading['reader_authority_version']}, request version {grading['reader_request_version']}). A reply that "
        "does not is refused whole (reader_authority.validate()) and is not asked again: the mechanical grade stands "
        "and no ticket follows. The checks each criterion may cite, in the code as it stands:")
    rows = table(FULL, "reader", "What each criterion may cite")
    assert [row[0] for row in rows] == list(reader_authority.CRITERIA) and len(rows) > 1
    for criterion, cell in rows:                       # the table is what the validator admits, check by check
        may = cell.split(", ")
        for letter in CHECKLIST_LETTERS:
            reply = {"grade": "B", "reason": "a lower grade", "findings": [_finding(criterion, letter)]}
            if letter in may:
                assert reader_authority.validate(reply, _evidence(), chart_seen=True)
            else:
                with pytest.raises(reader_authority.ReaderAuthorityError, match="evidence outside criterion authority"):
                    reader_authority.validate(reply, _evidence(), chart_seen=True)
    assert {letter for _, cell in rows for letter in cell.split(", ")} == set(CHECKLIST_LETTERS)
    # a lower grade with no finding is refused, and the same grade needs none
    with pytest.raises(reader_authority.ReaderAuthorityError, match="downgrade lacks source-grounded findings"):
        reader_authority.validate({"grade": "B", "reason": "lower", "findings": []}, _evidence(), chart_seen=True)
    assert reader_authority.validate({"grade": "A+", "reason": "", "findings": []}, _evidence(), chart_seen=True) == []
    # a real refused reply, retained: one call, no second ask, the fallback row, and no ticket under any light
    pub = RETAINED[0]
    row = row_of(pub)
    claude.replies(reply_of(row))
    chart = tmp_path / "HAE.png"
    chart.write_bytes(b"\x89PNG\r\n\x1a\n a chart's bytes")
    result = grader.grade_candidate("HAE", metrics_of(row), str(chart), "system prompt")
    assert len(claude.calls) == 1 and result["provenance"]["source"] == grader.SOURCE_FALLBACK
    assert "evidence outside criterion authority" in result["provenance"]["error"]
    mechanical = row["grade_mechanical"]
    assert row["grade"] == mechanical, "the mechanical grade stands"
    trades, _, _ = pipeline.make_plans([row], {}, plan.Account(**pub["account"]), {"verdict": "green", "size_multiplier": 1.0},
                                       0, date(2026, 10, 8))
    assert trades == [] and row["plan"] is None
    with edited(FULL, ("rules", "pipeline", "reader_policy")):               # before the accepted-review rule
        assert "the mechanical grade stands. The checks" in line(FULL, "reader", "A reply that lowers a grade")


def test_a_failed_request_is_retried_and_a_refused_one_is_not(claude):
    from tests.test_grader import REFUSED_REQUEST, SYSTEM, candidates, metrics
    assert line(FULL, "reader", "A request that fails in transit") == (
        f"A request that fails in transit is tried at most {grader.ATTEMPTS} times; a request the API refuses as "
        f"invalid is not retried, and after {grader.REQUEST_OUTAGE_AFTER} refused alike the rest are not asked.")
    claude.replies(RuntimeError("Error code: 503 - overloaded"))
    grader.grade_candidate("AAA", metrics(), None, SYSTEM)
    assert len(claude.calls) == grader.ATTEMPTS
    claude.calls.clear()
    claude.replies(RuntimeError(REFUSED_REQUEST))
    grader.grade_candidate("AAA", metrics(), None, SYSTEM)
    assert len(claude.calls) == 1
    claude.calls.clear()
    names = grader.REQUEST_OUTAGE_AFTER + 3
    rows = grader.grade_all(candidates(*[9] * names), SYSTEM, max_calls=names)
    assert len(claude.calls) == grader.REQUEST_OUTAGE_AFTER                  # the rest are not asked
    assert [len(r["provenance"].get("attempts") or []) for r in rows] == \
        [1] * grader.REQUEST_OUTAGE_AFTER + [0] * (names - grader.REQUEST_OUTAGE_AFTER)


def _reads(refused: int, requested: int, *, other: int = 0, grade: str = "B") -> dict:
    """A night's reads block: ``refused`` replies refused by reader authority, ``other`` lost another way."""
    rules = FULL["rules"]["pipeline"]
    lost = [{"source": "fallback", "error": grader._error_text(reader_authority.ReaderAuthorityError("refused"))}] * refused \
        + [{"source": "fallback", "error": grader._error_text(grader.ScoreFormatError("no scoreable JSON object"))}] * other
    rows = [{"ticker": f"T{i}", "grade": grade, "vetoes": [], "claude": lost[i] if i < len(lost) else {"source": "claude"}}
            for i in range(requested)]
    return reader_coverage.reads(rows, admitted_grades=tuple(rules["trade_grades"]),
                                 refusal_fraction=rules["reader_refusal_fraction"],
                                 refusal_min=rules["reader_refusal_min"], version=rules["reads_version"])


def test_refused_replies_are_tolerated_up_to_the_records_share_and_its_floor():
    rules = FULL["rules"]["pipeline"]
    share, floor = rules["reader_refusal_fraction"], rules["reader_refusal_min"]
    assert line(FULL, "reader", "Status only:") == (
        f"Status only: refused replies up to {share * 100:g}% of the night's reads, rounded down -- or up to {floor} "
        "where that is more, a floor that never reaches every read -- do not degrade the night, while every other "
        "read was accepted and no refused name is a name the light would have planned. A night with no accepted read "
        "is unavailable, whatever refused it.")
    budget = rules["max_reads"]
    most = math.floor(budget * share)
    assert most > floor and (budget + 1) * share != math.floor((budget + 1) * share)
    assert _reads(most, budget)["verdict"] == "tolerated" and _reads(most + 1, budget)["verdict"] == "partial"
    assert _reads(most, budget + 1)["verdict"] == "tolerated"                  # rounded down: a part of a read is none
    assert _reads(most + 1, budget + 1)["verdict"] == "partial"
    few = floor + 1                                    # too few reads for the share to reach one: the floor does
    assert math.floor(few * share) < floor and _reads(floor, few)["verdict"] == "tolerated"
    assert _reads(few, few)["verdict"] == "unavailable" and _reads(floor, floor)["verdict"] == "unavailable"
    assert reader_coverage._limit(floor, share, floor) == floor - 1          # never every read
    assert _reads(1, budget, other=1)["verdict"] == "partial"                  # another read was lost another way
    in_band = rules["trade_grades"][0]
    planned = _reads(1, budget, grade=in_band)                                 # the light would have planned it
    assert planned["refused_admissible"] == ["T0"] and planned["verdict"] == "partial"
    with edited(FULL, ("rules", "pipeline", "reader_refusal_min")):          # a record from before the floor
        said = line(FULL, "reader", "Status only:")
        assert "rounded down do not degrade the night" in said and "floor that never" not in said
        assert said.endswith("This record's rules archive no pipeline.reader_refusal_min: a floor under that share "
                             "of the reads did not exist when it was made.")
    assert reader_coverage._limit(few, share) == 0, "and without a floor the share alone tolerates none of so few"


def test_tonights_reads_line_is_the_records_own_counts_each_in_its_place():
    assert line(FULL, "reader", "Tonight: the model") == (
        "Tonight: the model claude-sonnet-4-6; 4 of 4 reads done (the reads block's verdict: complete); of 7 "
        "discovered, 3 feasible, 1 in the research pool, 4 requested, 8 reads unused.")
    run = FULL["run"]
    assert (run["model"], run["reads"]["done"], run["reads"]["requested"], run["reads"]["verdict"]) == \
        ("claude-sonnet-4-6", 4, 4, "complete")
    told = {"discovered": 31, "feasible": 17, "research_pool": 5, "requested": 9, "unused_capacity": 3}
    with edits(FULL, (("run", "model"), "another-model"), (("run", "reads", "done"), 6),
               (("run", "reads", "requested"), 11), (("run", "reads", "verdict"), "partial"),
               *[(("run", "review_selection", key), value) for key, value in told.items()]):
        assert line(FULL, "reader", "Tonight: the model") == (
            "Tonight: the model another-model; 6 of 11 reads done (the reads block's verdict: partial); of 31 "
            "discovered, 17 feasible, 5 in the research pool, 9 requested, 3 reads unused.")
    with edits(FULL, (("run", "reads"), {}), (("run", "review_selection"), {})):
        assert not [ln for ln in lines_of(FULL, "reader") if ln.startswith("Tonight: the model")]


def test_a_reads_block_with_no_verdict_is_said_to_carry_no_sentence_never_to_have_had_no_shortfall():
    """The pipeline's reads block carries a verdict and writes a sentence only for a shortfall; a block from
    before that rule (the 22 September publication's ``{requested, done, unavailable_reason}``) carries neither,
    and the page says only that it carries no sentence: never that it writes one only for a shortfall beside
    0 of 12 reads done."""
    shortfall = "Tonight: the reads block writes a sentence only for a shortfall, and carries none."
    none = "Tonight: this record carries no reads sentence."
    reads = FULL["run"]["reads"]
    assert "verdict" in reads and not reads.get("sentence")               # the pipeline's block: a verdict, no sentence
    assert shortfall in lines_of(FULL, "reader") and none not in lines_of(FULL, "reader")
    old = {"requested": 12, "done": 0, "unavailable_reason": "see problems"}
    with edited(FULL, ("run", "reads"), old):
        said = lines_of(FULL, "reader")
        assert none in said and shortfall not in said
        assert line(FULL, "reader", "Tonight: the model").startswith("Tonight: the model claude-sonnet-4-6; 0 of 12 "
                                                                       "reads done")


# ---------------------------------------------------------------------- the gates ----
GATE_OPENS = {key: words for key, words, _, _, _ in sp.GATES}


def gate_lines(data: dict) -> dict:
    """The page's gates, in the page's order: each gate's key by the words its line opens with."""
    out = {}
    for said in items(data, "gates"):
        named = [key for key, words in GATE_OPENS.items() if said.startswith(words)]
        assert len(named) == 1 and named[0] not in out, said
        out[named[0]] = said
    return out


def _sized(shares: int = 10, **over) -> dict:
    """A constructed burst plan as the allocation reads one."""
    return {"ticker": "AAA", "kind": "burst", "eligible": True, "action": plan.ORDER_ACTIONS[0], "shares": shares,
            "position_usd": 500.0, "risk_usd": 20.0, "risk_per_share": 2.0, **over}


def _stage(p: dict, *, held: int = 0, occupied=(), committed: float = 0.0) -> str:
    """Where the funnel names a constructed plan, after the allocation's own budget."""
    budget = plan.cash_budget([p], plan.Account(), open_positions=held, open_committed_usd=committed,
                              open_symbols=occupied)
    return funnel_rules._planned_stage(allocation.apply(p, budget), budget, [], "burst", p["ticker"])


def test_the_gates_are_listed_in_the_order_the_run_asks_them():
    from tests.test_analyst_prompt import gate_decisions
    said = gate_lines(FULL)
    assert list(said) == [key for key, *_ in sp.GATES] == [
        "grade", "veto", "route", "review", "ticket_rule", "whole_share", "event", "allocation"]
    assert line(FULL, "gates", "A reaction candidate gets a ticket only when") == (
        "A reaction candidate gets a ticket only when it passes every gate, in this order (pipeline._make_plans(), "
        "then the allocation):")
    order = list(said)
    for first, second in gate_decisions():             # the funnel's first four, and the planner's own call order
        assert order.index(first) < order.index(second), (first, second)
    # the whole share: the ticket rule sizes the ticket as it writes it, before the registry is asked, and a
    # ticket it withholds is refused whatever it would have sized to
    assert said["whole_share"].startswith("Its risk budget buys a whole share at the limit; the ticket rule sizes "
                                          "the ticket as it writes it.")
    poor = plan.Account(equity=100.0)
    sized_before = {}
    real = event_risk.apply

    def asked(planned, ticker, session, **more):
        sized_before[ticker] = (planned["shares"], planned["action"])
        return real(planned, ticker, session, **more)
    row = copy.deepcopy(next(b for b in FULL["bursts"] if b["ticker"] in FULL["trades"]))
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(event_risk, "apply", asked)
        trades, _, budget = pipeline._make_plans([row], poor, FULL["breadth"]["regime"], 0,
                                                 date.fromisoformat(FULL["run"]["session"]), require_reader=True)
    assert sized_before == {row["ticker"]: (0, "no_order")} and trades == []
    assert [cut["kind"] for cut in budget["cut"]] == ["no_shares"]
    assert plan._action(False, plan.size(50.0, 49.0, poor), plan.ORDER_ACTIONS[0]) == "refused"
    assert plan._action(True, plan.size(50.0, 49.0, poor), plan.ORDER_ACTIONS[0]) == "no_order"


def test_each_gate_names_the_funnels_own_stages_for_a_candidate_it_stops():
    from tests.test_analyst_prompt import BAND, candidate_row, funnel_gate
    labels, said = FULL["funnel"]["labels"], gate_lines(FULL)
    stages = {key: shown for key, _, _, _, shown in sp.GATES}
    for key, shown in stages.items():
        assert said[key].endswith("The funnel names a candidate stopped here: "
                                  + "; ".join(labels[s] for s in shown) + "."), key
    listed = [s for shown in stages.values() for s in shown]
    assert sorted(listed) == sorted(set(funnel_rules.REACTION_STAGES) - {"ticket", "unknown"})   # each stage once
    stage = lambda row, band=BAND: funnel_rules.reaction_stage(row, band, {}, [])
    # the grade gate: no band on a red night, a mechanical grade under the band, a review that lowered it under
    assert stage(candidate_row(), ()) == "market" and stage(candidate_row("grade")) == "grade"
    lowered = candidate_row()
    lowered["grade"] = lowered["claude"]["grade"] = next(g for g in grader.GRADES if g not in BAND)
    assert reader_coverage.accepted(lowered) and stage(lowered) == "review_downgraded"
    assert {"market", "grade", "review_downgraded"} == set(stages["grade"])
    assert stage(candidate_row("veto")) in stages["veto"] and stage(candidate_row("route")) in stages["route"]
    # the review gate: a name the selection left out is named by its preview, and a selected one by its answer
    for blocker, named in funnel_rules.PREVIEW_BLOCKERS:
        row = candidate_row()
        row["review_selection"] = {"selected": False, "blockers": [blocker]}
        assert stage(row) == named and named in stages["review"]
    row = candidate_row()
    row["review_selection"] = {"selected": False, "blockers": []}
    assert stage(row) == "review_budget"
    assert stage(candidate_row("review")) in stages["review"] and funnel_gate(candidate_row("review")) == "review"
    for error, cause in ((reader_authority.ReaderAuthorityError("refused"), "refused"),
                         (grader.ScoreFormatError("no scoreable JSON object"), "format"),
                         (RuntimeError("Error code: 401 - invalid x-api-key"), "account"),
                         (RuntimeError("upstream connect error"), "transport")):
        row = candidate_row("review")
        row["claude"]["error"] = grader._error_text(error)
        assert stage(row) == f"review_{cause}" and f"review_{cause}" in stages["review"]
    # the ticket rule, the whole share, the registry and the allocation: a constructed plan each alone stops
    row = candidate_row()
    row["plan"] = None
    assert stage(row) == "plan_unavailable" and "plan_unavailable" in stages["ticket_rule"]
    assert _stage(_sized()) == "ticket"
    assert _stage(_sized(eligible=False, action="refused")) == "geometry" and "geometry" in stages["ticket_rule"]
    assert _stage(_sized(shares=0, action="no_order")) == "sizing" and stages["whole_share"] == ("sizing",)
    blocked = _sized(eligible=False, action="refused", event_risk={"blocked": True})
    assert _stage(blocked) == "event" and stages["event"] == ("event",)
    full = plan.Account().max_open_positions
    assert _stage(_sized(), occupied=("AAA",)) == "allocation_occupied"
    assert _stage(_sized(), held=full) == "allocation_slot"
    assert _stage(_sized(), committed=plan.Account().equity) == "allocation_cash"
    assert {"allocation_occupied", "allocation_slot", "allocation_cash"} < set(stages["allocation"])


def test_a_plan_that_fails_several_of_the_later_gates_is_named_by_the_earliest_of_the_funnels_order():
    labels = FULL["funnel"]["labels"]
    assert line(FULL, "gates", "The funnel names each candidate at the gate that stopped it") == (
        "The funnel names each candidate at the gate that stopped it, and at no other. A candidate that fails "
        "several of the gates from the ticket rule on is named by the earliest of these that applies: "
        + "; ".join(labels[s] for s in sp.PLAN_PRECEDENCE) + ". So a candidate the ticket rule withholds, or whose "
        "budget buys no whole share, is named for the event when the registry also blocks it, though the run writes "
        "and sizes the ticket before it asks the registry.")
    assert sp.PLAN_PRECEDENCE == ("event", "geometry", "sizing", "allocation_occupied", "allocation_slot",
                                  "allocation_cash")
    full, all_of_it = plan.Account().max_open_positions, plan.Account().equity
    withheld, event = dict(eligible=False, action="refused"), dict(event_risk={"blocked": True})
    fails = {
        "event": lambda p, env: p.update(withheld, **event),
        "geometry": lambda p, env: p.update(withheld),
        "sizing": lambda p, env: p.update(shares=0, action=p["action"] if p["action"] == "refused" else "no_order"),
        "allocation_occupied": lambda p, env: env.update(occupied=("AAA",)),
        "allocation_slot": lambda p, env: env.update(held=full),
        "allocation_cash": lambda p, env: env.update(committed=all_of_it),
    }
    for n, earlier in enumerate(sp.PLAN_PRECEDENCE):
        for later in sp.PLAN_PRECEDENCE[n + 1:]:
            p, env = _sized(), {}
            fails[later](p, env)
            fails[earlier](p, env)
            assert _stage(p, **env) == earlier, (earlier, later)
    # the planner asks in another order than the funnel names: it sizes the ticket, then asks the registry
    from tests.test_analyst_prompt import planner_asks
    assert planner_asks(reviewed=True) == ["ticket_rule", "event", "allocation"]


def test_on_a_red_night_every_candidate_stops_at_the_grade_gate():
    label = RED["funnel"]["labels"]["market"]
    assert line(RED, "gates", "On a red night") == (
        "On a red night the light admits no grade, so every candidate stops at the grade gate under the funnel's "
        f"name for it ({label}), and the record says nothing of the later gates for that night.")
    rules = RED["rules"]["pipeline"]
    assert RED["breadth"]["regime"]["verdict"] == "red"
    assert reader_coverage.admitted("red", rules["trade_grades"], rules["yellow_grades"]) == ()
    stages = [funnel_rules.reaction_stage(row, (), {}, []) for row in RED["bursts"]]
    assert stages and set(stages) == {"market"}
    assert [row["stage"] for row in RED["funnel"]["reaction"]["rows"]] == stages
    assert all(row["plan"] is None for row in RED["bursts"])


# --------------------------------------------------------------- the burst ticket ----
def tp(key: str):
    return FULL["rules"]["plan"][key]


def _pick(p: dict) -> dict:
    """A ticket as the pick ledger keeps one, for the fill model."""
    return {"ticker": p["ticker"], "date": "2026-09-10", "kind": p["kind"], "entry_ref": p["entry_ref"],
            "entry_high": p["limit"], "entry_low": p["skip_if_open_below"], "stop": p["stop"], "shares": p["shares"]}


def _day(o: float, h: float, l: float, c: float) -> dict:
    return {"date": "2026-09-11", "o": o, "h": h, "l": l, "c": c, "v": 1_000_000}


def test_the_buy_stop_is_the_close_plus_the_larger_of_the_two_cushions():
    cents, fraction = tp("trigger_cents"), tp("trigger_fraction")
    level = cents / fraction                           # the close at which the two cushions are the same
    for close, cushion in ((level / 2, cents), (level, cents), (level * 2.5, round(level * 2.5 * fraction, 2))):
        assert plan.trigger_cushion(close) == cushion                              # the larger of the two
        p = _burst(close=close, low=round(close * 0.97, 2), high=round(close * 1.005, 2))
        assert p["entry_ref"] == round(close + cushion, 2) and p["trigger_cushion"] == cushion


def test_the_stop_is_the_low_or_the_midpoint_and_a_ticket_neither_carries_is_withheld():
    max_stop = tp("max_stop_pct")
    assert line(FULL, "ticket", "Stop:") == (
        f"Stop: the burst day's low when it is under the buy stop and within {max_stop:g}% of the limit, else the "
        "burst bar's range midpoint when that is; a ticket neither can carry is withheld and its setup kept.")
    low = _burst(low=97.0, high=100.5)
    assert (low["stop_basis"], low["stop"], low["eligible"]) == ("burst_low", 97.0, True)
    within = lambda p: (p["limit"] - p["stop"]) / p["limit"] * 100 <= max_stop and p["stop"] < p["entry_ref"] < p["limit"]
    assert within(low)
    # the low is too far under for any limit above the buy stop; the midpoint is not
    mid = _burst(low=94.0, high=100.5)
    assert (mid["stop_basis"], mid["stop"], mid["eligible"]) == ("half_range", 97.25, True) and within(mid)
    assert [c["basis"] for c in mid["stop_candidates"]] == ["burst_low", "half_range"]      # the low is asked first
    # neither: the ticket is withheld, with no order, and the setup's levels are kept
    neither = _burst(low=90.0, high=101.0)
    assert neither["eligible"] is False and neither["action"] == "refused" and neither["ticket_refusal"]
    assert neither["order_json"] is None and neither["order_line"] is None and neither["order_terms"] is None
    assert neither["entry_ref"] == low["entry_ref"] and neither["stop"] and len(neither["stop_candidates"]) == 2
    assert not any(c["within_max"] and c["under_trigger"] for c in neither["stop_candidates"])
    # under the buy stop: a low at the buy stop cannot be the stop, however near it is (a bar that closed on its
    # low, under the rule that buys at the close itself)
    at = plan.burst_plan(ticker="T", close=100.0, low=100.0, high=101.0, open_=100.5, prev_close=95.0, gain_pct=5.0,
                         account=plan.Account(), trigger_rule=plan.LEGACY_BURST_TRIGGER_RULE)
    assert at["entry_ref"] == 100.0 == at["stop_candidates"][0]["price"]
    assert at["stop_candidates"][0]["under_trigger"] is False and at["eligible"] is False


def test_the_order_fills_only_from_the_buy_stop_up_to_the_limit():
    assert items(FULL, "ticket")[3] == ("The order can fill only from the buy stop up to the limit; under the buy "
                                        "stop it waits and buys nothing.")
    p = _burst()
    pick, trigger, limit = _pick(p), p["entry_ref"], p["limit"]
    order = p["order_json"]
    assert (order["order_type"], order["stop_price"], order["limit_price"]) == ("stop_limit", trigger, limit)
    assert record.fill(pick, _day(trigger, trigger + 1, trigger - 0.5, trigger))[:2] == ("filled", trigger)
    assert record.fill(pick, _day(limit, limit + 1, limit - 0.5, limit))[:2] == ("filled", limit)     # up to the limit
    under = record.fill(pick, _day(trigger - 0.5, trigger - 0.01, trigger - 1, trigger - 0.5))
    assert under[0] == record.NOT_FILLED and under[1] is None                           # it waits and buys nothing
    over = record.fill(pick, _day(limit + 0.01, limit + 1, limit + 0.01, limit + 0.5))
    assert over[0] == record.NOT_FILLED                                                # over the limit it cannot fill


def test_the_entry_window_and_the_skip_lines_are_the_plans_own():
    window, below, above, gap = tp("entry_window_minutes"), tp("entry_below_pct"), tp("entry_above_pct"), tp("skip_gap_pct")
    assert line(FULL, "ticket", "Entry window:") == (
        f"Entry window: the {window} minutes from the session's open. Skip lines: an open more than {below:g}% under "
        f"the burst close (a burst already failing), or more than {above:g}% over it (the follow-through spent before "
        f"the fill; over {gap:g}% it is an entry the exits would be selling into).")
    close = 100.0
    p = _burst(close=close)
    assert p["skip_if_open_below"] == round(close * (1 - below / 100), 2)
    assert p["skip_if_open_above"] == p["day2_spent_above"] == round(close * (1 + above / 100), 2)
    assert p["extended_above"] == round(close * (1 + gap / 100), 2)
    assert p["entry_window"] == tp("entry_window") and str(window) in p["entry_window"]
    assert gap == tp("sell_half_pct"), "the exits would be selling into it: that line is the first exit's own"
    pick, skip = _pick(p), p["skip_if_open_below"]
    # more than, each way: an open at the skip-under line is not skipped, a cent under it is
    at = record.fill(pick, _day(skip, p["entry_ref"] + 1, skip - 0.2, p["entry_ref"]))
    under = record.fill(pick, _day(skip - 0.01, p["entry_ref"] + 1, skip - 0.2, p["entry_ref"]))
    assert at[3] != "open_below_skip" and under[3] == "open_below_skip"
    levels = {"stop": p["stop"], "entry_low": skip, "day2_spent_above": p["day2_spent_above"], "limit": p["limit"],
              "trigger": p["entry_ref"]}
    assert morning.price_state(p["day2_spent_above"], levels, "recent") != "above_day2_extension"
    assert morning.price_state(p["day2_spent_above"] + 0.01, levels, "recent") == "above_day2_extension"
    assert morning.price_state(skip, levels, "recent") != "below_entry_floor"
    assert morning.price_state(skip - 0.01, levels, "recent") == "below_entry_floor"


def test_the_indicative_entry_and_the_targets_are_quoted_as_the_page_says():
    slip, low, high = tp("assumed_slippage_pct"), tp("target_low_pct"), tp("target_high_pct")
    cheap, dear = tp("low_price_band_usd"), tp("high_price_band_usd")
    assert line(FULL, "ticket", "Indicative entry:") == (
        f"Indicative entry: the close plus {slip:g}%, capped at the limit and never under the buy stop. Only the "
        "targets and the exit levels on the ticket are quoted from it; it is not a fill and not the sizing price. "
        f"Targets: always {low:g}% and {high:g}% over the indicative entry. A close under ${cheap:,.2f} adds a note "
        f"that such bursts can run {tp('low_price_target_low_pct'):g}% to {tp('low_price_target_high_pct'):g}%, and "
        f"no level of its own; a close over ${dear:,.2f} adds dollar levels beside them, "
        f"${tp('high_price_target_low_usd'):,.2f} and ${tp('high_price_target_high_usd'):,.2f} over the indicative "
        "entry. A target is a reference level, not a forecast, and no exit step reads it.")
    plain = _burst(close=30.0, low=29.9, high=30.2)    # a stop near the close: the limit is the outer line
    assert plain["planned_entry"] == round(30.0 * (1 + slip / 100), 2) < plain["limit"]
    capped = _burst(close=30.0, low=29.0, high=30.2)   # a limit narrowed under the close plus the slippage
    assert capped["limit"] < round(30.0 * (1 + slip / 100), 2) and capped["planned_entry"] == capped["limit"]
    assert capped["planned_entry_capped"] is True and plain["planned_entry_capped"] is False
    penny = _burst(close=1.2, low=1.19, high=1.21)     # a cushion wider than the slippage: never under the buy stop
    assert round(1.2 * (1 + slip / 100), 2) < penny["entry_ref"] == penny["planned_entry"]
    for p in (plain, capped, penny):                   # the targets and the first exit level are quoted from it
        entry = p["planned_entry"]
        assert (p["targets"]["low"], p["targets"]["high"]) == (round(entry * (1 + low / 100), 2),
                                                               round(entry * (1 + high / 100), 2))
        assert p["exits"][0]["price"] == p["targets"]["low"]
        assert p["sizing_price"] == p["limit"] and p["sizing_basis"] == tp("sizing_basis")   # not the sizing price
    assert plain["targets"]["note"] is None and plain["targets"]["dollar_low"] is None
    under = _burst(close=cheap - 0.01, low=round((cheap - 0.01) * 0.995, 2), high=cheap)
    assert f"{tp('low_price_target_low_pct'):g}-{tp('low_price_target_high_pct'):g}%" in under["targets"]["note"]
    assert under["targets"]["dollar_low"] is None and set(under["targets"]) == set(plain["targets"])   # no level
    at = _burst(close=cheap, low=round(cheap * 0.995, 2), high=cheap + 0.02)
    assert at["targets"]["note"] is None               # under, not at
    at = _burst(close=dear, low=dear - 0.2, high=dear + 0.1)
    assert at["targets"]["note"] is None and at["targets"]["dollar_low"] is None           # over, not at
    over = _burst(close=dear + 0.01, low=dear - 0.2, high=dear + 0.1)
    assert (over["targets"]["dollar_low"], over["targets"]["dollar_high"]) == (
        round(over["planned_entry"] + tp("high_price_target_low_usd"), 2),
        round(over["planned_entry"] + tp("high_price_target_high_usd"), 2))
    assert (over["targets"]["low"], over["targets"]["high"]) == (round(over["planned_entry"] * (1 + low / 100), 2),
                                                                 round(over["planned_entry"] * (1 + high / 100), 2))
    # no exit step reads a target: the walk books the same events for a pick whatever its targets say
    bars = [_day(100.6, 109.5, 100.0, 108.0), _day(108.0, 109.0, 106.0, 107.0)]
    p = _burst()
    walked = plan.follow({**_pick(p), "entry": 100.6, "regime": "green"}, bars)
    moved = plan.follow({**_pick(p), "entry": 100.6, "regime": "green",
                         "targets": {"low": 1.0, "high": 2.0, "dollar_low": 3.0, "dollar_high": 4.0}}, bars)
    assert walked == moved and walked["events"]


def test_the_order_is_a_day_stop_limit_with_a_good_til_canceled_sell_stop_attached():
    assert line(FULL, "ticket", "Order:") == ("Order: a day buy stop-limit, with a good-'til-canceled sell stop-market "
                                              f"order at the stop attached to it ({plan.OTO}).")
    p = _burst()
    order = p["order_json"]
    assert (order["action"], order["order_type"], order["time_in_force"], order["conditional"]) == \
        ("buy", "stop_limit", "day", plan.OTO)
    then = order["then"]
    assert (then["action"], then["order_type"], then["stop_price"], then["time_in_force"], then["quantity"]) == \
        ("sell", "stop", p["stop"], "gtc", order["quantity"])
    assert "limit_price" not in then                   # a stop-market order: it names no limit


def test_the_tickets_own_terms_are_the_plans_each_with_that_tickets_price():
    assert line(FULL, "ticket", "The ticket's own terms") == (
        "The ticket's own terms (plan.order_terms()), each bracket that ticket's own price:")
    lines = lines_of(FULL, "ticket")
    start = lines.index("The ticket's own terms (plan.order_terms()), each bracket that ticket's own price:")
    said = lines[start + 1:start + 5]
    p = _burst()
    prices = {"[limit]": plan._usd(p["limit"]), "[skip-under line]": plan._usd(p["skip_if_open_below"]),
              "[buy stop]": plan._usd(p["entry_ref"]), "[stop]": plan._usd(p["stop"])}
    filled = []
    for term in said:
        for bracket, price in prices.items():
            term = term.replace(bracket, price)
        filled.append(term)
    assert filled == p["order_terms"] == plan.order_terms(trigger=p["entry_ref"], limit=p["limit"], stop=p["stop"],
                                                          skip_below=p["skip_if_open_below"])
    assert all(bracket in " ".join(said) for bracket in prices) and len(set(prices.values())) == len(prices)
    assert tp("entry_window") in said[0]
    with edited(FULL, ("rules", "plan", "entry_window"), "first 45 minutes"):      # the record's window, not the code's
        assert "The plan's entry is the first 45 minutes:" in section_text(FULL, "ticket")


def test_the_broker_notes_are_the_codes_verbatim_and_labelled_as_advice():
    from src import report
    lines = lines_of(FULL, "ticket")
    opens = ("The notes the code prints beside every burst order, verbatim. They are SpicyStock's advice on entering "
             "an order at the broker, labelled as that; they are not a decision to trade:")
    assert lines[-3:] == [opens, report.BROKER_PART_FILL, report.BROKER_BUY_STOP]
    for note in lines[-2:]:
        assert "SpicyStock’s advice:" in note and note.startswith("Fidelity’s rule:")
    # the page's own words claim no more than that: it states rules, decides nothing and places nothing
    page = text_of(sp.build(json.dumps(FULL).encode()))
    assert "recommends nothing" not in page and "recommend" not in page.replace("SpicyStock’s advice", "")
    assert ("This page states rules: it decides nothing and places nothing, and the owner places every order. The "
            "broker notes it prints are labelled as SpicyStock's advice on entering an order.") in page


# ----------------------------------------------------------------------- the size ----
def test_the_size_is_the_risk_budget_over_the_distance_to_the_stop_at_the_limit():
    account = FULL["account"]
    stop_x, ideal, hazard = tp("stop_risk_multiplier"), tp("ideal_stop_pct"), tp("hazard_multiplier")
    ceiling, extension, sessions = tp("gain_ceiling_pct"), tp("extension_hazard_pct"), tp("extension_sessions")
    said = items(FULL, "size")
    assert said[0] == (
        f"Size: shares at the limit ({tp('sizing_basis')}) risking {account['risk_pct']:g}% of the "
        f"${account['equity']:,.0f} model account times the light's multiplier, times {stop_x:g} for a stop wider "
        f"than {ideal:g}% of the limit, and times {hazard:g} for either hazard: a burst day up {ceiling:g}% or more, "
        f"or a close more than {extension:g}% over its {sessions}-session average (a day that is a hazard on each "
        "count is sized as a day that is a hazard on either, never smaller for it); capped at "
        f"{account['max_position_pct']:g}% of the account, {account['max_open_positions']} model slots. Model "
        "sizing, never the owner's holdings.")
    assert said[1] == ("The budget divided by the distance from the limit to the stop, rounded down to a whole share, "
                       "and never more than the position cap buys at the limit. No whole share means no order. A "
                       "hazard never refuses a ticket.")
    acct = plan.Account(equity=30000, risk_pct=0.5, max_position_pct=25, max_open_positions=4)
    base = _burst()
    budget = acct.equity * acct.risk_pct / 100
    assert base["multipliers"] == {"regime": 1.0, "hazard": 1.0, "stop_risk": stop_x, "total": stop_x}
    distance = round(base["limit"] - base["stop"], 2)
    assert base["sizing"]["budget_usd"] == budget * stop_x and base["risk_per_share"] == distance
    assert base["shares"] == math.floor(budget * stop_x / distance)                   # rounded down, at the limit
    assert base["shares"] * distance <= budget * stop_x < (base["shares"] + 1) * distance
    assert base["position_usd"] == round(base["shares"] * base["limit"], 2)
    # the light's multiplier
    half = _burst(size_multiplier=0.5)
    assert half["multipliers"]["regime"] == 0.5 and half["sizing"]["budget_usd"] == budget * stop_x * 0.5
    # a stop wider than the ideal line; a stop at it is not wider
    assert plan.stop_risk(ideal)[0] == 1.0 and plan.stop_risk(round(ideal + 0.01, 2))[0] == stop_x
    # either hazard, at its own line, and the two together no smaller than one
    for gain, ext, names in ((ceiling, None, 1), (round(ceiling - 0.1, 1), None, 0), (5.0, extension, 0),
                             (5.0, round(extension + 0.1, 1), 1), (ceiling, round(extension + 0.1, 1), 2)):
        p = plan.burst_plan(ticker="T", close=100.0, low=97.0, high=100.5, open_=97.0, prev_close=95.0,
                            gain_pct=gain, account=acct, trigger_rule=plan.BURST_TRIGGER_RULE, extension_pct=ext)
        assert len(p["hazards"]) == names and p["hazard_multiplier"] == (hazard if names else 1.0), (gain, ext)
        assert p["eligible"] is True and p["order_json"] is not None                  # a hazard never refuses
        assert p["shares"] == math.floor(budget * stop_x * p["hazard_multiplier"] / distance)
    # the cap: never more than the position cap buys at the limit
    tight = plan.size(100.0, 99.99, acct)
    assert tight.capped_by == "position_cap" and tight.shares == math.floor(acct.equity * acct.max_position_pct / 100 / 100.0)
    # no whole share means no order
    poor = plan.Account(equity=100.0)
    none = plan.burst_plan(ticker="T", close=100.0, low=97.0, high=100.5, open_=97.0, prev_close=95.0, gain_pct=5.0,
                           account=poor, trigger_rule=plan.BURST_TRIGGER_RULE)
    assert none["shares"] == 0 and none["action"] == "no_order" and none["order_json"] is None and none["eligible"]
    # the record's own account prints, each number in its place
    with edits(FULL, (("account", "risk_pct"), 0.75), (("account", "equity"), 30000), (("account", "max_position_pct"), 20),
               (("account", "max_open_positions"), 3)):
        moved = items(FULL, "size")[0]
        assert "risking 0.75% of the $30,000 model account" in moved and "capped at 20% of the account, 3 model slots" in moved


def test_every_burst_ticket_takes_the_stop_risk_multiplier_under_the_stop_set_limit():
    ideal, max_stop, stop_x = tp("ideal_stop_pct"), tp("max_stop_pct"), tp("stop_risk_multiplier")
    assert items(FULL, "size")[2] == (
        "Every burst ticket takes the stop-risk multiplier: its limit is set from its stop, so its stop sits between "
        f"{ideal:g}% and {max_stop:g}% under the limit.")
    seen = 0
    for close in (1.2, 4.0, 9.37, 25.0, 61.4, 100.0, 512.25):
        for low_pct in (0.05, 0.4, 1.0, 2.0, 3.0, 3.9, 5.0, 7.5):
            for range_pct in (0.5, 2.0, 6.0, 12.0):
                low = round(close * (1 - low_pct / 100), 2)
                high = round(max(close, low * (1 + range_pct / 100)), 2)
                try:
                    p = _burst(close=close, low=low, high=high)
                except ValueError:
                    continue
                if not p["eligible"]:
                    continue
                seen += 1
                assert ideal < p["stop_pct"] <= max_stop and p["stop_risk_multiplier"] == stop_x, (close, low, high)
    assert seen > 60


def test_the_risk_band_the_defaults_and_the_accounts_notes_are_the_records():
    low, high, days = tp("risk_pct_band_low"), tp("risk_pct_band_high"), tp("settlement_days")
    assert items(FULL, "size")[3] == (
        f"His risk band is {low:g}% to {high:g}% of equity. The record's account overrides the code's defaults "
        f"(${tp('default_equity'):,.2f} at {tp('default_risk_pct'):g}%, {tp('default_max_position_pct'):g}% a name, "
        f"{tp('default_max_open_positions')} slots). Settlement takes {days} business day(s).")
    default = plan.Account()
    assert (default.equity, default.risk_pct, default.max_position_pct, default.max_open_positions) == (
        tp("default_equity"), tp("default_risk_pct"), tp("default_max_position_pct"), tp("default_max_open_positions"))
    assert plan.Account(risk_pct=low).within_bonde_band and plan.Account(risk_pct=high).within_bonde_band
    assert not plan.Account(risk_pct=round(low - 0.01, 2)).within_bonde_band
    assert not plan.Account(risk_pct=round(high + 0.01, 2)).within_bonde_band
    lines = lines_of(FULL, "size")
    start = lines.index("The account's notes, in the record's words:")
    notes = FULL["account"]["notes"]
    assert lines[start + 1:] == notes and len(notes) > 3
    account = plan.Account(**{k: FULL["account"][k] for k in ("equity", "risk_pct", "max_position_pct", "max_open_positions")})
    assert notes == plan.account_notes(account)
    with edited(FULL, ("account", "notes"), []):
        assert lines_of(FULL, "size")[-1] == "This record carries no account notes."


# ---------------------------------------------------------------------- events ----
REGISTRY_TABLE = "The event registry this record archived"


def test_the_registry_table_is_the_records_own_registry():
    rules = FULL["rules"]["event_risk"]
    registry = rules["registry"]
    events = registry["events"]
    assert line(FULL, "events", "A stock with an unresolved entry") == (
        "A stock with an unresolved entry in the hand-kept registry -- from the day the entry is active until a "
        "sourced resolution; a review that is overdue does not end it -- loses its order: its plan stays for research "
        f"and no ticket is offered ({rules['policy']}, version {rules['version']}). An entry with a resolution date "
        f"blocks nothing from that date on. Coverage: {rules['coverage']}: the registry lists pending cash "
        "acquisitions someone found and sourced. It is not a news feed, and a stock that is not in it has not been "
        f"cleared. This record's registry (digest {rules['registry_sha256']}) was reviewed on "
        f"{registry['reviewed_on']} and holds {len(events)} entries:")
    assert table(FULL, "events", REGISTRY_TABLE) == [
        [ev["symbol"], ev["kind"], f"from {ev['active_from']}, " + (f"resolved {ev['active_until']}"
                                                                    if ev["active_until"] else "unresolved"),
         ev["review_due"]] for ev in events]
    assert tables(section_html(FULL, "events"))[REGISTRY_TABLE][0] == ["symbol", "kind", "active", "review due"]
    assert event_risk.registry_digest(registry) == rules["registry_sha256"]
    assert any(ev["active_until"] for ev in events) and any(ev["active_until"] is None for ev in events)
    # another record's registry prints as that record archived it: each cell its own, and nothing of the code's
    other = {"version": 1, "coverage": "manual_known_events_only", "reviewed_on": "2026-06-12", "events": [
        {"symbol": "AAAA", "kind": "cash_acquisition", "active_from": "2026-01-05", "review_due": "2026-02-06",
         "active_until": None},
        {"symbol": "BBBB", "kind": "tender_offer", "active_from": "2026-03-09", "review_due": "2026-04-10",
         "active_until": "2026-05-11"}]}
    with edits(FULL, (("rules", "event_risk", "registry"), other), (("rules", "event_risk", "registry_sha256"), "f" * 64)):
        assert table(FULL, "events", REGISTRY_TABLE) == [
            ["AAAA", "cash_acquisition", "from 2026-01-05, unresolved", "2026-02-06"],
            ["BBBB", "tender_offer", "from 2026-03-09, resolved 2026-05-11", "2026-04-10"]]
        said = line(FULL, "events", "A stock with an unresolved entry")
        assert said.endswith(f"This record's registry (digest {'f' * 64}) was reviewed on 2026-06-12 and holds 2 entries:")
        assert not any(ev["symbol"] in section_text(FULL, "events").split("The earnings warning")[0] for ev in events)
    with edited(FULL, ("rules", "event_risk")):
        assert lines_of(FULL, "events")[1].startswith("This record's rules archive no event_risk family: the event "
                                                      "registry did not exist when it was made")
        assert REGISTRY_TABLE not in tables(section_html(FULL, "events"))


def test_a_registry_entry_takes_the_order_from_its_first_day_until_a_sourced_resolution():
    registry = FULL["rules"]["event_risk"]["registry"]
    step = lambda day, n: (date.fromisoformat(day) + timedelta(days=n)).isoformat()
    blocked = lambda symbol, day: event_risk.classify(symbol, day, registry=registry)
    unresolved = next(ev for ev in registry["events"] if ev["active_until"] is None)
    symbol, first, due = unresolved["symbol"], unresolved["active_from"], unresolved["review_due"]
    assert blocked(symbol, step(first, -1))["blocked"] is False               # from the day the entry is active
    assert blocked(symbol, first)["blocked"] is True
    overdue = blocked(symbol, step(due, 30))                                  # an overdue review does not end it
    assert overdue["blocked"] is True and overdue["status"] == "review_required"
    resolved = next(ev for ev in registry["events"] if ev["active_until"])
    until = resolved["active_until"]
    assert blocked(resolved["symbol"], step(until, -1))["blocked"] is True
    assert blocked(resolved["symbol"], until)["blocked"] is False             # nothing from that date on
    unlisted = blocked("ZZZZ", first)                                         # not in it is not cleared
    assert unlisted["blocked"] is False and unlisted["status"] == "not_in_registry"
    assert "have not been cleared" in unlisted["reason"]
    # it loses its order; the plan stays for research
    p = _burst()
    taken = event_risk.apply(p, symbol, first, registry=registry)
    assert taken["eligible"] is False and taken["action"] == "refused"
    assert taken["order_json"] is None and taken["order_line"] is None
    assert (taken["entry_ref"], taken["limit"], taken["stop"], taken["shares"]) == \
        (p["entry_ref"], p["limit"], p["stop"], p["shares"])
    kept = event_risk.apply(p, "ZZZZ", first, registry=registry)
    assert kept["eligible"] is True and kept["order_json"] == p["order_json"]


def test_the_earnings_warning_estimates_and_reads_overdue_as_the_page_says():
    from tests.test_earnings_risk import S, filing, quarters, verdict
    E = earnings_risk
    er = FULL["rules"]["earnings_risk"]
    project, slack, late, reach = er["projection_days"], er["estimate_slack_days"], er["overdue_days"], er["reach_days"]
    entry_day = FULL["rules"]["plan"]["entry_day"]
    assert line(FULL, "events", "Each ticket carries an earnings warning") == (
        f"Each ticket carries an earnings warning ({er['policy']}, version {er['version']}): estimated from the "
        f"issuer's SEC results filings ({er['source']}, form {er['results_form']} item {er['results_item']}). Each of "
        f"last year's reports is projected {project} days on, with {slack} days' slack either way, and read against "
        f"the window ({er['window']}); filings are read back {reach} days (matching {er['matching']}, at most "
        f"{er['max_tickets']} tickets). An estimate whose range ended before day {entry_day} with no results filing "
        f"since reads overdue, for estimates up to {late} days (plus the slack) before the signal session; so does an "
        "issuer later than its own longest gap between reports plus the slack. An issuer that files the foreign forms "
        f"({', '.join(er['foreign_forms'])}) and no results filing gets no estimate: it reads unknown. It also lists "
        f"the issuer's current reports ({', '.join(er['current_report_forms'])}) of the last "
        f"{er['recent_report_days']} days, at most {er['max_current_reports']}, marking the material items "
        f"{', '.join(er['material_items'])}. A material item among them holds the ticket for a person's review in the "
        "handoff (reason sec_flag), as an SEC filing flag does, on this list of items and this window, which are not "
        f"the SEC filing flags' own. Coverage: {er['coverage']}; unknown is {er['unknown_policy']}. The warning "
        "withholds nothing from the record, and sizes and cuts no ticket.")
    assert {f"earnings_risk.{k}": v for k, v in er.items()} == E.RULES            # the record's rules are the code's
    assert reach == project + slack + late
    signal = date.fromisoformat(S)
    hold = [date.fromisoformat(d) for d in E.window(S)]
    assert len(hold) == FULL["rules"]["plan"]["final_exit_day"] and hold[0] > signal

    def estimate(offset):
        """Last year's report ``offset`` days off a year before the signal, nothing filed since its quarter."""
        anchor = signal - timedelta(days=project) + timedelta(days=offset)
        got = verdict(quarters(anchor.isoformat(), through=(signal - timedelta(days=30)).isoformat()))
        return anchor, got
    anchor, inside = estimate(3)
    assert inside["projection"]["date"] == (anchor + timedelta(days=project)).isoformat()      # projected a year on
    assert (inside["projection"]["low"], inside["projection"]["high"]) == (
        (anchor + timedelta(days=project - slack)).isoformat(), (anchor + timedelta(days=project + slack)).isoformat())
    assert inside["verdict"] == "estimate_inside" and signal + timedelta(days=3) <= hold[-1]
    far = (hold[-1] - signal).days + slack
    assert estimate(far)[1]["verdict"] == "estimate_near"                    # the slack still reaches the window
    assert estimate(far + 1)[1]["verdict"] == "estimate_outside"
    # a range that ended before day 1 with nothing filed since: overdue, for estimates up to the horizon back
    before = (hold[0] - signal).days - slack - 1
    assert estimate(before)[1]["verdict"] == "overdue" and estimate(before + 1)[1]["verdict"] == "estimate_near"
    at_horizon = verdict(quarters((signal - timedelta(days=project + late + slack)).isoformat(),
                                  through=(signal - timedelta(days=200)).isoformat()))
    past_horizon = verdict(quarters((signal - timedelta(days=project + late + slack + 1)).isoformat(),
                                    through=(signal - timedelta(days=200)).isoformat()))
    assert at_horizon["verdict"] == "overdue" and at_horizon["projection"] is not None
    assert not (past_horizon["verdict"] == "overdue" and past_horizon["projection"] is not None)
    reported = verdict(quarters((signal - timedelta(days=project + 20)).isoformat(),
                                through=(signal - timedelta(days=200)).isoformat())
                       + [filing((signal - timedelta(days=15)).isoformat())])
    assert reported["verdict"] == "already_reported"                         # a results filing since ends it
    # an issuer later than its own longest gap plus the slack
    gap = 91
    every = lambda newest: [filing((newest - timedelta(days=gap * k)).isoformat()) for k in range(8)]
    assert verdict(every(signal - timedelta(days=gap + slack + 1)))["verdict"] == "overdue"
    on_time = verdict(every(signal - timedelta(days=gap + slack)))
    assert not (on_time["verdict"] == "overdue" and on_time["projection"] is None)
    foreign = verdict([], foreign=True)
    assert (foreign["verdict"], foreign["reason"]) == ("unknown", "foreign_issuer")


def test_a_material_item_among_the_recent_current_reports_holds_the_ticket_for_review():
    from tests.test_earnings_risk import S, current_report, items as report_items
    er, flags = FULL["rules"]["earnings_risk"], FULL["rules"]["sec_flags"]
    signal, recent = date.fromisoformat(S), er["recent_report_days"]
    day = lambda n: (signal - timedelta(days=n)).isoformat()
    for code in er["material_items"]:                  # each marked item, alone, is material
        assert report_items([current_report(day(2), items=(code,))])["status"] == "material"
    other = next(code for code in ("8.01", "7.01", "9.01") if code not in er["material_items"])
    assert report_items([current_report(day(2), items=(other,))])["status"] == "listed"
    kept, window = earnings_risk._recent_reports(
        [current_report(day(recent)), current_report(day(recent + 1))], S, f"{S}T23:00:00Z")
    assert window["count"] == 1 and [r["filing_date"] for r in kept] == [day(recent)]       # the last days, no further
    many = [current_report(day(1 + n % 5), accepted=f"20:{n:02d}:00") for n in range(er["max_current_reports"] + 3)]
    kept, window = earnings_risk._recent_reports(many, S, f"{S}T23:00:00Z")
    assert len(kept) == er["max_current_reports"] and window["count"] == len(many)             # at most, the rest counted
    assert er["current_report_forms"] == list(earnings_risk.CURRENT_REPORT_FORMS)
    # this list and this window are not the SEC filing flags' own
    assert set(er["material_items"]) != set(flags["items"]) and er["recent_report_days"] != flags["window_days"]
    # in the handoff a material item is the reason sec_flag, which holds a ticket for review and blocks nothing
    row = next(r for r in FULL["run"]["earnings"]["rows"] if r["ticker"] in FULL["trades"])
    assert row["items"]["status"] == "material"
    clear_flags = [{**r, "state": "clear", "filings": []} for r in FULL["run"]["sec_flags"]["rows"]]
    with edited(FULL, ("run", "sec_flags", "rows"), clear_flags):
        assert orders._sec_check(FULL, "burst", row["ticker"])[:2] == (orders.FAIL, "sec_flag")
        with edited(row, ("items", "status"), "listed"):
            assert orders._sec_check(FULL, "burst", row["ticker"])[:2] == (orders.PASS, None)
    assert "sec_flag" in orders.REVIEW_REASONS and orders.ticket_status(["sec_flag"]) == orders.HUMAN_REVIEW
    # the warning withholds nothing: the night's ticket carries an estimate inside its hold and is a ticket still
    assert row["verdict"] in candidate_checks.EARNINGS_FLAGS
    ticket = next(b for b in FULL["bursts"] if b["ticker"] == row["ticker"])
    assert ticket["plan"]["eligible"] is True and ticket["plan"]["order_json"] and ticket["plan"]["shares"] > 0
    with edited(FULL, ("rules", "earnings_risk", "material_items")):          # rules from before the current reports
        said = line(FULL, "events", "Each ticket carries an earnings warning")
        assert "It also lists the issuer's current reports" not in said
        assert ("This record's rules archive no earnings_risk.material_items: the reading of each ticket's recent "
                "current reports did not exist when it was made.") in said


def test_an_sec_flag_or_an_unread_name_holds_the_ticket_and_unknown_is_never_clear():
    flags = FULL["rules"]["sec_flags"]
    said = [ln for ln in lines_of(FULL, "events") if ln.startswith("For up to")]
    assert said[0] == (
        f"For up to {flags['max_names']} ticketed and listed names (version {flags['version']}), the SEC filing list "
        f"is read for the forms {', '.join(flags['forms'])} and for current reports carrying the items "
        f"{', '.join(flags['items'])}, filed in the last {flags['window_days']} days. A flagged or unknown name holds "
        "its ticket for a person's review in the handoff; it is never withheld from the record, and unknown is never "
        "clear.")
    from src import sec_flags
    assert {f"sec_flags.{k}": v for k, v in flags.items()} == sec_flags.RULES
    rows = FULL["run"]["sec_flags"]["rows"]
    ticker = FULL["trades"][0]
    mine = next(r for r in rows if r["ticker"] == ticker)

    def checked(state, filings=()):
        changed = [{**r, "state": state, "filings": list(filings)} if r is mine else r for r in rows]
        quiet = [{**r, "items": {**r["items"], "status": "none"}} for r in FULL["run"]["earnings"]["rows"]]
        with edits(FULL, (("run", "sec_flags", "rows"), changed), (("run", "earnings", "rows"), quiet)):
            return orders._sec_check(FULL, "burst", ticker)[:2]
    assert checked("clear") == (orders.PASS, None)
    assert checked("flagged", mine["filings"]) == (orders.FAIL, "sec_flag")
    assert checked("unknown") == (orders.FAIL, "sec_unknown")                # unknown is never clear
    for reason in ("sec_flag", "sec_unknown"):                               # held for a person, not blocked
        assert orders.ticket_status([reason]) == orders.HUMAN_REVIEW
    # never withheld from the record: the night's flagged ticket is a ticket in the record
    assert mine["state"] == "flagged" and ticker in FULL["trades"]
    # the forms, the items and the window, each as the reader applies it
    since = (date.fromisoformat(FULL["run"]["session"]) - timedelta(days=flags["window_days"])).isoformat()
    assert FULL["run"]["sec_flags"]["since"] == since

    def read(rows_of):
        recent = {"form": [r[0] for r in rows_of], "items": [r[1] for r in rows_of],
                  "filingDate": [r[2] for r in rows_of], "accessionNumber": [f"0000000001-26-{n:06d}" for n in range(len(rows_of))],
                  "acceptanceDateTime": [f"{r[2]}T20:00:00.000Z" for r in rows_of],
                  "primaryDocument": ["d.htm"] * len(rows_of), "reportDate": [r[2] for r in rows_of]}
        raw = json.dumps({"cik": "1", "tickers": ["T"], "filings": {"recent": recent, "files": []}}).encode()
        return sec_flags.read_name(lambda url: raw, {"T": [{"cik": 1}]}, None, {"stage": "burst", "ticker": "T"}, since)
    for form in flags["forms"]:
        assert read([(form, "", since)])["state"] == "flagged", form
    for item in flags["items"]:
        assert read([("8-K", item, since)])["state"] == "flagged", item
    assert read([("8-K", "8.01", since), ("10-Q", "", since)])["state"] == "clear"
    assert read([(flags["forms"][0], "", (date.fromisoformat(since) - timedelta(days=1)).isoformat())])["state"] == "clear"
    assert sec_flags.read_name(lambda url: b"", {}, None, {"stage": "burst", "ticker": "T"}, since)["state"] == "unknown"


def test_the_cross_check_blocks_only_on_a_contradiction_and_reads_each_record_under_its_version():
    from src import cross_check
    cc = FULL["rules"]["cross_check"]
    assert cc["version"] == cross_check.VERSION == 2 and cc["block_rule"] == cross_check.SIP_CONTRADICTION

    def said(data):
        return [ln for ln in lines_of(data, "events") if ln.startswith(f"For up to {cc['max_names']} tickets")]
    assert said(FULL) == [
        f"For up to {cc['max_names']} tickets (version {cc['version']}), the signal-day bar is read again from the "
        f"{cc['feed']} feed. A ticket is blocked in the handoff only where that bar contradicts the record's (block "
        "rule sip_contradiction): a price outside the record's high-low range, or more volume than the record's "
        "whole tape, which carries every trade that venue prints. A price more than "
        f"{cc['price_pct']:g}% off the record's bar, or a volume reading more than {cc['volume_pct']:g}% apart "
        f"(compared as {cc['volume_basis']}), is recorded as a flag and blocks nothing; a name with no comparable "
        "bar is held for a person's review."]
    assert {f"cross_check.{k}": v for k, v in cc.items()} == cross_check.RULES
    # a record made under version 1 (every publication through 27 November 2026) is read in version 1's words
    v1 = {k: v for k, v in cc.items() if k != "block_rule"} | {"version": 1}
    with edited(FULL, ("rules", "cross_check"), v1):
        assert said(FULL) == [
            f"For up to {cc['max_names']} tickets (version 1), the signal-day bar is read again from the "
            f"{cc['feed']} feed. A price more than {cc['price_pct']:g}% off the record's bar, or a volume reading more "
            f"than {cc['volume_pct']:g}% apart (compared as {cc['volume_basis']}), blocks the ticket in the handoff; a "
            "name with no comparable bar is held for a person's review."]
    # another block rule is not version 2's, and is never printed in its words
    with edited(FULL, ("rules", "cross_check", "block_rule"), "tolerance"):
        assert "blocks the ticket in the handoff" in said(FULL)[0] and "sip_contradiction" not in said(FULL)[0]
    flat = {"open": 0.0, "high": 0.0, "low": 0.0, "close": 0.0, "volume": 0.0}
    assert cross_check.judge(flat, cc["price_pct"], cc["volume_pct"]) == []
    for field in ("open", "high", "low", "close"):     # more than: a price exactly the tolerance off agrees
        assert cross_check.judge({**flat, field: cc["price_pct"]}, cc["price_pct"], cc["volume_pct"]) == []
        assert cross_check.judge({**flat, field: cc["price_pct"] + 0.01}, cc["price_pct"], cc["volume_pct"]) == [field]
    assert cross_check.judge({**flat, "volume": cc["volume_pct"]}, cc["price_pct"], cc["volume_pct"]) == []
    assert cross_check.judge({**flat, "volume": cc["volume_pct"] + 0.01}, cc["price_pct"], cc["volume_pct"]) == ["volume"]
    # in the handoff: a contradiction blocks, a flag rides on the passing check, and a name with no comparable bar
    # is held for a person
    ticker = FULL["trades"][0]
    rows = FULL["run"]["cross_check"]["rows"]

    def checked(result, reason=None):
        with edited(FULL, ("run", "cross_check", "rows"), [{**r, "result": result, "reason": reason} for r in rows]):
            return orders._cross_check(FULL, "burst", ticker)
    assert checked("pass") == (orders.PASS, None, None)
    flag = "differs past the tolerance (a flag, no block): volume"
    assert checked("pass", flag) == (orders.PASS, None, flag)
    assert checked("fail")[:2] == (orders.FAIL, "cross_check_failed")
    assert checked("unknown")[:2] == (orders.NOT_EVALUATED, "cross_check_unknown")
    assert orders.ticket_status(["cross_check_failed"]) == orders.BLOCKED
    assert orders.ticket_status(["cross_check_unknown"]) == orders.HUMAN_REVIEW
    # compared as the ratio to each feed's own prior session: a feed that carries a tenth of the volume agrees
    assert cc["volume_basis"] == cross_check.VOLUME_BASIS == "ratio_to_prior_session"
    import pandas as pd
    session = date(2026, 9, 10)
    index = pd.DatetimeIndex(["2026-09-09", "2026-09-10"])
    bars = lambda scale: pd.DataFrame({"Open": [10.0, 10.2], "High": [10.5, 10.9], "Low": [9.9, 10.1],
                                       "Close": [10.2, 10.8], "Volume": [1_000_000 * scale, 3_000_000 * scale]},
                                      index=index)
    same = cross_check.compare(bars(1.0), bars(0.1), session)
    assert same["result"] == "pass" and same["differences"]["volume"] == 0.0 and same["flags"] == []
    # the two volumes compared outright differ by nine tenths: a flag, and no contradiction, since the one venue
    # carries less than the tape
    absolute = cross_check.compare(bars(1.0), bars(0.1), session, basis="absolute")
    assert (absolute["result"], absolute["flags"], absolute["contradictions"]) == ("pass", ["volume"], [])
    assert cross_check.compare(bars(1.0), None, session)["result"] == "unknown"


def test_the_candidate_checks_take_their_names_in_the_records_order_of_roles(publications):
    rules = FULL["rules"]["candidate_checks"]
    band = "/".join(FULL["rules"]["pipeline"]["trade_grades"])
    words = {"ticket": "tickets", "listed": "listed setups", "reviewed": "reviewed bursts",
             "candidate": f"discovery-admitted {band} bursts without a veto", "also_quiet": "also-quiet coils"}
    assert line(FULL, "events", "Up to") == (
        f"Up to {rules['max_names']} of the night's candidates, taken as "
        + ", then ".join(words[role] for role in rules["roles"]) + ", carry the same earnings estimate and recent "
        "current reports, their merger and tender filings and their signal-day bar read again from the other feed, as "
        f"flags ({rules['policy']}, version {rules['version']}; unknown is {rules['unknown_policy']}). A flag changes "
        "no plan, ticket or order.")
    assert rules["roles"] == list(candidate_checks.ROLES)
    for role, (_, many) in candidate_checks.ROLE_WORDS.items():              # the module's own words, band filled in
        assert words[role].startswith(many.format(band=band))
    # the order of the roles is the order the module takes its names in, each name once, at its first role
    ticket, listed = _feasible("TKT"), {"ticker": "LST", "plan": {"kind": "anticipation", "eligible": False}}
    reviewed, candidate, vetoed, quiet = _feasible("REV", "B"), _feasible("CAN", "A"), _feasible("VET", "A"), {"ticker": "QUI"}
    reviewed["review_selection"] = {"selected": True}
    vetoed["vetoes"] = [quality.VETO_UP_DAYS_NAME]
    stopped = _feasible("STP", "A")
    _dollar_only(stopped)
    for n, row in enumerate((candidate, vetoed, stopped, reviewed, ticket), 1):
        row["rank"] = n
    names = candidate_checks.names_of([candidate, vetoed, stopped, reviewed, ticket], ["TKT"],
                                      {"top": [listed], "also_quiet": [quiet]}, FULL["rules"]["pipeline"]["trade_grades"])
    assert [(n["ticker"], n["role"]) for n in names] == [("TKT", "ticket"), ("LST", "listed"), ("REV", "reviewed"),
                                                         ("CAN", "candidate"), ("QUI", "also_quiet")]
    # ... discovery-admitted, in the band, without a veto: a vetoed name and one the admission stops are not taken
    assert {"VET", "STP"}.isdisjoint(n["ticker"] for n in names)
    # another record's roles, in another order, print in that record's order
    with edited(FULL, ("rules", "candidate_checks", "roles"), ["also_quiet", "ticket"]):
        assert "taken as also-quiet coils, then tickets, carry" in line(FULL, "events", "Up to")
    # no template of the module's reaches the page unfilled, over every fixture and the two newest real records
    for name, data in list(NAMED.items()) + [(commit[:9], publications[commit]) for commit in PUBLICATIONS[-2:]]:
        page = sp.build(json.dumps(data).encode())
        assert "{" not in text_of(page.split("<body>")[1]) and "}" not in text_of(page.split("<body>")[1]), name
    newest = publications[PUBLICATIONS[-1]]
    assert "candidate_checks" in newest["rules"] or "candidate_checks" in publications[PUBLICATIONS[-2]]["rules"]


def test_a_flag_on_a_candidate_changes_no_plan_ticket_or_order():
    """The candidate checks are composed after the record's plans and handoff inputs: a block whose every row is
    flagged leaves every decision of ``orders.json`` what it was (only its binding to the record's bytes moves)."""
    decided = lambda built: {k: v for k, v in built.items() if k not in ("source", "content_sha256")}
    before = decided(orders.build(json.dumps(FULL).encode()))
    flagged = copy.deepcopy(FULL)
    for row in flagged["candidate_checks"]["rows"]:
        row["sec"] = {**row["sec"], "state": "flagged"}
        row["cross_check"] = {**row["cross_check"], "result": "fail"}
    assert flagged["candidate_checks"] != FULL["candidate_checks"]
    assert decided(orders.build(json.dumps(flagged).encode())) == before and before["tickets"]
    assert FULL["rules"]["candidate_checks"]["policy"] == candidate_checks.POLICY == "flag_only"


# --------------------------------------------------------------------- setting up ----
SETUP_TABLE = "The setting-up list's rules"


def w(key: str):
    return FULL["rules"]["watchlist"][key]


def setup_rows(data: dict | None = None) -> dict:
    return {row[0]: row for row in table(FULL if data is None else data, "setting-up", SETUP_TABLE)}


def test_the_setting_up_list_has_its_own_ticket_and_no_grade_admission_or_read():
    assert lines_of(FULL, "setting-up")[0] == (
        "A separate list with its own ticket. It has no checklist grade, no admission gate and no chart read; the "
        "light's multiplier still applies. A stock in the setting-up pool (Discovery, above) is listed when all of "
        "these hold:")
    listed = FULL["watchlist"]["top"]
    assert listed and not any({"grade", "grade_mechanical", "admission", "claude", "review_selection"} & set(row)
                              for row in listed)
    rows = setup_rows()
    assert list(rows) == list(watchlist.STAGE_C) + ["listing line", "dry volume", "the list"]
    assert tables(section_html(FULL, "setting-up"))[SETUP_TABLE][0] == ["rule", "what it asks", "source"]
    assert {f"watchlist.{k}": v for k, v in FULL["rules"]["watchlist"].items()} == watchlist.RULES
    # the source column is the module's own provenance for the constants a row prints
    for name, (_, keys) in sp.STAGE_WORDS.items():
        marks = sorted({watchlist.PROVENANCE[f"watchlist.{k}"] for k in keys})
        assert rows[name][2].split() == marks, name


def test_each_check_of_the_setting_up_list_asks_what_its_row_says():
    from tests.test_watchlist import ALONE, coil, compress_boundary_frame, only_failing, tight_boundary_frame
    rows = setup_rows()
    for rule in watchlist.STAGE_C:                     # each check, failing alone, is the one the list names
        df = coil(**ALONE[rule])
        only_failing(df, rule)
        assert watchlist.measure(df)["reasons_failed"] == [rule]
    assert watchlist.measure(coil())["admitted"] is True
    # tight
    assert rows["tight"][1] == (
        f"Tight days: a day is tight when its range is under {w('tight_fraction_exclusive'):g} of the average range "
        f"of the {w('adr_sessions')} sessions ending the day before; the last {w('ttt_sessions')} days are all tight, "
        f"or at least {w('min_tight')} of the last {w('tight_lookback')} are. A run of {w('tt_sessions')} tight days "
        "in a row is noted beside it.")
    at = watchlist.measure(tight_boundary_frame((110.0, 110.77, 109.23, 110.0, 150_000)))
    assert at["range_pct_today"] == at["tight_limit_pct"] == round(w("tight_fraction_exclusive") * at["adr20_pct"], 1)
    assert at["tight_today"] is False                                                   # under, not at
    assert watchlist.measure(tight_boundary_frame((110.0, 110.72, 109.28, 110.0, 150_000)))["tight_today"] is True
    wide = coil(coil_highs=[110.5, 110.5, 110.5, 111.9, 110.5], coil_lows=[109.5, 109.5, 109.5, 108.1, 109.5])
    got = watchlist.measure(wide)                      # the last days are not all tight, but enough of the lookback are
    assert got["ttt"] is False and got["tight_n"] >= w("min_tight") and "tight" not in got["reasons_failed"]
    assert got["tt"] is False and watchlist.measure(coil())["tt"] is True               # noted, deciding nothing
    # compress, and the pin under it
    assert rows["compress"][1] == (
        f"Compression: the average range of the last {w('compress_recent_sessions')} sessions, over that of the "
        f"{w('compress_base_sessions')} before them, is at most {w('max_compress'):g}.")
    assert rows["pinned"][1] == (f"Not pinned: that compression is at least {w('min_compress'):g}. Under it the price "
                                 "is pinned, as a pending cash takeover pins it, not coiled.")
    for recent, ratio, failing in (((110.0, 114.13, 105.88, 110.0, 150_000), w("max_compress"), None),
                                   ((110.0, 114.18, 105.82, 110.0, 150_000), round(w("max_compress") + 0.01, 2), "compress"),
                                   ((110.0, 111.65, 108.35, 110.0, 150_000), w("min_compress"), None),
                                   ((110.0, 111.6, 108.41, 110.0, 150_000), round(w("min_compress") - 0.01, 2), "pinned")):
        got = watchlist.measure(compress_boundary_frame(recent))
        assert got["compress"] == ratio == round(got["range_recent_pct"] / got["range_base_pct"], 2)
        # (these frames are not tight, which is another check's business)
        assert [r for r in got["reasons_failed"] if r in ("compress", "pinned")] == ([failing] if failing else []), ratio
    # breakdowns, the up run, the extension
    assert rows["breakdowns"][1] == (f"The breakdown days in the last {w('breakdown_lookback')} sessions number at "
                                     f"most {w('max_breakdowns')}.")
    assert watchlist.measure(coil(breakdown_at=(-7,)))["breakdowns"] == w("max_breakdowns")
    assert watchlist.measure(coil(breakdown_at=(-7,)))["admitted"] is True
    assert watchlist.measure(coil(breakdown_at=(-9, -7)))["reasons_failed"] == ["breakdowns"]
    older = watchlist.measure(coil(breakdown_at=(-11, -7)))                              # one of them before the window
    assert older["breakdowns"] == 1 and older["admitted"] is True and w("breakdown_lookback") == 10
    assert rows["up_run"][1] == f"The rising closes in a row ending today number at most {w('max_up_run')}."
    assert watchlist.measure(coil(coil_closes=[110.0, 110.0, 108.9, 109.4, 110.0]))["up_run"] == w("max_up_run")
    assert watchlist.measure(coil(coil_closes=[110.0, 110.0, 108.9, 109.4, 110.0]))["admitted"] is True
    assert watchlist.measure(coil(coil_closes=[110.0, 108.4, 108.9, 109.4, 110.0]))["reasons_failed"] == ["up_run"]
    assert rows["extension"][1] == (f"The close is at most {w('max_extension'):g} times its {w('extension_sessions')}"
                                    "-session average.")
    at = watchlist.measure(coil(base_c=82.4, base_range=2.4))
    assert at["extension"] == w("max_extension") == round(at["close"] / at["close_avg"], 2) and at["admitted"] is True
    assert watchlist.measure(coil(base_c=81.0, base_range=2.4))["reasons_failed"] == ["extension"]
    # the box
    assert rows["box"][1] == (
        f"A box: the longest run of {w('box_min_sessions')} to {w('box_max_sessions')} sessions ending today whose "
        f"highs lie within {w('box_spread_adrs'):g} times the average range, as a share of today's close, of each "
        "other.")
    df = coil()
    df.loc[df.index[-6], "High"] = 113.25
    six = watchlist.measure(df)
    assert six["box"]["spread_limit"] == round(w("box_spread_adrs") * six["adr20_pct"] / 100 * six["close"], 2)
    assert six["box"]["length"] == 6 and six["box"]["spread"] == six["box"]["spread_limit"]   # within: at the limit
    df.loc[df.index[-6], "High"] = 113.26
    assert watchlist.measure(df)["box"]["length"] == 5                                    # the longest run that holds
    assert watchlist.measure(coil(coil_n=w("box_max_sessions") + 1))["box"]["length"] == w("box_max_sessions")
    assert watchlist.measure(coil(coil_highs=[110.5, 114.0, 110.5, 114.0, 110.5]))["box"] is None


def test_the_listing_line_the_dry_volume_and_the_ranking_are_as_their_rows_say():
    from tests.test_watchlist import coil, night
    rows = setup_rows()
    cents, fraction = w("trigger_cents"), w("trigger_fraction")
    assert rows["listing line"][1] == (
        f"Only a stock whose own trigger (the box high plus the larger of ${cents:.2f} and {fraction * 100:g}% of the "
        f"close) is at most {w('max_risk_pct'):g}% above the lowest low of the last {w('stop_sessions')} sessions is "
        "listed.")
    for low, eligible in ((106.32, True), (106.30, False)):
        got = watchlist.measure(coil(coil_lows=[109.5, 109.5, low, 109.5, 109.5]))
        assert got["trigger"] == round(got["box"]["high"] + max(cents, fraction * got["close"]), 2)
        assert got["stop_primary"] == low and got["risk_pct"] == round(100 * (got["trigger"] / low - 1), 1)
        assert (got["risk_pct"] <= w("max_risk_pct")) is eligible is got["eligible"] and got["admitted"] is True
    assert watchlist.measure(coil(coil_lows=[109.5, 106.0, 109.5, 109.5, 109.5]))["stop_primary"] == 109.5   # the last
    cheap = watchlist.measure(coil(scale=5 / 110))     # the cents are the larger on a cheap name
    assert cheap["trigger"] == round(cheap["box"]["high"] + cents, 2) and fraction * cheap["close"] < cents
    assert rows["dry volume"][1] == (
        f"Dry volume -- the average volume of the last {w('vol_dry_recent_sessions')} sessions under that of the last "
        f"{w('vol_dry_base_sessions')}, those sessions among them -- is measured and decides nothing.")
    for volume, dry in ((206_000, True), (208_889, False)):
        df = coil(coil_v=volume, shelf_v=200_000)
        got = watchlist.measure(df)
        recent = round(df["Volume"].iloc[-w("vol_dry_recent_sessions"):].mean())
        base = round(df["Volume"].iloc[-w("vol_dry_base_sessions"):].mean())          # the recent sessions among them
        assert got["volume_ratio"] == round(recent / base, 2) and got["vol_dry"] is dry is (got["volume_ratio"] < 1)
        assert got["admitted"] is True                                                # deciding nothing
    assert rows["the list"][1] == (
        f"The list keeps the top {w('top_n')}: the names whose latest days are all tight, as the tight check counts "
        "them, come before the rest, then the highest trend-intensity ratio, then the tightest compression. Up to "
        f"{w('also_n')} more are shown as also-quiet rows, with no ticket: the listed names past the top, then the "
        "names the listing line alone refuses, then the names short of the list by exactly one of the checks above "
        "other than the pin.")
    key = watchlist.rank_key
    row = lambda **over: {"ttt": True, "ti65": 1.1, "compress": 0.5, "ticker": "T", **over}
    # 'all tight, as the tight check counts them' is the check's own yes or no, never a longer run counted higher
    wide = coil(coil_highs=[110.5, 110.5, 110.5, 111.9, 110.5], coil_lows=[109.5, 109.5, 109.5, 108.1, 109.5])
    assert watchlist.measure(coil())["ttt"] is True and watchlist.measure(wide)["ttt"] is False
    assert watchlist.measure(coil(coil_n=4))["ttt"] is True and key({**watchlist.measure(coil(coil_n=4)), "ticker": "T"})[0] == \
        key({**watchlist.measure(coil(coil_n=9)), "ticker": "T"})[0]
    assert key(row(ttt=True, ti65=1.0, compress=0.7)) < key(row(ttt=False, ti65=1.5, compress=0.3))   # all tight first
    assert key(row(ti65=1.2, compress=0.7)) < key(row(ti65=1.1, compress=0.3))                        # then the ratio
    assert key(row(compress=0.4)) < key(row(compress=0.5))                                            # then the squeeze
    got = watchlist.build(night())
    assert len(got["top"]) == w("top_n") and all(r["admitted"] and r["eligible"] for r in got["top"])
    assert [r["why"] for r in got["also_quiet"]] == [f"outside the top {w('top_n')}", watchlist.STOP_WIDER,
                                                     "failed compress"]
    assert "N" not in {r["ticker"] for r in got["also_quiet"]}                         # the pin is no near miss
    assert "I" not in {r["ticker"] for r in got["also_quiet"]}                         # short by more than one check
    assert len(watchlist.build(night(), also_n=1)["also_quiet"]) == 1
    assert not any("plan" in r for r in got["also_quiet"])                             # with no ticket


def test_the_narrow_days_and_tonights_counts_are_the_records():
    ant = FULL["rules"]["anticipation"]
    assert line(FULL, "setting-up", "Each listed row carries its count of narrow days") == (
        f"Each listed row carries its count of narrow days: of the last {ant['narrow_lookback']} sessions, those whose "
        f"range is under the median of the {ant['range_norm_sessions']} before them -- a proxy, measured, deciding "
        "nothing.")
    assert (ant["narrow_lookback"], ant["range_norm_sessions"]) == (scans.NARROW_LOOKBACK, scans.RANGE_NORM_SESSIONS)
    assert all(isinstance(row["narrow_range_days"], int) for row in FULL["watchlist"]["top"])
    counts = FULL["watchlist"]["counts"]
    assert line(FULL, "setting-up", "Tonight:") == (
        f"Tonight: {counts['momentum']} momentum names, {counts['quiet']} quiet, {counts['coiled']} passing the coil "
        f"checks, {counts['top']} listed.")
    told = {"momentum": 41, "quiet": 17, "coiled": 9, "top": 4}
    with edits(FULL, *[(("watchlist", "counts", key), value) for key, value in told.items()]):
        assert line(FULL, "setting-up", "Tonight:") == ("Tonight: 41 momentum names, 17 quiet, 9 passing the coil "
                                                        "checks, 4 listed.")


def _coil_plan(**over):
    inputs = dict(ticker="C", close=110.0, box_high=110.5, box_low=109.5, lows_last3=[109.5, 109.5, 109.5],
                  account=plan.Account(equity=30000))
    return plan.anticipation_plan(**{**inputs, **over})


def test_the_setting_up_ticket_is_built_as_the_page_says():
    said = items(FULL, "setting-up")
    red = FULL["rules"]["breadth"]["size_multiplier"]["red"]
    cents, fraction = tp("trigger_cents"), tp("trigger_fraction")
    assert said[0] == (
        f"Which names: the top {w('top_n')} of the setting-up list, measured and not graded: no checklist band and "
        "no chart-reader review. Each is sized by the light's multiplier, so the red light's "
        f"({red:g}) gives it no shares.")
    assert said[1] == (f"Buy stop: the box's high plus the larger of ${cents:,.2f} and {fraction * 100:g}% of the "
                       f"close. Limit: the buy stop plus {tp('trigger_limit_pct'):g}%.")
    assert said[2] == (
        f"Stop: the lowest low of the last {tp('stop_lookback_sessions')} sessions; a stop more than "
        f"{tp('max_stop_pct'):g}% under the limit withholds the ticket. The list measures its own line from the "
        "trigger, so a listed stock can still have its ticket withheld.")
    assert said[3] == (
        f"Size: at its limit, by the light's multiplier and the stop-risk multiplier ({tp('stop_risk_multiplier'):g} "
        f"for a stop wider than {tp('ideal_stop_pct'):g}% of the limit). There are no hazards on this ticket.")
    assert said[4] == (
        f"The open: it has no skip line; a gap over {tp('gap_ok_pct'):g}% asks for a catalyst check before entry. A "
        f"day {tp('entry_day')} that never reaches the buy stop ends the plan unfilled. A note beside the ticket, for "
        f"research and never the ticket, reads an open entry for the top {tp('open_entry_top_n')} names only.")
    p = _coil_plan()
    cushion = max(cents, round(110.0 * fraction, 2))
    assert p["trigger"] == round(110.5 + cushion, 2) and p["limit"] == round(p["trigger"] * (1 + tp("trigger_limit_pct") / 100), 2)
    cheap = _coil_plan(close=5.0, box_high=5.1, box_low=5.0, lows_last3=[5.0, 5.0, 5.0])
    assert cheap["trigger"] == round(5.1 + cents, 2)
    low = _coil_plan(lows_last3=[108.9, 109.5, 109.2])
    assert low["stop"] == 108.9 and low["stop_alt"] == 109.2                            # the lowest, not the last
    with pytest.raises(ValueError):
        _coil_plan(lows_last3=[109.5] * (tp("stop_lookback_sessions") + 1))
    # withheld past the line at the limit; a stop the list's own line admits can still be past it there
    at = round(p["limit"] * (1 - tp("max_stop_pct") / 100) + 0.005, 2)
    inside, past = _coil_plan(lows_last3=[at]), _coil_plan(lows_last3=[round(at - 0.02, 2)])
    assert inside["stop_pct"] <= tp("max_stop_pct") < past["stop_pct"]
    assert inside["eligible"] is True and past["eligible"] is False and past["order_json"] is None
    assert past["action"] == "refused" and past["trigger"] == p["trigger"]
    from_trigger = 100 * (p["trigger"] / past["stop"] - 1)                               # the list's own measure
    assert from_trigger <= w("max_risk_pct") < past["stop_pct"] + 0.2, (from_trigger, past["stop_pct"])
    # size: at the limit, the light's multiplier times the stop-risk multiplier, and no hazard
    budget = 30000 * plan.Account().risk_pct / 100
    assert p["hazards"] == [] and p["multipliers"]["hazard"] == 1.0 and p["sizing_price"] == p["limit"]
    wide = _coil_plan(lows_last3=[107.5])
    assert tp("ideal_stop_pct") < wide["stop_pct"] and wide["stop_risk_multiplier"] == tp("stop_risk_multiplier")
    assert wide["shares"] == math.floor(budget * tp("stop_risk_multiplier") / round(wide["limit"] - 107.5, 2))
    half = _coil_plan(lows_last3=[107.5], size_multiplier=0.5)
    assert half["sizing"]["budget_usd"] == budget * tp("stop_risk_multiplier") * 0.5
    none = _coil_plan(size_multiplier=red)
    assert red == 0 and none["shares"] == 0 and none["order_json"] is None and none["action"] == "no_new_longs"
    # the open: no skip line, a catalyst check over the gap, and a day that never reaches the buy stop is unfilled
    assert "skip_if_open_below" not in p and p["gap_ok_above"] == round(110.0 * (1 + tp("gap_ok_pct") / 100), 2)
    assert f"more than {tp('gap_ok_pct'):g}% above" in p["gap_rule"] and "catalyst check" in p["gap_rule"]
    pick = {"ticker": "C", "date": "2026-09-10", "kind": "anticipation", "entry_ref": p["trigger"],
            "trigger": p["trigger"], "limit": p["limit"], "stop": p["stop"], "shares": p["shares"]}
    assert record.ticket_levels(pick)["skip"] is None
    never = record.fill(pick, _day(p["trigger"] - 1, p["trigger"] - 0.01, p["trigger"] - 1.5, p["trigger"] - 0.5))
    assert never[0] == record.NOT_FILLED
    gapped_down = record.fill(pick, _day(p["stop"] + 0.1, p["trigger"] + 1, p["stop"] + 0.05, p["trigger"]))
    assert gapped_down[3] != "open_below_skip"
    assert f"top {tp('open_entry_top_n')} names" in p["open_entry"]
    assert p["order_json"]["order_type"] == "stop_limit" and p["action"] == "place_buy_stop"   # never the open entry


# --------------------------------------------------------------------- allocation ----
def _held(ticker: str, status: str, **over) -> dict:
    return {"ticker": ticker, "status": status, "shares": 10, "remaining": 10, "entry_ref": 50.0, "limit": 51.0, **over}


def test_bursts_and_setting_up_tickets_share_the_budget_in_rank_order():
    policy = FULL["rules"]["plan"]["allocation_policy"]
    assert lines_of(FULL, "allocation")[0] == (f"{policy}. Bursts and setting-up tickets draw on the same model "
                                               "budget.")
    said = items(FULL, "allocation")
    assert said == [
        "Tickets are taken in rank order, bursts before the setting-up list.",
        "A ticket needs a free slot. An unfinished model plan holds a slot and reserves its whole original cost, and "
        f"a part sale frees nothing; unfinished is any of {', '.join(allocation.OCCUPIED_STATUSES)} (the code's as it "
        "stands).",
        "A symbol an unfinished model plan holds gets no new ticket, and neither does a symbol already ticketed that "
        "night.",
        "The tickets' cost at their limits cannot exceed the equity less that reserve.",
        "A plan that is cut keeps its levels and loses its order."]
    assert lines_of(FULL, "allocation")[-2] == ("This is a model allocation over the configured account, not a "
                                                "balance, settled cash or buying power.")
    assert policy == allocation.POLICY
    one = plan.Account(equity=30000, max_open_positions=1)
    burst, coil = _burst(), _coil_plan()
    rows = [{"ticker": "T", "plan": burst}]
    lists = {"top": [{"ticker": "C", "plan": coil}]}
    trades, _, budget = pipeline.allocate_plans(rows, lists, one, [])
    assert trades == ["T"] and budget["within"] == ["T"]                                # the burst comes first
    assert [(c["ticker"], c["kind"]) for c in budget["cut"]] == [("C", "slot_cap")]
    second, third = _burst(), _burst()
    second["ticker"], third["ticker"] = "A", "B"
    ranked = pipeline.allocate_plans([{"ticker": "A", "plan": second}, {"ticker": "B", "plan": third}], {"top": []},
                                     one, [])
    assert ranked[0] == ["A"] and ranked[1] == ["B"]                                    # rank order within a stage
    # a cut plan keeps its levels and loses its order
    cut = lists["top"][0]["plan"]
    assert cut["action"] == "refused" and cut["order_json"] is None and cut["allocation"]["admitted"] is False
    assert (cut["trigger"], cut["limit"], cut["stop"], cut["shares"]) == (coil["trigger"], coil["limit"], coil["stop"],
                                                                          coil["shares"])


def test_an_unfinished_model_plan_holds_its_slot_its_whole_cost_and_its_symbol():
    account = plan.Account(equity=30000)
    for status in allocation.OCCUPIED_STATUSES:        # each of the statuses the page lists holds a slot
        held = allocation.reservation([_held("X", status)], account)
        assert (held["open_positions"], held["open_symbols"]) == (1, ["X"]), status
    for status in record.FINISHED:                     # a finished plan holds nothing
        assert allocation.reservation([_held("X", status)], account)["open_positions"] == 0, status
    # its whole original cost, at the highest price the ticket permitted; a part sale frees nothing
    sold = allocation.reservation([_held("X", "sell_half", remaining=4)], account)
    assert sold["open_committed_usd"] == 10 * 51.0 == allocation.reservation([_held("X", "hold")], account)["open_committed_usd"]
    unknown = allocation.reservation([_held("X", "unmeasured", shares=None)], account)
    assert unknown["open_committed_usd"] == account.equity                             # an unknown cost frees nothing
    # a free slot
    p = _burst()
    full = [_held(f"H{n}", "hold") for n in range(account.max_open_positions)]
    assert [c["kind"] for c in allocation.budget([p], account, full)["cut"]] == ["slot_cap"]
    assert allocation.budget([p], account, full[:-1])["within"] == ["T"]
    # a symbol an unfinished plan holds, and a symbol already ticketed that night
    assert [c["kind"] for c in allocation.budget([p], account, [_held("T", "hold")])["cut"]] == ["existing_position"]
    again = allocation.budget([p, copy.deepcopy(p)], account, [])
    assert again["within"] == ["T"] and [c["kind"] for c in again["cut"]] == ["duplicate"]
    # the cost at the limit against the equity less the reserve
    cost = p["position_usd"]
    assert cost == round(p["shares"] * p["limit"], 2)
    reserve = lambda dollars: [_held("H", "hold", shares=1, entry_ref=dollars, limit=dollars)]
    assert allocation.budget([p], account, reserve(account.equity - cost))["within"] == ["T"]      # cannot exceed
    over = allocation.budget([p], account, reserve(account.equity - cost + 0.01))
    assert [c["kind"] for c in over["cut"]] == ["equity"]
    with edited(FULL, ("rules", "plan", "allocation_policy")):
        assert lines_of(FULL, "allocation")[0] == (
            "This record's rules archive no plan.allocation_policy: the combined allocation did not exist when it was "
            "made.")
        assert items(FULL, "allocation") == []


# ------------------------------------------------------------------ the fill model ----
PICKED = "2026-09-10"
AFTER = [d.isoformat() for d in plan.next_sessions(date.fromisoformat(PICKED), 7)]


def _bars(*ohlc) -> list[dict]:
    """Consecutive sessions after the pick, oldest first: each (open, high, low, close)."""
    return [{"date": day, "o": o, "h": h, "l": l, "c": c} for day, (o, h, l, c) in zip(AFTER, ohlc)]


def _ticket(**over) -> dict:
    """A burst ticket in the pick ledger: buy stop 100, limit 102, skip under 98, stop 96."""
    return {"ticker": "T", "date": PICKED, "kind": "burst", "entry_ref": 100.0, "entry_high": 102.0,
            "entry_low": 98.0, "stop": 96.0, "shares": 10, **over}


def _walk(*ohlc, shares: int = 10, kind: str = "burst", regime: str = "green") -> dict:
    """The model's walk from a fill at 100 with the stop at 96: its levels are 108, 110 and 120."""
    return plan.follow({"ticker": "T", "date": PICKED, "kind": kind, "entry_ref": 100.0, "stop": 96.0,
                        "shares": shares}, _bars(*ohlc), regime)


def _events(walk: dict, day: int | None = None) -> list[tuple]:
    return [(e["event"], e["price"]) for e in walk["events"] if day is None or e["day"] == day]


QUIET = (100.5, 101.0, 99.5, 100.6)                    # a first day that reaches no level and closes over the fill


def _up(k: int) -> tuple:
    """A later quiet day, each a little higher than the last, so no raised stop is reached."""
    return (100.6 + 0.3 * k, 101.2 + 0.3 * k, 99.8 + 0.3 * k, 101.0 + 0.3 * k)


def _run(days: int) -> tuple:
    """``days`` quiet sessions from the fill: no level reached, no stop reached."""
    return (QUIET,) + tuple(_up(k) for k in range(days - 1))


def test_a_daily_bar_books_a_fill_only_at_an_open_inside_the_ticket():
    entry_day, known = tp("entry_day"), FULL["rules"]["record"]["known_fill"]
    assert lines_of(FULL, "fills")[0] == ("How the record decides whether a published ticket filled (record.fill(), "
                                          "record.replay()). It is a model, not a brokerage record.")
    said = items(FULL, "fills")
    assert said[0] == (f"Day {entry_day} opens at or over the buy stop and at or under the limit: filled at that open "
                       f"({known}). This assumes the buy order was already resting at the broker before the open.")
    assert said[1] == (f"Day {entry_day} never reaches the buy stop, or opens over the limit and never trades back to "
                       "it: not filled.")
    assert known == record.KNOWN_FILL
    pick = _ticket()
    day = lambda o, h, l, c: _bars((o, h, l, c))[0]
    assert record.fill(pick, day(100.0, 101.0, 99.5, 100.5))[:2] == ("filled", 100.0)       # at the buy stop
    assert record.fill(pick, day(102.0, 103.0, 101.5, 102.5))[:2] == ("filled", 102.0)      # at the limit
    assert record.fill(pick, day(99.0, 99.99, 98.5, 99.5))[0] == record.NOT_FILLED          # never reaches it
    assert record.fill(pick, day(102.01, 103.0, 102.01, 102.5))[0] == record.NOT_FILLED     # over, never back
    back = record.fill(pick, day(102.01, 103.0, 102.0, 102.5))                              # traded back to it
    assert back[0] == record.UNCERTAIN and back[3] == "open_above_limit"
    # a model, not a brokerage record: a filled plan is walked from that open
    row = record.replay(pick, _bars((100.4, 101.0, 99.5, 100.6)))
    assert row["entry_ref"] == 100.4 and row["status"] == "hold" and row["fill"].startswith("filled at the open")


def test_a_day_that_reaches_the_buy_stop_later_is_read_from_its_minutes():
    from src import intraday
    from tests.test_intraday import LEVELS, day, obj, pick
    rules = FULL["rules"]["intraday"]
    window, entry_day = rules["window_minutes"], tp("entry_day")
    assert items(FULL, "fills")[2] == (
        f"Day {entry_day} opens under the buy stop and reaches it later: that session's {rules['timeframe']} bars "
        f"({rules['feed']} feed, {rules['adjustment']}-adjusted) are read ({rules['policy']}, version "
        f"{rules['version']}; the record's fill rule {FULL['rules']['record']['intraday_fill']}). The earliest minute "
        f"within {window} minutes of the open whose high reaches the buy stop fills at it, or at that minute's open "
        "when it opened over it; no such minute means not filled, however far the day went later. A crossing minute "
        "that opened over the limit buys nothing at its open: the plan is not filled when no minute from it to the "
        "window's end trades back to the limit, and uncertain when a minute does. A crossing minute that opened "
        "under the buy stop and also traded down to the stop is uncertain. Each such plan carries the reason "
        f"{intraday.MINUTE_ORDER}. Minutes that are missing, another session's, or that do not reproduce the daily "
        f"bar are not used, and the day stays as the daily bar left it. Only the reasons "
        f"{', '.join(rules['resolvable'])} are read again, at most {rules['max_picks_per_run']} plans a run, each "
        f"when its session's close plus {rules['holdback_minutes']} minutes has passed.")
    assert {f"intraday.{k}": v for k, v in rules.items()} == intraday.RULES
    assert window == plan.ENTRY_WINDOW_MINUTES
    trigger, limit, stop = LEVELS["trigger"], LEVELS["limit"], LEVELS["stop"]
    first = (0, 99.0, 99.5, 98.9, 99.4)
    read = lambda rows, bar: intraday.resolve(LEVELS, obj(rows), day(*bar))
    # the earliest crossing minute fills at the buy stop, or at its own open when it opened over it
    at = read([first, (5, 99.6, 100.1, 99.5, 100.0), (9, 100.2, 100.9, 100.1, 100.8)], (99.0, 100.9, 98.9, 100.8))
    assert at[:2] == (intraday.FILLED, trigger)
    over = read([first, (5, 100.4, 100.6, 100.3, 100.5)], (99.0, 100.6, 98.9, 100.5))
    assert over[:2] == (intraday.FILLED, 100.4)
    # within the window: its last minute fills, the minute after it does not, however far the day went later
    for offset, status in ((window - 1, intraday.FILLED), (window, intraday.NOT_FILLED)):
        got = read([first, (offset, 99.6, 105.0, 99.5, 104.0)], (99.0, 105.0, 98.9, 104.0))
        assert got[0] == status, offset
    # a crossing minute that opened over the limit: not filled, unless a minute to the window's end trades back
    gapped = (5, limit + 0.5, limit + 1.0, limit + 0.4, limit + 0.8)
    assert read([first, gapped], (99.0, limit + 1.0, 98.9, limit + 0.8))[0] == intraday.NOT_FILLED
    back = read([first, gapped, (10, limit + 0.6, limit + 0.7, limit, limit + 0.1)], (99.0, limit + 1.0, 98.9, limit + 0.1))
    assert (back[0], back[3]) == (intraday.UNCERTAIN, intraday.MINUTE_ORDER)
    late = read([first, gapped, (window, limit + 0.6, limit + 0.7, limit, limit + 0.1)],
                (99.0, limit + 1.0, 98.9, limit + 0.1))
    assert late[0] == intraday.NOT_FILLED                                             # back only after the window
    # a crossing minute that opened under the buy stop and also traded down to the stop
    down = read([first, (5, 99.6, 100.1, stop, 97.0)], (99.0, 100.1, stop, 97.0))
    assert (down[0], down[3]) == (intraday.UNCERTAIN, intraday.MINUTE_ORDER)
    # minutes that are missing, another session's or not the daily bar's are not used
    assert intraday.resolve(LEVELS, None, day(99.0, 100.9, 98.9, 100.8)) is None
    assert read([first, (5, 99.4, 99.8, 99.2, 99.6)], (99.0, 100.9, 98.9, 100.8)) is None
    other = {**obj([first, (5, 99.6, 100.1, 99.5, 100.0)]), "session": "2026-09-03"}
    assert intraday.resolve(LEVELS, other, day(99.0, 100.1, 98.9, 100.0)) is None
    # only those reasons are read again: an open over the limit stays as the daily bar left it
    p = pick()
    bars = [day(limit + 0.5, limit + 1.0, limit - 0.5, limit + 0.2)]
    row = record.replay(p, bars, minutes=obj([(0, limit + 0.5, limit + 1.0, limit - 0.5, limit + 0.2)], p))
    assert (row["status"], row["uncertainty"]) == (record.UNCERTAIN, "open_above_limit")
    assert "minute_evidence" not in row and "open_above_limit" not in rules["resolvable"]
    resolved = record.replay(p, [day(99.0, 100.9, 98.9, 100.8)],
                             minutes=obj([first, (5, 99.6, 100.1, 99.5, 100.0), (9, 100.2, 100.9, 100.1, 100.8)], p))
    assert resolved["status"] == "hold" and resolved["entry_ref"] == trigger and resolved["minute_evidence"]
    # each when its session's close plus the hold-back has passed
    from src import sessions
    session = intraday.entry_session(p)
    close = sessions.hours(session)[1]
    hold = timedelta(minutes=rules["holdback_minutes"])
    assert intraday.complete(session, close + hold) is True
    assert intraday.complete(session, close + hold - timedelta(minutes=1)) is False
    with edited(FULL, ("rules", "intraday")):          # a record from before the minute bars
        assert items(FULL, "fills")[2] == (
            "This record's rules archive no intraday family: the minute-bar reading of the entry day did not exist "
            "when it was made. A day that opened under the buy stop and reached it later stays uncertain.")


def test_what_stays_uncertain_is_the_codes_own_reasons_and_holds_its_slot():
    from src import intraday
    last = tp("final_exit_day")
    assert line(FULL, "fills", "What stays uncertain") == (
        "What stays uncertain, by its reason in the code as it stands. Uncertain means no fill and no R; the plan "
        f"still holds its slot until its {last}-day window ends.")
    assert table(FULL, "fills", "Why a fill is uncertain") == [[k, v] for k, v in record.UNCERTAIN_WORDS.items()]
    assert tuple(record.UNCERTAIN_WORDS) == record.UNCERTAIN_REASONS
    pick = _ticket()
    day = lambda o, h, l, c: _bars((o, h, l, c))[0]
    daily = {"trigger_timing": (99.0, 100.5, 98.5, 100.2),       # reached the trigger after the open
             "stop_sequence": (99.0, 100.5, 96.0, 97.0),         # ... with the day's low under the stop
             "open_above_limit": (102.5, 103.0, 101.5, 102.2),   # opened above the limit, traded back under it
             "open_below_skip": (97.9, 100.5, 97.5, 100.2)}      # opened under the skip line, recovered through
    for reason, bar in daily.items():
        status, price, _, why = record.fill(pick, day(*bar))
        assert (status, price, why) == (record.UNCERTAIN, None, reason)
    assert set(daily) | {intraday.MINUTE_ORDER} == set(record.UNCERTAIN_WORDS)
    row = record.replay(pick, _bars(daily["trigger_timing"], QUIET, QUIET))
    assert row["status"] == record.UNCERTAIN and row["fill"] is not None and row["exit_price"] is None
    assert record.r_multiple(row, pick["stop"]) is None and not any("shares" in e for e in row["events"])   # no R
    assert record.UNCERTAIN in allocation.OCCUPIED_STATUSES                           # it holds its slot
    held = allocation.reservation([{**row, "shares": 10, "entry_ref": 100.0}], plan.Account())
    assert held["open_positions"] == 1
    assert record.OPEN_PLAN_SESSIONS == plan.FINAL_EXIT_DAY == last                  # until its window ends


# ---------------------------------------------------------------------- the exits ----
EXIT_TABLE = "The exit rules"
#: the page's names for a ticket's own prices, and what they are for a fill at 100 with the stop at 96
EXIT_NAMES = {"the sell-half level": "$108.00", "the abnormal-close level": "$110.00", "the gap-exit level": "$120.00",
              "the ticket's stop price": "$96.00", "the fill": "$100.00"}


def test_the_exit_table_is_the_plans_own_rules_with_the_records_numbers():
    rows = table(FULL, "exits", EXIT_TABLE)
    assert [row[0] for row in rows] == [rule["key"] for rule in plan.EXIT_RULES]
    assert [row[3] for row in rows] == [rule["source"] for rule in plan.EXIT_RULES]
    assert tables(section_html(FULL, "exits"))[EXIT_TABLE][0] == ["rule", "when", "then", "source"]
    # what a real ticket prints for the same rules, with its own prices where the page names a level
    ticket = plan.exit_schedule(100.0, 96.0)
    assert [step["key"] for step in ticket] == [row[0] for row in rows]
    for row, step in zip(rows, ticket):
        when, then = row[1], row[2]
        for name, price in EXIT_NAMES.items():
            when, then = when.replace(name, price), then.replace(name, price)
        assert (when, then) == (step["when"], step["rule"]), row[0]
    levels = plan.exit_levels(100.0)
    assert (levels["sell_half"], levels["abnormal"], levels["gap_exit"]) == (
        100 + tp("sell_half_pct"), 100 + tp("abnormal_day_pct"), 100 + tp("gap_exit_pct")) == (108.0, 110.0, 120.0)
    # the record's numbers, each in its own place
    by_key = {row[0]: row for row in rows}
    assert f"(+{tp('sell_half_pct'):g}% from the fill)" in by_key["sell_half_8pct"][1]
    cents = lambda key: f"{round(tp(key) * 100):d}"
    assert f"{cents('trail_cents')}-{cents('trail_cents_max')} cents under that day's high" in by_key["sell_half_8pct"][2]
    assert f"(+{tp('abnormal_day_pct'):g}%)" in by_key["abnormal_10pct"][1]
    assert f"(+{tp('gap_exit_pct'):g}%)" in by_key["gap_20pct"][1]
    assert by_key["entry_day_low"][1] == f"the close of day {tp('entry_day')}"
    assert by_key["day3_sell_half"][1] == f"day {tp('sell_half_day')} close"
    assert by_key["day3_no_progress"][1] == f"day {tp('no_progress_day')} closes at or below the fill"
    assert by_key["trail_after_day3"][1] == f"from the close of day {tp('trail_from_day')}"
    assert by_key["day5_exit"][1] == f"day {tp('final_exit_day')} close"
    assert f"before day {tp('no_breakeven_before_day')} just because it is green" in by_key["no_breakeven"][2]
    told = {"sell_half_pct": 7.5, "abnormal_day_pct": 11.0, "gap_exit_pct": 19.0, "trail_cents": 0.3,
            "trail_cents_max": 0.6, "entry_day": 2, "sell_half_day": 4, "no_progress_day": 6, "trail_from_day": 7,
            "final_exit_day": 9, "no_breakeven_before_day": 8}
    with edits(FULL, *[(("rules", "plan", key), value) for key, value in told.items()]):
        moved = {row[0]: row for row in table(FULL, "exits", EXIT_TABLE)}
        assert "(+7.5% from the fill)" in moved["sell_half_8pct"][1] and "30-60 cents" in moved["sell_half_8pct"][2]
        assert "(+11%)" in moved["abnormal_10pct"][1] and "(+19%)" in moved["gap_20pct"][1]
        assert [moved[k][1] for k in ("entry_day_low", "day3_sell_half", "day3_no_progress", "trail_after_day3",
                                      "day5_exit")] == ["the close of day 2", "day 4 close",
                                                        "day 6 closes at or below the fill",
                                                        "from the close of day 7", "day 9 close"]
        assert "before day 8 just" in moved["no_breakeven"][2] and "the +7.5% raise above" in moved["no_breakeven"][2]
    marks = "; ".join(f"{k}: {v}" for k, v in sp.SOURCE_MARKS.items())
    assert line(FULL, "exits", "Source marks:") == (
        f"Source marks: {marks}. Each level is measured from the booked fill, the price the model's walk takes as "
        "its entry. The table's words are plan.EXIT_RULES as written, including the figures its third-party rule "
        "quotes.")
    # measured from the booked fill: a plan filled over its buy stop takes its levels from the fill
    row = record.replay(_ticket(), _bars((101.0, 109.1, 100.5, 108.0)))
    assert row["entry_ref"] == 101.0 and ("sell_half", round(101.0 * 1.08, 2)) in _events(row)


#: the walk's steps, in the page's order, each as the page words it
WALK_WORDS = (
    ("expired", "a session after the final day finds the plan expired"),
    ("stop_at_open", "an open at or under the stop: stopped at the open, which can be well under the stop"),
    ("gap_20pct", "an open at or over the gap-exit level: the whole position sold at the open"),
    ("stop_intraday", "a low at or under the stop: stopped at the stop (the stop wins over any later level that day)"),
    ("sell_half_8pct", "a high at or over the sell-half level, once: half sold at that level (or the open, if "
                       "higher), and the stop raised under the day's high"),
    ("abnormal_10pct", "a close at or over the abnormal-close level: the stop raised under the day's high; the model "
                       "sells nothing on it"),
    ("day3_no_progress", "on the no-progress day, a close at or under the fill: the whole position exits at the close"),
    ("day3_sell_half", "on the sell-half day, half not yet sold: half sold at the close"),
    ("entry_day_low", "at the close of the entry day the stop rises to that day's low when it is higher"),
    ("trail_after_day3", "from the close of the trail day the stop rises to each day's low; it never moves down"),
    ("day5_exit", "on the final day: the remainder sold at the close"),
)


def walk_items() -> list[str]:
    said = items(FULL, "exits")
    assert len(said) == len(WALK_WORDS)
    return said


def test_each_walk_step_books_what_its_words_say():
    assert walk_items() == [f"{key}: {words}" for key, words in WALK_WORDS]
    assert line(FULL, "exits", "The model's walk") == (
        "The model's walk (plan.follow()) reads each session in this order, and the earliest step that closes the "
        "position ends it:")
    final, trail = plan.FINAL_EXIT_DAY, plan.TRAIL_CENTS
    # expired: a session after the final day
    late = _walk(*_run(final + 1))
    assert late["status"] == "expired" and _walk(*_run(final))["status"] == "exit"
    # stop_at_open: at or under the stop, at that open -- which can be well under the stop
    for o in (96.0, 91.0):
        w = _walk((o, 97.0, o - 0.5, 96.5))
        assert (w["status"], _events(w)) == ("stopped", [("stopped_at_open", o)])
    assert _walk((96.01, 97.0, 96.01, 96.5))["status"] != "stopped"
    # gap_20pct: at or over the gap-exit level, the whole position at the open
    gap = _walk((120.0, 125.0, 119.0, 124.0))
    assert (gap["status"], _events(gap), gap["remaining"]) == ("exit", [("gap_exit", 120.0)], 0)
    assert "gap_exit" not in [e for e, _ in _events(_walk((119.99, 119.99, 119.0, 119.5)))]
    # stop_intraday: a low at or under the stop, at the stop; and the stop wins over a level the same bar reached
    low = _walk((100.5, 101.0, 96.0, 100.0))
    assert (low["status"], _events(low)) == ("stopped", [("stopped", 96.0)])
    assert _walk((100.5, 101.0, 96.01, 100.0))["status"] != "stopped"
    wins = _walk((100.5, 109.0, 95.0, 100.0))
    assert (wins["status"], _events(wins)) == ("stopped", [("stopped", 96.0)])
    # sell_half_8pct: at the level, or the open if higher; the stop raised under the day's high; and once
    half = _walk((100.5, 108.0, 100.0, 107.0))
    assert _events(half, 1)[:2] == [("sell_half", 108.0), ("stop_raised", round(108.0 - trail, 2))]
    assert (half["sold"], half["remaining"], half["current_stop"]) == (5, 5, round(108.0 - trail, 2))
    assert "sell_half" not in [e for e, _ in _events(_walk((100.5, 107.99, 100.0, 107.0)))]
    opened = _walk((109.0, 109.5, 108.5, 109.2))
    assert _events(opened, 1)[0] == ("sell_half", 109.0)
    again = _walk((100.5, 108.5, 100.0, 108.2), (108.4, 109.0, 108.3, 108.9))
    assert [e for e, _ in _events(again)].count("sell_half") == 1
    # abnormal_10pct: the stop raised under the day's high, and nothing sold on it
    abnormal = _walk((100.5, 108.5, 100.0, 108.2), (108.4, 111.0, 108.3, 110.0))
    assert _events(abnormal, 2) == [("abnormal_day", 110.0)]
    assert abnormal["current_stop"] == round(111.0 - trail, 2) and abnormal["sold"] == 5
    under = _walk((100.5, 108.5, 100.0, 108.2), (108.4, 111.0, 108.3, 109.99))
    assert _events(under, 2) == [] and under["current_stop"] == round(108.5 - trail, 2)
    # day3_no_progress: a close at or under the fill on that day, the whole position at the close
    flat = _walk(QUIET, _up(0), (100.5, 101.0, 99.9, 100.0))
    assert (flat["status"], _events(flat, 3), flat["remaining"]) == ("exit", [("no_progress", 100.0)], 0)
    # day3_sell_half: half not yet sold, at the close
    third = _walk(QUIET, _up(0), (100.5, 101.0, 99.9, 100.01))
    assert _events(third, 3)[0] == ("sell_half", 100.01) and third["sold"] == 5
    sold = _walk((100.5, 108.5, 100.0, 108.2), (108.4, 108.6, 108.3, 108.5), (108.5, 108.8, 108.4, 108.6))
    assert not [e for e, _ in _events(sold, 3) if e == "sell_half"]                    # already sold: not again
    # entry_day_low: at the close of the entry day, to that day's low when it is higher
    first = _walk(QUIET)
    assert _events(first) == [("stop_raised_to_entry_low", QUIET[2])] and first["current_stop"] == QUIET[2]
    assert "stop_raised_to_entry_low" not in [e for e, _ in _events(half)]            # the stop already sat higher
    # trail_after_day3: from the close of the trail day, each day's low; never down
    trailed = _walk(QUIET, (100.6, 101.2, 100.0, 101.0), (101.0, 102.0, 100.8, 101.8), (101.8, 103.0, 101.5, 102.5))
    assert _events(trailed, 2) == [] and trailed["events"][-2:] == [
        {"day": 3, "date": AFTER[2], "event": "stop_trailed", "price": 100.8},
        {"day": 4, "date": AFTER[3], "event": "stop_trailed", "price": 101.5}]
    stops = [e["price"] for e in trailed["events"] if e["event"] in ("stop_raised_to_entry_low", "stop_trailed")]
    assert stops == sorted(stops) and plan.TRAIL_FROM_DAY == 3
    # day5_exit: the remainder at the close
    done = _walk(*_run(final))
    assert (done["status"], _events(done, final)[-1], done["remaining"]) == ("exit", ("day5_exit", _run(final)[-1][3]), 0)


def test_the_walk_applies_its_steps_in_the_order_the_page_lists():
    order = [key for key, _ in WALK_WORDS]
    assert [key for key, _ in sp.WALK] == order
    final = plan.FINAL_EXIT_DAY
    # a bar that meets an earlier step and a later one is booked by the earlier
    cases = (
        ("expired", "stop_at_open", _walk(*_run(final), (90.0, 91.0, 89.0, 90.5)), None),
        ("stop_at_open", "sell_half_8pct", _walk((95.0, 130.0, 94.0, 125.0)), "stopped_at_open"),
        ("gap_20pct", "stop_intraday", _walk((121.0, 122.0, 95.0, 96.5)), "gap_exit"),
        ("stop_intraday", "sell_half_8pct", _walk((100.5, 109.0, 96.0, 100.0)), "stopped"),
        ("day3_no_progress", "day3_sell_half", _walk(QUIET, _up(0), (100.5, 101.0, 99.9, 99.95)), "no_progress"),
    )
    for earlier, later, walked, event in cases:
        assert order.index(earlier) < order.index(later)
        if event is None:
            assert walked["status"] == "expired" and "stopped_at_open" not in [e for e, _ in _events(walked)]
        else:
            assert [e for e, _ in _events(walked) if e != "stop_raised_to_entry_low"][-1] == event, (earlier, later)
            assert walked["remaining"] == 0
    # steps that do not close the position follow one another inside a bar, in the page's order
    same_bar = _walk((100.5, 111.0, 100.0, 110.5))
    assert [e for e, _ in _events(same_bar, 1)] == ["sell_half", "stop_raised", "abnormal_day"]
    assert order.index("sell_half_8pct") < order.index("abnormal_10pct") < order.index("entry_day_low")
    third = _walk(QUIET, (100.6, 101.2, 100.0, 101.0), (101.0, 102.0, 100.8, 101.8))
    assert [e for e, _ in _events(third, 3)] == ["sell_half", "stop_trailed"]
    assert order.index("day3_sell_half") < order.index("trail_after_day3") < order.index("day5_exit")
    last = _walk(*_run(final))
    assert [e for e, _ in _events(last, final)] == ["stop_trailed", "day5_exit"]


def test_a_position_of_one_share_is_sold_whole_and_an_odd_one_sells_the_larger_half():
    said = line(FULL, "exits", "Every sale is whole shares")
    assert said == (
        "Every sale is whole shares, so a position of one share cannot be halved: the half-sale step sells it all, "
        "and the same bars can give a different R at a different size. On a red night the instruction of a plan "
        f"still held gains the words {plan.RED_CLAUSE}; the model moves no stop and books no sale for them. A "
        "setting-up plan is walked the same way.")
    day = (100.5, 108.5, 100.0, 108.2)
    assert [_walk(day, shares=n)["sold"] for n in (1, 2, 3, 5, 10)] == [1, 1, 2, 3, 5]
    one = _walk(day, shares=1)
    assert (one["status"], one["remaining"], _events(one)) == ("exit", 0, [("sell_half", 108.0)])
    # the same bars, another size, another R
    bars = (day, (108.4, 108.6, 108.3, 108.5), (108.5, 108.8, 108.4, 108.6), (108.6, 108.9, 108.45, 108.6),
            (108.6, 109.0, 108.5, 108.8))
    results = {n: record.r_multiple(_walk(*bars, shares=n), 96.0) for n in (1, 2, 3)}
    assert None not in results.values() and len(set(results.values())) == 3, results
    # a red night adds its words to a held plan's instruction and moves nothing
    green, red = _walk(QUIET, regime="green"), _walk(QUIET, regime="red")
    assert red["instruction"] == f"{green['instruction']} {plan.RED_CLAUSE}"
    assert {k: v for k, v in red.items() if k not in ("instruction", "regime")} == \
        {k: v for k, v in green.items() if k not in ("instruction", "regime")}
    stopped = _walk((95.0, 96.0, 94.0, 95.5), regime="red")
    assert plan.RED_CLAUSE not in stopped["instruction"]                               # a plan still held, and no other
    # a setting-up plan is walked the same way once its buy stop is reached
    for bars_ in ((day,), (QUIET, _up(0), (100.5, 101.0, 99.9, 100.0))):
        burst, coil = _walk(*bars_), _walk(*bars_, kind="anticipation")
        assert burst["events"] == coil["events"] and burst["status"] == coil["status"]


def test_the_break_even_rule_is_attributed_to_the_third_party_that_measured_it():
    shares = FULL["rules"]["ep_9m"]["min_volume"]
    assert line(FULL, "exits", "Attribution.") == (
        "Attribution. no_breakeven is a third party's measurement, theStrat Lab EP9M backtest, of a different setup "
        f"(the episodic pivot on at least {shares:,} shares), carried over by this build and not validated on bursts "
        "here.")
    third = [rule for rule in plan.EXIT_RULES if rule["source"] == "T"]
    assert [rule["key"] for rule in third] == ["no_breakeven"] and "theStrat Lab EP9M backtest" in third[0]["rule"]
    assert shares == scans.EP9M_MIN_VOLUME
    # the model's walk has no such step: a green second day moves no stop to the fill
    walked = _walk(QUIET, (100.6, 103.0, 100.4, 102.8))
    assert walked["current_stop"] == QUIET[2] < 100.0 and "no_breakeven" not in [key for key, _ in sp.WALK]


# ------------------------------------------------------------------------ at a stop ----
def test_what_the_model_books_at_a_stop():
    entry_day = tp("entry_day")
    lines = lines_of(FULL, "stops")
    assert lines[0] == (
        "The stop on a ticket is a stop-market order. A real order fills at whatever the market gives after it is "
        "touched; the model does not know that price and books either of these (plan.follow()), and "
        "record.r_multiple() turns the sales into R:")
    assert items(FULL, "stops") == [
        "A session that opens at or under the stop is booked out at that open; the loss is then larger than the "
        "ticket's risk.",
        "A session whose low reaches the stop, after an open above it, is booked out at exactly the stop price. "
        "Slippage past the stop inside the day is not modelled, so a plan filled at the open and stopped the same "
        "day always reads exactly minus one R.",
        "The stop wins inside a bar: a bar that reached the stop and a sale level alike is booked as stopped.",
        "A stop raised by an exit step can sit above the fill, so a plan can be stopped at a gain.",
        f"A day {entry_day} that opened under the buy stop, reached it, and also reached the stop is uncertain unless "
        "its minute bars can order them."]
    assert lines[-2] == ("The daily brief's model record reads every stopped ticket as booked, at that session's "
                         "close and at its low. The close and the low are bounds, not results.")
    pick = _ticket()
    # opened at or under the stop on a later day: booked at that open, a loss larger than the ticket's risk
    gapped = record.replay(pick, _bars((100.0, 101.0, 99.5, 100.5), (94.0, 95.0, 93.0, 94.5)))
    assert (gapped["status"], gapped["exit_price"]) == ("stopped", 94.0)
    assert record.r_multiple(gapped, pick["stop"]) == round((94.0 - 100.0) / (100.0 - 96.0), 2) < -1
    # filled at the open and stopped the same day: exactly the stop, exactly minus one R, however low the day went
    for open_, low in ((100.0, 96.0), (101.5, 90.0), (102.0, 95.99)):
        same = record.replay(pick, _bars((open_, open_ + 0.5, low, low + 0.2)))
        assert (same["status"], same["exit_price"]) == ("stopped", 96.0)
        assert record.r_multiple(same, pick["stop"]) == -1.0, (open_, low)
    # the stop wins inside a bar
    alike = record.replay(pick, _bars((100.0, 109.0, 96.0, 100.0)))
    assert alike["status"] == "stopped" and "sell_half" not in [e for e, _ in _events(alike)]
    # a stop raised by an exit step can sit above the fill: stopped at a gain
    gain = record.replay(pick, _bars((100.0, 108.5, 99.8, 108.2), (108.4, 108.5, 107.0, 107.5)))
    raised = round(108.5 - plan.TRAIL_CENTS, 2)
    assert (gain["status"], gain["exit_price"]) == ("stopped", raised) and raised > gain["entry_ref"]
    assert record.r_multiple(gain, pick["stop"]) > 0
    # opened under the buy stop, reached it, and also reached the stop: uncertain, unless the minutes order them
    from src import intraday
    from tests.test_intraday import day as minute_day, obj, pick as minute_pick
    both = record.fill(pick, _bars((99.0, 100.5, 95.5, 96.5))[0])
    assert (both[0], both[3]) == (record.UNCERTAIN, "stop_sequence") and "stop_sequence" in intraday.RESOLVABLE
    p = minute_pick()
    bar = minute_day(99.0, 100.6, 95.5, 96.5)
    assert record.replay(p, [bar])["status"] == record.UNCERTAIN
    ordered = record.replay(p, [bar], minutes=obj([(0, 99.0, 99.5, 98.9, 99.4), (5, 99.6, 100.6, 99.5, 100.2),
                                                   (60, 100.2, 100.3, 95.5, 96.5)], p))
    assert (ordered["status"], ordered["exit_price"]) == ("stopped", p["stop"])     # the fill came first: stopped
    assert record.r_multiple(ordered, p["stop"]) == -1.0


# ------------------------------------------------------------------ the scorecard ----
def rr(key: str):
    return FULL["rules"]["record"][key]


def test_the_scorecard_counts_and_scores_as_the_page_says():
    window, followed, floor, benchmark = rr("scorecard_sessions"), rr("open_plan_sessions"), rr("scorecard_min_plans"), rr("benchmark")
    assert items(FULL, "scorecard")[:5] == [
        "A plan's result in R is the sum over its sales of shares sold times the gain from the fill, divided by the "
        "whole position times the distance from the fill to the published stop.",
        f"Plans picked in the last {window} sessions are counted; a plan is followed for {followed} sessions.",
        f"Rates and averages are printed only from {floor} settled plans; under that the scorecard prints counts.",
        f"The benchmark {benchmark} over the same days is a comparison line beside it.",
        "Each night's re-offer of the same setup is a new plan and is counted again; a later run of the same session "
        "replaces a plan it issues again, and a plan it no longer issues stays."]
    assert {f"record.{k}": v for k, v in FULL["rules"]["record"].items()} == record.RULES
    # R: shares sold times the gain from the fill, over the whole position times the fill-to-stop distance
    walked = record.replay(_ticket(), _bars((101.0, 109.5, 100.5, 109.2), (109.3, 109.6, 109.0, 109.4),
                                            (109.4, 109.9, 109.3, 109.8), (109.8, 110.3, 109.5, 109.9),
                                            (109.9, 110.2, 109.6, 110.0)))
    sales = [(e["shares"], e["price"]) for e in walked["events"] if e.get("shares")]
    fill, stop = walked["entry_ref"], _ticket()["stop"]
    assert fill == 101.0 and len(sales) == 2 and sum(n for n, _ in sales) == 10
    by_hand = round(sum(n * (price - fill) for n, price in sales) / (10 * (fill - stop)), 2)
    assert record.r_multiple(walked, stop) == by_hand and by_hand > 0
    assert record.r_multiple({**walked, "events": walked["events"][:-1]}, stop) is None     # not every share sold yet
    # the window: a plan picked that many sessions back is counted, one a session older is not; and its horizon
    session = "2026-09-10"
    back = record.sessions_before({}, session, window + 1)
    picks = [_ticket(ticker="IN", date=back[1]), _ticket(ticker="OUT", date=back[0])]
    rows = record.scorecard_rows({"picks": picks}, {}, session)
    assert [row["ticker"] for row in rows] == ["IN"]
    assert rows[0]["horizon"] == plan.next_sessions(date.fromisoformat(back[1]), followed)[-1].isoformat()
    # rates only from the floor
    settled = lambda n: [{"bucket": "settled", "r": 1.0 if i % 2 else -1.0, "spy_pct": 0.5, "filled": True,
                          "uncertainty": None} for i in range(n)]
    at, under = record.summarize_scorecard(settled(floor)), record.summarize_scorecard(settled(floor - 1))
    assert at["readable"] is True and at["win_rate"] is not None and at["avg_r"] is not None
    assert under["readable"] is False and under["win_rate"] is None and under["avg_r"] is None
    assert (under["settled"], under["wins"], under["losses"]) == (floor - 1, (floor - 1) // 2, floor - 1 - (floor - 1) // 2)
    assert at["spy_avg_pct"] == 0.5 and at["benchmark_pairs"] == floor and benchmark == record.BENCHMARK
    # a re-offer on a later night is another plan; a re-run of a night replaces what it issues again and keeps the rest
    rec = record.append(record.empty(), "2026-09-09", [_ticket(ticker="AAA"), _ticket(ticker="BBB")])
    rec = record.append(rec, "2026-09-10", [_ticket(ticker="AAA")])
    assert [(p["date"], p["ticker"]) for p in rec["picks"]] == [("2026-09-09", "AAA"), ("2026-09-09", "BBB"),
                                                                 ("2026-09-10", "AAA")]
    again = record.append(rec, "2026-09-09", [_ticket(ticker="AAA", shares=7)])
    assert [(p["date"], p["ticker"], p["shares"]) for p in again["picks"]] == [
        ("2026-09-09", "AAA", 7), ("2026-09-09", "BBB", 10), ("2026-09-10", "AAA", 10)]


def test_tonights_scorecard_and_the_records_own_reading_are_printed_as_recorded():
    card, reading = FULL["scorecard"], FULL["scorecard_reading"]
    assert line(FULL, "scorecard", "Tonight:") == (
        f"Tonight: {card['plans']} plans, {card['settled']} settled; rates are read.")
    assert card["readable"] is True and card["plans"] != card["settled"]
    with edits(FULL, (("scorecard", "plans"), 31), (("scorecard", "settled"), 7), (("scorecard", "readable"), False)):
        assert line(FULL, "scorecard", "Tonight:") == "Tonight: 31 plans, 7 settled; counts only, under the floor."
    version = FULL["rules"]["pipeline"]["scorecard_reading_version"]
    lines = lines_of(FULL, "scorecard")
    start = lines.index(f"The record's own reading of it (version {version}):")
    assert lines[start + 1:] == reading["sentences"] and len(reading["sentences"]) >= 4
    with edited(FULL, ("rules", "pipeline", "scorecard_reading_version")):
        assert "The record's own reading of it (the rules archive no version of it):" in lines_of(FULL, "scorecard")
    with edited(FULL, ("scorecard_reading",)):
        assert lines_of(FULL, "scorecard")[-1] == "Tonight: this record carries no reading of its scorecard."
    with edited(FULL, ("scorecard",)):
        assert "Tonight: this record carries no scorecard." in lines_of(FULL, "scorecard")


# ------------------------------------------------------------ the execution handoff ----
def test_the_handoff_says_its_rules_are_the_codes_and_no_records():
    assert lines_of(FULL, "handoff")[0] == ("These are service rules no record archives: the code's as it stands, "
                                            "which a file made under older code need not have followed.")
    _, r = sp.render(FULL)
    for name in ("morning.POLICY", "orders.REASONS", "orders.MORNING_REASONS", "orders.ENTRY_REASONS",
                 "orders.GO_STATES", "orders.MORNING_RULE", "orders.VERSION", "orders.MODE", "orders.NIGHT_CHECKS",
                 "orders.TICKET_CHECKS", "orders.TICKET_STATUSES", "orders.REVIEW_REASONS", "orders.HALT_CLEAR",
                 "orders.ENTRY_PHASES", "orders.CANCEL_ALL_REASONS", "morning.PRICE_STATES", "morning.LIMITS"):
        assert name in r.service, name                 # each is named in the page's closing list as the code's own
    assert not any(key.startswith(("orders.", "morning.")) for key in sp.archived_keys(r))
    # and the closing note lists every one of them, by name, as read from the code as it stands
    listed = "Read from the code as it stands, which no record archives: "
    assert line(FULL, "sources", listed) == listed + ", ".join(r.service) + "."
    assert len(r.service) == len(set(r.service)) > len(sp.SECTIONS)


def test_the_morning_check_is_stated_with_the_collectors_own_policy(monkeypatch):
    from tests.test_morning import NOW, SESSION, quote, trade
    policy = morning.POLICY
    assert line(FULL, "handoff", "A morning check quotes") == (
        f"A morning check quotes each published ticket from {policy['preopen_minutes']} minutes before the open until "
        f"the entry window ends: a quote no older than {policy['quote_max_age_seconds']} seconds and a trade no older "
        f"than {policy['trade_max_age_seconds']} seconds count as recent, the collection within "
        f"{policy['max_collection_seconds']} seconds. Each price is placed in a state among "
        f"{', '.join(morning.PRICE_STATES)}. Its limits, in its own words: {', '.join(morning.LIMITS)}.")
    # each number in its own place: the collector's policy told apart, then the collector driven under it
    told = {**policy, "preopen_minutes": 33, "quote_max_age_seconds": 61, "trade_max_age_seconds": 62,
            "max_collection_seconds": 185}
    monkeypatch.setattr(morning, "POLICY", told)
    assert ("from 33 minutes before the open until the entry window ends: a quote no older than 61 seconds and a "
            "trade no older than 62 seconds count as recent, the collection within 185 seconds.") in \
        line(FULL, "handoff", "A morning check quotes")
    ago = lambda seconds: NOW - timedelta(seconds=seconds)
    assert morning.quote_observation(quote(ago(61)), NOW, SESSION)["status"] == "recent"       # no older than
    assert morning.quote_observation(quote(ago(61.001)), NOW, SESSION)["status"] == "stale"
    assert morning.trade_observation(trade(ago(62)), NOW, SESSION)["status"] == "recent"
    assert morning.trade_observation(trade(ago(62.001)), NOW, SESSION)["status"] == "stale"
    # from that many minutes before the open, until the entry window ends
    opens = datetime.fromisoformat(FULL["run"]["timing"]["opens_at"])
    cutoff = datetime.fromisoformat(FULL["run"]["timing"]["cutoff_at"])
    assert morning._reason(FULL, opens - timedelta(minutes=33)) is None
    assert morning._reason(FULL, opens - timedelta(minutes=33, seconds=1)) == "before_collection_window"
    assert morning._reason(FULL, cutoff - timedelta(seconds=1)) is None
    assert morning._reason(FULL, cutoff) == "entry_window_ended"
    # every state the page lists is one the collector can give, and it gives no other
    levels = {"stop": 96.0, "entry_low": 98.0, "trigger": 100.0, "limit": 102.0, "day2_spent_above": 104.0}
    seen = {morning.price_state(price, levels, "recent") for price in (95.0, 96.0, 97.0, 99.0, 100.0, 101.0, 102.0,
                                                                         103.0, 104.0, 105.0)}
    seen.add(morning.price_state(101.0, levels, "stale"))
    assert seen == set(morning.PRICE_STATES)


def test_orders_json_is_stated_with_the_handoffs_own_lists_and_trading_needs_every_check(monkeypatch):
    from tests.test_orders import page
    assert line(FULL, "handoff", "Written after the brief") == (
        f"Written after the brief (version {orders.VERSION}): an entry for each published ticket, the order as the "
        f"record wrote it, its exit plan and its checks. Its mode is {orders.MODE} until the go-live gate says "
        f"otherwise. The night's checks: {', '.join(orders.NIGHT_CHECKS)}; each ticket's own: "
        f"{', '.join(orders.TICKET_CHECKS)}. A ticket is {', '.join(orders.TICKET_STATUSES)}; a reason among "
        f"{', '.join(orders.REVIEW_REASONS)} holds it for a person's review rather than blocking it. Trading is "
        "allowed only when every night check passes and a ticket is go.")
    assert table(FULL, "handoff", "Why a night or a ticket is not go") == [[k, v] for k, v in orders.REASONS.items()]
    built = orders.build(json.dumps(FULL).encode())
    assert built["version"] == orders.VERSION and built["mode"] == orders.MODE == "paper"
    assert [c["key"] for c in built["night_checks"]] == list(orders.NIGHT_CHECKS)
    assert [c["key"] for c in built["tickets"][0]["checks"]] == list(orders.TICKET_CHECKS)
    assert len(built["tickets"]) == len(morning.admitted_rows(FULL))                   # an entry for each ticket
    ticket = built["tickets"][0]
    row = next(b for b in FULL["bursts"] if b["ticker"] == ticket["symbol"])
    assert ticket["entry"]["stop_price"] == row["plan"]["entry_ref"] and ticket["entry"]["limit_price"] == row["plan"]["limit"]
    assert ticket["exit_plan"] and ticket["shares"] == row["plan"]["shares"]         # the order as the record wrote it
    # a review reason alone holds a ticket; any other blocks it; none is go
    for reason in orders.REVIEW_REASONS:
        assert orders.ticket_status([reason]) == "human_review"
    for reason in set(orders.REASONS) - set(orders.REVIEW_REASONS):
        assert orders.ticket_status([reason]) == "blocked" and orders.ticket_status([reason, orders.REVIEW_REASONS[0]]) == "blocked"
    assert orders.ticket_status([]) == "go" and {"go", "human_review", "blocked"} == set(orders.TICKET_STATUSES)
    # trading: every night check passed and a ticket go; one check failed, or no go ticket, and it is not allowed
    real = orders._night
    passing = lambda data, tickets: [{**c, "status": "pass", "reason": None} for c in real(data, tickets)]
    monkeypatch.setattr(orders, "_night", passing)
    assert orders.build(page("next"))["trade_allowed"] is True
    assert orders.build(page("full"))["trade_allowed"] is False                       # its one ticket is held for review
    for failed in orders.NIGHT_CHECKS:
        monkeypatch.setattr(orders, "_night", lambda data, tickets: [
            {**c, "status": "fail", "reason": "late_publish"} if c["key"] == failed else c for c in passing(data, tickets)])
        assert orders.build(page("next"))["trade_allowed"] is False, failed


def test_the_go_cancel_file_says_go_only_as_the_page_says():
    from tests.test_orders import allowed_orders, anticipation_orders, decided, receipt_for
    from tests.test_orders_morning_file import before, go_night
    states = "; ".join(f"{kind}: {', '.join(names)}" for kind, names in orders.GO_STATES.items())
    assert line(FULL, "handoff", "It always stands beside") == (
        "It always stands beside an orders.json this code wrote. The evening writes every ticket cancel; the morning "
        f"rewrites it from the morning check bound to the record. A ticket is go only in a waiting price state "
        f"({states}), with the halt source clear ({', '.join(orders.HALT_CLEAR)}) and inside an entry phase "
        f"({', '.join(orders.ENTRY_PHASES)}); anything it cannot read as clear cancels. A file that is missing, or "
        "bound to other bytes than this orders.json, cancels every ticket "
        f"({orders.MORNING_RULE['missing_or_unbound']}; the entry reasons below name each). A file that stands and "
        f"records no check says so itself, and cancels every ticket under {', '.join(orders.CANCEL_ALL_REASONS)}.")
    assert table(FULL, "handoff", "Why the go/cancel file cancels a ticket") == \
        [[k, v] for k, v in orders.MORNING_REASONS.items()]
    raw, doc = allowed_orders()
    burst = doc["tickets"][0]
    coil_raw, coil_doc, coil = anticipation_orders()
    # a waiting price state, by the kind of ticket: every state the collector can give is go or cancel as listed
    for state in morning.PRICE_STATES:
        assert (decided(raw, receipt_for(doc, burst, state=state))[0] == "go") is (state in orders.GO_STATES["burst"])
        assert (decided(coil_raw, receipt_for(coil_doc, coil, state=state))[0] == "go") is \
            (state in orders.GO_STATES["anticipation"]), state
    assert set(orders.GO_STATES) == set(plan.KINDS)
    # the halt source clear; anything it cannot read as clear cancels
    for halt in orders.HALT_CLEAR:
        assert decided(raw, receipt_for(doc, burst, halt=halt))[0] == "go"
    for halt, blocks in (("halt_reported", True), ("unknown", None), (None, None), ("a_word_never_written", None)):
        assert decided(raw, receipt_for(doc, burst, halt=halt, blocks=blocks))[0] == "cancel"
    # inside an entry phase
    for phase in orders.ENTRY_PHASES:
        assert decided(raw, receipt_for(doc, burst, phase=phase))[0] == "go"
    assert decided(raw, receipt_for(doc, burst, phase="ended")) == ("cancel", ["outside_entry_window"])
    # the evening's file: every ticket cancel, under a reason of the list
    pending = orders.pending_morning(raw)
    assert pending["cancel_all"] is True and pending["cancel_all_reason"] in orders.CANCEL_ALL_REASONS
    assert {t["decision"] for t in pending["tickets"]} == {"cancel"} and pending["status"] == orders.PENDING
    assert orders.build_morning(raw, None)["cancel_all_reason"] in orders.CANCEL_ALL_REASONS      # no check made
    assert set(orders.CANCEL_ALL_REASONS) <= set(orders.MORNING_REASONS)
    # missing, or bound to other bytes: every ticket cancelled
    night_raw, night = go_night()
    for other, reason in ((None, "morning_file_missing"),
                          (orders.encode(orders.build_morning(raw, receipt_for(doc, burst))), "morning_file_unbound")):
        out = orders.entry_decisions(night_raw, other, before(night))
        assert (out["cancel_all"], out["cancel_all_reason"]) == (True, reason)
        assert {t["decision"] for t in out["tickets"].values()} == {"cancel"}
    assert orders.MORNING_RULE["missing_or_unbound"] == "cancel_all"


def test_an_execution_agent_cancels_for_the_earliest_reason_in_the_pages_order():
    from tests.test_orders import allowed_orders, golden_orders, receipt_for
    from tests.test_orders_morning_file import before, checked_for, decisions, go_night, reseal
    assert line(FULL, "handoff", "An execution agent enters a ticket only when") == (
        "An execution agent enters a ticket only when the go/cancel file is bound to this orders.json, says a check "
        "was made, lists the ticket as go and its deadline has not passed; it cancels for the earliest of these that "
        "applies, in this order:")
    rows = table(FULL, "handoff", "Why an execution agent does not enter a ticket")
    assert rows == [[k, v] for k, v in orders.ENTRY_REASONS.items()]
    order = [row[0] for row in rows]
    raw, doc = go_night()                               # NVDA is go, COIL held for review
    until = datetime.fromisoformat(doc["tickets"][0]["entry"]["valid_until"])
    checked = checked_for(raw, doc)
    assert decisions(raw, checked, before(doc))["NVDA"] == ("go", None)                 # every condition held
    whole = lambda orders_raw, morning_raw, now: orders.entry_decisions(orders_raw, morning_raw, now)["cancel_all_reason"]
    earlier = json.loads(golden_orders())
    earlier["version"] = orders.VERSION - 1
    not_allowed = orders.encode(orders.build(json.dumps(RED).encode()))
    other_raw, other = allowed_orders()
    pending_elsewhere = orders.encode(orders.pending_morning(other_raw))
    cancelled = checked_for(raw, doc, state="above_limit")
    unlisted = json.loads(checked)
    unlisted["tickets"], unlisted["summary"] = [], {"tickets": 0, "go": 0, "cancel": 0}
    # each pair: a case in which the two reasons both apply, and the earlier in the page's order is the one given
    pairs = (
        ("orders_earlier_version", "night_not_allowed", whole(orders.encode(orders.sealed(earlier)), None, before(doc))),
        ("night_not_allowed", "morning_file_missing", whole(not_allowed, None, before(doc))),
        ("morning_file_unbound", "morning_not_checked", whole(raw, pending_elsewhere, before(doc))),
        ("morning_not_checked", "ticket_not_go",
         decisions(raw, orders.encode(orders.pending_morning(raw)), before(doc))["COIL"][1]),
        ("ticket_not_go", "ticket_not_listed", decisions(raw, reseal(unlisted), before(doc))["COIL"][1]),
        ("ticket_not_listed", "past_valid_until", decisions(raw, reseal(unlisted), until)["NVDA"][1]),
        ("ticket_cancelled", "past_valid_until", decisions(raw, cancelled, until)["NVDA"][1]),
    )
    for first, second, given in pairs:
        assert given == first and order.index(first) < order.index(second), (first, second, given)
    # and each remaining reason alone
    assert whole(raw, b"{", before(doc)) == "morning_file_unreadable"
    assert decisions(raw, cancelled, before(doc))["NVDA"] == ("cancel", "ticket_cancelled")
    assert decisions(raw, checked, until)["NVDA"] == ("cancel", "past_valid_until")       # its deadline has passed
    assert {first for first, _, _ in pairs} | {"morning_file_unreadable", "morning_file_missing", "past_valid_until"} \
        == set(order)


# --------------------------------------------------------------- the go-live gate ----
def test_the_gate_is_true_only_when_every_condition_holds_and_each_clause_is_the_codes():
    from tests.test_go_live import SHA, _live, _unmet, morning_for, previous_record
    rules = FULL["rules"]["go_live"]
    need, by, due = rules["on_time_sessions"], rules["publish_by_et"], rules["morning_due_ct"]
    assert lines_of(FULL, "go-live")[0] == (f"Whether an execution agent may treat orders.json as live rather than "
                                            f"paper (version {rules['version']}). It is true only when every "
                                            "condition holds:")
    conditions = items(FULL, "go-live")[:len(go_live.CRITERIA)]
    assert conditions == [
        f"fidelity_protocol: the owner has recorded the one-sitting Fidelity protocol ({go_live.PROTOCOL_NAME}) as "
        "passed, dated no later than tonight's session; nothing here can pass it.",
        f"on_time_sessions: the {need} sessions up to the session before tonight's, consecutive and none missing, "
        f"were each published by {by} New York time on the session's own date, started automatically (a scheduled "
        "run, or the external dispatcher's guarded dispatch) and checked by a morning check that ran "
        f"({', '.join(go_live.MORNING_RAN)}) by {due} Chicago time on the session its plans were for."]
    assert [c.split(":")[0] for c in conditions] == list(go_live.CRITERIA) == list(go_live.CRITERIA_BY_VERSION[rules["version"]])
    assert lines_of(FULL, "go-live")[3:6] == [
        "No outcome is a condition: not a settled-plan count, a win rate, an expectancy or a study.",
        "Until it is true, orders.json is paper only.",
        "The gate decides nothing about any trade and places nothing."]
    assert {f"go_live.{k}": v for k, v in rules.items()} == go_live.RULES
    # true only when every condition holds; until then the handoff is paper
    ready = _live(copy.deepcopy(FULL))
    assert orders.live_ready(ready)["value"] is True and orders.build(json.dumps(ready).encode())["mode"] == "live"
    for key in go_live.CRITERIA:
        unmet = _unmet(_live(copy.deepcopy(FULL)), key)
        said = orders.live_ready(unmet)
        assert said["value"] is False and key in said["reasons"]
        assert orders.build(json.dumps(unmet).encode())["mode"] == "paper"
    # no outcome among the conditions: a ready gate is ready whatever the scorecard holds
    worse = _live(copy.deepcopy(FULL))
    worse["scorecard"].update(settled=0, wins=0, sum_r=-99.0)
    assert orders.live_ready(worse)["value"] is True
    # the clauses of an on-time session, each at its own line
    closed = lambda **over: go_live.close_session(previous_record(**over), SHA, morning_for(SHA))
    assert closed()["counted"] is True
    hour, minute = (int(part) for part in by.split(":"))
    at = datetime(2026, 11, 17, hour, minute, tzinfo=go_live.NEW_YORK)
    for late, counted in ((0, True), (1, False)):      # published by: at the minute is on time, a second after is not
        published = (at - timedelta(seconds=180) + timedelta(seconds=late)).astimezone(timezone.utc).isoformat()
        assert closed(published=published)["on_time"] is counted
    assert closed(published="2026-11-18T05:00:00+00:00")["on_time"] is False             # the session's own date
    assert closed(event="workflow_dispatch", flag=True)["automatic"] is True              # the guarded dispatch
    assert closed(event="workflow_dispatch", flag=False)["counted"] is False              # a hand-run publish
    hour, minute = (int(part) for part in due.split(":"))
    due_at = datetime(2026, 11, 18, hour, minute, tzinfo=go_live.CHICAGO)
    check = lambda generated, **more: go_live.close_session(
        previous_record(), SHA, morning_for(SHA, generated.astimezone(timezone.utc).isoformat(), **more))
    assert check(due_at)["morning_on_time"] is True and check(due_at + timedelta(minutes=1))["morning_on_time"] is False
    for status in go_live.MORNING_RAN:                 # a check that ran
        assert check(due_at - timedelta(minutes=5), status=status)["counted"] is True
    assert check(due_at - timedelta(minutes=5), status="inapplicable")["counted"] is False
    assert check(due_at - timedelta(days=1))["morning_on_time"] is False                 # the session its plans were for
    # consecutive and none missing, up to the session before tonight's
    from src import sessions
    tonight = date(2026, 11, 18)
    days = []
    day = tonight
    for _ in range(need):
        day = sessions.previous_session(day)
        days.append(day.isoformat())
    row = lambda d, counted=True: {"session": d, "counted": counted}
    ledger = [row(d) for d in sorted(days)]
    assert go_live.consecutive(ledger, tonight.isoformat()) == need
    assert go_live.consecutive(ledger[:-1], tonight.isoformat()) == 0                    # the newest one missing
    assert go_live.consecutive(ledger[:3] + ledger[4:], tonight.isoformat()) < need      # a gap
    assert go_live.consecutive(ledger[:-1] + [row(days[0], False)], tonight.isoformat()) == 0
    # nothing here can pass the protocol: the committed record is unpassed, and the page says how tonight read it
    assert go_live.protocol("2026-11-18")["passed"] is False


def test_tonights_gate_lines_are_the_records_own_conditions_met_or_not():
    gate = FULL["run"]["go_live"]
    lines = lines_of(FULL, "go-live")
    start = lines.index(f"Tonight, in the record's words: {gate['sentence']}")
    assert lines[start + 1:] == [f"{c['key']}: not met ({c['detail']})" for c in gate["criteria"]]
    assert all(c["met"] is False for c in gate["criteria"])
    from tests.test_go_live import _live
    ready = _live(copy.deepcopy(FULL))
    lines = lines_of(ready, "go-live")
    assert lines[-len(go_live.CRITERIA):] == [f"{c['key']}: met ({c['detail']})" for c in ready["run"]["go_live"]["criteria"]]
    assert f"Tonight, in the record's words: {ready['run']['go_live']['sentence']}" in lines
    # met is the record's own true, and nothing else reads as met
    for value in (None, "true", 1):
        with edited(FULL, ("run", "go_live", "criteria", 0, "met"), value):
            assert lines_of(FULL, "go-live")[-2].startswith("fidelity_protocol: not met (")


# -------------------------------------------------------------------- the funnel ----
def test_the_funnel_is_the_records_own_stages_counts_and_words():
    block, rules = FULL["funnel"], FULL["rules"]["funnel"]
    lines = lines_of(FULL, "funnel")
    assert lines[0] == f"The record's funnel ({rules['policy']}, version {rules['version']})."
    assert lines[1] == f"Tonight, in the record's words: {block['sentence']}"
    labels = block["labels"]
    for name, key, head in (("Where the reaction candidates stopped", "reaction", "reaction candidates"),
                            ("Where the listed setups stopped", "anticipation", "listed setups")):
        stages = block[key]["stages"]
        assert tables(section_html(FULL, "funnel"))[name][0] == ["stage", head]
        assert table(FULL, "funnel", name) == [[labels[k], str(n)] for k, n in stages.items() if n]
        assert any(n == 0 for n in stages.values()), "a stage with no name tonight is not printed"
    reaction = table(FULL, "funnel", "Where the reaction candidates stopped")
    assert sum(int(n) for _, n in reaction) == block["reaction"]["discovered"] == len(FULL["bursts"])
    # each name's stage is where the funnel's own rule puts it
    band = reader_coverage.admitted(FULL["breadth"]["regime"]["verdict"], FULL["rules"]["pipeline"]["trade_grades"],
                                    FULL["rules"]["pipeline"]["yellow_grades"])
    for row, burst in zip(block["reaction"]["rows"], FULL["bursts"]):
        assert row["ticker"] == burst["ticker"]
        assert row["stage"] == funnel_rules.reaction_stage(burst, band, FULL["cash_budget"], FULL["trades"])
    # the record's counts print, each on its own stage's row
    told = {stage: 11 + n for n, stage in enumerate(block["reaction"]["stages"])}
    with edited(FULL, ("funnel", "reaction", "stages"), told):
        assert table(FULL, "funnel", "Where the reaction candidates stopped") == [[labels[k], str(n)] for k, n in told.items()]
    with edited(FULL, ("funnel",)):
        assert lines_of(FULL, "funnel")[0] == "This record carries no funnel."
    with edited(FULL, ("rules", "funnel")):
        assert lines_of(FULL, "funnel")[0].startswith("This record's rules archive no funnel family: the candidate "
                                                      "funnel did not exist when it was made")


def test_the_files_after_the_record_are_listed_in_the_order_the_run_writes_them():
    import inspect
    assert line(FULL, "funnel", "After the record, the run writes") == "After the record, the run writes, in this order:"
    rows = table(FULL, "funnel", "What the run writes after the record")
    assert rows == [[files, words] for _, files, words in sp.AFTER_RECORD]
    source = inspect.getsource(pipeline.finish_publication)
    calls = [name for name in re.findall(r"^\s+(publish_\w+)\(", source, re.M)]
    assert calls == [writer for writer, _, _ in sp.AFTER_RECORD]                          # the run's own order
    # each row names the files its writer writes
    from src import agent_feed, brief, orders as handoff, research_outcomes, stop_research
    written = {"publish_stop_research": [stop_research.RECEIPT_FILE], "publish_research_outcomes": [research_outcomes.RECEIPT_FILE],
               "publish_brief": [brief.JSON_FILE, brief.MD_FILE],
               "publish_orders": [handoff.FILE, handoff.POSITIONS_FILE, handoff.MORNING_FILE],
               "publish_agent_feed": [f"{agent_feed.DIR}/{agent_feed.LATEST_FILE}", f"{agent_feed.DIR}/{agent_feed.INDEX_FILE}",
                                      f"{agent_feed.DIR}/{agent_feed.SESSIONS_DIR}/<session>/"],
               "publish_strategy": [sp.FILE]}
    for writer, files, _ in sp.AFTER_RECORD:
        assert files.split(", ") == written[writer], writer


# ------------------------------------------------- the record's own sentences ----
#: every sentence the page quotes as the record's own for the night: its section, where the record carries
#: it, and the page's own words when the record carries none
SENTENCES = (
    ("when", ("run", "delivery", "sentence"), "this record carries no delivery sentence."),
    ("universe", ("run", "universe", "label"), "this record carries no universe label."),
    ("coverage", ("run", "input_tolerance", "sentence"), "this record carries no stale-tolerance sentence."),
    ("coverage", ("run", "stale_followup", "sentence"), "this record carries no follow-up sentence."),
    ("coverage", ("run", "seed_stale", "sentence"), "this record carries no seed check."),
    ("admission", ("run", "admission", "sentence"), "this record carries no admission sentence."),
    ("reader", ("run", "reads", "sentence"), "the reads block writes a sentence only for a shortfall, and carries none."),
    ("reader", ("run", "reader_usage", "sentence"), "this record carries no reader cost."),
    ("events", ("run", "earnings", "sentence"), "this record carries no earnings sentence."),
    ("events", ("run", "sec_flags", "sentence"), "this record carries no SEC flags sentence."),
    ("events", ("run", "cross_check", "sentence"), "this record carries no cross-check sentence."),
    ("events", ("candidate_checks", "sentence"), "this record carries no candidate checks."),
    ("allocation", ("cash_budget", "sentence"), "this record carries no cash budget."),
    ("fills", ("run", "intraday", "sentence"), "this record carries no minute-bar sentence."),
    ("stops", ("scorecard", "note"), "this record carries no scorecard note."),
    ("go-live", ("run", "go_live", "sentence"), "this record carries no go-live gate."),
    ("funnel", ("funnel", "sentence"), "this record's funnel carries no sentence."),
)
QUOTED = "Tonight, in the record's words: "


def test_the_sentences_table_names_every_sentence_the_module_quotes_as_the_records():
    """The table is held to the module: a sentence the module quotes under "in the record's words" and the
    table does not name fails here, so a new one cannot go unread."""
    said = []
    for node in ast.walk(ast.parse(SOURCE)):
        if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "_tonight":
            first, second = node.args
            if not (isinstance(first, ast.Constant) and first.value is None):      # a sentence of the record's
                said.append(sorted(n.value for n in ast.walk(second) if isinstance(n, ast.Constant)
                                   and isinstance(n.value, str) and n.value.endswith(".")))
    reads = ["the reads block writes a sentence only for a shortfall, and carries none.",
             "this record carries no reads sentence."]
    assert sorted(said) == sorted([reads if missing == reads[0] else [missing] for _, _, missing in SENTENCES])
    assert SOURCE.count("in the record\\'s words: {_e(sentence)}") == 1          # one place quotes, and escapes


@pytest.mark.parametrize("anchor, path, missing", SENTENCES, ids=[".".join(p) for _, p, _ in SENTENCES])
def test_each_sentence_of_the_record_is_quoted_whole_and_alone_or_said_to_be_absent(anchor, path, missing):
    """A sentence is written into the fixture under test, never looked for in the rolling record: the page
    quotes it verbatim with nothing of its own beside it, and says in its own words when the record has none."""
    said = f"A sentence only {'.'.join(path)} carries, with 3 < 4 & \"quotes\"."
    with edited(FULL, path, said):
        assert line(FULL, anchor, QUOTED + "A sentence only") == QUOTED + said
        assert escape_html(said) in section_html(FULL, anchor) and said not in section_html(FULL, anchor)
    for none in (MISSING, "", "   ", None, 5, [said], {"sentence": said}):
        with edited(FULL, path, none):
            lines = lines_of(FULL, anchor)
            assert f"Tonight: {missing}" in lines and not [ln for ln in lines if "A sentence only" in ln], none


def test_the_sentences_the_fixtures_carry_are_the_ones_printed():
    """Over each page fixture as the pipeline wrote it: every sentence it carries is on the page, quoted."""
    quoted = 0
    for name, data in NAMED.items():
        for anchor, path, missing in SENTENCES:
            value = data
            for step in path:
                value = value.get(step) if isinstance(value, dict) else None
            if isinstance(value, str) and value.strip():
                assert QUOTED + re.sub(r"\s+", " ", value).strip() in lines_of(data, anchor), (name, path)
                quoted += 1
            else:
                assert f"Tonight: {missing}" in lines_of(data, anchor) or anchor == "reader", (name, path)
    assert quoted > len(SENTENCES) * len(NAMED) // 2


# ------------------------------------ one fuzz: any shape, any markup, JSON's words ----
#: a string no record writes, carrying every character HTML escapes
MARKUP = "<i data-x=\"1\">&'x"
RAW_MARKUP = "<i data-x"
#: every other shape a JSON value can take where the page expects something else; a number no float holds,
#: the largest a float does, and the three values Python and JSON name differently
SHAPES = ([1], 5, {}, None, True, float("nan"), 10 ** 400, 1e308)


def walk(value, path=()):
    """Every path of a record: each key of each object, and the first item of each list."""
    if isinstance(value, dict):
        for key, child in value.items():
            yield path + (key,)
            yield from walk(child, path + (key,))
    elif isinstance(value, list) and value:
        yield path + (0,)
        yield from walk(value[0], path + (0,))


def sightings(built: str) -> set:
    """Each place a spelling only Python writes stands as a word of its own, with the text either side of it:
    what ``PYTHON_WORD`` finds, found faster."""
    def inside_a_word(char: str) -> bool:
        return char.isalnum() or char == "_"
    seen = set()
    for word in ("None", "nan", "NaN", "True", "False", "inf", "Infinity"):
        at = built.find(word)
        while at >= 0:
            end = at + len(word)
            if not inside_a_word(built[at - 1:at]) and not inside_a_word(built[end:end + 1]):
                seen.add(built[max(at - 30, 0):end + 30])
            at = built.find(word, end)
    return seen


def clean(data: dict, built: str, untouched: set) -> str | None:
    """What is wrong with a page built from ``data``, or None: raw markup from the record, or a word only
    Python writes. A sighting the untouched page does not have, text around it and all, is read in full."""
    if RAW_MARKUP in built:
        return "the record's markup reached the page unescaped"
    if sightings(built) - untouched and python_words(text_of(built), data):
        return f"prints {python_words(text_of(built), data)}"
    return None


def test_the_fuzzs_quick_look_finds_what_the_slow_reading_finds():
    """The fuzz reads a page in full only where the quick look sees a Python word the untouched page lacks:
    the quick look must miss none, and a word swapped for another in the same place is still a new sighting."""
    said = ("None of the names; a None, (nan) NaN True. False inf Infinity -- and inside other words: information, "
            "finance, Nonetheless, Truely, nanny, inferred, None_x, xNone, a_True")
    for word in ("None", "nan", "NaN", "True", "False", "inf", "Infinity"):
        alone, within = f"{'x ' * 20}{word}{' y' * 20}", f"{'x ' * 20}a{word}b{' y' * 20}"
        assert PYTHON_WORD.findall(alone) == [word] and len(sightings(alone)) == 1 and word in next(iter(sightings(alone)))
        assert PYTHON_WORD.findall(within) == [] and sightings(within) == set()
        assert sightings(word) == {word} and sightings(f"({word})") == {f"({word})"}
    assert len(sightings(said)) == len(PYTHON_WORD.findall(said)) == 8
    assert sightings("no such word in information or finance") == set()
    untouched = sightings("<p>Tonight: None of the 18 stale stocks is on the seed alone.</p>")
    assert sightings("<p>Tonight: None</p>") - untouched and not sightings("<p>Tonight: none.</p>") - untouched
    record = {"sentence": "None of the 18 stale stocks is on the seed alone."}
    assert clean(record, "<p>Tonight: None</p>", untouched) == "prints ['None']"
    assert clean(record, "<p>Tonight: None of the 18 stale stocks is on the seed alone.</p>", set()) is None
    assert clean(record, f"<p>{MARKUP}</p>", set()) == "the record's markup reached the page unescaped"


def fuzz(base: dict, paths: list[tuple], build_whole=lambda path: False) -> tuple[int, int]:
    """The markup string at every path; then, at each path where that moved the page -- the paths the page
    reads -- every other shape. Nothing raises, no markup arrives unescaped and no Python word is printed.
    Returns how many paths the page reads and how many pages were built."""
    def page(data, path):
        if build_whole(path):
            return sp.build(json.dumps(data).encode())
        return sp.render(data)[0]
    assert python_words(text_of(page(base, ())), base) == []
    read, built, untouched = 0, 0, {}
    for path in paths:
        if build_whole(path) not in untouched:
            untouched[build_whole(path)] = (page(base, path), sightings(page(base, path)))
        whole, words = untouched[build_whole(path)]
        with edited(base, path, MARKUP):
            marked = page(base, path)
            built += 1
            if marked == whole:
                continue                                  # the page does not read this path
            assert clean(base, marked, words) is None, (path, MARKUP, clean(base, marked, words))
        read += 1
        judged = {whole, marked}                          # a page already judged is not judged again
        for shape in SHAPES:
            with edited(base, path, shape):
                try:
                    other = page(base, path)
                except Exception as exc:  # noqa: BLE001 -- the fuzz names the path and the shape
                    raise AssertionError(f"{'.'.join(map(str, path))} = {shape!r} raised {type(exc).__name__}: {exc}")
                built += 1
                if other not in judged:
                    assert clean(base, other, words) is None, (path, shape, clean(base, other, words))
                    judged.add(other)
    return read, built


def test_a_record_of_any_shape_builds_a_page_with_no_raw_markup_and_no_python_word():
    """Every path of the full fixture. A 400-digit integer and the largest float are among the shapes: the
    first raised out of every number the page read, the second out of the trailing-stop step's cents."""
    paths = list(walk(FULL))
    assert ("rules", "plan", "trail_cents") in paths and ("rules", "event_risk", "registry", "events", 0, "symbol") in paths
    assert ("account", "notes", 0) in paths and ("funnel", "labels", "ticket") in paths
    read, built = fuzz(FULL, paths)
    assert read > len(FULL["rules"]) * 4 and built > read * len(SHAPES)


def test_the_stale_tail_and_the_head_of_the_page_take_any_shape_too():
    """What only a night with a stale tail carries (the thin fixture's blocks), and the three fields the
    page's head and introduction read, built whole as ``check()`` builds it."""
    stale = [p for p in walk(THIN) if p[:2] in (("run", "input_tolerance"), ("run", "stale_followup"),
                                                ("run", "seed_stale"), ("run", "coverage"))]
    read, _ = fuzz(THIN, stale)
    assert read >= 8
    head = [("run",), ("run", "session"), ("run", "published_at"), ("app",), ("app", "rules_version"), ("rules",),
            ("account",), ("breadth",)]
    read, built = fuzz(FULL, head, build_whole=lambda path: True)
    assert read == len(head) and built == len(head) * (len(SHAPES) + 1)


def test_a_key_the_record_adds_anywhere_reaches_the_page_escaped_or_not_at_all():
    """A key no code knows, named in markup and added to every object of the record at once: where the page
    lists a record's keys (an archived rule it states nowhere, a funnel stage without a label) the name
    arrives escaped."""
    data = copy.deepcopy(FULL)

    def add(value):
        if isinstance(value, dict):
            for child in list(value.values()):
                add(child)
            value[MARKUP] = 3
        elif isinstance(value, list):
            for child in value:
                add(child)
    add(data)
    body = sp.render(data)[0]
    assert RAW_MARKUP not in body and python_words(text_of(body), data) == []
    assert body.count(escape_html(MARKUP)) >= len(data["rules"])       # each family's unknown key is named
    assert f"plan.{MARKUP}" in sources_text(data)
    assert [MARKUP, "3"] in table(data, "funnel", "Where the reaction candidates stopped")


def test_every_string_of_the_record_at_once_is_escaped_wherever_it_lands():
    """Every string the record carries replaced by markup at the same time, every item of every list: the
    words that steer the page (a verdict, a policy, a kind) are then ones it does not know, and it prints them
    as it prints any other."""
    def marked(value):
        if isinstance(value, str):
            return MARKUP
        if isinstance(value, dict):
            return {key: marked(child) for key, child in value.items()}
        if isinstance(value, list):
            return [marked(child) for child in value]
        return value
    for name, base in NAMED.items():
        data = marked(base)
        body = sp.render(data)[0]
        assert RAW_MARKUP not in body and body.count(escape_html(MARKUP)) > len(SENTENCES), name
        whole = sp.build(json.dumps(data).encode())
        # the theme script and the page's own measuring script, and no other
        assert RAW_MARKUP not in whole and whole.count("<script") == 2 and whole.count(sp.SCROLL_SCRIPT) == 1, name


# ----------------------------------------------------- the page's own markup ----
def pages() -> dict:
    """The whole page over every page fixture and the committed record."""
    built = {name: sp.build(json.dumps(data).encode()) for name, data in NAMED.items()}
    built["committed"] = (DOCS / sp.FILE).read_text()
    return built


def test_every_table_is_a_named_scroller_the_keyboard_reaches_with_column_headers():
    for name, page in pages().items():
        opened = re.findall(r"<table\b[^>]*>", page)
        scrollers = re.findall(r'<div class="sc-table-scroll" role="region" aria-label="([^"]+)" tabindex="0"><table ', page)
        assert opened and len(scrollers) == len(opened) == page.count("</table></div>"), name
        assert len(set(scrollers)) == len(scrollers), name          # a screen reader tells the tables apart
        assert page.count('class="sc-table-scroll"') == len(opened), name
        heads = re.findall(r"<th\b([^>]*)>(.*?)</th>", page, re.S)
        assert heads and all(attrs.startswith(' scope="col"') for attrs, _ in heads), name
        for attrs, words in heads:                                    # a header that carries a capital keeps it
            assert ('class="sc-case"' in attrs) is (words != words.lower()), (name, words)
        assert "<td" in page and not re.search(r"<t[dh]\b[^>]*\bstyle=", page), name


def test_what_the_legend_prints_in_capitals_keeps_its_case():
    """The design system lowercases a chip, an eyebrow and a header; the source marks, the grades and a name
    are capitals the legend explains, so each such element opts out."""
    for name, page in pages().items():
        chips = re.findall(r'<span class="([^"]*\bsc-chip\b[^"]*)"[^>]*>(.*?)</span>', page, re.S)
        assert chips and all("sc-chip--case" in cls for cls, _ in chips), name
        assert {text_of(words) for _, words in chips} <= set(sp.SOURCE_MARKS), name
        for cls, words in re.findall(r'<p class="(sc-eyebrow[^"]*)">(.*?)</p>', page, re.S):
            assert ("sc-eyebrow--case" in cls) is (unescape(words) != unescape(words).lower()), (name, words)
    assert ".sc-case" in (DOCS / "design-system" / "sc.css").read_text()
    assert "sc-chip--case" in (DOCS / "design-system" / "sc.css").read_text()
    assert "sc-eyebrow--case" in (DOCS / "design-system" / "sc.css").read_text()


def test_a_table_cell_wraps_between_words_and_a_code_identifier_after_an_underscore():
    """A narrow column keeps its words whole: no cell may break inside a word (the style says
    ``break-word``, which never shrinks a column under its longest word), and an identifier, one long word
    to a browser, carries a break opportunity after each underscore -- in a table cell and nowhere else."""
    for name, page in pages().items():
        cells = re.findall(r"<td>(.*?)</td>", page, re.S)
        names = [code for cell in cells for code in re.findall(r"<code>(.*?)</code>", cell, re.S)]
        assert any("_" in code for code in names), name
        for code in names:
            assert code.replace("_<wbr>", "").count("_") == 0 and code.count("<wbr>") == code.count("_"), (name, code)
        outside = re.sub(r"<td>.*?</td>", "", page, flags=re.S)
        assert "<wbr>" not in outside and "_" in outside, name
    assert sp._breakable("a_b <code>sell_half_8pct</code> c_d <code>plain</code>") == (
        "a_b <code>sell_<wbr>half_<wbr>8pct</code> c_d <code>plain</code>")
    assert text_of(sp._breakable("<code>sell_half_8pct</code>")) == "sell_half_8pct"       # the reader's text is whole


def test_the_pages_own_style_wraps_cells_unpins_the_first_column_and_spaces_sub_headings():
    """The seven rules a phone needs, after the design system's sheet so they win at equal weight, and each
    selector at least as specific as the rule it answers. A paragraph may break a word wider than its line;
    a table cell never breaks inside a word; the scroll hint sits at the right, above its table; and a clipped
    edge fades into the page's own background, not into a card's."""
    for name, page in pages().items():
        head = page.split("</head>")[0]
        assert head.count("<style>") == 1 and head.index('href="design-system/sc.css"') < head.index("<style>"), name
        style = re.search(r"<style>(.*?)</style>", head, re.S).group(1)
        rules = dict(re.findall(r"([^{}]+)\{([^{}]*)\}", style))
        rules = {" ".join(sel.split()): " ".join(body.split()) for sel, body in rules.items()}
        assert rules == {
            ".sc-page p, .sc-page li": "overflow-wrap: anywhere;",
            ".sc-page td, .sc-page th": "overflow-wrap: break-word;",
            ".sc-page .sc-table thead th": "white-space: normal; line-height: normal;",
            ".sc-page .sc-table-scroll th:first-child, .sc-page .sc-table-scroll td:first-child": "position: static;",
            ".sc-page h3": "margin-top: var(--sc-s3);",
            ".sc-page .ss-scroll-hint": "text-align: right;",
            ".sc-page .sc-table-scroll.is-clipped::after": "background: linear-gradient(to right, transparent, var(--sc-bg));",
        }, name
        assert '<main class="sc-page sc-wrap sc-wrap--prose">' in page, name
    sheet = (DOCS / "design-system" / "sc.css").read_text()
    assert "--sc-s3" in sheet and "sc-table-scroll" in sheet        # what the rules answer is the sheet's own


def test_the_page_is_one_document_with_each_anchor_once_and_one_script_of_its_own():
    """Two scripts: the design system's theme script, and the page's own, which measures its tables to show the
    phone's scroll hint (``SCROLL_SCRIPT``) and reads no record."""
    for name, page in pages().items():
        ids = re.findall(r'\bid="([^"]+)"', page)
        assert len(ids) == len(set(ids)) == len(sp.SECTIONS) + 1, name
        assert set(re.findall(r'href="#([^"]+)"', page)) == set(ids), name
        assert page.count("<script") == 2 and '<script src="design-system/sc-theme.js"></script>' in page, name
        assert page.count(sp.SCROLL_SCRIPT) == 1 and sp.SCROLL_SCRIPT.startswith("<script>(function () {"), name
        assert page.count("<h1") == 1 and page.count("<h2") == len(ids), name
        assert not re.search(r"\bon[a-z]+=|javascript:", page), name
        for tag in ("section", "table", "ul", "ol", "p", "li", "h2", "h3", "div", "nav", "header", "main", "code",
                    "strong", "span", "td", "th", "tr", "thead", "tbody"):
            assert len(re.findall(rf"<{tag}\b", page)) == page.count(f"</{tag}>"), (name, tag)


@pytest.mark.parametrize("path", sorted(FIXTURES.glob("*.json")), ids=lambda p: p.stem)
def test_the_page_builds_over_every_page_fixture(path):
    """Every fixture the pipeline writes, the closed night and the first-build ones among them: a page, with
    no brace of a format left in its text and no word only Python writes."""
    data = json.loads(path.read_text())
    page = sp.build(path.read_bytes())
    text = text_of(page.split("<body>")[1])
    assert "{" not in text and "}" not in text and python_words(text, data) == []
    assert sp.record_digest(page) == hashlib.sha256(path.read_bytes()).hexdigest()


def test_the_readme_says_what_the_page_does():
    from tools import publish_dashboard as gate
    readme = " ".join((ROOT / "README.md").read_text().split())
    section = readme[readme.index("### The strategy page"):]
    section = section[:section.index(" ### ", 5)]
    counted = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")
    assert f"`{sp.FROM_CODE.strip()}`" in section                       # the mark, as the page prints it
    assert "`strategy_page.NOT_COMPARED`" in section and all(k.startswith("event_risk.registry") for k in sp.NOT_COMPARED)
    assert "`strategy_page.PLAN_PRECEDENCE`" in section and "`strategy_page.OMITTED`" in section
    assert "(`go_live.VERSION`)" in section and "is paper whatever its conditions read" in section
    assert f"its {counted[len(watchlist.STAGE_C)]} Stage C rules" in section
    assert f"the sheet's {counted[len(table(FULL, 'whose', 'Whose each part is'))]}-row table" in section
    assert f"its {counted[len(table(FULL, 'market', "The light's rules"))]} rules as archived" in section
    assert "`MAX_STRATEGY_BYTES`" in section and "(a megabyte," in section and gate.MAX_STRATEGY_BYTES == 1024 * 1024
    assert "the check never raises" in section and "it decides nothing and places nothing" in section
    layout = next(ln for ln in (ROOT / "README.md").read_text().splitlines() if ln.strip().startswith("strategy_page.py ("))
    assert "the code's constant marked where the record archives none" in layout


def test_every_table_scroller_has_its_hint_just_above_it_hidden_until_measured():
    """A table too wide for a phone's column says so above it. The hint is written hidden and never read aloud,
    one per scroller and directly before it; the page's own script shows it while the table is wider than its
    scroller (``tools/strategy_page_cases.mjs`` measures that in a browser at 320, 390 and 1280 px)."""
    hint = (f'<p class="sc-hint ss-scroll-hint" data-scroll-hint aria-hidden="true" hidden>'
            f'{escape_html(sp.SCROLL_HINT)}</p><div class="sc-table-scroll" ')
    assert sp.SCROLL_HINT == "scroll → for the rest of this table"
    for name, page in pages().items():
        main = page.split("</main>")[0]                        # the script names the attribute too
        assert main.count('class="sc-table-scroll"') == main.count(hint) == main.count("data-scroll-hint"), name
        assert page.count(sp.SCROLL_SCRIPT) == 1 and page.index(sp.SCROLL_SCRIPT) > page.index("</main>"), name
        assert page.endswith(sp.SCROLL_SCRIPT + "</body>\n</html>\n"), name
        assert ".sc-page .ss-scroll-hint {" in page and "var(--sc-bg)" in page, name


def test_the_scroll_script_measures_and_never_reads_the_record():
    script = sp.SCROLL_SCRIPT
    # it shows the hint exactly while the table is wider than its scroller, and fades while more lies right
    assert "var over = s.scrollWidth > s.clientWidth;" in script
    assert "hint.hidden = !over;" in script and "hasAttribute('data-scroll-hint')" in script
    assert "s.classList.toggle('is-clipped', over && Math.ceil(s.scrollLeft) + s.clientWidth < s.scrollWidth);" \
        in script
    for event in ("addEventListener('load', mark)", "addEventListener('resize', mark)",
                  "document.addEventListener('scroll', mark, true)", "document.fonts.ready.then(mark)"):
        assert event in script, event
    # it fetches nothing, stores nothing and writes no cell
    for forbidden in ("fetch", "XMLHttpRequest", "localStorage", "sessionStorage", "innerHTML", "textContent",
                      "data.json", "import"):
        assert forbidden not in script, forbidden
