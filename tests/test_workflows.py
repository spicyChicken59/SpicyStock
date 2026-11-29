"""The GitHub Actions workflows, asserted on their PARSED structure: what
went wrong in this repository's history was a property of an `if:`
condition and of a cron pair, never a spelling. PyYAML reads `on:` as the
boolean True, so the trigger block is looked up under both keys."""
from __future__ import annotations

import datetime as datetime_module
import json
import math
from pathlib import Path

import pytest
import yaml

from src import pipeline

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"


def load(name: str) -> dict:
    return yaml.safe_load((WORKFLOWS / name).read_text())


def triggers(wf: dict) -> dict:
    return wf.get("on") or wf.get(True) or {}


def steps(wf: dict, job: str) -> dict[str, dict]:
    return {s.get("name") or s.get("uses") or s.get("id"): s for s in wf["jobs"][job]["steps"]}


def scheduled_guard() -> dict:
    return next(step for step in load('evening.yml')['jobs']['scan']['steps'] if step.get('id') == 'guard')


def run_scheduled_guard(monkeypatch, tmp_path, at, cron='16 0 * * 2-6', previous=None,
                        event='schedule', requested='', only_if_unpublished=None):
    """Execute the workflow's actual Python body with a pinned UTC clock."""
    instant = datetime_module.datetime.fromisoformat(at)

    class FrozenDateTime(datetime_module.datetime):
        @classmethod
        def now(cls, tz=None):
            return instant.astimezone(tz) if tz else instant.replace(tzinfo=None)

    code = scheduled_guard()['run'].split("python - <<'PY'\n", 1)[1].rsplit('\nPY', 1)[0]
    output = tmp_path / 'guard-output'
    (tmp_path / 'docs').mkdir(exist_ok=True)
    if previous is not None:
        (tmp_path / 'docs' / 'data.json').write_text(json.dumps(previous))
    with monkeypatch.context() as patch:
        patch.chdir(tmp_path)
        patch.setattr(datetime_module, 'datetime', FrozenDateTime)
        patch.setenv('SCAN_EVENT_NAME', event)
        patch.setenv('SCAN_EVENT_SCHEDULE', cron)
        patch.setenv('SCAN_REQUESTED_SESSION', requested)
        if only_if_unpublished is None:
            patch.delenv('SCAN_ONLY_IF_UNPUBLISHED', raising=False)
        else:
            patch.setenv('SCAN_ONLY_IF_UNPUBLISHED', only_if_unpublished)
        patch.setenv('GITHUB_OUTPUT', str(output))
        exec(compile(code, 'evening.yml scheduled guard', 'exec'), {})
    return dict(line.split('=', 1) for line in output.read_text().splitlines())


def test_the_workflow_inventory_is_exactly_the_ten_the_docs_name():
    assert sorted(p.name for p in WORKFLOWS.glob("*.yml")) == \
        ["evening.yml", "historical-input-proof.yml", "intraday.yml", "issuer-evidence.yml", "morning.yml", "publish-dashboard.yml", "secret-scan.yml", "service-watch.yml", "source-recovery.yml", "tests.yml"]


# ----------------------------------------------------------- evening -----
def test_the_evening_crons_are_the_two_pairs_and_the_guard_names_them():
    wf = load("evening.yml")
    crons = [c["cron"] for c in triggers(wf)["schedule"]]
    assert crons == ["16 22 * * 1-5", "16 23 * * 1-5", "16 0 * * 2-6", "16 1 * * 2-6"]


def test_the_evening_crons_are_the_records_archived_slots_read_in_the_exchange_zone():
    """One schedule, two spellings: the workflow carries a cron PAIR per slot (one
    per UTC offset) and the record archives the slot as wall clock in the
    exchange's zone (src/delivery.py). Each cron is held to the slot it spells
    on a date its offset applies: 22:16 UTC is 6:16 PM EDT, 23:16 UTC is 6:16 PM
    EST, and the retry pair is the same an hour and a day boundary later."""
    from datetime import date, timezone
    from src import delivery
    crons = [c["cron"] for c in triggers(load("evening.yml"))["schedule"]]
    edt, est = date(2026, 10, 9), date(2026, 11, 2)
    expected = []
    for day in (edt, est):
        primary, retry = delivery.slots(day)
        expected.append(f"{primary.astimezone(timezone.utc).minute} {primary.astimezone(timezone.utc).hour} * * 1-5")
    for day in (edt, est):
        primary, retry = delivery.slots(day)
        expected.append(f"{retry.astimezone(timezone.utc).minute} {retry.astimezone(timezone.utc).hour} * * 2-6")
    assert crons == expected, (crons, expected)
    assert (delivery.RULES["pipeline.delivery_primary_et"], delivery.RULES["pipeline.delivery_retry_et"]) == ("18:16", "20:16")
    guard = scheduled_guard()['run']
    for cron in crons:
        assert cron in guard, cron
    assert 'sessions.is_session(target)' in guard


@pytest.mark.parametrize('at,cron,target', [
    ('2026-10-08T22:24:00+00:00', '16 22 * * 1-5', '2026-10-08'),
    ('2026-10-09T02:06:21+00:00', '16 22 * * 1-5', '2026-10-08'),
    ('2026-10-09T06:03:02+00:00', '16 0 * * 2-6', '2026-10-08'),
    ('2026-10-10T06:03:02+00:00', '16 0 * * 2-6', '2026-10-09'),
    ('2026-11-03T23:24:00+00:00', '16 23 * * 1-5', '2026-11-03'),
    ('2026-11-04T07:03:02+00:00', '16 1 * * 2-6', '2026-11-03'),
])
def test_delayed_slots_keep_the_nominal_evenings_session(monkeypatch, tmp_path, at, cron, target):
    assert run_scheduled_guard(monkeypatch, tmp_path, at, cron) == {'go': 'true', 'session': target}


@pytest.mark.parametrize('at,cron', [
    ('2026-10-09T07:26:25+00:00', '16 1 * * 2-6'),  # inactive EST slot
    ('2026-11-04T06:03:00+00:00', '16 0 * * 2-6'),  # inactive EDT slot
    ('2026-10-09T13:30:00+00:00', '16 0 * * 2-6'),  # next market open
    ('2026-10-09T15:00:00+00:00', '16 22 * * 1-5'),
    ('2026-10-11T06:03:00+00:00', '16 0 * * 2-6'),  # no Saturday-evening slot
    ('2026-11-26T23:24:00+00:00', '16 23 * * 1-5'),  # Thanksgiving
    ('2026-10-09T06:03:00+00:00', 'not a scheduled cron'),
])
def test_inactive_holiday_and_expired_slots_never_run(monkeypatch, tmp_path, at, cron):
    assert run_scheduled_guard(monkeypatch, tmp_path, at, cron) == {'go': 'false', 'session': ''}


@pytest.mark.parametrize('status', ['ok', 'degraded'])
@pytest.mark.parametrize('cron', ['16 22 * * 1-5', '16 0 * * 2-6'])
def test_both_slots_skip_a_real_published_session(monkeypatch, tmp_path, status, cron):
    previous = {'run': {'session': '2026-10-08', 'status': status, 'dry_run': False}}
    assert run_scheduled_guard(monkeypatch, tmp_path, '2026-10-09T06:03:00+00:00', cron,
                               previous) == {'go': 'false', 'session': ''}


