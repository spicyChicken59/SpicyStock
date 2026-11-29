"""The agent feed over committed fixtures: golden archives a reviewer and an outside agent can read.

``full/`` is ``docs/agent/`` after two evenings, each with its own ``orders.json`` beside it: the page's
``full`` night (10 September 2026), then its ``next`` sequel (11 September) installed over it, so the
archive holds two sessions, ``latest.json`` is the second's manifest and its universe changes are compared
against the first's membership. ``red/`` is the page's ``red`` night alone, with no ``orders.json``: a first
night (``no_previous_feed``) whose every reaction row stops at the market gate. ``notrade/`` is the page's
``notrade`` night with its ``orders.json``: four A+ names the chart reader lowered to C, so a row's final grade is
not its mechanical one, and the night's one ticket is a setting-up row. The membership each night
selected from is the fixture market's own (``tools/make_fixture.py``), held to the record's
``run.universe.identity``. The bars are the fixtures' own archived series: no frames are read.

``--check`` holds every file to the code and the fixtures (and names a stray file), and runs in CI beside
the other fixture checks; regenerate this after the page fixtures and the handoff's."""
import argparse
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src import agent_feed, orders  # noqa: E402
from tools import make_fixture  # noqa: E402

TARGET = Path(__file__).parent
PAGE = ROOT / "tests" / "fixtures" / "page"
#: each golden archive: the page fixtures installed in turn, and whether each night has an orders.json beside it
ARCHIVES = {"full": (("full", True), ("next", True)), "red": (("red", False),), "notrade": (("notrade", True),)}


def membership(variant: str) -> list:
    """The symbols the fixture market served for ``variant``: what the run selected from."""
    frames = (make_fixture.sequel_frames(variant == "revised") if variant in make_fixture.SEQUELS
              else {**make_fixture.burst_frames(), **make_fixture.base_frames()})
    return sorted(frames)


def archive(nights) -> dict:
    """``{path under docs/agent: bytes}`` after installing each night's record and writing its feed."""
    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "docs"
        docs.mkdir()
        for variant, with_orders in nights:
            shutil.copyfile(PAGE / f"{variant}.json", docs / agent_feed.DATA_FILE)
            if with_orders:
                orders.write_publication(docs)
            else:
                orders.discard_unbound(docs)
            result = agent_feed.write_publication(docs, membership=membership(variant))
            if result["status"] != agent_feed.DERIVED:
                raise SystemExit(f"{variant}: the feed was not derived ({result['failure']})")
            agent_feed.validate(docs)
        agent = docs / agent_feed.DIR
        return {p.relative_to(agent).as_posix(): p.read_bytes() for p in sorted(agent.rglob("*")) if p.is_file()}


def outputs() -> dict:
    return {f"{name}/{path}": raw for name, nights in ARCHIVES.items() for path, raw in archive(nights).items()}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="compare the committed files; write nothing")
    args = parser.parse_args(argv)
    files = outputs()
    committed = {p.relative_to(TARGET).as_posix() for name in ARCHIVES for p in (TARGET / name).rglob("*")
                 if p.is_file()}
    if args.check:
        stale = sorted(name for name, raw in files.items()
                       if not (TARGET / name).is_file() or (TARGET / name).read_bytes() != raw)
        stray = sorted(committed - set(files))
        if stale or stray:
            print("stale: " + ", ".join(stale) + ("; stray: " + ", ".join(stray) if stray else ""))
            return 1
        print(f"{len(files)} agent feed files current")
        return 0
    for name in ARCHIVES:
        shutil.rmtree(TARGET / name, ignore_errors=True)
    for name, raw in files.items():
        (TARGET / name).parent.mkdir(parents=True, exist_ok=True)
        (TARGET / name).write_bytes(raw)
    print(f"wrote {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
