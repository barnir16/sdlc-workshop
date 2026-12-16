# Plan: Percentages and medals

Spec: [spec.md](spec.md)

## Approach

All rules live in `poll/core.py` as pure functions over the existing `Poll` dict, following
`CLAUDE.md`: no I/O, no Streamlit, no mutation. `poll/store.py` and the JSON format don't
change, because shares, medals and comments are all derived from `votes` on the fly.

New public functions in `poll/core.py` (names are a proposal; `/sdlc:build` may refine them):

- `format_share(count, total) -> str`: `50%`, `12.5%`, `~33.3%`, `~0%`. Uses `Decimal` with
  `ROUND_HALF_UP` so rounding is half-up as the spec says (Python's `round()` rounds half to
  even), and returns `0%` when `total` is 0.
- `results(poll) -> list[tuple[str, str, str]]`: `(option, share, emoji)` per option, in
  creation order. Emoji from "no gaps" ranking over the distinct non-zero vote counts:
  🥇🥈🥉, then 👏, and 💀 for 0 votes.
- `tie_comments(poll) -> list[str]`: one fixed line per medal shared by 2+ options, gold →
  silver → bronze, names in creation order joined as `A & B` / `A, B & C`.
- `EMPTY_POLL_MESSAGE`: the 🦗 line, shown when `total_votes(poll) == 0`.

`app.py` stays thin: under the existing bar chart and caption, it shows the 🦗 message when
there are no votes, one line per row from `results`, and each line from `tie_comments`.
The bar chart and caption are unchanged.

Tests go first in `tests/test_core.py` (one or more per success criterion). `tests/test_app.py`
gets one wiring test only.

Checks after every task: `uv run python -m pytest -q` and `uv run python -m ruff check .`
(on this machine with `--python C:\Python314\python.exe` after `uv run`).

## Tasks

### Task 1: Show each option's share in a results list

- Acceptance criteria: spec #1, #2, #3, #4, #5, and the "no division by zero, all `0%`"
  part of #11. The app lists every option with its share under the chart, in creation
  order (emoji column empty for now).
- Test that proves it: `format_share` cases `2/4 → 50%`, `0/4 → 0%`, `4/4 → 100%`,
  `1/8 → 12.5%`, `1/3 → ~33.3%`, `2/3 → ~66.7%`, `1/14 → ~7.1%`, `1/3000 → ~0%`, `0/0 → 0%`,
  plus a half-up case (`1/16 → ~6.3%`); `results` keeps creation order when a later option has more votes;
  1-1-1 gives `~33.3%` three times.
- Files: `poll/core.py`, `tests/test_core.py`, `app.py`
- Size: S

### Task 2: Mark ranks with 🥇🥈🥉, 👏 and 💀

- Acceptance criteria: spec #6, #7, #8, and the share + emoji rows of #9 (A–F example).
- Test that proves it: the A–F example row by row; four distinct counts (5-3-2-1) give
  🥇🥈🥉👏; 1-1-1 gives three 🥇; an option with 0 votes gets 💀 next to options with votes;
  1 vote of 3000 is not 💀; a poll with zero votes gives all 💀.
- Files: `poll/core.py`, `tests/test_core.py`, `app.py`
- Size: S

### Checkpoint: after Tasks 1–2

- Both checks green; open the app, vote a few times, and see shares and medals update.

### Task 3: Comment on every shared medal

- Acceptance criteria: spec #9 (comments for "A & B" gold and "C & D" silver, none for
  bronze) and #10 (exact wording, gold → silver → bronze order, `A & B` / `A, B & C`).
- Test that proves it: A–F example returns exactly the two expected lines; a 3-way gold
  tie uses `A, B & C`; a bronze tie uses the bronze line; no ties → empty list; ties among
  👏 or 💀 options → no comment.
- Files: `poll/core.py`, `tests/test_core.py`, `app.py`
- Size: S

### Task 4: Crickets when nobody has voted

