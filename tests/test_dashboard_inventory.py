"""Guard for docs/live/index.html (owner 2026-10-21: "NOTHING is to be removed from it").

Pins every card title, element id, leaderboard column, table header, tile label and data source the live dashboard
had on 2026-10-21. New work may ADD to these lists; a test failure here means something was removed or renamed —
put it back (or ask the owner) instead of editing the list. Educational only — not financial advice.
"""
from __future__ import annotations

import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

HTML = (Path(__file__).resolve().parents[1] / "docs/live/index.html").read_text()

# Owner 2026-12-03: "MCF Testing H vs MarcoFlow" (its "Metric" table) became "Progress since MarcoFlow"; "Day by day" is
# hidden (owner-hidden) and its weekly view lives in that card.
# every element id (cards, tables, controls). Owner 2026-11-12: the Claude's Team (shadow) card was deleted on the owner's
# instruction (all Team activity stopped); its ids, title and data source are no longer pinned here. Owner 2026-12-15: the
# "Demoted from Primary" card was removed on the owner's instruction ("No longer relevant."); its ids and title are no
# longer pinned here.
IDS = [
    "acc-all", "gen-card", "gen-sorted", "gen-sum", "gen-tab", "gl-card", "gl-sum",
    "gl-trend", "lab-when", "lb-acct", "lb-asg", "lb-card", "lb-ctl", "lb-min", "lb-show", "lb-sorted", "lb-sum", "lb-tab",
    "lh", "lh-alerts", "lh-asof", "lh-chart", "lh-days", "lh-mode", "lh-pos", "lh-tiles", "live", "lv-asof", "lv-chg",
    "lv-chg-when", "lv-closed", "lv-cmp", "lv-cmp-acct", "lv-cmp-h", "lv-days", "lv-ideas", "lv-lab", "lv-msg", "lv-phase",
    "lv-pos", "lv-score", "lv-sig", "lv-skip", "lv-tiles", "lv-val", "pt-card", "pt-flags", "pt-note", "pt-sum", "pt-tab",
    # added 2026-10-21 (UI-DASH 1: last session)
    "lb-last-band",
    # added 2026-10-21 (UI-DASH 2: replay band, pipeline card)
    "lb-replay-band", "pipe-card", "pipe-sum", "pipe-tab",
    "sd-panel", "sd-back",   # added 2026-10-21 (UI-DRILL)
    "glance", "qnav", "chg-card", "gl-pl", "gl-streak", "gl-dec", "gl-alerts",   # added 2026-10-21 (UI-DASH 4)
    "gen-last-band",   # added 2026-10-22 (Last session band in the Generated card)
    "pc-asof", "pc-n", "pc-chg", "pc-win", "pc-mem", "pc-mem-h", "pc-def", "pc-hist", "pc-acct",   # added 2026-12-02 (Primary candidates)
    "sd-reg",   # added 2026-10-22 (regime1022: market conditions in the drill-down)
    "dec-card", "dec-list", "dec-done", "dec-done-list", "dec-n",   # added 2026-10-22 (Your decisions card)
    "cmp-card", "cmp-asof", "cmp-label", "cmp-tiles", "cmp-tab",   # added 2026-11-09 (Market Compass (live))
    "cmp-plain",   # added 2026-11-10 (Market Compass "In plain English")
    "guild-card", "guild-asof", "guild-head", "guild-bullets", "guild-progress", "guild-next", "guild-roles",
    "guild-roles-list", "guild-link",   # added 2026-11-09 (Research Guild)
    "tpd-card", "tpd-body",   # added 2026-11-12 (Total trades per day, all accounts)
    "skill-card", "skill-asof", "skill-body", "skill-rule",   # added 2026-11-18 (LEARN1 Model skill)
    "lb-rank", "lb-missed", "solo-card", "solo-asof", "solo-tab", "solo-more",   # added 2026-12-01 (MCF Board: C20, Solo vs SPY, TOP30)
    "lb-new", "vb-card", "vb-sum", "vb-chart", "vb-tab", "vb-note",   # added 2026-12-04 (New this week, Vetted book)
    "lb-all", "lb-gy", "lb-chips", "lb-legend", "lb-how",   # added 2026-12-20 (MCF rank + labels default view)
]

