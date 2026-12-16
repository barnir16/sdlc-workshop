# Review: Percentages and medals

Reviewer: `sdlc:code-reviewer` agent, fresh context, 2026-12-16, on the branch diff
`d9ad614..f178da8` plus spec and plan. Checks at review time: 53 passed, ruff clean.
Verdict: approve; no Critical or Important findings; all 12 success criteria met and tested.

Each finding was checked against the code before being recorded (see "Confirmed by").

| ID | Severity | Axis | Where | Finding | Fix | Confirmed by | Status |
|---|---|---|---|---|---|---|---|
| R1 | Suggestion | Security / Correctness | app.py:53, 56 | Option names go into `st.markdown` unescaped, so `*x`, `a_b` or `[x](url)` breaks the bold/italic or becomes a link (no XSS: Streamlit strips HTML) | Escape markdown characters in names before rendering | Reading app.py:53 | fixed (5c9a9bb): `escape_markdown` in core, used for names and tie comments; tests in test_core + test_app |
| R2 | Suggestion | Correctness | poll/core.py:83, 86 | Ranks come from `votes.values()` but rows come from `tally()` (options), so a stray vote key skews medals | Build `ranked_counts` from `tally(poll)` | Probe: options `[a, b]`, votes `{a:1, b:1, c:5}` → both 🥈, no 🥇 | fixed (ac38251): ranks built from `tally(poll)`; its stray-key regression test was later removed by /yagni (nobody hand-edits poll.json), the fix stays |
| R3 | Suggestion | Readability | poll/core.py:97 | `join_names(["x"])` returns `" & x"`; `[]` raises (unreachable today) | Return the single name for one item | Probe: `join_names(['x'])` → `' & x'` | fixed (66c81c3); later removed by /yagni: a tie always has 2+ names, so the one-name case is unreachable and `join_names` was inlined |
| R4 | Suggestion | Correctness | poll/core.py:76 | `rank_emoji` raises `ValueError` for a non-zero count not in `ranked_counts` | Leave it, or make it private and note the precondition | Reading poll/core.py:76 | won't fix: unreachable — `results` always passes counts taken from the same tally it ranks |
| R5 | Suggestion | Performance | poll/core.py:106 | `tie_comments` recomputes `results(poll)` once per medal | Compute rows once before the loop | Reading poll/core.py:106 | fixed (e8d27ef): rows computed once; existing tests unchanged and green |
| R6 | Suggestion | Readability | app.py:53 | `.rstrip()` is a no-op: the emoji is never empty since task 2 | Remove it | Reading app.py:53 and `rank_emoji` | fixed (59889db): `.rstrip()` removed |
| R7 | Suggestion | Readability | app.py:47, 49 | `total_votes(poll)` computed twice | Compute once into `total` | Reading app.py:47, 49 | fixed (ff7c8fe): `total` computed once in app.py |

No finding was disproved by the code, so none is `rejected`.

Outcome: 7 findings: 6 fixed, 1 won't fix, 0 rejected. Each fix is its own commit; both checks passed before each one (64 passed, ruff clean after the last).