@pytest.mark.parametrize('previous', [
    {'run': {'session': '2026-10-08', 'status': 'failed', 'dry_run': False}},
    {'run': {'session': '2026-10-08', 'status': 'ok', 'dry_run': True}},
    {'fixture': True, 'run': {'session': '2026-10-08', 'status': 'ok', 'dry_run': False}},
    {'run': {'session': '2026-10-07', 'expected_session': '2026-10-08', 'status': 'ok', 'dry_run': False}},
    {'run': {'session': 'not a date', 'status': 'ok', 'dry_run': False}},
    {'run': {'session': '2026-10-08', 'status': [], 'dry_run': False}},
    {'run': []},
    [],
])
def test_failed_rehearsal_expected_only_and_malformed_records_do_not_hide_a_missing_session(monkeypatch, tmp_path, previous):
    assert run_scheduled_guard(monkeypatch, tmp_path, '2026-10-09T06:03:00+00:00',
                               previous=previous) == {'go': 'true', 'session': '2026-10-08'}


def test_delayed_event_never_replaces_a_newer_session(monkeypatch, tmp_path):
    previous = {'run': {'session': '2026-10-09', 'status': 'ok', 'dry_run': False}}
    assert run_scheduled_guard(monkeypatch, tmp_path, '2026-10-09T06:03:00+00:00',
                               previous=previous) == {'go': 'false', 'session': ''}


def test_unreadable_publication_does_not_suppress_recovery(monkeypatch, tmp_path):
    (tmp_path / 'docs').mkdir()
    (tmp_path / 'docs' / 'data.json').write_text('{incomplete')
    assert run_scheduled_guard(monkeypatch, tmp_path, '2026-10-09T06:03:00+00:00') == {
        'go': 'true', 'session': '2026-10-08'}


@pytest.mark.parametrize('requested', ['', '2026-09-15'])
def test_manual_dispatch_keeps_its_explicit_or_unset_session(monkeypatch, tmp_path, requested):
    previous = {'run': {'session': '2026-10-08', 'status': 'ok', 'dry_run': False}}
    assert run_scheduled_guard(monkeypatch, tmp_path, '2026-10-09T15:00:00+00:00',
                               previous=previous, event='workflow_dispatch', requested=requested) == {
                                   'go': 'true', 'session': requested}


GUARDED = dict(event='workflow_dispatch', only_if_unpublished='true')


@pytest.mark.parametrize('at,target', [
    ('2026-10-08T22:24:00+00:00', '2026-10-08'),   # 6:24 PM ET, an on-time outside trigger
    ('2026-10-08T22:16:00+00:00', '2026-10-08'),   # the primary slot itself
    ('2026-10-09T06:03:00+00:00', '2026-10-08'),   # after ET midnight, before the next open
    ('2026-10-10T15:00:00+00:00', '2026-10-09'),   # a Saturday: Friday is recoverable until Monday's open
    ('2026-11-03T23:24:00+00:00', '2026-11-03'),   # standard time
    ('2026-11-27T23:16:00+00:00', '2026-11-27'),   # the early close, at its primary slot
])
def test_a_guarded_dispatch_publishes_the_newest_completed_session_when_it_is_unpublished(monkeypatch, tmp_path,
                                                                                         at, target):
    assert run_scheduled_guard(monkeypatch, tmp_path, at, **GUARDED) == {'go': 'true', 'session': target}
    older = {'run': {'session': '2026-10-01', 'status': 'ok', 'dry_run': False}}
    assert run_scheduled_guard(monkeypatch, tmp_path, at, previous=older, **GUARDED) == {'go': 'true', 'session': target}


@pytest.mark.parametrize('status', ['ok', 'degraded'])
def test_a_guarded_dispatch_does_nothing_once_the_session_is_published(monkeypatch, tmp_path, status):
    """The reason for the box: an outside trigger may fire on time every evening,
    and twice, and after a scheduled slot has already published."""
    previous = {'run': {'session': '2026-10-08', 'status': status, 'dry_run': False}}
    for at in ('2026-10-08T22:24:00+00:00', '2026-10-09T06:03:00+00:00'):
        assert run_scheduled_guard(monkeypatch, tmp_path, at, previous=previous, **GUARDED) == {
            'go': 'false', 'session': ''}
    # the same record, the box unticked: a plain dispatch runs as it always did
    assert run_scheduled_guard(monkeypatch, tmp_path, '2026-10-08T22:24:00+00:00', previous=previous,
                               event='workflow_dispatch', only_if_unpublished='false') == {'go': 'true', 'session': ''}


@pytest.mark.parametrize('at,previous', [
    ('2026-10-08T22:24:00+00:00', {'run': {'session': '2026-10-09', 'status': 'ok', 'dry_run': False}}),  # a newer one
    ('2026-10-09T13:30:00+00:00', None),   # the next session's open: the recovery limit, inclusive
    ('2026-10-09T15:00:00+00:00', None),   # after it, before that day's own completion
    ('2026-10-08T19:00:00+00:00', None),   # 3 PM ET: today has not completed and yesterday's limit has passed
    ('2026-10-08T20:15:00+00:00', None),   # the completion instant: the day's bars still move, the slot is 6:16 PM
    ('2026-10-08T22:15:59+00:00', None),   # one second before the primary slot
    ('2026-11-03T23:15:59+00:00', None),   # the same second in standard time, an hour later in UTC
    ('2026-11-27T18:15:00+00:00', None),   # the early close: completed at 1:15 PM ET, the slot is still 6:16 PM
    ('2026-11-26T23:24:00+00:00', {'run': {'session': '2026-11-25', 'status': 'ok', 'dry_run': False}}),  # Thanksgiving
])
def test_a_guarded_dispatch_never_runs_for_a_newer_expired_or_incomplete_session(monkeypatch, tmp_path, at, previous):
    assert run_scheduled_guard(monkeypatch, tmp_path, at, previous=previous, **GUARDED) == {'go': 'false', 'session': ''}


@pytest.mark.parametrize('previous', [
    {'run': {'session': '2026-10-08', 'status': 'failed', 'dry_run': False}},
    {'run': {'session': '2026-10-08', 'status': 'ok', 'dry_run': True}},
    {'fixture': True, 'run': {'session': '2026-10-08', 'status': 'ok', 'dry_run': False}},
    {'run': []},
    [],
])
def test_a_guarded_dispatch_is_not_fooled_by_a_failed_rehearsed_or_malformed_record(monkeypatch, tmp_path, previous):
    assert run_scheduled_guard(monkeypatch, tmp_path, '2026-10-08T22:24:00+00:00', previous=previous, **GUARDED) == {
        'go': 'true', 'session': '2026-10-08'}
    (tmp_path / 'docs' / 'data.json').write_text('{incomplete')
    assert run_scheduled_guard(monkeypatch, tmp_path, '2026-10-08T22:24:00+00:00', **GUARDED) == {
        'go': 'true', 'session': '2026-10-08'}