- Acceptance criteria: spec #11 in full (🦗 message above the list, all `0%` 💀, no tie
  comments) and #12 (both checks green, every criterion has a test).
- Test that proves it: `tie_comments` on a fresh poll is empty; the message constant has the
  exact spec text; one wiring test in `tests/test_app.py`: a fresh poll shows the 🦗 message
  and a poll with a vote doesn't.
- Files: `poll/core.py`, `tests/test_core.py`, `app.py`, `tests/test_app.py`
- Size: S

### Checkpoint: complete

- Both checks green; every spec criterion (#1–#12) maps to a test; manual run of the A–F
  example in the app.

## Risks

- **Half-up vs. Python's `round()`**: `round(0.125, 2)` and similar use banker's rounding and
  binary floats, so a share like 12.25% could round the wrong way. Mitigation: `Decimal` with
  `ROUND_HALF_UP`, plus a test on a `.x5` boundary.
- **Exact vs. rounded detection** (`12.5%` vs `~12.5%`): decide "exact" by comparing the
  exact fraction with the rounded value, not by string tricks. Covered by Task 1 tests.
- **Emoji and the `~`/`…` characters** in Streamlit and on Windows consoles: tests compare
  strings in Python, not terminal output; the app test checks the rendered text.
- **`test_app.py` reads elements by index** (`app.caption[0]`): adding new elements could
  shift indexes. Mitigation: add new output after the existing caption, and run the smoke
  test after each task.

## SDLC command coverage

- [x] /sdlc:spec: approved 2026-12-16 after 6 questions
- [x] /sdlc:plan: 4 tasks
- [x] /sdlc:build: 4 of 4 tasks, test-first, one commit each
- [x] /sdlc:test: 12 criteria + 13 edge cases mapped by test-engineer; 8 gaps closed (6 partial, 1 order, 1 app layout), no bugs found; "list under the bar chart" not testable with AppTest element order, left to manual check
- [x] /sdlc:review: 7 findings (all Suggestions): 6 fixed, 1 won't fix, 0 rejected; see review.md
- [x] /sdlc:code-simplify: nothing to simplify (review R5–R7 already refactored; tie_comments comprehension and grouping constants rejected as no gain; join_names one-name branch kept per Y12, later removed in /yagni pass 2)

## Test evidence

- 2026-12-16 20:03 · task 1 RED · `uv run python -m pytest -q tests/test_core.py` → ImportError: cannot import name 'format_share' from 'poll.core' (expected)
- 2026-12-16 20:03 · task 1 GREEN (core) · `uv run python -m pytest -q tests/test_core.py` → 25 passed
- 2026-12-16 20:03 · task 1 · `uv run python -m pytest -q && uv run python -m ruff check .` → 31 passed; ruff F811 in app.py (`results` chart variable shadowed the new function), fixed by renaming it `chart_data`
- 2026-12-16 20:04 · task 1 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 31 passed, All checks passed; AppTest render with votes 1/2/0 → 0 exceptions, rows `~33.3%`, `~66.7%`, `0%`
- 2026-12-16 20:08 · task 2 RED · `uv run python -m pytest -q tests/test_core.py` → 6 failed, 25 passed (new emoji tests fail: emoji still "", expected)
- 2026-12-16 20:09 · task 2 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 37 passed, All checks passed; AppTest render of the A–F example → 0 exceptions, rows `A 40% 🥇`, `B 40% 🥇`, `C 7% 🥈`, `D 7% 🥈`, `E 6% 🥉`, `F 0% 💀`
- 2026-12-16 20:10 · task 3 RED · `uv run python -m pytest -q tests/test_core.py` → ImportError: cannot import name 'tie_comments' from 'poll.core' (expected)
- 2026-12-16 20:11 · task 3 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 42 passed, All checks passed; AppTest render of the A–F example → 0 exceptions, comments `🥇 A & B: gold, share the spotlight!`, `🥈 C & D: silver, shared custody.`
- 2026-12-16 20:11 · task 4 RED · `uv run python -m pytest -q` → ImportError: cannot import name 'EMPTY_POLL_MESSAGE' from 'poll.core' in test_core.py and test_app.py (expected)
- 2026-12-16 20:12 · task 4 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 45 passed, All checks passed (new app test also asserts no page exceptions before and after a vote)
- 2026-12-16 20:13 · /sdlc:test gap tests · `uv run python -m pytest -q` → 53 passed (8 new: `~50%` after rounding, 5th rank 👏, gold→silver→bronze order, non-adjacent tie names, 4-way join, crickets above rows, tie comment below rows, app row order; all green on first run, so they pin existing behavior)
- 2026-12-16 20:14 · /sdlc:test · `uv run python -m pytest -q && uv run python -m ruff check .` → 53 passed, All checks passed
- 2026-12-16 20:16 · gold-tie wording change (engineer request, spec #10 updated) RED · `uv run python -m pytest -q` → 5 failed, 48 passed (tests expect the new line, expected)
- 2026-12-16 20:16 · gold-tie wording GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 53 passed; ruff E501 on two test lines, wrapped → All checks passed
- 2026-12-16 20:20 · review R2 RED · `uv run python -m pytest -q tests/test_core.py` → 1 failed, 43 passed (stray vote key gives 🥈🥈); GREEN full suite + ruff → 54 passed, All checks passed
- 2026-12-16 20:21 · review R3 RED · `uv run python -m pytest -q tests/test_core.py` → 1 failed, 46 passed (`join_names(["A"])` → `" & A"`); GREEN → 57 passed. Note: first commit went in with a ruff I001 (import order) because the check's exit code was hidden by a pipe; fixed with `ruff check --fix --select I` and amended before anything was pushed → 57 passed, All checks passed
- 2026-12-16 20:21 · review R5 refactor · full suite + ruff → 57 passed, All checks passed
- 2026-12-16 20:22 · review R1 RED · `uv run python -m pytest -q` → ImportError: cannot import name 'escape_markdown' (expected); GREEN → 64 passed; ruff E501 on one test line, wrapped → All checks passed
- 2026-12-16 20:23 · review R6, R7 refactors · full suite + ruff after each → 64 passed, All checks passed
- 2026-12-16 20:25 · /yagni audit (engineer request, before code-simplify) · `uv run python -m pytest -q --durations=12` → 64 passed in 10.10s; app tests ≈ 7.2s of it (4.25s is Streamlit warm-up on the first app test). 12 candidates; Y1–Y11 applied, Y12 (join_names one-name branch from R3) kept by the engineer
- 2026-12-16 20:38 · /yagni Y1–Y11 · full suite + ruff gated before each of 11 commits → 64 → 50 passed, All checks passed; `pytest -q --durations=6` twice → 3.88s, 3.92s (3 slow app tests removed ≈ 1.1–1.3s of their own time; the rest of the drop is a warmer Streamlit import, not the cuts). Every spec criterion #1–#12 still maps to at least one test

- 2026-12-16 20:40 · /sdlc:code-simplify · `uv run python -m pytest -q && uv run python -m ruff check .` → 50 passed in 9.01s, All checks passed; no code changed
- 2026-12-16 20:49 · /yagni pass 2, reachability rule (engineer: "only test what a real user can cause"), group A = this feature's tests · full suite + ruff gated before each of 8 commits → 50 → 32 passed, All checks passed; `pytest -q --durations=5` → 32 passed in 3.21s. Cut: R2 stray-key test, join_names tests + one-name branch (inlined; reverses Y12), 3000-voter case (spec edge row removed), 8 table rows, 3 core tests the A-F example or the app shows; merged A-F results + comments, and the crickets app test into create-and-vote. Spec #1–#12 each still map to a test. Group B (the original exercise's tests, 17 → 6) left for a separate PR
- 2026-12-16 20:51 · /sdlc:pr G4 · `uv run python -m pytest -q` → 32 passed in 3.33s (exit 0); `uv run python -m ruff check .` → All checks passed! (exit 0)
