"""Committed-main publication verifies the compact reader's actual bytes."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit

import pytest

from src import reader
from tools import publish_dashboard as publisher
from tests.test_pipeline import claude, evening, market  # real offline producer controls


def write_reader_records(docs: Path) -> str:
    """A small complete transport control, unrelated to any live recommendation."""
    data = {'schema_version': 2, 'run': {'session': '2026-10-08'},
            'bursts': [{'ticker': 'PUBLIC', 'plan': {'limit': 12.3}}],
            'observations': {'as_of': '2026-10-08', 'days': 3, 'history_max': 30,
                             'symbols': {'PUBLIC': {'close': 12.1}}, 'signals': {}}}
    canonical = json.dumps(data, indent=1).encode() + b'\n'
    projected, observations = reader.derive(canonical)
    descriptor = json.loads(projected)['retained_observations']
    (docs / 'data.json').write_bytes(canonical)
    (docs / 'reader.json').write_bytes(projected)
    (docs / 'reader-observations').mkdir(exist_ok=True)
    (docs / descriptor['path']).write_bytes(observations)
    for name in ('picks.json', 'historical-validation.json', 'historical-findings.json'):
        (docs / name).write_bytes(b'{}')
    return descriptor['path']


@pytest.fixture
def publication(tmp_path):
    docs = tmp_path / 'docs'
    docs.mkdir()
    (docs / 'index.html').write_text('<script src="app.js"></script>')
    (docs / 'app.js').write_text('// static asset')
    return tmp_path, write_reader_records(docs)


def test_verified_reader_and_only_current_sidecar_are_required(publication):
    root, sidecar = publication
    (root / 'docs/reader-observations' / ('0' * 64 + '.json')).write_text('older retained object')
    files = publisher.public_files(root)
    assert 'reader.json' in files and sidecar in files
    assert [name for name in files if name.startswith('reader-observations/')] == [sidecar]
    assert 'data.json' in files and 'app.js' in files


@pytest.mark.parametrize('missing', ['reader.json', 'sidecar'])
def test_missing_companion_cannot_pass_publication(publication, missing):
    root, sidecar = publication
    (root / 'docs' / (sidecar if missing == 'sidecar' else missing)).unlink()
    with pytest.raises(RuntimeError):
        publisher.public_files(root)


@pytest.mark.parametrize('changed', ['canonical', 'candidate', 'sidecar', 'declared_bytes'])
def test_reader_source_candidate_and_deferred_bytes_must_match(publication, changed):
    root, sidecar = publication
    docs = root / 'docs'
    if changed == 'canonical':
        with (docs / 'data.json').open('ab') as handle:
            handle.write(b' ')
    elif changed == 'sidecar':
        with (docs / sidecar).open('ab') as handle:
            handle.write(b' ')
    else:
        envelope = json.loads((docs / 'reader.json').read_bytes())
        if changed == 'candidate':
            envelope['data']['bursts'][0]['plan']['limit'] = 99.0
        else:
            envelope['retained_observations']['bytes'] -= 1
        (docs / 'reader.json').write_text(json.dumps(envelope, separators=(',', ':')))
    with pytest.raises(RuntimeError, match='Reader companions'):
        publisher.public_files(root)


@pytest.mark.parametrize('path', ['../private.json', '/etc/passwd', 'https://example.invalid/private.json',
                                 '//example.invalid/remote.json', 'reader-observations/OTHER.json',
                                 'reader-observations/' + '0' * 64 + '.json?private=1'])
def test_reference_is_rejected_before_any_untrusted_file_read(publication, monkeypatch, path):
    root, sidecar = publication
    document = root / 'docs/reader.json'
    envelope = json.loads(document.read_bytes())
    envelope['retained_observations']['path'] = path
    document.write_text(json.dumps(envelope))
    actual = publisher.reader_asset
    read_names = []

    def recording(docs, name, maximum):
        read_names.append(name)
        return actual(docs, name, maximum)

    monkeypatch.setattr(publisher, 'reader_asset', recording)
    with pytest.raises(RuntimeError, match='Reader companions'):
        publisher.public_files(root)
    assert read_names == ['data.json', 'reader.json']


@pytest.mark.parametrize('target', ['data.json', 'reader.json', 'sidecar', 'archive', 'docs'])
def test_reader_file_and_directory_symlinks_are_refused(publication, target):
    root, sidecar = publication
    relative = {'sidecar': 'docs/' + sidecar, 'archive': 'docs/reader-observations',
                'docs': 'docs'}.get(target, 'docs/' + target)
    path = root / relative
    retained = root / 'outside'
    path.rename(retained)
    path.symlink_to(retained, target_is_directory=retained.is_dir())
    with pytest.raises(RuntimeError):
        publisher.public_files(root)


def test_reader_file_reads_have_explicit_bounds(publication):
    root, _ = publication
    with pytest.raises(ValueError, match='bytes exceed bound'):
        publisher.reader_asset(root / 'docs', 'reader.json', 1)


@pytest.fixture
def issuer_publication(publication):
    from src import issuer_evidence
    root, _ = publication
    # Valid but intentionally older publication: evening Pages must continue
    # after canonical bytes change, while browser binding remains fail-closed.
    raw = (Path(__file__).parent / 'fixtures/morning/full-publication.json').read_bytes()
    output = issuer_evidence.collect(raw, fetch=lambda url: pytest.fail('provider not expected'),
        now=datetime(2026, 10, 10, 8, tzinfo=timezone.utc), run_id='42', dry_run=False)
    ref = output['receipt']['bundle']['path']
    (root / 'docs/issuer-evidence').mkdir()
    (root / 'docs/issuer-evidence.json').write_bytes(output['receipt_bytes'])
    (root / 'docs' / ref).write_bytes(output['bundle_bytes'])
    return root, ref


def test_optional_issuer_self_integrity_allows_previous_publication(issuer_publication):
    root, ref = issuer_publication
    (root / 'docs/issuer-evidence/retention.json').write_text('private publisher ownership metadata')
    (root / 'docs/issuer-evidence' / ('0' * 64 + '.json')).write_text('unreferenced retained object')
    files = publisher.public_files(root)
    assert 'issuer-evidence.json' in files and ref in files
    assert [p for p in files if p.startswith('issuer-evidence/')] == [ref]


@pytest.mark.parametrize('fault', ['missing', 'bytes', 'symlink'])
def test_committed_issuer_companion_must_be_present_and_exact(issuer_publication, fault):
    root, ref = issuer_publication
    path = root / 'docs' / ref
    if fault == 'missing':
        path.unlink()
    elif fault == 'bytes':
        path.write_bytes(path.read_bytes() + b' ')
    else:
        retained = root / 'elsewhere'; path.rename(retained); path.symlink_to(retained)
    with pytest.raises(RuntimeError, match='Issuer evidence companion'):
        publisher.public_files(root)


def test_issuer_path_validation_precedes_arbitrary_file_read(issuer_publication, monkeypatch):
    root, _ = issuer_publication
    path = root / 'docs/issuer-evidence.json'
    receipt = json.loads(path.read_bytes()); receipt['bundle']['path'] = '../private.json'
    path.write_text(json.dumps(receipt))
    actual = publisher.reader_asset; names = []
    def recorded(docs, name, maximum):
        names.append(name)
        return actual(docs, name, maximum)
    monkeypatch.setattr(publisher, 'reader_asset', recorded)
    with pytest.raises(RuntimeError, match='Issuer evidence companion'):
        publisher.issuer_files(root)
    assert names == ['issuer-evidence.json']


def test_invalid_bundle_makes_no_github_or_public_request(publication, monkeypatch):
    root, sidecar = publication
    (root / 'docs' / sidecar).write_bytes(b'{}')

    def forbidden(*args, **kwargs):
        raise AssertionError('Network must not start before local bundle validation')

    monkeypatch.setattr(publisher, 'github_api', forbidden)
    monkeypatch.setattr(publisher, 'public_bytes', forbidden)
    with pytest.raises(RuntimeError, match='Reader companions'):
        publisher.publish('owner/repository', root)


def test_page_byte_verification_fetches_reader_and_exact_sidecar(publication, monkeypatch):
    root, sidecar = publication
    requests = []

    def api(repository, endpoint, method='GET'):
        if endpoint == 'pages':
            return {'build_type': 'legacy', 'source': {'branch': 'main', 'path': '/docs'},
                    'html_url': 'https://example.invalid/SpicyStock/'}
        assert (endpoint, method) == ('pages/builds', 'POST')
        return {'status': 'queued'}

    def fetch(url, timeout):
        name = urlsplit(url).path.removeprefix('/SpicyStock/')
        requests.append(name)
        return (root / 'docs' / name).read_bytes()

    monkeypatch.setattr(publisher, 'github_api', api)
    monkeypatch.setattr(publisher, 'public_bytes', fetch)
    publisher.publish('owner/repository', root)
    assert requests.count('reader.json') == requests.count(sidecar) == 1


def test_direct_script_import_keeps_standard_library_only(tmp_path):
    tool = Path(__file__).resolve().parent.parent / 'tools/publish_dashboard.py'
    code = 'import runpy; runpy.run_path(' + repr(str(tool)) + ', run_name="import_only")'
    result = subprocess.run([sys.executable, '-I', '-S', '-c', code], cwd=tmp_path,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


@pytest.fixture
def stop_research_publication(publication, market, claude, fake_resend, tmp_path, monkeypatch):
    """A real prior evening receipt beside an independently revised reader."""
    from src import stop_research
    for name, value in {'ACCOUNT_EQUITY': '2000', 'RISK_PCT': '.5',
                        'MAX_POSITION_PCT': '25', 'MAX_OPEN_POSITIONS': '4',
                        'GITHUB_RUN_ID_FOR_RECORD': 'offline-producer-control'}.items():
        monkeypatch.setenv(name, value)
    root, _ = publication
    rep, _, source = evening(tmp_path / 'prior-source', market)
    assert rep.exit_code() == 0
    raw = (source / 'stop-research.json').read_bytes()
    ref = stop_research.parse_receipt(raw)['bundle']['path']
    (root / 'docs/stop-research').mkdir()
    (root / 'docs/stop-research.json').write_bytes(raw)
    (root / 'docs' / ref).write_bytes((source / ref).read_bytes())
    return root, ref


def test_optional_stop_research_verifies_only_current_reference_and_preserves_cohorts(stop_research_publication):
    root, ref = stop_research_publication
    docs = root / 'docs'
    old = docs / 'stop-research' / ('0' * 64 + '.json')
    old.write_bytes(b'older-unreferenced-cohort-transport-control')
    index = docs / 'stop-research/index.json'
    index.write_bytes(b'append-only-cohort-index-transport-control')
    before = {path: path.read_bytes() for path in docs.rglob('*') if path.is_file()}
    files = publisher.public_files(root)
    assert 'stop-research.json' in files and ref in files
    assert [name for name in files if name.startswith('stop-research/')] == [ref]
    assert {path: path.read_bytes() for path in docs.rglob('*') if path.is_file()} == before


@pytest.mark.parametrize('fault', ['missing', 'changed', 'bundle_symlink', 'receipt_symlink', 'directory_symlink', 'oversize'])
def test_optional_stop_research_assets_fail_closed(stop_research_publication, fault):
    root, ref = stop_research_publication
    receipt = root / 'docs/stop-research.json'
    bundle = root / 'docs' / ref
    if fault == 'missing':
        bundle.unlink()
    elif fault == 'changed':
        raw = bundle.read_bytes()
        # Same-length valid JSON mutation isolates digest checking from the
        # independent byte-count cap (appending whitespace only tests size).
        altered = raw.replace(b'"schema_version":1', b'"schema_version":2', 1)
        assert len(altered) == len(raw) and altered != raw
        bundle.write_bytes(altered)
    elif fault == 'oversize':
        receipt.write_bytes(b' ' * (16 * 1024 + 1))
    else:
        path = {'bundle_symlink': bundle, 'receipt_symlink': receipt,
                'directory_symlink': bundle.parent}[fault]
        elsewhere = root / 'elsewhere'
        path.rename(elsewhere); path.symlink_to(elsewhere, target_is_directory=elsewhere.is_dir())
    with pytest.raises(RuntimeError, match='Stop research companion'):
        publisher.public_files(root)


def test_stop_research_path_is_validated_before_reading_any_companion(stop_research_publication, monkeypatch):
    root, _ = stop_research_publication
    path = root / 'docs/stop-research.json'
    receipt = json.loads(path.read_bytes()); receipt['bundle']['path'] = '../private.json'
    path.write_text(json.dumps(receipt))
    read = []; actual = publisher.reader_asset

    def recorded(docs, name, maximum):
        read.append(name)
        return actual(docs, name, maximum)

    monkeypatch.setattr(publisher, 'reader_asset', recorded)
    with pytest.raises(RuntimeError, match='Stop research companion'):
        publisher.stop_research_files(root)
    assert read == ['stop-research.json']


def test_stop_research_public_inventory_needs_only_standard_library(stop_research_publication):
    root, ref = stop_research_publication
    source = Path(__file__).resolve().parent.parent
    code = ('import sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); '
            'from tools.publish_dashboard import public_files; print(public_files(Path(sys.argv[2])))')
    result = subprocess.run([sys.executable, '-I', '-S', '-c', code, str(source), str(root)],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert 'stop-research.json' in result.stdout and ref in result.stdout


def test_public_byte_verification_fetches_optional_stop_receipt_and_exact_cohort(stop_research_publication, monkeypatch):
    root, ref = stop_research_publication
    requested = []

    def api(repository, endpoint, method='GET'):
        if endpoint == 'pages':
            return {'build_type': 'legacy', 'source': {'branch': 'main', 'path': '/docs'},
                    'html_url': 'https://example.invalid/SpicyStock/'}
        assert (endpoint, method) == ('pages/builds', 'POST')
        return {'status': 'queued'}

    def fetch(url, timeout):
        name = urlsplit(url).path.removeprefix('/SpicyStock/')
        requested.append(name)
        return (root / 'docs' / name).read_bytes()

    monkeypatch.setattr(publisher, 'github_api', api)
    monkeypatch.setattr(publisher, 'public_bytes', fetch)
    publisher.publish('owner/repository', root)
    assert requested.count('stop-research.json') == requested.count(ref) == 1


# -- the validation study's frozen case files ----------------------------------

FROZEN_RECORD = 'c' * 40


def write_frozen_study(docs: Path, commit_copies: bool = True) -> tuple[str, ...]:
    """A two-case study over one record and its frozen copies, written as the
    freeze tool writes them (byte for byte, under the study's own digests)."""
    import hashlib
    context = b'{"run": {"session": "2026-09-24"}, "app": {"rules_version": "0123456789ab"}}'
    evidence = {'CRL': b'{"source": "' + FROZEN_RECORD.encode() + b'", "row": {"ticker": "CRL"}}',
                'IQV': b'{"source": "' + FROZEN_RECORD.encode() + b'", "row": {"ticker": "IQV"}}'}
    cases = [{'ticker': t, 'session': '2026-09-24',
              'entry': {'ticker': t, 'kind': 'burst', 'source': FROZEN_RECORD, 'path': f'{FROZEN_RECORD}/burst-{t}.json',
                        'sha256': hashlib.sha256(raw).hexdigest()},
              'source': {'record_id': FROZEN_RECORD, 'commit': None, 'rules_version': '0123456789ab',
                         'context_sha256': hashlib.sha256(context).hexdigest()}} for t, raw in evidence.items()]
    (docs / 'historical-validation.json').write_bytes(json.dumps({'version': 'historical-validation-v1', 'cases': cases}).encode())
    files = {f'{FROZEN_RECORD}/record.json': context, **{f'{FROZEN_RECORD}/burst-{t}.json': raw for t, raw in evidence.items()}}
    if commit_copies:
        for rel, raw in files.items():
            target = docs / 'historical-validation' / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
    return tuple(f'historical-validation/{rel}' for rel in sorted(files))


@pytest.fixture
def study_publication(publication):
    root, sidecar = publication
    return root, sidecar, write_frozen_study(root / 'docs')


def test_public_byte_inventory_includes_every_frozen_case_file_the_study_names(study_publication):
    root, sidecar, frozen = study_publication
    files = publisher.public_files(root)
    assert files == ('index.html', *publisher.RECORD_FILES, 'app.js', sidecar, *frozen)
    assert publisher.study_case_files(root) == frozen


@pytest.mark.parametrize('study', [b'{}', b'{"version": "historical-validation-v1", "cases": []}',
                                   b'{"version": "historical-validation-v1", "cases": null}'])
def test_a_study_without_cases_names_no_frozen_files(publication, study):
    root, sidecar = publication  # write_reader_records leaves the study as {}
    (root / 'docs' / 'historical-validation.json').write_bytes(study)
    assert publisher.study_case_files(root) == ()
    assert publisher.public_files(root) == ('index.html', *publisher.RECORD_FILES, 'app.js', sidecar)


@pytest.mark.parametrize('fault,message', [
    ('missing', 'burst-CRL.json: the frozen case file the study names is missing or unreadable'),
    ('drifted', "burst-IQV.json: the frozen case file is not the study's bytes"),
    ('symlink', 'record.json: the frozen case file the study names is missing or unreadable'),
    ('unservable', 'names a case the publication cannot serve'),
    ('unreadable study', 'validation study file is missing or unreadable'),
])
def test_a_frozen_case_file_the_page_could_not_read_fails_publication_by_name(study_publication, fault, message):
    root, _, frozen = study_publication
    docs = root / 'docs'
    if fault == 'missing':
        (docs / f'historical-validation/{FROZEN_RECORD}/burst-CRL.json').unlink()
    elif fault == 'drifted':
        path = docs / f'historical-validation/{FROZEN_RECORD}/burst-IQV.json'
        path.write_bytes(path.read_bytes() + b' ')
    elif fault == 'symlink':
        path = docs / f'historical-validation/{FROZEN_RECORD}/record.json'
        moved = root / 'elsewhere.json'
        moved.write_bytes(path.read_bytes())
        path.unlink()
        path.symlink_to(moved)
    elif fault == 'unservable':
        study = json.loads((docs / 'historical-validation.json').read_bytes())
        study['cases'][0]['entry']['path'] = 'd' * 40 + '/burst-CRL.json'
        (docs / 'historical-validation.json').write_bytes(json.dumps(study).encode())
    else:
        (docs / 'historical-validation.json').write_bytes(b'{"version": ')
    with pytest.raises(RuntimeError, match=message):
        publisher.public_files(root)


def test_frozen_case_inventory_needs_only_standard_library(study_publication):
    root, _, frozen = study_publication
    source = Path(__file__).resolve().parent.parent
    code = ('import sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); '
            'from tools.publish_dashboard import public_files; print(public_files(Path(sys.argv[2])))')
    result = subprocess.run([sys.executable, '-I', '-S', '-c', code, str(source), str(root)],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert all(name in result.stdout for name in frozen)


def test_the_publication_gate_fetches_the_committed_frozen_cases():
    """Every case file the committed study names is a public file the gate
    verifies on the served site -- the Record view reads nothing else for a
    case once the rolling archive has dropped the record."""
    from tools import freeze_validation_cases as fz
    root = Path(__file__).resolve().parent.parent
    files = publisher.public_files(root, [])     # a feed problem on main is collected: this holds the frozen cases
    expected = tuple(f'historical-validation/{rel}' for rel in sorted(fz.case_files(json.loads((root / 'docs' / fz.STUDY).read_bytes()))))
    assert len(expected) == 5
    assert publisher.study_case_files(root) == expected
    assert all(name in files for name in expected)


def run_publish(root, monkeypatch, stale=()):
    """publish() over ``root`` with GitHub's API and the served bytes stubbed: what it asked for and printed.
    A name in ``stale`` is served as other bytes than the committed ones."""
    calls, requests = [], []

    def api(repository, endpoint, method='GET'):
        calls.append((endpoint, method))
        if endpoint == 'pages':
            return {'build_type': 'legacy', 'source': {'branch': 'main', 'path': '/docs'},
                    'html_url': 'https://example.invalid/SpicyStock/'}
        return {'status': 'queued'}

    def fetch(url, timeout):
        name = urlsplit(url).path.removeprefix('/SpicyStock/')
        requests.append(name)
        return b'an earlier deployment' if name in stale else (root / 'docs' / name).read_bytes()

    monkeypatch.setattr(publisher, 'github_api', api)
    monkeypatch.setattr(publisher, 'public_bytes', fetch)
    return calls, requests


class Clock:
    """The publisher's clock, pinned: every fetch takes one second and every wait between passes one, so a
    deadline falls where the test puts it and nothing here depends on the hour or the machine."""
    def __init__(self):
        self.now = 1000.0

    def monotonic(self):
        return self.now

    def monotonic_ns(self):
        return int(self.now * 1e9)

    def sleep(self, seconds):
        self.now += 1


def pinned_publish(root, monkeypatch, wait, stale=()):
    """run_publish() under a pinned clock with ``wait`` seconds before the deadline."""
    calls, requests = run_publish(root, monkeypatch, stale)
    clock, fetch = Clock(), publisher.public_bytes

    def timed(url, timeout):
        clock.now += 1
        return fetch(url, timeout)

    monkeypatch.setattr(publisher, 'public_bytes', timed)
    monkeypatch.setattr(publisher, 'time', clock)
    monkeypatch.setattr(publisher, 'WAIT_SECONDS', wait)
    return calls, requests


def feed_site(tmp_path):
    """A site over a page fixture with the agent feed an evening wrote, which holds: no file of the live docs/."""
    from src import agent_feed
    from tests.test_agent_feed import members, page_site
    root = page_site(tmp_path)
    assert agent_feed.write_publication(root / 'docs', membership=members())['status'] == agent_feed.DERIVED
    assert agent_feed.check(root / 'docs') == []
    return root


def test_a_feed_problem_never_stops_the_rest_of_the_site_being_built_and_verified(publication, monkeypatch, capsys):
    """regress-0: agent_files() raised inside public_files(), so one feed-archive problem stopped the publisher
    before it requested the Pages build or verified any file, data.json included."""
    root, sidecar = publication
    (root / 'docs' / 'agent').mkdir()
    (root / 'docs' / 'agent' / 'notes.txt').write_text("not the feed's")
    with pytest.raises(RuntimeError, match='agent feed'):
        publisher.public_files(root)                     # alone, the check still raises as every other check does
    calls, requests = run_publish(root, monkeypatch)
    with pytest.raises(RuntimeError) as failure:
        publisher.publish('owner/repository', root)
    printed = capsys.readouterr().out
    assert ('pages/builds', 'POST') in calls and {'data.json', 'reader.json', sidecar} <= set(requests)
    assert not any(name.startswith('agent/') for name in requests)
    feed = "The agent feed does not match the committed publication: agent/notes.txt is not the feed's"
    assert printed.splitlines()[0].startswith(feed)
    assert printed.splitlines()[0].endswith('The rest of the site is still built and verified, and this run '
                                            'fails at the end.')
    assert 'Verified: every one of the' in printed
    assert str(failure.value).startswith(feed)
    assert str(failure.value).endswith("Every other public file was verified; the agent feed's were not.")


def test_a_site_whose_feed_holds_prints_no_feed_problem(publication, monkeypatch, capsys):
    root, _ = publication
    run_publish(root, monkeypatch)
    publisher.publish('owner/repository', root)
    printed = capsys.readouterr().out
    assert 'agent feed' not in printed and 'Verified: every one of the' in printed


def test_a_feed_that_holds_is_asked_of_pages_and_verified_with_the_rest(tmp_path, monkeypatch, capsys):
    """confirm-1 (third review): no test held that publish() verifies the feed's served files when the feed
    holds: dropping them from the publisher's own path left every test green."""
    root = feed_site(tmp_path)
    session = json.loads((root / 'docs' / 'agent' / 'latest.json').read_bytes())['session']
    feed = {'agent/latest.json', 'agent/index.json',
            *(f'agent/sessions/{session}/{name}' for name in ('manifest.json', 'feed.json', 'bars.json',
                                                              'universe.json'))}
    calls, requests = run_publish(root, monkeypatch)
    publisher.publish('owner/repository', root)
    printed = capsys.readouterr().out
    assert ('pages/builds', 'POST') in calls
    assert {name for name in requests if name.startswith('agent/')} == feed
    assert {'data.json', 'reader.json', 'index.html', 'app.js'} <= set(requests)
    assert len(set(requests)) == len(requests)             # one pass, every file once
    assert f'Verified: every one of the {len(requests)} public files matches committed main.' in printed
    assert 'agent feed' not in printed


def test_a_problem_in_another_archived_session_leaves_tonights_files_asked_of_pages(tmp_path, monkeypatch, capsys):
    """feed-confirm-2 (fourth review): while any archived session did not hold, the publisher named no feed file,
    so nothing checked that Pages serves tonight's latest.json and session files, for as long as that session
    stayed. With the only problem in another session it asks for all of them and still fails naming the feed; a
    problem of tonight's own names none."""
    from src import agent_feed
    from tests.test_agent_feed import members, page_site, raw_of
    root = page_site(tmp_path)
    docs = root / 'docs'
    committed = (docs / 'data.json').read_bytes()
    earlier = json.loads(committed)
    earlier['run']['session'] = earlier['run']['expected_session'] = '2026-09-09'
    (docs / 'data.json').write_bytes(raw_of(earlier))                 # an earlier night's archived session
    assert agent_feed.write_publication(docs, membership=members())['status'] == agent_feed.DERIVED
    (docs / 'data.json').write_bytes(committed)
    assert agent_feed.write_publication(docs, membership=members())['status'] == agent_feed.DERIVED
    assert agent_feed.check(docs) == []
    older = docs / 'agent' / 'sessions' / '2026-09-09'
    (older / 'bars.json').write_bytes((older / 'bars.json').read_bytes()[:-1] + b' ')
    tonight = {'agent/latest.json', 'agent/index.json',
               *(f'agent/sessions/2026-09-10/{name}' for name in ('manifest.json', 'feed.json', 'bars.json',
                                                                  'universe.json'))}
    calls, requests = run_publish(root, monkeypatch)
    with pytest.raises(RuntimeError, match='agent/sessions/2026-09-09 is not the session its index entry names'):
        publisher.publish('owner/repository', root)
    printed = capsys.readouterr().out
    assert ('pages/builds', 'POST') in calls
    assert {name for name in requests if name.startswith('agent/')} == tonight
    assert f'Verified: every one of the {len(requests)} public files matches committed main.' in printed
    # a problem of tonight's own session: no feed file is named for the comparison
    night = docs / 'agent' / 'sessions' / '2026-09-10'
    (night / 'notes.txt').write_text('x')
    calls, requests = run_publish(root, monkeypatch)
    with pytest.raises(RuntimeError, match='agent feed'):
        publisher.publish('owner/repository', root)
    assert not [name for name in requests if name.startswith('agent/')]


def test_a_feed_file_pages_serves_stale_is_waited_for_and_named_at_the_deadline(tmp_path, monkeypatch, capsys):
    """confirm-1 (third review): the feed's files are held to the served bytes like any other, so one Pages still
    serves from an earlier deployment keeps the run waiting and fails it by name."""
    root = feed_site(tmp_path)
    pinned_publish(root, monkeypatch, wait=40, stale=('agent/latest.json',))
    with pytest.raises(RuntimeError) as failure:
        publisher.publish('owner/repository', root)
    assert 'Waiting for Pages: agent/latest.json' in capsys.readouterr().out
    assert str(failure.value) == ('Pages did not serve the committed files before the deadline: agent/latest.json. '
                                  'The committed record remains in main.')


def test_the_deadline_failure_names_the_stale_file_and_the_feed_problem(publication, monkeypatch, capsys):
    """confirm-2 (third review): the deadline failure's feed clause was held by no test; without it a feed
    problem was lost from the run's final error whenever Pages was also late."""
    root, _ = publication
    (root / 'docs' / 'agent').mkdir()
    (root / 'docs' / 'agent' / 'notes.txt').write_text("not the feed's")
    calls, requests = pinned_publish(root, monkeypatch, wait=40, stale=('data.json',))
    with pytest.raises(RuntimeError) as failure:
        publisher.publish('owner/repository', root)
    said = str(failure.value)
    assert said.startswith('Pages did not serve the committed files before the deadline: data.json. '
                           'The committed record remains in main. ')
    assert said.endswith("The agent feed does not match the committed publication: agent/notes.txt is not the "
                         "feed's: the archive holds latest.json, index.json and the files its indexed sessions' "
                         "manifests name.")
    assert ('pages/builds', 'POST') in calls and not any(name.startswith('agent/') for name in requests)


def test_the_deadline_names_only_what_was_found_stale_and_apart_from_it_what_was_never_reached(publication,
                                                                                                monkeypatch, capsys):
    """confirm-5 (third review): a deadline falling inside a pass reported every file that pass had not reached
    as not served, so the final error named files Pages had served correctly."""
    root, sidecar = publication
    files = publisher.public_files(root)
    assert files.index('reader.json') == 2 and len(files) == 8
    # the first pass completes (8 fetches), one wait, and the deadline falls three files into the second pass
    pinned_publish(root, monkeypatch, wait=12, stale=('reader.json',))
    with pytest.raises(RuntimeError) as failure:
        publisher.publish('owner/repository', root)
    assert capsys.readouterr().out.count('Waiting for Pages: reader.json') == 1
    assert str(failure.value) == ('Pages did not serve the committed files before the deadline: reader.json. '
                                  'The committed record remains in main.')
    # the deadline inside the first pass: what it found stale, and apart from it what it never reached
    pinned_publish(root, monkeypatch, wait=3, stale=('reader.json',))
    with pytest.raises(RuntimeError) as failure:
        publisher.publish('owner/repository', root)
    assert str(failure.value) == (
        'Pages did not serve the committed files before the deadline: reader.json. The deadline came before these '
        'were reached, so they were not checked: ' + ', '.join(files[3:]) + '. The committed record remains in main.')
    # a file found stale by one pass and as committed by a later, unfinished one is not named
    assert publisher.deadline_message(('a', 'b', 'c'), {'a': True, 'b': False}) == (
        'Pages did not serve the committed files before the deadline: b. The deadline came before these were '
        'reached, so they were not checked: c.')
    assert publisher.deadline_message(('a', 'b'), {'a': True, 'b': True}) == (
        'No pass before the deadline found every public file as committed, though each matched at its latest check.')


def test_a_file_served_as_committed_by_a_later_unfinished_pass_is_not_named(publication, monkeypatch, capsys):
    """confirm-5 (third review): the final error names a file by its latest check. One the first pass found stale
    and the second, cut short by the deadline, found as committed is not named; nothing reads as verified."""
    root, _ = publication
    calls, requests = pinned_publish(root, monkeypatch, wait=12)
    fetch, seen = publisher.public_bytes, []

    def stale_once(url, timeout):
        name = urlsplit(url).path.removeprefix('/SpicyStock/')
        seen.append(name)
        raw = fetch(url, timeout)
        return b'an earlier deployment' if name == 'data.json' and seen.count(name) == 1 else raw

    monkeypatch.setattr(publisher, 'public_bytes', stale_once)
    with pytest.raises(RuntimeError) as failure:
        publisher.publish('owner/repository', root)
    printed = capsys.readouterr().out
    assert 'Waiting for Pages: data.json' in printed and 'Verified' not in printed
    assert seen.count('data.json') == 2
    assert str(failure.value) == ('No pass before the deadline found every public file as committed, though each '
                                  'matched at its latest check. The committed record remains in main.')