# card / section titles (h2 text; a title may gain extra words, never lose these). Owner 2026-12-02 (ARENA labels): titles
# that named the old Primary / On Deck accounts for TODAY's view now name Testing H / Testing G.
TITLES = [
    "MCF Update — live paper session", "Changes for the next session", "Progress since MarcoFlow",   # owner 2026-12-03: replaces "MCF Testing H vs MarcoFlow"
    "Open MCF positions",
    "Signals today", "Why signals were skipped", "Closed MCF trades today", "Day by day", "Setups and their status",
    "Setup leaderboard — all accounts, since start",
    "Generated setups leaderboard — Setup Generator account", "Scorecard (last 4 sessions)", "Playing time per setup",
    "Generator Lab", "Long-hold (S6) — paper account", "Return since start", "Holdings", "Last sessions",
    "New setup pipeline",   # added 2026-10-21
    "Primary candidates",   # added 2026-10-21 as "At a glance"; replaced 2026-12-02 (owner: "I'll leave it up to you")
    "Your decisions",       # added 2026-10-22
    "Market Compass (live)",    # added 2026-11-09
    "Research Guild",   # added 2026-11-09
    "Total trades per day (all accounts)",   # added 2026-11-12
    "Model skill (LEARN1)",   # added 2026-11-18
    "Solo vs SPY",   # added 2026-12-01 (owner SOLO-SHADOW)
    "Vetted book — weekly forward check",   # added 2026-12-04
]

# leaderboard COLS entries [key, header] and how many tables carry each (setup leaderboard + generated leaderboard)
COLS = Counter({
    '["rank", "#"]': 2, '["name", "Setup"]': 2, '["acctLabel", "Account"]': 1, '["trades", "Live trades"]': 2,
    '["sessions_traded", "Sessions"]': 1, '["win_rate", "Win rate"]': 2, '["breakeven_wr", "Break-even win rate"]': 2,
    '["avg_r", "Avg R"]': 2, '["t_stat", "Confidence (t)"]': 2, '["total_r", "Total R"]': 2, '["pnl", "P/L"]': 2,
    '["profit_factor", "PF"]': 1, '["recent_avg_r", "Last 4 avg R"]': 2, '["expected_r", "Backtest R"]': 1,
    '["gap", "vs backtest"]': 1, '["sim_avg_r", "Sim. trades / sim avg R (SIMULATED)"]': 1, '["pt", "Playing time"]': 1,
    '["flag", "Flag"]': 1, '["generated", "Generated"]': 1, '["per_day", "Trades/day"]': 1,
    '["scr_train", "Screen train R"]': 1, '["scr_valid", "Screen valid R"]': 1, '["scr_day", "Screen /day"]': 1,
    # added 2026-10-21 (UI-DASH 1: last session)
    '["ls_trades", "Last-session trades"]': 1, '["ls_r", "Last-session R"]': 1, '["ls_pnl", "Last-session P/L"]': 1,
    # added 2026-10-21 (UI-DASH 2: replay band)
    '["rp_trades", "Replay trades"]': 1, '["rp_sessions", "Replay sessions"]': 1, '["rp_win_rate", "Replay win rate"]': 1,
    '["rp_avg_r", "Replay avg R"]': 1, '["rp_t", "Replay t"]': 1, '["rp_total_r", "Replay total R"]': 1,
    '["best_reg", "Best conditions"]': 1,   # added 2026-10-22 (regime1022: market conditions)
    '["exp_live", "Expected live /day"]': 1,   # added 2026-10-26 (GX5: realistic live expectation)
    # added 2026-11-12 (R columns grouped; last-10 and per-session avg R)
    '["best_share", "Best-day share"]': 1, '["last10_avg_r", "Last 10 sessions avg R"]': 1, '["r_per_session", "Avg R per session"]': 1,
    # added 2026-12-01 (owner PILEUP = C20)
    '["c20", "C20 score"]': 1, '["pile_days", "Pile-up days"]': 1, '["pile_share", "Pile-up lot share"]': 1,
    '["r_ex_pile", "R w/o pile-up days"]': 1,
    '["rank_c20", "C20 #"]': 1, '["rank_all", "Classic #"]': 1,   # added 2026-12-04 (classic view back)
})

