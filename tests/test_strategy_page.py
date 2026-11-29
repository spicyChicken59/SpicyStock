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
from datetime import date, datetime, timedelta
from html import unescape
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

INLINE = re.compile(r"</?(?:code|strong|em|q|span|a)\b[^>]*>")
BLOCK_END = re.compile(r"</(?:p|li|h1|h2|h3|tr|td|th)>")
MISSING = object()


def text_of(markup: str) -> str:
    """Markup as a reader sees it: inline tags vanish, every other tag is a space."""
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", INLINE.sub("", markup)))).strip()


def body_of(data: dict) -> str:
    return sp.render(data)[0]


def section_html(data: dict, anchor: str) -> str:
    found = re.findall(rf'<section class="sc-section" id="{re.escape(anchor)}">(.*?)</section>', body_of(data), re.S)
    assert len(found) == 1, anchor
    return found[0]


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
    dek = text_of(re.search(r'<p class="sc-dek">(.*?)</p>', sp.build(RAW), re.S).group(1))
    assert dek.endswith("This page states rules: it decides nothing and places nothing, and the owner places every "
                        "order. The broker notes it prints are labelled as SpicyStock's advice on entering an order.")
    # the page does print advice (the broker notes), so it never says it recommends or advises nothing
    whole = text_of(sp.build(RAW)).lower()
    assert "recommends nothing" not in whole and "advises nothing" not in whole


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
    assert "el('a', { href: 'strategy.html', 'data-strategy-page': ''" in app


def test_the_gate_serves_the_page_bound_to_the_committed_record_and_refuses_a_link_or_an_oversized_page(tmp_path):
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
ANCHOR = '#: what the page prints for a value the record does not carry\nUNRECORDED = "not recorded"\n'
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
    ('breadth', 'quarter_move_pct', 25.37, (
        ('market', 'down off an extreme: the close 25.37% or more over the lowest'),
        ('market', 'never the verdict: fewer stocks down 25.37% off their 65-session high than'),
        ('market', 'Tonight: 0 stocks down 25.37% off their 65-session high against'),
    )),
    ('breadth', 'quarter_sessions', 68, (
        ('market', 'under the highest, of the last 68 sessions.'),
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
        ('market', 'or highest close of the last 37 sessions, and the share closing'),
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
        ('events', 'bar is read again from the iex_qzx feed. A price more than'),
    )),
    ('cross_check', 'max_names', 23, (
        ('events', 'For up to 23 tickets (version 1), the signal-day'),
    )),
    ('cross_check', 'price_pct', 0.57, (
        ('events', "iex feed. A price more than 0.57% off the record's bar, or"),
    )),
    ('cross_check', 'version', 4, (
        ('events', 'For up to 20 tickets (version 4), the signal-day bar is read'),
    )),
    ('cross_check', 'volume_basis', 'ratio_to_prior_session_qzx', (
        ('events', 'more than 10% apart (compared as ratio_to_prior_session_qzx), blocks the ticket in the'),
    )),
    ('cross_check', 'volume_pct', 10.37, (
        ('events', 'or a volume reading more than 10.37% apart (compared as ratio_to_prior_session), blocks'),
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
        ('discovery', '50 sessions before and at least 300,003 shares; and its variant on'),
    )),
    ('ep', 'volume_mult_exclusive', 6, (
        ('discovery', 'the previous close, on more than 6× the average volume of the'),
    )),
    ('ep_9m', 'min_price', 3.37, (
        ('discovery', 'at a price of at least $3.37.'),
    )),
    ('ep_9m', 'min_volume', 9000003, (
        ('discovery', 'and its variant on at least 9,000,003 shares at a price of'),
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
        ('fills', 'went later. Only the reasons trigger_timing, stop_sequence, qzx are read again, at most'),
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
        ('setting-up', 'by the tightest compression; the next 13 names the cut left are'),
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
        ('setting-up', 'The list keeps the top 8, ranked by tight days in'),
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
        ('setting-up', "last 5 sessions' volume against the 53 before them -- is measured"),
    )),
    ('watchlist', 'vol_dry_recent_sessions', 8, (
        ('setting-up', "Dry volume -- the last 8 sessions' volume against the 50"),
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