def test_a_guarded_dispatch_takes_no_session(monkeypatch, tmp_path):
    assert run_scheduled_guard(monkeypatch, tmp_path, '2026-10-08T22:24:00+00:00', requested='2026-10-08',
                               **GUARDED) == {'go': 'false', 'session': ''}


def test_the_dispatch_form_has_the_four_boxes_and_forwards_each():
    wf = load("evening.yml")
    inputs = triggers(wf)["workflow_dispatch"]["inputs"]
    assert set(inputs) == {"session", "dry_run", "skip_email", "only_if_unpublished"}
    assert inputs["only_if_unpublished"]["type"] == "boolean" and inputs["only_if_unpublished"]["default"] is False
    assert scheduled_guard()['env']['SCAN_ONLY_IF_UNPUBLISHED'] == "${{ inputs.only_if_unpublished == true && 'true' || 'false' }}"
    env = steps(wf, "scan")["Run evening pipeline"]["env"]
    assert env["SCAN_SESSION_DATE"] == "${{ steps.guard.outputs.session }}"
    assert scheduled_guard()['env']['SCAN_REQUESTED_SESSION'] == '${{ inputs.session }}'
    assert "inputs.dry_run" in env["DRY_RUN_FLAG"] and "--dry-run" in env["DRY_RUN_FLAG"]
    assert "inputs.skip_email" in env["SCAN_SEND_EMAIL"]
    for secret in ("ANTHROPIC_API_KEY", "RESEND_API_KEY", "RESEND_FROM", "EMAIL_TO", "ALPACA_API_KEY", "ALPACA_SECRET_KEY"):
        assert env[secret] == f"${{{{ secrets.{secret} }}}}"
    for var in ("SCAN_FEED", "SCAN_UNIVERSE"):
        assert env[var] == f"${{{{ vars.{var} }}}}"
    assert env['ACCOUNT_EQUITY'] == '30000'
    assert env['RISK_PCT'] == '0.5'
    assert env["GITHUB_RUN_ID_FOR_RECORD"] == "${{ github.run_id }}"


def test_the_pages_current_cash_reference_is_the_workflows_sizing():
    """The Morning desk compares a publication's archived account with the
    owner's reference for the session it measured (docs/app-morning.js
    REFERENCES); the current reference and evening.yml's versioned sizing are
    one number, so the desk can never refuse the sizing the run writes."""
    import re
    env = steps(load("evening.yml"), "scan")["Run evening pipeline"]["env"]
    page = (ROOT / "docs" / "app-morning.js").read_text(encoding="utf-8")
    refs = re.findall(r"Object\.freeze\(\{ since: (null|'\d{4}-\d{2}-\d{2}'), equity: (\d+), riskPct: ([\d.]+), positionPct: (\d+), maxOpenPositions: (\d+) \}\)", page)
    assert len(refs) >= 2, refs
    since, equity, risk, cap, slots = refs[0]
    assert since != "null", "the current reference is dated"
    assert equity == env["ACCOUNT_EQUITY"] and float(risk) == float(env["RISK_PCT"])
    assert (cap, slots) == ("25", "4")
    assert refs[-1][0] == "null", "the oldest reference applies to every earlier session"
    dates = [r[0] for r in refs[:-1]]
    assert dates == sorted(dates, reverse=True), "newest reference first"


def test_the_persist_step_keeps_every_code_that_published_and_never_a_rehearsal():
    wf = load("evening.yml")
    persist = steps(wf, "scan")["Persist the run"]
    cond = persist["if"]
    for code in (pipeline.EXIT_OK, pipeline.EXIT_DEGRADED, pipeline.EXIT_FAILED_AFTER_PUBLISH):
        assert f"steps.pipeline.outputs.code == '{code}'" in cond
    assert f"steps.pipeline.outputs.code == '{pipeline.EXIT_FAILED}'" not in cond
    assert "inputs.dry_run != true" in cond
    assert "steps.pipeline.outputs.published == 'true'" in cond
    assert "git add docs" in persist["run"] and "git diff --staged --quiet && exit 0" in persist["run"]
    assert persist["run"].count("git push") == 1 and "for attempt in 1 2 3" in persist["run"]


def test_the_pipeline_step_captures_its_code_and_the_verdict_step_raises_it_last():
    wf = load("evening.yml")
    names = list(steps(wf, "scan"))
    assert names.index("Run evening pipeline") < names.index("Persist the run") < names.index("Keep the run's artifacts") < names.index("Report the pipeline's verdict")
    run = steps(wf, "scan")["Run evening pipeline"]["run"]
    assert "set +e" in run and 'echo "code=$code" >> "$GITHUB_OUTPUT"' in run
    verdict = steps(wf, "scan")["Report the pipeline's verdict"]["run"]
    assert f'if [ "$code" = "{pipeline.EXIT_DEGRADED}" ]' in verdict and "::warning::" in verdict and "exit $code" in verdict


def test_the_artifact_keeps_records_charts_and_retained_evidence():
    """regress-3: the artifact kept docs/agent/ but not the orders.json its manifest binds, so the binding could
    not be checked from the artifact."""
    wf = load("evening.yml")
    art = steps(wf, "scan")["Keep the run's artifacts"]
    assert art["if"].startswith("(success() || failure())")
    assert "!= 'no_session'" in art["if"] and "!= 'session_incomplete'" in art["if"]
    assert set(art["with"]["path"].split()) == {"docs/data.json", "docs/reader.json", "docs/reader-observations/",
                                             "docs/stop-research.json", "docs/stop-research/",
                                             "docs/research-outcomes.json", "docs/research-outcomes/",
                                             "docs/brief.json", "docs/brief.md", "docs/agent/",
                                             "docs/orders.json", "docs/orders-morning.json",
                                             "docs/positions-template.json",
                                             "docs/picks.json", "docs/charts/", "docs/evidence/", "docs/history/"}
    from src import orders
    assert {f"docs/{name}" for name in (orders.FILE, orders.MORNING_FILE, orders.POSITIONS_FILE)} \
        <= set(art["with"]["path"].split())


def test_input_diagnostics_upload_separately_only_from_this_invocation():
    wf = load("evening.yml")
    current = steps(wf, "scan")
    legacy = current["Keep the run's artifacts"]
    diagnostic = current["Keep input exception diagnostics"]
    assert diagnostic["if"] == "(success() || failure()) && steps.guard.outputs.go == 'true' && steps.pipeline.outputs.input_diagnostics != ''"
    assert diagnostic["uses"] == "actions/upload-artifact@v4"
    assert diagnostic["with"] == {"name": "input-exceptions-${{ github.run_id }}-${{ github.run_attempt }}",
                                  "path": "${{ steps.pipeline.outputs.input_diagnostics }}/",
                                  "if-no-files-found": "error", "retention-days": 30}
    assert legacy["with"]["retention-days"] == 30
    assert legacy["with"]["name"] == "${{ inputs.dry_run == true && format('evening-dryrun-{0}', github.run_id) || ((steps.pipeline.outputs.code == '0' || steps.pipeline.outputs.code == '2' || steps.pipeline.outputs.code == '3') && steps.pipeline.outputs.session != '' && format('evening-{0}-{1}', steps.pipeline.outputs.session, github.run_id) || format('evening-failed-{0}', github.run_id)) }}"
    # The legacy upload's common ancestor is still docs/, so its ZIP root is unchanged.
    assert all(path.startswith("docs/") for path in legacy["with"]["path"].split())


