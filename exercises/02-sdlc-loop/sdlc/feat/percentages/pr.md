# PR: feat: show vote shares, medals and playful messages in Live Poll

Base: `main` on `barnir16/sdlc-workshop` · Head: `feat/percentages`

## Why

People watching a live poll see, for every option, its share of the vote and one emoji for its rank: 🥇🥈🥉 for the top three vote counts, 👏 for the rest that got votes, 💀 for options nobody picked. Ties and an empty poll get short, playful messages. This goes deliberately beyond menu feature #1 (a single 🏆 for the leader): the engineer chose a podium instead.

Spec: [`exercises/02-sdlc-loop/sdlc/feat/percentages/spec.md`](exercises/02-sdlc-loop/sdlc/feat/percentages/spec.md) (Approved 2026-12-16)

## What changed

- **Task 1:** each option's share in a results list under the chart: one decimal, half-up, `~` when rounded (`format_share`, `results`)
- **Task 2:** 🥇🥈🥉 by distinct vote count (ties share, no gaps), 👏 below bronze, 💀 for 0 votes (`rank_emoji`)
- **Task 3:** one comment per shared medal, gold → silver → bronze, names in creation order (`tie_comments`)
- **Task 4:** 🦗 crickets message while the poll has no votes (`EMPTY_POLL_MESSAGE`)

All logic is pure functions in `poll/core.py`; `app.py` only renders them. `poll/store.py` and the JSON format are unchanged.

## How it was tested

From `plan.md` → Test evidence, verbatim:

- 2026-12-16 20:49 · /yagni pass 2, reachability rule (engineer: "only test what a real user can cause"), group A = this feature's tests · full suite + ruff gated before each of 8 commits → 50 → 32 passed, All checks passed; `pytest -q --durations=5` → 32 passed in 3.21s. Cut: R2 stray-key test, join_names tests + one-name branch (inlined; reverses Y12), 3000-voter case (spec edge row removed), 8 table rows, 3 core tests the A-F example or the app shows; merged A-F results + comments, and the crickets app test into create-and-vote. Spec #1–#12 each still map to a test. Group B (the original exercise's tests, 17 → 6) left for a separate PR
- 2026-12-16 20:51 · /sdlc:pr G4 · `uv run python -m pytest -q` → 32 passed in 3.33s (exit 0); `uv run python -m ruff check .` → All checks passed! (exit 0)

Every task was built test-first (RED → GREEN logged per task). Two YAGNI passes took the suite from 64 tests in ~10s to 32 in ~3.3s.

## Gates

| Gate | Result | Evidence |
|---|---|---|
| G1 Spec | ✅ pass | `spec.md` Status: Approved (2026-12-16) |
| G2 Plan | ✅ pass | `plan.md`: 4 tasks with acceptance criteria, coverage + evidence sections |
| G3 Tasks | ✅ pass | `todo.md`: 4/4 ticked |
| G4 Evidence | ✅ pass | 32 passed, ruff clean, logged 2026-12-16 20:51 |
| G5 Alignment | ✅ pass | spec #1–#12 each map to a test; only out-of-feature edit adds assertions to `test_create_a_poll_then_vote` |
| G6 Coverage | ✅ pass | spec, plan, build, test, review, code-simplify all ticked |

## Review

Fresh-context `code-reviewer`: 7 findings, all Suggestions: 6 fixed, 1 won't fix, 0 rejected ([`review.md`](exercises/02-sdlc-loop/sdlc/feat/percentages/review.md)).

- **Fixed:** R1 option names escaped before markdown rendering · R2 ranks built from the poll's options, not raw vote keys · R3 single-name join (later removed by /yagni as unreachable) · R5 `results` computed once in `tie_comments` · R6 no-op `.rstrip()` removed · R7 total computed once in `app.py`
- **Won't fix:** R4 `rank_emoji` precondition: unreachable, since `results` always passes counts from the tally it ranks
- `/sdlc:code-simplify`: nothing to simplify after the review refactors

## Out of scope

- Changing voting, creating or resetting a poll; the bar chart and "N votes so far" caption stay
- Sorting results by votes; random or rotating jokes; saving anything new to disk
- Other menu features (close/reopen, multi-select, editing options, one vote per person)
- Follow-up: trim the original exercise's tests (17 → 6) under the same "only test what a real user can cause" rule, in a separate PR

🤖 Generated with [Claude Code](https://claude.com/claude-code)