# headers of the tables built in JS (table([...]) / head = [...]) and static <th> cells
TABLE_HEADERS = [
    "Date", "Trades", "Win rate", "P/L", "Adj. P/L", "Avg R", "PF", "Change", "Setup", "Status", "Apr–Jun backtest",
    "Symbol", "Side", "Qty", "Entry", "Last", "Unrealized", "Sector ETF", "Beta", "Time", "Price", "Reason", "Signals",
    "In", "Out", "Exit", "R", "Slip", "Current account", "Backtest expected R", "Verdict", "Rule", "Held up",
    "Found: n / success / exp R", "Checked: n / success / exp R", "Idea", "In one line", "Why look at it",
    "What changes", "What you should see", "Type", "Effective", "Setup (priority)", "Today sig / taken", "Sessions",
    "Signals / taken / trades", "Taken/day", "Expected/day", "Per week", "Lost to others", "Lost to", "Top skips",
    "Sim. trades / sim avg R (SIMULATED)", "Run", "Screened", "New setups", "From scan", "Median screen R",
    "Best screen R", "Best t", "Value", "Weight", "Unrealised P/L", "Equity", "Day", "SPY",
    "EW univ.", "Replay", "Tracking diff.", "Drawdown",
    # added 2026-10-21 (UI-DASH 1: scorecard last session)
    "Last-session trades", "Last-session R", "Last-session P/L",
]
STATIC_TH = [
    "Best screen R", "Best t", "Date", "Day", "Drawdown", "EW univ.", "Entry", "Equity", "From scan",
    "Median screen R", "New setups", "Qty", "Replay",
    "Run", "SPY", "Screened", "Setup", "Symbol", "Tracking diff.",
    "Unrealised P/L", "Value", "Weight",
]

TILES = ["Trades today", "Win rate", "P/L today", "Signals", "Data health", "Equity", "Day P/L", "Since start", "vs SPY",
         "vs EW universe", "vs backtest replay", "Drawdown", "Holdings"]

ACCOUNT_CARDS = ['"primary", name: "Testing H"', '"testing", name: "Testing G"', '"testing2", name: "Testing A*"',   # * UNI1 top-500 trial (owner 2026-11-03)
                 '"gen", name: "Setup Generator"', '"graveyard", name: "Graveyard"', '"longhold", name: "Long-hold (S6)"']

# every data source the page reads
SOURCES = [
    "../live/assignments.json", "../live/generator_lab.json", "../live/ideas.json", "../live/leaderboard.json",
    "../live/linkage.json", "../live/setup_names.json", "https://raw.githubusercontent.com/misiti15/MCF/",
    "https://raw.githubusercontent.com/misiti15/MCF/claude/intraday-trading-system-witis4/research/ledger.jsonl",
    "https://raw.githubusercontent.com/misiti15/MCF/mcf-data-longhold/longhold/", "/longhold/status.json",
    "/reports/scorecard.json", "/status.json", "discovery/latest.json", "marks.csv", "mcf-data-gen/reports/scorecard.json",
    "mcf-data/discovery/latest.json",
    "reports/scorecard.json", "status.json",
    "mcf-data", "mcf-data-testing", "mcf-data-testing2", "mcf-data-gen", "mcf-data-graveyard", "mcf-data-longhold",
    # added 2026-10-21 (UI-DASH 1: per-account session reports)
    '"/reports/" + date + ".csv"',
    "../live/replay.json", "../live/pipeline.json",   # added 2026-10-21 (UI-DASH 2)
    "claude/intraday-trading-system-witis4/research/owner_inbox/OPEN_ITEMS.md",   # added 2026-10-21 (UI-DASH 4)
    "../live/regimes.json",   # added 2026-10-22 (regime1022)
    "../live/decisions.json",   # added 2026-10-22 (Your decisions card)
    "mcf-data-compass/", "compass/latest.json",   # added 2026-11-09 (Market Compass (live))
    "https://raw.githubusercontent.com/misiti15/MCF/mcf-guild/", "summary/latest.json",   # added 2026-11-09 (Research Guild)
    "../live/skill.json",   # added 2026-11-18 (LEARN1 Model skill)
    "../live/c20.json", "../live/solo_spy.json", "../live/missed_whatif.json",   # added 2026-12-01 (MCF Board)
    "../live/primary_candidates.json",   # added 2026-12-02 (Primary candidates)
    "../live/new_setups.json", "../live/vetted_book.json",   # added 2026-12-04 (New this week, Vetted book)
    "../live/expected.json",   # added 2026-12-20 (expected avg R + MCF rank)
]