def test_the_evening_job_can_write_and_runs_alone():
    wf = load("evening.yml")
    assert wf["permissions"] == {"contents": "write", "actions": "read"}
    assert wf["concurrency"] == {"group": "evening-scan", "cancel-in-progress": False}
    checkout = steps(wf, 'scan')['actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1']
    assert checkout['with']['ref'] == '${{ github.ref }}'


# ---------------------------------------------------------- intraday -----
def test_the_intraday_check_is_dispatch_only_reads_only_and_never_commits():
    wf = load("intraday.yml")
    assert list(triggers(wf)) == ["workflow_dispatch"]
    assert wf["permissions"] == {"contents": "read"}
    run = steps(wf, "check")["Run the intraday check"]["run"]
    assert run.strip() == "python -m src.pipeline intraday"
    assert not [s for s in wf["jobs"]["check"]["steps"] if "git " in str(s.get("run", ""))]
    art = [s for s in wf["jobs"]["check"]["steps"] if str(s.get("uses", "")).startswith("actions/upload-artifact")][0]
    assert art["with"]["path"] == "docs/live.json"
    env = steps(wf, "check")["Run the intraday check"]["env"]
    assert env['SCAN_SEND_EMAIL'] == 'false'
    assert set(env) == {'ALPACA_API_KEY', 'ALPACA_SECRET_KEY', 'SCAN_SEND_EMAIL'}


def test_legacy_workflow_delivery_setting_needs_no_resend_and_never_mails_confirmed_rows(monkeypatch, tmp_path):
    env = steps(load('intraday.yml'), 'check')['Run the intraday check']['env']
    monkeypatch.setenv('SCAN_SEND_EMAIL', env['SCAN_SEND_EMAIL'])
    for name in ('ALPACA_API_KEY', 'ALPACA_SECRET_KEY'):
        monkeypatch.setenv(name, 'offline-test-placeholder')
    for name in ('RESEND_API_KEY', 'RESEND_FROM', 'EMAIL_TO'):
        monkeypatch.delenv(name, raising=False)
    assert pipeline.missing_env('intraday') == []
    monkeypatch.setattr(pipeline, 'load_previous', lambda docs: {'trades': ['TEST']})
    monkeypatch.setattr(pipeline, 'snapshot_rows', lambda client, symbols: {})
    monkeypatch.setattr(pipeline, 'intraday_rows', lambda data, rows: [
        {'ticker': 'TEST', 'above_level': True, 'volume_state': 'confirmed'}])

    def forbidden(*args, **kwargs):
        raise AssertionError('Legacy research must never send a notice')

    monkeypatch.setattr(pipeline.report, 'deliver', forbidden)
    now = datetime_module.datetime(2026, 10, 9, 19, 30, tzinfo=datetime_module.timezone.utc)
    result = pipeline.run_intraday(docs=tmp_path, client=object(), now=now)
    assert result.published and result.exit_code() == 0
    assert json.loads((tmp_path / 'live.json').read_text())['rows'][0]['volume_state'] == 'confirmed'


# ---------------------------------------------------------- morning -----
def test_morning_has_only_two_active_daily_slots_and_an_explicit_rehearsal():
    from tools import publish_morning
    wf = load('morning.yml')
    on = triggers(wf)
    assert [row['cron'] for row in on['schedule']] == list(publish_morning.SCHEDULES)
    assert on['workflow_dispatch']['inputs']['dry_run']['default'] is True
    assert on['workflow_dispatch']['inputs']['probe_sources']['default'] is False
    assert wf['concurrency'] == {'group': 'morning-observation', 'cancel-in-progress': False}
    assert steps(wf, 'collect')['Guard the scheduled morning']['run'] == 'python -m tools.publish_morning guard'


def test_page_handoff_names_this_workflow_its_publishing_input_and_the_collectors_window():
    """The Morning desk sends the owner to this repository's morning workflow,
    tells them to untick dry_run, and offers that only from the collector's own
    pre-open minutes. Each is read here off the code it names, so a renamed
    workflow, a flipped default or a moved window cannot leave the page's
    instruction behind."""
    import re
    from src import morning
    from tools import publish_morning
    page = (ROOT / 'docs' / 'app-observations.js').read_text()
    repo = re.search(r"const REPO = '([^']+)';", (ROOT / 'docs' / 'app.js').read_text()).group(1)
    url = re.search(r"const MORNING_WORKFLOW = '([^']+)';", page).group(1)
    assert url == f'https://github.com/{repo}/actions/workflows/morning.yml'
    wf = load('morning.yml')
    dry_run = triggers(wf)['workflow_dispatch']['inputs']['dry_run']
    assert dry_run['type'] == 'boolean' and dry_run['default'] is True
    assert 'untick dry_run' in page
    # Unticked, a dispatch on main collects for real and publishes; ticked,
    # each collector writes a rehearsal receipt, which the persist job never
    # runs for and the publisher refuses.
    collect = steps(wf, 'collect')
    for name in ('Collect a bound morning observation', 'Collect a bound research observation'):
        assert collect[name]['env']['DRY_RUN_FLAG'] == "${{ inputs.dry_run == true && '--dry-run' || '' }}"
        assert '$DRY_RUN_FLAG' in collect[name]['run']
    assert "inputs.dry_run == false" in wf['jobs']['persist']['if']
    assert "github.ref == 'refs/heads/main'" in wf['jobs']['persist']['if']
    assert publish_morning.schedule_guard(b'', 'workflow_dispatch', '') == (True, 'manual_dispatch')
    minutes = int(re.search(r"const PREOPEN_MINUTES = (\d+)[,;]", page).group(1))
    assert minutes == morning.POLICY['preopen_minutes']


def test_morning_collector_cannot_write_and_has_no_delivery_credentials():
    wf = load('morning.yml')
    assert wf['permissions'] == {'contents': 'read'}
    collect = wf['jobs']['collect']
    assert 'permissions' not in collect
    assert "inputs.dry_run == true" in collect['if']
    current = steps(wf, 'collect')
    assert current['actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1']['with'] == {'ref': '${{ github.ref }}', 'persist-credentials': False}
    step = current['Collect a bound morning observation']
    assert step['if'] == "steps.guard.outputs.go == 'true'"
    assert step['env']['SCAN_SEND_EMAIL'] == 'false'
    assert {k for k, value in step['env'].items() if 'secrets.' in value} == {'ALPACA_API_KEY', 'ALPACA_SECRET_KEY'}
    assert 'python -m src.morning --docs docs --output "$RUNNER_TEMP/morning.json"' in step['run']
    assert 'git ' not in step['run']


