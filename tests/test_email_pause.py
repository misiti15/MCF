"""Owner 2026-10-27: all MCF notification emails on hold (report.email_enabled: false).
Owner 2026-12-02 ("Turn on the options alert emails only"): the options watch has its own switch
(config/options_watch.json email_enabled); every other email stays paused - checked here."""

import re
from pathlib import Path

from mcf.report import brief


def test_emails_paused_by_default_config(monkeypatch):
    assert brief.emails_paused() is True
    sent = []
    monkeypatch.setattr(brief.smtplib, "SMTP_SSL", lambda *a, **k: sent.append(1))
    monkeypatch.setenv("MCF_SMTP_USER", "x"); monkeypatch.setenv("MCF_SMTP_PASSWORD", "y")
    brief.send_email("s", "t", None, "to@example.com")
    assert sent == []


def test_eod_email_paused(monkeypatch):
    from mcf.report import eod
    monkeypatch.setenv("MCF_SMTP_USER", "x"); monkeypatch.setenv("MCF_SMTP_PASSWORD", "y")
    monkeypatch.setattr(eod.smtplib, "SMTP_SSL", lambda *a, **k: (_ for _ in ()).throw(AssertionError("sent")))
    assert eod.send({}, "to@example.com", "2026-10-27") is False


ROOT = Path(__file__).resolve().parents[1]


def _no_smtp(monkeypatch, mod):
    monkeypatch.setenv("MCF_SMTP_USER", "x"); monkeypatch.setenv("MCF_SMTP_PASSWORD", "y")
    monkeypatch.setattr(mod.smtplib, "SMTP_SSL", lambda *a, **k: (_ for _ in ()).throw(AssertionError("sent")))


def test_global_pause_still_on_while_options_switch_is_on():
    import json
    from mcf.config import load_config
    assert load_config()["report"]["email_enabled"] is False
    assert json.loads((ROOT / "config" / "options_watch.json").read_text())["email_enabled"] is True


def test_longhold_daily_email_still_paused(monkeypatch, tmp_path):
    from mcf.longhold import daily_email
    _no_smtp(monkeypatch, brief)
    (tmp_path / "status.json").write_text("{}")
    monkeypatch.setattr(daily_email, "build", lambda st, day: ("s", "t", None))
    daily_email.maybe_send(tmp_path, "2026-12-03", "to@example.com")     # SMTP_SSL would raise "sent"


def test_runner_alert_and_cli_brief_still_paused(monkeypatch):
    _no_smtp(monkeypatch, brief)
    brief.send_email("alert", "t", None, "to@example.com")                # runner._alert / cli brief path
    brief.send_email("alert", "t", None, "to@example.com", pause_exempt=False)


def test_only_the_options_watch_bypasses_the_pause():
    """pause_exempt=True may appear only in mcf/options/watch.py (behind its own switch); every other sender keeps the
    global pause. A new email path that wants out of the pause needs its own owner instruction."""
    users = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "mcf").rglob("*.py")
                   if re.search(r"pause_exempt\s*=\s*True\s*[,)]", p.read_text()))
    assert users == ["mcf/options/watch.py"]
    # eod.py has its own SMTP path; it must keep checking the global pause
    assert "emails_paused()" in (ROOT / "mcf" / "report" / "eod.py").read_text()