class _H2(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth, self.cur, self.titles = 0, "", []

    def handle_starttag(self, tag, attrs):
        if tag == "h2":
            self.depth += 1
            self.cur = ""

    def handle_endtag(self, tag):
        if tag == "h2" and self.depth:
            self.depth -= 1
            self.titles.append(re.sub(r"\s+", " ", self.cur).strip())

    def handle_data(self, data):
        if self.depth:
            self.cur += data


def test_ids_kept():
    have = set(re.findall(r'\bid="([^"$]+)"', HTML))
    assert not [i for i in IDS if i not in have]


def test_card_titles_kept():
    p = _H2()
    p.feed(HTML)
    missing = [t for t in TITLES if not any(t in h for h in p.titles)]
    assert not missing


def test_leaderboard_columns_kept():
    missing = {c: n for c, n in COLS.items() if HTML.count(c) < n}
    assert not missing


def test_table_headers_kept():
    assert not [h for h in TABLE_HEADERS if f'"{h}"' not in HTML and f">{h}</th>" not in HTML]
    assert not [h for h in STATIC_TH if f">{h}</th>" not in HTML]


def test_tiles_and_account_cards_kept():
    assert not [t for t in TILES if f'"{t}"' not in HTML]
    assert not [a for a in ACCOUNT_CARDS if a not in HTML]


def test_data_sources_kept():
    assert not [s for s in SOURCES if s not in HTML]


def test_disclaimer_kept():
    assert HTML.count("Educational only — not financial advice") >= 5


def test_glossary_covers_new_columns():
    for term in ("Last session", "Last-session trades", "Last-session R", "Last-session P/L", "Replay", "Replay trades",
                 "Replay sessions", "Replay win rate", "Replay avg R", "Replay t", "Replay total R", "Stage",
                 "Best conditions", "Bull", "Bear", "Choppy", "Quiet", "Expected live /day"):
        assert f'"{term}":' in HTML, term


def test_setup_drilldown_panel():
    """UI-DRILL (owner 2026-10-21): side panel opened from any setup, Esc / outside click closes, Prev / Next and arrow
    keys follow the table order, #setup=<code> deep link, bottom sheet on phones."""
    for needle in ('id="sd-panel"', '"Escape"', '"ArrowLeft"', '"ArrowRight"', "#setup=", "history.pushState",
                   "hashchange", "max-width: 640px", "Previous session", "Record — live · replay · backtest", "Daily R since start"):
        assert needle in HTML, needle


def test_usability_strip_nav_and_collapse():
    """UI-DASH 4 (owner 2026-10-21): at-a-glance strip, section quick-nav, collapsible cards remembered per viewer
    (browser storage always inside try/catch), a one-line "what this tells you" per card."""
    for a in ('href="#live">Today', 'href="#lb-card">Setups', 'href="#pipe-card">Research', 'href="#acc-all">Accounts',
              'href="#chg-card">System'):
        assert a in HTML, a
    assert "flatten_failed" in HTML and "data_stale" in HTML
    assert 'try { saved = JSON.parse(localStorage.getItem("mcf.cards")' in HTML
    assert 'try { localStorage.setItem("mcf.cards"' in HTML
    # + the monitor marks (owner 2026-10-27): this-browser marks until Claude adds them to docs/live/monitor.json
    assert 'try { return JSON.parse(localStorage.getItem(KEY)' in HTML and 'try { localStorage.setItem(KEY' in HTML
    # + the leaderboard's rank basis (owner 2026-12-04: the classic every-trade view is remembered in this browser)
    assert 'try { const v = localStorage.getItem("mcf.lb.rank")' in HTML and 'try { localStorage.setItem("mcf.lb.rank"' in HTML
    # + the leaderboard view (owner 2026-12-21: simple view by default, the full table remembered once chosen)
    assert 'try { const v = localStorage.getItem("mcf.lb.view")' in HTML and 'try { localStorage.setItem("mcf.lb.view"' in HTML
    assert HTML.count("localStorage") == 8
    assert 'class="why"' in HTML and ".card.collapsed" in HTML


def test_generated_card_last_session():
    """Owner 2026-10-22: the Generated setups card carries the same Last session band as the setup leaderboard."""
    gen = HTML[HTML.index("// Generated setups leaderboard (owner 2026-10-19)"):]
    gen = gen[:gen.index("</script>")]
    for c in ('["ls_trades", "Last-session trades"]', '["ls_r", "Last-session R"]', '["ls_pnl", "Last-session P/L"]'):
        assert c in gen, c
    assert 'id="gen-last-band"' in gen and "daySummary" in gen and "last_session" in gen


def test_eod_card_graveyard_green_only_and_trend_lists():
    """Owner 2026-10-28: Graveyard setups only in the green lists; 'k of last N' trend lists; changes started this session."""
    html = HTML
    assert "const keep = x => x.sign > 0 || !gy(x.s);" in html
    assert "Trending up — mostly green, not all in a row" in html and "Trending down — mostly red, not all in a row" in html
    assert "Changes that started this session" in html and "research/ledger.jsonl" in html


def test_eod_streak_kinds_are_labelled():
    """Owner 2026-11-03: the three streak kinds are told apart plainly (every session / traded only / trending)."""
    for t in ("Green streak — every session in a row", "Red streak — every session in a row",
              "Green streak — traded sessions only (no-trade days skipped)", "Red streak — traded sessions only (no-trade days skipped)",
              "A session with no trades ends the streak.", "Sessions it didn't trade are skipped and counted."):
        assert t in HTML, t


def test_eod_streaks_judged_and_shown_in_r():
    """Owner 2026-11-03: green / red days are set by the session's total R (not P/L); every list shows total R."""
    assert "x[1] += (+rr || 0)" in HTML and "Math.sign(x[1]) !== sign" in HTML
    assert HTML.count("<b>${rfmt(x.pnl)}</b>") == 2


def test_eod_streak_lines_name_the_current_account():
    """Owner 2026-10-29: each streak / trend line shows the account the setup is in now."""
    assert "const where = id =>" in HTML and HTML.count("where(x.s)") >= 2


def test_setup_panel_has_last_10_sessions():
    """Owner 2026-10-29: the setup panel shows the last 10 traded sessions (bars + daily table)."""
    assert 'id="sd-recent"' in HTML and "async function recent(code, s)" in HTML


def test_research_guild_card():
    """Owner 2026-11-09: Research Guild card high on the page (right after At a glance), reading mcf-guild/summary/latest.json:
    headline, <= 5 bullets, progress chips, Next, collapsible By role, last update, day's summary link, both labels,
    "Starting…" when the summary is absent."""
    i = HTML.index('id="guild-card"')
    assert HTML.index('id="glance"') < i < HTML.index('id="dec-card"')
    card = HTML[i:]
    card = card[:card.index("</script>")]
    for needle in ("Research only — no live changes", "Educational only — not financial advice", "Starting…",
                   "summary/latest.json", ".slice(0, 5)", "<summary>By role</summary>", "Next:", "last update",
                   "/summary/${day}.md", '"ideas"', '"tested"', '"configs"', '"passed"', '"forward"', "(stale)"):
        assert needle in card, needle
    assert "localStorage" not in card


def test_account_totals_primary_ondeck_testing_all_only():
    """Owner 2026-11-11: account totals only for Primary, On Deck and one Testing (all) summary; setup stats everywhere."""
    assert ("Account totals shown: Testing H (Primary until 12-01), Testing G (On Deck until 12-01), Testing (all) — owner "
            "2026-11-11; setup stats cover every account."
            in HTML)
    helper = HTML[HTML.index("window.MCF_TOTALS = "):]
    helper = helper[:helper.index("</script>")]
    # Testing (all) = Testing A-F; D/E/F optional; Gen and Graveyard never in the sum
    for k in ("testing2", "explore1", "livelab", "testingd", "testinge", "testingf"):
        assert f'["{k}", ' in helper, k
    assert '"gen"' not in helper and '"graveyard"' not in helper
    assert 'SHOWN = ["primary", "testing"]' in helper
    assert "alp(t)" in helper   # dollars = Alpaca, as the existing cards compute it
    # the per-account cards for every other account carry owner-hidden (kept, not deleted)
    cards = HTML[HTML.index('<nav id="acc-all"'):]
    cards = cards[:cards.index("</script>")]
    for k in ("testing2", "gen", "graveyard", "explore1", "livelab", "longhold"):
        line = next(ln for ln in cards.splitlines() if f'k: "{k}"' in ln or f'{{ k: "{k}"' in ln)
        assert "hide: true" in line or "hide: true" in cards[cards.index(line):cards.index(line) + 400], k
    assert 'a.hide ? " owner-hidden"' in cards and 'id="acc-testingall"' in cards
    for k in ("primary", "testing"):
        line = next(ln for ln in cards.splitlines() if f'k: "{k}"' in ln)
        assert "hide: true" not in line, k
    # switcher: Primary, On Deck, Testing (all); old ?account= links stay as owner-hidden spans
    assert '<span class="owner-hidden"> · ${lnk(x)}</span>' in HTML and "lv-totals-hidden" in HTML
    # setup-level views keep the new accounts' tags
    assert 'testingd: "TD", testinge: "TE", testingf: "TF"' in HTML


def _lb_script():
    i = HTML.index("// Setup leaderboard (owner 2026-10-12).")
    return HTML[i:HTML.index("</script>", i)]


def test_leaderboard_r_columns_grouped_with_last10_and_per_session():
    """Owner 2026-11-12: two new columns (avg R over the last 10 traded sessions, total R / traded sessions) from the
    per-session record (same R after costs as Total R); every R column side by side; last-session band unchanged."""
    lb = _lb_script()
    cols = re.findall(r'\["(\w+)", "[^"]+"\]', lb[lb.index("const COLS = ["):lb.index("const BAND = ")])
    group = ["total_r", "avg_r", "exbest_r", "exbest2_r", "best_share", "recent_avg_r", "last10_avg_r", "r_per_session", "exmkt_r"]
    i = cols.index("total_r")
    assert cols[i:i + len(group)] == group, cols
    assert cols[cols.index("ls_trades"):cols.index("ls_trades") + 3] == ["ls_trades", "ls_r", "ls_pnl"]
    assert cols.index("ls_pnl") < cols.index("trades") < i
    # every column has a cell renderer and the row is emitted in COLS order (sort / drill-down keep working)
    for k in cols:
        assert re.search(rf"\b{k}: `<td", lb), k
    assert "COLS.map(([k]) => C[k]" in lb and '<tr data-setup="${e(x.setup)}">' in lb
    assert "const sessR = (daily, totR) =>" in lb and "ds.slice(-10)" in lb and "totR / ds.length" in lb
    assert "Object.assign(m, sessR(tr.flatMap(r => r.daily || []), totR));" in lb
    for g in ("Last 10 sessions avg R", "Avg R per session", "Best-day share"):
        assert f'"{g}":' in HTML, g


def test_total_trades_per_day_card_counts_every_account():
    """Owner 2026-11-12: full-width card near the top; Primary, On Deck, Testing (all) = Testing A-F, Gen, Graveyard columns;
    Total = the sum of all of them; the table sits in a .tablewrap (the old grid block clipped its Total column)."""
    i = HTML.index('id="tpd-card"')
    assert HTML.index('id="glance"') < i < HTML.index('id="guild-card"') < HTML.index('id="eod-card"')
    assert "Total trades per day (all accounts)</h2>" in HTML
    eod = HTML[HTML.index('<div class="card" id="eod-card"'):]
    eod = eod[:eod.index("</script>")]
    assert ('const TPD = [["Testing H", ["primary"]], ["Testing G", ["testing"]], ["Testing (all)", TK], ["Gen", ["gen"]], '
            '["Grave\\u00ADyard", ["graveyard"]]];') in eod
    assert "const TK = window.MCF_TOTALS.TESTING.map(x => x[0]);" in eod
    assert "c.reduce((a, b) => a + b, 0)" in eod and '<div class="tablewrap"><table>' in eod
    for k in ("primary", "testing", "testing2", "gen", "graveyard", "explore1", "livelab", "testingd", "testinge", "testingf"):
        assert f'["{k}", ' in eod, k
    assert "Trades per day by account</h3>" not in eod   # moved out of the End of day grid


def test_leaderboard_today_so_far_band():
    """Owner question 2026-11-12 ("the leaderboard showed only one setup traded today"): the Last-session band is the
    last COMPLETED session (EOD scorecards), so intraday it showed yesterday only. A Today-so-far band sums each
    account's status.json closed[] per setup, only for a session the scorecards do not cover yet."""
    lb = _lb_script()
    cols = re.findall(r'\["(\w+)", "[^"]+"\]', lb[lb.index("const COLS = ["):lb.index("const BAND = ")])
    assert cols[cols.index("ls_pnl") + 1:cols.index("ls_pnl") + 3] == ["td_trades", "td_r"]
    assert 'td_trades: "today", td_r: "today"' in lb and "lb-today-band" in lb
    assert '"/status.json?t="' in lb and "s.session_date <= LS" in lb and "(s.closed || []).forEach" in lb
    for g in ("Today so far trades", "Today so far R"):
        assert f'"{g}":' in HTML, g


def test_lean1_light_refresh_lazy_sections_and_view_buttons():
    """Owner 2026-12-26 (LEAN1, display only): one shared fetch cache + refresh clock that pauses while the tab is hidden,
    closed sections that build on first open, first-50-rows tables, one main leaderboard with coloured one-tap views
    (First 20 / session default, All trades, Power = MCF rank, Simple groups), scoped page watchers."""
    head = HTML[:HTML.index("</head>")]
    for needle in ("window.fetch = function", "SLOW_MS = 30 * 60000", "window.setInterval = function", "document.hidden",
                   "visibilitychange", "window.MCF_LAZY = ", "marketOpen", '"America/New_York"'):
        assert needle in head, needle
    assert HTML.index("window.MCF_LAZY = ") < HTML.index("<main>")
    for cid in ("guild-card", "dec-card", "cmp-card", "skill-card", "acc-all", "sim-card", "solo-card", "gl-card", "live",
                "pt-card", "pipe-card", "gen-card", "lv-cmp"):
        assert f'MCF_LAZY("{cid}", () => (() => {{' in HTML, cid
    for t in ("Trades per day (all accounts)", "Generated setups have their own ranking", "Your decisions", "Other boards", "Research"):
        assert f'title: "{t}' in HTML, t
    assert 'details.lazy' in HTML and "Show more (" in HTML and "tr:nth-child(n+51)" in HTML
    for v, label in (("c20", "First 20 / session"), ("all", "All trades"), ("mcf", "Power <small>(MCF rank: live + backtest for shorts)</small>"),
                     ("simple", "Simple groups")):
        assert f'data-v="{v}"' in HTML and label in HTML, v
    assert '<select id="lb-rank" hidden' in HTML
    # watchers only scan what a render added
    assert "apply(document); }); })" not in HTML and "m.addedNodes" in HTML and "tbody tr:not(.sd-row)" in HTML