def test_morning_persistence_is_main_only_never_rehearsal_and_uses_current_run_artifact():
    wf = load('morning.yml')
    job = wf['jobs']['persist']
    assert job['permissions'] == {'contents': 'write'}
    assert job['needs'] == 'collect'
    assert "github.ref == 'refs/heads/main'" in job['if']
    assert "inputs.dry_run == false" in job['if'] and "github.event_name == 'schedule'" in job['if']
    assert 'inputs.probe_sources != true' in job['if']
    current = steps(wf, 'persist')
    assert current['actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1']['with']['ref'] == 'main'
    artifact = current['actions/download-artifact@v4']['with']
    assert artifact == {'name': 'morning-${{ github.run_id }}-${{ github.run_attempt }}',
                        'path': '${{ runner.temp }}/morning-observation'}
    assert current['Publish only against the unchanged source record']['run'] == \
        'python -m tools.publish_morning publish --snapshot "$RUNNER_TEMP/morning-observation/morning.json"'
    assert not any('secrets.' in str(step.get('env', {})) for step in job['steps'])


def test_research_observation_rides_the_same_guard_credentials_and_artifact_path():
    """One more read-only collector in the same job: the same guard, the same
    Alpaca pair and nothing else, its own artifact, and a refusal that cannot
    fail the morning observation beside it."""
    wf = load('morning.yml')
    current = steps(wf, 'collect')
    step = current['Collect a bound research observation']
    assert step['if'] == "steps.guard.outputs.go == 'true'" and step['continue-on-error'] is True
    assert step['env']['SCAN_SEND_EMAIL'] == 'false'
    assert {k for k, value in step['env'].items() if 'secrets.' in value} == {'ALPACA_API_KEY', 'ALPACA_SECRET_KEY'}
    assert 'python -m src.research_observations --docs docs --output "$RUNNER_TEMP/research-observations.json"' in step['run']
    assert 'git ' not in step['run']
    assert wf['jobs']['collect']['outputs']['research_ready'] == '${{ steps.research.outputs.ready }}'
    artifact = current['Retain only this research observation']
    assert artifact['if'] == "steps.research.outputs.ready == 'true'"
    assert artifact['with'] == {'name': 'research-observations-${{ github.run_id }}-${{ github.run_attempt }}',
                                'path': '${{ runner.temp }}/research-observations.json',
                                'if-no-files-found': 'error', 'retention-days': 14}
    persist = steps(wf, 'persist')
    download = persist["Download only this run's research observation"]
    publish = persist['Publish only against the unchanged record and research cohort']
    assert download['if'] == publish['if'] == "needs.collect.outputs.research_ready == 'true'"
    assert download['with'] == {'name': 'research-observations-${{ github.run_id }}-${{ github.run_attempt }}',
                                'path': '${{ runner.temp }}/research-observation'}
    assert publish['run'] == ('python -m tools.publish_morning publish --target research '
                              '--snapshot "$RUNNER_TEMP/research-observation/research-observations.json"')
    # the morning publication step runs first and unconditionally within the job
    names = [s.get('name') or s.get('uses') for s in wf['jobs']['persist']['steps']]
    assert names.index('Publish only against the unchanged source record') < names.index(publish['name'])


def test_source_recovery_runs_on_its_own_schedule_credentials_and_artifact_path():
    """Its own workflow, so no other collector's guard or publish step decides
    whether it runs or whether its receipt is kept: two daily slots after the
    late bars observed for 9 October had arrived and hours before the open, the
    Alpaca pair and nothing else, read-only collection on main, and a persist
    job that revalidates against main's record, its ledger entry and the prior
    receipt whatever else happened in the run."""
    wf = load('source-recovery.yml')
    on = triggers(wf)
    assert [c['cron'] for c in on['schedule']] == ['37 7 * * *', '37 9 * * *']
    # a manual dispatch is a real collection, recorded like a scheduled one: no rehearsal input
    assert on['workflow_dispatch'] in (None, {}) or 'inputs' not in on['workflow_dispatch']
    assert wf['permissions'] == {'contents': 'read'}
    assert wf['concurrency'] == {'group': 'source-recovery', 'cancel-in-progress': False}
    collect = wf['jobs']['collect']
    assert collect['if'] == "github.ref == 'refs/heads/main'"
    from src import source_recovery
    assert source_recovery.MAX_COLLECTION_SECONDS < collect['timeout-minutes'] * 60
    current = steps(wf, 'collect')
    assert current['actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1']['with'] == {'ref': '${{ github.ref }}', 'persist-credentials': False}
    step = current['Collect a bound source recovery']
    assert step['id'] == 'recovery' and 'if' not in step and 'continue-on-error' not in step
    assert step['env']['SCAN_SEND_EMAIL'] == 'false'
    assert {k for k, value in step['env'].items() if 'secrets.' in value} == {'ALPACA_API_KEY', 'ALPACA_SECRET_KEY'}
    assert step['run'].splitlines()[0] == 'python -m src.source_recovery --docs docs --output "$RUNNER_TEMP/source-recovery.json"'
    assert 'git ' not in step['run'] and '--dry-run' not in step['run']
    assert collect['outputs']['ready'] == '${{ steps.recovery.outputs.ready }}'
    artifact = current['Retain only this source recovery']
    assert artifact['if'] == "steps.recovery.outputs.ready == 'true'"
    assert artifact['with'] == {'name': 'source-recovery-${{ github.run_id }}-${{ github.run_attempt }}',
                                'path': '${{ runner.temp }}/source-recovery.json',
                                'if-no-files-found': 'error', 'retention-days': 14}
    persist = wf['jobs']['persist']
    assert persist['needs'] == 'collect' and persist['permissions'] == {'contents': 'write'}
    assert persist['if'] == "${{ !cancelled() && needs.collect.outputs.ready == 'true' }}"
    written = steps(wf, 'persist')
    assert written['actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1']['with'] == {'ref': 'main'}
    download = written["Download only this run's source recovery"]
    publish = written['Publish only against the unchanged record, ledger entry and prior recovery']
    assert download['with'] == {'name': 'source-recovery-${{ github.run_id }}-${{ github.run_attempt }}',
                                'path': '${{ runner.temp }}/source-recovery'}
    assert publish['run'] == ('python -m tools.publish_morning publish --target recovery '
                              '--snapshot "$RUNNER_TEMP/source-recovery/source-recovery.json"')
    # the evening and morning workflows carry none of it; the dashboard publisher follows it
    assert 'source_recovery' not in str(load('evening.yml')) and 'source_recovery' not in str(load('morning.yml'))
    assert 'source-recovery' not in str(load('morning.yml'))
    assert wf['name'] in triggers(load('publish-dashboard.yml'))['workflow_run']['workflows']


def test_source_recovery_slots_fall_after_the_observed_late_bars_and_before_either_open():
    """The 9 October late bars had arrived by 07:12 UTC; the slots are after
    that and before the 13:30 UTC open (14:30 in winter), with the collector's
    own bound inside the gap even for the later slot."""
    from src import source_recovery
    for cron in ('37 7 * * *', '37 9 * * *'):
        minute, hour = (int(x) for x in cron.split()[:2])
        start = hour * 60 + minute
        assert 7 * 60 + 12 < start
        assert start + source_recovery.MAX_COLLECTION_SECONDS / 60 < 13 * 60 + 30


def test_source_probe_is_opt_in_rehearsal_only_and_separately_retained():
    wf = load('morning.yml')
    current = steps(wf, 'collect')
    probe = current['Rehearse actual source transports']
    artifact = current['Retain source diagnostic separately']
    assert probe['if'] == artifact['if'] == \
        "github.event_name == 'workflow_dispatch' && inputs.dry_run == true && inputs.probe_sources == true"
    assert set(probe['env']) == {'ALPACA_API_KEY', 'ALPACA_SECRET_KEY', 'SCAN_SEND_EMAIL'}
    assert probe['env']['SCAN_SEND_EMAIL'] == 'false'
    assert probe['run'] == 'python -m tools.probe_morning_sources --output "$RUNNER_TEMP/morning-source-probe.json"'
    assert artifact['with']['path'] == '${{ runner.temp }}/morning-source-probe.json'
    assert artifact['with']['name'].startswith('morning-source-probe-')
    assert 'inputs.probe_sources != true || inputs.dry_run == true' in wf['jobs']['collect']['if']


# ------------------------------------------------------------- tests -----
def test_issuer_trigger_is_publication_bound_and_has_no_recursion_or_new_cron():
    wf = load('issuer-evidence.yml')
    on = triggers(wf)
    assert set(on) == {'workflow_run', 'workflow_dispatch'}
    assert on['workflow_run'] == {'workflows': [load('evening.yml')['name'], load('morning.yml')['name']],
                                  'types': ['completed'], 'branches': ['main']}
    assert on['workflow_dispatch']['inputs']['dry_run']['default'] is True
    assert set(on['workflow_dispatch']['inputs']) == {'dry_run', 'probe_sec', 'probe_tickers', 'capture_url',
                                                      'capture_find'}
    assert on['workflow_dispatch']['inputs']['probe_sec']['default'] is False
    for name in ('probe_tickers', 'capture_url', 'capture_find'):
        assert on['workflow_dispatch']['inputs'][name]['default'] == ''
    assert wf['concurrency'] == {'group': 'issuer-evidence', 'cancel-in-progress': False}
    assert wf['permissions'] == {'contents': 'read', 'actions': 'read'}


def test_issuer_readonly_collection_and_main_only_writer_are_separate():
    wf = load('issuer-evidence.yml')
    collect = wf['jobs']['collect']; persist = wf['jobs']['persist']
    current = steps(wf, 'collect')
    assert current['actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1']['with']['persist-credentials'] is False
    assert 'inputs.dry_run == true' in collect['if']
    assert 'head_repository.full_name == github.repository' in collect['if']
    guard = current['Guard the trigger and daily collection budget']
    assert guard['run'] == 'python -m tools.publish_issuer_evidence guard'
    assert guard['env'] == {'GH_TOKEN': '${{ github.token }}'}
    for name, dry in [('Collect issuer evidence (production)', False), ('Collect issuer evidence (rehearsal)', True)]:
        step = current[name]
        assert step['env'] == {'SCAN_SEND_EMAIL': 'false'}
        assert ('--dry-run' in step['run']) is dry
        assert 'steps.guard.outputs.go' in step['if']
    assert persist['needs'] == 'collect' and persist['permissions'] == {'contents': 'write'}
    assert "github.ref == 'refs/heads/main'" in persist['if']
    assert "github.event_name == 'workflow_run' || inputs.dry_run == false" in persist['if']
    writer = steps(wf, 'persist')
    assert writer['actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1']['with'] == {'ref': 'main'}
    assert writer['actions/download-artifact@v4']['with']['name'] == 'issuer-evidence-${{ github.run_id }}-${{ github.run_attempt }}'
    assert writer['Publish only against unchanged main source and receipt']['run'] == \
        'python -m tools.publish_issuer_evidence publish --input "$RUNNER_TEMP/issuer-candidate"'
    assert 'secrets.' not in str(wf) and 'git add' not in str(wf)


def test_sec_probe_is_opt_in_rehearsal_only_separately_retained_and_never_persisted():
    wf = load('issuer-evidence.yml')
    current = steps(wf, 'collect')
    probe = current['Probe SEC access from this runner']
    artifact = current['Retain the SEC diagnostic separately']
    only = "github.event_name == 'workflow_dispatch' && inputs.dry_run == true && inputs.probe_sec == true"
    assert probe['if'] == artifact['if'] == only + " && inputs.capture_url == ''"
    # The named tickers reach the probe through the environment, never spliced
    # into the command, and the probe refuses anything but exchange tickers.
    assert probe['env'] == {'SCAN_SEND_EMAIL': 'false', 'PROBE_TICKERS': '${{ inputs.probe_tickers }}'}
    assert probe['run'] == ('python -m tools.probe_sec_access --output "$RUNNER_TEMP/sec-probe.json" '
                            '--tickers "$PROBE_TICKERS"')
    assert artifact['with']['path'] == '${{ runner.temp }}/sec-probe.json'
    assert artifact['with']['name'] == 'sec-probe-${{ github.run_id }}-${{ github.run_attempt }}'
    assert 'docs' not in artifact['with']['path']
    # A probe is a dispatch rehearsal: never a production run, never a collection, never persisted.
    assert 'inputs.probe_sec != true || inputs.dry_run == true' in wf['jobs']['collect']['if']
    assert 'inputs.probe_sec != true' in current['Collect issuer evidence (rehearsal)']['if']
    assert "github.event_name != 'workflow_dispatch' || inputs.dry_run == false" in current['Collect issuer evidence (production)']['if']
    assert 'inputs.probe_sec != true' in wf['jobs']['persist']['if']
    names = list(current)
    assert names.index('Guard the trigger and daily collection budget') < names.index('Probe SEC access from this runner')


def test_sec_document_capture_is_a_probe_dispatch_that_publishes_and_resolves_nothing():
    wf = load('issuer-evidence.yml')
    current = steps(wf, 'collect')
    capture = current["Capture one SEC document's identity"]
    artifact = current['Retain the captured document separately']
    # it rides the probe's own gate, so a production run, a collection and the writer never see it
    assert capture['if'] == ("github.event_name == 'workflow_dispatch' && inputs.dry_run == true "
                             "&& inputs.probe_sec == true && inputs.capture_url != ''")
    assert 'inputs.probe_sec != true' in wf['jobs']['persist']['if']
    assert 'inputs.probe_sec != true' in current['Collect issuer evidence (rehearsal)']['if']
    # the URL and the phrases reach the tool through the environment, never spliced into the command
    assert capture['env'] == {'SCAN_SEND_EMAIL': 'false', 'CAPTURE_URL': '${{ inputs.capture_url }}',
                              'CAPTURE_FIND': '${{ inputs.capture_find }}'}
    assert capture['run'] == ('python -m tools.capture_sec_document --url "$CAPTURE_URL" --find "$CAPTURE_FIND" '
                              '--output "$RUNNER_TEMP/sec-capture/capture.json" '
                              '--save-bytes "$RUNNER_TEMP/sec-capture/document.bin"')
    assert '${{ inputs' not in capture['run']
    assert artifact['with']['path'] == '${{ runner.temp }}/sec-capture/' and 'docs' not in artifact['with']['path']
    assert artifact['if'] == "(success() || failure()) && steps.capture.conclusion != 'skipped'"
    # a capture replaces the probe in that run: one of the two, never both
    assert current['Probe SEC access from this runner']['if'].endswith("&& inputs.capture_url == ''")


def test_issuer_cache_and_capture_retention_do_not_promote_untrusted_artifacts():
    current = steps(load('issuer-evidence.yml'), 'collect')
    for name in ('Restore verified main source cache', 'Save main-only verified source cache'):
        assert "github.ref == 'refs/heads/main'" in current[name]['if']
        assert current[name]['with']['path'] == '${{ runner.temp }}/issuer-source-cache'
    assert "steps.cache.outputs.valid == 'true'" in current['Save main-only verified source cache']['if']
    assert current['Verify source cache before save']['run'] == \
        'python -m tools.publish_issuer_evidence cache-check --path "$RUNNER_TEMP/issuer-source-cache"'
    candidate = current["Retain this run's validated public candidate"]['with']
    captures = current['Retain bounded source captures separately']['with']
    assert candidate['retention-days'] == captures['retention-days'] == 30
    assert set(captures['path'].splitlines()) == {'${{ runner.temp }}/issuer-output/captures/',
                                                '${{ runner.temp }}/issuer-output/manifest.json'}
    assert 'captures' not in candidate['path'] and 'cache' not in candidate['path']


def test_ci_runs_the_suite_the_fixture_check_the_chart_check_and_the_page_smoke():
    wf = load("tests.yml")
    assert steps(wf, "pytest")["Run tests"]["run"].strip() == "pytest tests/ -q"
    assert steps(wf, "pytest")["The fixtures are what the pipeline writes"]["run"].strip().splitlines() == [
        'python tools/make_fixture.py --check', 'python tests/fixtures/morning/generate.py --check',
        'python tests/fixtures/issuer-evidence/generate.py --check',
        'python tests/fixtures/stop-research/generate.py --check',
        'python tests/fixtures/research-outcomes/generate.py --check',
        'python tests/fixtures/research-observations/generate.py --check',
        'python tests/fixtures/source-recovery/generate.py --check',
        # the analyst's brief over the `full` fixture, after the page fixtures it is derived from
        'python tests/fixtures/brief/generate.py --check',
        # the execution handoff over the `full` fixture and the morning receipts, after both
        'python tests/fixtures/orders/generate.py --check',
        # the agent feed over the `full` night and its sequel and the `red` night, after the handoff it binds
        'python tests/fixtures/agent/generate.py --check',
        # the study's frozen case files, held to the study's own digests
        'python tools/freeze_validation_cases.py --check',
        # the strategy page, held to what the code and the committed record write
        'python tools/build_strategy_page.py --check']
    page = steps(wf, "page")["Open the page against every fixture and read it back"]["run"]
    assert "node tools/handoff_model_cases.mjs" in page
    assert "node tools/owner_model_cases.mjs" in page
    # the page's own verdicts that tests/test_private_results.py holds the tool to
    assert "node tools/private_results_parity.mjs --check" in page
    assert "node tools/chart_check.mjs" in page and "node tools/page_smoke.mjs --shots" in page
    assert "set -o pipefail" in page and "playwright@1.56.1" in page
    assert wf["permissions"] == {"contents": "read"}


def test_the_evening_and_the_tests_run_the_same_python():
    assert steps(load("evening.yml"), "scan")["actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97"]["with"]["python-version"] == \
        steps(load("tests.yml"), "pytest")["actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97"]["with"]["python-version"]


# ---------------------------------------------------------- publish -----
def test_the_publisher_only_reads_committed_main_after_the_evening_workflow():
    wf = load("publish-dashboard.yml")
    on = triggers(wf)
    assert on["workflow_run"]["workflows"] == [load("evening.yml")["name"], load('morning.yml')['name'],
                                               load('issuer-evidence.yml')['name'], load('source-recovery.yml')['name']]
    assert on["workflow_run"]["branches"] == ["main"]
    checkout = [s for s in wf["jobs"]["publish"]["steps"] if str(s.get("uses", "")).startswith("actions/checkout")][0]
    assert checkout["with"] == {"ref": "main", "persist-credentials": False}
    assert wf["permissions"] == {"contents": "read", "pages": "write"}


# ------------------------------------------------------ service watch -----
WATCH_STEP = 'Watch the evening publication and the morning check'


def test_the_service_watch_reads_main_mails_through_the_evenings_transport_and_writes_nothing():
    wf = load('service-watch.yml')
    assert [c['cron'] for c in triggers(wf)['schedule']] == ['7 3 * * *', '7 5 * * *', '7 7 * * *', '7 9 * * *',
                                                            '7 16 * * 1-5']
    mail = triggers(wf)['workflow_dispatch']['inputs']['mail']
    assert mail['type'] == 'boolean' and mail['default'] is True
    # it commits nothing and dispatches nothing: the run listing is read, never written
    assert wf['permissions'] == {'contents': 'read', 'actions': 'read'}
    assert wf['concurrency'] == {'group': 'service-watch', 'cancel-in-progress': False}
    assert list(wf['jobs']) == ['watch']
    job = wf['jobs']['watch']
    assert job['if'] == "github.ref == 'refs/heads/main'" and 'permissions' not in job
    named = steps(wf, 'watch')
    assert named['actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1']['with'] == {'ref': 'main', 'persist-credentials': False}
    assert named['Install dependencies']['run'] == 'pip install -r requirements.txt -c constraints.txt'
    step = named[WATCH_STEP]
    assert step['id'] == 'watch' and step['continue-on-error'] is True     # the last step decides the conclusion
    assert step['run'] == ('python tools/service_watch.py --docs docs $WATCH_MAIL_FLAG '
                           '--ledger "$RUNNER_TEMP/service-watch-ledger/ledger.json"')
    env = step['env']
    assert set(env) == {'RESEND_API_KEY', 'RESEND_FROM', 'EMAIL_TO', 'GITHUB_TOKEN', 'WATCH_MAIL_FLAG'}
    for secret in ('RESEND_API_KEY', 'RESEND_FROM', 'EMAIL_TO'):
        assert env[secret] == f"${{{{ secrets.{secret} }}}}"
    # the workflow's own token, under the name the watch reads it by, and nowhere else in the job
    from tools import service_watch
    assert env['GITHUB_TOKEN'] == '${{ github.token }}' and service_watch.ds.TOKEN_ENV == 'GITHUB_TOKEN'
    for other in job['steps']:
        if other is not step:
            assert 'GITHUB_TOKEN' not in json.dumps(other) and 'github.token' not in json.dumps(other)
    # a scheduled run mails; a hand-started one mails unless its box is unticked
    assert env['WATCH_MAIL_FLAG'] == "${{ (github.event_name != 'workflow_dispatch' || inputs.mail == true) && '--mail' || '' }}"
    # CI's semantic gate reads it, and the evening workflow whose guard it tells the reader to start
    lint = steps(load('tests.yml'), 'pytest')['Validate changed workflow contexts and syntax']['run']
    assert '.github/workflows/service-watch.yml' in lint and '.github/workflows/evening.yml' in lint
    # no market-data, model or repository-write credential is anywhere in it
    text = (WORKFLOWS / 'service-watch.yml').read_text()
    for word in ('ALPACA', 'ANTHROPIC', 'contents: write', 'actions: write', 'git push', 'gh workflow',
                 'upload-artifact'):
        assert word not in text


def test_the_run_names_the_watch_reads_are_the_ones_the_workflows_give_themselves():
    """The scheduler answers tell the dispatcher's start from a cron, a rehearsal or a backfill by the run's
    name; each name the watch reads is spelled in that workflow's ``run-name:``, on the branch the dispatcher
    takes (a dispatch with its own inputs)."""
    from tools import dispatch_schedule as ds
    from tools import service_watch as sw
    names = {wf: load(wf)['run-name'] for wf in ('evening.yml', 'morning.yml', 'service-watch.yml')}
    assert f"inputs.only_if_unpublished == true && '{sw.EVENING_DISPATCH_TITLE}'" in names['evening.yml']
    assert f"inputs.dry_run == true && '{sw.EVENING_REHEARSAL_TITLE}'" in names['evening.yml']
    assert f"format('{sw.EVENING_BACKFILL_PREFIX}{{0}}', inputs.session)" in names['evening.yml']
    assert f"inputs.dry_run == true && '{sw.MORNING_REHEARSAL_TITLE}' || '{sw.MORNING_DISPATCH_TITLE}'" in names['morning.yml']
    assert f"github.event_name == 'workflow_dispatch' && '{sw.WATCH_DISPATCH_TITLE}'" in names['service-watch.yml']
    # the dispatcher's inputs are the ones that give those names: only_if_unpublished, and dry_run false
    inputs = {wf: dict(i) for wf, i, _, _ in ds.SLOTS}
    assert inputs['evening.yml'] == {'only_if_unpublished': 'true'} and inputs['morning.yml'] == {'dry_run': 'false'}
    assert inputs['service-watch.yml'] == {}
    assert sw.DISPATCH_EVENT == 'workflow_dispatch'
    assert (sw.EVENING_WORKFLOW, sw.MORNING_WORKFLOW, sw.WATCH_WORKFLOW) == tuple(names)


FINISHED_STEP = 'The watch finished'


def test_a_watch_run_is_red_only_when_the_watch_did_not_finish():
    """The watch's exit code is its judgement, so the watch step continues on error; the last step reads the
    output the watch writes as its last act (``finished=true``, only when it judged and every message it owed was
    accepted) and fails the run without it. A crash writes no output at all, and is red."""
    from tools import service_watch
    wf = load('service-watch.yml')
    order = [s.get('name') or s.get('uses') for s in wf['jobs']['watch']['steps']]
    assert order[-1] == FINISHED_STEP and order.index(WATCH_STEP) < order.index(FINISHED_STEP)
    step = steps(wf, 'watch')[FINISHED_STEP]
    assert step['if'] == 'success() || failure()'
    assert step['env']['WATCH_FINISHED'] == '${{ steps.watch.outputs.finished }}'
    assert step['run'].strip().splitlines()[-1] == 'test "$WATCH_FINISHED" = "true"'
    assert 'continue-on-error' not in step
    # the output the step reads is the one the watch writes, and the code it echoes is the watch's own
    import inspect
    source = inspect.getsource(service_watch.github_report)
    assert 'finished=true' in source and 'exit_code=' in source
    assert step['env']['WATCH_EXIT'] == '${{ steps.watch.outputs.exit_code }}'


def test_the_service_watchs_ledger_is_a_main_only_cache_restored_before_and_saved_after_it_mails():
    wf = load('service-watch.yml')
    order = [s.get('name') or s.get('uses') for s in wf['jobs']['watch']['steps']]
    restore, save = 'Restore the sent-alert ledger', 'Save the sent-alert ledger'
    assert order.index(restore) < order.index(WATCH_STEP) < order.index(save) == len(order) - 2
    named = steps(wf, 'watch')
    key = 'service-watch-ledger-v1-${{ github.run_id }}-${{ github.run_attempt }}'
    path = '${{ runner.temp }}/service-watch-ledger'
    assert named[restore]['uses'] == 'actions/cache/restore@v4'
    assert named[restore]['with'] == {'path': path, 'key': key, 'restore-keys': 'service-watch-ledger-v1-'}
    assert named[save]['uses'] == 'actions/cache/save@v4' and named[save]['with'] == {'path': path, 'key': key}
    # saved only when the watch wrote it (a mail was accepted), even when the run is red for that mail
    assert named[save]['if'] == "(success() || failure()) && steps.watch.outputs.ledger == 'written'"
    # the ledger the watch is given is the one the cache restores and saves
    assert '"$RUNNER_TEMP/service-watch-ledger/ledger.json"' in named[WATCH_STEP]['run']
    # main only: the job runs on main alone, so no other branch reads or writes this cache
    assert wf['jobs']['watch']['if'] == "github.ref == 'refs/heads/main'"
    assert 'GITHUB_TOKEN' not in json.dumps(named[restore]) + json.dumps(named[save])


def test_the_service_watch_slots_land_where_its_judgements_can_answer():
    """The watch flags a late publication from the earlier of ``ALERT_WITHIN_HOURS`` before the next
    open and ten hours after the primary slot; on a weekday the first is the earlier. Actions starts
    scheduled runs anywhere from on time to hours late: the 13 October 2026 schedule reading's worst
    delay is 504.9 minutes, 8.4 hours. So for every whole minute of delay up to it one of the four
    daily slots (03:07, 05:07, 07:07 and 09:07 UTC) must land inside the alert window before the
    open, in both seasons -- they cover up to 10.3 hours in daylight time and 11.3 in standard time --
    and the weekday slot must start after the entry window."""
    from src import morning
    from tools import service_watch

    wf = load('service-watch.yml')
    crons = [c['cron'] for c in triggers(wf)['schedule']]
    minutes = [int(c.split()[1]) * 60 + int(c.split()[0]) for c in crons]
    *daily, afternoon = minutes
    assert all(c.endswith('* * *') for c in crons[:-1]) and crons[-1].endswith('1-5')
    assert len(daily) == 4 and [f"{m // 60:02d}:{m % 60:02d}" for m in daily] == ["03:07", "05:07", "07:07", "09:07"]
    opens = (13 * 60 + 30, 14 * 60 + 30)                          # 9:30 AM ET in UTC, daylight and standard time
    alert = service_watch.ALERT_WITHIN_HOURS * 60
    # the worst delay the 13 October 2026 schedule reading recorded, read off its committed evidence (504.9 min)
    reading = json.loads((ROOT / 'docs' / 'input-truthfulness' / '2026-10-13-schedule-reliability-evidence'
                          / 'schedule-reliability.json').read_text())
    observed_worst = math.ceil(reading['change']['since']['delay_minutes']['max'])
    assert observed_worst == 505
    for open_at in opens:
        for delay in range(observed_worst + 1):
            assert any(open_at - alert <= slot + delay < open_at for slot in daily), (open_at, delay)
    # the entry window closes 30 minutes after the open; the weekday slot starts after it in both seasons
    assert all(afternoon > open_at + 30 for open_at in opens)
    assert morning.POLICY['preopen_minutes'] == 30
